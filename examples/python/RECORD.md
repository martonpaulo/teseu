# Record of the Python example

The project's record of this made-up product. The checks in `tool/` read the tables below.

## Choices

| Choice | Answer | Why | Date | Cost to change |
| :--- | :--- | :--- | :--- | :--- |
| Language | Python 3, standard library only | Nothing to install, so the checks run anywhere | 2026-12-26 | Every file |
| Storage engine | One JSON file in a folder that the command names, version 2 | A person can read and copy it | 2026-12-26 | One new adapter in `edges/`, with its own version number, steps and samples |
| Build manifest | None, because nobody installs it | A `pyproject.toml` comes with the first published copy, and holds the version number | 2026-12-26 | One new file |

## Frozen values

| Value | Files | Reason |
| :--- | :--- | :--- |
| `lend.json` | `edges/json_store.py` | A person's loans are in this file. A new name hides them. |
| `COMMAND = "lend"` | `forms/command.py` | The command that people type. A rename of the product keeps it. |
| `"person"` | `edges/json_steps.py`, `samples/json/v1.json` | The field name of version 1 of the stored file. Old files still have it. |

## Growth may edit

- `forms/command.py`: the joining file of the command
- `RECORD.md`: the project's record
- `README.md`: the README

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
