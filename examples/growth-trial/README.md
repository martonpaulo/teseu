# Growth trial

The Go server grown by three steps in two layouts, one commit for each step. [The evidence](../../docs/evidence.md#runs-of-the-examples) has the counts.

- A is the [Go example](../go/). `build_a.py` takes its day one from that folder and adds one step for each commit.
- B is one Go package. `b_src/` holds its last state, with marks such as `//<step1>` around the code that each step adds. `build_b.py` removes the marked code of the later steps.

Run it from the root of this repository, with two empty folders:

```text
python3 examples/growth-trial/build_a.py examples/go /tmp/trial-a
python3 examples/growth-trial/build_b.py examples/growth-trial/b_src /tmp/trial-b
bash examples/growth-trial/count.sh /tmp/trial-a
bash examples/growth-trial/count.sh /tmp/trial-b
```

To check a step against rule 7, run this inside `/tmp/trial-a`. The path to the record is relative to that folder:

```text
git diff --name-status -M HEAD~1 HEAD | PYTHONPATH=REPO/examples/python python3 -m tool.growth_check REPO/examples/growth-trial/a_record.md
```

The same person wrote the examples and the steps, so the trial is not blind.
