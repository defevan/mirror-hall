"""Rebuild exact historical V11/V12/V13 from tracked Git sources, never old private ROMs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

COMMIT = "2d2f008e7b7e947c4804bf9423940c41efa2393c"
SHA256 = "76caf8f3b019100496973f859502ff73429190dc9d4714583a3a3f504c66dc76"


def rebuild(root,commit,sha256):
    root=Path(root).resolve()
    with tempfile.TemporaryDirectory(prefix="reference-source-", dir=root/"private") as tmp:
        baseline=Path(tmp)
        (baseline/"src").mkdir()
        for name in ("patch.py","src/browser.asm"):
            data=subprocess.check_output(["git","-C",str(root),"show",f"{commit}:{name}"])
            (baseline/name).write_bytes(data)
        # Only existing pinned GPL assembler sources, not a vendor binary.
        (baseline/"upstream").symlink_to(root/"upstream",target_is_directory=True)
        # Fresh interpreter ensures the reference build uses the exact pinned
        # assembler rather than any timing simulator module already imported.
        subprocess.run([sys.executable,"-B","-c",
            "import json,sys,patch; from pathlib import Path; "
            "data,labels,_,_=patch.build(Path(sys.argv[1]).read_bytes()); "
            "Path('reference.bin').write_bytes(data); "
            "Path('labels.json').write_text(json.dumps(labels))",
            str(root/"private/original/GBCOS.BIN")],cwd=baseline,check=True)
        rom=(baseline/"reference.bin").read_bytes()
        labels=json.loads((baseline/"labels.json").read_text())
        assert hashlib.sha256(rom).hexdigest()==sha256
        return rom,labels


def rebuild_v11(root):
    return rebuild(root, COMMIT, SHA256)


def rebuild_v12(root):
    return rebuild(root, "5b4a656c0aace75637767f1301a13cffe925b942",
                   "6b7bed95d051e30ecef1aece89139fe93c7c05f07fcff05d546f1cabc9c5705c")


def rebuild_v13(root):
    return rebuild(root, "1ce409e44b49f0c4997b4cf0730786aa6fd2a3a0",
                   "49341ee59e25446c275bb6b7826f41fbe6dd3d151fe53a560c97516fdce9bd54")
