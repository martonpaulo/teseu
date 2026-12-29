"""Build the checker as one file that Python runs, the same bytes for the same source.

    python3 tool/build_pyz.py OUT.pyz

It prints the SHA-256, which a project's teseu.pin holds.
"""

import hashlib
import io
import sys
import zipfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "src"
MAIN = "import sys\n\nfrom teseu.forms.command import main\n\nsys.exit(main())\n"
DAY = (2026, 1, 1, 0, 0, 0)  # a fixed date, so the time of the build changes no byte


def build(source: Path = SOURCE) -> bytes:
    held = io.BytesIO()
    held.write(b"#!/usr/bin/env python3\n")
    files = {path.relative_to(source).as_posix(): path.read_bytes() for path in source.rglob("*") if path.suffix in (".py", ".json")}
    with zipfile.ZipFile(held, "w", zipfile.ZIP_STORED) as archive:
        for name, data in sorted({**files, "__main__.py": MAIN.encode()}.items()):
            entry = zipfile.ZipInfo(name, DAY)
            entry.external_attr = 0o644 << 16
            entry.create_system = 3
            archive.writestr(entry, data)
    return held.getvalue()


if __name__ == "__main__":
    data = build()
    Path(sys.argv[1]).write_bytes(data)
    print(hashlib.sha256(data).hexdigest())
