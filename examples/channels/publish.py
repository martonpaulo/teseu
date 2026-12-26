"""Publish one version of a Go module to a file-based module proxy (the GOPROXY protocol is plain files)."""
import json, sys, zipfile
from pathlib import Path
proxy, src, module, version = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
at = proxy / module / "@v"
at.mkdir(parents=True, exist_ok=True)
(at / f"{version}.info").write_text(json.dumps({"Version": version, "Time": "2026-12-26T00:00:00Z"}))
(at / f"{version}.mod").write_text((src / "go.mod").read_text())
with zipfile.ZipFile(at / f"{version}.zip", "w") as z:
    for f in sorted(src.rglob("*")):
        if f.is_file():
            z.write(f, f"{module}@{version}/{f.relative_to(src).as_posix()}")
listed = (at / "list").read_text().split() if (at / "list").exists() else []
if version not in listed:
    listed.append(version)
(at / "list").write_text("\n".join(listed) + "\n")
print("published", version)
