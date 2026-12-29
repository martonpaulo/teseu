<!-- header:start: written by readme_header.py from product.json; never edit by hand -->

<div align="center">

<a href="https://teseu.martonpaulo.com/"><img src="site/social-card.jpg" width="100%" alt="Teseu: Change every part. Keep the project. A ship with three new planks. Free rules and a Claude skill, open source."></a>

# Teseu

Rules that let a project change its name, database, screens and vendors, one part at a time, and stay the same project. For any language.

<a href="https://teseu.martonpaulo.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/header/website-dark.svg"><img src="docs/readme/header/website-light.svg" height="56" align="middle" alt="Visit the Website"></picture></a>

<a href="https://github.com/martonpaulo/teseu/actions/workflows/validate.yml"><img src="https://img.shields.io/github/actions/workflow/status/martonpaulo/teseu/validate.yml?branch=main&amp;style=flat&amp;labelColor=30363d&amp;label=validate" height="20" alt="validate"></a>
<a href="https://github.com/martonpaulo/teseu/actions/workflows/deploy.yml"><img src="https://img.shields.io/github/actions/workflow/status/martonpaulo/teseu/deploy.yml?branch=main&amp;style=flat&amp;labelColor=30363d&amp;label=deploy" height="20" alt="deploy"></a>

</div>

<!-- header:end -->

**Teseu is a set of short rules for the shape of a software project.** Names, databases, screens and vendors all change with time. The rules give each of them one known place, so that a change replaces **one part** and leaves the rest as it was.

| You want to | Go to |
| :--- | :--- |
| Use it in your project | [Quick Start](#-quick-start) |
| Read the rules | [`docs/rules.md`](docs/rules.md) |
| See them in folders and code | [The reference pages](docs/reference/) and [the examples](examples/) |
| Check your project | [The checker](docs/reference/checker.md) |
| Know if they work, and what they cost | [The evidence](docs/evidence.md) |

You get:

- **Rules**, each with its reason and a small example that runs.
- **[A checker](docs/reference/checker.md)** for the rules that a program can judge. It reads Python, Go, JavaScript and TypeScript.
- **A skill for Claude Code** that applies only the rules that fit your project, and says which ones do not.
- **Honest numbers**, also where the rules cost more than they gave.

```mermaid
flowchart LR
  form["Form<br/>an app, a page,<br/>a command, an API"]
  core["Core<br/>the rules of the product"]
  edges["Edges<br/>one adapter for each<br/>outside thing"]
  outside["Outside<br/>a database, a vendor,<br/>a system"]
  form --> core
  form --> edges
  edges --> core
  edges --> outside
```

An arrow means «uses». The core uses nothing outside itself, so a new screen or a new vendor does not touch the rules of your product.

---

<br />

## 🌱 Quick Start

**With Claude Code**, install the skill, then describe your project or the change that you want to make:

```text
/plugin marketplace add martonpaulo/teseu
/plugin install teseu@teseu
```

**With another agent**, give it this text:

```text
Read this page:
https://raw.githubusercontent.com/martonpaulo/teseu/main/docs/rules.md
Then propose the first folders of this project.
Say which rules do not fit it, and why.
```

**Without an agent**, read [the rules](docs/rules.md) before you create the first folder. If the project already exists, start with [the adoption page](docs/reference/adoption.md): no file moves on the first day.

---

<br />

## The main ideas

| Idea | What you do |
| :--- | :--- |
| [Three places](docs/rules.md#1-three-places) | Put each file in the core, in an edge or in a form, from the first day |
| [Growth adds and does not move](docs/rules.md#7-growth-adds-and-does-not-move) | A new feature or vendor adds files, and moves none |
| [The name is data](docs/rules.md#8-the-name-is-data) | Keep the display name in one value, and write down what must not change with it |
| [A version is a promise](docs/rules.md#12-a-version-number-says-what-it-promises) | Say what each version, channel and API may break, and when |
| [Each part is checked alone](docs/rules.md#17-each-part-is-checked-alone-with-a-budget) | Give each check a limit of time and memory |
| [Your choices are yours](docs/rules.md#11-choices-are-recorded-not-assumed) | Choose any language, host or vendor, and record the reason |

<br />

## When you do not need it

A prototype, a script in one file and a project that ends soon do not need these rules. [When a rule is wrong for you](docs/rules.md#when-a-rule-is-wrong-for-you) has the other cases.

<br />

## Why the name

Athens kept the ship of Theseus for many years. When a plank rotted, a new one took its place, until no old plank was left. Philosophers still ask if it is the same ship.

Teseu is the Portuguese name of Theseus. For software, Teseu answers yes, if three things stay: the rules of the product, the data of its people and the promises made to others.

<br />

## Versions

What is public is the number and the name of each rule, because people cite them, and the files in [`examples/`](examples/). Teseu follows [its own rule](docs/rules.md#12-a-version-number-says-what-it-promises):

| Change | Part of the number that goes up |
| :--- | :--- |
| A rule is removed or gets another number | First |
| A new rule or a new example | Second |
| Clearer words with the same meaning | Third |

There is one channel, stable. Until the first tag, the rules page says «Draft 0».

---

<br />

## Limitations

- The rules cost more files on the first day, and a small project may never get that back.
- The numbers come from the projects of one person and from small trials. No hour of work was measured.
- The checker holds only some of the rules. It names the others, and a person or an agent reviews them.

<br />

## License

[MIT](LICENSE) © 2026 Marton Paulo.

The files in [`examples/`](examples/) are under [MIT-0](examples/LICENSE), so you can copy them with no notice.
