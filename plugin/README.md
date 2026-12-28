# The Teseu plugin

One skill, `teseu:rules`, that gives Claude [the rules of Teseu](../docs/rules.md) at the moment they matter: a new project, a new form, a new vendor, a rename, a release.

```text
/plugin marketplace add martonpaulo/teseu
/plugin install teseu@teseu
```

- **It reads the rules at the version that your project pins**, from a line `Teseu rules: <tag or commit>` in your record. It holds no copy of them, so it cannot grow old. With no line, it reads the newest page and offers to write the line.
- **It starts with what you have**: nothing yet, a prototype, or a project that exists.
- **It says which rules do not fit your project, and why.** For a prototype or a one-file script, it says that you do not need this.
- **It writes no adapter, folder or check «for later»**, and nothing at all without your yes.

[Privacy](../PRIVACY.md): it collects and sends nothing.

## Trials

Five made-up requests in [`evals/`](evals/): a new project, a one-file script that must hear «you do not need this», a project that exists, a change of vendor and a rename. Run them from this folder; each run starts Claude on your own account:

```text
claude plugin eval . --ablation none --runs 1 --allow-tools WebFetch --judge-model sonnet --no-publish
```
