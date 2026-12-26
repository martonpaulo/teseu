// Rule 6.2: one table of cases says the input and the expected result. The web and the macOS tests read it.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { canExtend } from "../core/extend.js";

const table = JSON.parse(readFileSync(new URL("../../cases/can-extend.json", import.meta.url), "utf8"));

test("the table has cases", () => assert.ok(table.cases.length > 0));
for (const c of table.cases) {
  test(`can extend: ${c.name}`, () => {
    assert.equal(canExtend(c), c.expected, `${table.rule} Case: ${JSON.stringify(c)}`);
  });
}
