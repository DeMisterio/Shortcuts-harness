"""Read-only native export check. Run after a successful Shortcuts execution."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from agent import PATHS, RECENT_FORMAT, SESSION
from fixtures import SOURCES

BASE = Path.home() / "Library/Mobile Documents/iCloud~is~workflow~my~workflows/Documents"


def check(root, fixture=False):
    state = json.loads((root / "Active.json").read_text())
    assert re.fullmatch(SESSION.replace(r"\z", r"\Z"), state["Session"])
    assert re.fullmatch(PATHS.replace(r"\z", r"\Z"), state["Paths"])
    if "ProjectName" in state:
        assert re.fullmatch(r"[\w -]{1,56}", state["ProjectName"])
        root = root / state["ProjectName"]
    d = root / state["Session"]
    assert json.loads((d / "state.json").read_text()) == state
    assert (d / "REPORT.md").is_file()
    paths = state["Paths"].splitlines()
    expected = {p: state[f"body{i}"] for i, p in enumerate(paths, 1) if f"body{i}" in state}
    actual = {
        str(f.relative_to(d / "Project")): f.read_bytes()
        for f in (d / "Project").rglob("*")
        if f.is_file()
    }
    assert actual == {k: v.encode() for k, v in expected.items()}, "Project differs from state"
    if fixture:
        assert expected == SOURCES
        assert (state["Status"], state["Step"]) == ("COMPLETE", "7")
        assert re.fullmatch(SESSION.replace(r"\z", r"\Z"), state["Parent"])
        prior = json.loads((root / state["Parent"] / "state.json").read_text())
        assert (prior["Status"], prior["Step"]) == ("PAUSED", "1")
        assert prior["Session"] == state["Parent"]
        index = (root.parent / "Recent.txt").read_text()
        assert re.fullmatch(RECENT_FORMAT.replace(r"\z", r"\Z"), index)
        assert index.splitlines()[1] == state["ProjectName"] + "|" + state["Session"]
    print(d, state["Status"], state["Step"])
    for k, data in actual.items():
        print(k, len(data), hashlib.sha256(data).hexdigest())
    if state["Status"] == "COMPLETE":
        assert len(paths) == len(actual)
        assert all(state[f"ok{i}"] == "yes" for i in range(1, len(paths) + 1))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("variant", choices=["Fixture", "Neon", "Release", "main"])
    v = p.parse_args().variant
    check(
        BASE / ("Iphone-VideCode/Projects" if v == "main" else f"Iphone-VideCode-Tests/{v}"),
        v == "Fixture",
    )
