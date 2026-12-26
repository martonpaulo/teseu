# A second client

This page shows [rule 6](../rules.md#6-a-rule-lives-where-every-client-reaches-it) when a product that started on one system gets a client on another. In the examples, the first client is in [Swift](../../examples/swift/), for a Mac, and the second is a [web page](../../examples/js/).

## Four kinds of interface rule

The first client's rules are written in the words of its system. Sort each one into one of four kinds:

| Kind | Example | Where it goes |
| :--- | :--- | :--- |
| What the person needs | «A late loan cannot be extended.» «Every destructive action can be undone.» | The core, or the server, so that every client reaches it |
| How one system does it | «The Extend button is off in the toolbar.» «Undo is Command + Z, in the Edit menu.» | The notes of that client. The second client finds its own system's way |
| Only drawing | «The late date is red.» «The list has 12 points of space between rows.» | The client's own code. Nothing is shared |
| A hint that repeats a rule | «The time field steps by 15 minutes.» | The client's own code, as help. The core or the server still decides, and the client shows its refusal |

A sentence of the second kind often hides one of the first kind. «The Extend button is off when the loan is late» holds the rule «a late loan cannot be extended».

## Take the rules out of the first client

1. **List.** Read each screen of the first client. Write each condition that changes what the person can do: an `if` near a button, a disabled control, a check before a save, an alert.
2. **Sort.** Give each line one kind from the table above.
3. **Move the first kind.** Move each rule that the person needs into the core, one at a time, with a table of cases. The screen then asks the core.
4. **Leave the rest.** The other kinds stay in the first client. Do not copy them to the second client: it finds its own way.

Move a rule only when the second client needs it. [A project that already exists](adoption.md) says why.

## Three ways to share a rule

| Way | How | It costs |
| :--- | :--- | :--- |
| One core in a shared language | Both clients use one core, such as Kotlin Multiplatform, Rust with bindings, or TypeScript on the web and in a desktop shell | A language and a build that both systems accept. Each client must call across that border |
| A server that decides | The client asks the server, «can I extend this loan?», and draws the answer | A network call for each decision. The client needs an answer for when there is no connection |
| One table of cases | Each client writes the rule in its own language. Both test suites read one file of inputs and expected results | The rule is written twice. The table holds them together, and only the cases that it lists |

The examples use the third way. It is the cheapest when the two clients share no language and the rule is small.

## One rule for two clients

[`cases/can-extend.json`](../../examples/cases/can-extend.json) says the rule and its cases:

```json
{
  "rule": "A loan can be extended at most twice, and never once it is late.",
  "cases": [
    {"name": "a new loan", "extensions": 0, "daysLate": 0, "expected": true},
    {"name": "extended twice", "extensions": 2, "daysLate": 0, "expected": false},
    {"name": "one day late", "extensions": 0, "daysLate": 1, "expected": false}
  ]
}
```

The web client has the rule in [`core/extend.js`](../../examples/js/core/extend.js), and the Swift client in [`Extend.swift`](../../examples/swift/Sources/LendCore/Extend.swift). [`extend.test.js`](../../examples/js/tests/extend.test.js) and [`ExtendTests.swift`](../../examples/swift/Tests/LendCoreTests/ExtendTests.swift) read the same file.

Each client fails when it differs from the table. On a copy, the web rule was changed to accept one day late, and the Swift rule to accept a third extension:

```text
web:   ✖ can extend: one day late
Swift: XCTAssertEqual failed: ("true") is not equal to ("false") - A loan can be extended
       at most twice, and never once it is late. Case: extended twice
```

A new case goes into the table once, and both suites run it.

## With no connection

A client may keep, with no connection:

- The data that the person already saw, marked with the time it was read.
- The person's changes, in a queue with one key for each change. The client sends them when the connection returns.
- The rules of the core that it has as code, or as a table that it downloaded with a version.

A client must not decide alone what the server decides for everybody, such as whether an item is still free. It shows the change as waiting, and the server accepts or refuses it. When the server refuses, the client says why in one sentence and keeps the person's input.
