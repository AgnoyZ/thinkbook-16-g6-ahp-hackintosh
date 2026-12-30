"""Regression checks for the live baseline, AX210 profiles and repository hygiene."""
from copy import deepcopy
from pathlib import Path
import plistlib
import shutil
import tempfile
import unittest

from validate_repository import (
    AX210_BUNDLE, DYTC_DINI_FIND, DYTC_Q3E_FIND, DYTC_Q3E_REPLACE, FORBIDDEN_WIFI_BUNDLE,
    SMC_PHX_SENSOR_BUNDLE,
    WAVE3_BOOT_ARGS, WAVE3_CSR_ACTIVE_CONFIG,
    check_identifiers, check_repository_hygiene, kernel_range,
    validate, validate_ax210_bundle, validate_ax210_profile,
    validate_bluetooth_bundles, validate_bluetooth_profile, validate_card_reader_bundles,
    validate_dytc_50w_table, validate_kext_conflicts, validate_main_baseline, validate_phx_cppc_bundle,
    validate_phx_sensor_bundles,
)

ROOT = Path(__file__).resolve().parents[1]


def write_kext(oc, name, bundle_id):
    info = Path(oc) / 'Kexts' / name / 'Contents/Info.plist'
    info.parent.mkdir(parents=True, exist_ok=True)
    info.write_bytes(plistlib.dumps({'CFBundleIdentifier': bundle_id}))


class RepositoryBaselineTests(unittest.TestCase):
    def setUp(self):
        self.oc = ROOT / 'EFI/OC'
        self.main = plistlib.loads((self.oc / 'config.plist').read_bytes())

    def test_main_baseline(self):
        validate_main_baseline(self.main, self.oc)

    def test_repository_validation_summary(self):
        summary = validate(ROOT)
        self.assertTrue(summary['main_live_tahoe_baseline_valid'])
        self.assertTrue(summary['main_wifi_and_bluetooth_enabled'])
        self.assertTrue(summary['repository_hygiene_clean'])

    def test_rejects_identity_leak_in_main(self):
        config = deepcopy(self.main)
        config['PlatformInfo']['Generic']['SystemSerialNumber'] = 'LEAK'
        with self.assertRaises(AssertionError):
            check_identifiers(config)

    def test_rejects_identity_leak_in_variant(self):
        config = plistlib.loads((ROOT / 'variants/ax210-tahoe/config.plist').read_bytes())
        config['PlatformInfo']['Generic']['MLB'] = 'LEAK'
        with self.assertRaises(AssertionError):
            check_identifiers(config)

    def test_main_baseline_rejects_disabled_wifi(self):
        config = deepcopy(self.main)
        next(e for e in config['Kernel']['Add'] if e['BundlePath'] == FORBIDDEN_WIFI_BUNDLE)['Enabled'] = False
        with self.assertRaises(AssertionError):
            validate_main_baseline(config, self.oc)

    def test_main_baseline_rejects_missing_acpi_patch(self):
        config = deepcopy(self.main)
        config['ACPI']['Patch'] = [p for p in config['ACPI']['Patch'] if p['Enabled']][:1]
        with self.assertRaises(AssertionError):
            validate_main_baseline(config, self.oc)

    def test_main_baseline_requires_dytc_dini_patch(self):
        config = deepcopy(self.main)
        config['ACPI']['Patch'] = [p for p in config['ACPI']['Patch'] if p['Find'] != DYTC_DINI_FIND]
        with self.assertRaises(AssertionError):
            validate_main_baseline(config, self.oc)

    def test_main_baseline_rejects_retired_q3e_patch(self):
        config = deepcopy(self.main)
        entry = next(p for p in config['ACPI']['Patch'] if p['Find'] == DYTC_DINI_FIND)
        entry['Find'] = DYTC_Q3E_FIND
        entry['Replace'] = DYTC_Q3E_REPLACE
        with self.assertRaisesRegex(AssertionError, '_Q3E rename patch must not ship'):
            validate_main_baseline(config, self.oc)

    def test_main_baseline_requires_dytc_ssdt(self):
        config = deepcopy(self.main)
        config['ACPI']['Add'] = [e for e in config['ACPI']['Add'] if e['Path'] != 'SSDT-DYTC-50W.aml']
        with self.assertRaises(AssertionError):
            validate_main_baseline(config, self.oc)

    def test_dytc_50w_table_is_consistent(self):
        validate_dytc_50w_table(self.oc)

    def test_dytc_50w_table_pins_clean_pre_alib_blob(self):
        """Item 267: pin the 355-byte pre-ALIB table and reject PLVL/ALIB reintroduction."""
        from validate_repository import DYTC_50W_AML_SHA256, DYTC_50W_AML_SIZE
        self.assertEqual(DYTC_50W_AML_SIZE, 355)
        self.assertEqual(
            DYTC_50W_AML_SHA256,
            '820a095aed7c0d5b687fdf294e04b4a4099bc05922f996bf87e0531ba9dcec70')
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            (oc / 'ACPI').mkdir(parents=True)
            for name in ('SSDT-DYTC-50W.dsl', 'SSDT-DYTC-50W.aml'):
                shutil.copy(self.oc / 'ACPI' / name, oc / 'ACPI' / name)
            validate_dytc_50w_table(oc)
            aml = oc / 'ACPI/SSDT-DYTC-50W.aml'
            data = aml.read_bytes()
            aml.write_bytes(data + b'ALIB')
            with self.assertRaisesRegex(AssertionError, 'must not carry the removed ALIB'):
                validate_dytc_50w_table(oc)
            aml.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
            with self.assertRaisesRegex(AssertionError, 'hash drifted'):
                validate_dytc_50w_table(oc)
            aml.write_bytes(data)
            dsl = oc / 'ACPI/SSDT-DYTC-50W.dsl'
            source = dsl.read_text(encoding='utf-8')
            dsl.write_text(source.replace(
                'Method (DINI, 0, Serialized)',
                'Name (PLVL, Buffer (0x11) {})\n        Method (DINI, 0, Serialized)'), encoding='utf-8')
            with self.assertRaisesRegex(AssertionError, 'must not declare or call the removed PLVL'):
                validate_dytc_50w_table(oc)

    def test_main_baseline_rejects_disabled_kernel_entry(self):
        config = deepcopy(self.main)
        entry = deepcopy(next(e for e in config['Kernel']['Add'] if e['BundlePath'] == 'Lilu.kext'))
        entry['BundlePath'] = 'ProbeOnly.kext'
        entry['Enabled'] = False
        config['Kernel']['Add'].append(entry)
        with self.assertRaisesRegex(AssertionError, 'disabled kernel entries'):
            validate_main_baseline(config, self.oc)

    def test_main_baseline_rejects_retired_kernel_entry(self):
        config = deepcopy(self.main)
        entry = deepcopy(next(e for e in config['Kernel']['Add'] if e['BundlePath'] == 'Lilu.kext'))
        entry['BundlePath'] = 'AMFIPass.kext'
        config['Kernel']['Add'].append(entry)
        with self.assertRaisesRegex(AssertionError, 'retired kernel entry'):
            validate_main_baseline(config, self.oc)

    def test_main_baseline_rejects_debug_logging(self):
        for field, value in (('Target', 65), ('AppleDebug', True), ('ApplePanic', True)):
            with self.subTest(field=field):
                config = deepcopy(self.main)
                config['Misc']['Debug'][field] = value
                with self.assertRaises(AssertionError):
                    validate_main_baseline(config, self.oc)

    def test_main_baseline_rejects_legacy_gpu_property(self):
        config = deepcopy(self.main)
        config['DeviceProperties']['Add']['PciRoot(0x1)/Pci(0x8,0x1)/Pci(0x0,0x0)'] = {'phx-legacy-boot': b'\x01'}
        with self.assertRaisesRegex(AssertionError, 'phx-legacy-boot'):
            validate_main_baseline(config, self.oc)

    def test_card_reader_bundles_are_pinned(self):
        validate_card_reader_bundles(self.oc)
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            source = self.oc / 'Kexts'
            shutil.copytree(source / 'RealtekCardReader.kext', oc / 'Kexts/RealtekCardReader.kext')
            shutil.copytree(source / 'RealtekCardReaderFriend.kext', oc / 'Kexts/RealtekCardReaderFriend.kext')
            validate_card_reader_bundles(oc)
            (oc / 'Kexts/RealtekCardReaderFriend.kext/Contents/MacOS/RealtekCardReaderFriend').write_bytes(b'x')
            with self.assertRaisesRegex(AssertionError, 'release hash mismatch'):
                validate_card_reader_bundles(oc)

    def test_main_baseline_rejects_phxdebug(self):
        config = deepcopy(self.main)
        nvram = config['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']
        nvram['boot-args'] = WAVE3_BOOT_ARGS.replace(' -vi2c-force-polling', ' -vi2c-force-polling phxdebug=1')
        with self.assertRaises(AssertionError):
            validate_main_baseline(config, self.oc)

    def test_main_baseline_rejects_broad_sip(self):
        config = deepcopy(self.main)
        config['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']['csr-active-config'] = b'\x7f\x08\x00\x00'
        with self.assertRaises(AssertionError):
            validate_main_baseline(config, self.oc)
        config = deepcopy(self.main)
        config['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']['csr-active-config'] = WAVE3_CSR_ACTIVE_CONFIG
        config['NVRAM']['Delete']['7C436110-AB2A-4BBB-A880-FE41995C9F82'].remove('csr-active-config')
        with self.assertRaisesRegex(AssertionError, 'NVRAM Delete'):
            validate_main_baseline(config, self.oc)

    def test_main_baseline_rejects_misordered_sensor(self):
        config = deepcopy(self.main)
        entries = config['Kernel']['Add']
        index = next(i for i, e in enumerate(entries) if e['BundlePath'] == SMC_PHX_SENSOR_BUNDLE)
        entries.append(entries.pop(index))
        with self.assertRaisesRegex(AssertionError, 'SMCPhxSensor must load after VirtualSMC'):
            validate_main_baseline(config, self.oc)

    def test_phx_sensor_bundles_are_pinned(self):
        validate_phx_sensor_bundles(self.oc)
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            shutil.copytree(self.oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE, oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE)
            shutil.copytree(self.oc / 'Kexts/PhxBringup.kext', oc / 'Kexts/PhxBringup.kext')
            validate_phx_sensor_bundles(oc)
            (oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE / 'Contents/MacOS/SMCPhxSensor').write_bytes(b'x')
            with self.assertRaisesRegex(AssertionError, 'SMCPhxSensor live-verified hash mismatch'):
                validate_phx_sensor_bundles(oc)

    def test_phx_sensor_1_2_1_is_pinned(self):
        """Wave 14C: SMCPhxSensor 1.2.1 adds GPU power/fan keys on the read-only contract."""
        from validate_repository import SMC_PHX_SENSOR_HASHES, SMC_PHX_SENSOR_KEYS
        self.assertEqual(
            SMC_PHX_SENSOR_HASHES['SMCPhxSensor.kext/Contents/MacOS/SMCPhxSensor'],
            'fd81cfe39e1515c022e1d2185710d01f9f8333095001e66a3dd32929f2284588',
        )
        self.assertEqual(
            SMC_PHX_SENSOR_HASHES['SMCPhxSensor.kext/Contents/Info.plist'],
            '1b5d7537edb4f3e8d14603f1fac321c39b63670e2e55a75325157334ab7eeef2',
        )
        for key in (b'TG0D', b'TG0P', b'PCPG', b'PG0R'):
            self.assertIn(key, SMC_PHX_SENSOR_KEYS)
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            shutil.copytree(self.oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE, oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE)
            shutil.copytree(self.oc / 'Kexts/PhxBringup.kext', oc / 'Kexts/PhxBringup.kext')
            validate_phx_sensor_bundles(oc)
            info = oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE / 'Contents/Info.plist'
            original = info.read_bytes()
            info.write_bytes(original.replace(b'<string>1.2.1</string>', b'<string>1.2.0</string>'))
            with self.assertRaises(AssertionError):
                validate_phx_sensor_bundles(oc)

    def test_phx_cppc_1_0_4_is_pinned(self):
        """Pin the live-verified Zero-Daemon PhxCPPC build and rescue switches."""
        from validate_repository import (
            PHX_CPPC_CACHE_MARKER, PHX_CPPC_DYTC_MODE_MARKER, PHX_CPPC_HASHES,
            PHX_CPPC_PMF_SYMBOLS, PHX_CPPC_UUID_BYTES,
        )
        self.assertEqual(
            PHX_CPPC_HASHES['PhxCPPC.kext/Contents/MacOS/PhxCPPC'],
            '2232f53f176bd0de059b7f7f7316ef2b43316eed1d608626cdf24743330a2bce',
        )
        self.assertEqual(PHX_CPPC_UUID_BYTES.hex().upper(), '4A5E4140823F3FEE86449B7F8A9AAF40')
        self.assertEqual(PHX_CPPC_DYTC_MODE_MARKER, b'DUPF')
        self.assertEqual(len(PHX_CPPC_PMF_SYMBOLS), 6)
        self.assertIn(b'5000 ms', PHX_CPPC_CACHE_MARKER)
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            shutil.copytree(self.oc / 'Kexts/PhxCPPC.kext', oc / 'Kexts/PhxCPPC.kext')
            validate_phx_cppc_bundle(oc)
            binary = oc / 'Kexts/PhxCPPC.kext/Contents/MacOS/PhxCPPC'
            binary.write_bytes(binary.read_bytes() + b'\0')
            with self.assertRaisesRegex(AssertionError, 'PhxCPPC live-verified hash mismatch'):
                validate_phx_cppc_bundle(oc)

    def test_phx_bringup_binary_is_pinned(self):
        from validate_repository import PHX_BRINGUP_BINARY_SHA256, PHX_BRINGUP_THROTTLER_SYMBOLS
        self.assertEqual(
            PHX_BRINGUP_BINARY_SHA256,
            '2b45df32c00ca08e6c878ef3a319da2c5e7c4e51807a1939fa4fe337a6faa571',
        )
        self.assertEqual(len(PHX_BRINGUP_THROTTLER_SYMBOLS), 5)
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            shutil.copytree(self.oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE, oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE)
            shutil.copytree(self.oc / 'Kexts/PhxBringup.kext', oc / 'Kexts/PhxBringup.kext')
            validate_phx_sensor_bundles(oc)
            bringup = oc / 'Kexts/PhxBringup.kext/Contents/MacOS/PhxBringup'
            bringup.write_bytes(bringup.read_bytes() + b'\0')
            with self.assertRaisesRegex(AssertionError, 'PhxBringup binary drifted'):
                validate_phx_sensor_bundles(oc)

    def test_phx_bringup_zero_daemon_is_pinned(self):
        """Pin the live-verified Zero-Daemon PhxBringup payload and VCN contract."""
        from validate_repository import (
            PHX_BRINGUP_LOG_RING_SYMBOLS, PHX_BRINGUP_PREPARE_RANGE_SYMBOL,
            PHX_BRINGUP_REFUSAL_MARKERS, PHX_BRINGUP_STT_SYMBOLS, PHX_BRINGUP_UUID_BYTES, PHX_BRINGUP_VCN_MARKERS,
        )
        self.assertEqual(PHX_BRINGUP_UUID_BYTES.hex().upper(), '1960EE007D8137678163CD87DF22F9B0')
        self.assertEqual(len(PHX_BRINGUP_STT_SYMBOLS), 9)
        self.assertEqual(len(PHX_BRINGUP_LOG_RING_SYMBOLS), 3)
        self.assertEqual(len(PHX_BRINGUP_REFUSAL_MARKERS), 4)
        self.assertEqual(len(PHX_BRINGUP_VCN_MARKERS), 3)
        self.assertEqual(PHX_BRINGUP_PREPARE_RANGE_SYMBOL, b'__ZN3phx2vm5Space12prepareRangeEyyj')
        image = (self.oc / 'Kexts/PhxBringup.kext/Contents/MacOS/PhxBringup').read_bytes()
        self.assertEqual(image.count(PHX_BRINGUP_UUID_BYTES), 1)
        for symbol in PHX_BRINGUP_STT_SYMBOLS:
            self.assertIn(symbol, image)
        for symbol in PHX_BRINGUP_LOG_RING_SYMBOLS:
            self.assertIn(symbol, image)
        for marker in PHX_BRINGUP_REFUSAL_MARKERS:
            self.assertIn(marker, image)
        for marker in PHX_BRINGUP_VCN_MARKERS:
            self.assertIn(marker, image)
        self.assertIn(PHX_BRINGUP_PREPARE_RANGE_SYMBOL, image)
        self.assertNotIn(b'powerLimitApply', image)
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            shutil.copytree(self.oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE, oc / 'Kexts' / SMC_PHX_SENSOR_BUNDLE)
            shutil.copytree(self.oc / 'Kexts/PhxBringup.kext', oc / 'Kexts/PhxBringup.kext')
            bringup = oc / 'Kexts/PhxBringup.kext/Contents/MacOS/PhxBringup'
            data = bringup.read_bytes()
            bringup.write_bytes(data.replace(PHX_BRINGUP_UUID_BYTES, b'\0' * len(PHX_BRINGUP_UUID_BYTES)))
            with self.assertRaisesRegex(AssertionError, 'PhxBringup binary drifted'):
                validate_phx_sensor_bundles(oc)
            bringup.write_bytes(data)


class RepositoryHygieneTests(unittest.TestCase):
    def test_accepts_clean_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'EFI/OC/ACPI').mkdir(parents=True)
            (root / 'EFI/OC/ACPI/SSDT-PNLF.aml').write_bytes(b'clean')
            check_repository_hygiene(root)

    def test_rejects_clutter_and_rollback_artifacts(self):
        cases = [
            ('EFI/OC/.config-before-test.plist', b'x'),
            ('EFI/OC/Nullarc34Install3Rollback/notes.txt', b'x'),
            ('EFI/OC/PhxBringup-UMA-backup-20261202/Info.plist', b'x'),
            ('EFI/OC/Kexts/.PhxBringup-before-test/Contents/Info.plist', b'x'),
            ('EFI/OC/Kexts/PhxBringup.before-desktop39.bak/Contents/Info.plist', b'x'),
            ('EFI/OC/ACPI/SSDT-CPUR.hex', b'x'),
            ('EFI/OC/ACPI/.DS_Store', b'x'),
            ('EFI/OC/ACPI/._SSDT-PNLF.aml', b'x'),
            ('EFI/OC/opencore-2026-12-02.txt', b'x'),
        ]
        for relative, content in cases:
            with self.subTest(relative=relative):
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(content)
                    with self.assertRaises(AssertionError):
                        check_repository_hygiene(Path(directory))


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

    def test_rejects_wifi_disabled(self):
        self.wifi()['Enabled'] = False
        with self.assertRaises(AssertionError):
            validate_ax210_profile(self.main, self.profile)

    def test_rejects_bluetooth_enabled(self):
        next(e for e in self.profile['Kernel']['Add'] if e['BundlePath'] == 'IntelBluetoothFirmware-Tahoe.kext')['Enabled'] = True
        with self.assertRaisesRegex(AssertionError, 'must be disabled'):
            validate_ax210_profile(self.main, self.profile)

    def test_rejects_reversed_range(self):
        entry = deepcopy(self.wifi())
        entry['MinKernel'] = '26.0.0'
        with self.assertRaises(AssertionError):
            kernel_range(entry)

    def test_duplicate_id_detected_across_different_folder_names(self):
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            entries = []
            for name in ('AirportItlwm-A.kext', 'AirportItlwm-B.kext'):
                write_kext(oc, name, 'com.zxystd.AirportItlwm')
                entry = deepcopy(self.wifi())
                entry['BundlePath'] = name
                entries.append(entry)
            with self.assertRaisesRegex(AssertionError, 'overlapping bundle ID'):
                validate_kext_conflicts(oc, entries)
            entries[1]['MinKernel'], entries[1]['MaxKernel'] = '23.0.0', '23.99.99'
            validate_kext_conflicts(oc, entries)

    def test_airport_and_standalone_itlwm_conflict(self):
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            entries = []
            for name, bundle_id in [('airport.kext', 'com.zxystd.AirportItlwm'), ('renamed.kext', 'com.zxystd.itlwm')]:
                write_kext(oc, name, bundle_id)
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
        with self.assertRaisesRegex(AssertionError, 'must be disabled'):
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
        with tempfile.TemporaryDirectory() as directory:
            oc = Path(directory)
            source = self.oc / 'Kexts/BlueToolFixup-Tahoe.kext/Contents/Info.plist'
            for name in ('BlueToolFixup-Tahoe.kext', 'BlueToolFixup.kext'):
                info = oc / 'Kexts' / name / 'Contents/Info.plist'
                info.parent.mkdir(parents=True, exist_ok=True)
                info.write_bytes(source.read_bytes())
            entries = []
            for name in ('BlueToolFixup-Tahoe.kext', 'BlueToolFixup.kext'):
                entry = deepcopy(next(e for e in self.profile['Kernel']['Add'] if e['BundlePath'] == 'BlueToolFixup-Tahoe.kext'))
                entry['BundlePath'] = name
                entries.append(entry)
            with self.assertRaisesRegex(AssertionError, 'overlapping bundle ID'):
                validate_kext_conflicts(oc, entries)

    def test_rejects_loading_before_lilu(self):
        entries = self.profile['Kernel']['Add']
        index = next(i for i, e in enumerate(entries) if e['BundlePath'] == 'IntelBTPatcher.kext')
        entries.insert(0, entries.pop(index))
        with self.assertRaisesRegex(AssertionError, 'Bluetooth load order'):
            validate_bluetooth_profile(self.main, self.profile, self.oc)

    def test_rejects_invalid_controller_nvram_length(self):
        self.profile['NVRAM']['Add']['7C436110-AB2A-4BBB-A880-FE41995C9F82']['bluetoothInternalControllerInfo'] = b'\0' * 13
        with self.assertRaisesRegex(AssertionError, '14 zero bytes'):
            validate_bluetooth_profile(self.main, self.profile, self.oc)


if __name__ == '__main__':
    unittest.main()
