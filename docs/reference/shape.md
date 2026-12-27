# The shape

This page shows [rule 1](../rules.md#1-three-places), [rule 4](../rules.md#4-one-place-joins-the-parts), [rule 5](../rules.md#5-the-form-is-a-part) and [rule 7](../rules.md#7-growth-adds-and-does-not-move) as folders.

## Contents

- [Who may use whom](#who-may-use-whom)
- [The root](#the-root)
- [Go](#go)
- [Python](#python)
- [JavaScript or TypeScript](#javascript-or-typescript)
- [Swift](#swift)
- [What the second tree adds](#what-the-second-tree-adds)

## Who may use whom

An arrow means «may use». No arrow goes into a form, and no arrow leaves the core.

```mermaid
flowchart LR
  form["Form: a window, a page, a command, an API"] --> edges["Edges: one adapter for each outside thing"]
  form --> core["Core: the rules of the product"]
  edges --> core
  tool["Tool: scripts and test support"] -.-> form
  tool -.-> edges
  tool -.-> core
```

| Part | May use | Is used by |
| :--- | :--- | :--- |
| Core | Itself, and the names on its list | Edges, forms, tools |
| Edges | The core | Forms, tools |
| Form | The core and the edges | Tools |
| Tool | Everything | Nothing in the product |

Inside the form, one file joins the parts. It is the only file that picks an adapter.

## The root

The root holds records. Each program has its own folder, even when there is only one.

```text
README.md
LICENSE
RECORD.md        the project's record: choices, frozen values, budgets, exceptions
app/             the program, with its own build manifest
```

The record's paths start at the root, and its commands run there: `app/core/loan.py`, not `core/loan.py`. A path that starts with `~` starts at the person's home folder, such as `~/.lend.json`. The [example tools](../../examples/python/tool/) find the record from the folder they run in or the first one above it that holds `RECORD.md`, so they work from the root, from `app/`, and in the examples, where each program and its record share one folder.

The program's folder is named by what it is, `app/` or `server/`, never by the product's name ([rule 8](../rules.md#8-the-name-is-data)). The trees below are the inside of `app/`. Lend is the made-up product of [the examples](../../examples/). Each tree is drawn twice: on day one, with one form, and later with three forms.

## Go

Each place is a package, so each place is a build unit. The [Go example](../../examples/go/) has this shape.

```text
Day one                          Three forms
go.mod                           go.mod
core/                            core/
  loan.go                          loan.go
edges/                             remind.go
  filestore/store.go             edges/
forms/                             filestore/store.go
  command/                         memstore/store.go
    main.go    joins the parts     outbox/outbox.go
    command.go                   forms/
tool/                              api/
                                     main.go    joins the parts
                                     v1/v1.go
                                     v2/v2.go
                                   command/main.go, command.go
                                   job/main.go, job.go
                                 tool/
                                   checkcore/main.go
```

A form is a `main` package. The core imports nothing from `edges/` or `forms/`.

## Python

Each place is a package. A published program puts them under one package name, such as `lend.core`, so that the names do not meet other packages. The [Python example](../../examples/python/) has the day-one shape. It has no `pyproject.toml`, because nobody installs it.

```text
Day one                          Three forms
pyproject.toml                   pyproject.toml
core/                            core/
  __init__.py                      __init__.py
  loans.py                         loans.py
  product.py   the display name    product.py
edges/                           edges/
  json_steps.py                    json_steps.py
  json_store.py                    json_store.py
forms/                             mail.py
  command.py   joins the parts   forms/
samples/                           command.py   joins the parts
  json/                            api.py       joins the parts
    v1.json                        job.py       joins the parts
tests/                           samples/
tool/                            tests/
                                 tool/
```

## JavaScript or TypeScript

Each place is a folder, or a package of a workspace when the parts build apart. A `src/` folder above them changes nothing. The [JavaScript example](../../examples/js/) has the day-one shape with a web form.

```text
Day one                          Three forms
package.json                     package.json
core/                            core/
  index.js     the public names    index.js
  extend.js                        extend.js
  due.js                           due.js
edges/                           edges/
  dates.js                         dates.js
forms/                             http-store.js
  web/                           forms/
    main.js    joins the parts     web/main.js        joins the parts
    view.js                        web/view.js
tests/                             cli/main.js        joins the parts
tool/                              extension/main.js  joins the parts
                                 tests/
                                 tool/
```

The language does not stop a core file from importing a form. A check does: see [checks](checks.md#a-list-of-what-the-core-may-use).

## Swift

Each place is a target of `Package.swift`, so a target can import only what the manifest lists. The [Swift example](../../examples/swift/) has the day-one shape.

```text
Day one                          Three forms
Package.swift                    Package.swift
Sources/                         Sources/
  LendCore/                        LendCore/
    Extend.swift                     Extend.swift
    Loan.swift                       Loan.swift
  LendEdges/                       LendEdges/
    MemoryStore.swift                MemoryStore.swift
  LendCommand/                       CloudStore.swift
    main.swift  joins the parts    LendCommand/main.swift   joins the parts
Tests/                             LendApp/LendApp.swift    joins the parts
  LendCoreTests/                   LendWidget/Widget.swift  joins the parts
                                 Tests/
```

An app for a Mac or a phone often needs an Xcode project. The host then fixes some files, such as the app's `Info.plist`. Write down which ones, as [When a rule is wrong for you](../rules.md#when-a-rule-is-wrong-for-you) says.

## What the second tree adds

In each language, the move from one form to three only adds files. The files that change are on the list of [rule 7](../rules.md#7-growth-adds-and-does-not-move), such as the build manifest. No file moves, because the folders `core/`, `edges/` and `forms/` were there on day one.
