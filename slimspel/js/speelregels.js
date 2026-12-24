// Rules of the play time, shared by the clock (speeltijd.js), the admin page and the profile page (parents).
import { isVrij } from "./vakanties.js";

export const LIMIT_S = 15 * 60;   // minutes of playing per day, in seconds
const HOURS = { school: [13 * 60, 19 * 60 + 30], free: [9 * 60, 19 * 60 + 30] };   // minutes after midnight
export const hoursOf = day => isVrij(day) ? HOURS.free : HOURS.school;
export const hhmm = m => `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;

// Exceptions for ONE day and ONE child, set by the admin or the child's parent:
//   early = may start before the opening time, late = may go on after the closing time.
// They are kept in the day document users/{uid}/speeltijd/{YYYY-MM-DD}. At midnight a new day document starts,
// so an exception can never stay on by accident.
// Where: in the last digit of extra_s (extra time in seconds, always whole tens of minutes): +1 = early, +2 = late.
// Reason: the published firestore.rules let a parent write only extra_s; a separate field would need new rules first.
export const EARLY = 1, LATE = 2;
const flags = extra => (extra || 0) % 10;
export const extraTime = extra => (extra || 0) - flags(extra);
export const isEarly = extra => !!(flags(extra) & EARLY), isLate = extra => !!(flags(extra) & LATE);
export const toggled = (extra, bit) => extraTime(extra) + (flags(extra) ^ bit);
// Opening and closing time of this day for this child
export function windowOf(day, extra) {
  const [from, to] = hoursOf(day);
  return [isEarly(extra) ? 0 : from, isLate(extra) ? 24 * 60 : to];
}
// Two buttons and a line with today's hours, for the admin page and the profile page. Clicks: see togglePlay()
export function playButtons(uid, day, extra) {
  const [from, to] = hoursOf(day), e = isEarly(extra), l = isLate(extra);
  const [open, close] = windowOf(day, extra), text = `bugün açık: ${hhmm(open)}–${hhmm(close)}`;
  const b = (bit, on, label) => `<button type="button" class="btn${on ? " primary" : ""}" data-playbit="${bit}" data-kid-uid="${uid}" aria-pressed="${on}">${on ? "✓ " : ""}${label}</button>`;
  return `<span class="playbtns" style="display:inline-flex;flex-wrap:wrap;gap:8px;align-items:center">${b(EARLY, e, `Erken aç (${hhmm(from)} öncesi)`)}${b(LATE, l, `Geç bırak (${hhmm(to)} sonrası)`)}
    <span class="muted">${text}</span></span>`;
}
