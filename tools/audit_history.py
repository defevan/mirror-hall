#!/usr/bin/env python3
"""Source-only repository pre-publication guard (read-only).

Review and extend the allowlist deliberately for new source files.
A scan is not a substitute for manual provenance/licensing review.
"""
import collections
import hashlib
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ALLOW = {
    ".gitignore", "LICENSE", "README.md", "CONTRIBUTING.md",
    "assets/LICENSE-community.txt", "assets/NOTICE", "assets/hooded.png",
    "docs/media/gameplay.gif", "docs/media/gameplay.mp4",
    "patch.py", "requirements.txt", "src/arrow-art.asm",
    "src/browser.asm", "src/glyphs.asm", "src/make_art.py",
    "src/walk-art1.asm", "src/walk-art2.asm", "tests/rebuild_reference.py", "tests/synthetic_fixture.py",
    "tools/setup_dependencies.py", "tools/audit_history.py",
}
TEST = re.compile(r"tests/(?:check|extra|art|startup|cancel|buttons)_v[0-9]+\.py")
MIT_PNG_SHA256 = "8098fb86f66ff9796d2f9f8f2a9f01c45746b7f7608fd6b28fc687e976a63682"
# Exact owner-reviewed synthetic capture, not an executable or ROM artifact.
DEMO_MEDIA_SHA256 = {
    "docs/media/gameplay.gif": "8342a762b6af8975355c25cfa789c2c59926a76f1c42c68a8202a29cdbe4e7b1",
    "docs/media/gameplay.mp4": "23f918796cdfea850686868637b49be1fef054d586b40b65343ce4e1d6539ed6",
}
SUSPICIOUS = {
    "private path": re.compile(rb"(?<![A-Za-z0-9])/(?:home|Users|root|workspace)/[A-Za-z0-9_.-]+"),
    "private key": re.compile(rb"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----"),
    "token": re.compile(rb"(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}|sk-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{20,})"),
    "disassembly dump": re.compile(rb"^\s*[0-9a-f]{5}:[0-9a-f]{4}\s+[0-9a-f]{2,6}\s+", re.M | re.I),
}


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def require(condition, message):
    if not condition:
        raise SystemExit("Audit failed: " + message)


def audit():
    refs=git("rev-list","--all").decode().splitlines()
    require(refs, "no history")
    paths=collections.defaultdict(set)
    for commit in refs:
        for row in git("ls-tree","-rz",commit).split(b"\0"):
            if not row:
                continue
            fields, rawpath=row.split(b"\t",1)
            mode,kind,sha=fields.decode().split()
            path=rawpath.decode("utf-8")
            require(mode=="100644" and kind=="blob", "nonregular historical tracked object")
            require(path in ALLOW or TEST.fullmatch(path), "historical path outside source allowlist")
            paths[sha].add(path)
    # Audit staged content as well; untracked private/ and tool dirs are
    # excluded by design, never opened or printed.
    for row in git("ls-files","-sz").split(b"\0"):
        if not row:
            continue
        fields,rawpath=row.split(b"\t",1)
        mode,sha,stage=fields.decode().split()
        path=rawpath.decode("utf-8")
        require(mode=="100644" and stage=="0", "nonregular or conflicted index object")
        require(path in ALLOW or TEST.fullmatch(path), "index path outside source allowlist")
        paths[sha].add(path)
    counts=collections.Counter()
    objects=git("cat-file","--batch-all-objects","--batch-check=%(objectname) %(objecttype) %(objectsize)")
    for row in objects.decode().splitlines():
        sha,kind,size=row.split()
        counts[kind]+=1
        if kind!="blob":
            continue
        require(sha in paths, "unreferenced blob; manually review object inventory")
        require(int(size)<=1024*1024, "oversized blob")
        data=git("cat-file","blob",sha)
        if paths[sha]=={"assets/hooded.png"}:
            require(hashlib.sha256(data).hexdigest()==MIT_PNG_SHA256, "MIT asset checksum")
            continue
        if len(paths[sha]) == 1 and next(iter(paths[sha])) in DEMO_MEDIA_SHA256:
            require(hashlib.sha256(data).hexdigest() ==
                    DEMO_MEDIA_SHA256[next(iter(paths[sha]))],
                    "synthetic gameplay demo checksum")
            continue
        require(b"\0" not in data, "unexpected binary blob")
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            require(False,"unexpected non-UTF-8 blob")
        for name,pattern in SUSPICIOUS.items():
            require(not pattern.search(data),name+" pattern in "+", ".join(sorted(paths[sha])))
    require(not git("fsck","--full","--no-reflogs","--unreachable").strip(),
            "unreachable objects; review before publication")
    print(f"Source-only history audit: {len(refs)} commits, {dict(counts)}, "
          "only the exact MIT PNG and reviewed synthetic gameplay media; no suspicious text patterns.")


if __name__=="__main__":
    audit()
