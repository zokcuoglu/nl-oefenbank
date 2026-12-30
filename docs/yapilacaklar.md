# Yapılacaklar

Açık işlerin tek listesi. Yeni bir iş çıkınca buraya eklenir, bitince "Bitenler" bölümüne taşınır (tarih ve PR ile).
Önem: **Yüksek** = yakında bir şeyi bozuyor ya da sınavdan / bir tarihten önce lazım · **Orta** = sitenin tutarlılığı veya kullanışlılığı için gerekli · **Düşük** = olsa iyi olur.

Son güncelleme: 2026-12-30

## Senin yapacakların (sitede ya da Firebase'de elle)

| Önem | İş | Not |
|---|---|---|
| Yüksek | Resmî sınav rehberini gerçek hesapla bir kez dene: metin metin çöz, not görünüyor mu, "Raporu kopyala" çalışıyor mu | Sayfa sadece sahte girişle denendi. |
| Orta | Admin → İçerik: "Het zonnestelsel" ve yeni "Dag, nacht en seizoenen" konularını öğrencilere aç | İkisi de gizli başlar; yönetici olarak sen zaten görürsün. Güneş sistemi artık groep 5-6 ek konularında. |
| Orta | Admin → İçerik → Türkçe kitaplar: Erdem okudukça 4-10. bölümleri, bitince “Deyimler 2” ve “Bütün kitap” testlerini öğrencilere aç | Hepsi kapalı başlar; yetişkinler özetleri ve cevapları zaten görür. |
| Düşük | GitHub'daki eski dalları sil (şu an 63 dal) | Zararsız; Claude buradan silemiyor. |

## E-posta

| Önem | İş | Not |
|---|---|---|
| Düşük | "Haftanın Hollandacası" içeriği 11 Mart 2027'de bitiyor (17 hafta) | Yeni haftalar `data/weekbrief.json` → `weken`. |
| Düşük | Mail cevaplarının takibi (IMAP) | Ertelendi. |
| Düşük | "Kelime incelemesi" listesi 9 Mart 2027'de bitiyor | `data/woordstudie.json`; perşembe mailinin kelime bölümü de buradan geliyor. |

## Kelimeler ve tutarlılık

| Önem | İş | Not |
|---|---|---|
| Düşük | Haberlerin altındaki 999 kelimeden 509'unun kelime sayfası yok, onlar linksiz | Kaynağa (`woorden.csv`) eklenince link kendiliğinden gelir (`build_gloss.py` sayıyor). |
| Düşük | 64 hazır cümle ve 26 dilbilgisi yapısında Hollandaca açıklama yok | Cümlelerde pek gerekmiyor. |
| Düşük | Kelime sayfasına Van Dale linki | Ücretsiz sayfanın adresi doğrulanamadı; doğrulanmadan eklenmeyecek. |

## Site özellikleri

| Önem | İş | Not |
|---|---|---|
| Orta | Sınıflar: öğretmen sınıf açar, sınıftakiler birbirinin özetini görür | Profilde ve yönetimde "yakında" yazıyor. |
| Düşük | Voetbalwoorden: futbol deyimleri için sitede örnek metin (haber/lezen) | Deyimlerin çoğu şimdilik sadece kendi sayfasında geçiyor. |
| Düşük | Spreken konu anlatımı (dil eylemleri, kalıp cümleler, tuzaklar) | Spreken şimdilik duraklatıldı; ne kadarının yapıldığı kontrol edilecek. |

## Bitenler

| Tarih | İş | PR |
|---|---|---|
| 2026-12-30 | Göster Kendini: genel kültür, coğrafya ve Hollanda da %20 kolay, %30 orta, %50 zor (100 yeni soru); KNM sınavdaki konu ağırlığında (`karisim` in `data/canli.json`) | #111 |
| 2026-12-30 | Göster Kendini: Osmanlıca zorlaştı (74 yeni soru, zor: 3 seviyesi, oyunun yarısı zor; `karisim` in `data/canli.json`) | #110 |
| 2026-12-29 | Bulmacalarda cevabı ele veren ipuçları: 100’den fazla ipucu yeniden yazıldı (`scripts/content/puzzel_hints.txt`), cevap başka bir kelimenin ipucunda geçmiyor (`noLeak`), yeni kelimeler otomatik kontrol ediliyor | #109 |
| 2026-12-29 | Göster Kendini: soru bütün telefonlarda aynı anda açılıyor (hazır bildirimi, ortak saat, takılan bağlantı için ikinci yol) | esit-baslama PR |
| 2026-12-28 | Göster Kendini (canlı yarışma): kurallar yayınlandı ve gerçek telefonlarla denendi; ara sıralama; konular: Coğrafya, Hollanda bilgisi, Osmanlıca kelimeler, KNM, Sokak Kedisi Çerez | #102 ve sonraki PR |
| 2026-12-28 | Kapatılan oyunlar eski linkle de açılmıyor; admin bir çocuğa sadece seçtiği bölümleri açabiliyor (Yönetim → İçerik → Çocuğa özel; `js/toegang.js`) | #105 |
| 2026-12-28 | Türkçe kitaplar bölümü (Sokak Kedisi Çerez, 1-3. bölüm); `firestore.rules` Firebase’de yayınlandı | #94 |
| 2026-12-28 | Vreemde talen: SVG bayraklar (`icons/vlaggen/`), dil başına renk, 20 kısa cümle, testte üç soru tipi (anlam, çeviri, dinleme), “Land en cultuur” (50 soru, `data/talen-cultuur.json`) | #95 |
| 2026-12-24 | Profil: üç sekme, hemen kayıt, “Biraz daha çalış”; Yönetim: kutular ilgili yere götürüyor, tekrar eden bölümler kalktı | #93 |
| 2026-12-24 | 654 Hollandaca açıklama; Taalpuzzel’e 25 Aralık’tan itibaren yaklaşık 180 yeni kelime | #93 |
| 2026-12-24 | Haber sözlük satırları kelime sayfalarına bağlı; öğrenci başka groep’un sayfasını linkle açamıyor; perşembe maili 8 hafta uzadı; Vreemde talen 4 yeni konu | #93 |
| 2026-12-24 | Oyun standartları: bütün yarışmalarda aynı istatistik kutusu + “En çok zorlandıkların”; Woordle’da bugünkü cevap açık; kruiswoord/paspuzzel/kriskras/woordzoeker’da “Stop” düğmesi ve açıklamalı kelime listesi (`slimspel/js/uitleg.js`) | #92 |
| 2026-12-24 | Oyun saati: genel açma/kapama kutusu kalktı; admin ve veli bir çocuk için sadece o günü erken açıyor / geç bırakıyor, 00:00’da sıfırlanıyor (`slimspel/js/speelregels.js`) | #91 |
| 2026-12-24 | Bütün sayfalarda yol çubuğu (`js/kruimel.js`, site ağacı orada; eksik sayfada build durur); Slimspel’de Profil ve Yönetim linki | #91 |
| 2026-12-24 | Admin → İçerik yenilendi: dört liste, arama ve filtre, düğmeye basınca hemen kayıt | #91 |
| 2026-12-24 | Oyun saati sınırı admin sayfasından açılıp kapanıyor; okul tatilleri (regio Midden, 2028 yazına kadar) ve resmî tatiller hafta sonu gibi 09:00–19:30 (`slimspel/js/vakanties.js`) | #89 |
| 2026-12-24 | Okul ajandası (tatil günleri, bugün geçerli saat) admin sayfasında görünüyor; meivakantie 2027 iki hafta (9 Mayıs’a kadar) | #90 |
| 2026-12-22 | Taalpuzzel: çocuklar için NL-NL bulmaca (`slimspel/kruiswoord/?thema=school`, kelimeler `build_taalpuzzel.py` ile havuzdan); sudoku groep 5+ için 6×6 ve 9×9, kolay ve orta | #86 |
| 2026-12-22 | Taalpuzzel: her kelimenin artık boşluklu cümlesi var (323 yeni cümle, `scripts/content/taalpuzzel_zinnen.txt`) | #87 |
| 2026-12-22 | Kriskras, Woordzoeker (futbol dahil) ve 4×4 sudoku sadece groep 5 ve üstü çocuklarda kapalı; groep 1-4 ve yetişkinlerde açık (`max_groep` katalogda, `olderChild` `slimspel/js/core.js`’de) | #85, #88 |
| 2026-12-22 | Paspuzzel: yanlış yere yazılan liste kelimesi artık yeşil olup kilitlenmiyor (`slimspel/js/plaatsen.js`) | #84 |
| 2026-12-14 | Yetişkin ana sayfası sade: hoş geldin kutusu ve hızlı linkler kalktı; öğrenci bölümü ve Slimspel ayrı “Okul ve Slimspel” sekmesinde (`#okul`) | #81 |
| 2026-12-14 | Vreemde talen (sadece öğrenciler, groep 5–8): İngilizce, İspanyolca, Almanca A0–A1, 7 konu, sesli kartlar / eşleştirme / test (`talen/`, `data/talen.json`); çocuk ana sayfasında karşılama şeridi, güncel tema ve simgeli ders başlıkları | #80 |
| 2026-12-14 | Çocuk ana sayfası: dikey, renkli kartlar ve simgeler (`icon` katalogda) | #79 |
| 2026-12-14 | Voetbal: futbol kelimeleriyle günlük kruiswoord ve woordzoeker (`?thema=voetbal`, `data/voetbal-puzzel.json`, ipucu Hollandaca açıklama); Aston Villa–PSG maçından 11 kelime | #79 |
| 2026-12-14 | Tema yapısı: Nacht cümle testi ortak motora taşındı, tema sayfasının içinde (`data/thema-toetsen.json`); eski adres yönlendiriyor; Weer/Nacht sayfası yetişkinde site yazı tipiyle | #79 |
| 2026-12-10 | Site düzeni: ana sayfada “Kelimeler ve temalar” bölümü, Temalar sayfası (Nacht, Weer, Voetbal; güncel tema üstte, çocuk/yetişkin yazı tipi); “Geçtiği yerler” linkleri hedefte kelimeyi işaretleyip kaydırıyor (`js/hl.js`); kartlarda ve sonuç listesinde kelime sayfası linki; tema sayfalarında “← Temalar” | #73 |
| 2026-12-09 | Voetbalwoorden temanın içinde sınav: üç seviye (anlam, cümle, zor kalıplar), ortak sınav motoru `js/themaquiz.js`; yetişkin hesabında sitenin yazı tipleri, çocukta Fredoka/Andika | #72 |
| 2026-12-09 | Voetbalwoorden: maç yorumundan 17 yeni kelime ve deyim (aflossen, invallen, uithalen …), çok anlamlı kelimelerde diğer anlamlar, sayfanın sonunda üç kısa maç yorumu metni | #71 |
| 2026-12-07 | E-postalar sadeleşti: herkese pazartesi haber ve perşembe tek mail (kelime incelemesi içinde); günlük hatırlatma ve haftalık özet isteğe bağlı (herkeste bir kez kapatıldı); Lezen ve salı mailleri kaldırıldı | #68 |
| 2026-12-05 | Thema Nacht siteye taşındı (30 kelime havuzda, kartlar + cümle testi `kids/g5/nacht.html`); Weer sayfasına gökyüzü ve şimşek; Voetbalwoorden futbol sahası temasıyla, 10 deyim daha | #67 |
| 2026-12-05 | Voetbalwoorden sayfası: 6 bölüm, 106 kelime ve deyim (93 yeni), her kelimenin kendi sayfası, kart çevirme ve eşleştirme | #66 |
| 2026-11-30 | Perşembe mailinde "Sitede yeni" sırayla: her mailde en eski 3 satır, sığmayanlar sonraki maillere kalıyor; 14 Ocak haftası "bitmek" dersiyle eklendi | #62 |
| 2026-11-29 | Kelime sayfaları NT2 sözlüğü düzeninde; resmî sınav notlarındaki 222 kelimenin hepsinin sayfası; notlar haritalı ve soru soru | #58, #59 |
| 2026-11-29 | Resmî sınav rehberi: metin metin çözme, kayıtlı sonuçlar, AI raporu, ana sayfa kartı | #57 |
| 2026-11-24 | "Sitede yeni" güncelleme kuralı (`CLAUDE.md`) | #52 |
