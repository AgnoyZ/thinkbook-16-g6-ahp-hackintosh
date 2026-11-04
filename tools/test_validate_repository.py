"""Regression checks for the AX210 experiment's isolation and load conflicts."""
from copy import deepcopy
from pathlib import Path
import plistlib
import tempfile
import unittest

from validate_repository import (
    AX210_BUNDLE, kernel_range, validate_ax210_bundle,
    validate_ax210_profile, validate_kext_conflicts,
    validate_bluetooth_bundles, validate_bluetooth_profile,
)

ROOT = Path(__file__).resolve().parents[1]


class AX210ValidationTests(unittest.TestCase):
    def setUp(self):
        self.main = plistlib.loads((ROOT / 'EFI/OC/config.plist').read_bytes())
        self.profile = plistlib.loads((ROOT / 'variants/ax210-tahoe/config.plist').read_bytes())

    def wifi(self):
        return next(e for e in self.profile['Kernel']['Add'] if e['BundlePath'] == AX210_BUNDLE)

    def test_profile_and_pinned_release(self):
        validate_ax210_profile(self.main, self.profile)
        validate_ax210_bundle(ROOT / 'EFI/OC')

    def test_rejects_wrong_os_range(self):
        self.wifi()['MinKernel'] = '24.0.0'
        with self.assertRaisesRegex(AssertionError, 'Tahoe ABI'):
            validate_ax210_profile(self.main, self.profile)

    def test_rejects_security_drift(self):
        self.profile['Misc']['Security']['SecureBootModel'] = 'Default'
        with self.assertRaisesRegex(AssertionError, 'only Wi-Fi Enabled'):
            validate_ax210_profile(self.main, self.profile)

    def test_rejects_bluetooth_enabled(self):
        entry = next(e for e in self.profile['Kernel']['Add'] if e['BundlePath'] == 'IntelBluetoothFirmware-Tahoe.kext')
        entry['Enabled'] = True
        with self.assertRaisesRegex(AssertionError, 'only Wi-Fi Enabled'):
            validate_ax210_profile(self.main, self.profile)

    def test_rejects_reversed_range(self):
        entry = deepcopy(self.wifi())
        entry['MinKernel'] = '26.0.0'
        with self.assertRaises(AssertionError):
            kernel_range(entry)

    def test_duplicate_id_detected_across_different_folder_names(self):
        old = deepcopy(self.wifi())
        old['BundlePath'] = 'AirportItlwm.kext'
        with self.assertRaisesRegex(AssertionError, 'overlapping bundle ID'):
            validate_kext_conflicts(ROOT / 'EFI/OC', [self.wifi(), old])
        old['MinKernel'], old['MaxKernel'] = '23.0.0', '23.99.99'
        validate_kext_conflicts(ROOT / 'EFI/OC', [self.wifi(), old])

    def test_airport_and_standalone_itlwm_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            entries = []
            for name, bundle_id in [('airport.kext', 'com.zxystd.AirportItlwm'), ('renamed.kext', 'com.zxystd.itlwm')]:
                info = oc / 'Kexts' / name / 'Contents/Info.plist'
                info.parent.mkdir(parents=True)
                info.write_bytes(plistlib.dumps({'CFBundleIdentifier': bundle_id}))
                entry = deepcopy(self.wifi())
                entry['BundlePath'] = name
                entries.append(entry)
            with self.assertRaisesRegex(AssertionError, 'AirportItlwm/itlwm conflict'):
                validate_kext_conflicts(oc, entries)

    def test_rejects_corrupted_binary(self):
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            bundle = oc / 'Kexts' / AX210_BUNDLE
            (bundle / 'Contents/MacOS').mkdir(parents=True)
            (bundle / 'Contents/Info.plist').write_bytes((ROOT / 'EFI/OC/Kexts' / AX210_BUNDLE / 'Contents/Info.plist').read_bytes())
            (bundle / 'Contents/MacOS/AirportItlwm').write_bytes(b'corrupted')
            with self.assertRaisesRegex(AssertionError, 'release hash mismatch'):
                validate_ax210_bundle(oc)


class OfficialBluetoothValidationTests(unittest.TestCase):
    def setUp(self):
        self.oc = ROOT / 'EFI/OC'
        self.main = plistlib.loads((self.oc / 'config.plist').read_bytes())
        self.profile = plistlib.loads((ROOT / 'variants/ax210-bluetooth-official/config.plist').read_bytes())

    def test_official_profile_and_pinned_bundles(self):
        validate_bluetooth_profile(self.main, self.profile, self.oc)
        validate_bluetooth_bundles(self.oc)
        validate_kext_conflicts(self.oc, self.profile['Kernel']['Add'])

    def test_rejects_simultaneous_wifi_enable(self):
        next(e for e in self.profile['Kernel']['Add'] if e['BundlePath'] == AX210_BUNDLE)['Enabled'] = True
        with self.assertRaisesRegex(AssertionError, 'only the three Bluetooth entries'):
            validate_bluetooth_profile(self.main, self.profile, self.oc)

    def test_rejects_security_change(self):
        self.profile['Misc']['Security']['SecureBootModel'] = 'Default'
        with self.assertRaisesRegex(AssertionError, 'only the three Bluetooth entries'):
            validate_bluetooth_profile(self.main, self.profile, self.oc)

    def test_rejects_wrong_kernel_range(self):
        next(e for e in self.profile['Kernel']['Add'] if e['BundlePath'] == 'IntelBTPatcher.kext')['MinKernel'] = '23.0.0'
        with self.assertRaises(AssertionError):
            validate_bluetooth_profile(self.main, self.profile, self.oc)

    def test_rejects_fork_and_official_firmware_loaded_together(self):
        fork = deepcopy(next(e for e in self.main['Kernel']['Add'] if e['BundlePath'] == 'IntelBluetoothFirmware-Tahoe.kext'))
        fork['Enabled'] = True
        with self.assertRaisesRegex(AssertionError, 'overlapping bundle ID'):
            validate_kext_conflicts(self.oc, self.profile['Kernel']['Add'] + [fork])

    def test_rejects_two_bluetool_versions(self):
        next(e for e in self.profile['Kernel']['Add'] if e['BundlePath'] == 'BlueToolFixup.kext')['Enabled'] = True
        with self.assertRaisesRegex(AssertionError, 'overlapping bundle ID'):
            validate_kext_conflicts(self.oc, self.profile['Kernel']['Add'])

    def test_rejects_loading_before_lilu(self):
        entries = self.profile['Kernel']['Add']
        index = next(i for i, e in enumerate(entries) if e['BundlePath'] == 'IntelBTPatcher.kext')
        entries.insert(0, entries.pop(index))
        with self.assertRaises(AssertionError):
            validate_bluetooth_profile(self.main, self.profile, self.oc)

    def test_rejects_invalid_controller_nvram_length(self):
        for config in [self.main, self.profile]:
            config['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']['bluetoothInternalControllerInfo'] = b'\0' * 13
        with self.assertRaisesRegex(AssertionError, '14 zero bytes'):
            validate_bluetooth_profile(self.main, self.profile, self.oc)


if __name__ == '__main__':
    unittest.main()
