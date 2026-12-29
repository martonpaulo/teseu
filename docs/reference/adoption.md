# A project that already exists

Most readers have a project already. Moving it into the shape at once is expensive: in the trials, it touched more files than the small product had source files ([the evidence](../evidence.md#what-was-tried)). So start with the records and the checks, as [When a rule is wrong for you](../rules.md#when-a-rule-is-wrong-for-you) says, and move files only later.

## The steps, cheapest first

Each step is useful alone. Stop after any of them.

| Step | It costs | It gives |
| :--- | :--- | :--- |
| 1. **Write the record of names.** Put the display name and each frozen value in the project's record, with the files that hold them ([rule 9](../rules.md#9-frozen-values-are-written-down)) | A search for the name in the code, and one table | A rename can no longer hide a person's data |
| 2. **Give the stored data a version.** Add the number where the engine allows it ([stored data](stored-data.md)), and save a made-up sample of today's format | One field and one file | The next change of format has a start. An old build can refuse newer data |
| 3. **List the present breaks.** Write each place that breaks a rule, with the file and the reason ([rule 20](../rules.md#20-a-broken-rule-is-written-down)) | Reading the code once. No file changes | A list that only gets shorter, and a reviewer who sees a new break |
| 4. **Record the choices.** Write the answers of [rule 11](../rules.md#11-choices-are-recorded-not-assumed) as the project has them today, in [the format of choices](choices.md) | One table | A new person knows what was chosen, and what each change costs |
| 5. **Add the first check.** Check the imports of the folder that holds the rules, whatever its name ([the checker](checker.md), or a small [check](checks.md) of your own). The breaks of step 3 are its exceptions | One check and its budget | No new break enters |
| 6. **Put the next outside thing that changes behind an adapter.** Wait for the day that a vendor, a store or a system changes ([edges](edges.md)) | The adapter, written for that change only | The second change of that thing touches one file |
| 7. **Move a file when a real change touches it.** See below | A move inside a change that edits the file anyway | The shape grows where the work is |

Steps 1 to 5 move no file.

## When a file moves

A file moves only when a change needs the file anyway:

- A second form, a second client or a second system needs a rule that lives in a screen. The rule moves to the core ([a second client](second-client.md)).
- A vendor or a store changes, and the code that calls it is spread in many files. The calls move to one adapter.
- A bug fix edits most of a file that holds rules and drawing together. The rules move to the core in the same change.

A file never moves to be tidy, or because a check says that it is in the wrong place. Its break stays on the list of step 3 until a real change reaches it.

## Generic examples

- **A mobile app with one backend.** Steps 1 and 2 first: the bundle identifier, the local database name and its version. A web client is planned, so step 7 begins with the rules in the screens that the web needs first.
- **A server with a database.** Steps 1, 3 and 5. Its first adapter, in step 6, comes when the mail service or the payment vendor changes.
- **A command-line tool.** Step 1 for its output for programs and its file paths, then step 4. It may never need step 7.

## Projects that should not adopt the shape

- **A prototype**, or a project that ends soon. The records cost more than they give.
- **A project with one file on purpose**, such as a single script. It can keep the sections of [rule 1](../rules.md#1-three-places) in that file.
- **A product that a host shapes**, such as a theme or a plugin, where the host fixes the files. Steps 1 to 4 still help.
- **A small library of pure functions** with no outside thing. It is all core.
- **A project whose rewrite has started.** Put the effort into the new code, and adopt the shape there from day one.
