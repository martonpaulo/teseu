# The checker

The checker holds the rules that a program can judge: [2](../rules.md#2-a-list-of-what-the-core-may-use), [17](../rules.md#17-each-part-is-checked-alone-with-a-budget), [18](../rules.md#18-a-check-proves-that-it-can-fail) and [20](../rules.md#20-a-broken-rule-is-written-down). It also holds the parts of [1](../rules.md#1-three-places) and [15](../rules.md#15-know-what-others-promise-you) that leave a trace in files. A person or an agent reviews the others. The checker prints their numbers at the end of each run, so nobody reads its pass as a pass for them.

It is a Python program with no package to install. It needs Python 3.11 or later, on Linux or macOS. The project that it checks can use another language.

## Contents

- [Try it](#try-it)
- [The base file](#the-base-file)
- [What it refuses](#what-it-refuses)
- [Which checks run](#which-checks-run)
- [The budget](#the-budget)
- [The proof](#the-proof)
- [What it does not see](#what-it-does-not-see)

## Try it

To use it on one computer, run `pip install teseu`, or `uvx teseu check` with no installation. To give everybody the same version, copy [the runner and its pin](runner.md) to the project. To try it first, run it from a copy of this repository:

```sh
cd examples/living
export PYTHONPATH=../../checker/src
python3 -m teseu check
```

| Command | What it does |
| :--- | :--- |
| `teseu check` | Judges the shape, then runs the checks of all parts |
| `teseu check --since main` | Runs only the checks of the parts that changed since `main` |
| `teseu check store` | Runs only the checks of the part `store` |
| `teseu shape` | Judges the shape and runs no check |
| `teseu prove` | Plants breaks and says if each one was caught |
| `teseu report ~/projects` | [Compares the pins and the shared files](runner.md#the-report) of many projects |
| `teseu schema` | Prints the JSON Schema of the base file |

| Exit | Meaning |
| ---: | :--- |
| 0 | Nothing broke |
| 1 | A rule or a check broke |
| 2 | It could not judge, for example because a part has no file |

## The base file

One file, `teseu.toml`, at the root of the project. Its [schema](../../checker/src/teseu/teseu.schema.json) names every field, and the checker reads the file with that same schema.

```toml
version = 1

[[part]]
name = "core"
place = "core"
files = ["core/**"]
tests = ["tests/test_core.py"]
allow = ["dataclasses", "datetime"]

[[part.check]]
run = "python3 -m unittest tests.test_core"
seconds = 10
memory_mb = 100

[[part]]
name = "store"
place = "edge"
files = ["edges/**"]
tests = ["tests/test_store.py"]
reads = ["samples/**"]
uses = ["core"]

[[part.check]]
run = "python3 -m unittest tests.test_store"
seconds = 10
memory_mb = 100

[[outside]]
name = "The files of the operating system"
part = "store"
promised = true
breaks = "loud"
version = "Python 3.15.3"
checked = "2026-12-29"

[[exception]]
rule = 2
file = "core/report.py"
reason = "It reads the clock. The date becomes a value in the next change of reports."
```

- **`place`** is `core`, `edge`, `form` or `tool`.
- **`uses`** names the parts that this part may import. A core uses only cores, and an edge uses only cores.
- **`joins`**, in a form, names the files that [join the parts](../rules.md#4-one-place-joins-the-parts). They may import every part that is no tool.
- **`allow`**, in a core, names what the core may import from outside, each name exact.
- **`reads`** names the files that are not code and that the part opens, such as samples.
- **`roots`**, at the top, names the folders where Python modules start, such as `src`.
- **`ignore`**, at the top, names source files that are not yours, such as generated files.

In a pattern, `*` stays in one folder and `**` crosses folders.

The four examples have a base file: [Python](../../examples/python/teseu.toml), [Go](../../examples/go/teseu.toml), [JavaScript](../../examples/js/teseu.toml) and [Sprout](../../examples/living/teseu.toml). The checker has [its own](../../checker/teseu.toml), and each push checks all five.

## What it refuses

| Rule | It fails when |
| :--- | :--- |
| 1 | A source file is in no part, or a file imports a part that it may not use |
| 2 | A core file imports a name that is not on the list, or a name that is computed when the program runs |
| 15 | An edge records no outside thing, or a thing has no reason and probe, or no test, where the rule asks for them |
| 17 | A part has no check, or a check fails or passes its budget |
| 20 | An exception matches nothing. Remove it, so the list only holds present breaks |

An exception names one rule, one file and the reason. There is no pattern and no option on the command line for it. The list grows only by a change to the base file, which a reviewer sees.

## Which checks run

`--since` reads the changed files from Git: committed, edited and new. A part runs when one of its files, tests or read files changed, or when a part that it uses is touched. The output gives the reason:

```text
skip core: nothing that it holds, reads or uses changed
run store: samples/json/v1.json changed, and the part reads it
  pass: python3 -m unittest tests.test_store: 0.1 s of 10, ...
run forms: it uses store, which is touched
```

A change to the base file runs all parts. On the main branch, run `teseu check` with no option.

## The budget

The checker keeps the time and the largest memory of the last five runs of each check, in `.teseu/runs.json`. Git ignores that folder. It compares the median with the budget: at 80 % it warns, and over 100 % it fails. A run is stopped at twice its seconds, and fails.

- A new computer, such as each run of a hosted build, has no earlier run. The median is then that one run.
- The memory is read when the check ends, so a check is not stopped for its memory. The number is never under that of the checker itself, about 20 MB.

## The proof

`teseu prove` plants breaks in a copy of your files in memory, with your own base file, and writes nothing. For Sprout it prints:

```text
caught: an import that is not on the list, in core/teseu_planted.py
caught: a computed import, in core/teseu_planted.py
caught: the part core with no file
caught: a source file in no part
caught: an exception that nothing needs
caught: a check that runs past its limit
caught: a check that fails
prove: planted 7 breaks, missed 0
```

## What it does not see

- **A call with no import**, such as `open` in Python, `fetch` in JavaScript or the clock behind an allowed name. Add [ast-grep](../../examples/tool-trials/rules/) as a check of the core.
- **The imports of another language.** It reads Python, Go, JavaScript and TypeScript. A file of Swift, Rust or another known language in a core breaks rule 2. An exception in the base file can name what checks it instead.
- **A path alias** of a JavaScript build tool, such as `@/core`. It reads it as an outside name, so a core refuses it and another part lets it pass.
