// Our own small cat cartoons for the reading cards of the Turkish books (kids/kitaplar.html).
// Drawn in code (no image files); the cat is our own character. Text inside a drawing is also in the alt text.
const FUR = "#7d8fa6", DARK = "#56677d", INK = "#2a2a33";
// One cat, sitting at (x, y); eyes: "open" | "shut" | "wide"; mouth: "smile" | "flat" | "hiss"; flip = looks left
function cat(x, y, { fur = FUR, dark = DARK, eyes = "open", mouth = "smile", collar = "", tail = "up", flip = false, s = 1 } = {}) {
  const eye = cx => eyes === "shut" ? `<path d="M${cx - 5} -44q5 5 10 0" fill="none" stroke="${INK}" stroke-width="2.5"/>`
    : `<ellipse cx="${cx}" cy="-44" rx="${eyes === "wide" ? 7 : 5}" ry="${eyes === "wide" ? 8 : 6}" fill="#fff"/><circle cx="${cx + 1}" cy="-43" r="3" fill="${INK}"/>`;
  const m = { smile: `<path d="M-6 -29q3 4 6 0q3 4 6 0" fill="none" stroke="${INK}" stroke-width="2"/>`, flat: `<path d="M-5 -27h10" stroke="${INK}" stroke-width="2"/>`,
    hiss: `<path d="M-8 -31h16l-3 9h-10z" fill="#a33"/><path d="M-6 -31l2 5l2 -5M2 -31l2 5l2 -5" fill="#fff"/>` }[mouth];
  const t = tail === "up" ? "M24 26q26 -6 18 -46" : tail === "puff" ? "M24 26q30 0 24 -44" : "M24 28q30 4 36 -8";
  return `<g transform="translate(${x} ${y}) scale(${flip ? -s : s} ${s})">
    <path d="${t}" fill="none" stroke="${dark}" stroke-width="${tail === "puff" ? 18 : 9}" stroke-linecap="round"/>
    <ellipse cx="0" cy="12" rx="27" ry="28" fill="${fur}"/><ellipse cx="0" cy="18" rx="14" ry="17" fill="#fff" opacity=".55"/>
    <ellipse cx="-11" cy="38" rx="9" ry="6" fill="${dark}"/><ellipse cx="11" cy="38" rx="9" ry="6" fill="${dark}"/>
    <path d="M-24 -50l-3 -25l19 11zM24 -50l3 -25l-19 11z" fill="${dark}"/><ellipse cx="0" cy="-41" rx="28" ry="24" fill="${fur}"/>
    ${eye(-11)}${eye(11)}<path d="M-3 -36h6l-3 4z" fill="#d9777f"/>${m}
    <path d="M-20 -34l-16 -3M-20 -31l-16 3M20 -34l16 -3M20 -31l16 3" stroke="${INK}" stroke-width="1.2"/>
    ${collar ? `<path d="M-18 -18q18 9 36 0" fill="none" stroke="${collar}" stroke-width="6"/><circle cx="0" cy="-10" r="5" fill="#ffd34d" stroke="${INK}"/>` : ""}</g>`;
}
// Speech bubble with its tail pointing down to px
function say(x, y, w, lines, px) {
  const h = 14 + lines.length * 17;
  return `<path d="M${px - 7} ${y + h - 1}l7 13l7 -13z" fill="#fff" stroke="${INK}" stroke-width="1.5"/><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="#fff" stroke="${INK}" stroke-width="1.5"/><path d="M${px - 6} ${y + h - 1.5}h12" stroke="#fff" stroke-width="3"/>
    ${lines.map((l, i) => `<text x="${x + w / 2}" y="${y + 20 + i * 17}" text-anchor="middle" font-size="14" fill="${INK}">${l}</text>`).join("")}`;
}
const wrap = (alt, bg, inner) => `<svg viewBox="0 0 340 210" role="img" aria-label="${alt}" style="width:100%;max-width:460px;display:block;margin:0 auto 12px;border-radius:14px;font-family:Fredoka,Andika,sans-serif"><rect width="340" height="210" fill="${bg}"/><rect y="178" width="340" height="32" fill="#00000012"/>${inner}</svg>`;

// Fluffy long-haired cat: fur drawn as a ring of tufts behind the ordinary cat
const tufts = (x, y, r, n, color) => `<path d="${Array.from({ length: n * 2 }, (_, i) => { const a = Math.PI * i / n, q = i % 2 ? r * .8 : r; return `${i ? "L" : "M"}${(x + q * Math.cos(a)).toFixed(1)} ${(y + q * Math.sin(a)).toFixed(1)}`; }).join("")}z" fill="${color}"/>`;

export const CIZIM = {
  iran: () => wrap("Kabarık tüylü bir kedi koltuk minderinde: Tombul değilim, tüylüyüm! Küçük kedi: Tabii tabii.", "#eae4f4",
    `<rect x="28" y="168" width="150" height="22" rx="11" fill="#b06a8c"/>${tufts(102, 142, 58, 18, "#efe2cd")}${tufts(102, 96, 44, 16, "#f7eedf")}${cat(102, 138, { fur: "#f7eedf", dark: "#dcc7a4", eyes: "shut", mouth: "smile", tail: "down" })}${say(4, 4, 186, ["Tombul değilim, tüylüyüm!"], 102)}${cat(268, 146, { s: .85, flip: true })}${say(208, 34, 120, ["Tabii tabii…"], 268)}`),
  aile: () => wrap("Yeleli aslan: Hoş geldin kuzen! Sokak kedisi: Yelen var, benim niye yok?", "#fdf0d2",
    `${tufts(84, 102, 46, 16, "#a8622a")}${cat(84, 144, { fur: "#e2ab55", dark: "#b67a2e", mouth: "smile", tail: "up" })}${say(8, 8, 154, ["Hoş geldin kuzen!"], 84)}${cat(262, 156, { s: .72, eyes: "wide", mouth: "flat", flip: true })}${say(190, 40, 142, ["Yelen var,", "benim niye yok?"], 262)}`),
  kutu: () => wrap("Kapalı kutudan ses geliyor: Uyuyorum. Uyumuyorum da. Kutuyu açma! Yanındaki kedi: Ben sadece yatağımı istiyordum.", "#dfe7f5",
    `<path d="M40 118h110v66h-110z" fill="#c99a62"/><path d="M40 118l14 -14h110l-14 14z" fill="#e0b680"/><path d="M150 118l14 -14v66l-14 14z" fill="#a97b46"/><path d="M84 118h22v66h-22z" fill="#e8cfa6"/><text x="95" y="160" text-anchor="middle" font-size="30" font-weight="700" fill="${INK}">?</text>
    ${say(12, 22, 172, ["Hem uyuyorum hem", "uyanığım. Kutuyu açma!"], 95)}${cat(262, 144, { fur: "#d8b48c", dark: "#a67c52", eyes: "wide", mouth: "flat" })}${say(200, 8, 130, ["Ama o benim", "yatağım!"], 262)}`),
  tasma: () => wrap("Tasmalı kedi: Adresim boynumda yazıyor. Sokak kedisi: Benim adresim bütün sokak!", "#e6f1e2",
    `${cat(82, 144, { fur: "#e3e0d8", dark: "#a9a497", collar: "#c4372e", eyes: "open", tail: "down" })}${say(8, 14, 148, ["Adresim", "boynumda yazıyor."], 82)}${cat(252, 144, { flip: true })}${say(180, 14, 150, ["Benim adresim", "bütün sokak!"], 252)}`),
  yemek: () => wrap("Aşçı lazanya getirmiş. Kedi: Soğanlı mı? Teşekkürler, ben balık alayım.", "#fbeedb",
    `${cat(92, 144, { eyes: "open", mouth: "flat" })}${say(14, 10, 190, ["Soğanlı mı? Teşekkürler,", "ben balık alayım."], 92)}<ellipse cx="238" cy="172" rx="62" ry="12" fill="#fff" stroke="${INK}"/><path d="M196 166v-34h84v34z" fill="#e9a13b"/><path d="M196 141h84M196 152h84" stroke="#b5352b" stroke-width="5"/><path d="M196 132q10 14 20 0q12 16 24 0q10 12 20 0q10 12 20 0z" fill="#fff3c9"/><path d="M220 122q-6 -8 0 -16M240 122q-6 -8 0 -16M260 122q-6 -8 0 -16" fill="none" stroke="#99866f" stroke-width="2"/>`),
  dil: () => wrap("Kuyruğu dik kedi: Mırrr, merhaba! Kuyruğu kabarık kedi: Tısss! Uzak dur.", "#f4e6ef",
    `${cat(82, 144, { eyes: "shut", tail: "up" })}${say(16, 14, 132, ["Mırrr…", "Merhaba!"], 82)}${cat(256, 144, { fur: "#c98f5a", dark: "#8f5f34", eyes: "wide", mouth: "hiss", tail: "puff", flip: true })}${say(186, 14, 140, ["Tısss!", "Uzak dur."], 256)}`)
};
