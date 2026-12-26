import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { row } from "../forms/web/view.js";
import { features } from "../forms/web/build.js";

const formatDay = (day, language) => `${day}/${language}`;

// Rule 11: the time and the language are values, so one test covers two languages on a fixed day.
test("the screen draws the core's answer in the person's language", () => {
  const loan = { item: "Drill", due: "2026-03-09", extensions: 0 };
  const values = { today: "2026-03-02", formatDay, features: { shareList: false } };
  assert.deepEqual(row(loan, { ...values, language: "en-US" }), {
    title: "Drill", status: "due 2026-03-09/en-US", extend: "Extend", share: null,
  });
  assert.equal(row(loan, { ...values, language: "pt-BR" }).status, "vence em 2026-03-09/pt-BR");
  const late = row(loan, { ...values, today: "2026-03-11", language: "en" });
  assert.equal(late.status, "2 days late");
  assert.equal(late.extend, null, "a late loan cannot be extended");
});

// Rule 13: a part that is not ready is off by default in stable. The core never asks for the channel.
test("the channel is chosen in the packaging, not in the core", () => {
  const list = { shareList: { ready: false }, history: { ready: true } };
  assert.deepEqual(features("stable", list), { shareList: false, history: true });
  assert.deepEqual(features("beta", list), { shareList: true, history: true });
  assert.throws(() => features("nightly", list), /unknown channel/);
  const core = new URL("../core/", import.meta.url);
  for (const name of readdirSync(core)) {
    assert.doesNotMatch(readFileSync(new URL(name, core), "utf8"), /\b(alpha|beta|stable|channel)\b/i, name);
  }
});
