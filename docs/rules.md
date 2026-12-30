# The rules of Teseu

Version 0.1.1. [The changelog](../CHANGELOG.md) lists what each version changed. Below 1.0.0 anything may change, the number of a rule included. These rules are used and measured. [The checker](reference/checker.md) holds the ones that a program can judge. Each rule has a name, so you can cite it. Each rule links to a short example that runs, and [the reference pages](reference/) show the folders and the code in four languages.

Teseu is for a project of any size, by one person or a small team, with people or agents that write the code. It fixes no language, no framework, no host and no vendor.

## Contents

- [The shape](#the-shape): 1 to 7
- [What changes, and what must not](#what-changes-and-what-must-not): 8 to 11
- [Promises](#promises): 12 to 16
- [Proof](#proof): 17 to 20
- [When a rule is wrong for you](#when-a-rule-is-wrong-for-you)
- [Words](#words)
- [Sources](#sources)

## The shape

### 1. Three places

Product code is in one of three places from the first commit, even with one file in each.

| Place | Holds | May use |
| :--- | :--- | :--- |
| **Core** | The rules of the product. No screen, no network, no vendor name | Only itself |
| **Edges** | One adapter for each outside thing: a browser, a system, a store, a service, a device | The core |
| **Form** | How the product reaches people or programs: a window, a page, a command, an API | The core and the edges |

Code that never reaches the person, such as scripts and test support, is a fourth kind: `tool`. It may use everything, and no product code uses it.

Example: [the folders of the Go example](../examples/go/).

### 2. A list of what the core may use

The core imports its own files and the few names that you list, such as the language's math functions. Everything else is refused. A list of forbidden names does not work: in one trial it let a planted network call pass.

An import list does not see every way out. Swift's `@_silgen_name` calls C with no import, and a name on the list can still read the clock. A second check refuses such calls by their form, and the core renames no import, so the form stays visible.

Example: [`checkcore`](../examples/go/tool/checkcore/main.go), and [the rules for calls](../examples/tool-trials/rules/) of the core.

### 3. One adapter for each outside thing you use

The adapter is the only file that names the outside thing. It turns outside data into the core's words, in both directions. It exists from day one, with one real implementation.

Its interface says what the core needs, such as the rates of one day, not what the first vendor offers, such as its latest file. The tests of the core and of the forms use a stand-in in memory, never the real adapter with a recorded answer. The stand-in and the real adapter run the same contract test. Then a new vendor changes no test but its own.

**Write nothing for a thing that you do not use.** A project that runs in Chrome has a Chrome adapter. It has no Firefox adapter until somebody asks for Firefox.

Example: [`json_store.py`](../examples/python/edges/json_store.py).

### 4. One place joins the parts

Each form has one small file, or one marked block of its entry file, that picks the adapters and hands them to the core. Only that file asks «which system is this?».

Example: [`forms/api/main.go`](../examples/go/forms/api/main.go).

### 5. The form is a part

A product can have several forms at once. They share the core and never call each other. These are all forms:

| Form | Its screen is | What it adds to the rules |
| :--- | :--- | :--- |
| App, site, extension | A window or a page | A screen shows and sends. It holds no rule |
| Command | Its arguments and its output | The output that a program reads is a promise ([rule 14](#14-an-api-has-a-version-of-its-own)) |
| API or server | Its routes and its messages | Each version of the API is one folder with its own translation. A route holds no rule |
| Library | Its public names | A name that is not public can change on any day |
| Scheduled job, worker | What starts it | It can run twice with the same result |

A server has the same three places. A route is a form. The database, the queue and the mail service are edges.

Example: [three forms on one core](../examples/go/forms/).

### 6. A rule lives where every client reaches it

A product that starts on one system often gets a second client: a page after an app, or Linux after macOS. So:

1. A rule that every client needs lives in the core or behind the API, never in a screen.
2. When two clients share no language, one table of cases says the input and the expected result. The tests of both clients read that table.
3. Each client follows the habits of its own system: its shortcuts, its menus, its words. Copying the look of the first client is not the goal.
4. An interface rule says what the person needs («every destructive action can be undone»). How one system does it goes in that client's notes.

Example: [one table of cases](../examples/cases/can-extend.json), read by two clients.

### 7. Growth adds and does not move

A new feature, form, system, store or vendor adds files. It moves no file, and it edits no rule of the core and no screen. It may edit only these files, each one edited in [the trials](evidence.md#the-blind-trial):

- the project's record and the README;
- the build manifest and the package list;
- each file that lists the parts: the file that joins the parts of a form, the routes of each version of an API, the core's list of use cases, a list of tests;
- the documents of an API;
- when the feature uses more of an outside thing, such as a new kind of stored data: the core's interface to it, each adapter of it, and their contract test.

The project's record names these files by path, in its list «Growth may edit», and may add a file to it with its reason. The check reads that list.

A test that a new feature breaks reached past its part, such as a test that uses the real adapter where rule 3 asks for a stand-in. Fix the test, and count it. A stand-in that gains the new calls of an interface is one of its adapters; where the language allows, the new calls go in a new file.

Two known exceptions:

- A screen asks one question when the new system lacks a function.
- In a compiled language, a part that becomes its own build unit needs new import lines.

A step that replaces an adapter removes the old one and its tests, as rule 3 asks. That removal is no move.

For this to hold, **the root has records only**: the licence, the README, the project's record, the files that tools of the whole repository read, such as `.gitignore`, and the files that several programs read, such as the documents of an API or a table of cases. Each program has its own named folder, even when there is one.

Example: [`growth_check.py`](../examples/python/tool/growth_check.py).

## What changes, and what must not

### 8. The name is data

The display name is one value. Folders, types and scripts are named by what they do. A rename then changes one value and the texts that people read.

With two forms or more, the value lives in one file that every form reaches: the shared core, or a data file at the root that each build reads. A form that reaches it through another program's folder has two owners for one value.

Example: [`product.py`](../examples/python/core/product.py).

### 9. Frozen values are written down

Some values must stay when the name changes, because a machine or another person holds them. Examples are a package name, a database name, a port, a link, a storage key, and the name of a command and of its settings. Write each one in the project's record, with the files that hold it and the reason. It changes only by a numbered migration.

A rename that follows the name everywhere can hide a person's data. In one drill it changed the name of a database, and all 267 tests stayed green.

Example: [`frozen_check.py`](../examples/python/tool/frozen_check.py) and the rename drill, [`drill.py`](../examples/python/tool/drill.py).

### 10. Stored data has one owner and one version

1. One adapter reads and writes it.
2. One number says its version, from day one. Each storage engine has its own number and its own samples: a file and a database move from version to version apart.
3. Each step from one version to the next is a pure function beside the adapter, never edited after release. A step names the fields of the stored format, and only the adapter knows them ([the edges page](reference/edges.md#what-an-adapter-does)). The core says only what newer data means, in its own words.
4. Code that meets a newer version than it knows writes nothing and says so.
5. Each released version leaves a made-up sample. Every later build opens every sample. Before the first release no version is released, so the format may still change and owes no sample; the version that ships first leaves the first one.
6. A copy from one engine to another is a form that joins both adapters through the core's interface, so it names no field of either format. Before the new engine is used it proves that it wrote every value, read them back, and found them equal to the old ones. It leaves the old engine as it was, and running it twice changes nothing ([the stored-data page](reference/stored-data.md#a-copy-between-two-engines)).
7. When two programs can write one store at the same time, the adapter never writes over a change that it did not read. It reads the store again before each change, or it refuses when the store is newer than its last read ([the stored-data page](reference/stored-data.md#two-programs-on-one-store)). In one trial, an open app erased what a second client had just saved.

Example: [`json_steps.py`](../examples/python/edges/json_steps.py) and its [samples](../examples/python/samples/json/), and the copy of [`forms/copy/`](../examples/go/forms/copy/).

### 11. Choices are recorded, not assumed

Teseu does not choose for you. For each choice below, your project writes what it chose, why, and what it costs to change.

| Choice | Some answers |
| :--- | :--- |
| Main language and framework | Any |
| Where the code is hosted, and how changes are reviewed | GitHub, GitLab, Codeberg, your own server |
| Package manager and build tool | What the language offers |
| Storage engine | Files, SQLite, a server, what the host gives |
| Form of the commit message | Conventional Commits, free text |
| Domain, address, distribution | A store, a download, a package registry |
| Time and language of the text | Passed to the core as values |

A choice in this table needs no adapter of its own. It is a decision to record, and a store engine or a framework still stays inside its edge or its form.

Example: [a record of choices](../examples/go/RECORD.md), [the format, the questions and two filled records](reference/choices.md), and [time and language as values](../examples/js/forms/web/view.js).

## Promises

### 12. A version number says what it promises

Say in one line what is public: the stored data, the command, the API, the file format. Then use the number to say what an update does to it. [Semantic Versioning](https://semver.org/) is the default: a break raises the first number, an addition the second, a fix the third. Below 1.0.0, anything may change.

A product for people, with no public interface for programs, may use dates. Then its stored data still follows [rule 10](#10-stored-data-has-one-owner-and-one-version).

Example: [`surface-check.js`](../examples/js/tool/surface-check.js).

### 13. A channel is a promise, not a feeling

| | Alpha | Beta | Stable |
| :--- | :--- | :--- | :--- |
| For whom | People you know, who accept breaks | Anyone who asks for it | Everyone |
| Complete? | No | Yes, as far as you know | Yes |
| May break | On any day, with no notice | With notice, and with steps to move | Only in a new major version |
| Stored data | Kept apart from the stable data. It may be lost | Opened by the next beta and by stable | Opened by every later stable |
| Ends | It moves on or it is removed | It has a date to end | As the version says |

- **Open a channel only when people are in it.** A project can live with stable alone.
- **The build that people tested is the build that moves up**, when the host allows it.
- **The channel is chosen in the form's packaging.** No rule of the core asks «is this beta?». A part that is not ready is off by default in stable.
- **Nothing depends on something less stable than itself.** A stable feature never needs a beta one.

The host gives the mechanism:

- a tag in a package registry
- a test track or a private listing in a store
- a pre-release on a code host

Example: [`build.js`](../examples/js/forms/web/build.js).

### 14. An API has a version of its own

It is not the version of the product. The caller names the version, in the address (`/v1`) or in a header. Which one is a choice of [rule 11](#11-choices-are-recorded-not-assumed).

| May change inside a version | Needs a new version |
| :--- | :--- |
| A new optional field, a new route, a new optional header | A removed or renamed field or route |
| A value accepted that was refused before | A value refused that was accepted before |
| A fix that makes the answer match the documents | Another type, unit, default, order or meaning |

A new rule of the product that refuses more, such as a room that is closed for repairs, applies to every version. It is not a change of the API, so it needs no new version.

1. **Callers ignore what they do not know.** Write it in the documents of the API on day one. The server ignores an unknown field of a request the same way. A reader that writes the data back keeps the fields that it does not know ([the API page](reference/api-versions.md#a-field-that-is-not-known)).
2. **Two versions work at the same time.** Each has its own folder and its own translation. The core has one shape and does not know that versions exist. Code that decides no shape of an answer, such as sign-in or writing JSON, is shared from one package beside the version folders; a version folder never imports another ([what two versions share](reference/api-versions.md#what-two-versions-share)).
3. **The old one has an end date**, written when the new one opens. You choose the time. [GitHub](https://docs.github.com/en/rest/about-the-rest-api/api-versions) gives 24 months. The answer can carry the date in the [`Deprecation`](https://www.rfc-editor.org/rfc/rfc9745.html) and [`Sunset`](https://www.rfc-editor.org/rfc/rfc8594.html) headers.
4. **A recorded example of each version is a test.** It fails when an answer changes.
5. **A client that is installed counts as a stranger.** You update your server today, and the old app stays on a phone for a year. Only a client that is always updated together with its server needs no version.

The same rule covers what a command prints for programs, a file format and a link that opens your product.

Example: [a server with two versions](../examples/go/forms/api/).

### 15. Know what others promise you

For each outside thing, write two answers and the version that you checked.

| Question | Answer | What it asks of you |
| :--- | :--- | :--- |
| Does its owner promise what I use? | Promised | Nothing more |
| | Not promised: a private interface, a screen, a behaviour that nobody wrote | The reason, and a probe that runs when the version changes |
| If it breaks, does something fail? | Loud: the build, a test or the call fails | Nothing more |
| | Silent: the result is wrong and nothing fails | A test that acts, reads back and compares, before the next write |

A mismatch stops only the feature that needs it, and the product says why in one sentence.

Example: [a probe](../examples/js/tests/probe.test.js) and [a read-back](../examples/python/edges/json_store.py).

### 16. Leaving is planned

Each adapter and each feature has a list of what it leaves behind: accounts, keys, files, scheduled jobs, pages. The removal is done when a script says that the list is empty.

Example: [`leftovers.py`](../examples/python/tool/leftovers.py).

## Proof

### 17. Each part is checked alone, with a budget

Each part builds and tests with only what it uses. Its check has a limit of seconds and of memory in the project's record. The record says whether the limit is for a cold build or a warm one. A check that passes its limit fails, and it is stopped when it runs far past it. One slow run on a busy computer is noise, so a tool may judge the median of the last few runs.

Those runs are a measured record: nothing can build them again. A measured record lives in a state folder, of the computer or of the project, never in a cache, because a cleanup may empty a cache at any time. A versioned snapshot of it may be in Git, but the working file is not. The checker, for example, keeps its check times in `.teseu/runs.json`, a folder that Git ignores and that holds no cache ([the checker's budget](reference/checker.md#the-budget)).

A change runs the checks of the parts that it touches and of the parts that use them. A file that a test reads, such as a sample of stored data, belongs to the part that reads it. The full run belongs to the main branch.

Example: [`budget.py`](../examples/python/tool/budget.py), and [the checker](reference/checker.md) for a whole project.

### 18. A check proves that it can fail

It has a test with a planted break. It prints how many files each of its rules judged, and zero is an error. A check of a list that is meant to become empty, such as the exceptions of [rule 20](#20-a-broken-rule-is-written-down), prints that the list is empty instead. A total for the whole run is not enough: it stays the same when one rule judges nothing.

Example: [the planted break of `checkcore`](../examples/go/tool/checkcore/main_test.go).

### 19. A decision is a pure function

It takes the facts and the time as values and returns what to do. The code that touches the outside is small and holds no decision. In the first trial, one growth step needed no edit only because one decision had been split out this way.

Example: [`Reminders`](../examples/go/core/remind.go).

### 20. A broken rule is written down

An exception names the rule, the file and the reason. The list only gets shorter. A project that adopts Teseu late starts with its present breaks on that list and moves no file only to be tidy.

Example: [`exceptions_check.py`](../examples/python/tool/exceptions_check.py).

## When a rule is wrong for you

- **A prototype** follows no rule. It pays when it becomes a product.
- **A product that is one file on purpose** keeps one file. It has the three places as sections.
- **A host that fixes the layout** wins. Write down which file it forces, and why.
- **A product that speaks the host's words**, such as a tab manager, needs no translation of those words.
- **A client that only shows what a server decides** has no core. Its edge talks to the server, and its form draws the answer.
- **An existing project** takes the records and the checks first. Its files move only when a real change needs it.

## Words

| Word | Meaning | Known in the literature as |
| :--- | :--- | :--- |
| Core | The rules of the product | Application core, in Ports and Adapters (Cockburn, 2005) |
| Edge, adapter | The one place that talks to an outside thing | Adapter; anti-corruption layer (Evans, 2003) |
| Seam | A place where one side can change and the other does not know | Seam (Feathers, 2004) |
| Form | How the product reaches people or programs | Driving adapter, delivery mechanism |
| The file that joins the parts | Where adapters are picked | Composition root (Seemann, 2011) |
| Frozen value | A value that a machine or a person outside holds | Published identifier |
| Probe | A small read that says if an outside thing still answers as expected | Feature detection |

## Sources

- [Semantic Versioning](https://semver.org/)
- [Kubernetes deprecation policy](https://kubernetes.io/docs/reference/using-api/deprecation-policy/)
- Google API guides on [stability](https://google.aip.dev/181), [compatibility](https://google.aip.dev/180) and [versions](https://google.aip.dev/185)
- [GitHub API versions](https://docs.github.com/en/rest/about-the-rest-api/api-versions)
- [RFC 9745](https://www.rfc-editor.org/rfc/rfc9745.html) and [RFC 8594](https://www.rfc-editor.org/rfc/rfc8594.html), the two headers
- [Chrome release channels](https://developer.chrome.com/docs/web-platform/chrome-release-channels)
- [npm distribution tags](https://docs.npmjs.com/cli/v11/commands/npm-dist-tag)
