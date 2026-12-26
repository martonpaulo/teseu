"""Build layout B (a usual layout: one package) of the same server in four commits, from marked sources."""
import re, shutil, subprocess, sys
from pathlib import Path
src, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
if out.exists(): shutil.rmtree(out)
out.mkdir(parents=True)
def git(*a): subprocess.run(["git", *a], cwd=out, check=True, capture_output=True)
def cut(text, step):
    keep = {"step1": step >= 1, "step2": step >= 2, "step3": step >= 3, "day1only": step < 2}
    for tag, on in keep.items():
        pattern = rf"[ \t]*//<{tag}>\n(.*?)[ \t]*//</{tag}>\n"
        text = re.sub(pattern, (lambda m: m.group(1)) if on else "", text, flags=re.S)
    return text
files = {0: ["go.mod", "main.go", "main_test.go"], 1: [], 2: ["filestore.go", "filestore_test.go"], 3: ["remind.go", "remind_test.go"]}
git("init", "-q")
names = ["day one", "step 1: version 2 of the API", "step 2: a file store next to the stand-in", "step 3: a job that sends reminders"]
present = []
for step in range(4):
    present += files[step]
    for f in present:
        (out / f).write_text(cut((src / f).read_text(), step))
    subprocess.run(["gofmt", "-w", "."], cwd=out, check=True)
    git("add", "-A"); git("-c", "user.name=trial", "-c", "user.email=trial@example.com", "-c", "commit.gpgsign=false", "commit", "-qm", names[step])
print("built", out)
