"""Build layout A (the shape of Teseu) of the Lend server in four commits: day one and three growth steps."""
import re, shutil, subprocess, sys
from pathlib import Path
src = Path(sys.argv[1]).resolve()   # examples/go
out = Path(sys.argv[2]).resolve()
if out.exists(): shutil.rmtree(out)
out.mkdir(parents=True)
def git(*a): subprocess.run(["git", *a], cwd=out, check=True, capture_output=True)
def put(rel, text=None):
    p = out / rel; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text if text is not None else (src / rel).read_text())
def commit(msg):
    subprocess.run(["gofmt", "-w", "."], cwd=out, check=True)
    git("add", "-A"); git("-c", "user.name=trial", "-c", "user.email=trial@example.com", "-c", "commit.gpgsign=false", "commit", "-qm", msg)

git("init", "-q")
# Day one: the core, a stand-in store, version 1 of the API, the import check.
for rel in ["go.mod", "core/loan.go", "edges/memstore/store.go", "edges/memstore/store_test.go", "edges/storetest/storetest.go",
            "forms/api/v1/v1.go", "forms/api/testdata/v1-loans.txt", "tool/checkcore/main.go", "tool/checkcore/main_test.go", "tool/checkcore/allowed.txt"]:
    put(rel)
core_test_full = (src / "core/core_test.go").read_text()
core_test = re.sub(r"// Rule 19:.*?\n}\n\n", "", core_test_full, flags=re.S)
put("core/core_test.go", core_test)
routes = (src / "forms/api/routes.go").read_text()
routes_v1 = routes.replace('\tv2 "example.com/lend/forms/api/v2"\n', "").replace('\tmux.Handle("/v2/", v2.Handler(svc, now))\n', "\t_ = now\n")
put("forms/api/routes.go", routes_v1)
main = (src / "forms/api/main.go").read_text()
main_mem = main.replace('\t"example.com/lend/edges/filestore"\n', "").replace(
    '\tdata := flag.String("data", "", "path of the data file; empty keeps the loans in memory")\n', "").replace(
    '\tif *data != "" {\n\t\tstore = filestore.Store{Path: *data}\n\t}\n', "")
put("forms/api/main.go", main_mem)
api_test = (src / "forms/api/api_test.go").read_text()
blocks = api_test.split("\n\n// ")
day_one = [b for b in blocks if not b.startswith(("Rule 14.3", "Both versions"))]
put("forms/api/api_test.go", "\n\n// ".join(day_one).replace('[]string{"v1", "v2"}', '[]string{"v1"}'))
commit("day one")

# Step 1: version 2 of the API.
put("forms/api/v2/v2.go"); put("forms/api/testdata/v2-loans.txt"); put("forms/api/routes.go", routes)
put("forms/api/api_test.go")
commit("step 1: version 2 of the API")

# Step 2: another database.
put("edges/filestore/store.go"); put("edges/filestore/store_test.go"); put("forms/api/main.go", main)
commit("step 2: a file store next to the stand-in")

# Step 3: a scheduled job that sends reminders.
put("core/remind.go"); put("edges/outbox/outbox.go")
for rel in ["forms/job/main.go", "forms/job/job.go", "forms/job/job_test.go"]: put(rel)
remind_test = core_test_full.split("// Rule 19:", 1)[1].split("// Rule 14:", 1)[0]
put("core/remind_test.go", 'package core\n\nimport (\n\t"testing"\n\t"time"\n)\n\n// Rule 19:' + remind_test.rstrip() + "\n")
commit("step 3: a job that sends reminders")
print("built", out)
