# The edges

This page shows [rule 3](../rules.md#3-one-adapter-for-each-outside-thing-you-use) and [rule 15](../rules.md#15-know-what-others-promise-you) in code.

## What an adapter does

An adapter has three jobs:

1. It implements what the core asks for, in the core's words. The core writes the request as an interface, a protocol or a plain function type.
2. It translates in both directions. Outside names, formats and errors stop at the adapter.
3. It is the only file that names the outside thing.

| Language | What the core asks for | The adapter |
| :--- | :--- | :--- |
| Go | `Store` in [`core/loan.go`](../../examples/go/core/loan.go) | [`edges/filestore/store.go`](../../examples/go/edges/filestore/store.go) |
| Python | The `Loan` type in [`core/loans.py`](../../examples/python/core/loans.py) | [`edges/json_store.py`](../../examples/python/edges/json_store.py) |
| JavaScript | A function passed in, `formatDay` in [`forms/web/view.js`](../../examples/js/forms/web/view.js) | [`edges/dates.js`](../../examples/js/edges/dates.js) |
| Swift | `LoanStore` in [`Loan.swift`](../../examples/swift/Sources/LendCore/Loan.swift) | [`MemoryStore.swift`](../../examples/swift/Sources/LendEdges/MemoryStore.swift) |

The Go file store keeps dates as `"2026-03-09"` and the field `lent_on`. The core sees a `time.Time` and the field `LentOn`. If the file format changes, only the adapter changes.

## The stand-in and the contract test

Each adapter has a stand-in: a small implementation in memory, for tests and for day one. A stand-in drifts from the real thing unless both run the same test.

In the Go example, [`edges/storetest`](../../examples/go/edges/storetest/storetest.go) is that test. The stand-in runs it in [`memstore/store_test.go`](../../examples/go/edges/memstore/store_test.go), and the file store runs it in [`filestore/store_test.go`](../../examples/go/edges/filestore/store_test.go). A third store, such as a database, adds one line that calls the same test.

## A thing that you do not use

There is no adapter for it. The Go example has a file store and a stand-in, and no database adapter. The day a database comes, it is a new folder in `edges/` and one line in the file that joins the parts.

## What others promise you

Rule 15 asks two questions for each outside thing. The examples show one answer of each kind.

| Example | Promised? | If it breaks | What the example does |
| :--- | :--- | :--- | :--- |
| The exact text of `Intl.DateTimeFormat` | No. The text comes from the runtime's data, and it changes between versions | Silent: the page shows another text | A probe, [`tests/probe.test.js`](../../examples/js/tests/probe.test.js), with the version checked in [the record](../../examples/js/RECORD.md) |
| A file on disk | Yes, by the system | Silent: a full disk or a stopped process can leave a short file | The adapter writes, reads back and compares in [`json_store.py`](../../examples/python/edges/json_store.py). [`test_store.py`](../../examples/python/tests/test_store.py) plants a store that loses a loan, and the save fails |

## What an adapter leaves behind

Each adapter lists what it creates outside the code: an account, a key, a file, a scheduled job. [`leftovers.py`](../../examples/python/tool/leftovers.py) reads that list from [the record](../../examples/python/RECORD.md) and fails while one of them is still there. It also searches the project for the feature's name, so it finds a leftover nobody listed: a file, a setting, a stored key, a document, a line of code, or an open issue from a list exported from the tracker. A thing outside the code, such as an account, is printed for a person to confirm. This is [rule 16](../rules.md#16-leaving-is-planned).
