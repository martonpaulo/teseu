# Forms that are not a screen

[Rule 5](../rules.md#5-the-form-is-a-part) says that a library, a command and a scheduled job are forms, like a window. This page gives each one its folders, its form, its edges, what grows first, and one case where the shape is wrong. [A server](server.md) has its own page.

## A library

The form of a library is its public names. A caller writes them in their code, so each one is a promise ([rule 12](../rules.md#12-a-version-number-says-what-it-promises)).

```text
Day one, in Go                   Day one, in JavaScript
go.mod                           package.json   "exports" names the form
lend.go      the public names    core/
internal/                          index.js     the public names
  core/                            extend.js
  edges/                         edges/
                                 tests/
```

| | A library |
| :--- | :--- |
| The form holds | The public names, their documents, and the public types of errors |
| The edges | Often none. A library asks its caller for the outside thing, as an interface or a function, so the caller picks the adapter |
| What grows first | A second runtime, such as a browser after a server, or a command that wraps the library |
| Its check | The public names at the last release against the names now. [`surface-check.js`](../../examples/js/tool/surface-check.js) does this |

Go's `internal/` folder keeps the core out of the public names: the compiler refuses an import of it from outside the module. Other languages use a list of exports, such as `"exports"` in `package.json`.

**When the shape is wrong.** A small library of pure functions, such as a parser of dates, is all core. It has no outside thing and one form, so the three folders only add noise. It keeps one folder, as [When a rule is wrong for you](../rules.md#when-a-rule-is-wrong-for-you) allows.

## A command

The form of a command is its arguments, its exit codes and its output. The text for people can change on any day. The output for programs is a promise ([rule 14](../rules.md#14-an-api-has-a-version-of-its-own)).

```text
Day one
core/
edges/
  filestore/
forms/
  command/
    main.go      joins the parts, reads the clock once
    command.go   arguments, exit codes, output
```

| | A command |
| :--- | :--- |
| The form holds | The arguments, the exit codes, the text for people, and the output for programs with its format number |
| The edges | The files, the network, the settings that it reads |
| What grows first | An output for programs, such as `--json`, or a second form such as a server on the same core |
| Its check | A test that runs the command's function with arguments and compares the output |

The [Go command](../../examples/go/forms/command/) prints `{"format":1,"loans":[...]}` for `list --json`. [`command_test.go`](../../examples/go/forms/command/command_test.go) compares that output byte for byte.

**When the shape is wrong.** A script of twenty lines that runs other commands in order has no rules of its own. It is a `tool`, not a product, and it needs no core.

## A scheduled job or a worker

The form of a job is what starts it: a time, a message on a queue, an event. It reads the clock once and passes the time to the core.

```text
Day one
core/
  remind.go      who gets a message today: a pure decision
edges/
  outbox/        the mail service
forms/
  job/
    main.go      joins the parts, reads the clock
    job.go       one run
```

| | A scheduled job |
| :--- | :--- |
| The form holds | What starts it, the time of the run, and the key that makes a second run harmless |
| The edges | The store, the mail service, the queue |
| What grows first | A second start, such as a queue message next to the schedule, and retries |
| Its check | Two runs with the same input give one result |

The [Go job](../../examples/go/forms/job/) gives each reminder a key: the loan and the day. The core skips the keys that were sent, and the mail adapter ignores a key that it saw. [`job_test.go`](../../examples/go/forms/job/job_test.go) runs the job twice on one day and finds one message.

**When the shape is wrong.** A job that only starts a feature of the host, such as a database backup, is configuration. Write it in the host's format and record it in the project's record.
