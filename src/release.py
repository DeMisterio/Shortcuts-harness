"""Package an already signed, verified release. Only named files enter the archives."""

from hashlib import sha256
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from agent import PROJECT_NAME, RELEASE, VERSION, Agent
from inspect_workflow import ACTIONS, ROOT, load
from validate import validate

SLUG = f"{PROJECT_NAME}-{VERSION}"
SHORTCUT = RELEASE + ".shortcut"
GUIDE = (
    "README.md", "LICENSE", "CHANGELOG.md",
    "docs/USAGE.md", "docs/VALIDATION.md", "docs/DEVELOPMENT.md",
    "docs/assets/header.svg", "docs/assets/add.svg", "docs/assets/install.png",
)
SOURCE = GUIDE + (
    "Makefile", ".gitignore",
    "src/agent.py", "src/build.py", "src/fixtures.py", "src/inspect_workflow.py",
    "src/models.py", "src/prompts.py", "src/release.py", "src/validate.py", "src/workflow.py",
    "tests/check_files.py", "tests/simulator.py", "tests/test_agent.py", "tests/test_release.py",
    "tests/neon.txt", "tests/neon-change.txt",
)


def verified_shortcut(path):
    data = path.read_bytes()
    if not data.startswith(b"AEA1"):
        raise ValueError("A signed Shortcuts archive is required")
    workflow = load(path)
    errors, _ = validate(workflow)
    if errors or workflow[ACTIONS] != Agent().build().a:
        raise ValueError("Signed actions differ from the current validated build. Run make sign.")
    return data


def archive(path, files):
    with ZipFile(path, "w") as out:
        for name, data in files.items():
            entry = ZipInfo(f"{SLUG}/{name}")
            entry.external_attr = 0o100644 << 16
            out.writestr(entry, data, compress_type=ZIP_DEFLATED)
    with ZipFile(path) as check:
        if check.testzip() or check.namelist() != [f"{SLUG}/{name}" for name in files]:
            raise ValueError(f"Invalid archive {path.name}")


def package():
    signed = verified_shortcut(ROOT / "build" / SHORTCUT)
    source = {name: (ROOT / name).read_bytes() for name in SOURCE}
    dest = ROOT / "dist"
    dest.mkdir(exist_ok=True)
    installer = dest / SHORTCUT
    bundle = dest / (SLUG + ".zip")
    code = dest / (SLUG + "-source.zip")
    installer.write_bytes(signed)
    archive(bundle, {SHORTCUT: signed, **{name: source[name] for name in GUIDE}})
    archive(code, source)
    checksums = "".join(
        f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n"
        for path in (installer, bundle, code)
    )
    (dest / "SHA256SUMS").write_text(checksums, encoding="utf-8")
    print(checksums, end="")


if __name__ == "__main__":
    package()
