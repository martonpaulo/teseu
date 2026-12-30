# The landing page

Type: explanation

The design record of the landing page: the brief, the options and where the work is. The work is [#25](https://github.com/martonpaulo/teseu/issues/25).

## Where we are

- **Ready:** an audit of the live page, and one board with the directions and the character. The board is a page for the owner, kept outside Git.
- **Decided on 2026-12-30:** the open sea scene opens the page, and the shipyard drawing with the parts of the ship follows it. The character is in the scene only. The ship carries no made-up product name.
- **Decided on 2026-12-30, the character:** a Greek sailor with a blue cloak. Of six faces that each changed one thing, the owner took the one that is wider at the jaw and cheeks.
- **Built on 2026-12-30:** the chosen direction, in `site-source/`. After the owner's first look: one dark scheme, the first screen on one axis, motion in the scene, and the fixes under «The built page».
- **Next:** the owner sees the built page again, and it is published on his yes.

## The brief

- **Who reads it:** a developer alone or in a small team, who often writes code with an agent and may read English as a second language.
- **What they must understand in five seconds:** Teseu is a set of rules for the shape of a software project, with a checker and a skill for Claude, and one command installs it.
- **What it must never look like:** a generic page of a developer tool, or a promise with no cost.

## What every direction decides

| Pain of the page of 2026-12-30 | Decision |
| :--- | :--- |
| The first screen does not say what Teseu is, and its button jumps to the end of the page | The first screen says what it is and holds the install commands, each with a copy button |
| The ship has no names, and a press only changes a color | The ship is the galley of thirty oars from Plutarch, with six named parts. The visitor picks a change and one part lights |
| A press changes the height of a demo | Every answer shares one box, as tall as the longest |
| The story is a paragraph with two links | Plutarch speaks in his own words, on papyrus |
| «Is it the same ship?» has no answer | «Every part» shows what stays: the rules of the product, the data of its people and the promises |
| Two tables hold a pair of numbers in each cell | One gain and one cost, each with one large number. The full tables stay one step below |
| The page names twenty rules and shows none | The twenty rules appear in their four groups |

## The parts of the ship

| Part of the galley | Part of a project |
| :--- | :--- |
| The hold | The core: the rules of the product |
| The oars, one for each outside thing | The edges: one adapter each. An empty oar port waits for the next one |
| The sail | The form: a page, an app, a command, an API |
| The plate on the bow | The name: one value |
| The keel | What must not change: frozen values, stored data, promises |
| The sea | The outside: a database, a vendor, a system |

## The directions

| Direction | What changes for the visitor | Gains | Costs |
| :--- | :--- | :--- | :--- |
| A. Shipyard | The drawing of the ship with its parts is the first screen | Explains the architecture first. It is the earlier house drawing, now a ship | Dark and technical. The story and the character are small |
| B. Papyrus | The page is a scroll, and the ship is painted as on a Greek cup | The most memorable one. The story is the brand | Changes today's colors, so the icon and the social card follow. The parts come second |
| C. Open sea | A light scene: the galley at sea, and Theseus on deck with the next plank | Keeps today's colors. The character guides the page | More drawing to keep equal in every pose. May look light for a reader who wants numbers |
| C with the drawing of A | The scene of C, then the sheet of A with the parts | Welcomes first, explains second | Two styles of drawing on one page |

The recommendation was C: it keeps the colors of the icon and of the social card, it is the only light one, and it gives the character a part in the whole page. The best reason against it was that A explains the architecture faster. The owner chose C with the drawing of A, which answers that reason.

## The character

What never changes in Theseus: a wide head that is wider at the jaw than at the top, cheeks above a short full beard, low curly hair, thick brows over large round glasses, a broad smile, a stocky body and a new plank in his hand. He wears what a Greek sailor wore, because on this page he repairs the ship: a short linen tunic, a leather belt, sandals and a blue cloak held by a brooch. Never add: armor, a weapon, a hat that hides the hair, or a made-up name.

Two rounds failed because the face started from a default oval and the beard was one dark mass. The third round followed caricature practice: the shape of the head first, then the distances between the features, and a sheet where each face changes one thing, so the owner points at what brings it closer. The drawing becomes a pose sheet, with each part drawn once.

## The built page

`scripts/landing_art.mjs` holds the drawings and writes three fragments: the first screen, the sheet with the parts, and the start. `site/styles/site.css` gives the drawings their colors in each theme. The choices are radio buttons, so the page works with no script, and every answer shares one box as tall as the longest.

Exceptions to the shared rule for a first screen, until [martonpaulo/workbench#3535](https://github.com/martonpaulo/workbench/issues/3535) decides it:

- The shared hero takes a title, one button and one line. The sentence that says what Teseu is, and the install commands, are in Teseu's own fragment under them.
- The hero's button must be a place on the page, so it says «Read the rules» and goes to the twenty rules. It no longer jumps to the end of the page.
- The first screen stands on one axis, the one of the ship: the title, the sentence, the commands, then the button with its line, all centered. Two columns left the commands alone on the right, in line with nothing, and a left edge fought the centered ship.

Not done, because the standards say otherwise: the header has no link to a section or to the repository. A header holds the site's own pages, and the footer holds the link to the source.

The site has one scheme, a dark one, because its readers are developers. The site library knows only «system» and «light», so `site-source/site.json` says `"mode": "light"` and carries the dark colors as that one palette, and `site/styles/site.css` sets `color-scheme: dark`. [martonpaulo/workbench#3542](https://github.com/martonpaulo/workbench/issues/3542) asks the library for a dark mode of its own; when it has one, this goes back to plain data.

Motion has no end, so the scene has a control that stops it: the sea drifts, the ship rocks, and every two seconds one plank drops out for a new one. A new plank is gold, then weathers to the brown of the others before its turn comes again. A reader who asked for less motion, or whose browser runs no script, sees the still drawing with three new planks.

A large number shares its line with its unit («0 core files edited»), because a lone «0» read as a value that did not load. The passage on papyrus is upright: the display face ships no italic file, and a slanted upright reads badly. Both tables of steps share one set of column widths, a header over two columns carries a line as wide as the two, and every chart starts its bars on one line. Each group of rules is one row, its name on the left and its rules on the right, as in the start.

The header icon is now a rounded tile with clear corners, at the family's padding, so it shows no square on a ground of another color.

## Sources

- Plutarch, Life of Theseus, 23, in Bernadotte Perrin's translation of 1914, read at the [Perseus Digital Library](https://www.perseus.tufts.edu/hopper/text?doc=Perseus%3Atext%3A2008.01.0067%3Achapter%3D23%3Asection%3D1) on 2026-12-30.
- Every number on the page comes from [`docs/evidence.md`](../evidence.md).
