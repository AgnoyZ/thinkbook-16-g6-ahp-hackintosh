"""Offline checks only; does not deploy EFI, access devices, or use the network."""
from pathlib import Path
import hashlib
import plistlib
import re
import struct

IDENTITY_KEYS = {
    'SystemSerialNumber', 'SystemUUID', 'MLB', 'ROM', 'BoardSerialNumber',
    'ChassisSerialNumber', 'ProcessorSerialNumber', 'SystemSerial', 'SSN',
    'HW_MLB', 'HW_ROM', 'PasswordHash', 'PasswordSalt',
    'bluetoothInternalControllerInfo',
}

TAHOE_RANGE = ('25.0.0', '25.99.99')
NVRAM_GUID = '7C436110-AB2A-4BBB-A880-FE41995C9F82'

AX210_BUNDLE = 'AirportItlwm-Tahoe.kext'
FORBIDDEN_WIFI_BUNDLE = 'ForbiddenItlwm.kext'
BTLE_FIXUP_BUNDLE = 'BTLEAdvFixup.kext'
AX210_HASHES = {
    'Contents/Info.plist': '7c40b4f5357b2285ddba9d2f650d639aed13fbb2b046fb3746be98ebaf258770',
    'Contents/MacOS/AirportItlwm': '34e757cd087673e341f070a7af801db947d8607269b2862f5933bbf81836b06c',
}

BLUETOOTH_HASHES = {
    'IntelBluetoothFirmware.kext/Contents/Info.plist': '11ab8f27d377b4d5d1546fa3dbb4b01b6847576fd0156f98a758b85242d5c928',
    'IntelBluetoothFirmware.kext/Contents/MacOS/IntelBluetoothFirmware': 'e2b5ae657b93c5d746acaa40652f6af96a305a892111f1dd0c8ea6a717a6c109',
    'IntelBTPatcher.kext/Contents/Info.plist': 'c452e60a4655b8189719d7cd96b0e49499cb9144e568c4990041dfd23acbe4d5',
    'IntelBTPatcher.kext/Contents/MacOS/IntelBTPatcher': 'a0f75047d3f33dcd6143bb3200a5a4ef99f163bb3435dd04757bd68547259322',
    'BlueToolFixup-Tahoe.kext/Contents/Info.plist': 'a0fcdb909add9c5201f1b188f0a8a70ded80a29f29b9b8a74960cc2aff8ed85a',
    'BlueToolFixup-Tahoe.kext/Contents/MacOS/BlueToolFixup': 'f3244382a43866138ff449b14f1e54fb069ad3e4b14cbc753858650efdbbce52',
}

# Wave 14C/14E live-verified (2026-12-22/23) sensor plugin and its read-only
# contract: zero WRMSR; the seven Wave 8 CPU temperature/power keys plus the
# 1.2.1 GPU temperature/power keys (TG0D/TG0P, 4-byte `flt ` PCPG/PG0R) and the
# two ThinkBook EC fan pairs (FNum/F0Ac/F1Ac, stable FNum=2 at 0 RPM idle).
SMC_PHX_SENSOR_BUNDLE = 'SMCPhxSensor.kext'
SMC_PHX_SENSOR_HASHES = {
    'SMCPhxSensor.kext/Contents/Info.plist': '1b5d7537edb4f3e8d14603f1fac321c39b63670e2e55a75325157334ab7eeef2',
    'SMCPhxSensor.kext/Contents/MacOS/SMCPhxSensor': 'fd81cfe39e1515c022e1d2185710d01f9f8333095001e66a3dd32929f2284588',
    'SMCPhxSensor.kext/Contents/_CodeSignature/CodeResources': '6686de10a28a2fe11b36cbb86dcbacc827cfc4ea116b4dabf1845e5aee629e9b',
}
SMC_PHX_SENSOR_KEYS = (
    b'TC0D', b'TC0E', b'TC0F', b'TC0P', b'PCPC', b'PCPT', b'PSTR',
    b'TG0D', b'TG0P', b'PCPG', b'PG0R',
)
SMC_PHX_SENSOR_FAN_KEYS = (b'FNum', b'F0Ac', b'F1Ac', b'F0ID', b'F1ID')
SMC_PHX_SENSOR_GPU_POWER_TYPE = b'flt '
SMC_PHX_SENSOR_FAN_TYPE = b'fpe2'

# Item 267 live-verified (2026-12-23 post-reboot) PhxCPPC 1.0.4 build
# (Mach-O UUID 48ED9675-DE9A-37A8-915A-0607C3D7415E, from nullarc PR #222):
# runtime ACPI PMF guard for VPC0.DYTC + _SB.ALIB(0x0C), cached dytc_status
# refreshed at most once per 5000 ms, and the strict OEM DYTC reassert
# whitelist {0=noop, 1=DUAP, 2=DUPF, 3=DUBT}.
PHX_CPPC_BUNDLE = 'PhxCPPC.kext'
PHX_CPPC_HASHES = {
    'PhxCPPC.kext/Contents/Info.plist': '49c4a62ebd0fef0c98e2c25c7767e1632c4ecc35f6f125cc3f2fc917ebc986c3',
    'PhxCPPC.kext/Contents/MacOS/PhxCPPC': '01c341e718e3c78b27e88fe49edc5537044dd0bf57601cd4ee49f1fa07c428fd',
    'PhxCPPC.kext/Contents/_CodeSignature/CodeResources': '6686de10a28a2fe11b36cbb86dcbacc827cfc4ea116b4dabf1845e5aee629e9b',
}
PHX_CPPC_UUID_BYTES = bytes.fromhex('48ED9675DE9A37A8915A0607C3D7415E')
PHX_CPPC_DYTC_MODE_MARKER = b'DUPF'
PHX_CPPC_PMF_SYMBOLS = (
    b'phx_pmf_supported', b'phx_pmf_dytc_ver', b'phx_pmf_dytc_status',
    b'phx_pmf_dytc_mode', b'phx_pmf_dytc_reassert', b'phx_pmf_alib_mw',
)
PHX_CPPC_CACHE_MARKER = b'cached; refreshed at most once per 5000 ms'

# Item 271 / NullArc v0.13.0 live baseline (rebooted 2026-12-23 20:04:14 CST,
# running cleanly through Wave 16/17/17B/18A): the boot EFI carries the
# kKextBuild=36 driver with the 256-entry OID sysctl table (181/256 OIDs live),
# the five read-only SMU13 ThrottlerStatus OIDs, the two read-only SMU13 STAPM
# telemetry sysctls and the Item 267 nine read-only SMU13 STT sysctls. Item 268
# adds the 12 KiB static log ring (root-only selector 114 op 1 without
# phxdebug=1), the Refusal::Pt page-table refusal accounting and the
# Space::prepareRange clamp fix. The gated power-limit transmit path is still
# not compiled in (`powerLimitApply` absent from the image).
PHX_BRINGUP_BINARY_SHA256 = '16285f464e8998fa914344c4f4014e8c299eecbaa32d003fdd5365829e30474d'
PHX_BRINGUP_INFO_PLIST_SHA256 = 'ed2932efc0bec7ed2cf3610802d549a8e7bc8eccc576d23d3b949a83e8f26070'
PHX_BRINGUP_CODE_RESOURCES_SHA256 = '6686de10a28a2fe11b36cbb86dcbacc827cfc4ea116b4dabf1845e5aee629e9b'
PHX_BRINGUP_UUID_BYTES = bytes.fromhex('2B1E2E5BBDD73BDEB256EC5FCB62DC83')
PHX_BRINGUP_TELEMETRY_SYMBOLS = (b'phx_pm_stapm_opn_mw', b'phx_pm_stapm_cur_mw')
PHX_BRINGUP_THROTTLER_SYMBOLS = (
    b'phx_pm_throttler_mask_seen',
    b'phx_pm_throttler_hard_count',
    b'phx_pm_edc_gfx_count',
    b'phx_pm_edc_gfx_consec',
    b'phx_pm_edc_gfx_max_consec',
)
PHX_BRINGUP_STT_SYMBOLS = (
    b'phx_pm_vdd_tdc', b'phx_pm_soc_tdc', b'phx_pm_vdd_edc', b'phx_pm_soc_edc',
    b'phx_pm_skin_temp', b'phx_pm_device_state', b'phx_pm_cur_temp',
    b'phx_pm_filter_alpha', b'phx_pm_avg_socket_mw',
)
PHX_BRINGUP_LOG_RING_SYMBOLS = (
    b'__ZN22IOAccelPhxNativeClient12doDbgLogRingEP25IOExternalMethodArguments',
    b'_phx_log_ring_get_info',
    b'_phx_log_ring_read',
)
PHX_BRINGUP_REFUSAL_MARKERS = (
    b'page-table budget', b'page-table chunk allocation', b'page-table chunk map',
    b'BoTable10logRefusal',
)
PHX_BRINGUP_PREPARE_RANGE_SYMBOL = b'__ZN3phx2vm5Space12prepareRangeEyyj'
PHX_BRINGUP_OID_TABLE_MARKER = b'phx_os_iokit: sysctl OID table rejected'

WAVE3_BOOT_ARGS = (
    'revpatch=cpuname,sbvmm ipc_control_port_options=0 -vi2c-force-polling '
    'alcid=11 phx780m=1 phx_uma_vram=2 -btleadv'
)
WAVE3_BOOT_ARGS_SHA256 = 'beb01e5fbeaa4d5ee3b1e3adfde61a419a855582b438c01287896f65100a22b9'
WAVE3_CSR_ACTIVE_CONFIG = b'\x03\x08\x00\x00'  # SIP 0x803

OPENCORE_HASHES = {
    'EFI/BOOT/BOOTx64.efi': 'd0163dfbe5d2ea46aececd7d7349acfa5b75dfed2993e8489816f3dda71914c8',
    'EFI/OC/OpenCore.efi': '9ef21f9d846a992c030fa5858736a6d9efa70a3b4ad88b8d747338bb457b14d4',
    'EFI/OC/Drivers/OpenRuntime.efi': 'c67be56660047237360df5eb7f080a2b13129d68e829bee9ad0230e45d516be8',
    'EFI/OC/Drivers/OpenCanopy.efi': 'a92af4a7f6bbafb30abe0605a02d8746cafd7aa3006cf5fbc0b0ee9e795da879',
    'EFI/OC/Drivers/ResetNvramEntry.efi': '3c34cd3a6cdfbbaf9c548c59058e9537dbd527f8e9b82261153386e49329879d',
}

# RELEASE builds never embed the DEBUG assertion expressions that DEBUG builds carry.
OPENCORE_DEBUG_MARKERS = (b'!(((RETURN_STATUS)(Status)) >= 0x8000000000000000ULL)',)

CARD_READER_HASHES = {
    'RealtekCardReader.kext/Contents/Info.plist': '6e4f9e029cdf1990fbe839985823c2a7ce7c72b2e161ff66c2320d5aa4f312ee',
    'RealtekCardReader.kext/Contents/MacOS/RealtekCardReader': 'f3ea642bfc5483b94b6a2ee97fc14a922969a127e9a180fc8f06af19e21eed0c',
    'RealtekCardReaderFriend.kext/Contents/Info.plist': 'b9b6123af04a983078667d68dc57424b5e01f6a78f415c482b1cb38c27d20af5',
    'RealtekCardReaderFriend.kext/Contents/MacOS/RealtekCardReaderFriend': '45277360ecdba8207297d75444bea0e6c65c111358cd90983c231a2aa90f9a18',
}

LEGACY_KERNEL_ENTRIES = (
    'BrcmPatchRAM3.kext', 'BrcmFirmwareData.kext', 'BrcmBluetoothInjector.kext',
    'BlueToolFixup.kext', 'AMFIPass.kext', 'DebugEnhancer.kext', 'NullEthernet.kext',
    'SMCLightSensor.kext', 'UTBDefault.kext', 'USBPorts.kext', 'HoRNDIS.kext',
    'RtWlanU.kext', 'RtWlanU1827.kext', 'AirportItlwm-Tahoe.kext',
    'IntelBTPatcher-Tahoe.kext',
)

RETIRED_ACPI = (
    'SSDT-Disable_Network_GPP6.aml', 'SSDT-CPUR.aml', 'SSDT-ALIB.aml',
    'SSDT-ALIB-TB21.aml', 'SSDT-BFCOPY.aml',
)

TAHOE_BLUETOOTH = (
    'IntelBluetoothFirmware-Tahoe.kext',
    'IntelBTPatcher-Tahoe.kext',
    'BlueToolFixup-Tahoe.kext',
)

MAIN_BUNDLES = {
    'Lilu.kext': ('as.vit9696.Lilu', '1.7.3'),
    'RealtekCardReader.kext': ('science.firewolf.rtsx', '0.9.8'),
    'RealtekCardReaderFriend.kext': ('science.firewolf.rtsf', '1.0.5'),
    'NMTrust.kext': ('com.nullarc.NMTrust', '1.0.0'),
    'VirtualSMC.kext': ('as.vit9696.VirtualSMC', '1.3.9'),
    SMC_PHX_SENSOR_BUNDLE: ('com.nullarc.SMCPhxSensor', '1.2.1'),
    'PhxBringup.kext': ('org.drip.PhxBringup', '1.0.0'),
    'PhxCPPC.kext': ('org.drip.PhxCPPC', '1.0.4'),
    'AppleALC.kext': ('as.vit9696.AppleALC', '1.9.9'),
    'SimpleHDA.kext': ('cn.laobamac.SimpleHDA', '1.0.1'),
    'AppleMCEReporterDisabler.kext': ('org.xlnc.disabler.MCEReporter', '1.2'),
    'BrightnessKeys.kext': ('as.acidanthera.BrightnessKeys', '1.0.4'),
    'ForgedInvariant.kext': ('org.ChefKiss.ForgedInvariant', '1.5.0'),
    'NVMeFix.kext': ('org.acidanthera.NVMeFix', '1.1.4'),
    'RestrictEvents.kext': ('as.vit9696.RestrictEvents', '1.1.7'),
    'SMCBatteryManager.kext': ('ru.usrsse2.SMCBatteryManager', '1.3.9'),
    'USBToolBox.kext': ('com.dhinakg.USBToolBox.kext', '1.2.0'),
    'UTBMap.kext': ('com.dhinakg.USBToolBox.map', '1.2'),
    'VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext': ('com.alexandred.VoodooI2CServices', '1'),
    'VoodooI2C.kext': ('com.alexandred.VoodooI2C', '2.9.1'),
    'VoodooI2C.kext/Contents/PlugIns/VoodooInput.kext': ('me.kishorprins.VoodooInput', '1.1.7'),
    'VoodooI2CHID.kext': ('com.alexandred.VoodooI2CHID', '1'),
    'VoodooPS2Controller.kext': ('as.acidanthera.voodoo.driver.PS2Controller', '2.3.8'),
    'VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Keyboard.kext': ('as.acidanthera.voodoo.driver.PS2Keyboard', '2.3.8'),
    'RealtekRTL8111.kext': ('com.insanelymac.RealtekRTL8111', '3.0.4'),
    'ItlXhciKick.kext': ('com.itlmt7925.xhcikick', '0.1.0'),
    'ThinkBookPanelEDID.kext': ('org.local.ThinkBookPanelEDID', '1.0.0'),
    'IntelBluetoothFirmware-Tahoe.kext': ('com.zxystd.IntelBluetoothFirmware', '2.5.3'),
    'BlueToolFixup-Tahoe.kext': ('as.acidanthera.BlueToolFixup', '2.7.2'),
    BTLE_FIXUP_BUNDLE: ('com.retropineaple.BTLEAdvFixup', '0.9.13'),
    FORBIDDEN_WIFI_BUNDLE: ('com.retropineaple.ForbiddenItlwm', '0.7.0'),
}

MAIN_TAHOE_RANGES = {
    'RealtekCardReader.kext': TAHOE_RANGE,
    'RealtekCardReaderFriend.kext': TAHOE_RANGE,
    'PhxBringup.kext': ('25.0.0', ''),
    'PhxCPPC.kext': ('25.0.0', ''),
    'SimpleHDA.kext': TAHOE_RANGE,
    'ThinkBookPanelEDID.kext': TAHOE_RANGE,
    'IntelBluetoothFirmware-Tahoe.kext': TAHOE_RANGE,
    'BlueToolFixup-Tahoe.kext': TAHOE_RANGE,
    BTLE_FIXUP_BUNDLE: TAHOE_RANGE,
    FORBIDDEN_WIFI_BUNDLE: TAHOE_RANGE,
}

MAIN_ACPI = {
    'SSDT-PLUG-ALT.aml', 'SSDT-PNLF.aml', 'SSDT-USBX.aml',
    'SSDT-EC-ThinkBook.aml', 'SSDT-TPDF.aml', 'SSDT-DYTC-50W.aml',
}

S5_FIND = bytes.fromhex('700150574445')
S5_REPLACE = bytes.fromhex('700050574445')
TPDF_FIND = bytes.fromhex('14205f53544100a0157b929554504f530a6093545049440a0600a40a0fa103a400')
TPDF_REPLACE = bytes.fromhex('14205853544100a0157b929554504f530a6093545049440a0600a40a0fa103a400')

# Lenovo SSDT "CB-01   " DYTC contract, live-verified 2026-12-15. The 8-byte
# DINI pattern occurs exactly once across the 44 firmware AML tables: a
# Serialized MethodOp with a two-byte PkgLength, where only the method name
# changes. The _Q3E rename was retired with Plan A: Fn+Q raises no EC _Q3E
# query on this model, so only the boot-time 50 W DUAP unlock ships.
DYTC_DINI_FIND = bytes.fromhex('144f1544494e4908')
DYTC_DINI_REPLACE = bytes.fromhex('144f1558494e4908')
DYTC_Q3E_FIND = bytes.fromhex('141a5f51334500')
DYTC_Q3E_REPLACE = bytes.fromhex('141a5851334500')
DYTC_SSDT_TABLE_LENGTH = 50186

# Item 267: the boot table is the clean 355-byte pre-ALIB payload (git 59bb774).
# The 425-byte Item #90 variant's non-OEM \_SB.ALIB(0x0C) 17-byte PLVL packet
# (tags 0x05/0x06/0x07 = 45000 mW) is removed: CB-01 OEM ASL never sends those
# tags and the RCA found no sustained effect on StapmCurrentLimit. Pin the exact
# clean blob so the packet cannot silently return before live acceptance.
DYTC_50W_AML_SIZE = 355
DYTC_50W_AML_SHA256 = '820a095aed7c0d5b687fdf294e04b4a4099bc05922f996bf87e0531ba9dcec70'


def load_plist(path):
    return plistlib.loads(Path(path).read_bytes())


def bundle_info(oc, bundle_path):
    return load_plist(Path(oc) / 'Kexts' / bundle_path / 'Contents/Info.plist')


def kernel_entries(config):
    return {entry['BundlePath']: entry for entry in config['Kernel']['Add']}


def require_enabled(entries, name):
    assert name in entries, ('missing kernel entry', name)
    assert entries[name]['Enabled'], ('kernel entry must be enabled', name)
    return entries[name]


def require_disabled(entries, name):
    assert name in entries, ('missing kernel entry', name)
    assert not entries[name]['Enabled'], ('kernel entry must be disabled', name)
    return entries[name]


def assert_tahoe_range(entry, message='Tahoe ABI must stay on Darwin 25'):
    assert (entry['MinKernel'], entry['MaxKernel']) == TAHOE_RANGE, message


def validate_main_baseline(main, oc):
    """Assert the 2026-12-02 verified live EFI baseline, not just a valid plist."""
    entries = kernel_entries(main)
    active = [entry['BundlePath'] for entry in main['Kernel']['Add'] if entry['Enabled']]

    # 2026-12-14 Stage 3 verified live baseline: ForbiddenItlwm + BTLEAdvFixup
    # replace AirportItlwm-Tahoe and IntelBTPatcher-Tahoe to enable AWDL/AirDrop.
    # Item #84 release cleanup: the retired entries are gone from the release
    # tree entirely, not merely disabled (their historical variants keep the
    # bundles where a rollback path still needs them).
    for legacy in LEGACY_KERNEL_ENTRIES:
        assert legacy not in entries, ('retired kernel entry still present', legacy)

    wifi = require_enabled(entries, FORBIDDEN_WIFI_BUNDLE)
    assert wifi['Arch'] == 'x86_64'
    assert_tahoe_range(wifi)
    assert wifi['PlistPath'] == 'Contents/Info.plist'
    assert wifi['ExecutablePath'] == 'Contents/MacOS/ForbiddenItlwm'

    for name in ('IntelBluetoothFirmware-Tahoe.kext', 'BlueToolFixup-Tahoe.kext', BTLE_FIXUP_BUNDLE):
        entry = require_enabled(entries, name)
        assert entry['Arch'] == 'x86_64'
        assert_tahoe_range(entry)
    order_names = (
        'Lilu.kext', 'IntelBluetoothFirmware-Tahoe.kext', 'BlueToolFixup-Tahoe.kext',
        BTLE_FIXUP_BUNDLE, FORBIDDEN_WIFI_BUNDLE,
    )
    order = [active.index(name) for name in order_names]
    assert order == sorted(order), 'Kext load order: Lilu, firmware, BlueToolFixup, BTLEAdvFixup, ForbiddenItlwm'
    assert main['Kernel']['Quirks']['ExtendBTFeatureFlags'] is True
    nvram = main['NVRAM']['Add'][NVRAM_GUID]
    assert nvram['bluetoothExternalDongleFailed'] == b'\0'
    assert nvram['bluetoothInternalControllerInfo'] == b'\0' * 14, 'Bluetooth controller NVRAM must be 14 zero bytes'

    # Wave 3 live-verified sensor plugin: directly after VirtualSMC, before
    # PhxBringup, matching the Boot 2 EFI payload that passed acceptance.
    sensor = require_enabled(entries, SMC_PHX_SENSOR_BUNDLE)
    assert sensor['Arch'] == 'x86_64'
    assert (sensor['MinKernel'], sensor['MaxKernel']) == ('', ''), 'SMCPhxSensor must load on every Darwin 25 kernel'
    assert sensor['ExecutablePath'] == 'Contents/MacOS/SMCPhxSensor'
    assert sensor['PlistPath'] == 'Contents/Info.plist'
    assert sensor['Comment'] == 'SMCPhxSensor 1.0.0 (nullarc #85): read-only Zen4 CPU temperature/power VirtualSMC plugin'
    assert active.index('VirtualSMC.kext') < active.index(SMC_PHX_SENSOR_BUNDLE) < active.index('PhxBringup.kext'), \
        'SMCPhxSensor must load after VirtualSMC and before PhxBringup'

    for name, (bundle_id, version) in MAIN_BUNDLES.items():
        entry = require_enabled(entries, name)
        info = bundle_info(oc, name)
        assert (info['CFBundleIdentifier'], info['CFBundleVersion']) == (bundle_id, version), (name, info['CFBundleIdentifier'], info['CFBundleVersion'])
    for name, expected_range in MAIN_TAHOE_RANGES.items():
        assert (entries[name]['MinKernel'], entries[name]['MaxKernel']) == expected_range, (name, entries[name]['MinKernel'], entries[name]['MaxKernel'])

    reader = require_enabled(entries, 'RealtekCardReader.kext')
    friend = require_enabled(entries, 'RealtekCardReaderFriend.kext')
    for entry in (reader, friend):
        assert entry['Arch'] == 'x86_64'
        assert_tahoe_range(entry)
    assert active.index('Lilu.kext') < active.index('RealtekCardReader.kext') < active.index('RealtekCardReaderFriend.kext'), \
        'RealtekCardReader must load after Lilu and before RealtekCardReaderFriend'

    assert not [entry for entry in main['Kernel']['Add'] if not entry['Enabled']], \
        'release baseline must not carry disabled kernel entries'
    assert len([name for name in active if name.endswith('VoodooInput.kext')]) == 1, 'exactly one VoodooInput must be enabled'
    assert active.index('VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext') < active.index('VoodooI2C.kext') < active.index('VoodooI2CHID.kext')
    assert active.index('VoodooPS2Controller.kext') < active.index('VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Keyboard.kext')
    assert 'VoodooI2C.kext/Contents/PlugIns/VoodooGPIO.kext' not in entries
    assert 'VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Mouse.kext' not in entries
    assert 'VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Trackpad.kext' not in entries

    drivers = [entry['Path'] for entry in main['UEFI']['Drivers'] if entry['Enabled']]
    assert set(drivers) == {'HfsPlus.efi', 'OpenRuntime.efi', 'OpenCanopy.efi', 'ResetNvramEntry.efi'}, drivers

    acpi = [entry['Path'] for entry in main['ACPI']['Add'] if entry['Enabled']]
    assert set(acpi) == MAIN_ACPI, acpi
    assert 'SSDT-XOSI.aml' not in acpi
    assert not [entry for entry in main['ACPI']['Add'] if not entry['Enabled']], \
        'release baseline must not carry disabled ACPI entries'
    for retired in RETIRED_ACPI:
        assert not (Path(oc) / 'ACPI' / retired).exists(), ('retired ACPI file still shipped', retired)

    patches = [patch for patch in main['ACPI']['Patch'] if patch['Enabled']]
    assert len(patches) == 3, 'expected the two verified DSDT patches and the single DYTC DINI SSDT patch'
    assert not [patch for patch in main['ACPI']['Patch'] if not patch['Enabled']], \
        'release baseline must not carry disabled ACPI patches'
    by_find = {patch['Find']: patch for patch in patches}
    dsdt_patches = [patch for patch in patches if patch['TableSignature'] == b'DSDT']
    ssdt_patches = [patch for patch in patches if patch['TableSignature'] == b'SSDT']
    assert len(dsdt_patches) == 2 and len(ssdt_patches) == 1, 'ACPI patch table signatures drifted'
    for patch in patches:
        assert patch['Count'] == 1
    s5 = by_find[S5_FIND]
    assert s5['Replace'] == S5_REPLACE
    tpdf = by_find[TPDF_FIND]
    assert tpdf['Replace'] == TPDF_REPLACE
    assert len(tpdf['Find']) == len(tpdf['Replace']) == 33
    assert tpdf['Find'][2:6] == b'_STA' and tpdf['Replace'][2:6] == b'XSTA'
    assert tpdf['Find'][:2] + tpdf['Find'][6:] == tpdf['Replace'][:2] + tpdf['Replace'][6:]

    # DYTC: rename only the firmware DINI declaration in SSDT "CB-01   ";
    # SSDT-DYTC-50W.aml then provides the Darwin boot-time DUAP selector.
    # Plan A retired the _Q3E rename: Fn+Q raises no EC query on this model.
    assert DYTC_Q3E_FIND not in by_find, 'the retired _Q3E rename patch must not ship'
    assert DYTC_Q3E_REPLACE not in {patch['Replace'] for patch in patches}
    dytc = by_find[DYTC_DINI_FIND]
    assert dytc['Replace'] == DYTC_DINI_REPLACE
    assert dytc['TableSignature'] == b'SSDT', 'the DYTC patch must target SSDT tables'
    assert dytc['OemTableId'] == b'CB-01   ', 'the DYTC patch must target the CB-01 Lenovo SSDT'
    assert dytc['TableLength'] == DYTC_SSDT_TABLE_LENGTH
    assert dytc['Find'][-5:-1] == b'DINI' and dytc['Replace'][-5:-1] == b'XINI'
    assert dytc['Find'][:-5] + dytc['Find'][-1:] == dytc['Replace'][:-5] + dytc['Replace'][-1:], \
        'only the method name may change'

    args = main['NVRAM']['Add'][NVRAM_GUID]['boot-args'].split()
    assert args.count('-vi2c-force-polling') == 1
    assert args.count('-btleadv') == 1, 'BTLEAdvFixup boot-arg must be present exactly once'
    for argument in ('alcid=11', 'phx780m=1', 'phx_uma_vram=2'):
        assert argument in args, argument
    # Wave 3 Boot 2 payload: phxdebug=1 is retired; the in-kernel selector
    # (129+128 bootstrap) is the only debug path left in the release tree.
    boot_args = main['NVRAM']['Add'][NVRAM_GUID]['boot-args']
    assert boot_args == WAVE3_BOOT_ARGS, ('boot-args drifted from the live-verified Wave 3 payload', boot_args)
    assert hashlib.sha256(boot_args.encode()).hexdigest() == WAVE3_BOOT_ARGS_SHA256, 'boot-args SHA-256 mismatch'
    assert 'phxdebug=1' not in args, 'phxdebug=1 must stay out of the release baseline'
    nvram_add = main['NVRAM']['Add'][NVRAM_GUID]
    assert nvram_add['csr-active-config'] == WAVE3_CSR_ACTIVE_CONFIG, \
        'csr-active-config must be 0x803 (03080000), not the older 0x7f'
    assert 'csr-active-config' in main['NVRAM']['Delete'][NVRAM_GUID], \
        'csr-active-config must be in NVRAM Delete so the injected value wins'
    require_enabled(entries, 'NMTrust.kext')
    assert active.index('Lilu.kext') < active.index('NMTrust.kext'), 'NMTrust must load after Lilu'
    for forbidden in ('amfi=0x80', 'amfi_get_out_of_my_way=0x1', 'amfi_get_out_of_my_way=1', '-amfipassbeta'):
        assert forbidden not in args, f'AMFI bypass boot-arg must be absent under NMTrust: {forbidden}'

    properties = main['DeviceProperties']['Add']
    gpu = properties['PciRoot(0x0)/Pci(0x8,0x1)/Pci(0x0,0x0)']
    assert gpu['phx-edid'][:8] == b'\x00\xff\xff\xff\xff\xff\xff\x00'
    assert gpu['phx-edid'][12:16] == b'\x00' * 4, 'panel EDID serial must be zero'
    assert properties['PciRoot(0x0)/Pci(0x8,0x1)/Pci(0x0,0x6)']['layout-id'] == 11
    assert 'PciRoot(0x1)/Pci(0x8,0x1)/Pci(0x0,0x0)' not in properties, \
        'phx-legacy-boot has no reader in PhxBringup v2 / PhxAccel and must stay out of the release tree'

    # Item #84: release builds boot with the debug log switched off.
    debug = main['Misc']['Debug']
    assert debug['Target'] == 0, 'Misc.Debug.Target must be 0 (no screen/file debug log)'
    assert debug['AppleDebug'] is False
    assert debug['ApplePanic'] is False
    assert debug['DisableWatchDog'] is False
    assert debug['DisplayLevel'] == 0

    assert main['Misc']['Boot']['PickerMode'] == 'External'
    assert main['Misc']['Boot']['Timeout'] == 3
    assert main['UEFI']['Output']['UIScale'] == 1


def validate_card_reader_bundles(oc):
    """Pin the RTS522A driver pair and prove the PCI match and Lilu dependency."""
    for relative, digest in CARD_READER_HASHES.items():
        assert hashlib.sha256((Path(oc) / 'Kexts' / relative).read_bytes()).hexdigest() == digest, \
            ('RealtekCardReader release hash mismatch', relative)
    reader = bundle_info(oc, 'RealtekCardReader.kext')
    assert (reader['CFBundleIdentifier'], reader['CFBundleVersion']) == ('science.firewolf.rtsx', '0.9.8')
    matches = {
        personality['IOPCIMatch'].lower()
        for personality in reader['IOKitPersonalities'].values()
        if personality.get('IOProviderClass') == 'IOPCIDevice' and personality.get('IOPCIMatch')
    }
    assert '0x522a10ec' in matches, 'RTS522A (10ec:522a) PCI match missing'
    assert not any(name.startswith('com.zxystd') for name in reader['OSBundleLibraries']), \
        'the card reader must not depend on the retired Intel Wi-Fi stack'
    friend = bundle_info(oc, 'RealtekCardReaderFriend.kext')
    assert (friend['CFBundleIdentifier'], friend['CFBundleVersion']) == ('science.firewolf.rtsf', '1.0.5')
    assert friend['OSBundleLibraries']['as.vit9696.Lilu'], 'RealtekCardReaderFriend is a Lilu plugin'
    for name in ('RealtekCardReader.kext', 'RealtekCardReaderFriend.kext'):
        info = bundle_info(oc, name)
        with (Path(oc) / 'Kexts' / name / 'Contents/MacOS' / info['CFBundleExecutable']).open('rb') as stream:
            assert struct.unpack('<II', stream.read(8)) == (0xFEEDFACF, 0x01000007), ('expected x86_64 Mach-O', name)


def validate_phx_sensor_bundles(oc):
    """Pin the Item 271 / NullArc v0.13.0 live-verified PhxBringup/SMCPhxSensor binaries and the read-only sensor contract."""
    for relative, digest in SMC_PHX_SENSOR_HASHES.items():
        assert hashlib.sha256((Path(oc) / 'Kexts' / relative).read_bytes()).hexdigest() == digest, \
            ('SMCPhxSensor live-verified hash mismatch', relative)
    info = bundle_info(oc, SMC_PHX_SENSOR_BUNDLE)
    assert (info['CFBundleIdentifier'], info['CFBundleVersion']) == ('com.nullarc.SMCPhxSensor', '1.2.1')
    assert info['CFBundleShortVersionString'] == '1.2.1'
    assert info['OSBundleLibraries']['as.vit9696.VirtualSMC'], 'SMCPhxSensor is a VirtualSMC plugin'
    assert info['OSBundleLibraries']['as.vit9696.Lilu'], 'SMCPhxSensor requires Lilu'
    binary = (Path(oc) / 'Kexts' / SMC_PHX_SENSOR_BUNDLE / 'Contents/MacOS/SMCPhxSensor').read_bytes()
    assert binary.lower().count(b'wrmsr') == 0, 'SMCPhxSensor must never write MSRs'
    for key in SMC_PHX_SENSOR_KEYS:
        assert key in binary, ('SMCPhxSensor AppleSMC key missing from image', key.decode())
    for key in SMC_PHX_SENSOR_FAN_KEYS:
        assert key in binary, ('SMCPhxSensor fan key missing from image', key.decode())
    # 1.2.1 GPU power is a 4-byte `flt ` value; fan RPM keys use the SMC `fpe2` type.
    assert SMC_PHX_SENSOR_GPU_POWER_TYPE in binary, 'SMCPhxSensor GPU power must advertise the 4-byte flt type'
    assert SMC_PHX_SENSOR_FAN_TYPE in binary, 'SMCPhxSensor fan keys must advertise the fpe2 type'
    with (Path(oc) / 'Kexts' / SMC_PHX_SENSOR_BUNDLE / 'Contents/MacOS/SMCPhxSensor').open('rb') as stream:
        assert struct.unpack('<II', stream.read(8)) == (0xFEEDFACF, 0x01000007), 'expected x86_64 Mach-O'
    bringup = Path(oc) / 'Kexts/PhxBringup.kext/Contents/MacOS/PhxBringup'
    image = bringup.read_bytes()
    assert hashlib.sha256(image).hexdigest() == PHX_BRINGUP_BINARY_SHA256, \
        'PhxBringup binary drifted from the live-verified NullArc v0.13.0 build (UUID 2B1E2E5B)'
    for relative, digest in (
        ('PhxBringup.kext/Contents/Info.plist', PHX_BRINGUP_INFO_PLIST_SHA256),
        ('PhxBringup.kext/Contents/_CodeSignature/CodeResources', PHX_BRINGUP_CODE_RESOURCES_SHA256),
    ):
        assert hashlib.sha256((Path(oc) / 'Kexts' / relative).read_bytes()).hexdigest() == digest, \
            ('PhxBringup bundle hash mismatch', relative)
    assert image.count(PHX_BRINGUP_UUID_BYTES) == 1, \
        'PhxBringup Mach-O UUID must be 2B1E2E5B-BDD7-3BDE-B256-EC5FCB62DC83'
    # Read-only telemetry contract: the two STAPM sysctls, the five SMU13
    # ThrottlerStatus OIDs, the nine SMU13 STT sysctls and the 256-entry OID
    # sysctl table ship, the gated power-limit transmit path does not.
    for symbol in PHX_BRINGUP_TELEMETRY_SYMBOLS:
        assert symbol in image, ('PhxBringup telemetry sysctl missing from image', symbol.decode())
    for symbol in PHX_BRINGUP_THROTTLER_SYMBOLS:
        assert symbol in image, ('PhxBringup SMU13 throttler OID missing from image', symbol.decode())
    for symbol in PHX_BRINGUP_STT_SYMBOLS:
        assert symbol in image, ('PhxBringup SMU13 STT sysctl missing from image', symbol.decode())
    # Item 268: 12 KiB static log ring (root-only selector 114 op 1 without
    # phxdebug=1), Refusal::Pt page-table refusal accounting and the
    # Space::prepareRange clamp fix.
    for symbol in PHX_BRINGUP_LOG_RING_SYMBOLS:
        assert symbol in image, ('PhxBringup 12 KiB log ring symbol missing from image', symbol.decode())
    for marker in PHX_BRINGUP_REFUSAL_MARKERS:
        assert marker in image, ('PhxBringup Refusal::Pt accounting marker missing from image', marker.decode())
    assert PHX_BRINGUP_PREPARE_RANGE_SYMBOL in image, \
        'PhxBringup Space::prepareRange clamp fix missing from image'
    assert PHX_BRINGUP_OID_TABLE_MARKER in image, 'PhxBringup 256-entry OID sysctl table missing from image'
    assert b'powerLimitApply' not in image, 'the gated power-limit transmit path must not be compiled in'


def validate_phx_cppc_bundle(oc):
    """Pin the Item 267 live-verified PhxCPPC 1.0.4 (48ED9675) PMF/CPPC build and its runtime guard."""
    for relative, digest in PHX_CPPC_HASHES.items():
        assert hashlib.sha256((Path(oc) / 'Kexts' / relative).read_bytes()).hexdigest() == digest, \
            ('PhxCPPC live-verified hash mismatch', relative)
    info = bundle_info(oc, PHX_CPPC_BUNDLE)
    assert (info['CFBundleIdentifier'], info['CFBundleVersion']) == ('org.drip.PhxCPPC', '1.0.4')
    assert info['CFBundleShortVersionString'] == '1.0.4'
    # 1.0.4 keeps the runtime ACPI PMF guard (VPC0.DYTC + _SB.ALIB(0x0C)) and
    # caches dytc_status so a query refreshes at most once per 5000 ms.
    image = (Path(oc) / 'Kexts' / PHX_CPPC_BUNDLE / 'Contents/MacOS/PhxCPPC').read_bytes()
    assert image.count(PHX_CPPC_UUID_BYTES) == 1, 'PhxCPPC Mach-O UUID must be 48ED9675-DE9A-37A8-915A-0607C3D7415E'
    assert PHX_CPPC_DYTC_MODE_MARKER in image, 'PhxCPPC OEM DYTC mode whitelist (DUPF) marker missing from image'
    for symbol in PHX_CPPC_PMF_SYMBOLS:
        assert symbol in image, ('PhxCPPC PMF sysctl missing from image', symbol.decode())
    assert PHX_CPPC_CACHE_MARKER in image, 'PhxCPPC cached dytc_status marker missing from image'
    for name in (b'VPC0', b'DYTC', b'ALIB'):
        assert name in image, ('PhxCPPC PMF guard name missing from image', name.decode())
    with (Path(oc) / 'Kexts' / PHX_CPPC_BUNDLE / 'Contents/MacOS/PhxCPPC').open('rb') as stream:
        assert struct.unpack('<II', stream.read(8)) == (0xFEEDFACF, 0x01000007), 'expected x86_64 Mach-O'


def validate_dytc_50w_table(oc):
    """Pin the clean 355-byte pre-ALIB 50 W boot payload and prove it only forwards to DYTC."""
    dsl = Path(oc) / 'ACPI/SSDT-DYTC-50W.dsl'
    aml = Path(oc) / 'ACPI/SSDT-DYTC-50W.aml'
    assert dsl.is_file(), 'SSDT-DYTC-50W.dsl source must ship with the AML'
    data = aml.read_bytes()
    assert data[:4] == b'SSDT' and data[16:24] == b'DYTC50W\0', 'unexpected SSDT-DYTC-50W.aml header'
    for name in (b'DINI', b'XINI', b'DYTC'):
        assert name in data, ('SSDT-DYTC-50W.aml missing name', name.decode())
    # The retired Fn+Q handler must not come back into the boot-only payload.
    for retired in (b'_Q3E', b'XQ3E'):
        assert retired not in data, ('SSDT-DYTC-50W.aml still carries the retired Fn+Q handler', retired.decode())
    # DYTC command DWORDs, little endian: clear MMC override, then DUAP 50 W.
    for command in ('01b00f00', '01501000'):
        assert bytes.fromhex(command) in data, ('SSDT-DYTC-50W.aml missing DYTC command', command)
    # Item 267: no non-OEM ALIB(0x0C) PLVL packet may ship in the clean table.
    assert b'ALIB' not in data and b'PLVL' not in data, \
        'SSDT-DYTC-50W.aml must not carry the removed ALIB(0x0C) PLVL packet'
    assert len(data) == DYTC_50W_AML_SIZE, ('SSDT-DYTC-50W.aml size drifted', len(data))
    assert hashlib.sha256(data).hexdigest() == DYTC_50W_AML_SHA256, 'SSDT-DYTC-50W.aml hash drifted'
    source = dsl.read_text(encoding='utf-8')
    assert '_OSI ("Darwin")' in source
    assert 'Serialized' in source
    for command in ('0x000FB001', '0x00105001'):
        assert command in source, ('SSDT-DYTC-50W.dsl missing DYTC command', command)
    assert 'PLVL' not in source, 'SSDT-DYTC-50W.dsl must not declare or call the removed PLVL packet'
    assert 'External (_SB_.ALIB, MethodObj)' not in source, \
        'SSDT-DYTC-50W.dsl must not import \\_SB.ALIB'
    # Only the boot-time DUAP unlock ships; no DUPF/DUBT Fn+Q transitions or
    # ALIB leveling. Comments are stripped first so history notes may name them.
    code = re.sub(r'/\*.*?\*/', '', source, flags=re.S)
    code = '\n'.join(line.split('//', 1)[0] for line in code.splitlines())
    for retired in ('0x0012B001', '0x0013B001', '_Q3E', 'XQ3E', 'ALIB', 'PLVL'):
        assert retired not in code, ('SSDT-DYTC-50W.dsl still references the removed/retired path', retired)
    # The bridge must never open-code EC writes; it only forwards to DYTC/XINI.
    assert 'ECFM' not in source and 'ECIM' not in source and 'CITS' not in source


def validate_ax210_profile(main, profile):
    """Historical 2026-11-04 Wi-Fi-only comparison profile; main is now fully enabled."""
    del main  # main no longer serves as a disabled-Wi-Fi baseline
    entries = kernel_entries(profile)
    wifi = require_enabled(entries, AX210_BUNDLE)
    assert wifi['Arch'] == 'x86_64'
    assert_tahoe_range(wifi)
    assert wifi['PlistPath'] == 'Contents/Info.plist'
    assert wifi['ExecutablePath'] == 'Contents/MacOS/AirportItlwm'
    for name in TAHOE_BLUETOOTH:
        require_disabled(entries, name)
    require_enabled(entries, 'Lilu.kext')
    nvram = profile['NVRAM']['Add'][NVRAM_GUID]
    assert nvram['bluetoothExternalDongleFailed'] == b'\0'
    assert nvram['bluetoothInternalControllerInfo'] == b'\0' * 14, 'Bluetooth controller NVRAM must be 14 zero bytes'


def validate_bluetooth_profile(main, profile, oc):
    """Historical 2026-11-04 Bluetooth-only comparison profile; main is now fully enabled."""
    del main  # main no longer serves as a disabled-Bluetooth baseline
    entries = kernel_entries(profile)
    for name, version in (
        ('IntelBluetoothFirmware.kext', '2.4.0'),
        ('IntelBTPatcher.kext', '2.4.0'),
        ('BlueToolFixup-Tahoe.kext', '2.7.2'),
    ):
        entry = require_enabled(entries, name)
        assert entry['Arch'] == 'x86_64'
        assert_tahoe_range(entry, 'Bluetooth experiment must stay on Darwin 25')
        assert bundle_info(oc, name)['CFBundleVersion'] == version
    require_disabled(entries, AX210_BUNDLE)
    for name in ('IntelBluetoothFirmware-Tahoe.kext', 'IntelBTPatcher-Tahoe.kext'):
        if name in entries:
            require_disabled(entries, name)
    require_disabled(entries, 'BlueToolFixup.kext')
    active = [entry['BundlePath'] for entry in profile['Kernel']['Add'] if entry['Enabled']]
    order = [active.index(name) for name in ('Lilu.kext', 'IntelBluetoothFirmware.kext', 'IntelBTPatcher.kext', 'BlueToolFixup-Tahoe.kext')]
    assert order == sorted(order), 'Bluetooth load order: Lilu, firmware, patcher, BlueToolFixup'
    lilu = bundle_info(oc, 'Lilu.kext')
    assert tuple(int(part) for part in lilu['CFBundleVersion'].split('.')) >= (1, 6, 2), 'IntelBTPatcher requires Lilu 1.6.2+'
    nvram = profile['NVRAM']['Add'][NVRAM_GUID]
    assert nvram['bluetoothExternalDongleFailed'] == b'\0'
    assert nvram['bluetoothInternalControllerInfo'] == b'\0' * 14, 'Bluetooth controller NVRAM must be 14 zero bytes'


def validate_bluetooth_bundles(oc):
    for relative, digest in BLUETOOTH_HASHES.items():
        assert hashlib.sha256((oc / 'Kexts' / relative).read_bytes()).hexdigest() == digest, ('official Bluetooth hash mismatch', relative)
    for name, bundle_id, version in [
        ('IntelBluetoothFirmware.kext', 'com.zxystd.IntelBluetoothFirmware', '2.4.0'),
        ('IntelBTPatcher.kext', 'com.zxystd.IntelBTPatcher', '2.4.0'),
        ('BlueToolFixup-Tahoe.kext', 'as.acidanthera.BlueToolFixup', '2.7.2'),
    ]:
        info = bundle_info(oc, name)
        assert (info['CFBundleIdentifier'], info['CFBundleVersion']) == (bundle_id, version)
        if name == 'IntelBluetoothFirmware.kext':
            assert any(p.get('idVendor') == 0x8087 and p.get('idProduct') == 0x0032
                       for p in info['IOKitPersonalities'].values()), 'AX210 USB match missing'
        else:
            assert 'as.vit9696.Lilu' in info['OSBundleLibraries']
        with (oc / 'Kexts' / name / 'Contents/MacOS' / info['CFBundleExecutable']).open('rb') as stream:
            assert struct.unpack('<II', stream.read(8)) == (0xFEEDFACF, 0x01000007), ('expected x86_64 Mach-O', name)


def kernel_range(entry):
    def version(value, default):
        if not value:
            return default
        parts = tuple(int(p) for p in value.split('.'))
        assert len(parts) == 3, value
        return parts
    low = version(entry['MinKernel'], (0, 0, 0))
    high = version(entry['MaxKernel'], (999, 999, 999))
    assert low <= high, entry['BundlePath']
    return low, high


def validate_kext_conflicts(oc, entries):
    """Bundle identity, not the folder name, determines duplicate drivers."""
    loaded = []
    for entry in entries:
        if not entry['Enabled']:
            continue
        info = bundle_info(oc, entry['BundlePath'])
        bundle_id = info['CFBundleIdentifier']
        low, high = kernel_range(entry)
        for other_id, other_low, other_high in loaded:
            if max(low, other_low) <= min(high, other_high):
                assert bundle_id != other_id, ('overlapping bundle ID', bundle_id)
                assert {bundle_id, other_id} != {'com.zxystd.AirportItlwm', 'com.zxystd.itlwm'}, 'AirportItlwm/itlwm conflict'
        loaded.append((bundle_id, low, high))


def validate_ax210_bundle(oc):
    bundle = oc / 'Kexts' / AX210_BUNDLE
    for relative, digest in AX210_HASHES.items():
        assert hashlib.sha256((bundle / relative).read_bytes()).hexdigest() == digest, ('AX210 release hash mismatch', relative)
    info = bundle_info(oc, AX210_BUNDLE)
    assert info['CFBundleIdentifier'] == 'com.zxystd.AirportItlwm'
    assert info['CFBundleVersion'] == '2.4.0'
    matches = info['IOKitPersonalities']['itlwm']['IOPCIMatch'].lower().split()
    assert '0x27258086' in matches, 'AX210 PCI ID missing'
    libraries = info['OSBundleLibraries']
    assert all(name.startswith('com.apple.') for name in libraries), 'review new third-party dependencies and load order'
    assert {'com.apple.iokit.IO80211Family', 'com.apple.iokit.IOSkywalkFamily'} <= libraries.keys()
    with (bundle / 'Contents/MacOS' / info['CFBundleExecutable']).open('rb') as stream:
        magic, cpu = struct.unpack('<II', stream.read(8))
    assert (magic, cpu) == (0xFEEDFACF, 0x01000007), 'expected x86_64 Mach-O'


def validate_opencore_binaries(root):
    for relative, digest in OPENCORE_HASHES.items():
        assert hashlib.sha256((root / relative).read_bytes()).hexdigest() == digest, \
            ('OpenCore 1.0.8 RELEASE hash mismatch', relative)
    release = (root / 'EFI/OC/OpenCore.efi').read_bytes()
    for marker in OPENCORE_DEBUG_MARKERS:
        assert marker not in release, 'OpenCore.efi still carries DEBUG assertions; expected the RELEASE build'
    assert (root / 'EFI/BOOT/BOOTx64.efi').is_file()
    assert 'BOOT' in {path.name for path in (root / 'EFI').iterdir()}, 'EFI/BOOT casing must remain uppercase'
    assert not (root / 'EFI/OC/Drivers/HfsPlus.efi').read_bytes() == b'', 'HfsPlus.efi must stay in place'


def check_identifiers(obj, path=''):
    if isinstance(obj, dict):
        for key, value in obj.items():
            location = path + '/' + key
            if key in IDENTITY_KEYS:
                assert value == '' or (isinstance(value, bytes) and not any(value)), location
            else:
                check_identifiers(value, location)
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            check_identifiers(value, path + '/' + str(i))


def check_repository_hygiene(root):
    """Reject rollback/backup artifacts, hidden config copies and ignored binaries."""
    for path in root.rglob('*'):
        relative = path.relative_to(root)
        parts = relative.parts
        if '.git' in parts:
            continue
        assert not any(part.lower().startswith('.phxbringup-before-') for part in parts), str(relative)
        assert not any('rollback' in part.lower() or 'backup' in part.lower() for part in parts), str(relative)
        assert not any(part.startswith('.config-before-') for part in parts), str(relative)
        assert not any(part.startswith('._') or part.lower() == '.ds_store' for part in parts), str(relative)
        assert not any(part.lower().endswith(('.bak', '.hex')) for part in parts), str(relative)
        if not path.is_file():
            continue
        name = path.name
        lower = name.lower()
        assert not name.startswith('.config-before-'), str(relative)
        assert not name.startswith('._'), str(relative)
        assert lower != '.ds_store', str(relative)
        assert not lower.endswith('.bak'), str(relative)
        assert path.suffix.lower() != '.hex', str(relative)
        assert not lower.startswith(('opencore-', 'dsdt', 'config.before-')), str(relative)
        assert path.suffix.lower() not in {'.dmg', '.chunklist', '.iso', '.jpg', '.jpeg'}, str(relative)
        assert not any(part.startswith(('hackintosh-diagnostics-', 'input-diagnostics-')) for part in parts), str(relative)


def validate(root):
    root = Path(root)
    oc = root / 'EFI/OC'
    plists = sorted(root.rglob('*.plist'))
    for path in plists:
        plistlib.loads(path.read_bytes())
    configs = [oc / 'config.plist'] + sorted((root / 'variants').rglob('config.plist'))
    for path in configs:
        config = load_plist(path)
        check_identifiers(config)
        active = [entry for entry in config['Kernel']['Add'] if entry['Enabled']]
        names = [entry['BundlePath'] for entry in active]
        assert len(names) == len(set(names)), path
        assert len([name for name in names if 'VoodooInput.kext' in name]) <= 1, path
        for entry in active:
            bundle = oc / 'Kexts' / entry['BundlePath']
            for field in ['PlistPath', 'ExecutablePath']:
                if entry.get(field):
                    assert (bundle / entry[field]).is_file(), (path, entry['BundlePath'], field)
        validate_kext_conflicts(oc, config['Kernel']['Add'])
        for entry in config['ACPI']['Add']:
            if entry['Enabled']:
                data = (oc / 'ACPI' / entry['Path']).read_bytes()
                assert len(data) >= 36 and int.from_bytes(data[4:8], 'little') == len(data), entry['Path']
                assert sum(data) % 256 == 0, entry['Path']
        for entry in config['UEFI']['Drivers']:
            if entry['Enabled']:
                assert (oc / 'Drivers' / entry['Path']).is_file(), entry['Path']

    main = load_plist(oc / 'config.plist')
    validate_main_baseline(main, oc)
    validate_card_reader_bundles(oc)
    validate_phx_sensor_bundles(oc)
    validate_phx_cppc_bundle(oc)
    validate_dytc_50w_table(oc)
    ax210 = load_plist(root / 'variants/ax210-tahoe/config.plist')
    validate_ax210_profile(main, ax210)
    validate_ax210_bundle(oc)
    bluetooth = load_plist(root / 'variants/ax210-bluetooth-official/config.plist')
    validate_bluetooth_profile(main, bluetooth, oc)
    validate_bluetooth_bundles(oc)
    validate_opencore_binaries(root)
    check_repository_hygiene(root)
    script = (root / 'scripts/collect-input.sh').read_bytes()
    assert script.startswith(b'#!/bin/sh\n') and b'\r' not in script
    return {
        'plists_parsed': len(plists),
        'configs_validated': len(configs),
        'identity_fields_cleared': True,
        'active_references_valid': True,
        'aml_checksums_valid': True,
        'kext_conflicts_checked': True,
        'repository_hygiene_clean': True,
        'opencore_1_0_8_release_binaries_valid': True,
        'main_live_tahoe_baseline_valid': True,
        'main_wifi_and_bluetooth_enabled': True,
        'main_gpu_and_input_stack_valid': True,
        'release_tree_has_no_disabled_entries': True,
        'card_reader_rts522a_valid': True,
        'smc_phx_sensor_readonly_valid': True,
        'dytc_50w_boot_unlock_valid': True,
        'wave3_boot_args_and_sip_valid': True,
        'ax210_release_hashes_valid': True,
        'ax210_profile_wifi_only': True,
        'official_bluetooth_hashes_valid': True,
        'bluetooth_profile_isolated': True,
        'bluetooth_lilu_order_and_nvram_valid': True,
    }


if __name__ == '__main__':
    import json
    print(json.dumps(validate(Path(__file__).resolve().parents[1]), indent=2))
