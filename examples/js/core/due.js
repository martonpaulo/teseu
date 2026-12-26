// The time comes in as a value (rule 11). The core names no clock and no language.

const DAY = 24 * 60 * 60 * 1000;

/** Where a loan stands on a given day. Dates are "YYYY-MM-DD" strings. */
export function dueState(due, today) {
  const days = Math.round((Date.parse(due) - Date.parse(today)) / DAY);
  if (days < 0) return { kind: "late", days: -days };
  if (days === 0) return { kind: "today", days: 0 };
  return { kind: "soon", days };
}
