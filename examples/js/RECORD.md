# Record of the JavaScript example

The web client of Lend. It has no packages: Node runs the tests, and the page runs in a browser.

## Public

The names that `core/index.js` exports. `surface.json` records them at the last release.

## Outside things

| Thing | Promised? | If it breaks | Checked |
| :--- | :--- | :--- | :--- |
| `Intl.DateTimeFormat` text | Not promised: the exact text comes from the runtime's ICU data | Silent: the page shows another text | `tests/probe.test.js`, on Node 26.15.1 with ICU 78.3 |

## Channels

Stable only. `forms/web/build.js` accepts `alpha` and `beta` for the day that people are in them.
