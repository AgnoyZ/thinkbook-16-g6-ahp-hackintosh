#!/usr/bin/env python3
"""Stage the sanitized repository EFI onto a mounted ESP without leaking identity.

The repository copy of ``EFI/OC/config.plist`` keeps ``PlatformInfo.Generic``
``MLB`` / ``SystemSerialNumber`` / ``SystemUUID`` / ``ROM`` empty on purpose. A
deployment therefore has to merge the *live* identity back in. This tool does
that merge in a temporary file, refuses to change ``boot-args`` by even one
byte, validates the result, backs up the target EFI and only then writes.

Dry-run is the default: nothing under ``--target-efi`` is touched unless
``--apply`` is given. The tool never mounts a disk, never writes NVRAM and
never reboots.

Example (dry-run, prints the plan only)::

    python3 tools/stage_efi_deploy.py \
        --source-efi EFI --target-efi /Volumes/EFI/EFI --backup-dir /private/var/db/efi-backup

Example (real deployment; the backup directory is mandatory)::

    python3 tools/stage_efi_deploy.py \
        --source-efi EFI --target-efi /Volumes/EFI/EFI \
        --backup-dir /private/var/db/efi-backup --rom-mac 40:c2:ba:63:4e:39 --apply
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import os
import plistlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BOOT_ARGS_GUID = '7C436110-AB2A-4BBB-A880-FE41995C9F82'
IDENTITY_FIELDS = ('MLB', 'SystemSerialNumber', 'SystemUUID')
MAC_RE = re.compile(r'^[0-9A-Fa-f]{2}([:-])[0-9A-Fa-f]{2}(?:\1[0-9A-Fa-f]{2}){4}$')
REPO_ROOT = Path(__file__).resolve().parents[1]


class DeployError(Exception):
    """A condition that must stop the deployment before any write."""


def parse_mac(text: str) -> bytes:
    """Return the six raw bytes of ``XX:XX:XX:XX:XX:XX`` (``-`` separators allowed)."""
    value = text.strip()
    if not MAC_RE.match(value):
        raise DeployError('--rom-mac must be six hex octets, e.g. 40:c2:ba:63:4e:39')
    raw = bytes.fromhex(re.sub(r'[:-]', '', value))
    if len(raw) != 6:
        raise DeployError('--rom-mac must encode exactly six bytes')
    if raw[0] & 0x01:
        raise DeployError('--rom-mac must be a unicast address (low bit of the first octet is clear)')
    if not any(raw):
        raise DeployError('--rom-mac must not be all zeroes')
    return raw


def read_en0_mac() -> bytes | None:
    """Read the live ``en0`` MAC address without changing any state."""
    try:
        result = subprocess.run(
            ['networksetup', '-getmacaddress', 'en0'],
            capture_output=True, text=True, check=False,
        )
    except OSError:
        return None
    if result.returncode == 0:
        match = re.search(r'([0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5})', result.stdout)
        if match:
            try:
                return parse_mac(match.group(1))
            except DeployError:
                return None
    try:
        result = subprocess.run(
            ['ifconfig', 'en0'], capture_output=True, text=True, check=False,
        )
    except OSError:
        return None
    match = re.search(r'ether\s+([0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5})', result.stdout)
    if match:
        try:
            return parse_mac(match.group(1))
        except DeployError:
            return None
    return None


def load_config(path: Path) -> dict:
    try:
        return plistlib.loads(path.read_bytes())
    except FileNotFoundError as error:
        raise DeployError(f'missing config.plist: {path}') from error
    except Exception as error:  # plistlib raises several unrelated types
        raise DeployError(f'cannot parse {path}: {error}') from error


def generic_section(config: dict, origin: str) -> dict:
    try:
        generic = config['PlatformInfo']['Generic']
    except KeyError as error:
        raise DeployError(f'{origin} has no PlatformInfo/Generic section') from error
    if not isinstance(generic, dict):
        raise DeployError(f'{origin} PlatformInfo/Generic is not a dictionary')
    return generic


def live_identity(config: dict, origin: str, allow_empty: bool) -> dict:
    """Read the live SMBIOS identity, failing closed when it is incomplete."""
    generic = generic_section(config, origin)
    identity = {}
    missing = []
    for field in IDENTITY_FIELDS:
        value = generic.get(field, '')
        if isinstance(value, bytes):
            value = value.decode('utf-8', 'replace')
        if not isinstance(value, str):
            raise DeployError(f'{origin} PlatformInfo.Generic.{field} must be a string')
        if not value.strip():
            missing.append(field)
        identity[field] = value.strip()
    if missing and not allow_empty:
        raise DeployError(
            'target SMBIOS is empty (' + ', '.join(missing) + '); '
            'refusing to write a config without a bootable identity. '
            'Pass --allow-empty-smbios only for a throwaway test disk.'
        )
    return identity


def boot_args(config: dict) -> str | None:
    try:
        value = config['NVRAM']['Add'][BOOT_ARGS_GUID]['boot-args']
    except KeyError:
        return None
    return value if isinstance(value, str) else None


def boot_args_digest(value: str | None) -> str:
    if value is None:
        return 'absent'
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def require_identical_boot_args(merged: dict, live: dict) -> None:
    """Fail closed unless ``boot-args`` is byte-for-byte the live value."""
    wanted = boot_args(live)
    actual = boot_args(merged)
    if wanted is None:
        raise DeployError('target config has no NVRAM boot-args; cannot verify the merge')
    if actual is None:
        raise DeployError('merged config has no NVRAM boot-args')
    if actual != wanted:
        raise DeployError(
            'boot-args drift refused: source sha256='
            f'{boot_args_digest(actual)} target sha256={boot_args_digest(wanted)} '
            f'(lengths {len(actual)} vs {len(wanted)})'
        )


def merge_config(source: dict, live: dict, identity: dict, rom: bytes | None) -> dict:
    """Return the deployment config: repository settings plus live identity."""
    merged = copy.deepcopy(source)
    source_generic = generic_section(merged, 'source config')
    for field, value in identity.items():
        source_generic[field] = value
    if rom is not None:
        source_generic['ROM'] = rom
    require_identical_boot_args(merged, live)
    return merged


def dump_plist(config: dict, path: Path) -> None:
    with path.open('wb') as stream:
        plistlib.dump(config, stream, fmt=plistlib.FMT_XML, sort_keys=False)


def run_tool(argv: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(argv, capture_output=True, text=True, check=False)


def plutil_lint(path: Path) -> None:
    if not shutil.which('plutil'):
        return
    result = run_tool(['plutil', '-lint', str(path)])
    if result.returncode != 0:
        raise DeployError(f'plutil -lint rejected the merged config: {result.stdout.strip()}{result.stderr.strip()}')


def find_ocvalidate(explicit: str | None) -> Path | None:
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    env = os.environ.get('OCVALIDATE')
    if env:
        candidates.append(Path(env))
    candidates.append(REPO_ROOT / 'tools/ocvalidate/ocvalidate')
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    found = shutil.which('ocvalidate')
    return Path(found) if found else None


def validate_merged(config: dict, ocvalidate: Path | None) -> str:
    """Validate the merged config offline; returns a one-line report."""
    with tempfile.TemporaryDirectory(prefix='stage-efi-') as directory:
        candidate = Path(directory) / 'config.plist'
        dump_plist(config, candidate)
        plutil_lint(candidate)
        if ocvalidate is None:
            return 'plutil -lint OK; ocvalidate not available (pass --ocvalidate)'
        result = run_tool([str(ocvalidate), str(candidate)])
        output = (result.stdout + result.stderr).strip()
        if result.returncode != 0 or 'No issues found' not in output:
            raise DeployError(f'ocvalidate rejected the merged config:\n{output}')
        return 'plutil -lint OK; ocvalidate: No issues found'


def source_files(source_efi: Path) -> list[Path]:
    if not (source_efi / 'OC/config.plist').is_file():
        raise DeployError(f'--source-efi has no OC/config.plist: {source_efi}')
    if not (source_efi / 'OC/OpenCore.efi').is_file():
        raise DeployError(f'--source-efi has no OC/OpenCore.efi: {source_efi}')
    return sorted(path for path in source_efi.rglob('*') if path.is_file())


def check_target(target_efi: Path) -> None:
    if not target_efi.is_dir():
        raise DeployError(f'--target-efi is not a directory: {target_efi}')
    if not (target_efi / 'OC/config.plist').is_file():
        raise DeployError(f'--target-efi has no OC/config.plist: {target_efi}')


def plan_lines(source_efi: Path, target_efi: Path, files: list[Path]) -> list[str]:
    lines = []
    missing = []
    for path in files:
        relative = path.relative_to(source_efi)
        destination = target_efi / relative
        if not destination.is_file():
            missing.append(relative)
    stale = []
    for path in target_efi.rglob('*'):
        if not path.is_file():
            continue
        relative = path.relative_to(target_efi)
        if not (source_efi / relative).is_file():
            stale.append(relative)
    lines.append(f'copy/overwrite {len(files)} files from {source_efi} to {target_efi}')
    if missing:
        lines.append(f'new files ({len(missing)}): ' + ', '.join(str(item) for item in missing[:8]) + (' ...' if len(missing) > 8 else ''))
    if stale:
        lines.append(
            f'left untouched in target (not in source, {len(stale)} files): '
            + ', '.join(str(item) for item in stale[:8]) + (' ...' if len(stale) > 8 else '')
        )
    return lines


def sha256_tree(root: Path) -> dict[str, str]:
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob('*')) if path.is_file()
    }


def write_rollback_script(backup_dir: Path, backup_efi: Path, target_efi: Path, stamp: str) -> Path:
    script = backup_dir / 'rollback-efi.sh'
    script.write_text(
        '#!/bin/sh\n'
        f'# Generated by tools/stage_efi_deploy.py on {stamp}.\n'
        '# Restores the EFI tree that was on the target ESP before this deployment.\n'
        'set -eu\n'
        f'BACKUP={shlex.quote(str(backup_efi))}\n'
        f'TARGET={shlex.quote(str(target_efi))}\n'
        'if [ "${1:-}" != "--yes" ]; then\n'
        '    echo "usage: $0 --yes" >&2\n'
        '    echo "restores $BACKUP over $TARGET" >&2\n'
        '    exit 2\n'
        'fi\n'
        '[ -d "$BACKUP/OC" ] || { echo "missing backup: $BACKUP" >&2; exit 1; }\n'
        'for dir in BOOT OC; do\n'
        '    if [ -d "$TARGET/$dir" ]; then rm -rf "$TARGET/$dir"; fi\n'
        'done\n'
        'if command -v ditto >/dev/null 2>&1; then\n'
        '    ditto "$BACKUP" "$TARGET"\n'
        'else\n'
        '    cp -R "$BACKUP/." "$TARGET/"\n'
        'fi\n'
        'echo "restored $TARGET from $BACKUP"\n',
        encoding='utf-8',
    )
    script.chmod(0o755)
    return script


def backup_target(target_efi: Path, backup_dir: Path, stamp: str) -> tuple[Path, Path]:
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_efi = backup_dir / f'EFI-{stamp}'
    if backup_efi.exists():
        raise DeployError(f'backup destination already exists: {backup_efi}')
    shutil.copytree(target_efi, backup_efi, symlinks=True)
    manifest = backup_dir / f'MANIFEST-{stamp}.sha256'
    manifest.write_text(
        ''.join(f'{digest}  {name}\n' for name, digest in sha256_tree(backup_efi).items()),
        encoding='utf-8',
    )
    script = write_rollback_script(backup_dir, backup_efi, target_efi, stamp)
    return backup_efi, script


def apply_tree(source_efi: Path, target_efi: Path, files: list[Path], merged: dict) -> None:
    for path in files:
        relative = path.relative_to(source_efi)
        if relative == Path('OC/config.plist'):
            continue
        destination = target_efi / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
    config_path = target_efi / 'OC/config.plist'
    dump_plist(merged, config_path)
    plutil_lint(config_path)


def verify_deployed(target_efi: Path, live: dict, rom: bytes | None) -> None:
    deployed = load_config(target_efi / 'OC/config.plist')
    require_identical_boot_args(deployed, live)
    generic = generic_section(deployed, 'deployed config')
    for field, value in live_identity(live, 'target config', allow_empty=True).items():
        if deployed_generic_value(generic, field) != value:
            raise DeployError(f'deployed {field} does not match the live value')
    if rom is not None and generic.get('ROM') != rom:
        raise DeployError('deployed ROM is not the requested six bytes')


def deployed_generic_value(generic: dict, field: str) -> str:
    value = generic.get(field, '')
    if isinstance(value, bytes):
        value = value.decode('utf-8', 'replace')
    return value.strip() if isinstance(value, str) else ''


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description='Stage the sanitized repo EFI onto a mounted ESP (dry-run by default).',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument('--source-efi', required=True, help='repository EFI directory (contains BOOT/ and OC/)')
    parser.add_argument('--target-efi', required=True, help='mounted ESP EFI directory (contains BOOT/ and OC/)')
    parser.add_argument('--backup-dir', help='directory that receives the pre-deploy backup; required with --apply')
    parser.add_argument('--rom-mac', help='six-octet MAC written as PlatformInfo.Generic.ROM; defaults to the live en0 MAC')
    parser.add_argument('--allow-empty-smbios', action='store_true', help='permit a target config with empty SMBIOS fields (test disks only)')
    parser.add_argument('--ocvalidate', help='path to the ocvalidate binary matching the deployed OpenCore build')
    parser.add_argument('--skip-ocvalidate', action='store_true', help='skip ocvalidate when no matching binary is available')
    parser.add_argument('--apply', action='store_true', help='write to the target EFI; without it only a plan is printed')
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    mode = 'APPLY' if args.apply else 'DRY-RUN'

    try:
        source_efi = Path(args.source_efi).resolve()
        target_efi = Path(args.target_efi).resolve()
        if source_efi == target_efi:
            raise DeployError('--source-efi and --target-efi must differ')
        if source_efi in target_efi.parents:
            raise DeployError('--target-efi must not live inside --source-efi')

        files = source_files(source_efi)
        check_target(target_efi)

        rom = parse_mac(args.rom_mac) if args.rom_mac else read_en0_mac()
        if rom is None:
            raise DeployError('cannot read the live en0 MAC; pass --rom-mac explicitly')

        live = load_config(target_efi / 'OC/config.plist')
        identity = live_identity(live, 'target config', args.allow_empty_smbios)
        merged = merge_config(load_config(source_efi / 'OC/config.plist'), live, identity, rom)

        ocvalidate = None if args.skip_ocvalidate else find_ocvalidate(args.ocvalidate)
        if args.apply and ocvalidate is None and not args.skip_ocvalidate:
            raise DeployError('no ocvalidate found for the merged config; pass --ocvalidate or --skip-ocvalidate')
        validation = validate_merged(merged, ocvalidate)

        print(f'{mode}: source={source_efi}')
        print(f'{mode}: target={target_efi}')
        for line in plan_lines(source_efi, target_efi, files):
            print(f'{mode}: {line}')
        print(f'{mode}: SMBIOS preserved from target ({", ".join(IDENTITY_FIELDS)}; values not printed)')
        print(f'{mode}: ROM -> {"".join(f"{byte:02x}" for byte in rom)} (6 bytes)')
        print(f'{mode}: boot-args sha256 {boot_args_digest(boot_args(merged))} matches target byte-for-byte')
        print(f'{mode}: validation {validation}')

        if not args.apply:
            print(f'{mode}: nothing written; re-run with --apply --backup-dir <dir>')
            return 0
        if not args.backup_dir:
            raise DeployError('--apply requires --backup-dir')

        backup_dir = Path(args.backup_dir).resolve()
        stamp = dt.datetime.now().strftime('%Y%m%d-%H%M%S')
        backup_efi, script = backup_target(target_efi, backup_dir, stamp)
        print(f'APPLY: backup {backup_efi} ({len(sha256_tree(backup_efi))} files)')
        print(f'APPLY: rollback script {script}')

        apply_tree(source_efi, target_efi, files, merged)
        verify_deployed(target_efi, live, rom)
        print(f'APPLY: wrote {len(files)} files and the merged config; boot-args and ROM verified on disk')
        print(f'APPLY: rollback with {script} --yes')
        return 0
    except DeployError as error:
        print(f'{mode}: refused: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())