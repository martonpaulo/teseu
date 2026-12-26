// Rule 15: nobody promises the exact text that Intl prints. This probe runs when the runtime changes.
// The record says which version was checked: examples/js/RECORD.md.
import { test } from "node:test";
import assert from "node:assert/strict";
import { formatDay } from "../edges/dates.js";

test(`probe: Intl day format (ICU ${process.versions.icu}, Node ${process.versions.node})`, () => {
  assert.equal(formatDay("2026-03-09", "en-US"), "March 9");
  assert.equal(formatDay("2026-03-09", "pt-BR"), "9 de março");
});
