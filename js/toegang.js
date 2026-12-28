// Which pages may a student open? One check for the whole site, used by both login modules (js/core.js and
// slimspel/js/core.js) and by the home page. Reason: hiding a card is not enough, because an old link from the
// browser history still opened a game that was switched off (found by a student, December 2026).
//
// Settings (Firestore settings/rekenen, field "open"; only the admin can write it, admin page tab İçerik):
//   "game:<module id>": false      this game is closed for all students
//   "only:<uid>": ["kitap", ...]   this student sees only these sections; empty or missing = everything

export const SECTIONS = { kitap: "Türkçe kitaplar", woorden: "Woordentest", temalar: "Temalar", talen: "Vreemde talen", rekenen: "Rekenen", natuur: "Natuur & techniek", slimspel: "Oyunlar" };

// Section of an address inside the site ("" = home, profile, word page: always open)
export function sectionOf(path, params = new URLSearchParams()) {
  if (path.startsWith("kids/kitaplar")) return "kitap";
  if (path.startsWith("kids/rekenen")) return params.get("vak") === "natuur" ? "natuur" : "rekenen";
  if (path.startsWith("woorden/")) return "woorden";
  if (path.startsWith("talen/")) return "talen";
  if (/^(slimspel|goster-kendini)\//.test(path)) return "slimspel";
  if (/^(temalar|voetbal|kids)\//.test(path)) return "temalar";
  return "";
}
export const onlyList = (open, uid) => (Array.isArray(open?.["only:" + uid]) ? open["only:" + uid] : []).filter(s => SECTIONS[s]);
const cut = (href, root) => { const u = new URL(href, root); return { path: u.href.slice(root.length).replace(/[?#].*$/, "").replace(/index\.html$/, ""), params: u.searchParams }; };

// Is this card (catalog module) inside the sections of this student?
export function cardAllowed(m, open, uid, root) {
  const only = onlyList(open, uid), { path, params } = cut(m.href, root);
  return !only.length || only.includes(sectionOf(path, params));
}

// May this student open this address?
export function pageAllowed({ href, root, open = {}, uid, groep, catalog }) {
  const { path, params } = cut(href, root), section = sectionOf(path, params);
  if (!section) return true;
  const only = onlyList(open, uid), nr = Number((groep || "").replace("groep", "")) || 0;
  if (only.length && !only.includes(section)) return false;
  // The word test may also be used for earlier years, not for later ones
  if (path === "woorden/") return !nr || !(Number(params.get("groep")) > nr);
  // Catalog entries of this page. A parameter that is missing in the address does not count against it; s = a tab in the page
  const here = (catalog?.modules || []).filter(m => {
    const h = cut(m.href, root);
    return h.path === path && [...h.params].every(([k, v]) => k === "s" || params.get(k) === v || !params.has(k));
  });
  if (section === "slimspel") {
    // One file can hold several games (kruiswoord: ?thema=school). Take the entry with exactly this theme, else the plain one
    const theme = params.get("thema"), exact = here.find(m => cut(m.href, root).params.get("thema") === theme) || here.find(m => !cut(m.href, root).params.has("thema"));
    if (!exact) return true;
    if (open["game:" + exact.id] === false) return false;
    return !exact.max_groep || (nr || 9) <= exact.max_groep;
  }
  const kids = here.filter(m => m.area === "kids");
  return !nr || !kids.length || kids.some(m => [].concat(m.group || []).includes(groep));
}

// Check now, and again when the admin changes something while the page is open. closed() is called when the page is not allowed.
// watch(cb, err) = listen to the settings document. If the settings or the catalog cannot be read, the page stays open.
export function guard({ root, uid, groep, watch, closed }) {
  const cat = fetch(root + "data/catalog.json").then(r => r.json()).catch(() => null);
  return new Promise(resolve => {
    const check = async open => {
      if (pageAllowed({ href: location.href, root, open, uid, groep, catalog: await cat })) resolve(true); else closed();
    };
    watch(snap => check(snap.data()?.open || {}), () => check({}));
    // Back button: the browser can show a stored copy of the page without running it again
    addEventListener("pageshow", e => { if (e.persisted) location.reload(); });
  });
}
