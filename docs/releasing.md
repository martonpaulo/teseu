# How a version is released

Type: how-to

One number covers the rules, the examples, the skill and the checker. [The README](../README.md#versions) says what it promises.

## A version on GitHub

1. Write the new version in `checker/src/teseu/__init__.py`, `plugin/.claude-plugin/plugin.json` and the first line of `docs/rules.md`.
2. Add its section to `CHANGELOG.md`, with the heading `## [0.2.0] - 2027-01-31`. Then build the site again, so its footer and its release notes have the new version. `site.mjs` is Workbench's site generator:

   ```sh
   python3 scripts/site_version.py --write
   scripts/release-notes.sh --json > releases.json
   node <workbench>/skills/bench-setup/scripts/site.mjs build --releases releases.json
   rm releases.json
   ```

3. Push the change to `main` and wait for Validate.
4. Tag that commit and push the tag, for example `v0.2.0`.

[Release](../.github/workflows/release.yml) then builds `teseu.pyz`, runs it on this repository and publishes it with `teseu.pin` and `teseuw.py`. It refuses a tag that is not on `main` or that does not match the version of the checker.

A tag never moves. If the run fails for a fault of the workflow, fix the workflow on `main`, then start Release by hand with that tag.

## Alpha and beta

An alpha is `0.2.0a1` and a beta is `0.2.0b1`, in the same places as the stable version. Open one only when a person asked to try it ([rule 13](rules.md#13-a-channel-is-a-promise-not-a-feeling)).

- On GitHub, the release is marked as a pre-release, so the address of the latest release stays on stable.
- On PyPI, `pip install teseu` gives the stable version, and `pip install --pre teseu` gives the pre-release. This holds only once a stable version is there, as [the trial](reference/versions-and-channels.md#a-trial-on-two-more-registries) shows.

## The package on PyPI

The package is [`teseu`](https://pypi.org/project/teseu/). Each upload needs the owner's yes for that upload.

PyPI trusts one publisher: the repository `martonpaulo/teseu`, with the workflow `publish.yml` and the environment `pypi`. A change to one of these names needs the same change on PyPI first.

For each upload, start [Publish](../.github/workflows/publish.yml) on the tag. PyPI gives that run a credential that lives for minutes. No key is stored in the repository.

## The GitHub Marketplace

The action works from its tag without a listing. A listing needs the owner's yes, and only the owner can make it: edit the release on GitHub, then select «Publish this Action to the GitHub Marketplace».
