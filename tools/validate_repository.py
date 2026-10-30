"""Offline checks only; does not deploy EFI, access devices, or use the network."""
from pathlib import Path
import plistlib

IDENTITY_KEYS = {
    'SystemSerialNumber', 'SystemUUID', 'MLB', 'ROM', 'BoardSerialNumber',
    'ChassisSerialNumber', 'ProcessorSerialNumber', 'SystemSerial', 'SSN',
    'HW_MLB', 'HW_ROM', 'PasswordHash', 'PasswordSalt',
    'bluetoothInternalControllerInfo',
}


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
        for entry in config['ACPI']['Add']:
            if entry['Enabled']:
                data = (oc / 'ACPI' / entry['Path']).read_bytes()
                assert len(data) >= 36 and int.from_bytes(data[4:8], 'little') == len(data), entry['Path']
                assert sum(data) % 256 == 0, entry['Path']
        for entry in config['UEFI']['Drivers']:
            if entry['Enabled']:
                assert (oc / 'Drivers' / entry['Path']).is_file(), entry['Path']

    main = plistlib.loads((oc / 'config.plist').read_bytes())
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
    return {'plists_parsed': len(plists), 'configs_validated': len(configs), 'identity_fields_cleared': True, 'active_references_valid': True, 'aml_checksums_valid': True}


if __name__ == '__main__':
    import json
    print(json.dumps(validate(Path(__file__).resolve().parents[1]), indent=2))
