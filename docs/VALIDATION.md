# Shortcuts-harness 2.2 validation

The [iCloud share](https://www.icloud.com/shortcuts/d8fc11fd55344b759641a0ab0ef5ea03) is named **Iphone-VideCode 2.2**. All 1,965 actions in that share matched the signed GitHub download when the project was renamed. The QR code encodes the same iCloud URL.

## Automated checks

All 42 tests passed with Python 3.15.2. The simulator interprets the generated Shortcuts actions with simulated model responses. Tests cover English interface strings, explicit ChatGPT selection, Auto fallback, interruption and recovery, validation of file paths, Unicode, multi-file output, ZIP export, recent project ordering, stale entries and isolated test storage. Release tests check archive membership and rejection of unsigned input.

## Native macOS checks

The macOS 27.3 Shortcuts CLI signed the main shortcut in anyone mode. All 1,965 embedded actions matched the generated build. The structural audit found no issues. The signed candidate imported alongside the older versions and displayed the English home and Settings & Tools menus.

The signed 2.2 fixture and fixture-resume shortcuts were also imported. The first run saved one file and paused at step 1. The second resolved Fixture 2 through Recent Projects, displayed the English project menu and finished at step 7 after Continue. The file checker verified the earlier checkpoint, the new session reference, all three source files byte for byte, and the saved review flags.

These runs used deterministic fixture responses. No live model or ChatGPT extension was used to generate the test files.

## Physical iPhone acceptance

Pending. The release candidate still needs these device checks.

- Import the signed shortcut, grant file access and confirm English menus, progress and reports.
- Create two projects. Switch between them, resume after an interruption, save a copy and reopen an older session from Files.
- Test the available Apple Intelligence models. Select ChatGPT explicitly with a non-sensitive test project and check that Auto stays on Apple Intelligence.
- Import an external file edit and inspect the ZIP in Files. Check that the sources match and no history or state files are included.
