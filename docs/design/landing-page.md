# The landing page

Type: explanation

The design record of the landing page: the brief, the options and where the work is. The work is [#25](https://github.com/martonpaulo/teseu/issues/25).

## Where we are

- **Ready:** an audit of the live page, and one board with the directions and the character. The board is a page for the owner, kept outside Git.
- **Decided on 2026-12-30:** the open sea scene opens the page, and the shipyard drawing with the parts of the ship follows it. The character is in the scene only. The ship carries no made-up product name.
- **Decided on 2026-12-30, the character:** a Greek sailor with a blue cloak. Of six faces that each changed one thing, the owner took the one that is wider at the jaw and cheeks.
- **Built on 2026-12-30:** the chosen direction, in `site-source/`. «The built page» has what the owner's looks at it decided.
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

`scripts/landing_art.mjs` holds the drawings and writes three fragments: the first screen, the sheet with the parts, and the start. `site/styles/site.css` gives the drawings their colors. The choices are radio buttons, so the page works with no script, and every answer shares one box as tall as the longest.

What the owner's looks at the built page decided, on 2026-12-30:

- **One dark scheme**, because the readers are developers. The site library knows only «system» and «light», so `site-source/site.json` says `"mode": "light"` and carries the dark colors as that one palette, and `site/styles/site.css` sets `color-scheme: dark`. [martonpaulo/workbench#3542](https://github.com/martonpaulo/workbench/issues/3542) asks the library for a dark mode of its own; when it has one, this goes back to plain data.
- **The first screen** has the words on the left half (the title, one sentence, the command `pip install teseu` and the line of price and system) and the ship on the right half, large. It is as tall as the window, and the sea runs under both halves and down to its base. The owner chose this from three built options, after two earlier rounds: the command alone in the upper right corner, and everything on the ship's axis. A choice between the checker and Claude Code, a second command and a button were tried there and left: they made six pieces with no main one.
- **The header is a bar of its own tone**, with a line under it, and its pages stand at the right edge. In the tone of the page it did not read as a header, and pages in its middle left half of it empty.
- **The header holds four pages:** Rules (the twenty rules, the three places, the five mistakes, and when you do not need them), Evidence (every step of the two trials, and the counts of real changes), Install (the three ways to start) and Privacy. The home page keeps the ship, the sheet of its parts, the story, what Teseu gives and costs, and a short end: the command again, and those pages as three columns under one thin line each. Two pages with a few lines each were tried and read as empty.
- **Every part of the ship can be replaced: nine parts,** each large enough to press. They are the sail, the mast with its yard and ropes, the stern post, the bow, the hull with its keel and rail, three rows of planks, and the oars. Thirty parts, with each plank and each oar its own, were tried: too many to replace, and some too small to press. A press changes a part to the next of four designs. The sail, the mast top, the stern post, the bow, the planks and the blades of the oars have shapes of their own; the hull and the mast keep the shape that holds the others and change their wood or their paint. Every few seconds the scene replaces one part that is still the first one. A new part keeps its design and its color, because a part that turned back into the old color read as the same part. The new woods are gold, pale wood, red clay and blue paint, and each part takes them in its own order: a ship of gold parts only read as one yellow shape. The hull stays dark in every design, so the planks stand out on it. A line in the middle, under the ship, says what to do and counts the parts replaced; a part replaced twice is one part. When all nine are new, the ship fades far back and two lines stand in the middle of it, in the size of a sentence and with no line under them: «Every part is new. Is it still the same ship?», with a way to start again and a link to the story. A part left unchanged would hide the paradox. This motion has no end, so a control stops it, and it stops when the scene leaves the window. A reader who asked for less motion, or whose browser runs no script, sees the still drawing with one gold row of planks.
- **Three things keep the figures of the scene apart:** the moon is a small crescent away from the sail, the sail is a linen darker than the tunic of Theseus, and Theseus has a thin line of the sky's color around him. A full moon behind a cream sail beside a cream tunic read as one mass.
- **A group is shown by space and one thin line, never by a box around each thing.** A first pass put the same bordered panel around seven groups, which is a sign of a generated page; only a table of numbers has a frame now. A box has no colored line on one side, and nothing glows.
- **Only a row of numbers lights up under the pointer.** A panel that lit up and did nothing looked like a button.
- **On the sheet, the drawing is drawn in a quiet line** and the part that a choice replaces is solid gold; its number on the drawing and in the legend turns gold too. A thin gold outline was not seen. A chosen pill has one look on the whole page.
- **The story:** the three things that stay are three planks in the wood of the ship, and the passage has three beats, the middle one set large. The papyrus has a calm ground: a grid under small text hurt reading. The passage is upright, because the display face ships no italic file.
- **A large number shares its line with its unit** («0 core files edited»), because a lone «0» read as a value that did not load.
- **Each trial is one framed table** with its name and its note. Both tables share their columns, numbers sit in the middle of their column, a header over two columns carries a line as wide as the two, and Teseu's number is the strong one of each pair.
- **Each group of rules is one sheet of papyrus**, as the passage of Plutarch has one, with the names, the lists and the links on shared lines. Four bare columns read as one thing. The five mistakes and the three ways to start are rows: the name on the left, the rest on the right, so no line of text runs the width of the page.
- **On the sheet, a part of the drawing, its number and its line in the legend choose the change** that replaces that part, as its pill does. The hold, the keel and the sea choose nothing: no change replaces them. The legend names the part of the ship first and what it stands for second, and each answer starts with where the change is on the ship. «A vendor» lit an oar, and nothing said that the vendor is in the sea and the oar is its adapter. The plate for the name is a plaque with no word on it, and the empty oar port is gone: nothing explained it.
- **The pointer is a hand only over what a press changes:** a command to copy, a choice, a part of the ship, a part of the sheet that names a change, a link. Nothing on the page is disabled, so no pointer says «not allowed».

Exceptions to the shared rule for a first screen, until [martonpaulo/workbench#3535](https://github.com/martonpaulo/workbench/issues/3535) decides it:

- The shared hero takes a title, one button and one line. The sentence that says what Teseu is, and the install commands, are in Teseu's own fragment, and the page's stylesheet places all of them in one grid, with the commands before the button.
- The shared hero needs a button that leads to a place on the page. This page's action is a command to copy, and the rules are a page in the header, so the stylesheet hides that button.

The header holds the site's own pages only. It has no link to a section or to the repository, and the footer holds the link to the source.

The header icon is a rounded tile with clear corners, at the family's padding, so it shows no square on a ground of another color.

## Sources

- Plutarch, Life of Theseus, 23, in Bernadotte Perrin's translation of 1914, read at the [Perseus Digital Library](https://www.perseus.tufts.edu/hopper/text?doc=Perseus%3Atext%3A2008.01.0067%3Achapter%3D23%3Asection%3D1) on 2026-12-30.
- Every number on the page comes from [`docs/evidence.md`](../evidence.md).
