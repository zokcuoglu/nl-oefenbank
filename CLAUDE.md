# Rules for working in this repo

## Sitede yeni (`data/weekbrief.json` → `nieuw`)

`nieuw` is the site's change log for users. The Thursday mail ("Haftanın Hollandacası") shows the
lines added since the previous mail under "Sitede yeni", and Zana uses the list as the reference for
what changed each week.

**When:** every change that a user can see or use adds one line, in the same commit / PR as the change.
Before finishing a session, compare `git log` since the newest `datum` with the list and add what is missing.

**Add a line for:** a new section, page, lesson, text, game or mail; a new feature in an existing page;
a clearly noticeable improvement (e.g. the crossword on phones).

**No line for:** build scripts, refactors, data checks, waiting-list counters, admin-only screens,
small fixes nobody notices, and single news items / word study words (those have their own mails).

**Format:** `{ "datum": "YYYY-MM-DD", "tekst": "...", "href": "..." }`, one entry per line, sorted by date.
- `datum`: the day users can see it (Amsterdam time). Content released later (word study, idioms with a
  future date) gets its line on its release date, not earlier.
- `tekst`: Turkish, one or two short sentences: what is new and what you can do with it.
- `href`: relative link to the exact page (empty only if there is no page).
- `"eerst": true` (optional): the line must be in the next Thursday mail; it goes before the queue (each mail shows 3 lines).
- Several commits about one feature → one line. Do not change lines of weeks that were already mailed,
  except typos.

## Content for children

Zana's rule: everything children can see (questions, wrong options, facts, cards, live game) must be suitable for primary school.
- No violence, horror, sex, drugs, alcohol, gambling, insults, or jokes about weight or looks. This also counts for wrong options.
- Sad book events (accident, loss) only as far as the book tells them, without details, and with a note for the parent.
- Families differ: ask "who takes care of the young?" and not "why is there no father?".
- No names of real children in the repo or on the site (both are public).

## Yapılacaklar (`docs/yapilacaklar.md`)

The single list of open work, with an importance label (Yüksek / Orta / Düşük). When a session leaves something
open (a decision Zana still has to make, a step she must do in Firebase or GitHub, work postponed), add a row.
When an item is done, move it to "Bitenler" with the date and PR. Update "Son güncelleme".

## Pull requests

Zana wants every PR merged automatically: open the PR, then merge it right away (squash) without asking.
