"""Public packages must be self-contained and keep local data private."""

import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from inspect_workflow import ROOT
from release import GUIDE, SLUG, SOURCE, archive, verified_shortcut


class ReleaseTests(unittest.TestCase):
    def test_source_manifest(self):
        self.assertIn("LICENSE", GUIDE)
        self.assertTrue(set(GUIDE) <= set(SOURCE))
        self.assertEqual(len(set(SOURCE)), len(SOURCE))
        for name in SOURCE:
            self.assertTrue((ROOT / name).is_file(), name)
            self.assertNotRegex(name, r"(^|/)(original|benchmark|diagnostics|build|dist|\.\.)/")
            self.assertNotRegex(name, r"\.(shortcut|json|zip|log|pyc)$")
            self.assertFalse((ROOT / name).is_symlink())

    def test_archive_has_only_selected_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Active.json").write_text("private")
            path = root / "release.zip"
            archive(path, {"README.md": b"demo"})
            with ZipFile(path) as package:
                self.assertEqual(package.namelist(), [SLUG + "/README.md"])
                self.assertEqual(package.read(SLUG + "/README.md"), b"demo")

    def test_unsigned_input_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "unsigned.shortcut"
            path.write_bytes(b"bplist00")
            with self.assertRaisesRegex(ValueError, "signed"):
                verified_shortcut(path)
