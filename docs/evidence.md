# Where the rules come from

The numbers are totals from the repositories of one person, most of them private. They say what went wrong there. They do not prove that Teseu cures it.

## What was read

17,849 commits in 31 repositories, July to December 2026, sorted by the kind of change.

| Change | Times | Files in the median change | Seen after it |
| :--- | ---: | ---: | :--- |
| Files moved inside a repository | 92 | 61 | One move touched 1,291 files and needed ten repair commits |
| The border between parts redrawn | 79 | 33 | One split touched 400 files, 216 of them for one import line |
| Another form of the product | 42 | 34 | 83 % of them touched more than 20 files |
| A feature removed | 108 | 13 | 16 repairs later |
| A name changed | 73 | | 45 repairs later |
| An address or identifier changed | 29 | | 11 repairs later |
| A shared rule copied again into a project | 149 | | In 29 repositories |
| An outside service or vendor changed | 52 | 6 | 5 repairs later |

## What was tried

One small browser extension (14 source files, 1,546 lines) took the shape in a scratch copy. Then it got a second form, a second system and a second store.

| | First trial | Second trial, with corrected rules |
| :--- | ---: | ---: |
| Files moved by the three growth steps | 0 | 0 |
| Edits outside the allowed list | 1 made, 2 missed | 0 |
| Files that exist only because of the shape, on day one | 11 | 8 |
| Files touched to adopt the shape late | 52 | 49 |

**The gain was small on a small project.** With the shape, they edited 4 files in the first trial and 7 in the second. On the original layout they would edit 4 to 6, by a count of the code, because nobody built them there. The cost comes on day one, and the gain comes with growth.

## Trials of December 2026

Three made-up products were each built twice from one description, on Linux, against Draft 0. A follows the rules. B is the usual layout of its language.

| Trial | Done | A against B |
| :--- | :--- | :--- |
| A Go server | Day one | 37 files against 9, and 2,238 lines against 742 |
| A Swift command | Steps 1 to 3 in both | Step 2: 11 files added and 10 edited, against 4 and 3. Step 3: 12 and 10, against 6 and 7 |
| A Swift app with a second client | Day one in both, step 2 in A only | Day one: 38 files against 16 |

- In the Swift command, growth moved no file in A.
- Adapters passed to the core let a test reach a failure path that B left untested.
- The second client needed no new rule of the product.
- Separate build targets saved no build time in the steps of the Swift command.
- The list of files that growth may edit ([rule 7](rules.md#7-growth-adds-and-does-not-move)) was too short in every step that was counted.
- The checks were the largest cost on day one of the server ([rule 17](rules.md#17-each-part-is-checked-alone-with-a-budget)).

## Runs of the examples

These come from [the examples](../examples/), run on one Linux laptop with Go 1.27.5 on 26 December 2026. The same person wrote the examples and the steps, so none of this is blind.

**Growth of the Go server.** Layout A is the Go example. Layout B is one Go package with the same routes and tests. Both grew by the same three steps, one commit each, and all tests passed after each commit. [The scripts](../examples/growth-trial/) build both again.

| | A | B |
| :--- | ---: | ---: |
| Day one: files, lines | 14, 544 | 3, 122 |
| Step 1, version 2 of the API: added, edited | 2, 2 | 0, 2 |
| Step 2, a file store: added, edited | 2, 1 | 2, 1 |
| Step 3, a scheduled job: added, edited | 6, 0 | 2, 1 |
| Files moved in the three steps | 0 | 0 |
| Edits outside the list of rule 7 | 2, both in step 1 | |
| Edits to a file that holds rules of the product | 0 | 3 |

- In A the core changed only by two added files, in step 3. No core file was edited.
- In B every step edited `main.go`, which holds the rules, the routes and the store together.
- The two edits outside the list in A were a test file and the file that maps each version to its prefix. The test file added version 2 to the recorded answers.
- B's job is a subcommand of the server. A second program in Go would need the shared code moved out of package `main`.

**Selection of the touched parts.** After a change to one adapter of A, Go's own test cache ran 1 of 6 test packages again. The two forms that pick that adapter in their joining file stayed cached too, because their tests never reach it. The cache does not print why a test ran.

**Cold and warm checks.** The budget runner of the examples ran the checks of the Go example twice. With an empty build cache, the core's tests took 4.7 s and 269 MB. With a warm cache, they took 0.1 s and 25 MB.

**Channels on a module proxy.** [The trial](reference/versions-and-channels.md#a-trial-on-a-scratch-registry) took one module from alpha to beta to stable on a file-based Go module proxy. Its output is in [`examples/channels/output.txt`](../examples/channels/output.txt).

## The blind trial

Run on 26 December 2026, on one Linux laptop, with Go 1.27.5, Node 26.15.1 and the host's `sqlite3` 3.54.1, against Draft 0 at `ce603bd`. The rules were read from the README on, as on a first day, with the reference pages that it links. No note of the rules' authors was read.

The product is made up: a server where a small team books rooms, with a JSON API, sign-in by token, a JSON file and a web page. A follows the rules. B is the usual Go layout: one `main` package, with the page embedded. Day one was frozen by a commit before the steps were written. Each step was then built in both, one commit each, and every test passed after each commit.

| | A | B |
| :--- | ---: | ---: |
| Day one: files, lines | 32, 1,774 | 10, 643 |
| Step 1, a terminal client for Linux: added, edited | 7, 2 | 3, 0 |
| Step 2, version 2 of the API, with full times: added, edited, removed | 6, 4, 2 | 2, 4, 0 |
| Step 3, SQLite through the host's program, and a copy of the file: added, edited | 7, 2 | 2, 2 |
| Step 4, a room out of service: added, edited | 12, 18 | 3, 8 |
| After step 4: files, lines | 62, 3,664 | 20, 1,487 |
| Files moved | 0 | 0 |
| Edits outside the list of rule 7, by `growth_check.py`, steps 1 to 4 | 1, 4, 0, 16 | |
| Edits to a file that holds a rule of the product, steps 1 to 4 | 0, 0, 0, 1 | 0, 1, 0, 2 |

- **The server's core did not change** in step 2. In step 3 it gained one file, a snapshot of all the data for the copy, and no edit.
- **Step 4 was the only step not known in any form before day one.** It edited 18 files in A: the use case and the store's interface in the core, every adapter of the stored data with its contract test, both versions of the API, both clients and the documents.
- **Rules found inside a screen.** In A, one: the time fields step by 15 minutes, a hint that repeats the rule of the quarter hour. In B, the same hint, the end after the start and the limit of 4 hours in the page, and the rule of who may cancel and when, in the page and again in the terminal client.
- **B's copies of the cancel rule read the day and the hours in the client's time zone**, not the server's. They show the wrong answer when the two zones differ, and no test of B catches it. In A the server sends `can_cancel`, so the second client needed no table of cases.
- In step 2 of A, one of the 4 edits outside the list was the new client's joining file, which A had not added to the record's list. Two were the version 1 adapter of the terminal client, removed because nothing used it.
- In step 4 a test of B's terminal client broke on the new route and was edited. In A the fake of the same test got its new methods in a new test file, which Go allows.

**Checks.** With an empty private build cache, all the tests of A's server took 8.5 s and 288 MB, and those of B took 8.3 s and 292 MB: most of it builds the standard library. With a warm cache, each took under 1 s. After a change of one line in A's SQLite adapter, Go's test cache ran 2 of A's 8 test packages again: the adapter and the copy tool. B's server is one package, so every change runs all its tests.

The trial's projects are kept in a scratch copy and are not published.

## Outcomes

Each finding of the blind trial ends in a change here, a proposed issue, or nothing to adopt.

- **Fixed here.** [Rule 7](rules.md#7-growth-adds-and-does-not-move) said the root holds records only, and [the server page](reference/server.md#an-app-and-a-server-in-one-repository) put `cases/` and `api/` there. The root now also holds what several programs read.
- **Fixed here.** A client that only shows what a server decides had no place to put a core. Two clients of the trial carried a core of types only. [When a rule is wrong for you](rules.md#when-a-rule-is-wrong-for-you) now says that such a client has no core.
- **Fixed here.** A hint that repeats a rule, such as a time field that steps by 15 minutes, fit no kind of [the second-client page](reference/second-client.md#four-kinds-of-interface-rule). It is now a fourth kind, and it stays in the client's own code.
- **Fixed here.** The first draft of the terminal client printed its usage with the display name in lower case, so a rename would have renamed the command. [Rule 9](rules.md#9-frozen-values-are-written-down) and [the names page](reference/names.md#frozen-values) now name a command and its settings as frozen values.
- **Fixed here.** [Rule 14](rules.md#14-an-api-has-a-version-of-its-own) said that a value refused that was accepted before needs a new version. Read strictly, a new rule of the product, such as a room closed for repairs, would need a new version of every API. The rule now says it does not.
- **Issue [#17](https://github.com/martonpaulo/teseu/issues/17): Rule 7: name the files that growth edits in practice, and let the record add to the list.** The README, the documents of an API, a new form's joining file, the store's interface and each adapter of a stored type were edited in every trial. Rule 7 also says nothing of a test that a new feature breaks.
- **Issue [#18](https://github.com/martonpaulo/teseu/issues/18): Rule 7: let a step that replaces an adapter remove the old one.** Rule 3 asks to remove what nothing uses, and `growth_check.py` counts the removal against rule 7. Git also reports an old test and its successor as a move.
- **Issue [#19](https://github.com/martonpaulo/teseu/issues/19): Rule 10: put each step between versions of a stored format in its adapter, and give each engine its own count.** A step in the core would have to name the fields of the file, and [the edges page](reference/edges.md#what-an-adapter-does) says only the adapter knows them. The trial had a file at version 2 and a database at version 2, each with its own samples.
- **Issue [#20](https://github.com/martonpaulo/teseu/issues/20): Rule 10: say where a copy between two storage engines lives and what it proves.** The copy read the old engine through a file added to its adapter's package, and a snapshot added to the core. It wrote, read back, compared and left the original as it was.
- **Issue [#21](https://github.com/martonpaulo/teseu/issues/21): Rule 8 and the server page: say where one value or one core lives when two programs share it.** The terminal client reached the display name only by pointing its build at the server's folder.
- **Issue [#22](https://github.com/martonpaulo/teseu/issues/22): Rule 14: say whether two version folders may share code that is not a translation.** Version 2 copied about 50 lines of sign-in and error handling from version 1.
- **Nothing to adopt: rule 6.1 held.** The server's `can_cancel` kept the second client free of the rule, and B's copies show what its absence costs.
- **Nothing to adopt: rule 15 already fits a documented tool.** The flags of `sqlite3` are documented, so they count as promised. The probe of the trial was a choice.
- **Nothing to adopt: the time zone data has a version.** The trial's record named none, but the host's package of zone data has one.
- **Nothing to adopt: separate build units.** They saved under 1 s on this size, as in the earlier trials. A larger product is still to measure.

## Three tools before a checker

Run on 27 December 2026, on one Linux laptop, each tool in a throwaway container at a pinned version: ast-grep 0.39.5, golangci-lint 2.1.6 with only depguard, and pytest 8.4.2 with pytest-testmon 2.1.3. The tools ran on a copy of [the examples](../examples/), with planted breaks. [`tool-trials/`](../examples/tool-trials/) runs them again, and its [output](../examples/tool-trials/output.txt) is the source of this section.

| Tool | Job | Caught | Missed |
| :--- | :--- | :--- | :--- |
| ast-grep | Calls that the core may not make | The clock read in the Go and JavaScript cores, and Swift's `@_silgen_name`, which an import list does not see The Go clock read through a renamed import, until a second rule refused renamed imports in the core. Both Go breaks, once the core's folder was renamed from `core/` to `domain/` |
| depguard | The core's list of imports, strict | A planted import of `net/http` | A core folder renamed to `domain/`, and a file pattern that matched no file |
| pytest-testmon | Only the tests that a change touches | One line of the store adapter ran 1 test, one line of the core ran 1 test, no change ran none | A sample of stored data made unreadable ran no test. All tests found 4 failures |

- **No tool proves that it judged something.** ast-grep prints one count for the whole run. It stayed at 52 files when one rule judged nothing. depguard printed «0 issues» for a pattern that matched no file. Both pass rule 18 only inside a wrapper that counts the files of each rule.
- **A planted break of each kind is still needed.** The renamed import and the unmatched pattern each passed with exit 0.
- **A runner of touched parts follows code, not data.** pytest-testmon does not see a sample that a test opens. Go's test cache does: it tracks the files that a test opens.

### Outcomes of the tools

- **Changed rule.** [Rule 18](rules.md#18-a-check-proves-that-it-can-fail) now asks for a count for each rule of a check, not one total.
- **Changed rule.** [Rule 2](rules.md#2-a-list-of-what-the-core-may-use) now says that an import list does not see every way out, and that the core renames no import.
- **Changed rule.** [Rule 17](rules.md#17-each-part-is-checked-alone-with-a-budget) now says that a file which a test reads belongs to the part that reads it.
- **For [#10](https://github.com/martonpaulo/teseu/issues/10).** The checker can call depguard for Go imports and ast-grep for calls, in any of their languages. It keeps its own count of files for each rule, and its own planted breaks. It does not reuse pytest-testmon as the runner of touched parts.

## The proposals of 25 December

[The trials of December 2026](#trials-of-december-2026) ended in nine proposals. Each one is decided here.

| Proposal | Decision |
| :--- | :--- |
| Rule 7: a longer list of files that growth may edit | Issue [#17](https://github.com/martonpaulo/teseu/issues/17) |
| Rule 8: with two forms, the name lives in one file that every form reaches | Issue [#21](https://github.com/martonpaulo/teseu/issues/21) |
| Rule 10: steps in the adapter, a copy between engines, what counts as a sample | Issues [#19](https://github.com/martonpaulo/teseu/issues/19) and [#20](https://github.com/martonpaulo/teseu/issues/20) |
| Rule 17: a cold or a warm budget; a check over its limit is stopped and fails | Changed rule. Cold and warm differed by 8 to 47 times in [the runs](#runs-of-the-examples), and two trials stopped when the laptop ran out of memory. The records of the examples now say that their limits are cold. That a part saves build time only when the change stays in it is not adopted: [separate build units](#outcomes) saved under 1 s |
| Rule 18: a check writes nothing in the project | Nothing to adopt yet. The case behind it is in notes that this run could not read. Of the tools above, only pytest-testmon wrote a file in the project, its own `.testmondata`, and it cost nothing |
| Rule 2: keep the allowed imports in the record; Swift calls C with no import | Changed rule, for the call with no import, which ast-grep caught. The list stays beside its check, where a reviewer sees each new name |
| Rule 6.2: one table of cases for every second client, in any language | Nothing to adopt. Two clients in one language share the core, and in [the blind trial](#the-blind-trial) the second client needed no table because the server decided |
| Rule 14: unknown fields in a request, the order of errors, a reader keeps unknown fields | Issue [#22](https://github.com/martonpaulo/teseu/issues/22) |
| Rule 15: run a probe when a library is adopted, too | Nothing to adopt. A probe that runs when the version changes also runs on the first version |

## What this does not show

- No hour of work was measured, only files and commits.
- The counts are floors: about 60 % of the changes were found, and 6.5 % of 170 labels read again were wrong.
- Three large repositories hold 78 % of the issues that were read.
- Whoever adopted the shape in the first trials knew which steps would come. In [the blind trial](#the-blind-trial), the same person wrote day one, the steps and both layouts, and knew the kinds of three of the four steps from the issue that asked for them.
- The trials of compiled languages, servers, APIs and channels are small and made up. No store and no public registry was used, so the rules on them still rest on the sources that they name.
- No trial moved rules out of the screens of a real first client on macOS.
