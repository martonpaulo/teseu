// The rule that every client needs (rule 6). The macOS client had it in a screen, as a disabled button.
// Now both clients test it against one table: examples/cases/can-extend.json.

export const MAX_EXTENSIONS = 2;

/** A loan can be extended at most twice, and never once it is late. */
export function canExtend({ extensions, daysLate }) {
  return extensions < MAX_EXTENSIONS && daysLate <= 0;
}
