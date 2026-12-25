# Contributing and maintaining releases

Mirror Hall is source only. All contributions must be original or
appropriately licensed, with the source and license/attribution
preserved. Do not paste or upload original/patched vendor OS code,
proprietary disassembly or bulk vendor bytes, commercial game ROMs,
save/RTC data, or protected artwork. Do not attach generated ROM
patches/binaries, emulator screenshots containing personal data, raw
logs with usernames/paths/secrets, or entire SD card dumps to issues
or releases. Tiny version/offset/baseline checks in the patcher serve
compatibility, not a vendor source distribution.

## Reports and changes

- Report exact compatible hardware/OS/FPGA, Mirror Hall commit or
  expected output SHA-256, observed behavior, and repeatable controls.
  Mention whether the issue occurred in simulation or on a spare
  hardware card. Keep personal information and game/save data out.
- Reproduce with original synthetic fixtures in memory. Tests do not
  need a game ROM or actual SD card. Never alter firmware, mapper,
  authentication/integrity checks, startup validation, save/RTC
  mechanisms or game loader code as part of a browser-only change.
- Preserve stock action/metadata behavior and byte-range guards.
  Add regression tests for behavior you touch. Document physical
  validation separately from simulated validation.
- Follow the documented license scope; preserve complete original
  notices. Do not use unrelated upstream project assets/binaries.
  Review any dependency pin change, its provenance and file SHA-256
  before using it.

## Release checklist

1. Review the exact Git diff and dependency pins. Rebuild from the exact
   locally acquired stock hash; verify expected output SHA and art
   generation. Run all applicable test suites (including historical
   source rebuilds). Do not commit `private/` outputs or dependencies.
2. Record actual tested frame counts, limitations, compatible hardware,
   exact source revision, output checksum and physical test status.
   Never say a test used real hardware when it only used a simulator.
3. Run `python tools/audit_history.py` after committing. Review its
   allowlist and manually inspect the source/diff and license notices.
   The automated scan is a safety net, not a guarantee of legal rights
   or absence of all sensitive material. Verify Git object history as
   well as the current tree.
4. Review any repository-hosted releases/assets, workflow logs,
   discussion/issue/PR attachments, and Git author/signature metadata
   for privacy before changing visibility. A public Git repository
   exposes its full history and signed commit metadata.
5. Use signed commits and ordinary non-force pushes. Release **source
   only** (GitHub-generated source archive or exact source checkout);
   never attach the resulting patched OS or vendor data. A supported
   build requires the user's own compatible stock OS file. Keep
   generated files, backups, local output, dependencies and credentials
   out of publication.

For any hardware test, use a separately backed-up spare card, preserve
the known-good original, and do not flash firmware. The stock loader
remaining unchanged does not guarantee that every game, save, RTC or
cartridge/display combination will work.
