// The channel is chosen here, in the packaging of the form (rule 13). No rule of the core asks «is this beta?».
//   node forms/web/build.js --channel stable
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
export const CHANNELS = ["alpha", "beta", "stable"];

/** A part that is not ready is off in stable, and on in alpha and beta. */
export function features(channel, list) {
  if (!CHANNELS.includes(channel)) throw new Error(`unknown channel: ${channel}`);
  return Object.fromEntries(Object.entries(list).map(([name, f]) => [name, f.ready || channel !== "stable"]));
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const at = process.argv.indexOf("--channel");
  const channel = at > 0 ? process.argv[at + 1] : "stable";
  const list = JSON.parse(readFileSync(join(here, "features.json"), "utf8"));
  mkdirSync(join(here, "dist"), { recursive: true });
  const config = { channel, features: features(channel, list) };
  writeFileSync(join(here, "dist", "config.json"), JSON.stringify(config, null, 2) + "\n");
  console.log(`built ${channel}: ${JSON.stringify(config.features)}`);
}
