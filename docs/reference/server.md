# A server

A server has the same three places as an app ([rule 5](../rules.md#5-the-form-is-a-part)). A route is a form. The database, the queue and the mail service are edges. The [Go example](../../examples/go/) is a small server with this shape.

## Day one

```text
core/
  loan.go        the rules and the use cases
edges/
  filestore/     the database
  memstore/      its stand-in
forms/
  api/
    main.go      joins the parts
    routes.go    one prefix for each version
    v1/          the translation of version 1
tool/
```

A server costs more on day one than a usual layout, and most of the cost is the checks. [The evidence](../evidence.md#trials-of-december-2026) has the counts of one trial.

## Where each part of a server goes

| Concern | Core | Edge | Form |
| :--- | :--- | :--- | :--- |
| Sign-in | Gets the person as a value, such as an account identifier and a list of roles | Talks to the sign-in service, checks a token's signature, reads a session | Reads the header or the cookie, asks the edge who it is, answers 401 when nobody |
| Permissions | Decides: «may this person do this to this thing?», as a pure function | | Asks the core before it acts, answers 403 when no |
| Transactions | Says which changes belong together: one use case is one unit | Opens, commits and rolls back. The core calls a store method such as `Atomically(func(Store) error)` | Starts nothing of its own |
| A queue | Says what to send, as a plain message | Sends to the queue and reads from it | A worker that reads the queue is a form of its own ([forms](forms.md#a-scheduled-job-or-a-worker)) |
| Work that runs twice | Decides with the keys already seen, as in [`Reminders`](../../examples/go/core/remind.go) | Stores the keys | Reads the caller's key, such as an `Idempotency-Key` header |
| Limits | A rule of the product, such as «a free account lends at most ten items» | | Limits that protect the server: the size of a body, the calls per minute, the time of a request |
| The log of a request | Returns facts and errors. It writes no log | | Writes one line for each request: the route, the status, the time it took, an identifier of the request. No personal data, no token |

In short, the core never reads a header, and a route never decides who may do what. Both follow from rule 5: a route holds no rule.

## One program or several

Start with one program. A part becomes its own service when one of these is true:

- It needs another scale, such as a thousand times the calls of the rest.
- It must keep working when the rest fails.
- Another team releases it on another day.

Before the split, check that the part is ready:

1. It is already one place with one interface, and its tests use only that interface.
2. Its stored data has one owner adapter, and no other part reads its tables.
3. Its callers can wait, retry and meet a failure, because a call over the network can fail.
4. Its interface has a version of its own ([rule 14](../rules.md#14-an-api-has-a-version-of-its-own)).

When all four hold, the split adds one adapter on the caller's side and one form on the new service. The core of each side does not change.

## An app and a server in one repository

Each program has its own folder at the root ([rule 7](../rules.md#7-growth-adds-and-does-not-move)), and each one has the three places:

```text
README.md
RECORD.md
app/
  core/ edges/ forms/
server/
  core/ edges/ forms/
cases/           tables that the tests of both read
api/             the description of each version of the API
```

| The two may share | The two keep apart |
| :--- | :--- |
| A core in one language, when both use that language | Their edges: the app's local store is not the server's database |
| A table of cases that both test suites read ([rule 6](../rules.md#6-a-rule-lives-where-every-client-reaches-it)) | Their forms |
| The description of the API, and types generated from it | Their stored data and its versions |

The app still counts as a stranger to the server. One repository does not make one release: a person keeps an old app on a phone, so the API keeps its versions ([rule 14](../rules.md#14-an-api-has-a-version-of-its-own)).

### Where a shared core or value lives

A core or a value that two programs share has a folder of its own at the root, beside theirs, such as `shared/`. Each program depends on it by a path. Neither program reaches into the other's folder for it: in a trial, a terminal client reached the display name only by pointing its build at the server's folder, so the client's build depended on the server's folder ([the blind trial](../evidence.md#the-blind-trial)).

| Language | How each program reaches `shared/` |
| :--- | :--- |
| Go | `shared/` is a module of its own; a `go.work` file at the root lists it and each program's module |
| Python | `shared/` is a package with its own `pyproject.toml`; each program's package manager lists it as a path dependency, such as uv's `shared = { path = "../shared" }` under `[tool.uv.sources]` |
| Swift | `shared/` is a package with its own `Package.swift`; each program's package adds `.package(path: "../shared")` |
| JavaScript or TypeScript | `shared/` is a package with its own `package.json`; a workspace of the package manager lists it, and each program depends on it by name |

A value that is only data, such as the display name ([rule 8](../rules.md#8-the-name-is-data)), may instead be one data file at the root that each build reads. It is then one of the files that several programs read, which [rule 7](../rules.md#7-growth-adds-and-does-not-move) lets the root hold.

## When the shape is wrong

A server that only passes calls to another service, with no rule of its own, is all edge. A gateway or a proxy of this kind needs one adapter and one form, and no core.
