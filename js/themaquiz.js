// Theme quiz: the multiple-choice test of a theme page (levels, timer, result with the word explained).
// Used by voetbal/ ; other theme pages can use it the same way.
//
//   const quiz = mountQuiz(rootElement, {
//     title: "Voetbal",                 shown in the saved attempt title
//     tests: [...],                     from the theme's data file (see below)
//     words: [pool words],              words the quiz may use (children: already without "vo" words)
//     attempts: [...],                  saved attempts of this module, to show the best result per level
//     count: 15,                        questions per round
//     wordLink: w => "../kelime/?w=…",  link to the word page
//     onSave: attempt => Promise,       saves one finished attempt
//     onQuit: () => …                   "back" button of the menu
//   });  quiz.stop() ends the timer (call it when the page leaves the quiz)
//
// A test is { id, name, level 1-3, desc, type, items }.
//   type "def": the word is shown, pick its Dutch definition. No items needed: made from `words` (definitie).
//   type "zin": items = [sentence with ___, right answer, wrong 1, wrong 2, word id, optional tip in Turkish]
// Every saved answer carries the word id, so the word status of the site counts it too.
import { esc } from "./core.js";

const CSS = `
.tq .tq-top{display:flex;justify-content:space-between;align-items:center;gap:10px;margin:6px 0 10px}
.tq .tq-back{background:none;border:none;color:var(--muted);text-decoration:underline;padding:8px 0;font:inherit;cursor:pointer}
.tq h2{font-family:var(--f-display);font-size:26px;margin:0}
.tq .tq-sub{color:var(--muted);margin:4px 0 14px}
.tq .tq-count{display:flex;gap:8px;align-items:center;margin:0 0 14px}
.tq .tq-seg{display:inline-flex;border:2px solid var(--line);border-radius:12px;overflow:hidden}
.tq .tq-seg button{background:var(--card);border:none;padding:8px 14px;font:inherit;min-height:40px;cursor:pointer}
.tq .tq-seg button[aria-pressed="true"]{background:var(--grass);color:#fff;font-weight:700}
.tq .tq-tests{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:12px}
.tq .tq-card{background:var(--card);border:2px solid var(--line);border-radius:14px;padding:14px 16px;text-align:left;display:flex;flex-direction:column;gap:4px;font:inherit;color:inherit;cursor:pointer}
.tq .tq-card:hover{border-color:var(--grass)}
.tq .tq-card h3{font-family:var(--f-display);font-size:21px;margin:0}
.tq .tq-card p{margin:0;color:var(--muted);font-size:15px}
.tq .tq-dots i{display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--line);margin-right:4px}
.tq .tq-dots i.on{background:var(--flag)}
.tq .tq-best{font-size:14px;color:var(--muted);font-variant-numeric:tabular-nums}
.tq .tq-bar{height:8px;border-radius:99px;background:var(--line);overflow:hidden;margin:6px 0 16px}
.tq .tq-bar i{display:block;height:100%;background:var(--grass);width:0;transition:width .2s}
.tq .tq-ask{color:var(--muted);margin:0}
.tq .tq-big{font-family:var(--f-display);font-size:30px;margin:4px 0 12px}
.tq .tq-sentence{font-size:21px;margin:6px 0 14px}
.tq .tq-blank{display:inline-block;min-width:90px;border-bottom:3px solid var(--flag);text-align:center;font-weight:700}
.tq .tq-blank.ok{color:var(--good);border-color:var(--good)}.tq .tq-blank.no{color:var(--bad);border-color:var(--bad)}
.tq .tq-opts{display:grid;gap:10px}
.tq .tq-opt{display:flex;gap:10px;align-items:center;text-align:left;background:var(--card);border:2px solid var(--line);border-radius:12px;padding:12px 14px;font:inherit;color:inherit;min-height:50px;cursor:pointer}
.tq .tq-opt .k{font-size:13px;border:1px solid var(--line);border-radius:6px;padding:0 7px;color:var(--muted)}
.tq .tq-opt:disabled{cursor:default}
.tq .tq-opt.ok{border-color:var(--good);background:var(--good-bg)}.tq .tq-opt.no{border-color:var(--bad);background:var(--bad-bg)}
.tq .tq-fb{min-height:28px;margin:12px 0 4px;font-weight:700}.tq .tq-fb.ok{color:var(--good)}.tq .tq-fb.no{color:var(--bad)}
.tq .tq-btn{background:var(--flag);color:#fff;border:none;border-radius:12px;padding:11px 20px;font-family:var(--f-display);font-weight:600;font-size:18px;min-height:46px;cursor:pointer}
.tq .tq-btn.ghost{background:transparent;color:var(--ink);border:2px solid var(--line)}
.tq .tq-stats{display:flex;gap:12px;flex-wrap:wrap;margin:14px 0}
.tq .tq-stat{background:var(--card);border:2px solid var(--line);border-radius:14px;padding:12px 16px;flex:1 1 120px}
.tq .tq-stat b{display:block;font-family:var(--f-display);font-size:26px}.tq .tq-stat span{color:var(--muted);font-size:14px}
.tq .tq-grid{display:grid;gap:10px;margin-top:10px}
.tq .tq-rbox{background:var(--card);border:2px solid var(--line);border-radius:12px;padding:12px 14px}
.tq .tq-rbox.no{border-color:var(--bad)}
.tq .tq-rbox p{margin:4px 0 0;font-size:15px}
.tq .tq-rtop{display:flex;justify-content:space-between;gap:8px;align-items:baseline}
.tq .tq-rtop a{font-family:var(--f-display);font-weight:600;font-size:19px;color:var(--grass);text-decoration:none}
.tq .tq-tag{font-size:12px;border-radius:99px;padding:1px 9px;border:1px solid var(--line)}
.tq .tq-tag.ok{color:var(--good);border-color:var(--good)}.tq .tq-tag.no{color:var(--bad);border-color:var(--bad)}
.tq .tq-tip{background:var(--good-bg);border-radius:8px;padding:6px 10px}
.tq .tq-actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.tq .tq-err{color:var(--bad);font-size:14px}
`;

const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const fmt = ms => { const s = Math.round(ms / 1000); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
const label = w => w.nl.replace(/\s*\(.*?\)\s*/g, "");   // "bewust maken (van)" -> "bewust maken"

// Questions of a test: only words the user may see (children never get "vo" words). A level with fewer than
// 5 questions is not offered.
export function itemsOf(test, words) {
  const byId = Object.fromEntries(words.map(w => [w.id, w]));
  if (test.type === "def") {
    const defWords = words.filter(w => w.definitie);
    return defWords.map(w => {
      const others = shuffle(defWords.filter(x => x.id !== w.id)).slice(0, 2).map(x => x.definitie);
      return { kind: "def", word: label(w), a: w.definitie, opts: [w.definitie, ...others], id: w.id, tip: "" };
    });
  }
  return (test.items || []).filter(r => byId[r[4]]).map(r => ({ kind: "zin", s: r[0], a: r[1], opts: [r[1], r[2], r[3]], id: r[4], tip: r[5] || "" }));
}
export const quizAvailable = (tests, words) => tests.some(t => itemsOf(t, words).length >= 5);

export function mountQuiz(root, cfg) {
  if (!document.getElementById("tq-css")) {
    const st = document.createElement("style"); st.id = "tq-css"; st.textContent = CSS; document.head.appendChild(st);
  }
  const W = Object.fromEntries(cfg.words.map(w => [w.id, w]));
  let count = cfg.count || 15, attempts = cfg.attempts || [], S = null, tick = null;
  const buildItems = test => itemsOf(test, cfg.words);
  const usable = tests => tests.filter(t => buildItems(t).length >= 5);

  root.classList.add("tq");

  function menu() {
    clearInterval(tick); S = null;
    const tests = usable(cfg.tests);
    root.innerHTML = `<div class="tq-top"><button class="tq-back" id="tqBack">← Bölümler</button></div>
      <h2>Toets</h2><p class="tq-sub">Üç seviye: önce kelimenin anlamı, sonra cümlede doğru kelime. Sonuçlar kaydedilir.</p>
      <div class="tq-count"><span>Soru sayısı:</span><div class="tq-seg"><button id="tq15" aria-pressed="${count === 15}">15</button><button id="tq30" aria-pressed="${count === 30}">30</button></div></div>
      <div class="tq-tests">${tests.map(t => {
        const best = attempts.filter(a => a.test === "toets-" + t.id && a.kind === "full").sort((a, b) => b.score / b.total - a.score / a.total || a.duration_ms - b.duration_ms)[0];
        return `<button class="tq-card" data-id="${t.id}"><span class="tq-dots">${[1, 2, 3].map(n => `<i class="${n <= t.level ? "on" : ""}"></i>`).join("")}</span>
          <h3>${esc(t.name)}</h3><p>${esc(t.desc)}</p><span class="tq-best">${best ? `Beste: ${best.score}/${best.total} in ${fmt(best.duration_ms)}` : "Nog niet gedaan"}</span></button>`;
      }).join("")}</div>`;
    root.querySelector("#tqBack").onclick = () => cfg.onQuit();
    const setCount = n => { count = n; root.querySelector("#tq15").setAttribute("aria-pressed", n === 15); root.querySelector("#tq30").setAttribute("aria-pressed", n === 30); };
    root.querySelector("#tq15").onclick = () => setCount(15); root.querySelector("#tq30").onclick = () => setCount(30);
    root.querySelectorAll(".tq-card").forEach(b => b.onclick = () => {
      const t = cfg.tests.find(x => x.id === b.dataset.id); start(t, shuffle(buildItems(t)).slice(0, count), true);
    });
  }

  function start(test, items, full) {
    S = { test, full, items: shuffle(items), idx: 0, log: [], t0: Date.now() };
    root.innerHTML = `<div class="tq-top"><button class="tq-back" id="tqQuit">← Stop</button><span id="tqTime">⏱ 0:00</span><span id="tqCount"></span></div>
      <div class="tq-bar"><i id="tqProg"></i></div><div id="tqBody"></div><div class="tq-opts" id="tqOpts"></div>
      <div class="tq-fb" id="tqFb" aria-live="polite"></div><button class="tq-btn" id="tqNext" hidden></button>`;
    root.querySelector("#tqQuit").onclick = menu;
    root.querySelector("#tqNext").onclick = next;
    clearInterval(tick);
    tick = setInterval(() => { const e = root.querySelector("#tqTime"); if (e) e.textContent = "⏱ " + fmt(Date.now() - S.t0); }, 500);
    question();
  }

  function question() {
    const q = S.items[S.idx], $ = s => root.querySelector(s);
    $("#tqCount").textContent = (S.idx + 1) + " / " + S.items.length;
    $("#tqProg").style.width = (S.idx / S.items.length * 100) + "%";
    if (q.kind === "def") $("#tqBody").innerHTML = `<p class="tq-ask">Wat betekent:</p><p class="tq-big" lang="nl">${esc(q.word)}</p>`;
    else { const [pre, post] = q.s.split("___"); $("#tqBody").innerHTML = `<p class="tq-sentence" lang="nl">${esc(pre)}<span class="tq-blank" id="tqBlank">&nbsp;</span>${esc(post)}</p>`; }
    q.shown = shuffle(q.opts);
    $("#tqOpts").innerHTML = q.shown.map((o, i) => `<button class="tq-opt" data-i="${i}" lang="nl"><span class="k">${i + 1}</span>${esc(o)}</button>`).join("");
    root.querySelectorAll(".tq-opt").forEach(b => b.onclick = () => pick(+b.dataset.i));
    $("#tqFb").textContent = ""; $("#tqFb").className = "tq-fb"; $("#tqNext").hidden = true;
  }

  function pick(i) {
    if (!S || S.log[S.idx]) return;
    const q = S.items[S.idx], choice = q.shown[i], ok = choice === q.a;
    S.log[S.idx] = { q, choice, ok };
    root.querySelectorAll(".tq-opt").forEach(b => { b.disabled = true; const o = q.shown[+b.dataset.i];
      if (o === q.a) b.classList.add("ok"); else if (o === choice) b.classList.add("no"); });
    const bl = root.querySelector("#tqBlank"); if (bl) { bl.textContent = q.a; bl.classList.add(ok ? "ok" : "no"); }
    const fb = root.querySelector("#tqFb"); fb.textContent = ok ? "Goed zo! ✓" : "Helaas, kijk naar het groene antwoord."; fb.className = "tq-fb " + (ok ? "ok" : "no");
    const nb = root.querySelector("#tqNext"); nb.textContent = S.idx === S.items.length - 1 ? "Klaar! Bekijk uitslag" : "Volgende →"; nb.hidden = false; nb.focus();
  }
  function next() { if (!S || !S.log[S.idx]) return; if (S.idx < S.items.length - 1) { S.idx++; question(); } else finish(); }

  const keys = e => {
    if (!S || !root.isConnected || root.hidden) return;
    if (["1", "2", "3"].includes(e.key) && !S.log[S.idx]) pick(+e.key - 1);
    if (e.key === "Enter" && S.log[S.idx] && document.activeElement !== root.querySelector("#tqNext")) next();
  };
  document.addEventListener("keydown", keys);

  function finish() {
    clearInterval(tick);
    const ms = Date.now() - S.t0, score = S.log.filter(l => l.ok).length, total = S.log.length, now = new Date();
    const attempt = { kind: S.full ? "full" : "retry", test: "toets-" + S.test.id, title: `${cfg.title} · Toets · ${S.test.name}`,
      started_at: new Date(now - ms).toISOString(), finished_at: now.toISOString(), duration_s: Math.round(ms / 1000), duration_ms: ms,
      score, total, answers: S.log.map((l, i) => ({ qid: `${S.test.id}-${i}`, w: l.q.id, chosen: l.choice, correct: l.ok })) };
    attempts.unshift(attempt);
    Promise.resolve(cfg.onSave(attempt)).catch(e => { const el = root.querySelector("#tqRes"); if (el) el.insertAdjacentHTML("afterbegin", `<p class="tq-err">Sonuç kaydedilemedi (${esc(e.code || "hata")}).</p>`); });
    root.innerHTML = `<div id="tqRes"><h2>${esc(S.test.name)}${S.full ? "" : " · tekrar"}${score === total ? " · Alles goed!" : ""}</h2>
      <div class="tq-stats"><div class="tq-stat"><b>${score}/${total}</b><span>Doğru</span></div><div class="tq-stat"><b>${fmt(ms)}</b><span>Süre</span></div>
      <div class="tq-stat"><b>${(ms / total / 1000).toFixed(1)} sn</b><span>Soru başına</span></div></div>
      <div class="tq-seg"><button id="tqAll" aria-pressed="true">Hepsi</button><button id="tqWrong" aria-pressed="false">Yanlışlar</button></div>
      <div class="tq-grid" id="tqGrid"></div>
      <div class="tq-actions">${score === total ? "" : `<button class="tq-btn" id="tqRetry">Yanlışları tekrar et</button>`}<button class="tq-btn ghost" id="tqAgain">Yeni tur</button><button class="tq-btn ghost" id="tqMenu">Toets menüsü</button></div></div>`;
    const log = S.log, test = S.test;
    const draw = f => {
      root.querySelector("#tqAll").setAttribute("aria-pressed", f === "all"); root.querySelector("#tqWrong").setAttribute("aria-pressed", f === "wrong");
      const rows = log.filter(l => f === "all" || !l.ok);
      root.querySelector("#tqGrid").innerHTML = rows.length ? rows.map(l => {
        const w = W[l.q.id];
        const line = l.q.kind === "def" ? `<p lang="nl"><u>${esc(l.q.word)}</u> = ${esc(w.definitie)}</p>`
          : (([pre, post]) => `<p lang="nl">${esc(pre)}<u>${esc(l.q.a)}</u>${esc(post)}</p>`)(l.q.s.split("___"));
        return `<article class="tq-rbox ${l.ok ? "" : "no"}"><div class="tq-rtop"><a lang="nl" href="${cfg.wordLink(w)}">${esc(label(w))}</a><span class="tq-tag ${l.ok ? "ok" : "no"}">${l.ok ? "Doğru" : "Yanlış"}</span></div>
          ${line}${l.ok ? "" : `<p>Seçilen: ${esc(l.choice)}</p>`}<p><strong>Anlamı:</strong> ${esc(w.tr)}</p>
          ${w.voorbeeld ? `<p lang="nl">${esc(w.voorbeeld)}<br><em lang="tr">${esc(w.voorbeeld_tr || "")}</em></p>` : ""}
          ${l.q.tip ? `<p class="tq-tip">💡 ${esc(l.q.tip)}</p>` : ""}</article>`;
      }).join("") : `<p>Hiç yanlış yok. Harika!</p>`;
    };
    root.querySelector("#tqAll").onclick = () => draw("all"); root.querySelector("#tqWrong").onclick = () => draw("wrong");
    const r = root.querySelector("#tqRetry"); if (r) r.onclick = () => start(test, log.filter(l => !l.ok).map(l => l.q), false);
    root.querySelector("#tqAgain").onclick = () => start(test, shuffle(buildItems(test)).slice(0, count), true);
    root.querySelector("#tqMenu").onclick = menu;
    draw("all"); scrollTo(0, 0);
  }

  menu();
  return { stop() { clearInterval(tick); document.removeEventListener("keydown", keys); S = null; } };
}
