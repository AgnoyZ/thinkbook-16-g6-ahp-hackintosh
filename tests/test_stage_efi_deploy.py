"""Offline tests for tools/stage_efi_deploy.py (no disks, no NVRAM, no reboot)."""
from __future__ import annotations

import contextlib
import hashlib
import io
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / 'tools'
sys.path.insert(0, str(TOOLS))

import stage_efi_deploy as deploy  # noqa: E402

GUID = deploy.BOOT_ARGS_GUID
BOOT_ARGS = 'revpatch=cpuname,sbvmm -vi2c-force-polling alcid=11 phx780m=1 phx_uma_vram=2 -btleadv'


def make_config(boot_args=BOOT_ARGS, mlb='', serial='', uuid='', rom=b'', product='MacBookPro16,1'):
    return {
        'ACPI': {'Add': [], 'Patch': []},
        'Kernel': {'Add': []},
        'NVRAM': {'Add': {GUID: {'boot-args': boot_args}}},
        'PlatformInfo': {
            'Generic': {
                'MLB': mlb,
                'ROM': rom,
                'SystemProductName': product,
                'SystemSerialNumber': serial,
                'SystemUUID': uuid,
            }
        },
        'UEFI': {'Drivers': []},
    }


def write_config(path: Path, config: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('wb') as stream:
        plistlib.dump(config, stream, fmt=plistlib.FMT_XML, sort_keys=False)


def build_efi(root: Path, config: dict) -> Path:
    efi = root / 'EFI'
    (efi / 'BOOT').mkdir(parents=True)
    (efi / 'OC/Kexts/Lilu.kext/Contents').mkdir(parents=True)
    (efi / 'BOOT/BOOTx64.efi').write_bytes(b'boot-binary')
    (efi / 'OC/OpenCore.efi').write_bytes(b'opencore-binary')
    (efi / 'OC/Kexts/Lilu.kext/Contents/Info.plist').write_bytes(plistlib.dumps({'CFBundleIdentifier': 'as.vit9696.Lilu'}))
    write_config(efi / 'OC/config.plist', config)
    return efi


def tree_hashes(root: Path) -> dict:
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob('*')) if path.is_file()
    }


def run_cli(*args: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = deploy.main(list(args))
    return code, out.getvalue(), err.getvalue()


class DeployTestBase(unittest.TestCase):
    def setUp(self):
        self._temporary = tempfile.TemporaryDirectory(prefix='stage-efi-test-')
        self.root = Path(self._temporary.name)
        self.source = build_efi(self.root / 'source', make_config())
        self.target = build_efi(
            self.root / 'target',
            make_config(mlb='C02123456789ABCDE', serial='C02TEST12345', uuid='11111111-2222-3333-4444-555555555555'),
        )
        (self.target / 'OC/legacy-kext-note.txt').write_text('left in place by deploy', encoding='utf-8')
        self.backup = self.root / 'efi-backup'

    def tearDown(self):
        self._temporary.cleanup()

    def args(self, *extra: str) -> list[str]:
        return [
            '--source-efi', str(self.source),
            '--target-efi', str(self.target),
            '--skip-ocvalidate',
            *extra,
        ]

    def target_config(self) -> dict:
        return plistlib.loads((self.target / 'OC/config.plist').read_bytes())


class MacParsingTests(unittest.TestCase):
    def test_parses_colon_and_dash_forms(self):
        expected = bytes.fromhex('40c2ba634e39')
        self.assertEqual(deploy.parse_mac('40:c2:ba:63:4e:39'), expected)
        self.assertEqual(deploy.parse_mac('40-C2-BA-63-4E-39'), expected)

    def test_rejects_malformed_values(self):
        for value in ('40:c2:ba:63:4e', '40:c2:ba:63:4e:39:00', '40:zz:ba:63:4e:39', ''):
            with self.subTest(value=value), self.assertRaises(deploy.DeployError):
                deploy.parse_mac(value)

    def test_rejects_multicast_and_zero(self):
        for value in ('01:c2:ba:63:4e:39', '00:00:00:00:00:00'):
            with self.subTest(value=value), self.assertRaises(deploy.DeployError):
                deploy.parse_mac(value)


class DryRunTests(DeployTestBase):
    def test_dry_run_is_the_default_and_changes_nothing(self):
        before = tree_hashes(self.target)
        code, out, _ = run_cli(*self.args('--rom-mac', '40:c2:ba:63:4e:39'))
        self.assertEqual(code, 0)
        self.assertIn('DRY-RUN', out)
        self.assertIn('nothing written', out)
        self.assertEqual(tree_hashes(self.target), before)
        self.assertFalse(self.backup.exists())

    def test_dry_run_does_not_print_identity_values(self):
        _, out, _ = run_cli(*self.args('--rom-mac', '40:c2:ba:63:4e:39'))
        self.assertNotIn('C02TEST12345', out)
        self.assertNotIn('C02123456789ABCDE', out)
        self.assertNotIn('11111111-2222', out)


class ApplyTests(DeployTestBase):
    def test_apply_preserves_smbios_and_writes_six_byte_rom(self):
        original = self.target_config()
        code, out, err = run_cli(
            *self.args('--rom-mac', '40:C2:BA:63:4E:39', '--backup-dir', str(self.backup), '--apply'))
        self.assertEqual(code, 0, err)
        self.assertIn('APPLY: wrote', out)

        deployed = self.target_config()
        generic = deployed['PlatformInfo']['Generic']
        original_generic = original['PlatformInfo']['Generic']
        for field in deploy.IDENTITY_FIELDS:
            self.assertEqual(generic[field], original_generic[field], field)
        self.assertEqual(generic['ROM'], bytes.fromhex('40c2ba634e39'))
        self.assertEqual(len(generic['ROM']), 6)
        self.assertEqual(generic['SystemProductName'], 'MacBookPro16,1')
        self.assertEqual(deployed['NVRAM']['Add'][GUID]['boot-args'], original['NVRAM']['Add'][GUID]['boot-args'])

        # Binaries and kexts arrive, stale target files are left alone.
        self.assertEqual((self.target / 'OC/OpenCore.efi').read_bytes(), b'opencore-binary')
        self.assertTrue((self.target / 'OC/legacy-kext-note.txt').is_file())

        backups = list(self.backup.glob('EFI-*'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(
            plistlib.loads((backups[0] / 'OC/config.plist').read_bytes())['PlatformInfo']['Generic']['ROM'], b'')
        script = self.backup / 'rollback-efi.sh'
        self.assertTrue(script.is_file())
        self.assertTrue(os.stat(script).st_mode & 0o111, 'rollback script must be executable')
        self.assertEqual(len(list(self.backup.glob('MANIFEST-*.sha256'))), 1)

    def test_apply_requires_backup_directory(self):
        before = tree_hashes(self.target)
        code, _, err = run_cli(*self.args('--rom-mac', '40:c2:ba:63:4e:39', '--apply'))
        self.assertEqual(code, 2)
        self.assertIn('--backup-dir', err)
        self.assertEqual(tree_hashes(self.target), before)

    def test_boot_args_drift_is_refused(self):
        write_config(self.source / 'OC/config.plist', make_config(boot_args=BOOT_ARGS + ' -extra'))
        before = tree_hashes(self.target)
        code, _, err = run_cli(
            *self.args('--rom-mac', '40:c2:ba:63:4e:39', '--backup-dir', str(self.backup), '--apply'))
        self.assertEqual(code, 2)
        self.assertIn('boot-args drift refused', err)
        self.assertEqual(tree_hashes(self.target), before)
        self.assertFalse(self.backup.exists())

    def test_reordered_boot_args_are_refused(self):
        tokens = BOOT_ARGS.split()
        write_config(self.source / 'OC/config.plist', make_config(boot_args=' '.join(reversed(tokens))))
        before = tree_hashes(self.target)
        code, _, err = run_cli(
            *self.args('--rom-mac', '40:c2:ba:63:4e:39', '--backup-dir', str(self.backup), '--apply'))
        self.assertEqual(code, 2)
        self.assertIn('boot-args drift refused', err)
        self.assertEqual(tree_hashes(self.target), before)

    def test_empty_target_smbios_fails_closed(self):
        write_config(self.target / 'OC/config.plist', make_config())
        before = tree_hashes(self.target)
        code, _, err = run_cli(
            *self.args('--rom-mac', '40:c2:ba:63:4e:39', '--backup-dir', str(self.backup), '--apply'))
        self.assertEqual(code, 2)
        self.assertIn('SMBIOS is empty', err)
        self.assertEqual(tree_hashes(self.target), before)

    def test_empty_target_smbios_needs_explicit_opt_in(self):
        write_config(self.target / 'OC/config.plist', make_config())
        code, _, err = run_cli(
            *self.args('--rom-mac', '40:c2:ba:63:4e:39', '--backup-dir', str(self.backup),
                       '--allow-empty-smbios', '--apply'))
        self.assertEqual(code, 0, err)
        generic = self.target_config()['PlatformInfo']['Generic']
        self.assertEqual(generic['MLB'], '')
        self.assertEqual(generic['ROM'], bytes.fromhex('40c2ba634e39'))

    def test_invalid_rom_mac_is_refused_before_any_write(self):
        before = tree_hashes(self.target)
        code, _, err = run_cli(
            *self.args('--rom-mac', '40:zz:ba:63:4e:39', '--backup-dir', str(self.backup), '--apply'))
        self.assertEqual(code, 2)
        self.assertIn('--rom-mac', err)
        self.assertEqual(tree_hashes(self.target), before)

    def test_source_equal_to_target_is_refused(self):
        code, _, err = run_cli(
            '--source-efi', str(self.target), '--target-efi', str(self.target),
            '--rom-mac', '40:c2:ba:63:4e:39', '--skip-ocvalidate')
        self.assertEqual(code, 2)
        self.assertIn('must differ', err)

    def test_missing_source_config_is_refused(self):
        (self.source / 'OC/config.plist').unlink()
        code, _, err = run_cli(*self.args('--rom-mac', '40:c2:ba:63:4e:39'))
        self.assertEqual(code, 2)
        self.assertIn('config.plist', err)


class RollbackTests(DeployTestBase):
    def test_rollback_script_restores_the_pre_deploy_tree(self):
        before = tree_hashes(self.target)
        code, _, err = run_cli(
            *self.args('--rom-mac', '40:c2:ba:63:4e:39', '--backup-dir', str(self.backup), '--apply'))
        self.assertEqual(code, 0, err)
        self.assertNotEqual(tree_hashes(self.target), before)

        script = self.backup / 'rollback-efi.sh'
        refused = subprocess.run(['/bin/sh', str(script)], capture_output=True, text=True, check=False)
        self.assertEqual(refused.returncode, 2, 'rollback must refuse to run without --yes')
        self.assertNotEqual(tree_hashes(self.target), before)

        restored = subprocess.run(['/bin/sh', str(script), '--yes'], capture_output=True, text=True, check=False)
        self.assertEqual(restored.returncode, 0, restored.stderr)
        self.assertEqual(tree_hashes(self.target), before)


if __name__ == '__main__':
    unittest.main()