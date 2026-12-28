# Record of the Go example

The project's record of this made-up product: a server with two versions of its API, a command, a scheduled job and a copy between two stores.

## Choices

| Choice | Answer | Why | Date | Cost to change |
| :--- | :--- | :--- | :--- | :--- |
| Language | Go, standard library only | One build tool and no packages to update | 2026-12-26 | Every file |
| Storage engine | One JSON file, or memory | Enough for one person, and easy to read in a test | 2026-12-26 | One new adapter in `edges/` |
| Version of the API | In the address: `/v1`, `/v2` | A person can try it in a browser | 2026-12-26 | Every caller |

## Frozen values

| What | Value | Files | State | Reason |
| :--- | :--- | :--- | :--- | :--- |
| The address of version 1 of the API | `/v1/loans` | `forms/api/v1/v1.go` | live | Callers of version 1 hold this address until its end date, 1 July 2027. Then it is retired. |
| The format of the command's JSON output | `"format": 1` | `forms/command/command.go` | live | Programs read the JSON output of the command. |
| The command | `lend` | `forms/command/command.go` | live | The command that people type. A rename of the product keeps it. |

## Version 1 of the API

- Marked old on 1 July 2026. It stops answering on 1 July 2027.
- Callers ignore fields that they do not know.

## Checks

| Part | Command | Seconds | Memory MB |
| :--- | :--- | ---: | ---: |
| core | `go test ./core/...` | 30 | 500 |
| core imports | `go run ./tool/checkcore core` | 30 | 500 |
| all | `go test ./...` | 120 | 1000 |

The limits are for a cold run, with empty caches.
