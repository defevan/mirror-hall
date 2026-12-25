#!/usr/bin/env python3
"""Extract reviewed GPL tool sources from exact upstream Git commits.

Use an existing trusted clone with --reference, or fetch exact pins into
a disposable private Git object store. Never vendor either dependency.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/ValadAmoleo/Amoleo-OS.git"
PINS = {
    "upstream": (
        "38e6ab3a4a6a0083f040b3fd375ae54ac56dd283",
        {
            "tools/x7-menu/asm.py": "aa3ec0d3a9a9759adf42c808c422387e2d9d69f24e01e755147dd2e36cc07727",
            "tools/x7-menu/sm83.py": "0e1d61267e0f11d6636d25c8be9a397651f4e1842ce2941bfaf071d402647506",
        },
    ),
    "timing-reference": (
        "b44b3910d4391ada9d805c3289b670e725481216",
        {
            "tools/x7-menu/emulate.py": "88eddb417d242e8a620f89800fe53e6ce0c4337d921c07e3602f336e7d286a8b",
            "tools/x7-menu/patch_screen.py": "8e69452690cf169bba305907bcf0eeb416365c2cb4f07970a0b5ff807579af37",
            "tools/x7-menu/help_text.py": "7287fe645a0f62a84805e9483628150c3553ab8e5ecac6e10efd30c2ea03fa13",
            "tools/x7-menu/asm.py": "286e788f649436298bf9e5f7d6f340966193cc77a81e9002b270267422be0584",
            "tools/x7-menu/sm83.py": "0e1d61267e0f11d6636d25c8be9a397651f4e1842ce2941bfaf071d402647506",
            "common/slot_help.h": "77ff9a8164e4e4b702552d29a27efc6fa9c1412f51f26c9ca6311410329585cd",
        },
    ),
}


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def extract(repo, destination, commit, files):
    if git(repo, "rev-parse", commit + "^{commit}").decode().strip() != commit:
        raise ValueError("Incorrect dependency commit")
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Refusing to overwrite existing dependency directory")
    contents = {}
    for name, digest in files.items():
        data = git(repo, "show", f"{commit}:{name}")
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected dependency checksum: {name}")
        contents[name] = data
    for name in ("LICENSE", "NOTICE.md"):
        contents[name] = git(repo, "show", f"{commit}:{name}")
    with tempfile.TemporaryDirectory(prefix=".dependency-", dir=ROOT) as tmp:
        stage = Path(tmp) / "tree"
        stage.mkdir(mode=0o700)
        for name, data in contents.items():
            path = stage / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        (stage / "PIN").write_text(f"{URL}\n{commit}\n")
        stage.rename(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, help="existing trusted upstream Git clone")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="mirror-hall-dependencies-") as tmp:
        repo = args.reference.resolve() if args.reference else Path(tmp)
        if not args.reference:
            subprocess.run(["git", "init", "--bare", str(repo)], check=True)
            for commit, _ in PINS.values():
                subprocess.run(["git", "-C", str(repo), "fetch", "--depth=1", URL, commit], check=True)
        for name, (commit, files) in PINS.items():
            extract(repo, ROOT / name, commit, files)
            print(f"Verified pinned {name}: {commit}")


if __name__ == "__main__":
    main()
