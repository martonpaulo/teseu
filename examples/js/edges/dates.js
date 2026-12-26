// The one file that names the runtime's date formatting (Intl). Its exact output is not promised
// by any standard, so tests/probe.test.js checks it when the runtime changes (rule 15).

export function formatDay(isoDay, language) {
  return new Intl.DateTimeFormat(language, { day: "numeric", month: "long", timeZone: "UTC" }).format(
    new Date(`${isoDay}T00:00:00Z`),
  );
}
