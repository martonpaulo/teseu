// Rule 12: the number says what an update does to the public names.
import { test } from "node:test";
import assert from "node:assert/strict";
import { judge } from "../tool/surface-check.js";

const recorded = { version: "1.2.0", names: ["canExtend", "dueState"] };

test("a fix with the same names needs only the third number", () => {
  assert.deepEqual(judge(recorded, ["canExtend", "dueState"], "1.2.1").problems, []);
});
test("an added name raises the second number", () => {
  assert.match(judge(recorded, ["canExtend", "dueState", "share"], "1.2.1").problems[0], /second number/);
  assert.deepEqual(judge(recorded, ["canExtend", "dueState", "share"], "1.3.0").problems, []);
});
test("a removed name raises the first number", () => {
  assert.match(judge(recorded, ["canExtend"], "1.3.0").problems[0], /first number/);
  assert.deepEqual(judge(recorded, ["canExtend"], "2.0.0").problems, []);
});
test("below 1.0.0 anything may change", () => {
  assert.deepEqual(judge({ version: "0.4.0", names: ["a", "b"] }, ["a"], "0.4.1").problems, []);
});
