# Iphone-VideCode

**Build a small coding project from a prompt on your iPhone.** Describe a reading list, a study timer or a personal website. Iphone-VideCode plans the files, writes the code and asks your chosen model to review how the pieces fit together. Pick up where you left off, request a change to one file or take the whole project with you as a ZIP.

[**Download the signed shortcut · 2.2**](https://github.com/DeMisterio/Iphone-VideCode/raw/refs/heads/main/downloads/Iphone-VideCode%202.2.shortcut) · [Install](#install-on-iphone) · [Try it](#build-your-first-project) · [Troubleshooting](#troubleshooting) · [MIT license](LICENSE)

> **2.2 is a release candidate targeting iOS 27.** The signed shortcut was imported on macOS 27.3. Physical iPhone and live model checks are still pending. See [what was tested](docs/VALIDATION.md).

## Install on iPhone

You need Apple Shortcuts, iCloud Drive and access to the Apple Intelligence **Use Model** action. ChatGPT is optional. The shortcut runs without a separate server, Python installation or API key on your phone.

1. Tap **Download the signed shortcut** above. If you downloaded this repository as a ZIP, unzip it in Files and open the `downloads` folder.
2. Open **Iphone-VideCode 2.2.shortcut** in Shortcuts. Review the actions and tap **Add Shortcut**. You can keep earlier versions installed.
3. Run **Iphone-VideCode 2.2**. Allow access to the project files when prompted. To check storage before using a model, choose **Settings & Tools → Test File Access**.

## Build your first project

Choose **New Project**, enter **Reading List** as the project name and paste this request.

```text
Build a phone-friendly reading list using index.html, style.css and app.js.
Let me add a book, mark it as read and remove it.
Save my list locally so it survives a page reload.
Use no external libraries. Include a helpful message when the list is empty.
```

Choose **Cloud** for a first run if it is available. Keep Shortcuts in the foreground and run one copy at a time. Progress notifications show which file is being written or reviewed.

The final message gives you a session folder. In **Files**, go to **iCloud Drive → Shortcuts → Iphone-VideCode → Projects → Reading List** and open that session.

```text
Reading List/
└── <session>/
    ├── Project/       Source files to keep, edit or share
    ├── History/       Earlier drafts accepted during this run
    ├── REPORT.md      Review results, missing files and manual checks
    └── state.json     Saved task, plan, source text and progress
```

**COMPLETE** means the model passed the project in static review. The shortcut never runs generated code. Read the files and `REPORT.md` before testing. For this example, after inspecting the project, open `index.html` in a browser on your computer. Add a book, mark it as read, reload, then delete it. Check that the empty-list message returns.

## Make a change

Run the shortcut again and choose **Current Project → Make Changes**. You can describe a general change or put a file path on the first line to target a specific file. For example, try this request.

```text
style.css
Make the text easier to read in dark mode and increase the space between buttons.
Keep the existing layout and class names.
```

Choose a model. The new session keeps the previous folder intact. If you edited the source files yourself, use **Import File Edits** before exporting.

## Manage projects

**Current Project** opens the active snapshot. **Recent Projects** lists the last 20 project names, newest first. Choose a name to see its status, step and last model. Older sessions stay in Files even after leaving the list.

| Project action | When to use it |
| --- | --- |
| **Continue** | Resume a paused run or make a finished project current. Finished projects need no model call. |
| **Make Changes** | Ask for a revision to the project or a specific file. |
| **Export ZIP** | Export the saved source files without calling a model. The ZIP is next to the new `Project/` folder. This leaves the current project and Recents unchanged. |
| **Project Details** | Look up the file list and session location without writing files. |
| **Save a Copy** | Give the project a different name. The copy becomes current and the original stays in Files. |
| **Import File Edits** | Read and review nonempty edits to known paths in the selected session’s `Project/` folder. Missing or empty files keep their saved contents. |

To open a specific version, choose **Open from Files** and select its `state.json`. Earlier projects appear in Recents after you continue, edit or copy them in 2.2. **Settings & Tools → Previous Checkpoint** opens the most recent global backup, which may belong to a different project.

## Choose a model

| Model | What it does |
| --- | --- |
| **Cloud** | Uses the Apple Intelligence cloud model. |
| **Cloud Pro** | Requests a larger context for longer files and tasks. |
| **On-Device** | Requests local generation. Project files still sync through iCloud Drive. |
| **ChatGPT** | Sends the task and relevant project content to the system ChatGPT extension when you choose it. Requires an available extension. |
| **Auto** | Starts with Cloud and can switch to On-Device after an unusable response. It can resume an interrupted cloud run locally. It never selects ChatGPT. |

## Troubleshooting

| What happened | What to do |
| --- | --- |
| The shortcut stopped before planning finished | Use **Open from Files** to select the session’s `Request.txt`, then try a different model. |
| The run paused or the model stopped responding | Check `REPORT.md`. Choose **Current Project → Continue** or open the session’s `state.json`. You can switch models. |
| The task is too long for On-Device | Shorten the request or choose **Cloud Pro** if available. |
| You want shorter runs | Go to **Settings & Tools → Step Limit**. Choose 6, 12, 24, 36 or 60 steps. The default is 36. Planning is separate. |
| A recent project is unavailable | Check that the session folder is available in iCloud Drive. Use **Open from Files** to pick another snapshot. |
| The ZIP is missing or incomplete | Check `REPORT.md` for missing files. Export includes saved sources only and needs at least one file. |
| You need a different set of files | Start a new project and list the required paths in your request. The file list is fixed during planning. |

## Limits and privacy

- Use 1–56 letters, digits, spaces, underscores or hyphens for the project name. Reusing a name groups sessions in one folder.
- Plan up to 12 text files with extensions and up to four nested folders. Use ASCII letters, numbers, underscores and hyphens in file and folder names.
- Tasks, code and review context may be shared with the selected model. Keep secrets out of prompts and files. Only open snapshots you trust.
- `Active.json` and `Previous.json` contain working snapshots. `Recent.txt` stores project names and session IDs. These live under `Projects/` in iCloud Drive. Use **Export ZIP** to share just the sources and inspect the archive first.

## For developers

The Mac build uses Python 3.10+ and the standard library. Run `make check` to test the generated workflow and `make build` to create the unsigned shortcut. See the [build and signing guide](docs/DEVELOPMENT.md), [validation record](docs/VALIDATION.md) and [changelog](CHANGELOG.md).

To report a problem, [open an issue](https://github.com/DeMisterio/Iphone-VideCode/issues/new) with your OS version, selected model, steps to reproduce and the error message. Remove personal data and avoid posting your project snapshots.

## License

[MIT](LICENSE) © 2026 DeMisterio
