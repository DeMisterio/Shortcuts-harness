"""Reproducible unsigned build. Signing runs only when explicitly selected."""

import argparse
import subprocess

from agent import RELEASE, Agent
from inspect_workflow import ACTIONS, ROOT, load
from validate import audit, validate


def build(variant, sign=False):
    name = RELEASE if variant == "main" else RELEASE + "-" + variant
    flow = Agent(variant).build()
    errors, _ = validate(flow.w)
    if errors:
        raise ValueError(errors)
    path = flow.write(name)
    if load(path) != flow.w:
        raise ValueError("Unsigned workflow changed during serialization")
    (ROOT / "diagnostics" / (name + ".audit.txt")).write_text(audit(flow.w))
    if sign:
        signed = path.with_name(name + ".shortcut")
        subprocess.run(
            ["shortcuts", "sign", "--mode", "anyone", "--input", path, "--output", signed], check=True
        )
        if not signed.read_bytes().startswith(b"AEA1") or load(signed)[ACTIONS] != flow.a:
            raise ValueError("Signed action mismatch")
    return path


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument(
        "variant",
        choices=["main", "fixture", "fixture-resume", "neon", "neon-resume", "neon-edit"],
        nargs="?",
        default="main",
    )
    p.add_argument("--sign", action="store_true")
    args = p.parse_args()
    build(args.variant, args.sign)
