# Working on Teseu

- Display name: `Teseu`
- Code name: `Teseu`
- Slug: `teseu`
- Identifier name: `teseu`
- Benefit-first description: Rules that let a project change its name, database, screens and vendors, one part at a time, and stay the same project. For any language.
- Repository: `martonpaulo/teseu` (public)
- Landing page: https://teseu.martonpaulo.com/, built from `site-source/` into `site/` by Workbench's `site.mjs`. `product.json` holds the README header and the site's fixed paths.
- License: `MIT`. A file made to be copied into another project is `MIT-0` and says so.
- Development language: English.
- Asset folders: `site`, `design`: the published page's files and the social card's scene with its fonts.
- Product copy: English.
- Branch policy: `main` only.
- Commit policy: commit each coherent task after it is complete and validated.
- Push policy: push validated commits to `origin/main`.
- Rule questions: on
- Gate: `cd examples/go && go test ./... && go run ./tool/checkcore core && cd ../python && python3 -m unittest discover -s tests -t . && cd ../js && node --test tests/`
- Commits: Conventional Commits, one subject each. A commit made for an issue ends with `(#<issue number>)`.
- Versioning: semantic, from the first tagged release. Until then the rules page says «Draft 0».
- Skills baseline divergence `glossary` at `7ec7c2e2a3149419e828de7166e1aafdb7dc582e`: no `GLOSSARY.md`; the Words table of [`docs/rules.md`](docs/rules.md#words) is the one glossary, with each word's name in the literature, because the words are part of the product. A second table would copy it.

## Route map

Before editing under a path, read the file its row names.

| Path | Read first |
| :--- | :--- |
| `docs/rules.md`, `docs/evidence.md` | The Rules section below |
| `docs/reference/` | [`docs/reference/README.md`](docs/reference/README.md) |
| `examples/` | [`examples/README.md`](examples/README.md) |

## Rules

- [`docs/rules.md`](docs/rules.md) owns every rule. No other file repeats one: it links.
- [`docs/evidence.md`](docs/evidence.md) owns every number, with its limits. A number with no source does not enter.
- Write for a stranger. A rule fixes no language, host, framework, vendor or tool of its author.
- **This repository is public.** Never name a private project, person, machine, address or local path. A number from a private project enters only as a total, with no name.
- A rule has a name, a reason and one way to be held: a check, a test or a review. A rule that only adds noise leaves.
- Adding a rule needs a case where its absence cost something.
- Submit nothing to a store or a registry without the owner's yes for that exact submission.
