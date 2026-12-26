// A version number says what it promises (rule 12). This check compares the public names of the core
// with the names recorded at the last release, and says which number the change must raise.
//   node tool/surface-check.js
// Exit 0: the version says what changed. 1: it does not. 2: nothing to judge.
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

/** A pure decision: the recorded surface, the names now and the version now. */
export function judge(recorded, names, version) {
  const [oldMajor, oldMinor] = recorded.version.split(".").map(Number);
  const [major, minor] = version.split(".").map(Number);
  const removed = recorded.names.filter((n) => !names.includes(n));
  const added = names.filter((n) => !recorded.names.includes(n));
  const problems = [];
  if (removed.length && major === oldMajor && oldMajor >= 1) {
    problems.push(`removed ${removed.join(", ")}: raise the first number`);
  }
  if (added.length && major === oldMajor && minor === oldMinor) {
    problems.push(`added ${added.join(", ")}: raise the second number`);
  }
  return { judged: recorded.names.length + added.length, problems };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const root = join(dirname(fileURLToPath(import.meta.url)), "..");
  const recorded = JSON.parse(readFileSync(join(root, "surface.json"), "utf8"));
  const { version } = JSON.parse(readFileSync(join(root, "package.json"), "utf8"));
  const names = Object.keys(await import(pathToFileURL(join(root, "core", "index.js")))).sort();
  const { judged, problems } = judge(recorded, names, version);
  for (const p of problems) console.log(p);
  console.log(`surface-check: judged ${judged} public names, ${problems.length} problems`);
  process.exit(judged === 0 ? 2 : problems.length ? 1 : 0);
}
