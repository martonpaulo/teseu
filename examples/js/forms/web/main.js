// The one file of the web form that joins the parts (rule 4): it picks the adapter and hands values to the screen.
import { formatDay } from "../../edges/dates.js";
import { row } from "./view.js";

const config = await (await fetch("./dist/config.json")).json();
const loans = [
  { item: "Drill", due: "2027-01-09", extensions: 0 },
  { item: "Tent", due: "2026-12-01", extensions: 1 },
];
const today = new Date().toISOString().slice(0, 10);
const list = document.querySelector("#loans");
for (const loan of loans) {
  const r = row(loan, { today, language: navigator.language, formatDay, features: config.features });
  const li = document.createElement("li");
  li.textContent = `${r.title}: ${r.status}`;
  if (r.extend) {
    const button = document.createElement("button");
    button.textContent = r.extend;
    li.append(" ", button);
  }
  list.append(li);
}
