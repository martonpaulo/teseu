# Record of the living example

The record of Sprout, a made-up product that says which plants need water today. The checks in [`../python/tool/`](../python/tool/) read the tables below.

## Choices

| Choice | Answer | Why | Date | Cost to change |
| :--- | :--- | :--- | :--- | :--- |
| Language | Python 3, standard library only | Nothing to install, so the checks run anywhere | 2026-12-28 | Every file |
| Outside service | A rain forecast read over HTTP, which answers `rain_within_a_day` | An outdoor plant can wait for rain | 2026-12-28 | One new adapter in `edges/` and its stand-in |
| Storage engine | One JSON file in a folder that the command names, version 1 | A person can read and copy it | 2026-12-28 | One new adapter in `edges/`, with its own version number and samples |

## Frozen values

| What | Value | Files | State | Reason |
| :--- | :--- | :--- | :--- | :--- |
| The name of the stored file | `sprout.json` | `edges/json_store.py` | live | A person's plants are in this file. A new name hides them. |
| The command | `COMMAND = "sprout"` | `forms/command.py` | live | The command that people type. A rename of the product keeps it. |

## Growth may edit

- `forms/command.py`: the joining file of the command
- `forms/page.py`: the joining file of the page
- `RECORD.md`: the project's record
- `README.md`: the README

## Checks

| Part | Command | Seconds | Memory MB |
| :--- | :--- | ---: | ---: |
| core | `python3 -m unittest tests.test_core` | 10 | 100 |
| store | `python3 -m unittest tests.test_store` | 10 | 100 |
| forms | `python3 -m unittest tests.test_forms tests.test_page` | 20 | 100 |
| outside | `python3 -m unittest tests.test_forecast` | 20 | 100 |

The limits are for a cold run, with empty caches.

## Leaves behind

| Feature | Kind | Thing |
| :--- | :--- | :--- |

## Exceptions

| Rule | File | Reason |
| :--- | :--- | :--- |
