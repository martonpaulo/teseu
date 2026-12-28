# The listing in the Claude plugin directory

Ready for a submission. Nothing is submitted until the owner says yes to that exact submission.

| Field | Value |
| :--- | :--- |
| Name | Teseu |
| Plugin | `teseu`, from [`plugin/`](../../plugin/), version 0.1.0 |
| Icon | [`plugin/.claude-plugin/icon.png`](../../plugin/.claude-plugin/icon.png), 1024 px, drawn from [`icon.svg`](icon.svg): the ship of Theseus with one new plank |
| Category | Development |
| Short description | Rules for a project that changes every part and stays the same project. |
| Privacy page | `https://github.com/martonpaulo/teseu/blob/main/PRIVACY.md` |
| Support | `https://github.com/martonpaulo/teseu/issues` |
| Repository | `https://github.com/martonpaulo/teseu` |
| License | MIT |

## Long description

The ship of Theseus had every plank replaced, and people still ask if it is the same ship. Software lives this every day: the name changes, the database changes, the app gets a page, the vendor closes.

Teseu gives Claude twenty short rules for that life, at the moment they matter: a new project, a new form, a new vendor, a rename, a release. It reads the rules at the version your project pins, so its advice does not change under you. It starts with what you have: nothing yet, a prototype, or a project that exists. It says which rules do not fit your project, and why, and for a prototype it says that you do not need them. It writes no adapter for a thing you do not use, and nothing at all without your yes.

No language, host, framework or vendor is fixed. It collects and sends nothing.

## Example requests

- «I am starting a small app that tracks what I lend to friends. How should I lay out the folders?»
- «We are moving from one mail vendor to another. How do we do it so the next move is cheaper?»
- «We want to rename the product. What must not change?»
