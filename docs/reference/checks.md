# Checks and budgets

This page shows [rule 2](../rules.md#2-a-list-of-what-the-core-may-use), [rule 7](../rules.md#7-growth-adds-and-does-not-move), [rule 17](../rules.md#17-each-part-is-checked-alone-with-a-budget), [rule 18](../rules.md#18-a-check-proves-that-it-can-fail) and [rule 20](../rules.md#20-a-broken-rule-is-written-down) in code. The checks in the examples are small on purpose. They show the behavior in code that you can copy. [The checker](checker.md) does the same work for a whole project, from one file.

## A list of what the core may use

[`checkcore`](../../examples/go/tool/checkcore/main.go) reads every import of the Go core with the standard parser. An import passes when it is a core package or a name on [`allowed.txt`](../../examples/go/tool/checkcore/allowed.txt):

```text
$ go run ./tool/checkcore core
checkcore: judged 2 files, refused 0 imports
```

Each language has its own way to read the imports:

| Language | Read the imports with | Known gap |
| :--- | :--- | :--- |
| Go | `go/parser`, or `go list -json` | A core can still call `time.Now` from an allowed package. A check of calls closes this gap |
| Python | The `ast` module | `importlib` and `__import__` load a name at run time |
| JavaScript or TypeScript | A parser, or a tool for import rules | `import()` with a computed name, and globals such as `fetch` that need no import |
| Swift | The target's dependencies in `Package.swift` | Swift can call C with no import, so the manifest alone does not hold a core |

So a list of imports is necessary, and a check of calls is the second half. The languages with globals, such as JavaScript, need a list of the globals that the core may use.

## A check proves that it can fail

[`main_test.go`](../../examples/go/tool/checkcore/main_test.go) runs the check three times:

| Input | Exit | Output |
| :--- | ---: | :--- |
| A clean core | 0 | `judged 1 files, refused 0 imports` |
| A planted `import _ "net/http"` | 1 | The file and the refused name |
| A folder with no Go file | 2 | `judged 0 files` |

Every check in the examples prints what it judged, and judging nothing is exit 2: [`frozen_check.py`](../../examples/python/tool/frozen_check.py), [`leftovers.py`](../../examples/python/tool/leftovers.py), [`growth_check.py`](../../examples/python/tool/growth_check.py) and [`surface-check.js`](../../examples/js/tool/surface-check.js).

## Each part alone

Each part builds and tests with only what it uses:

| Language | Check one part |
| :--- | :--- |
| Go | `go test ./core/...` |
| Python | `python3 -m unittest tests.test_core` |
| JavaScript | `node --test tests/extend.test.js` |
| Swift | `swift build --target LendCore` |

## A budget

[`tool/budget.py`](../../examples/python/tool/budget.py) reads the table of checks from the record and runs each one:

```markdown
| Part | Command | Seconds | Memory MB |
| :--- | :--- | ---: | ---: |
| core | `python3 -m unittest tests.test_core` | 10 | 100 |
```

It runs each check at the root, the folder of the record ([the shape](shape.md#the-root)). It stops a check that runs past its seconds. After the check ends, it reads the largest memory that the check used. This includes the processes that the check started. The runner works for any language: the Go example's [record](../../examples/go/RECORD.md) has a table of the same form.

Say whether a budget is for a cold run, with empty caches, or a warm one. The two can differ by a large factor: [the evidence](../evidence.md#runs-of-the-examples) has the times of the Go example.

## Tools that exist

Three existing tools were tried on these examples before any checker was written: ast-grep, depguard and pytest-testmon. Each holds part of a check, and none proves alone that it judged something. [The evidence](../evidence.md#three-tools-before-a-checker) has the results, and [`tool-trials/`](../../examples/tool-trials/) runs them again. [The checker](checker.md) counts what each part judged, and runs any of these tools as one of a part's checks.

## Growth adds and does not move

[`tool/growth_check.py`](../../examples/python/tool/growth_check.py) reads the list of changed files from Git:

```text
git diff --name-status -M main | python3 -m tool.growth_check RECORD.md
```

For a change that renames `core/loans.py` and edits `core/product.py`, it prints:

```text
moved: core/loans.py -> core/loan.py
edited outside the list: core/product.py
growth_check: judged 2 changed files, 2 outside the rule
```

An added file passes. A moved file fails. An edited file passes only when it is on the record's list «Growth may edit». Each item of that list starts with a path or a pattern in code, and may say why after it:

```markdown
## Growth may edit

- `api/*.md`: the documents of the API
- `forms/command.py`: the joining file of the command
```

The list holds the files of [rule 7's kinds](../rules.md#7-growth-adds-and-does-not-move) for this project, and any file that the project adds, with its reason. A record with no such list lets growth edit nothing.

A step that replaces an adapter removes the old one and its tests, as [rule 3](../rules.md#3-one-adapter-for-each-outside-thing-you-use) asks. A removed file passes when the same change adds a file in its folder. Git calls a removed file and an added one a move when their contents are alike, so an old test and its successor can read as `moved`. Run the diff again with `--no-renames`: a replacement then shows as a removal and an addition in one folder, and passes. A file that only moved to a new folder still fails.

## Exceptions only get shorter

[`tool/exceptions_check.py`](../../examples/python/tool/exceptions_check.py) compares the table «Exceptions» of the record before and after a change. It fails when a row has no rule, no file or no reason, and when the list grew. A reviewer who accepts a new exception then sees that the check failed for it.
