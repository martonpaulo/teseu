# One version of the checker in many projects

A script that is copied into each project drifts. In one set of 26 copies of a repository, one shared script existed in 8 versions. So a project does not copy the checker. It holds two small files:

| File | What it is |
| :--- | :--- |
| [`teseuw.py`](../../checker/runner/teseuw.py) | The runner. It is the same in every project, and nobody edits it |
| `teseu.pin` | The version of the checker, its address and its SHA-256 |

## Start

1. Copy [`teseuw.py`](../../checker/runner/teseuw.py) to the root of the project. It is under MIT-0, so it needs no notice.
2. Copy `teseu.pin` from the [newest release](https://github.com/martonpaulo/teseu/releases/latest) to the same folder.
3. Write [the base file](checker.md#the-base-file), `teseu.toml`.
4. Run `python3 teseuw.py check`.

The words after `teseuw.py` go to [the checker](checker.md) as they are.

The first run downloads the pinned version and compares its SHA-256 with the pin. If they differ, it runs nothing and exits with 2. Then it keeps the file in `~/.cache/teseu`, so later runs use no network. Set `TESEU_CACHE` to keep it in another folder.

## Update

```sh
python3 teseuw.py --update 0.2.0
```

This runs all the checks of the project with version 0.2.0 first. If they pass, it writes the new version, address and SHA-256 in `teseu.pin`. If one fails, the pin stays as it was. The update is then one change to one file, and a reviewer sees it.

The new SHA-256 is that of the file that this computer received. Compare it with the one on the page of the release before you commit.

## In a build

**On GitHub**, one line runs the checker, and the project needs only its `teseu.toml`:

```yaml
- uses: actions/checkout@v7
  with:
    fetch-depth: 0
- uses: martonpaulo/teseu@v0.1.1
  with:
    since: ${{ github.event.pull_request.base.sha }}
```

`since` is empty on a push, and then all parts run. The parts need their own languages, so set those up in earlier steps.

**On another host**, run the runner. [`gitlab-ci.yml`](../../examples/ci/gitlab-ci.yml) is an example for GitLab.

## The report

```sh
python3 teseuw.py report ~/projects --shared 'scripts/*.sh'
```

Each folder is a project, or holds projects one level down. A project has a `teseu.pin`, a `teseu.toml` or a Git folder. The report compares `teseuw.py` and each file that `--shared` names:

```text
behind: garden pins 0.1.0, and the newest is 0.2.0
no pin: notes
differs: scripts/deploy.sh has 2 versions
  3b1f0c2a: garden, lend
  9c44d1e7: notes
report: judged 3 projects and 5 shared files, 3 findings
```

The newest version is the newest pin that it finds. To compare with another one, add `--newest 0.3.0`. The report changes nothing: each project updates with its own checks. It exits with 1 when it has a finding.
