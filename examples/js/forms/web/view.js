// The screen shows and sends. It holds no rule: it asks the core, and it draws the answer.
import { canExtend, dueState } from "../../core/index.js";

const words = {
  en: { late: (n) => `${n} days late`, today: () => "due today", soon: (n, day) => `due ${day}`, extend: "Extend" },
  pt: { late: (n) => `${n} dias de atraso`, today: () => "vence hoje", soon: (n, day) => `vence em ${day}`, extend: "Prorrogar" },
};

/** One row of the list, as plain data. The form's joining file turns it into a page. */
export function row(loan, { today, language, formatDay, features }) {
  const w = words[language.slice(0, 2)] ?? words.en;
  const state = dueState(loan.due, today);
  return {
    title: loan.item,
    status: w[state.kind](state.days, formatDay(loan.due, language)),
    extend: canExtend({ extensions: loan.extensions, daysLate: state.kind === "late" ? state.days : 0 }) ? w.extend : null,
    share: features.shareList ? "share" : null,
  };
}
