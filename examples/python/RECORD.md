# Record of the Python example

The project's record of this made-up product. The checks in `tool/` read the tables below.

## Frozen values

| Value | Files | Reason |
| :--- | :--- | :--- |
| `lend.json` | `edges/json_store.py` | A person's loans are in this file. A new name hides them. |
| `"person"` | `core/migrate.py`, `samples/v1.json` | The field name of version 1 of the stored data. Old files still have it. |

## Growth may edit

- `forms/command.py`
- `RECORD.md`
- `README.md`

## Checks

| Part | Command | Seconds | Memory MB |
| :--- | :--- | ---: | ---: |
| core | `python3 -m unittest tests.test_core` | 10 | 100 |
| edges | `python3 -m unittest tests.test_store` | 10 | 100 |
| tool | `python3 -m unittest tests.test_tools tests.test_names` | 60 | 400 |

The limits are for a cold run, with empty caches.

## Leaves behind

| Feature | Kind | Thing |
| :--- | :--- | :--- |
| reminders | file | `reminders.log` |
| reminders | line | `crontab.txt`: `lend-remind` |

## Exceptions

| Rule | File | Reason |
| :--- | :--- | :--- |
| 7 | `forms/command.py` | The command reads the folder from its arguments, so a new form edits it once. |
