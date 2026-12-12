// Natuur & techniek: space. Two topics:
//   zonnestelsel = the planets in detail (fact of the day, one card per planet, Moon and Pluto, tricky comparison questions)
//   seizoenen    = day and night, the year, the seasons and the phases of the Moon (split off from the old zonnestelsel topic)
// Merged into kids/natuur-vragen.js. Both start hidden; the admin opens them (admin page, tab İçerik).
//
// Why one data table (BODIES): the cards, the comparison questions and their explanations all read the same numbers,
// so a number is written once and can never disagree between the card and the quiz.
// Source of the numbers: NASA Planetary Fact Sheet (nssdc.gsfc.nasa.gov/planetary/factsheet), read 12 December 2026.
// Moon counts of the giant planets still change when new small moons are found; the cards say so.
import { ri, pick, shuffle, Q, MC } from "./vragen-basis.js?v=3";

export const H_TOPICS = [
  { id: "zonnestelsel", nl: "Het zonnestelsel", tr: "Güneş sistemi", sub_nl: "de 8 planeten, de maan en Pluto", sub_tr: "8 gezegen, Ay ve Plüton", open: false, band: "5-6", school: false },
  { id: "seizoenen", nl: "Dag, nacht en seizoenen", tr: "Gece, gündüz ve mevsimler", sub_nl: "de aarde draait, de scheve as, de maan", sub_tr: "Dünya döner, eğik eksen, Ay'ın evreleri", open: false, band: "5-6", school: false }
];

// ---------------------------------------------------------------- data
// size   = diameter compared with the earth (earth = 1)
// rotH   = hours for one turn around its own axis (NASA "rotation period"); back = spins the other way round
// yearD  = earth days for one round around the sun
// temp   = average temperature in °C
// fits   = how many earths fit inside (giants) or how many of it fit inside the earth (small ones), written out
const BODIES = [
  { id: "mercurius", nl: "Mercurius", tr: "Merkür", kind: "rots", pos: 1, color: "#9a9a9a", size: 0.38, rotH: 1408, yearD: 88, temp: 167, moons: 0, rings: false,
    look_nl: "grijs, vol kraters", look_tr: "gri, kraterlerle dolu",
    fits_nl: "ongeveer 18 Mercuriussen passen in de aarde", fits_tr: "Dünya'nın içine yaklaşık 18 Merkür sığar",
    rot_nl: "59 dagen", rot_tr: "59 gün", year_nl: "88 dagen", year_tr: "88 gün",
    temp_nl: "overdag 430 °C, 's nachts −180 °C", temp_tr: "gündüz 430 °C, gece −180 °C",
    fact_nl: "Mercurius staat het dichtst bij de zon, maar is <b>niet</b> de heetste planeet. Er is bijna geen lucht om de warmte vast te houden, dus 's nachts wordt het ijskoud.",
    fact_tr: "Merkür Güneş'e en yakın gezegendir ama en sıcak gezegen <b>değildir</b>. Isıyı tutacak havası neredeyse yoktur, bu yüzden geceleri buz gibi olur." },
  { id: "venus", nl: "Venus", tr: "Venüs", kind: "rots", pos: 2, color: "#e8c77a", size: 0.95, rotH: 5833, back: true, yearD: 225, temp: 464, moons: 0, rings: false,
    look_nl: "geelwit, dikke wolken", look_tr: "sarımsı beyaz, kalın bulutlar",
    fits_nl: "bijna net zo groot als de aarde", fits_tr: "neredeyse Dünya kadar büyük",
    rot_nl: "243 dagen, achteruit", rot_tr: "243 gün, ters yöne", year_nl: "225 dagen", year_tr: "225 gün",
    temp_nl: "464 °C", temp_tr: "464 °C",
    fact_nl: "Venus is de <b>heetste</b> planeet: de dikke wolken houden de warmte vast als een deken. Ze draait ook <b>achteruit</b>, dus daar komt de zon op in het westen. En één keer om haar as duurt langer (243 dagen) dan één rondje om de zon (225 dagen)!",
    fact_tr: "Venüs <b>en sıcak</b> gezegendir: kalın bulutlar ısıyı bir yorgan gibi tutar. Ayrıca <b>ters yöne</b> döner, yani orada Güneş batıdan doğar. Üstelik kendi etrafında bir kez dönmesi (243 gün), Güneş'in etrafında bir tur atmasından (225 gün) daha uzun sürer!" },
  { id: "aarde", nl: "Aarde", tr: "Dünya", kind: "rots", pos: 3, color: "#3d7fd1", size: 1, rotH: 23.9, yearD: 365, temp: 15, moons: 1, rings: false,
    look_nl: "blauw en groen, witte wolken", look_tr: "mavi ve yeşil, beyaz bulutlar",
    fits_nl: "dit is onze maat: 1", fits_tr: "ölçümüz bu: 1",
    rot_nl: "24 uur", rot_tr: "24 saat", year_nl: "365 dagen", year_tr: "365 gün",
    temp_nl: "15 °C", temp_tr: "15 °C",
    fact_nl: "De aarde is de enige planeet waarvan we weten dat er leven is. Ze heeft vloeibaar water aan de oppervlakte: ongeveer 70% is zee.",
    fact_tr: "Dünya, üzerinde yaşam olduğunu bildiğimiz tek gezegendir. Yüzeyinde sıvı su vardır: yaklaşık %70'i denizdir." },
  { id: "mars", nl: "Mars", tr: "Mars", kind: "rots", pos: 4, color: "#c1440e", size: 0.53, rotH: 24.6, yearD: 687, temp: -65, moons: 2, rings: false,
    look_nl: "rood", look_tr: "kırmızı",
    fits_nl: "ruim 6 Marsen passen in de aarde", fits_tr: "Dünya'nın içine 6'dan fazla Mars sığar",
    rot_nl: "24 uur en 37 minuten", rot_tr: "24 saat 37 dakika", year_nl: "687 dagen", year_tr: "687 gün",
    temp_nl: "−65 °C", temp_tr: "−65 °C",
    fact_nl: "Mars is rood door <b>roest</b>: er zit veel ijzer in de grond. Op Mars staat de hoogste vulkaan van het zonnestelsel, Olympus Mons: ruim 20 km hoog, meer dan twee keer zo hoog als de Mount Everest.",
    fact_tr: "Mars <b>pas</b> yüzünden kırmızıdır: toprağında çok demir vardır. Güneş sisteminin en yüksek yanardağı Olympus Mons Mars'tadır: 20 km'den yüksek, Everest Dağı'nın iki katından fazla." },
  { id: "jupiter", nl: "Jupiter", tr: "Jüpiter", kind: "gas", pos: 5, color: "#d39c6a", size: 11.2, rotH: 9.9, yearD: 4331, temp: -110, moons: 95, rings: true,
    look_nl: "oranje en witte strepen", look_tr: "turuncu ve beyaz şeritler",
    fits_nl: "ongeveer 1300 aardes passen erin", fits_tr: "içine yaklaşık 1300 Dünya sığar",
    rot_nl: "bijna 10 uur", rot_tr: "10 saatten biraz az", year_nl: "bijna 12 jaar", year_tr: "12 yıldan biraz az",
    temp_nl: "−110 °C", temp_tr: "−110 °C",
    fact_nl: "Jupiter is de <b>grootste</b> planeet en draait toch het <b>snelst</b>: een dag duurt er nog geen 10 uur. De Grote Rode Vlek is een storm die groter is dan de hele aarde.",
    fact_tr: "Jüpiter <b>en büyük</b> gezegendir ama yine de <b>en hızlı</b> o döner: bir günü 10 saat bile sürmez. Büyük Kırmızı Leke, bütün Dünya'dan daha büyük bir fırtınadır." },
  { id: "saturnus", nl: "Saturnus", tr: "Satürn", kind: "gas", pos: 6, color: "#e3cf8d", size: 9.4, rotH: 10.7, yearD: 10747, temp: -140, moons: 274, rings: true,
    look_nl: "lichtgeel, grote ringen", look_tr: "açık sarı, büyük halkalar",
    fits_nl: "ongeveer 760 aardes passen erin", fits_tr: "içine yaklaşık 760 Dünya sığar",
    rot_nl: "bijna 11 uur", rot_tr: "11 saatten biraz az", year_nl: "ruim 29 jaar", year_tr: "29 yıldan biraz fazla",
    temp_nl: "−140 °C", temp_tr: "−140 °C",
    fact_nl: "Saturnus is zo licht voor zijn grootte (zijn dichtheid is kleiner dan die van water) dat hij zou <b>drijven</b> in een gigantisch bad. De ringen zijn gemaakt van miljarden stukjes ijs en steen.",
    fact_tr: "Satürn büyüklüğüne göre o kadar hafiftir ki (özkütlesi sudan azdır) dev bir küvette <b>yüzerdi</b>. Halkaları milyarlarca buz ve taş parçasından oluşur." },
  { id: "uranus", nl: "Uranus", tr: "Uranüs", kind: "ijs", pos: 7, color: "#8fd3dc", size: 4.0, rotH: 17.2, back: true, yearD: 30589, temp: -195, moons: 28, rings: true,
    look_nl: "lichtblauw-groen", look_tr: "açık mavi-yeşil",
    fits_nl: "ongeveer 63 aardes passen erin", fits_tr: "içine yaklaşık 63 Dünya sığar",
    rot_nl: "ruim 17 uur, achteruit", rot_tr: "17 saatten biraz fazla, ters yöne", year_nl: "84 jaar", year_tr: "84 yıl",
    temp_nl: "−195 °C", temp_tr: "−195 °C",
    fact_nl: "Uranus <b>ligt op zijn kant</b> en rolt als een bal om de zon. Daardoor heeft elke pool ongeveer 42 jaar zon en daarna 42 jaar donker. Hij is 63 keer zo groot als de aarde, maar zijn dag is korter: ruim 17 uur.",
    fact_tr: "Uranüs <b>yan yatmıştır</b> ve Güneş'in etrafında bir top gibi yuvarlanır. Bu yüzden her kutbu yaklaşık 42 yıl güneş, sonra 42 yıl karanlık görür. Dünya'dan 63 kat büyüktür ama günü daha kısadır: 17 saatten biraz fazla." },
  { id: "neptunus", nl: "Neptunus", tr: "Neptün", kind: "ijs", pos: 8, color: "#3f5fd8", size: 3.9, rotH: 16.1, yearD: 59800, temp: -200, moons: 16, rings: true,
    look_nl: "donkerblauw", look_tr: "koyu mavi",
    fits_nl: "ongeveer 58 aardes passen erin", fits_tr: "içine yaklaşık 58 Dünya sığar",
    rot_nl: "16 uur", rot_tr: "16 saat", year_nl: "165 jaar", year_tr: "165 yıl",
    temp_nl: "−200 °C", temp_tr: "−200 °C",
    fact_nl: "Op Neptunus waaien de <b>hardste winden</b> van het zonnestelsel: ongeveer 2000 km per uur. Neptunus werd in 1846 ontdekt en had pas in 2011 zijn eerste rondje om de zon sinds die ontdekking af.",
    fact_tr: "Güneş sisteminin <b>en sert rüzgârları</b> Neptün'de eser: saatte yaklaşık 2000 km. Neptün 1846'da keşfedildi ve keşfinden sonraki ilk turunu Güneş'in etrafında ancak 2011'de tamamladı." }
];
// The Moon and Pluto get a card too, but are not planets: they stay out of the planet questions
const EXTRA = [
  { id: "maan", nl: "De maan", tr: "Ay", kind: "maan", color: "#c9c9c9", size: 0.27,
    look_nl: "grijs, kraters", look_tr: "gri, kraterler",
    fits_nl: "ongeveer 50 manen passen in de aarde", fits_tr: "Dünya'nın içine yaklaşık 50 Ay sığar",
    rot_nl: "27 dagen", rot_tr: "27 gün", year_nl: "27 dagen om de aarde", year_tr: "Dünya'nın etrafında 27 gün",
    temp_nl: "overdag ruim 120 °C, 's nachts −170 °C", temp_tr: "gündüz 120 °C'den fazla, gece −170 °C",
    fact_nl: "De maan draait één keer om haar as in dezelfde tijd als één rondje om de aarde. Daarom zien we <b>altijd dezelfde kant</b>. Ze staat ongeveer 384 000 km ver weg. Er is geen wind, dus de voetstappen van de astronauten staan er nog steeds.",
    fact_tr: "Ay kendi etrafında bir kez, Dünya'nın etrafında bir tur attığı sürede döner. Bu yüzden onun <b>hep aynı yüzünü</b> görürüz. Yaklaşık 384 000 km uzaktadır. Rüzgâr olmadığı için astronotların ayak izleri hâlâ oradadır." },
  { id: "pluto", nl: "Pluto", tr: "Plüton", kind: "dwerg", color: "#cbb59a", size: 0.19,
    look_nl: "lichtbruin, met een groot wit 'hart'", look_tr: "açık kahverengi, büyük beyaz bir 'kalp' ile",
    fits_nl: "ongeveer 150 Pluto's passen in de aarde", fits_tr: "Dünya'nın içine yaklaşık 150 Plüton sığar",
    rot_nl: "ruim 6 dagen, achteruit", rot_tr: "6 günden biraz fazla, ters yöne", year_nl: "248 jaar", year_tr: "248 yıl",
    temp_nl: "−225 °C", temp_tr: "−225 °C",
    fact_nl: "Pluto was tot 2006 de negende planeet. Nu heet hij een <b>dwergplaneet</b>: hij is kleiner dan onze maan. Een ruimtesonde zag in 2015 een groot wit hart van ijs op Pluto.",
    fact_tr: "Plüton 2006'ya kadar dokuzuncu gezegendi. Artık ona <b>cüce gezegen</b> deniyor: bizim Ay'ımızdan bile küçüktür. 2015'te bir uzay aracı Plüton'da buzdan büyük beyaz bir kalp gördü." }
];
const KIND = { rots: ["rotsplaneet", "kayalık gezegen"], gas: ["gasreus", "gaz devi"], ijs: ["ijsreus", "buz devi"], maan: ["maan van de aarde", "Dünya'nın uydusu"], dwerg: ["dwergplaneet", "cüce gezegen"] };
const P = BODIES, byId = id => [...BODIES, ...EXTRA].find(b => b.id === id);
const opt = b => ({ v: b.id, nl: b.nl, tr: b.tr });
const nl = n => String(n).replace(".", ",");          // 9.9 -> "9,9"

// ---------------------------------------------------------------- planet cards (shown under the theory)
const row = (lnl, ltr, vnl, vtr) => ({ lnl, ltr, vnl, vtr });
export const H_CARDS = {
  zonnestelsel: [...BODIES, ...EXTRA].map(b => ({
    nl: b.nl, tr: b.tr, color: b.color, kind_nl: KIND[b.kind][0], kind_tr: KIND[b.kind][1],
    rows: [
      ...(b.pos ? [row("Plek vanaf de zon", "Güneş'ten sırası", `${b.pos}e`, `${b.pos}.`)] : []),
      row("Kleur", "Renk", b.look_nl, b.look_tr),
      row("Grootte", "Büyüklük", b.fits_nl, b.fits_tr),
      row("Eén keer om de as", "Kendi etrafında bir tur", b.rot_nl, b.rot_tr),
      row("Rondje om de zon", "Güneş etrafında bir tur", b.year_nl, b.year_tr),
      row("Temperatuur", "Sıcaklık", b.temp_nl, b.temp_tr),
      ...(b.moons !== undefined ? [row("Manen", "Uydular", b.moons > 20 ? `${b.moons} (er worden nog nieuwe gevonden)` : String(b.moons), b.moons > 20 ? `${b.moons} (hâlâ yenileri bulunuyor)` : String(b.moons))] : []),
      ...(b.rings !== undefined ? [row("Ringen", "Halkalar", b.rings ? "ja" : "nee", b.rings ? "var" : "yok")] : [])
    ],
    fact_nl: b.fact_nl, fact_tr: b.fact_tr
  }))
};

// ---------------------------------------------------------------- fact of the day (one per day, button for another)
export const H_FACTS = {
  zonnestelsel: [
    ["Op Venus duurt één keer om de as langer dan een heel jaar.", "Venüs'te kendi etrafında bir tur, koca bir yıldan daha uzun sürer."],
    ["Jupiter is de grootste planeet, maar ook de snelste draaier: een dag duurt er nog geen 10 uur.", "Jüpiter en büyük gezegendir ama en hızlı dönen de odur: bir günü 10 saat bile sürmez."],
    ["Saturnus zou drijven als je een bad had dat groot genoeg was.", "Yeterince büyük bir küvetin olsaydı Satürn içinde yüzerdi."],
    ["Uranus ligt op zijn kant en rolt als een bal om de zon.", "Uranüs yan yatmıştır ve Güneş'in etrafında top gibi yuvarlanır."],
    ["Op Mars is de lucht rozerood en is een zonsondergang blauw.", "Mars'ta gökyüzü pembemsi kırmızıdır, gün batımı ise mavidir."],
    ["Het licht van de zon doet ongeveer 8 minuten over de reis naar de aarde.", "Güneş'in ışığı Dünya'ya yaklaşık 8 dakikada ulaşır."],
    ["In de zon passen ongeveer 1,3 miljoen aardes.", "Güneş'in içine yaklaşık 1,3 milyon Dünya sığar."],
    ["Op de maan staan nog steeds de voetstappen van de astronauten: er waait geen wind die ze uitwist.", "Ay'da astronotların ayak izleri hâlâ duruyor: onları silecek rüzgâr yok."],
    ["Op de maan weeg je 6 keer zo weinig. Je zou daar veel hoger springen.", "Ay'da 6 kat daha hafif olursun. Orada çok daha yükseğe zıplardın."],
    ["Neptunus heeft de hardste winden: ongeveer 2000 km per uur. Dat is sneller dan een straaljager.", "Neptün'ün rüzgârları en serttir: saatte yaklaşık 2000 km. Bu bir jet uçağından hızlıdır."],
    ["Mercurius staat het dichtst bij de zon, maar Venus is heter.", "Güneş'e en yakın Merkür'dür ama Venüs daha sıcaktır."],
    ["Pluto is kleiner dan onze maan en heet sinds 2006 een dwergplaneet.", "Plüton bizim Ay'ımızdan küçüktür ve 2006'dan beri cüce gezegen sayılır."],
    ["Een jaar op Neptunus duurt 165 aardse jaren. Niemand wordt daar één Neptunusjaar oud.", "Neptün'de bir yıl 165 Dünya yılı sürer. Orada kimse bir Neptün yaşına bile basamaz."],
    ["Alle vier de grote planeten hebben ringen. Die van Saturnus zie je het best.", "Dört dev gezegenin hepsinin halkası vardır. En iyi görüneni Satürn'ünkülerdir."],
    ["Mars heeft twee kleine maantjes: Phobos en Deimos.", "Mars'ın iki küçük uydusu vardır: Phobos ve Deimos."],
    ["De Grote Rode Vlek op Jupiter is een storm die groter is dan de hele aarde.", "Jüpiter'deki Büyük Kırmızı Leke, bütün Dünya'dan büyük bir fırtınadır."],
    ["Mars is rood door roest in de grond.", "Mars, toprağındaki pas yüzünden kırmızıdır."],
    ["Op Venus komt de zon op in het westen, omdat Venus achteruit draait.", "Venüs ters yöne döndüğü için orada Güneş batıdan doğar."],
    ["Uranus en Neptunus zijn blauw door een gas in hun lucht: methaan.", "Uranüs ve Neptün, havalarındaki bir gaz yüzünden mavidir: metan."],
    ["We zien altijd dezelfde kant van de maan.", "Ay'ın hep aynı yüzünü görürüz."]
  ],
  seizoenen: [
    ["Op 21 juni is in Nederland de langste dag: de zon is dan ruim 16 uur op.", "21 Haziran Hollanda'da yılın en uzun günüdür: Güneş 16 saatten fazla gökyüzündedir."],
    ["In december is het in Nederland winter en in Australië tegelijk zomer.", "Aralıkta Hollanda'da kış, aynı anda Avustralya'da yazdır."],
    ["De aarde staat in januari juist het dichtst bij de zon. Toch is het dan bij ons winter.", "Dünya Güneş'e en çok ocak ayında yaklaşır. Yine de o zaman bizde kıştır."],
    ["De maan geeft zelf geen licht: ze weerkaatst het licht van de zon.", "Ay kendi ışığını vermez: Güneş'in ışığını yansıtır."],
    ["Op de Noordpool is het in de zomer een paar maanden lang dag, ook 's nachts.", "Kuzey Kutbu'nda yazın birkaç ay boyunca gece de gündüzdür."],
    ["Elke vier jaar is er een schrikkeljaar met 29 februari, omdat een rondje om de zon iets langer is dan 365 dagen.", "Güneş etrafındaki tur 365 günden biraz uzun olduğu için her dört yılda bir 29 Şubat'lı artık yıl vardır."]
  ]
};

// ---------------------------------------------------------------- questions
// Pick n planets at random and ask which one is the most / least of something. The explanation lists all of them,
// so the child sees the numbers next to each other.
function compare(qnl, qtr, val, most, show_nl, show_tr, n = 4) {
  return () => {
    const set = shuffle(P).slice(0, n), sorted = [...set].sort((a, b) => most ? val(b) - val(a) : val(a) - val(b));
    if (val(sorted[0]) === val(sorted[1])) return compare(qnl, qtr, val, most, show_nl, show_tr, n)();   // no tie
    const right = sorted[0];
    return Q(qnl(set), qtr(set), right.id, "", `${right.nl}. ${sorted.map(b => `${b.nl}: ${show_nl(b)}`).join(" · ")}`,
      `${right.tr}. ${sorted.map(b => `${b.tr}: ${show_tr(b)}`).join(" · ")}`, { opts: set.map(opt) });
  };
}
const names = set => set.map(b => b.nl).join(", "), namesTr = set => set.map(b => b.tr).join(", ");
// one planet picked as the right answer, three others as wrong options
const choice = (nlq, trq, rightId, ex_nl, ex_tr, pool = P) => () => {
  const r = byId(rightId), others = shuffle(pool.filter(b => b.id !== rightId)).slice(0, 3);
  return Q(nlq, trq, rightId, "", ex_nl, ex_tr, { opts: shuffle([r, ...others]).map(opt) });
};

export const H_GEN = {};
H_GEN.zonnestelsel = [
  // level 1: the basics, straight from the cards
  [
    () => Q("Hoeveel planeten heeft ons zonnestelsel?", "Güneş sistemimizde kaç gezegen vardır?", 8, "",
      `Acht: ${P.map(b => b.nl).join(", ")}. Pluto telt sinds 2006 niet meer mee.`, `Sekiz: ${P.map(b => b.tr).join(", ")}. Plüton 2006'dan beri sayılmıyor.`),
    MC("Wat is de zon?", "Güneş nedir?", ["een ster", "bir yıldız"], [["een planeet", "bir gezegen"], ["een maan", "bir uydu"], ["een komeet", "bir kuyruklu yıldız"]],
      "De zon is een ster: een enorme bol heet gas die zelf licht geeft. Alle andere sterren zijn ook zonnen, maar veel verder weg.", "Güneş bir yıldızdır: kendi ışığını veren, sıcak gazdan oluşan dev bir küre. Diğer bütün yıldızlar da birer güneştir ama çok daha uzaktadır."),
    () => { const i = ri(0, 6), next = P[i + 1], others = shuffle(P.filter(b => b !== next)).slice(0, 3);
      return Q(`De planeten op volgorde vanaf de zon: ${P.slice(0, i + 1).map(b => b.nl).join(", ")}, … Welke planeet komt daarna?`,
        `Gezegenler Güneş'ten sırayla: ${P.slice(0, i + 1).map(b => b.tr).join(", ")}, … Sıradaki gezegen hangisi?`, next.id, "",
        `De volgorde: ${P.map(b => b.nl).join(", ")}.`, `Sıra: ${P.map(b => b.tr).join(", ")}.`, { opts: shuffle([next, ...others]).map(opt) }); },
    choice("Welke planeet staat het dichtst bij de zon?", "Güneş'e en yakın gezegen hangisidir?", "mercurius", "Mercurius is de eerste planeet vanaf de zon.", "Merkür, Güneş'ten itibaren ilk gezegendir."),
    choice("Welke planeet is het grootst?", "En büyük gezegen hangisidir?", "jupiter", "Jupiter: er passen ongeveer 1300 aardes in.", "Jüpiter: içine yaklaşık 1300 Dünya sığar."),
    choice("Welke planeet is het kleinst?", "En küçük gezegen hangisidir?", "mercurius", "Mercurius is maar iets groter dan onze maan.", "Merkür, Ay'ımızdan sadece biraz büyüktür."),
    choice("Welke planeet noemen we de rode planeet?", "Hangi gezegene kızıl gezegen denir?", "mars", "Mars is rood door roest in de grond.", "Mars, toprağındaki pas yüzünden kırmızıdır."),
    choice("Welke planeet heeft de grootste, mooiste ringen?", "En büyük ve en güzel halkalar hangi gezegende?", "saturnus", "Saturnus. Jupiter, Uranus en Neptunus hebben ook ringen, maar die zijn dun en donker.", "Satürn. Jüpiter, Uranüs ve Neptün'ün de halkaları var ama ince ve karanlıktır."),
    MC("Wat is Pluto?", "Plüton nedir?", ["een dwergplaneet", "bir cüce gezegen"], [["de grootste planeet", "en büyük gezegen"], ["een ster", "bir yıldız"], ["een maan van de aarde", "Dünya'nın bir uydusu"]],
      "Sinds 2006 heet Pluto een dwergplaneet. Hij is kleiner dan onze maan.", "2006'dan beri Plüton'a cüce gezegen deniyor. Ay'ımızdan bile küçüktür."),
    MC("Geeft de maan zelf licht?", "Ay kendi ışığını verir mi?", ["nee, ze weerkaatst het licht van de zon", "hayır, Güneş'in ışığını yansıtır"], [["ja, net als de zon", "evet, Güneş gibi"], ["ja, maar alleen 's nachts", "evet ama sadece geceleri"], ["nee, het licht komt van de aarde", "hayır, ışık Dünya'dan gelir"]],
      "De maan is een grote steen. Ze schijnt als een spiegel: het licht komt van de zon.", "Ay büyük bir taştır. Ayna gibi parlar: ışık Güneş'ten gelir.")
  ],
  // level 2: comparing planets with each other (numbers from the cards)
  [
    compare(s => `Welke van deze planeten draait het <b>snelst</b> om zijn eigen as? ${names(s)}`, s => `Bu gezegenlerden hangisi kendi etrafında <b>en hızlı</b> döner? ${namesTr(s)}`,
      b => b.rotH, false, b => b.rot_nl, b => b.rot_tr),
    compare(s => `Welke van deze planeten doet het <b>langst</b> over één rondje om de zon? ${names(s)}`, s => `Bu gezegenlerden hangisinin Güneş etrafındaki turu <b>en uzun</b> sürer? ${namesTr(s)}`,
      b => b.yearD, true, b => b.year_nl, b => b.year_tr),
    compare(s => `Welke van deze planeten is het <b>grootst</b>? ${names(s)}`, s => `Bu gezegenlerden hangisi <b>en büyüktür</b>? ${namesTr(s)}`,
      b => b.size, true, b => `${nl(b.size)} × de aarde`, b => `Dünya'nın ${nl(b.size)} katı (çap)`),
    compare(s => `Welke van deze planeten heeft de <b>meeste</b> manen? ${names(s)}`, s => `Bu gezegenlerden hangisinin <b>en çok</b> uydusu var? ${namesTr(s)}`,
      b => b.moons, true, b => String(b.moons), b => String(b.moons)),
    choice("Welke planeet lijkt qua kleur en grootte het meest op Uranus?", "Renk ve büyüklük bakımından Uranüs'e en çok benzeyen gezegen hangisidir?", "neptunus",
      "Neptunus: ook blauw, en bijna even groot (Uranus 4,0 × de aarde, Neptunus 3,9 ×). Ze heten allebei ijsreus.", "Neptün: o da mavidir ve neredeyse aynı büyüklüktedir (Uranüs Dünya'nın 4,0, Neptün 3,9 katı). İkisine de buz devi denir.",
      P.filter(b => b.id !== "uranus")),
    choice("Welke planeet ligt op zijn kant en rolt zo om de zon?", "Hangi gezegen yan yatmıştır ve Güneş'in etrafında böyle yuvarlanır?", "uranus",
      "Uranus. Zijn as staat bijna plat. Elke pool krijgt daardoor ongeveer 42 jaar zon en dan 42 jaar donker.", "Uranüs. Ekseni neredeyse yatıktır. Bu yüzden her kutup yaklaşık 42 yıl güneş, sonra 42 yıl karanlık görür."),
    choice("Welke planeet zou in een gigantisch bad blijven drijven?", "Hangi gezegen dev bir küvette yüzerdi?", "saturnus",
      "Saturnus: voor zijn grootte is hij lichter dan water (zijn dichtheid is kleiner dan die van water).", "Satürn: büyüklüğüne göre sudan hafiftir (özkütlesi sudan azdır)."),
    MC("Welke planeten zijn <b>rotsplaneten</b> (met een harde grond)?", "Hangi gezegenler <b>kayalık gezegendir</b> (sert zemini olan)?",
      ["Mercurius, Venus, Aarde, Mars", "Merkür, Venüs, Dünya, Mars"], [["Jupiter, Saturnus, Uranus, Neptunus", "Jüpiter, Satürn, Uranüs, Neptün"], ["Aarde, Jupiter, Uranus, Pluto", "Dünya, Jüpiter, Uranüs, Plüton"], ["alleen de aarde", "sadece Dünya"]],
      "De vier binnenste planeten zijn van rots. De vier buitenste zijn reuzen van gas en ijs: daar kun je niet op staan.", "İçteki dört gezegen kayadandır. Dıştaki dördü gaz ve buz devleridir: üzerlerinde duramazsın."),
    choice("Welke planeet draait <b>achteruit</b>, zodat de zon er in het westen opkomt?", "Hangi gezegen <b>ters yöne</b> döner, böylece orada Güneş batıdan doğar?", "venus",
      "Venus. (Uranus draait ook achteruit, maar ligt bovendien op zijn kant.)", "Venüs. (Uranüs de ters döner ama üstelik yan yatmıştır.)", P.filter(b => b.id !== "uranus")),
    choice("Op welke planeet staat de hoogste vulkaan van het zonnestelsel?", "Güneş sisteminin en yüksek yanardağı hangi gezegende?", "mars",
      "Op Mars: Olympus Mons, ruim 20 km hoog. De Mount Everest is bijna 9 km.", "Mars'ta: Olympus Mons, 20 km'den yüksek. Everest Dağı yaklaşık 9 km'dir.")
  ],
  // level 3: tricky questions where the first idea is often wrong
  [
    MC("Mercurius staat het dichtst bij de zon. Is Mercurius ook de <b>heetste</b> planeet?", "Merkür Güneş'e en yakın gezegendir. Merkür <b>en sıcak</b> gezegen midir?",
      ["nee, Venus is heter", "hayır, Venüs daha sıcaktır"], [["ja, want hij is het dichtst bij", "evet, çünkü en yakın o"], ["nee, de aarde is heter", "hayır, Dünya daha sıcaktır"], ["nee, Jupiter is heter", "hayır, Jüpiter daha sıcaktır"]],
      "Venus is gemiddeld 464 °C. Haar dikke wolken houden de warmte vast als een deken. Mercurius heeft bijna geen lucht: overdag 430 °C, maar 's nachts −180 °C.",
      "Venüs ortalama 464 °C'dir. Kalın bulutları ısıyı bir yorgan gibi tutar. Merkür'ün neredeyse havası yoktur: gündüz 430 °C ama gece −180 °C."),
    choice("De grootste planeet draait het snelst om zijn as. Welke planeet is dat?", "En büyük gezegen kendi etrafında en hızlı döner. Bu hangi gezegen?", "jupiter",
      "Jupiter: bijna 10 uur per keer. Groot betekent dus niet langzaam. De kleine planeten Mercurius en Venus draaien juist het langzaamst.",
      "Jüpiter: bir turu 10 saatten biraz az. Yani büyük olmak yavaş olmak demek değil. Küçük gezegenler Merkür ve Venüs ise en yavaş dönenlerdir."),
    MC("Uranus is ongeveer 63 keer zo groot als de aarde. Hoe lang duurt één keer om zijn as?", "Uranüs Dünya'dan yaklaşık 63 kat büyüktür. Kendi etrafında bir turu ne kadar sürer?",
      ["ruim 17 uur, korter dan op aarde", "17 saatten biraz fazla, Dünya'dakinden kısa"], [["63 dagen", "63 gün"], ["precies 24 uur, net als de aarde", "tam 24 saat, Dünya gibi"], ["84 jaar", "84 yıl"]],
      "Ruim 17 uur. Uranus is veel groter, maar draait sneller rond dan de aarde (24 uur). 84 jaar is zijn rondje om de zon.",
      "17 saatten biraz fazla. Uranüs çok daha büyüktür ama Dünya'dan (24 saat) daha hızlı döner. 84 yıl ise Güneş etrafındaki turudur."),
    MC("Op Venus duurt één keer om de as 243 dagen. Een rondje om de zon duurt 225 dagen. Wat is waar?", "Venüs'te kendi etrafında bir tur 243 gün, Güneş etrafında bir tur 225 gün sürer. Hangisi doğru?",
      ["één keer om de as duurt langer dan een jaar", "kendi etrafında bir tur, bir yıldan uzun sürer"], [["een jaar duurt langer dan één keer om de as", "bir yıl, kendi etrafındaki turdan uzun sürer"], ["ze duren even lang", "ikisi aynı sürer"], ["Venus draait niet", "Venüs dönmez"]],
      "243 is meer dan 225. Venus draait zo langzaam dat ze sneller rond de zon is dan rond haar eigen as.", "243, 225'ten büyüktür. Venüs o kadar yavaş döner ki Güneş'in etrafını kendi etrafından daha çabuk dolaşır."),
    () => { const n = ri(2, 3); return Q(`Saturnus doet ongeveer 29 jaar over één rondje om de zon. Hoeveel jaar duren ${n} rondjes?`, `Satürn Güneş'in etrafında bir turu yaklaşık 29 yılda atar. ${n} tur kaç yıl sürer?`,
      29 * n, "jaar", `${n} × 29 = ${29 * n} jaar.`, `${n} × 29 = ${29 * n} yıl.`); },
    () => { const age = ri(8, 12); return Q(`Uranus doet 84 jaar over één rondje om de zon. Jij bent ${age} jaar. Hoeveel jaar moet je nog wachten tot Uranus één rondje verder is dan op de dag dat je geboren werd?`,
      `Uranüs Güneş'in etrafındaki bir turu 84 yılda atar. Sen ${age} yaşındasın. Uranüs'ün, doğduğun günden bu yana bir turu tamamlaması için daha kaç yıl beklemen gerekir?`,
      84 - age, "jaar", `84 − ${age} = ${84 - age} jaar. Dan ben je 84: op Uranus pas 1 jaar oud!`, `84 − ${age} = ${84 - age} yıl. O zaman 84 yaşında olursun: Uranüs'te ise daha 1 yaşında!`); },
    MC("Wat is groter: Pluto of onze maan?", "Hangisi daha büyük: Plüton mu, bizim Ay'ımız mı?", ["onze maan", "bizim Ay'ımız"], [["Pluto", "Plüton"], ["ze zijn precies even groot", "tam olarak aynı büyüklükteler"], ["dat weet niemand", "bunu kimse bilmiyor"]],
      "Onze maan is 0,27 × de aarde, Pluto maar 0,19 ×. Ook daarom heet Pluto nu een dwergplaneet.", "Ay'ımız Dünya'nın 0,27 katı, Plüton ise sadece 0,19 katıdır. Plüton'a bu yüzden de artık cüce gezegen deniyor."),
    MC("Waarom zien we altijd dezelfde kant van de maan?", "Ay'ın neden hep aynı yüzünü görürüz?", ["ze draait één keer om haar as in dezelfde tijd als één rondje om de aarde", "kendi etrafında, Dünya'nın etrafında bir tur attığı sürede bir kez döner"],
      [["de maan draait helemaal niet", "Ay hiç dönmez"], ["de achterkant is altijd donker", "arka yüzü hep karanlıktır"], ["de aarde draait niet", "Dünya dönmez"]],
      "Allebei 27 dagen. Zo blijft steeds dezelfde kant naar ons gekeerd. De achterkant krijgt wel zon, wij zien hem alleen nooit.", "İkisi de 27 gün. Böylece hep aynı yüzü bize dönük kalır. Arka yüzü de güneş alır, sadece biz onu hiç görmeyiz."),
    choice("Op welke planeet waaien de hardste winden, ongeveer 2000 km per uur?", "Saatte yaklaşık 2000 km ile en sert rüzgârlar hangi gezegende eser?", "neptunus",
      "Neptunus, de verste planeet. Dat is sneller dan een straaljager.", "En uzak gezegen Neptün. Bu bir jet uçağından hızlıdır."),
    () => { const m = ri(1, 4) * 8; return Q(`Licht van de zon doet ongeveer 8 minuten over de reis naar de aarde. Hoeveel keer heen en weer kan het licht in ${m} minuten?`, `Güneş ışığı Dünya'ya yaklaşık 8 dakikada ulaşır. Işık ${m} dakikada kaç kez bu yolu gidebilir?`,
      m / 8, "keer", `${m} : 8 = ${m / 8}.`, `${m} : 8 = ${m / 8}.`); }
  ]
];

// Day and night, year, seasons, Moon phases (moved here from the old zonnestelsel topic, plus a few new ones)
H_GEN.seizoenen = [
  [
    MC("Waardoor is het dag en nacht?", "Gece ve gündüz neden olur?", ["de aarde draait om haar eigen as", "Dünya kendi ekseni etrafında döner"], [["de zon draait om de aarde", "Güneş Dünya'nın etrafında döner"], ["de maan schuift voor de zon", "Ay Güneş'in önüne geçer"], ["de zon gaat 's nachts uit", "Güneş gece söner"]],
      "De aarde draait in 24 uur één keer rond. De kant die naar de zon is gekeerd heeft dag.", "Dünya 24 saatte bir kez döner. Güneş'e bakan tarafta gündüz olur."),
    MC("Hoe lang doet de aarde over één rondje om de zon?", "Dünya'nın Güneş etrafında bir tur atması ne kadar sürer?", ["een jaar", "bir yıl"], [["een dag", "bir gün"], ["een maand", "bir ay"], ["een week", "bir hafta"]],
      "Eén rondje om de zon duurt ongeveer 365 dagen: een jaar.", "Güneş etrafında bir tur yaklaşık 365 gün sürer: bir yıl."),
    MC("Welke vier seizoenen zijn er?", "Hangi dört mevsim vardır?", ["lente, zomer, herfst, winter", "ilkbahar, yaz, sonbahar, kış"], [["dag, nacht, ochtend, avond", "gündüz, gece, sabah, akşam"], ["januari, april, juli, oktober", "ocak, nisan, temmuz, ekim"], ["regen, zon, wind, sneeuw", "yağmur, güneş, rüzgâr, kar"]],
      "Na de winter komt de lente, dan de zomer, dan de herfst.", "Kıştan sonra ilkbahar, sonra yaz, sonra sonbahar gelir.")
  ],
  [
    MC("Waardoor hebben we zomer en winter?", "Yaz ve kış neden olur?", ["de as van de aarde staat scheef", "Dünya'nın ekseni eğiktir"], [["in de zomer staat de aarde dichter bij de zon", "yazın Dünya Güneş'e daha yakındır"], ["de zon brandt in de zomer harder", "Güneş yazın daha güçlü yanar"], ["de wolken houden in de winter de warmte tegen", "bulutlar kışın ısıyı engeller"]],
      "Door de scheve as krijgt het noorden in juni meer en langer zonlicht dan in december. De afstand tot de zon is niet de oorzaak.", "Eğik eksen yüzünden kuzey yarım küre haziranda aralığa göre daha çok ve daha uzun süre güneş alır. Nedeni Güneş'e uzaklık değildir."),
    MC("Waarom zien we de maan soms rond en soms als een sikkel?", "Ay'ı neden bazen yuvarlak, bazen hilal şeklinde görürüz?", ["we zien steeds een ander deel van de verlichte helft", "aydınlık yarısının her seferinde farklı bir kısmını görürüz"], [["de maan wordt echt kleiner en groter", "Ay gerçekten küçülüp büyür"], ["de aarde staat ervoor", "Dünya önüne geçer"], ["wolken bedekken een stuk", "bulutlar bir kısmını kapatır"]],
      "De zon verlicht altijd de helft van de maan. De maan draait om de aarde, dus wij kijken er steeds anders tegenaan.", "Güneş her zaman Ay'ın yarısını aydınlatır. Ay Dünya'nın etrafında döndüğü için ona her seferinde farklı açıdan bakarız."),
    MC("In december is het in Nederland winter. Wat is het dan in Australië?", "Aralıkta Hollanda'da kıştır. O zaman Avustralya'da hangi mevsimdir?", ["zomer", "yaz"], [["ook winter", "yine kış"], ["herfst", "sonbahar"], ["daar zijn geen seizoenen", "orada mevsim yoktur"]],
      "Australië ligt op het zuidelijk halfrond. Als het noorden van de zon af helt, helt het zuiden ernaartoe.", "Avustralya güney yarım küresindedir. Kuzey Güneş'ten uzağa eğildiğinde güney ona doğru eğilir."),
    MC("Wanneer is in Nederland de langste dag?", "Hollanda'da en uzun gün ne zamandır?", ["rond 21 juni", "21 Haziran civarı"], [["rond 21 december", "21 Aralık civarı"], ["op 1 januari", "1 Ocak'ta"], ["alle dagen zijn even lang", "bütün günler aynı uzunluktadır"]],
      "Rond 21 juni helt het noorden het meest naar de zon. Rond 21 december is de kortste dag.", "21 Haziran civarı kuzey Güneş'e en çok eğiktir. En kısa gün 21 Aralık civarıdır.")
  ],
  [
    () => { const n = ri(2, 9); return Q(`De aarde draait in 24 uur één keer om haar as. Hoeveel uur duurt het voordat ze ${n} keer is rondgedraaid?`, `Dünya kendi ekseni etrafında 24 saatte bir kez döner. ${n} kez dönmesi kaç saat sürer?`, 24 * n, "uur", `${n} × 24 = ${24 * n} uur (${n} dagen).`, `${n} × 24 = ${24 * n} saat (${n} gün).`); },
    MC("In januari staat de aarde het dichtst bij de zon. Waarom is het dan toch winter in Nederland?", "Dünya Güneş'e en çok ocakta yaklaşır. Yine de Hollanda'da neden kıştır?",
      ["het noorden helt dan van de zon af", "kuzey o zaman Güneş'ten uzağa eğiktir"], [["de zon is in januari kleiner", "Güneş ocakta daha küçüktür"], ["de maan staat voor de zon", "Ay Güneş'in önündedir"], ["het waait meer", "daha çok rüzgâr eser"]],
      "De afstand maakt weinig uit. De scheve as bepaalt hoe hoog de zon staat en hoe lang ze schijnt.", "Uzaklık pek fark etmez. Güneş'in ne kadar yüksekte duracağını ve ne kadar süre parlayacağını eğik eksen belirler."),
    MC("Waarom is er om de vier jaar een 29 februari?", "Neden dört yılda bir 29 Şubat vardır?", ["een rondje om de zon duurt iets meer dan 365 dagen", "Güneş etrafındaki tur 365 günden biraz fazla sürer"], [["februari is anders te kort", "yoksa şubat çok kısa kalır"], ["de maan draait dan sneller", "Ay o zaman daha hızlı döner"], ["dat is zomaar afgesproken", "öylesine kararlaştırılmış"]],
      "Een jaar is ongeveer 365 dagen en 6 uur. Vier keer 6 uur is 24 uur: één extra dag.", "Bir yıl yaklaşık 365 gün 6 saattir. Dört kere 6 saat 24 saat eder: fazladan bir gün."),
    () => { const m = ri(2, 6) * 6; return Q(`Op de maan weegt alles 6 keer zo weinig als op aarde. Een rugzak weegt op aarde ${m} kg op de weegschaal. Wat geeft de weegschaal op de maan aan?`, `Ay'da her şey Dünya'dakinin 6'da biri kadar ağırdır. Bir sırt çantası Dünya'da tartıda ${m} kg geliyor. Tartı Ay'da kaç kg gösterir?`, m / 6, "kg", `${m} : 6 = ${m / 6}.`, `${m} : 6 = ${m / 6}.`); }
  ]
];

// ---------------------------------------------------------------- theory
export const H_THEORY = {
  zonnestelsel: [
    { nl: "De <b>zon</b> is een ster. Er draaien <b>8 planeten</b> omheen, op volgorde: Mercurius, Venus, Aarde, Mars, Jupiter, Saturnus, Uranus, Neptunus.<br>De eerste vier zijn <b>rotsplaneten</b>: klein, met een harde grond. De laatste vier zijn <b>reuzen</b>: Jupiter en Saturnus van gas, Uranus en Neptunus van gas en ijs. Op een reus kun je niet staan.<br>De <b>maan</b> draait om de aarde. <b>Pluto</b> heet sinds 2006 een dwergplaneet.",
      tr: "<b>Güneş</b> bir yıldızdır. Etrafında sırasıyla <b>8 gezegen</b> döner: Merkür, Venüs, Dünya, Mars, Jüpiter, Satürn, Uranüs, Neptün.<br>İlk dördü <b>kayalık gezegenlerdir</b>: küçüktürler ve sert bir zeminleri vardır. Son dördü <b>devlerdir</b>: Jüpiter ve Satürn gazdan, Uranüs ve Neptün gaz ve buzdan. Bir devin üzerinde duramazsın.<br><b>Ay</b> Dünya'nın etrafında döner. <b>Plüton</b>'a 2006'dan beri cüce gezegen deniyor." },
    { nl: "Twee soorten draaien:<br><b>Om de eigen as</b>, als een tol: dat geeft dag en nacht. Op aarde duurt dat 24 uur.<br><b>Rondje om de zon</b>: dat is een jaar. Hoe verder weg, hoe langer het rondje: Mercurius 88 dagen, Neptunus 165 jaar.<br>Let op: groot is niet langzaam! De reuzen draaien juist het snelst om hun as.",
      tr: "İki çeşit dönme vardır:<br><b>Kendi ekseni etrafında</b>, bir topaç gibi: gece ve gündüzü bu yapar. Dünya'da 24 saat sürer.<br><b>Güneş'in etrafında bir tur</b>: bu bir yıldır. Ne kadar uzaksa tur o kadar uzun sürer: Merkür 88 gün, Neptün 165 yıl.<br>Dikkat: büyük demek yavaş demek değil! Devler kendi etrafında en hızlı dönenlerdir." },
    { eg: true, nl: "<b>Hoe groot?</b> Stel dat de zon een voetbal is. Dan is de aarde een peperkorrel op ongeveer 25 meter afstand, en Jupiter een knikker op ruim 100 meter.<br><b>Hoe ver?</b> Licht is het snelste wat er is. Toch doet het licht van de zon er ongeveer 8 minuten over om bij ons te komen.<br><b>Zelf kijken</b>: Venus is vaak 's avonds of 's ochtends vroeg te zien als een heel felle 'ster'. Dat is geen ster, maar een planeet.",
      tr: "<b>Ne kadar büyük?</b> Güneş bir futbol topu olsaydı, Dünya yaklaşık 25 metre ötede bir karabiber tanesi, Jüpiter de 100 metreden uzakta bir bilye olurdu.<br><b>Ne kadar uzak?</b> Işık var olan en hızlı şeydir. Yine de Güneş'in ışığı bize yaklaşık 8 dakikada ulaşır.<br><b>Kendin bak</b>: Venüs çoğu zaman akşam ya da sabah erkenden çok parlak bir 'yıldız' gibi görünür. O bir yıldız değil, bir gezegendir." }
  ],
  seizoenen: [
    { nl: "<b>Dag en nacht</b>: de aarde draait in 24 uur één keer om haar as, als een tol. De kant naar de zon heeft dag, de andere kant nacht.<br><b>Jaar</b>: de aarde draait in ongeveer 365 dagen één keer om de zon.<br><b>Seizoenen</b>: de as van de aarde staat <b>scheef</b>. In juni helt het noorden naar de zon: de zon staat hoog en schijnt lang, dus zomer. In december helt het noorden van de zon af: winter. Niet de afstand tot de zon, maar de scheve as maakt het verschil.",
      tr: "<b>Gece ve gündüz</b>: Dünya 24 saatte kendi ekseni etrafında bir topaç gibi bir kez döner. Güneş'e bakan taraf gündüz, öbür taraf gecedir.<br><b>Yıl</b>: Dünya yaklaşık 365 günde Güneş'in etrafında bir kez döner.<br><b>Mevsimler</b>: Dünya'nın ekseni <b>eğiktir</b>. Haziranda kuzey Güneş'e doğru eğilir: Güneş yüksekte durur ve uzun süre parlar, yani yaz olur. Aralıkta kuzey Güneş'ten uzağa eğilir: kış. Farkı Güneş'e uzaklık değil, eğik eksen yapar." },
    { nl: "<b>De maan</b> geeft zelf geen licht: de zon verlicht altijd de helft. De maan draait in ongeveer een maand om de aarde, dus we zien steeds een ander stuk van die verlichte helft: nieuwe maan, sikkel, halve maan, volle maan, en weer terug.",
      tr: "<b>Ay</b> kendi ışığını vermez: Güneş hep yarısını aydınlatır. Ay yaklaşık bir ayda Dünya'nın etrafında döner, bu yüzden o aydınlık yarının her seferinde başka bir parçasını görürüz: yeni ay, hilal, yarım ay, dolunay ve tekrar geri." },
    { eg: true, nl: "<b>Proefje</b>: houd een zaklamp vast (de zon) en draai langzaam rond met een sinaasappel (de aarde) die een beetje scheef staat. Je ziet dat het licht de ene keer het bovenste stuk recht raakt en de andere keer het onderste.<br><b>Zomer en winter</b>: in december is het in Nederland winter en in Australië zomer, op dezelfde dag. Daar vieren ze kerst soms op het strand.",
      tr: "<b>Deney</b>: bir el feneri (Güneş) tut ve biraz eğik duran bir portakalla (Dünya) yavaşça etrafında dön. Işığın bir seferinde üst kısma, bir seferinde alt kısma dik geldiğini görürsün.<br><b>Yaz ve kış</b>: aralıkta aynı gün Hollanda'da kış, Avustralya'da yazdır. Orada Noel bazen plajda kutlanır." }
  ]
};

export const H_WORDS = {
  zonnestelsel: [["zon", "Güneş"], ["ster", "yıldız"], ["planeet", "gezegen"], ["dwergplaneet", "cüce gezegen"], ["maan", "Ay / uydu"], ["baan", "yörünge"], ["as", "eksen"], ["ring", "halka"], ["gasreus", "gaz devi"], ["krater", "krater"], ["ruimte", "uzay"], ["vulkaan", "yanardağ"]],
  seizoenen: [["dag en nacht", "gece ve gündüz"], ["as", "eksen"], ["scheef", "eğik"], ["seizoen", "mevsim"], ["lente", "ilkbahar"], ["zomer", "yaz"], ["herfst", "sonbahar"], ["winter", "kış"], ["volle maan", "dolunay"], ["sikkel", "hilal"], ["halfrond", "yarım küre"]]
};
