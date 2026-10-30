# Project Workflow

- The owner requires every completed change to this Hackintosh project to be synchronized to this GitHub repository.
- After each coherent configuration, code, or documentation change: update status/docs, validate, review privacy and the diff, commit, push, then verify the remote commit.
- A working local artifact is not a completed synchronization. If push fails, report the local commit and the blocker honestly; never claim it is on GitHub.
- Keep the repository private. Never publish raw diagnostic folders, OpenCore logs, photos, original firmware/DSDT dumps, personal config backups, macOS images, credentials or unique machine identifiers.
- Repository configs must be sanitized. Do not deploy these identifier-cleared configs over a working personal EFI as-is.
- Keep the latest user-confirmed baseline in EFI; place unverified experiments in clearly labeled variants. Preserve rollback history and change one diagnostic variable at a time.
- Do not modify internal Windows EFI, partition disks, reset NVRAM, or auto-deploy an experimental EFI as part of repository synchronization.
- Never overwrite unrelated work, force-push, change repository visibility, or rewrite history without explicit permission.
- Run `python tools/validate_repository.py` and `git diff --check` before committing. Check shell syntax when changing the collector. These checks do not replace version-matched ocvalidate or real hardware testing.
