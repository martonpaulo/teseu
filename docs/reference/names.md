# Names and frozen values

This page shows [rule 8](../rules.md#8-the-name-is-data) and [rule 9](../rules.md#9-frozen-values-are-written-down) in code. The [Python example](../../examples/python/) holds both.

## The display name is one value

[`core/product.py`](../../examples/python/core/product.py) holds the name that people read:

```python
DISPLAY_NAME = "Lend"
```

Every form reads it from there. Folders, types and scripts are named by what they do: `core/loans.py`, `edges/json_store.py`. [`test_names.py`](../../examples/python/tests/test_names.py) checks that the code writes the name in one file only.

When a product has several forms, each one needs the name. Each language has a usual place for one value that every form reaches:

| Language | One place for the display name |
| :--- | :--- |
| Go | A constant in the core, or a value that the file that joins the parts passes in |
| Python | A module of the core, as above |
| JavaScript | A module of the core, or one JSON file that the build reads |
| Swift | A constant in the core target. The app's `Info.plist` also holds the name that the system shows |

## Frozen values

A frozen value is held outside the code, by a machine or a person. It stays when the name changes. Some values that are often frozen:

| Kind | Example in Lend |
| :--- | :--- |
| A file or a database name | `lend.json`, the file with a person's loans |
| A field of stored data | `"person"`, in version 1 of the file |
| An address that callers hold | `/v1/loans` |
| An output that programs read | `"format": 1` in the command's JSON |
| A package name, a bundle identifier, a storage key, a port | Not used in the examples |
| A command that people type, and the names of its settings | `lend`, in the Python and Go commands. A usage text that prints the display name in lower case renames the command with it |

[The record of the Python example](../../examples/python/RECORD.md) lists each frozen value with the files that hold it and the reason:

```markdown
| Value | Files | Reason |
| :--- | :--- | :--- |
| `lend.json` | `edges/json_store.py` | A person's loans are in this file. A new name hides them. |
```

[`tool/frozen_check.py`](../../examples/python/tool/frozen_check.py) reads that table. It fails when a listed file no longer holds its value.

## The rename drill

A drill is a rename on a copy, made the careless way: replace the name in every file. [`test_names.py`](../../examples/python/tests/test_names.py) runs it. It replaces `Lend` with `Shelf` and `lend` with `shelf` in every Python file of a copy. The new build then looks for `shelf.json`, and the person's loans stay in `lend.json`, out of its sight. The frozen check fails:

```text
edges/json_store.py no longer holds the frozen value lend.json: A person's loans are in this file. A new name hides them.
```

The same test then makes the right rename: one value in `core/product.py`. The frozen check passes, and the command prints `Shelf:` in front of each line.

A frozen value changes only by a numbered migration, as in [stored data](stored-data.md).
