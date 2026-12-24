// "De woorden van vandaag": the same word list with meanings after every word puzzle (kruiswoord, paspuzzel,
// kriskras, woordzoeker), so a puzzle always ends with something to learn. Words that were not found come first.
// Meanings (Dutch) come from our own lists: the kruiswoord clues, the Taalpuzzel, the word pool (data/woorden.json) and uitleg.json for the rest.
import { esc } from "./core.js";

let meanings = null;
const get = f => fetch(new URL(f, import.meta.url)).then(r => r.json()).catch(() => null);
function loadMeanings() {
  return meanings ??= Promise.all([get("../kruiswoord/woorden.json"), get("../../data/taalpuzzel.json"), get("../../data/woorden.json"), get("./uitleg.json")]).then(([kw, tp, pool, extra]) => {
    const m = new Map();
    const add = (w, c, v) => { if (c && !m.has(w)) m.set(w, { c, v: v || "" }); };
    for (const x of Object.values(tp?.groepen || {}).flat()) add(x.w, x.c, x.v);
    for (const x of kw?.words || []) add(x.w, x.c);
    for (const x of pool?.woorden || []) if (x.definitie) {
      const d = x.definitie.trim();
      add(x.nl.trim().replace(/^(de\/het|de|het|een)\s+/i, "").toUpperCase(), d[0].toUpperCase() + d.slice(1) + (/[.?!]$/.test(d) ? "" : "."), x.voorbeeld);
    }
    for (const [w, c] of Object.entries(extra?.woorden || {})) add(w, c);
    return m;
  });
}
// words = the words of the puzzle, missed = true/false per word, own(w) = { c, v } when the puzzle has its own clue
export function reviewRows(words, missed, lookup) {
  return `<ul class="review">${words.map((w, k) => [w, !!missed?.[k]]).sort((a, b) => b[1] - a[1]).map(([w, m]) => {
    const x = lookup(w) || {};
    return `<li class="${m ? "miss" : ""}"><b>${m ? "✗" : "✓"} ${esc(w.toLowerCase())}</b><span>${esc(x.c || "")}${x.v ? `<i class="zin">${esc(x.v)}</i>` : ""}</span></li>`;
  }).join("")}</ul>`;
}
export async function drawReview(el, words, missed, title = "") {
  el.innerHTML = "";
  if (!words?.length) return;
  const m = await loadMeanings();
  el.innerHTML = (title ? `<h3 class="reviewh">${esc(title)}</h3>` : "") + reviewRows(words, missed, w => m.get(w));
}
// "Stop en laat de antwoorden zien": the first click asks, the second one ends the puzzle
export function giveUpButton(btn, onSure) {
  const text = btn.textContent;
  btn.onclick = () => {
    if (btn.dataset.sure) { delete btn.dataset.sure; btn.textContent = text; return onSure(); }
    btn.dataset.sure = "1"; btn.textContent = "Zeker weten? Klik nog een keer";
    setTimeout(() => { delete btn.dataset.sure; btn.textContent = text; }, 4000);
  };
}
// Attempt that was solved completely (only those count for the record)
export const complete = h => !(h.missed || []).some(Boolean);
