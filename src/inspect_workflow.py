"""Lossless plist inspection and a compact, numbered action listing."""

import argparse
import json
import plistlib
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "original" / "NoteCode-v5-unsigned.shortcut"
ACTIONS = "WFWorkflowActions"
PARAM = "WFWorkflowActionParameters"
ID = "WFWorkflowActionIdentifier"
PREFIX = "is.workflow.actions."


def load(path=ORIGINAL):
    path = Path(path)
    blob = path.read_bytes()
    if blob.startswith(b"AEA1"):
        if blob[4:8] != bytes(4):
            raise ValueError("Only signed, unencrypted AEA profile 0 supported")
        # Verify the container against its embedded leaf key. This does not
        # validate the Apple trust chain. Import only via the Shortcuts app.
        cert = plistlib.loads(blob[12 : 12 + int.from_bytes(blob[8:12], "little")])[
            "SigningCertificateChain"
        ][0]
        run = subprocess.check_output
        pub = run(["openssl", "x509", "-inform", "DER", "-pubkey", "-noout"], input=cert)
        key = run(["openssl", "pkey", "-pubin", "-outform", "DER"], input=pub)[-65:]
        archive = run(["aea", "decrypt", "-i", str(path), "-sign-pub-value", "hex:" + key.hex()])
        with tempfile.TemporaryDirectory() as tmp:
            run(
                [
                    "aa",
                    "extract",
                    "-d",
                    tmp,
                    "-include-regex",
                    "^Shortcut[.]wflow$",
                    "-include-type",
                    "f",
                ],
                input=archive,
            )
            blob = (Path(tmp) / "Shortcut.wflow").read_bytes()
    return plistlib.loads(blob)


def listing(workflow):
    actions = workflow[ACTIONS]
    lookup = {a[PARAM].get("UUID"): str(i) for i, a in enumerate(actions, 1)}

    def fmt(x):
        if isinstance(x, list):
            return "[" + ", ".join(map(fmt, x)) + "]"
        if not isinstance(x, dict):
            return str(x).replace("\n", "\\n")
        if x.get("Type") == "ActionOutput":
            return "#" + lookup.get(x["OutputUUID"], "?")
        if x.get("Type") == "Variable":
            return "$" + x["VariableName"] if "VariableName" in x else fmt(x["Variable"])
        if x.get("WFSerializationType") == "WFTextTokenString":
            v = x["Value"]
            refs = iter(
                sorted(
                    v.get("attachmentsByRange", {}).items(), key=lambda kv: int(kv[0][1:].split(",")[0])
                )
            )
            return re.sub("\ufffc", lambda _: fmt(next(refs, ("", {}))[1]), fmt(v["string"]))
        if "WFSerializationType" in x:
            return fmt(x.get("Value"))
        return " ".join(
            k.removeprefix("WF") + "=" + fmt(v)
            for k, v in x.items()
            if k not in ("UUID", "GroupingIdentifier", "WFControlFlowMode")
        )

    depth = 0
    for i, a in enumerate(actions, 1):
        p = a[PARAM]
        k = a[ID].removeprefix(PREFIX)
        m = p.get("WFControlFlowMode")
        if m in (1, 2):
            depth -= 1
        if k == "setvariable":
            s = "$" + p["WFVariableName"] + " = " + fmt(p.get("WFInput"))
        else:
            s = ({1: "else ", 2: "end "}.get(m, "") + k + " " + fmt(p)).strip()
        yield f"{i:04} {'  ' * depth}{s}"
        if m in (0, 1):
            depth += 1


if __name__ == "__main__":
    from agent import RELEASE

    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", default=ROOT / "build" / (RELEASE + "-unsigned.shortcut"))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--actions", type=int, nargs="+")
    opts = parser.parse_args()
    w = load(opts.file)
    if opts.actions:
        for i in opts.actions:
            print(i, w[ACTIONS][i - 1])
    elif opts.json:
        print(json.dumps(w, indent=2, ensure_ascii=False, default=str))
    else:
        print(*listing(w), sep="\n")
