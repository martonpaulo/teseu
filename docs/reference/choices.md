# Choices

This page shows [rule 11](../rules.md#11-choices-are-recorded-not-assumed) as a table in the project's record. Teseu makes none of these choices, and no rule or check reads one answer: the checks read the record's other tables.

## The format

One row for each choice, in a `## Choices` section of the record:

| Choice | Answer | Why | Date | Cost to change |
| :--- | :--- | :--- | :--- | :--- |
| What was decided | What the project uses today | The reason, in one sentence | When it was decided or last confirmed | What a change touches: files, people, users |

When a choice changes, its row changes, and the history of the record keeps the old answer. The [Go](../../examples/go/RECORD.md) and [Python](../../examples/python/RECORD.md) examples have this table.

## The questions for a new project

Ask them in this order. The first ones are the hardest to undo, so they are decided while nothing depends on them yet. The last ones can wait for the first day they matter.

| Question | Hard to undo because |
| :--- | :--- |
| 1. Where is the product published: a store, a download, a package registry, an address? | The identifier, the address or the package name is held by people and machines that you do not reach. It is a [frozen value](names.md) |
| 2. Which storage engine holds a person's data? | Every person's data must be copied to the new engine, with a step that can fail on a phone that you do not see ([stored data](stored-data.md)) |
| 3. Which main language and framework? | Every file of code is written in it |
| 4. How do time and the language of the text reach the code? | A core that reads the clock or the system's language must be rewritten to take them as values |
| 5. Where is the code hosted, and how is a change reviewed? | The history, the issues and the checks move together, and links to them break |
| 6. Which package manager and build tool? | The checks and the release steps call it. It is one adapter of the build, so it costs a day, not the project |
| 7. Which form has a commit message? | Only new commits follow a new form. The old ones stay as they are, and nothing breaks |

## When architecture decision records are enough

An architecture decision record (ADR) is one page for each decision: its context, the decision and its consequences. It is the known form of this table.

- **A table is enough** when a decision fits in one sentence and a reader wants all the answers at once, as a new person on the first day does.
- **ADRs are enough, and better,** when a decision weighed several options, or when people disagreed and the reasons must stay. Then the table's `Why` links to the ADR.
- A project that already writes ADRs for these choices needs no table: one list that links each choice to its ADR gives the same answer.

## Example: one person who publishes apps

Made up. One person publishes a phone app and a desktop app of the same product, alone, in the evenings.

| Choice | Answer | Why | Date | Cost to change |
| :--- | :--- | :--- | :--- | :--- |
| Publication | The two app stores of the systems, with one identifier each | People find apps there, and the stores update them | 2026-03-02 | A new identifier is a new app: every person installs it again and loses the old reviews |
| Storage engine | SQLite on the device, with a version number | Works with no network and needs no server to pay for | 2026-03-02 | One step that copies every person's data, on every device |
| Language | The language of one system, shared by the two apps | One person can keep one language in mind | 2026-03-02 | Every file |
| Time and language of the text | Passed to the core as values | The two apps show dates in the person's language | 2026-03-09 | The core's functions that take them |
| Code host and review | One private repository; the person reviews the diff the next morning | No second person to review | 2026-03-02 | Moving the history and the issues |
| Build tool | The tool of the system's maker | It is the only one that signs the apps | 2026-03-02 | The release script |
| Commit message | Free text | Nobody else reads it | 2026-03-02 | Nothing: only new commits change |

## Example: a small team with a server

Made up. Four people run a web service and its server for a few hundred shops.

| Choice | Answer | Why | Date | Cost to change |
| :--- | :--- | :--- | :--- | :--- |
| Publication | One address on a domain of the company, and an API with its version in the address | Shops link to it and call the API from their own code | 2025-09-15 | Every link and every caller; the old address must answer for a time |
| Storage engine | One database server, with one migration for each change of format | Several people and the server write at the same time | 2025-09-15 | A copy of every shop's data, while the service runs |
| Language and framework | One language for the server and the page, with its usual web framework | Each person can change any part | 2025-09-15 | Every file, so it is never changed at once |
| Time and language of the text | The server stores time in UTC; the page passes the shop's time zone and language to the core | Shops are in several time zones | 2025-10-01 | The core's functions that take them, and every stored time if UTC is dropped |
| Code host and review | A hosted repository; each change has a review by one other person | Four people change the same files | 2025-09-15 | The history, the issues and the checks move together |
| Build tool | The language's own package manager, with a lock file | Every machine builds the same thing | 2025-09-15 | The checks and the deploy script |
| Commit message | Conventional Commits | The release notes are made from them | 2026-01-20 | Nothing for old commits; the release notes script |
