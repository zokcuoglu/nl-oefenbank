// Days without school: school holidays (regio Midden: Leiden, Leiderdorp, all of Zuid-Holland) and public holidays.
// Used for the play hours (speeltijd.js): on these days the weekend hours count.
// Source: rijksoverheid.nl, "Overzicht schoolvakanties". Autumn, spring and the second May week can differ per school.
// Add the next school years here (first missing: herfstvakantie 2028).
export const VAKANTIES = [
  ["2026-12-19", "2027-01-03", "Kerstvakantie"],
  ["2027-02-20", "2027-02-28", "Voorjaarsvakantie"],
  ["2027-04-24", "2027-05-09", "Meivakantie"],   // two weeks (official: until 2 May, advice week until 9 May; Zana, 2026-12-24)
  ["2027-07-17", "2027-08-29", "Zomervakantie"],
  ["2027-10-16", "2027-10-24", "Herfstvakantie"],
  ["2027-12-25", "2028-01-09", "Kerstvakantie"],
  ["2028-02-26", "2028-03-05", "Voorjaarsvakantie"],
  ["2028-04-29", "2028-05-07", "Meivakantie"],
  ["2028-07-08", "2028-08-20", "Zomervakantie"]
];

// All dates are "YYYY-MM-DD" texts; counting goes through UTC so summer time cannot shift a day
export const addDays = (day, n) => new Date(Date.parse(day + "T00:00:00Z") + n * 864e5).toISOString().slice(0, 10);
export const weekday = day => new Date(day + "T00:00:00Z").getUTCDay();   // 0 = Sunday ... 6 = Saturday

// Easter Sunday (Gregorian calendar, Meeus/Jones/Butcher)
export function easter(y) {
  const a = y % 19, b = Math.floor(y / 100), c = y % 100, d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25),
    g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30, i = Math.floor(c / 4), k = c % 4,
    l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451), n = h + l - 7 * m + 114;
  return `${y}-${String(Math.floor(n / 31)).padStart(2, "0")}-${String(n % 31 + 1).padStart(2, "0")}`;
}
// Public holidays of one year; they are worked out, so this list never runs out
export function feestdagen(y) {
  const p = easter(y), king = weekday(`${y}-04-27`) === 0 ? `${y}-04-26` : `${y}-04-27`;   // on a Sunday it is the day before
  return { [`${y}-01-01`]: "Nieuwjaarsdag", [addDays(p, -2)]: "Goede Vrijdag", [p]: "Eerste Paasdag", [addDays(p, 1)]: "Tweede Paasdag",
    [king]: "Koningsdag", [`${y}-05-05`]: "Bevrijdingsdag", [addDays(p, 39)]: "Hemelvaartsdag", [addDays(p, 49)]: "Eerste Pinksterdag",
    [addDays(p, 50)]: "Tweede Pinksterdag", [`${y}-12-25`]: "Eerste Kerstdag", [`${y}-12-26`]: "Tweede Kerstdag" };
}
// Name of the holiday on this day, or "" on an ordinary day
export const vakantieOp = day => VAKANTIES.find(([a, b]) => day >= a && day <= b)?.[2] || feestdagen(Number(day.slice(0, 4)))[day] || "";
// No school: weekend, school holiday or public holiday
export const isVrij = day => [0, 6].includes(weekday(day)) || !!vakantieOp(day);
