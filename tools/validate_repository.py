"""Offline checks only; does not deploy EFI, access devices, or use the network."""
from pathlib import Path
from copy import deepcopy
import hashlib
import plistlib
import struct

IDENTITY_KEYS = {
    'SystemSerialNumber', 'SystemUUID', 'MLB', 'ROM', 'BoardSerialNumber',
    'ChassisSerialNumber', 'ProcessorSerialNumber', 'SystemSerial', 'SSN',
    'HW_MLB', 'HW_ROM', 'PasswordHash', 'PasswordSalt',
    'bluetoothInternalControllerInfo',
}

AX210_BUNDLE = 'AirportItlwm-Tahoe.kext'
AX210_HASHES = {
    'Contents/Info.plist': '7c40b4f5357b2285ddba9d2f650d639aed13fbb2b046fb3746be98ebaf258770',
    'Contents/MacOS/AirportItlwm': '34e757cd087673e341f070a7af801db947d8607269b2862f5933bbf81836b06c',
}

BLUETOOTH_REPLACEMENTS = {
    'IntelBluetoothFirmware-Tahoe.kext': (
        'IntelBluetoothFirmware.kext',
        'IntelBluetoothFirmware official v2.4.0; Tahoe experiment; untested locally',
    ),
    'IntelBTPatcher-Tahoe.kext': (
        'IntelBTPatcher.kext',
        'IntelBTPatcher official v2.4.0; Tahoe experiment; untested locally',
    ),
}
BLUETOOTH_HASHES = {
    'IntelBluetoothFirmware.kext/Contents/Info.plist': '11ab8f27d377b4d5d1546fa3dbb4b01b6847576fd0156f98a758b85242d5c928',
    'IntelBluetoothFirmware.kext/Contents/MacOS/IntelBluetoothFirmware': 'e2b5ae657b93c5d746acaa40652f6af96a305a892111f1dd0c8ea6a717a6c109',
    'IntelBTPatcher.kext/Contents/Info.plist': 'c452e60a4655b8189719d7cd96b0e49499cb9144e568c4990041dfd23acbe4d5',
    'IntelBTPatcher.kext/Contents/MacOS/IntelBTPatcher': 'a0f75047d3f33dcd6143bb3200a5a4ef99f163bb3435dd04757bd68547259322',
    'BlueToolFixup-Tahoe.kext/Contents/Info.plist': 'a0fcdb909add9c5201f1b188f0a8a70ded80a29f29b9b8a74960cc2aff8ed85a',
    'BlueToolFixup-Tahoe.kext/Contents/MacOS/BlueToolFixup': 'f3244382a43866138ff449b14f1e54fb069ad3e4b14cbc753858650efdbbce52',
}


def validate_bluetooth_profile(main, profile, oc):
    expected = deepcopy(main)
    for entry in expected['Kernel']['Add']:
        name = entry['BundlePath']
        if name in BLUETOOTH_REPLACEMENTS:
            assert not entry['Enabled'], 'keep the Tahoe fork disabled in the main baseline'
            entry['BundlePath'], entry['Comment'] = BLUETOOTH_REPLACEMENTS[name]
            entry['Enabled'] = True
        elif name == 'BlueToolFixup-Tahoe.kext':
            assert not entry['Enabled'], 'keep baseline Bluetooth disabled'
            entry['Enabled'] = True
    assert profile == expected, 'official Bluetooth experiment must change only the three Bluetooth entries'
    names = [e['BundlePath'] for e in profile['Kernel']['Add'] if e['Enabled']]
    bluetooth = ['IntelBluetoothFirmware.kext', 'IntelBTPatcher.kext', 'BlueToolFixup-Tahoe.kext']
    order = [names.index(name) for name in ['Lilu.kext'] + bluetooth]
    assert order == sorted(order), 'Bluetooth load order: Lilu, firmware, patcher, BlueToolFixup'
    for entry in profile['Kernel']['Add']:
        if entry['BundlePath'] in bluetooth:
            assert entry['Enabled'] and entry['Arch'] == 'x86_64'
            assert (entry['MinKernel'], entry['MaxKernel']) == ('25.0.0', '25.99.99'), 'Bluetooth experiment must stay on Darwin 25'
    lilu = plistlib.loads((oc / 'Kexts/Lilu.kext/Contents/Info.plist').read_bytes())
    assert tuple(int(part) for part in lilu['CFBundleVersion'].split('.')) >= (1, 6, 2), 'IntelBTPatcher requires Lilu 1.6.2+'
    nvram = profile['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']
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
        bundle = oc / 'Kexts' / name
        info = plistlib.loads((bundle / 'Contents/Info.plist').read_bytes())
        assert (info['CFBundleIdentifier'], info['CFBundleVersion']) == (bundle_id, version)
        if name == 'IntelBluetoothFirmware.kext':
            assert any(p.get('idVendor') == 0x8087 and p.get('idProduct') == 0x0032
                       for p in info['IOKitPersonalities'].values()), 'AX210 USB match missing'
        else:
            assert 'as.vit9696.Lilu' in info['OSBundleLibraries']
        with (bundle / 'Contents/MacOS' / info['CFBundleExecutable']).open('rb') as stream:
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
        info = plistlib.loads((oc / 'Kexts' / entry['BundlePath'] / entry['PlistPath']).read_bytes())
        bundle_id = info['CFBundleIdentifier']
        low, high = kernel_range(entry)
        for other_id, other_low, other_high in loaded:
            if max(low, other_low) <= min(high, other_high):
                assert bundle_id != other_id, ('overlapping bundle ID', bundle_id)
                assert {bundle_id, other_id} != {'com.zxystd.AirportItlwm', 'com.zxystd.itlwm'}, 'AirportItlwm/itlwm conflict'
        loaded.append((bundle_id, low, high))


def validate_ax210_profile(main, profile):
    entries = profile['Kernel']['Add']
    wifi = [e for e in entries if e['BundlePath'] == AX210_BUNDLE]
    assert len(wifi) == 1 and wifi[0]['Enabled'], 'AX210 experiment must enable exactly one Tahoe entry'
    entry = wifi[0]
    assert entry['Arch'] == 'x86_64'
    assert (entry['MinKernel'], entry['MaxKernel']) == ('25.0.0', '25.99.99'), 'Tahoe ABI must stay on Darwin 25'
    assert entry['ExecutablePath'] == 'Contents/MacOS/AirportItlwm'
    assert entry['PlistPath'] == 'Contents/Info.plist'
    baseline_wifi = [e for e in main['Kernel']['Add'] if e['BundlePath'] == AX210_BUNDLE]
    assert len(baseline_wifi) == 1 and not baseline_wifi[0]['Enabled'], 'main baseline must keep experimental Wi-Fi disabled'
    expected = deepcopy(main)
    next(e for e in expected['Kernel']['Add'] if e['BundlePath'] == AX210_BUNDLE)['Enabled'] = True
    assert profile == expected, 'AX210 experiment must change only Wi-Fi Enabled; preserve Bluetooth/security/input settings'


def validate_ax210_bundle(oc):
    bundle = oc / 'Kexts' / AX210_BUNDLE
    for relative, digest in AX210_HASHES.items():
        assert hashlib.sha256((bundle / relative).read_bytes()).hexdigest() == digest, ('AX210 release hash mismatch', relative)
    info = plistlib.loads((bundle / 'Contents/Info.plist').read_bytes())
    assert info['CFBundleIdentifier'] == 'com.zxystd.AirportItlwm'
    assert info['CFBundleVersion'] == '2.4.0'
    matches = info['IOKitPersonalities']['itlwm']['IOPCIMatch'].lower().split()
    assert '0x27258086' in matches, 'AX210 PCI ID missing'
    libraries = info['OSBundleLibraries']
    assert all(name.startswith('com.apple.') for name in libraries), 'review new third-party dependencies and load order'
    assert {'com.apple.iokit.IO80211Family', 'com.apple.iokit.IOSkywalkFamily'} <= libraries.keys()
    executable = bundle / 'Contents/MacOS' / info['CFBundleExecutable']
    with executable.open('rb') as stream:
        magic, cpu = struct.unpack('<II', stream.read(8))
    assert (magic, cpu) == (0xFEEDFACF, 0x01000007), 'expected x86_64 Mach-O'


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


def validate(root):
    oc = root / 'EFI/OC'
    plists = list(root.rglob('*.plist'))
    for path in plists:
        plistlib.loads(path.read_bytes())
    configs = [oc / 'config.plist'] + sorted((root / 'variants').rglob('config.plist'))
    for path in configs:
        config = plistlib.loads(path.read_bytes())
        check_identifiers(config)
        active = [e for e in config['Kernel']['Add'] if e['Enabled']]
        names = [e['BundlePath'] for e in active]
        assert len(names) == len(set(names)), path
        assert len([n for n in names if 'VoodooInput.kext' in n]) <= 1, path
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

    main = plistlib.loads((oc / 'config.plist').read_bytes())
    ax210 = plistlib.loads((root / 'variants/ax210-tahoe/config.plist').read_bytes())
    validate_ax210_profile(main, ax210)
    validate_ax210_bundle(oc)
    bluetooth = plistlib.loads((root / 'variants/ax210-bluetooth-official/config.plist').read_bytes())
    validate_bluetooth_profile(main, bluetooth, oc)
    validate_bluetooth_bundles(oc)
    active_names = [e['BundlePath'] for e in main['Kernel']['Add'] if e['Enabled']]
    assert 'VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Keyboard.kext' in active_names
    assert 'VoodooI2CHID.kext' in active_names
    assert 'VoodooI2C.kext/Contents/PlugIns/VoodooInput.kext' in active_names
    assert 'VoodooI2C.kext/Contents/PlugIns/VoodooGPIO.kext' not in active_names
    assert active_names.index('VoodooI2C.kext/Contents/PlugIns/VoodooI2CServices.kext') < active_names.index('VoodooI2C.kext')
    assert active_names.index('VoodooI2C.kext') < active_names.index('VoodooI2CHID.kext')
    assert active_names.index('VoodooPS2Controller.kext') < active_names.index('VoodooPS2Controller.kext/Contents/PlugIns/VoodooPS2Keyboard.kext')
    args = main['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']['boot-args'].split()
    assert args.count('-vi2c-force-polling') == 1
    patches = [p for p in main['ACPI']['Patch'] if p['Enabled']]
    assert len(patches) == 1
    patch = patches[0]
    assert patch['TableSignature'] == b'DSDT' and patch['Count'] == 1
    assert len(patch['Find']) == len(patch['Replace']) == 33
    assert patch['Find'][2:6] == b'_STA' and patch['Replace'][2:6] == b'XSTA'
    assert patch['Find'][:2] + patch['Find'][6:] == patch['Replace'][:2] + patch['Replace'][6:]
    assert any(e['Enabled'] and e['Path'] == 'SSDT-TPDF.aml' for e in main['ACPI']['Add'])
    assert not any(e['Enabled'] and e['Path'] == 'SSDT-XOSI.aml' for e in main['ACPI']['Add'])
    script = (root / 'scripts/collect-input.sh').read_bytes()
    assert script.startswith(b'#!/bin/sh\n') and b'\r' not in script
    for path in root.rglob('*'):
        if not path.is_file() or '.git' in path.relative_to(root).parts:
            continue
        name = path.name.lower()
        assert not name.startswith(('opencore-', 'dsdt', 'config.before-')), str(path)
        assert path.suffix.lower() not in {'.dmg', '.chunklist', '.iso', '.jpg', '.jpeg'}, str(path)
        assert not any(part.startswith(('hackintosh-diagnostics-', 'input-diagnostics-')) for part in path.relative_to(root).parts), str(path)
    return {'plists_parsed': len(plists), 'configs_validated': len(configs), 'identity_fields_cleared': True, 'active_references_valid': True, 'aml_checksums_valid': True, 'kext_conflicts_checked': True, 'ax210_release_hashes_valid': True, 'ax210_profile_wifi_only': True, 'official_bluetooth_hashes_valid': True, 'bluetooth_profile_isolated': True, 'bluetooth_lilu_order_and_nvram_valid': True}


if __name__ == '__main__':
    import json
    print(json.dumps(validate(Path(__file__).resolve().parents[1]), indent=2))
