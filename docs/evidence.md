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

## What this does not show

- No hour of work was measured, only files and commits.
- The counts are floors: about 60 % of the changes were found, and 6.5 % of 170 labels read again were wrong.
- Three large repositories hold 78 % of the issues that were read.
- Whoever adopted the shape in the trials knew which steps would come. A blind trial is still to do.
- The trials of compiled languages, servers, APIs and channels are small and made up. No store and no public registry was used, so the rules on them still rest on the sources that they name.
- No trial moved rules out of the screens of a real first client on macOS.
