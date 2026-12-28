---
name: rules
description: "Teseu's rules for a project that changes every part and stays the same project. Use when a person starts a new project, adds a form (an app, a page, a command, an API), adds or changes a vendor, a store or another outside thing, renames the product, or prepares a release or a new version of stored data or an API. Also use it when they ask how to shape a project so that a part can be replaced alone, or whether the rules fit a script, a prototype or a small project: it may answer that they do not need them. Not for a code review with no change of shape, or a question that is only about a language or a framework."
---

# Teseu's rules

The rules live in one page, [`docs/rules.md`](https://github.com/martonpaulo/teseu/blob/main/docs/rules.md). This skill holds no copy of them: read them at the version that the project pins, then apply only what fits. Answer in the person's language.

## 1. Read the rules at the project's version

1. Look for a line `Teseu rules: <version>` in the project's record: `RECORD.md`, `AGENTS.md`, `CLAUDE.md` or `README.md`, in that order.
2. Read `https://raw.githubusercontent.com/martonpaulo/teseu/<version>/docs/rules.md`. The version is a tag such as `v1.0.0`, or a commit.
3. With no line, read the newest page, from `main`, and get its commit with `git ls-remote https://github.com/martonpaulo/teseu main`. Offer to write `Teseu rules: <that commit>` in the record, so the next reading is the same page. Write it only on a yes.
4. If the page cannot be read, say so and stop. Never answer from memory: a rule that you remember may be one that changed.

The rule numbers and names that you cite come from that page.

## 2. Start with what the person has

Ask, unless they already said it:

- **Nothing yet.** Propose the first folders of rule 1 and the first record: the choices of rule 11 and the frozen values of rule 9. Nothing else on day one.
- **A prototype.** Say that a prototype follows no rule (the page's «When a rule is wrong for you»). Name the one thing worth keeping from the first day: no rule of the product lives only in a screen. Stop there.
- **A project that exists.** Follow the cheapest steps first, in the order of [the adoption page](https://github.com/martonpaulo/teseu/blob/main/docs/reference/adoption.md) at the same version: records and checks before any file moves. A file moves only when a real change needs it.

## 3. Apply only what the change needs

Find the moment in the request and read only the rules it reaches:

| Moment | Rules |
| :--- | :--- |
| A new project | 1, 2, 4, 9, 11 |
| A new form | 4, 5, 6 |
| A new vendor, store or outside thing | 3, 10, 15, 16 |
| A rename | 8, 9 |
| A release, or a new version of stored data or of an API | 10, 12, 13, 14 |

Write an adapter only for an outside thing that the project uses today. A stand-in for tests is part of that adapter. Never add an adapter, a folder or a check «for later»: rule 7 makes the later change cheap without it.

## 4. Say which rules do not fit, and why

End each answer with the rules that you did not apply, each with its number and one reason from the project, such as «rule 14: there is no API» or «rule 13: there is one channel». When no rule fits, say so plainly: **you do not need this**, and why. A one-file script, a prototype, a project that ends soon and a page with no stored data are common cases.

## 5. What this skill never does

- It never moves files that a change does not need.
- It never fixes a language, a host, a framework or a vendor for the person.
- It never writes the pin, the record or a check without a yes.
