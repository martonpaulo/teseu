# Changelog

Each version lists what changed for a person who uses Teseu. [The README](README.md#versions) says what each part of the number promises.

## [0.1.1] - 2026-12-30

- **The README** has an example of the GitHub Action that you can copy into a workflow ([#24](https://github.com/martonpaulo/teseu/issues/24)).
- **The checker is on PyPI**: `pip install teseu`. The version there is 0.1.0.
- **Rule 10** says what an adapter does when two programs write one store.
- **The evidence** has a trial of a Mac app that got a second client.

## [0.1.0] - 2026-12-29

The first version. Below 1.0.0 anything may change, the number of a rule included.

- **The rules**, each with its reason and an example that runs, in [the rules page](https://github.com/martonpaulo/teseu/blob/v0.1.0/docs/rules.md).
- **The checker** holds the rules that a program can judge, from one file, for Python, Go, JavaScript and TypeScript: [the page of the checker](https://github.com/martonpaulo/teseu/blob/v0.1.0/docs/reference/checker.md).
- **A runner** keeps one pinned version of the checker in each project: [how to start](https://github.com/martonpaulo/teseu/blob/v0.1.0/docs/reference/runner.md).
- **A GitHub Action**, `martonpaulo/teseu@v0.1.0`, runs the checker in a build.
- **The skill** for Claude Code reads the rules at the version that a project pins.
