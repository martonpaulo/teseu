#!/usr/bin/env node
// The drawings of the landing page, and the three fragments that hold them or repeat their words:
// the first screen (the scene), the sheet with the parts of the ship, and the start.
//
//   node scripts/landing_art.mjs           write site-source/fragments/{scene,change,start,begin}.html
//   node scripts/landing_art.mjs --check   exit 1 when a fragment differs from what this file writes
//
// Each drawing has one geometry, written once here. The page shows its first state with no script:
// the choices are radio buttons, and site/styles/site.css lights the part that a choice names.
// Colors that follow the theme are classes (sc- for the scene, sh- for the sheet), styled in site.css.
// Theseus keeps his own colors in every theme. docs/design/landing-page.md has what never changes in him.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT = path.join(ROOT, "site-source", "fragments");
const RULES = "https://github.com/martonpaulo/teseu/blob/main/docs/rules.md";

// --- Words that appear in more than one place ----------------------------------------------------

const COMMANDS = {
  check: ["pip install teseu", "teseu check"],
  claude: ["/plugin marketplace add martonpaulo/teseu", "/plugin install teseu@teseu"],
  agent: ["Read this page: https://raw.githubusercontent.com/martonpaulo/teseu/main/docs/rules.md Then propose the first folders of this project. Say which rules do not fit it, and why."],
};

/** Each change: the part of the ship that it replaces, and what the evidence says. Numbers are in docs/evidence.md. */
const CHANGES = [
  { id: "name", label: "The name", title: "A new name changes one value",
    changes: "One value. The name is data, kept in one place.",
    stays: "The frozen values. They are written down, so a new name does not touch them.",
    measured: "73 name changes were followed by 45 repair commits.",
    rule: "8. The name is data", on: "The plate on the bow." },
  { id: "database", label: "The database", title: "A new database changes one adapter",
    changes: "One adapter, the only file that knows the store.",
    stays: "The core and the screens. Stored data keeps one owner and one version.",
    measured: "A Go server got a file store with no rule file edited. The usual layout edited one.",
    rule: "10. Stored data has one owner and one version", on: "One oar. The database is in the sea, and an oar is the adapter that reaches it." },
  { id: "screen", label: "The screen", title: "A new screen adds one form",
    changes: "One form. A second form shares the core and the edges.",
    stays: "The rules of the product. A rule lives where every client reaches it.",
    measured: "A second client needed no copy of a rule. The usual layout copied one into two clients.",
    rule: "5. The form is a part", on: "The sail." },
  { id: "vendor", label: "A vendor", title: "A new vendor changes one adapter",
    changes: "One adapter, the only file that names the vendor.",
    stays: "The core, and every test but the adapter’s own.",
    measured: "52 vendor changes, with 6 files in the median change.",
    rule: "3. One adapter for each outside thing you use", on: "One oar. The vendor is in the sea, and an oar is the adapter that reaches it." },
  { id: "all", label: "Every part", title: "Every plank is new, and it is the same ship",
    changes: "Every plank, one at a time.",
    stays: "The rules of the product, the data of its people and the promises made to others.",
    measured: "In three growth steps of a Go server, no file of the core was edited.",
    rule: "7. Growth adds and does not move", on: "Every plank of the hull." },
];

/** The six parts of the sheet. A part that a change replaces names that change, so its number and its line choose it. */
const LEGEND = [
  ["Hold", "the core: the rules of the product"], ["Oars", "the edges: one adapter for each outside thing", "database"], ["Sail", "the form: a page, an app, a command, an API", "screen"],
  ["Plate", "the name: one value", "name"], ["Keel", "what must not change"], ["Sea", "the outside: a database, a vendor, a system"],
];

// --- Small pieces of markup ----------------------------------------------------------------------

const esc = (text) => String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
/** The site library's copyable command: main.js copies the text of its <code>. A shell command has the prompt that the library draws. */
const command = (text) =>
  `<p class="command" data-copy>${COMMANDS.check.includes(text) ? '<span class="command-prompt" aria-hidden="true">$</span>' : ""}<code>${esc(text).replace(/(?<=[A-Za-z0-9])([/.@-])(?=[A-Za-z0-9])/g, "$1<wbr>")}</code>` +
  `<span class="command-action" aria-hidden="true"><span class="command-icon"></span></span><span class="visually-hidden" aria-live="polite"></span></p>`;
const outside = (href, label) => `<a target="_blank" href="${href}" rel="noopener">${label}</a>`;

// --- Theseus ---------------------------------------------------------------------------------------

const T = {
  skin: "#c48a5e", skin2: "#a66c45", cloth: "#f3ead9", cloth2: "#e6dac4", navy: "#1d4866", navy2: "#173d57", leather: "#7a4b28",
  hair: "#2a1d19", gold: "#f2b84b", gold2: "#d99a2e", teeth: "#fff8ec", mouth: "#6e2c22", frame: "#17171c", cheek: "#d3806a",
};

/** Theseus as a Greek sailor, 340 by 440 units, his feet on y = 418. The head is wider at the jaw than at the top. */
function theseus() {
  const top = 12, jaw = 16, hairline = 55, lens = 26;
  const round = 'fill="none" stroke-linecap="round" stroke-linejoin="round"';
  const limb = (d, width, color) => `<path d="${d}" ${round} stroke="${color}" stroke-width="${width}"/>`;
  let curls = "";
  for (let i = 0; i <= 12; i++) {
    const a = Math.PI * (1.1 + (0.8 * i) / 12);
    curls += `<circle cx="${(170 + (66 - top * 0.7) * Math.cos(a)).toFixed(1)}" cy="${(88 + 56 * Math.sin(a)).toFixed(1)}" r="8"/>`;
  }
  const leg = (x, turn, pivot) => `<g transform="rotate(${turn} ${pivot} 340)">
      <rect x="${x}" y="330" width="42" height="84" rx="17" fill="${T.skin}"/><path d="M${x + 30},334h12v76h-12z" fill="${T.skin2}" opacity="0.5"/>
      <path d="M${x},374h42M${x},388h42" ${round} stroke="${T.leather}" stroke-width="5"/><rect x="${x - 6}" y="406" width="56" height="13" rx="6.5" fill="${T.leather}"/>
    </g>`;
  const start = 101 + top * 0.6 - jaw * 0.4;
  return `<rect x="276" y="112" width="27" height="308" rx="5" fill="${T.gold}"/><path d="M284,138V214M295,250V340M284,310V396" ${round} stroke="${T.gold2}" stroke-width="2.5"/>
    <path d="M90,206Q170,180 250,206L266,356Q170,372 74,356Z" fill="${T.navy2}"/>
    ${leg(116, -3, 138)}
    ${leg(182, 4, 202)}
    ${limb("M106,216 L68,260 L100,286", 36, T.skin)}${limb("M106,216 L92,234", 42, T.cloth)}<circle cx="102" cy="288" r="17" fill="${T.skin}"/>
    ${limb("M234,216 L270,260 L288,236", 36, T.skin)}${limb("M234,216 L248,234", 42, T.cloth)}<circle cx="289" cy="230" r="17.5" fill="${T.skin}"/>
    <path d="M280,225h17M280,234h17" ${round} stroke="${T.skin2}" stroke-width="2.5"/>
    <path d="M96,208Q170,182 244,208L255,340Q170,356 85,340Z" fill="${T.cloth}"/><path d="M244,208L255,340Q212,350 170,352Q222,318 226,212Z" fill="${T.cloth2}"/>
    <path d="M86,326Q170,342 254,326L255,340Q170,356 85,340Z" fill="${T.navy}"/><path d="M92,334Q170,349 248,334" fill="none" stroke="${T.gold}" stroke-width="3.4" stroke-dasharray="9 6"/>
    <path d="M148,190Q170,214 192,190L192,182H148Z" fill="${T.skin2}"/><path d="M90,288Q170,306 250,288" ${round} stroke="${T.leather}" stroke-width="16"/>
    <path d="M97,208Q118,196 146,190Q170,214 194,190Q222,196 243,208L240,228Q204,214 170,232Q136,214 100,228Z" fill="${T.navy}"/>
    <circle cx="170" cy="226" r="9" fill="${T.gold}"/><circle cx="170" cy="226" r="3.4" fill="${T.gold2}"/>
    <g fill="${T.skin}"><circle cx="93" cy="114" r="12"/><circle cx="247" cy="114" r="12"/>
      <path d="M${96 + top},100C${96 + top},54 128,36 170,36C212,36 ${244 - top},54 ${244 - top},100C${248 + jaw},150 ${216 + jaw / 2},172 170,172C${124 - jaw / 2},172 ${92 - jaw},150 ${96 + top},100Z"/></g>
    <g fill="${T.cheek}" opacity="0.45"><ellipse cx="118" cy="136" rx="13" ry="8"/><ellipse cx="222" cy="136" rx="13" ry="8"/></g>
    <g fill="${T.hair}">
      <path d="M${start},116C${93 - jaw},156 ${122 - jaw / 2},177 170,177C${218 + jaw / 2},177 ${247 + jaw},156 ${340 - start},116C238,136 229,148 211,151C205,141 196,135 182,135C176,135 174,138 170,138C166,138 164,135 158,135C144,135 135,141 129,151C111,148 102,136 ${start},116Z"/>
      <path d="M${95 + top},104C${87 + top},54 124,28 170,28C216,28 ${253 - top},54 ${245 - top},104C${243 - top},88 238,${hairline + 18} 228,${hairline + 12}C214,${hairline + 4} 196,${hairline} 170,${hairline}C144,${hairline} 126,${hairline + 4} 112,${hairline + 12}C102,${hairline + 18} ${97 + top},88 ${95 + top},104Z"/>
      ${curls}
    </g>
    <path d="M143,147Q170,176 197,147Z" fill="${T.mouth}"/><path d="M147,148Q170,154 193,148L189,155Q170,164 151,155Z" fill="${T.teeth}"/>
    <path d="M121,90Q139,79 158,87M182,87Q201,79 219,90" ${round} stroke="${T.hair}" stroke-width="6"/>
    <g fill="${T.hair}"><ellipse cx="${170 - lens - 4}" cy="112" rx="5.2" ry="6.2"/><ellipse cx="${170 + lens + 4}" cy="112" rx="5.2" ry="6.2"/></g>
    <g fill="${T.teeth}"><circle cx="${170 - lens - 5.8}" cy="109.6" r="1.7"/><circle cx="${170 + lens + 2.2}" cy="109.6" r="1.7"/></g>
    <path d="M158,125Q170,141 182,125" ${round} stroke="${T.skin2}" stroke-width="3.4"/>
    <g fill="#ffffff" fill-opacity="0.2" stroke="${T.frame}" stroke-width="3.6"><circle cx="${170 - lens - 5}" cy="110" r="${lens}"/><circle cx="${170 + lens + 5}" cy="110" r="${lens}"/></g>
    <path d="M165,105Q170,99 175,105M${170 - 2 * lens - 5},106L${94 + top},102M${170 + 2 * lens + 5},106L${246 - top},102" ${round} stroke="${T.frame}" stroke-width="3.6"/>`;
}

// --- The galley of thirty oars, side view. 900 by 520 units, the waterline on y = 404. -------------

const HULL = "M132,296H770L778,246Q790,234 801,246L797,318Q813,356 864,380L812,399Q790,405 760,409C600,433 300,433 196,411C150,399 112,356 100,296C92,246 100,196 127,160Q141,146 153,160C134,196 126,250 132,296Z";
const KEEL = "M100,296C112,356 150,399 196,411C300,433 600,433 760,409Q790,405 812,399L864,380";
const STRAKES = [
  { y: 300, joints: [96, 290, 618, 760, 870] },
  { y: 336, joints: [96, 204, 384, 566, 734, 870] },
  { y: 372, joints: [120, 330, 520, 694, 870] },
];
/** The oar ports: eight oars. Two oars carry a name. */
const OARS = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => ({ x: 206 + i * 50, name: i === 2 ? " oar-database" : i === 5 ? " oar-vendor" : "" }));

function waves(y, rise, step, cls, from, to) {
  let d = `M${from},${y}`;
  for (let x = from; x < to; x += step) d += `q${step / 2},${-rise} ${step},0`;
  return `<path class="${cls}" d="${d}V2400H${from}Z"/>`;
}

function planks(p) {
  return STRAKES.map((row) => row.joints.slice(0, -1).map((x, i) =>
    `<rect class="${p}-plank" x="${x + 3}" y="${row.y}" width="${row.joints[i + 1] - x - 6}" height="32" rx="4"/>`).join("")).join("\n      ");
}

// --- The scene: every part of the ship can be replaced --------------------------------------------
//
// A part that can be replaced is a group with class sc-swap and data-design="0". Its designs are its
// children d0 to d3; site.css shows the one that data-design names, and site/scripts/ship.js moves to the
// next one when the reader presses the part, or by itself every few seconds. With no script the scene is
// the still drawing: every part in its first design, and the middle row of planks in its second, the gold one.
// There are nine parts, each large enough to press: the sail, the mast with its yard and ropes, the stern
// post, the bow, the hull with its keel and rail, three rows of planks, and the oars. A piece that belongs
// to a part and lies elsewhere in the drawing names it with data-of.

const SAIL = "M300,92H580C593,150 591,206 572,252H308C289,206 287,150 300,92Z";
const SAIL_ROUND = "M298,92H582C584,206 520,268 440,268C360,268 296,206 298,92Z";
const SAIL_POINT = "M298,92H582L446,272Z";
const SAIL_TORN = "M300,92H580C592,150 590,200 574,244L540,226L506,252L472,228L438,256L404,230L370,254L336,228L306,246C290,200 288,150 300,92Z";

/** One part with its designs. `hit` is an unseen shape that makes a thin part easy to press. */
const swap = (name, label, designs, hit = "") =>
  `<g class="sc-swap sc-ctl" data-part="${name}" data-design="0" data-label="${label}">${hit}
    ${designs.map((d, i) => `<g class="d d${i}">${d}</g>`).join("\n    ")}
  </g>`;

/** The planks of the hull, in three rows. A row is one part: its planks are replaced together, each one
 *  a board with three ways to have been made. The tone of a row says in which order it takes the woods of
 *  a new part. The middle row is new in the still drawing. */
function scenePlanks() {
  const rows = [{ name: "upper", tone: 1, design: 0 }, { name: "middle", tone: 0, design: 1 }, { name: "lower", tone: 2, design: 0 }];
  return STRAKES.map((row, k) => {
    const boards = row.joints.slice(0, -1).map((x0, i) => {
      const x = x0 + 3, w = row.joints[i + 1] - x0 - 6, y = row.y, mid = x + w / 2;
      const nails = (xs) => xs.map((nx) => `<circle class="sc-nail" cx="${nx}" cy="${y + 16}" r="2.8"/>`).join("");
      return `<rect class="sc-plank" x="${x}" y="${y}" width="${w}" height="32" rx="4"/>` +
        `<g class="d d1">${nails([x + 12, x + w - 12])}</g>` +
        `<g class="d d2"><path class="sc-joint" d="M${mid},${y + 2}V${y + 30}"/>${nails([mid - 10, mid + 10])}</g>` +
        `<g class="d d3"><path class="sc-grain" d="M${x + 10},${y + 11}H${x + w - 10}M${x + 18},${y + 22}H${x + w - 24}"/></g>`;
    }).join("");
    return `<g class="sc-swap sc-ctl" data-part="planks-${rows[k].name}" data-tone="${rows[k].tone}" data-design="${rows[k].design}" data-label="Replace the ${rows[k].name} planks">${boards}</g>`;
  }).join("\n      ");
}

/** An oar from its port: the shaft, and four blades. It is drawn pointing down and turned to its angle.
 *  The blades are large, and the wave in front of the ship starts below them, so a new blade is seen. */
function oar(x, y, length, angle, size = 1) {
  const at = length - 21 * size, s = (v) => +(v * size).toFixed(1);
  const blades = [
    `<path class="sc-blade" d="M${s(-5)},${at}L${s(-7)},${at + s(28)}L${s(2)},${at + s(30)}L${s(5)},${at + s(2)}Z"/>`,
    `<ellipse class="sc-blade" cx="0" cy="${at + s(15)}" rx="${s(10)}" ry="${s(16)}"/>`,
    `<path class="sc-blade" d="M0,${at - s(6)}L${s(11)},${at + s(14)}L0,${at + s(34)}L${s(-11)},${at + s(14)}Z"/>`,
    `<rect class="sc-blade" x="${s(-10)}" y="${at}" width="${s(20)}" height="${s(28)}" rx="${s(3)}"/>`,
  ];
  return `<g transform="translate(${x} ${y}) rotate(${angle})">` +
    `<path class="sc-oar${size > 1.5 ? " sc-steer" : ""}" d="M0,0V${length}"/>${blades.map((b, i) => `<g class="d d${i}">${b}</g>`).join("")}</g>`;
}

/** The scene of the first screen: the galley at sea with one new row of planks, and Theseus on deck. The sea runs past both edges.
 *  Three things keep the figures apart: the moon is a small crescent away from the sail, the sail is a linen
 *  darker than the tunic of Theseus, and Theseus has a thin line of the sky's color around him. */
function scene() {
  const oars = OARS.map(({ x }) => `${oar(x, 352, 117, 20, 1.5)}<circle class="sc-port" cx="${x}" cy="352" r="5"/>`).join("\n    ");
  const seams = `<path class="sc-seam" d="M370,94C362,150 364,204 372,250M440,94V250M510,94C518,150 516,204 508,250"/>`;
  const sail = swap("sail", "Replace the sail", [
    `<path class="sc-sail" d="${SAIL}"/>${seams}`,
    `<path class="sc-sail-blue" d="${SAIL_POINT}"/><path class="sc-edge" d="M298,92H582L446,272Z"/>`,
    `<path class="sc-sail" d="${SAIL_TORN}"/><g clip-path="url(#scene-torn)"><path class="sc-stripe" d="M330,80v200M385,80v200M440,80v200M495,80v200M550,80v200"/></g>`,
    `<path class="sc-sail-gold" d="${SAIL_ROUND}"/><circle class="sc-sail" cx="440" cy="166" r="34"/>`,
  ]);
  const mast = swap("mast", "Replace the mast, the yard and the ropes", [
    `<rect class="sc-spar" x="435" y="60" width="10" height="24" rx="3"/>`,
    `<rect class="sc-pole" x="434" y="48" width="12" height="36" rx="3"/><path class="sc-new" d="M446,50L502,63L446,78Z"/>`,
    `<rect class="sc-spar" x="435" y="40" width="10" height="44" rx="3"/><path class="sc-pole" d="M416,50H464L457,76H423Z"/><path class="sc-new" d="M416,50H464V56H416Z"/>`,
    `<rect class="sc-pole" x="434" y="56" width="12" height="28" rx="3"/><path class="sc-new" d="M440,26L452,44L440,62L428,44Z"/><circle class="sc-sail" cx="440" cy="44" r="5"/>`,
  ], `<rect class="sc-hit" x="408" y="22" width="100" height="62"/><rect class="sc-spar sc-yard" x="290" y="84" width="300" height="9" rx="4"/>`);
  const stern = swap("stern", "Replace the stern post", [
    `<path class="sc-fan" d="M132,158Q120,140 104,138M139,152Q134,132 122,122M148,154Q150,134 144,120"/>`,
    `<path class="sc-curl" d="M139,160C122,128 140,92 170,98C192,103 192,132 173,133C161,133 157,121 166,115"/>`,
    `<path class="sc-neck" d="M140,160C124,132 130,102 152,94C166,90 176,98 174,108"/><circle class="sc-head" cx="172" cy="104" r="11"/><path class="sc-new" d="M180,98L204,106L180,112Z"/><circle class="sc-eye" cx="173" cy="101" r="2.6"/>`,
    `<path class="sc-sail" d="M138,160C118,132 108,104 114,78C132,94 142,124 143,158Z"/><path class="sc-sail-blue" d="M146,158C146,126 158,100 182,90C182,118 168,142 152,160Z"/>`,
  ], `<rect class="sc-hit" x="96" y="72" width="112" height="92"/>`);
  const bow = swap("bow", "Replace the bow", [
    `<ellipse class="sc-eye" cx="778" cy="330" rx="11" ry="7"/><circle class="sc-pupil" cx="780" cy="330" r="3.4"/>`,
    `<path class="sc-new" d="M842,366L916,385L842,402Z"/><circle class="sc-eye" cx="778" cy="330" r="6"/><circle class="sc-pupil" cx="779" cy="330" r="2.6"/>`,
    `<circle class="sc-new" cx="778" cy="328" r="22"/><circle class="sc-ring-dark" cx="778" cy="328" r="14"/><circle class="sc-pupil" cx="778" cy="328" r="4.5"/>`,
    `<path class="sc-sail" d="M786,248C784,212 802,190 836,184C824,204 816,224 808,250Z"/><ellipse class="sc-eye" cx="778" cy="330" rx="11" ry="7"/><circle class="sc-new" cx="780" cy="330" r="3.8"/>`,
  ], `<circle class="sc-hit" cx="778" cy="330" r="26"/>`);
  return `<svg class="scene" viewBox="0 44 900 476" role="group" aria-label="The galley of Theseus at sea, with one new row of planks in its hull. Theseus stands on deck and holds the next plank.">
  <defs><clipPath id="scene-hull"><path d="${HULL}"/></clipPath><clipPath id="scene-torn"><path d="${SAIL_TORN}"/></clipPath>
    <filter id="scene-keyline" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="6" result="grown"/><feFlood class="sc-sky-flood"/><feComposite in2="grown" operator="in" result="line"/><feMerge><feMergeNode in="line"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
  <circle class="sc-sun" cx="772" cy="112" r="42"/><circle class="sc-sky" cx="790" cy="100" r="35"/>
  ${waves(410, 9, 75, "sc-sea-1", -1900, 2800)}
  ${waves(452, 7, 60, "sc-sea-2", -1900, 2800)}
  <g class="sc-ship">
  <path class="sc-rope-hit" data-of="mast" d="M440,66L142,172M440,66L788,244"/><path class="sc-rope" d="M440,66L142,172M440,66L788,244"/>
  <rect class="sc-spar sc-pole-low" data-of="mast" x="435" y="84" width="10" height="214" rx="3"/>
  ${sail}
  ${mast}
  <g transform="translate(140 114) scale(0.445)" filter="url(#scene-keyline)">
    ${theseus()}
  </g>
  <g class="sc-swap sc-ctl" data-part="hull" data-design="0" data-label="Replace the hull and the keel"><path class="sc-hull" d="${HULL}"/></g>
  <g clip-path="url(#scene-hull)">
      ${scenePlanks()}
  </g>
  <rect class="sc-rail" data-of="hull" x="150" y="287" width="612" height="10" rx="3"/>
  ${stern}
  ${bow}
  <path class="sc-keel" data-of="hull" d="${KEEL}"/>
  <g class="sc-swap sc-ctl" data-part="oars" data-tone="3" data-design="0" data-label="Replace the oars">
    ${oar(158, 282, 191, 10.25, 2)}
    ${oars}
  </g>
  </g>
  ${waves(486, 6, 90, "sc-sea-3", -1900, 2800)}
</svg>`;
}

/** The sheet: the same galley as a line drawing, with its six parts numbered. No character, and the plate says «name». */
function sheet() {
  const oars = OARS.map(({ x, name }) => `<g class="sh-oar${name}"${name ? ` data-choose="${name.replace(" oar-", "")}"` : ""}><path class="sh-shaft" d="M${x},352L${x - 40},462"/><path class="sh-blade" d="M${x - 35},448L${x - 46},478L${x - 38},480L${x - 29},451Z"/><circle class="sh-port" cx="${x}" cy="352" r="5"/></g>`).join("\n    ");
  const marks = [["core", 452, 316], ["edges", 286, 430], ["form", 440, 166], ["name", 694, 272], ["keel", 560, 424], ["sea", 820, 462]];
  const mark = (size) => marks.map(([, x, y], i) =>
    `<g class="sh-mark sh-mark-${size} sh-mark-${i + 1}"${LEGEND[i][2] ? ` data-choose="${LEGEND[i][2]}"` : ""}><circle cx="${x}" cy="${y}" r="${size === "small" ? 15 : 27}"/><text x="${x}" y="${y + (size === "small" ? 6 : 11)}" text-anchor="middle">${i + 1}</text></g>`).join("");
  const sea = (y, rise, step) => { let d = `M-30,${y}`; for (let x = -30; x < 930; x += step) d += `q${step / 2},${-rise} ${step},0`; return `<path class="sh-sea" d="${d}"/>`; };
  return `<svg class="sheet-art" viewBox="0 40 900 462" role="img" aria-labelledby="sheet-art-title">
  <title id="sheet-art-title">The galley of thirty oars, side view, with six numbered parts: 1 the hold, 2 the oars, 3 the sail, 4 the plate for the name, 5 the keel, 6 the sea.</title>
  <defs><clipPath id="sheet-hull"><path d="${HULL}"/></clipPath></defs>
  ${sea(410, 9, 75)}
  <path class="sh-thin" d="M440,66L142,172M440,66L788,244"/>
  <rect class="sh-line" x="435" y="60" width="10" height="238" rx="3"/>
  <g class="sh-sail" data-choose="screen"><path class="sh-line" d="M300,92H580C593,150 591,206 572,252H308C289,206 287,150 300,92Z"/>
    <path class="sh-thin" d="M370,94C362,150 364,204 372,250M440,94V250M510,94C518,150 516,204 508,250"/></g>
  <rect class="sh-line" x="290" y="84" width="300" height="9" rx="4"/>
  <path class="sh-shaft" d="M158,282L124,470"/><path class="sh-blade" d="M131,428L112,486L126,490L140,432Z"/>
  <path class="sh-line" d="${HULL}"/>
  <g clip-path="url(#sheet-hull)" data-choose="all">
      ${planks("sh")}
  </g>
  <path class="sh-edge" d="${HULL}"/>
  <rect class="sh-line" x="150" y="287" width="612" height="10" rx="3"/>
  <path class="sh-thin" d="M132,158Q120,140 104,138M139,152Q134,132 122,122M148,154Q150,134 144,120"/>
  <ellipse class="sh-line" cx="778" cy="330" rx="11" ry="7"/><circle class="sh-port" cx="780" cy="330" r="3.4"/>
  <rect class="sh-line sh-hold" x="312" y="302" width="280" height="28" rx="6"/>
  <path class="sh-keel" d="${KEEL}"/>
  <g class="sh-plate" data-choose="name"><rect class="sh-line" x="648" y="303" width="92" height="26" rx="4"/><path class="sh-engrave" d="M668,312H720M668,320H704"/><circle class="sh-rivet" cx="657" cy="316" r="2.4"/><circle class="sh-rivet" cx="731" cy="316" r="2.4"/></g>
  <g>
    ${oars}
  </g>
  ${sea(452, 7, 60)}${sea(486, 6, 90)}
  ${mark("small")}${mark("large")}
</svg>`;
}

// --- The fragments ---------------------------------------------------------------------------------

/** Radio buttons that precede what they change, so the page needs no script: site.css reads which one is checked. */
const radios = (group, items) => items.map(({ id }, i) =>
  `<input class="choice-input" type="radio" name="${group}" id="${group}-${id}" value="${id}"${i ? "" : " checked"}>`).join("\n    ");
const labels = (group, items) => items.map(({ id, label }) => `<label class="choice" for="${group}-${id}">${label}</label>`).join("\n      ");

const sceneFragment = () => `<div class="first">
  <p class="first-lead">Teseu is twenty rules for the shape of a software project, with a checker and a skill for Claude.</p>
</div>
${scene()}
<button class="motion-toggle" type="button" data-motion-toggle aria-pressed="false" hidden>
  <svg class="motion-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 5v14M15.5 5v14"/></svg>
  <svg class="motion-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5l11 7-11 7z"/></svg>
  <span class="visually-hidden">Pause the motion</span>
</button>
<p class="scene-say" data-scene-say hidden>Press a part of the ship to replace it. <span data-scene-count></span></p>
<div class="scene-ask" data-scene-ask hidden>
  <p><span>Every part is new.</span> <span>Is it still the same ship?</span></p>
  <p class="scene-ask-next"><button class="choice" type="button" data-scene-again>Start again</button> <a href="#paradox">Read the old story</a></p>
</div>
`;

const changeFragment = () => `<section class="section sheet" id="change" aria-labelledby="change-title">
  <h2 id="change-title">What do you want to change?</h2>
  <p>A project changes its name, its database, its screens and its vendors, one at a time. Choose a change, and the part that it replaces turns gold.</p>
  <fieldset class="chooser" aria-labelledby="change-title">
    ${radios("change", CHANGES)}
    <div class="choices">
      ${labels("change", CHANGES)}
    </div>
    <div class="sheet-body">
      <figure class="sheet-figure">
${sheet().split("\n").map((line) => "        " + line).join("\n")}
        <figcaption>The galley of thirty oars, side view.</figcaption>
      </figure>
      <div class="results">
        ${CHANGES.map((c) => `<div class="result result-${c.id}">
          <h3>${c.title}</h3>
          <dl>
            <dt>On the ship</dt><dd>${c.on}</dd>
            <dt>Changes</dt><dd>${c.changes}</dd>
            <dt>Stays</dt><dd>${c.stays}</dd>
            <dt>Measured</dt><dd>${c.measured}</dd>
            <dt>Rule</dt><dd>${c.rule}</dd>
          </dl>
        </div>`).join("\n        ")}
      </div>
      <ol class="legend">
        ${LEGEND.map(([name, text, choose]) => choose
          ? `<li><label for="change-${choose}"><strong>${name}</strong> ${text}</label></li>`
          : `<li><span><strong>${name}</strong> ${text}</span></li>`).join("\n        ")}
      </ol>
      <p class="visually-hidden" aria-live="polite" data-result-say></p>
    </div>
  </fieldset>
</section>
`;

const startFragment = () => `<section class="section" id="ways" aria-labelledby="ways-title">
  <h2 id="ways-title">Three ways to start</h2>
  <div class="paths-own">
    <div class="path-own">
      <div>
        <h3>With Claude Code</h3>
        <p>Install the skill. Then describe your project, or the change that you want to make. The skill reads the rules at the version that your project pins, and says which ones do not fit.</p>
      </div>
      <div class="path-commands">
        ${COMMANDS.claude.map(command).join("\n        ")}
      </div>
    </div>
    <div class="path-own">
      <div>
        <h3>With another agent</h3>
        <p>Give it this text. It reads the same rules.</p>
      </div>
      <div class="path-commands">
        ${COMMANDS.agent.map(command).join("\n        ")}
      </div>
    </div>
    <div class="path-own">
      <div>
        <h3>Check a project</h3>
        <p>Name its parts in ${outside("https://github.com/martonpaulo/teseu/blob/main/docs/reference/checker.md#the-base-file", "a base file")}. Then install the checker and run it. It reads Python, Go, JavaScript and TypeScript.</p>
      </div>
      <div class="path-commands">
        ${COMMANDS.check.map(command).join("\n        ")}
      </div>
    </div>
  </div>
  <p>Without an agent, read ${outside(RULES, "the twenty rules")} before you create the first folder. If the project already exists, start with ${outside("https://github.com/martonpaulo/teseu/blob/main/docs/reference/adoption.md", "the adoption page")}: no file moves on the first day.</p>
</section>
`;

/** The end of the home page: the command again, and the three pages that hold the rest. */
const beginFragment = () => `<section class="section" id="start" aria-labelledby="start-title">
  <h2 id="start-title">Start</h2>
  <div class="begin">
    ${command(COMMANDS.check[0])}
  </div>
  <ul class="skip">
    <li><strong><a href="/install/">Three ways to start</a></strong> With Claude Code, with another agent, or with the checker alone.</li>
    <li><strong><a href="/rules/">The twenty rules</a></strong> With the three places, and the five mistakes that a change exposes.</li>
    <li><strong><a href="/evidence/">The evidence</a></strong> Every step of two trials and the counts of real changes, with their limits.</li>
  </ul>
</section>
`;

const files = { "scene.html": sceneFragment(), "change.html": changeFragment(), "start.html": startFragment(), "begin.html": beginFragment() };
const check = process.argv.includes("--check");
let drift = 0;
for (const [name, text] of Object.entries(files)) {
  const file = path.join(OUT, name);
  if (check) {
    if (!fs.existsSync(file) || fs.readFileSync(file, "utf8") !== text) { console.error(`landing_art: ${name} differs; run node scripts/landing_art.mjs`); drift = 1; }
  } else {
    fs.writeFileSync(file, text);
    console.log(`landing_art: wrote ${path.relative(ROOT, file)}`);
  }
}
process.exit(drift);
