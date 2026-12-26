# Record of the Swift example

The first client of Lend. On a Mac it is an app. On Linux this example builds the same core as a command.

## Build units

| Target | Place | Uses |
| :--- | :--- | :--- |
| `LendCore` | Core | Only itself |
| `LendEdges` | Edges | `LendCore` |
| `lend` | Form | `LendCore`, `LendEdges` |

A target can import only what `Package.swift` lists. That does not hold the core alone: Swift can call C with no import.
