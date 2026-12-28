# Teseu

Rules for a project that changes every part and stays the same project.

> **State: draft 0.** The rules and the Claude skill are written. The tool that checks them and the site do not exist yet. [The issues](https://github.com/martonpaulo/teseu/issues) say what comes next.

## The ship

The people of Athens kept the ship of Theseus. When a plank rotted, they put a new one in its place. After many years no old plank was left. Philosophers have asked since then: is it still the same ship?

Software lives this every day. The name changes. The database changes. The app becomes a page, the page gets an API, the vendor closes.

Teseu is the Portuguese name of Theseus. It says how to build so that each plank can be replaced alone. It also says what must never be lost on the way:

- the rules of the product
- the data of the person
- the promises made to others

## The rules in one minute

1. **Three places from day one**: the core (the rules), the edges (one adapter for each outside thing that you use) and the form (an app, a page, a command, an API).
2. **Growth adds files and moves none.**
3. **The name is data.** What must not change with it is written down.
4. **Versions, channels and APIs are promises**, and each says what may break and when.
5. **Each part is checked alone**, inside a budget of time and memory.
6. **Your choices are yours.** No language, host, framework or vendor is fixed. Each choice is recorded with its reason.

[Read the twenty rules](docs/rules.md). [See them in folders and code](docs/reference/), in four languages. [See where they come from](docs/evidence.md), with the numbers and their limits.

## Use it today

In Claude Code, install [the skill](plugin/). It reads the rules at the version that your project pins, and says which ones do not fit:

```text
/plugin marketplace add martonpaulo/teseu
/plugin install teseu@teseu
```

With another agent, give it the page of rules, or read it before you create the first folder:

```text
Read this page:
https://raw.githubusercontent.com/martonpaulo/teseu/main/docs/rules.md
Then propose the first folders of this project.
Say which rules do not fit it, and why.
```

## Versions

Teseu follows its own [rule 12](docs/rules.md#12-a-version-number-says-what-it-promises). What is public is the number and the name of each rule, because people cite them, and the files under MIT-0 in [`examples/`](examples/).

- A rule that is removed or gets another number raises the first number.
- A new rule or a new example raises the second.
- Clearer words, with the same meaning, raise the third.

There is one channel, stable. Until the first tag, the rules page says «Draft 0».

## Licence

[MIT](LICENSE). Files made to be copied into your project will say MIT-0, so they need no notice.
