# Building Shortcuts-harness on a Mac

Use Python 3.10 or later with its standard library and make. Work from the repository root or the extracted source archive. The generator is independent of historical shortcut files.

The project and release ZIPs use **Shortcuts-harness**. The signed 2.2 shortcut and its iCloud Drive folder retain **Iphone-VideCode** so the shared workflow can find existing projects and checkpoints.

To check the signed download in a Git checkout, run `(cd downloads && shasum -a 256 -c SHA256SUMS)`. To list its actions on macOS, run `python3 src/inspect_workflow.py "downloads/Iphone-VideCode 2.2.shortcut"`.

| Command | Result |
| --- | --- |
| `make check` | Runs the regression suite. In a workspace with archived originals it also verifies their hashes and compares both copies. |
| `make build` | Creates the unsigned binary plist in build/ and an action listing and audit in diagnostics/. |
| `make inspect` | Builds and prints a readable listing. |
| `make sign` | Checks, rebuilds and signs with the macOS Shortcuts CLI in anyone mode. Compares every signed action with the generated workflow. |
| `make package` | Rechecks the signed build against the current generator and writes the installation ZIP, source ZIP, standalone shortcut and SHA256SUMS to dist/. |
| `make release` | Runs signing and packaging together. Nothing is published. |

Signing requires a Mac with Shortcuts and iCloud configured. Check `shortcuts help sign` and `shortcuts help run` on a new OS. Use Shortcuts itself to verify trust at import. The local inspector reads profile-0 AEA archives using macOS tools and checks the contents against the embedded leaf key. That comparison alone does not establish trust.

## Native test

1. Run `make fixture` and import both versioned fixture shortcuts from build/.
2. Run the fixture first. It should pause at step 1 with one file. Run fixture-resume, select Fixture 2 if prompted, then Continue. It should finish at step 7.
3. Run `PYTHONPATH=src python3 tests/check_files.py Fixture`. It verifies both checkpoints, the recent entry and the exact source bytes in the separate Iphone-VideCode-Tests/Fixture folder.

The fixtures replace model responses. For a real model benchmark, `make benchmark` signs the neon and neon-resume variants. Use only tests/neon.txt as the initial task. The benchmark has its own test folder. Inspect generated files before opening them. Keep model tests, native fixture results and physical iPhone acceptance separate.

## Release checks

Run `make check`, `make build`, `make sign` and `make package`. Verify with `(cd dist && shasum -a 256 -c SHA256SUMS)`. Extract the source archive in a clean directory and repeat the checks and build. Review the release files, device results and distribution terms before publishing. Only share the named release artifacts. Never publish project snapshots, raw diagnostics or the entire working directory.
