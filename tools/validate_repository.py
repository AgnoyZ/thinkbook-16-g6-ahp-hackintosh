"""Offline checks only; does not deploy EFI, access devices, or use the network."""
from pathlib import Path
import hashlib
import plistlib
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

OPENCORE_HASHES = {
    'EFI/BOOT/BOOTx64.efi': '7b26e33bfd84fbc5025fcb16994f7eda3224d15edcfc004d71c8761e08a766fd',
    'EFI/OC/OpenCore.efi': '11ba0b763d765fb82187214d1fa2ee5a9330f851461c12e34d532b7b91097875',
}

TAHOE_BLUETOOTH = (
    'IntelBluetoothFirmware-Tahoe.kext',
    'IntelBTPatcher-Tahoe.kext',
    'BlueToolFixup-Tahoe.kext',
)

MAIN_BUNDLES = {
    'Lilu.kext': ('as.vit9696.Lilu', '1.7.3'),
    'NMTrust.kext': ('com.nullarc.NMTrust', '1.0.0'),
    'VirtualSMC.kext': ('as.vit9696.VirtualSMC', '1.3.9'),
    'PhxBringup.kext': ('org.drip.PhxBringup', '1.0.0'),
    'PhxCPPC.kext': ('org.drip.PhxCPPC', '1.0.2'),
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
    'PhxBringup.kext': ('25.0.0', ''),
    'PhxCPPC.kext': ('25.0.0', ''),
    'SimpleHDA.kext': TAHOE_RANGE,
    'ThinkBookPanelEDID.kext': TAHOE_RANGE,
    AX210_BUNDLE: TAHOE_RANGE,
    'IntelBluetoothFirmware-Tahoe.kext': TAHOE_RANGE,
    'IntelBTPatcher-Tahoe.kext': TAHOE_RANGE,
    'BlueToolFixup-Tahoe.kext': TAHOE_RANGE,
    BTLE_FIXUP_BUNDLE: TAHOE_RANGE,
    FORBIDDEN_WIFI_BUNDLE: TAHOE_RANGE,
}

MAIN_ACPI = {
    'SSDT-PLUG-ALT.aml', 'SSDT-PNLF.aml', 'SSDT-USBX.aml',
    'SSDT-EC-ThinkBook.aml', 'SSDT-TPDF.aml', 'SSDT-BFCOPY.aml',
}

S5_FIND = bytes.fromhex('700150574445')
S5_REPLACE = bytes.fromhex('700050574445')
TPDF_FIND = bytes.fromhex('14205f53544100a0157b929554504f530a6093545049440a0600a40a0fa103a400')
TPDF_REPLACE = bytes.fromhex('14205853544100a0157b929554504f530a6093545049440a0600a40a0fa103a400')
BFCOPY_FIND = bytes.fromhex('14344d4f564509')
BFCOPY_REPLACE = bytes.fromhex('1434584f564509')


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
    old_wifi = require_disabled(entries, AX210_BUNDLE)
    assert old_wifi['Arch'] == 'x86_64'
    assert_tahoe_range(old_wifi)

    wifi = require_enabled(entries, FORBIDDEN_WIFI_BUNDLE)
    assert wifi['Arch'] == 'x86_64'
    assert_tahoe_range(wifi)
    assert wifi['PlistPath'] == 'Contents/Info.plist'
    assert wifi['ExecutablePath'] == 'Contents/MacOS/ForbiddenItlwm'

    for name in ('IntelBluetoothFirmware-Tahoe.kext', 'BlueToolFixup-Tahoe.kext', BTLE_FIXUP_BUNDLE):
        entry = require_enabled(entries, name)
        assert entry['Arch'] == 'x86_64'
        assert_tahoe_range(entry)
    patcher = require_disabled(entries, 'IntelBTPatcher-Tahoe.kext')
    assert patcher['Arch'] == 'x86_64'
    assert_tahoe_range(patcher)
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

    for name, (bundle_id, version) in MAIN_BUNDLES.items():
        entry = require_enabled(entries, name)
        info = bundle_info(oc, name)
        assert (info['CFBundleIdentifier'], info['CFBundleVersion']) == (bundle_id, version), (name, info['CFBundleIdentifier'], info['CFBundleVersion'])
    for name, expected_range in MAIN_TAHOE_RANGES.items():
        assert (entries[name]['MinKernel'], entries[name]['MaxKernel']) == expected_range, (name, entries[name]['MinKernel'], entries[name]['MaxKernel'])

    require_disabled(entries, 'UTBDefault.kext')
    require_disabled(entries, 'VoodooI2C.kext/Contents/PlugIns/VoodooGPIO.kext')
    require_disabled(entries, 'VoodooPS2Controller.kext/Contents/PlugIns/VoodooInput.kext')
    assert len([name for name in active if name.endswith('VoodooInput.kext')]) == 1, 'exactly one VoodooInput must be enabled'
    assert active.index('VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext') < active.index('VoodooI2C.kext') < active.index('VoodooI2CHID.kext')
    assert active.index('VoodooPS2Controller.kext') < active.index('VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Keyboard.kext')

    drivers = [entry['Path'] for entry in main['UEFI']['Drivers'] if entry['Enabled']]
    assert set(drivers) == {'HfsPlus.efi', 'OpenRuntime.efi', 'OpenCanopy.efi', 'ResetNvramEntry.efi'}, drivers

    acpi = [entry['Path'] for entry in main['ACPI']['Add'] if entry['Enabled']]
    assert set(acpi) == MAIN_ACPI, acpi
    assert 'SSDT-XOSI.aml' not in acpi

    patches = [patch for patch in main['ACPI']['Patch'] if patch['Enabled']]
    assert len(patches) == 3, 'expected the three verified DSDT patches'
    by_find = {patch['Find']: patch for patch in patches}
    for patch in patches:
        assert patch['TableSignature'] == b'DSDT' and patch['Count'] == 1
    s5 = by_find[S5_FIND]
    assert s5['Replace'] == S5_REPLACE
    tpdf = by_find[TPDF_FIND]
    assert tpdf['Replace'] == TPDF_REPLACE
    assert len(tpdf['Find']) == len(tpdf['Replace']) == 33
    assert tpdf['Find'][2:6] == b'_STA' and tpdf['Replace'][2:6] == b'XSTA'
    assert tpdf['Find'][:2] + tpdf['Find'][6:] == tpdf['Replace'][:2] + tpdf['Replace'][6:]
    bfcopy = by_find[BFCOPY_FIND]
    assert bfcopy['Replace'] == BFCOPY_REPLACE

    args = main['NVRAM']['Add'][NVRAM_GUID]['boot-args'].split()
    assert args.count('-vi2c-force-polling') == 1
    assert args.count('-btleadv') == 1, 'BTLEAdvFixup boot-arg must be present exactly once'
    for argument in ('alcid=11', 'phx780m=1', 'phx_uma_vram=2'):
        assert argument in args, argument
    require_enabled(entries, 'NMTrust.kext')
    require_disabled(entries, 'AMFIPass.kext')
    assert active.index('Lilu.kext') < active.index('NMTrust.kext'), 'NMTrust must load after Lilu'
    for forbidden in ('amfi=0x80', 'amfi_get_out_of_my_way=0x1', 'amfi_get_out_of_my_way=1', '-amfipassbeta'):
        assert forbidden not in args, f'AMFI bypass boot-arg must be absent under NMTrust: {forbidden}'

    properties = main['DeviceProperties']['Add']
    gpu = properties['PciRoot(0x0)/Pci(0x8,0x1)/Pci(0x0,0x0)']
    assert gpu['phx-edid'][:8] == b'\x00\xff\xff\xff\xff\xff\xff\x00'
    assert gpu['phx-edid'][12:16] == b'\x00' * 4, 'panel EDID serial must be zero'
    assert properties['PciRoot(0x0)/Pci(0x8,0x1)/Pci(0x0,0x6)']['layout-id'] == 11
    assert properties['PciRoot(0x1)/Pci(0x8,0x1)/Pci(0x0,0x0)']['phx-legacy-boot']

    assert main['Misc']['Boot']['PickerMode'] == 'External'
    assert main['Misc']['Boot']['Timeout'] == 3
    assert main['UEFI']['Output']['UIScale'] == 1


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
        assert hashlib.sha256((root / relative).read_bytes()).hexdigest() == digest, ('OpenCore 1.0.8 DEBUG hash mismatch', relative)
    assert (root / 'EFI/BOOT/BOOTx64.efi').is_file()
    assert 'BOOT' in {path.name for path in (root / 'EFI').iterdir()}, 'EFI/BOOT casing must remain uppercase'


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
        'opencore_1_0_8_debug_binaries_valid': True,
        'main_live_tahoe_baseline_valid': True,
        'main_wifi_and_bluetooth_enabled': True,
        'main_gpu_and_input_stack_valid': True,
        'ax210_release_hashes_valid': True,
        'ax210_profile_wifi_only': True,
        'official_bluetooth_hashes_valid': True,
        'bluetooth_profile_isolated': True,
        'bluetooth_lilu_order_and_nvram_valid': True,
    }


if __name__ == '__main__':
    import json
    print(json.dumps(validate(Path(__file__).resolve().parents[1]), indent=2))
