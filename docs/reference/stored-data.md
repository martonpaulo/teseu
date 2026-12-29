# Stored data

This page shows [rule 10](../rules.md#10-stored-data-has-one-owner-and-one-version) in code. The [Python example](../../examples/python/) holds each part of it.

## One number from day one

The file has one field for its version, from the first release:

```json
{
  "version": 1,
  "loans": [
    {"item": "Drill", "person": "Sam", "due": "2026-03-09"}
  ]
}
```

Each engine has its own number, its own steps and its own samples. A file and a database of the same product can both be at version 2, each with its own meaning. Each engine has its own place for the number:

| Engine | Where the number goes |
| :--- | :--- |
| A JSON or other text file | A field at the top, as above |
| SQLite | `PRAGMA user_version` |
| A server database | A table with one row, or the tool that runs the steps |
| A key-value store in a browser or a phone | One key, such as `schema_version`, next to the data |

## A step is a pure function beside its adapter

[`edges/json_steps.py`](../../examples/python/edges/json_steps.py) has one step for each version of the file. A step takes a document and returns a new one. It reads no file and no clock, so a test can call it with any input.

A step names the fields of the file, such as `"person"`, and only the adapter knows them ([the edges page](edges.md#what-an-adapter-does)). So the steps live beside the adapter, not in the core. The core holds only `NewerData`, the error that every adapter raises in the core's words.

```python
def step_1_to_2(doc: dict) -> dict:
    """Version 2 renamed "person" to "borrower" and added "returned"."""
    loans = [
        {"item": loan["item"], "borrower": loan["person"], "due": loan["due"], "returned": None}
        for loan in doc["loans"]
    ]
    return {"version": 2, "loans": loans}
```

After its release, a step is never edited. A fix is a new step.

## The one owner

[`edges/json_store.py`](../../examples/python/edges/json_store.py) is the only code that reads or writes the file. When it reads an old file, it runs the steps of `json_steps.py` in memory. When it writes, it writes the current version.

## Data newer than the code

A person can open the data with an old build, such as a phone that did not update. Then the adapter writes nothing and says why:

```text
$ python3 -m forms.command late ./folder-with-version-9
Lend: the data has version 9 and this build knows 2: it writes nothing
```

[`test_store.py`](../../examples/python/tests/test_store.py) checks that the file is the same after the refusal. The Go example does the same in [`filestore/store_test.go`](../../examples/go/edges/filestore/store_test.go).

## A copy between two engines

A product that moves from a file to a database copies the data once. The copy is a form, like a scheduled job: it joins the two adapters and calls each through the core's interface. So it names no field of either format, the old adapter does not learn the new engine, and the core gains no type for it. When the core's interface cannot give every stored value, the step adds that read to the interface.

[`forms/copy/`](../../examples/go/forms/copy/) in the Go example copies the loans from one store to another. Before it says yes, it proves four things:

1. It wrote every loan.
2. It read them back through the new adapter.
3. What it read equals what the old adapter gave.
4. The old adapter still gives the same.

It never changes the old engine. A person puts it aside only after the joining file uses the new one. A second run finds the same loans and writes nothing; a new store that holds other loans is refused. [`copy_test.go`](../../examples/go/forms/copy/copy_test.go) checks each case, with a stand-in store that loses a field.

## Samples

Each released version leaves a made-up file in the engine's own folder, [`samples/json/`](../../examples/python/samples/json/): `v1.json`, then `v2.json`. [`test_store.py`](../../examples/python/tests/test_store.py) opens every sample with the current build, and it fails when the number of samples is not the number of versions. A second engine gets `samples/<engine>/` and its own count.

A sample is owed from the first release on. Before it, no person holds the data, so the format may still change in place and the first version that ships leaves `v1`.

A sample holds every field that its version allows, with values that a person could write. It holds no data of a real person.

## Two programs on one store

A second client or a scheduled job can open the store while the first program runs. A program that read a file when it opened, and writes all of it later, erases what the other one saved. Nothing fails, so nobody sees it.

| Store | What the adapter does |
| :--- | :--- |
| A file | Takes a lock, reads the file again, applies the one change, writes and frees the lock. The core gives the change as a function, not as the whole new state |
| A database | Makes the read and the write in one transaction |
| A service | Sends the version that it read, such as an `ETag`, and the service refuses an old one |

If the adapter cannot do this, it refuses to write when the store changed after its last read. The form then says so in one sentence. The [contract test](edges.md#the-stand-in-and-the-contract-test) opens the store twice, writes from both, and finds both changes.

A store that only one program can open needs none of this.
