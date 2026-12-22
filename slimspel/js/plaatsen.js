// Shared check for the "put the words in the grid" puzzles (kriskras, paspuzzel). No screen code, so it can be tested alone.
//
// Why: a word from the list can fit in the wrong slot (KAAS and KOUD both fit in "K _ _ _"). Such a word used to
// turn green and lock, and then the last word fitted nowhere. Now a word only counts as right
// when all the other words can still be placed too.

/**
 * Fill the whole grid with every list word used once, keeping the letters in `fixed` (Map cell -> letter).
 * Returns the full grid, or null when that is impossible. Our own solution is preferred when it still fits.
 */
export function complete(P, fixed) {
  if ([...fixed].every(([i, ch]) => P.solution[i] === ch)) return P.solution;
  const grid = P.solution.map((ch, i) => fixed.get(i) || "");
  const slots = P.words.map(x => x.cells), left = P.words.map(x => x.w);
  const open = new Set(slots.keys());
  const fits = (w, cells) => w.length === cells.length && cells.every((i, n) => !grid[i] || grid[i] === w[n]);

  function search() {
    if (!open.size) return true;
    // Take the slot with the fewest possible words first: dead ends show up quickly
    let slot = -1, options = null;
    for (const k of open) {
      const o = left.filter(w => fits(w, slots[k]));
      if (!options || o.length < options.length) { slot = k; options = o; }
      if (!o.length) return false;
    }
    open.delete(slot);
    for (const w of options) {
      const before = slots[slot].map(i => grid[i]);
      slots[slot].forEach((i, n) => grid[i] = w[n]);
      left.splice(left.indexOf(w), 1);
      if (search()) return true;
      left.push(w);
      slots[slot].forEach((i, n) => grid[i] = before[n]);
    }
    open.add(slot);
    return false;
  }
  return search() ? grid : null;
}

/**
 * Judge the letters on the board.
 * sure = cells that are certainly right (given and hint letters), prevOk = slots that were already green (they stay first).
 * Returns { ok: slots that are right, misplaced: slots with a list word in the wrong place, target: full grid to take hints from }
 */
export function judge(P, grid, sure, prevOk = []) {
  const list = new Set(P.words.map(x => x.w));
  let fixed = new Map([...sure].map(i => [i, grid[i]]));
  // Paspuzzel: the numbered squares must spell the solution word
  (P.solCells || []).forEach(i => fixed.set(i, P.solution[i]));
  let target = complete(P, fixed) || P.solution;
  const ok = new Set(), misplaced = new Set();
  for (const k of new Set([...prevOk, ...P.words.keys()])) {
    const cells = P.words[k].cells;
    if (!list.has(cells.map(i => grid[i] || "").join(""))) continue;
    const clash = cells.some(i => fixed.has(i) && fixed.get(i) !== grid[i]);
    const next = new Map(fixed);
    cells.forEach(i => next.set(i, grid[i]));
    const full = clash ? null : complete(P, next);
    if (full) { ok.add(k); fixed = next; target = full; }
    else misplaced.add(k);
  }
  return { ok, misplaced, target };
}
