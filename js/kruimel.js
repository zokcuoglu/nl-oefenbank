// Breadcrumb at the top of every page: Ana sayfa › section › (parent page) › this page.
// Why one file: every page used to have its own "← ..." links, and some levels could not be reached.
// The site tree lives here. Both login modules (js/core.js and slimspel/js/core.js) call drawCrumbs() after the login,
// so a new page only needs a line in PAGES. scripts/content/check_baglantilar.py stops the build when a page is missing.
const ROOT = new URL("../", import.meta.url).href;

// Home page tabs (index.html): only for adults, children have a home page without tabs
const TABS = { calisma: ["Hollandaca", "#hollandaca"], nt2: ["NT2 sınavı", "#nt2"], oyunlar: ["Uitdaging van de dag", "#oyunlar"], okul: ["Okul ve Slimspel", "#okul"] };

// path from the site root: [label, parent]. Parent = a tab above, or the path of another page.
// "path?key=value" is used when that parameter is in the address (one file, several sections).
export const PAGES = {
  "admin.html": ["Yönetim"], "profile.html": ["Profil"],
  "dersler/": ["Dersler", "calisma"], "dersler/?soort=video": ["Video dersler", "calisma"], "dersler/?soort=gramer": ["Gramer dersleri", "calisma"], "dersler/?soort=konusma": ["Konuşma dersleri", "calisma"], "nieuws/": ["Nieuws in niveaus", "calisma"], "loep/": ["Onder de loep", "calisma"],
  "woordstudie/": ["Kelime incelemesi", "calisma"], "woordstudie/?bolum=gunluk": ["Konuşma kalıpları", "calisma"],
  "woorden/": ["Kelime testi", "calisma"], "kelime/": ["Kelime sayfası", "woorden/"], "temalar/": ["Temalar", "calisma"],
  "voetbal/": ["Voetbal", "temalar/"],
  "kids/woordkaarten.html": ["Woordkaarten", "temalar/"], "kids/woordkaarten.html?lijst=weer": ["Weer", "temalar/"], "kids/woordkaarten.html?lijst=nacht": ["Nacht", "temalar/"],
  "lezen/": ["Lezen B1", "nt2"], "lezen/teksten.html": ["Teksten", "lezen/"], "lezen/teksten.html?set=a2": ["Lezen A2 · Teksten", "nt2"], "lezen/officieel.html": ["Resmî sınav rehberi", "lezen/"], "lezen/sinav-kelimeleri.html": ["Sınavın kelimeleri", "lezen/"],
  "luisteren/": ["Luisteren", "nt2"], "luisteren/?set=a2": ["Luisteren A2", "nt2"], "luisteren/?set=b1": ["Luisteren B1", "nt2"], "luisteren-a2/": ["Luisteren A2", "nt2"], "schrijven/": ["Schrijven B1", "nt2"], "schrijven-a2/": ["Schrijven A2", "nt2"],
  "spreken/": ["Spreken B1", "nt2"], "spreken-a2/": ["Spreken A2", "nt2"], "knm/": ["KNM", "nt2"],
  "kids/rekenen.html": ["Rekenen & meetkunde", "okul"], "kids/rekenen.html?vak=natuur": ["Natuur & techniek", "okul"],
  "kids/g5/eer-oor-eur.html": ["eer · oor · eur", "okul"], "kids/g5/nacht.html": ["Nacht", "temalar/"], "talen/": ["Vreemde talen", "okul"], "kids/kitaplar.html": ["Türkçe kitaplar", "okul"],
  "slimspel/": ["Slimspel", "okul"], "goster-kendini/": ["Göster Kendini", "okul"],
  "slimspel/sudoku/": ["Sudoku", "slimspel/"], "slimspel/kruiswoord/": ["Kruiswoord", "slimspel/"],
  "slimspel/kruiswoord/?thema=school": ["Taalpuzzel", "slimspel/"], "slimspel/kruiswoord/?thema=voetbal": ["Kruiswoord", "voetbal/"],
  "slimspel/paspuzzel/": ["Paspuzzel", "slimspel/"], "slimspel/kriskras/": ["Kriskras", "slimspel/"],
  "slimspel/woordzoeker/": ["Woordzoeker", "slimspel/"], "slimspel/woordzoeker/?thema=voetbal": ["Woordzoeker", "voetbal/"],
  "slimspel/woordle/": ["Woordle", "slimspel/"], "slimspel/woordle/?taal=tr": ["Woordle · Türkçe", "oyunlar"],
  "slimspel/blokjes/": ["Blokjes", "slimspel/"], "slimspel/tafels/": ["Tafels", "slimspel/"], "slimspel/kennis/": ["Algemene kennis", "slimspel/"],
  "slimspel/memory/": ["Memory", "slimspel/"], "slimspel/snake/": ["Snake", "slimspel/"], "slimspel/schuifpuzzel/": ["Schuifpuzzel", "slimspel/"], "slimspel/2048/": ["2048", "slimspel/"]
};

// The key in PAGES for an address: first with a parameter that is listed, then the plain path
export function pageKey(href, root = ROOT) {
  const u = new URL(href), path = u.href.slice(root.length).replace(/[?#].*$/, "").replace(/index\.html$/, "");
  for (const [k, v] of u.searchParams) if (PAGES[`${path}?${k}=${v}`]) return `${path}?${k}=${v}`;
  return PAGES[path] ? path : "";
}
// [{ label, href }] from the home page down to this page
export function trail(key, child = false) {
  const out = [];
  for (let k = key; k;) {
    if (TABS[k]) { if (!child) out.unshift({ label: TABS[k][0], href: TABS[k][1] }); break; }
    const [label, parent] = PAGES[k];
    out.unshift({ label, href: k });
    k = parent;
  }
  return [{ label: "Ana sayfa", href: "" }, ...out];
}

const CSS = `.kruimel{font:500 14px/1.4 "IBM Plex Sans","Andika","Segoe UI",system-ui,sans-serif;letter-spacing:0;text-transform:none;display:flex;flex-wrap:wrap;align-items:center;gap:0 2px;margin:0 0 4px -6px}
.kruimel a{color:var(--muted,#566377)!important;text-decoration:none;padding:5px 6px;border-radius:6px}
.kruimel a:hover{color:var(--ink,#142033)!important;text-decoration:underline}
.kruimel a:focus-visible{outline:2px solid currentColor}
.kruimel a[aria-current]{color:var(--ink,#142033)!important;font-weight:600}
.kruimel i{font-style:normal;color:var(--muted,#566377);opacity:.6}`;

export function drawCrumbs(profile) {
  const key = pageKey(location.href);
  if (!key || document.querySelector(".kruimel")) return;
  // The old back links of the page (they stay in the HTML for when this script cannot load)
  const old = document.querySelector(".brand small, .sitebar > a, header.top > a, .top > span:not([id]), header.top a.back");
  if (!old) return;
  const st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
  const list = trail(key, profile?.type === "child"), nav = document.createElement("nav");
  nav.className = "kruimel"; nav.setAttribute("aria-label", "Sayfa yolu");
  list.forEach((c, i) => {
    if (i) nav.append(Object.assign(document.createElement("i"), { textContent: "›" }));
    const a = Object.assign(document.createElement("a"), { href: ROOT + c.href, textContent: c.label });
    if (i === list.length - 1) a.setAttribute("aria-current", "page");
    nav.append(a);
  });
  // The word page is opened from everywhere: keep its "Geri" (back to where you were)
  const back = old.querySelector?.("[data-back]");
  if (back) { back.textContent = "← Geri"; nav.append(back); }
  old.replaceWith(nav);
}
