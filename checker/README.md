# teseu, the checker

It checks the parts of a project from one file, `teseu.toml`:

- what the core may import, and which part may use which
- only the checks of the parts that a change touches, with the reason for each one
- a budget of seconds and memory for each check
- a report of the projects that pin an old version, and of the shared files that differ
- its own proof, `teseu prove`, that it catches a planted break

```sh
pip install teseu
teseu check
```

It needs Python 3.11 or later, on Linux or macOS, and no other package. It reads the imports of Python, Go, JavaScript and TypeScript.

[The page of the checker](https://github.com/martonpaulo/teseu/blob/main/docs/reference/checker.md) has the commands, the file and the limits. The rules are [Teseu's](https://github.com/martonpaulo/teseu#readme).
