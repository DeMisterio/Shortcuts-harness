<p align="center">
  <img src="docs/assets/header.svg" width="100%" alt="Shortcuts-harness — Build a project from a prompt on iPhone.">
</p>

<p align="center">
  <strong>A coding harness for Apple Intelligence inside Apple Shortcuts.</strong><br>
  Describe what you want to build. The shortcut plans the files, saves each step in iCloud Drive<br>
  and asks the model to review the code. Resume later or export the sources as a ZIP.
</p>

<p align="center">
  <a href="https://www.icloud.com/shortcuts/d8fc11fd55344b759641a0ab0ef5ea03"><img src="docs/assets/add.svg" width="228" alt="Add to Shortcuts via iCloud"></a>
</p>

<p align="center">
  <a href="docs/USAGE.md"><strong>User guide</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/DeMisterio/Shortcuts-harness/raw/refs/heads/main/downloads/Iphone-VideCode%202.2.shortcut">Signed download</a> &nbsp; · &nbsp;
  <a href="docs/VALIDATION.md">Test results</a> &nbsp; · &nbsp;
  <a href="LICENSE">MIT license</a>
</p>

## Install on iPhone

You’ll need Shortcuts, iCloud Drive and access to the Apple Intelligence **Use Model** action. No API key, server or Python installation is required on your phone.

1. [Open the shortcut in iCloud](https://www.icloud.com/shortcuts/d8fc11fd55344b759641a0ab0ef5ea03). The shared 2.2 release still appears as **Iphone-VideCode 2.2**.
2. Review the actions and tap **Add Shortcut**.
3. Run it, choose **New Project** and allow file access when prompted.

<details>
<summary><strong>On a computer? Scan to install on your iPhone</strong></summary>

<p align="center">
  <a href="https://www.icloud.com/shortcuts/d8fc11fd55344b759641a0ab0ef5ea03"><img src="docs/assets/install.png" width="204" alt="QR code for the iCloud shortcut"></a><br>
  Open Camera on your iPhone and point it at this code.
</p>

</details>

## Try a reading list

Name the project **Reading List** and paste this prompt.

```text
Build a reading list with index.html, style.css and app.js.
Let me add a book, mark it as read and remove it.
Save my list locally so it survives a page reload.
Make it easy to use on a phone. Use no external libraries.
```

Choose **Cloud** if available and keep Shortcuts open. You can also [choose another model](docs/USAGE.md#choose-a-model), including **On-Device** or the optional **ChatGPT** extension. Auto never sends your project to ChatGPT.

When the run finishes, open the session shown in the final message under **Files → iCloud Drive → Shortcuts → Iphone-VideCode → Projects → Reading List**.

| In your session | What you get |
| --- | --- |
| `Project/` | The source files you can edit or export |
| `REPORT.md` | Review findings, missing files and steps to test the result |
| `state.json` | The checkpoint you can reopen from Files |
| `History/` | Earlier drafts accepted during this run |

**The shortcut never runs generated code.** A **COMPLETE** result means it passed the model’s static review. Inspect the files before running them.

## Keep working

- **[Change one file](docs/USAGE.md#make-a-change)** — Choose **Make Changes** and put the file path on the first line.
- **[Resume a project](docs/USAGE.md#manage-projects)** — Pick one of your last 20 projects or open an older `state.json`.
- **[Export a ZIP](docs/USAGE.md#export-a-zip)** — Save the source files without calling a model.

[Fix a paused run](docs/USAGE.md#troubleshooting) · [Limits and privacy](docs/USAGE.md#limits-and-privacy) · [Report an issue](https://github.com/DeMisterio/Shortcuts-harness/issues/new)

---

**Shortcuts-harness 2.2** · Release candidate for iOS 27. Tested with fixtures on macOS 27.3. Physical iPhone and live model checks are pending.

[Build on Mac](docs/DEVELOPMENT.md) · [Changelog](CHANGELOG.md) · [MIT](LICENSE) © 2026 DeMisterio
