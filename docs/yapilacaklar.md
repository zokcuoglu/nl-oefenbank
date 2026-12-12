# Yapılacaklar

Açık işlerin tek listesi. Yeni bir iş çıkınca buraya eklenir, bitince "Bitenler" bölümüne taşınır (tarih ve PR ile).
Önem: **Yüksek** = yakında bir şeyi bozuyor ya da sınavdan / bir tarihten önce lazım · **Orta** = sitenin tutarlılığı veya kullanışlılığı için gerekli · **Düşük** = olsa iyi olur.

Son güncelleme: 2026-12-12

## Senin yapacakların (sitede ya da Firebase'de elle)

| Önem | İş | Not |
|---|---|---|
| Yüksek | `firestore.rules` dosyasının son hâlini Firebase Console → Firestore → Rules'a yapıştırıp **Publish** | Birçok sohbette "bekliyor" kaldı (veli bölümü, oyun sonuçları, kelime sayacı, istek kutusu). Yapıldıysa bu satırı sil. |
| Yüksek | Resmî sınav rehberini gerçek hesapla bir kez dene: metin metin çöz, not görünüyor mu, "Raporu kopyala" çalışıyor mu | Sınav 1 Aralık. Sayfa sadece sahte girişle denendi. |
| Orta | Admin → İçerik: "Het zonnestelsel" ve yeni "Dag, nacht en seizoenen" konularını öğrencilere aç | İkisi de gizli başlar; yönetici olarak sen zaten görürsün. Güneş sistemi artık groep 5-6 ek konularında. |
| Orta | Admin → İçerik → "Spelletjes": öğretici olmayan oyunların işaretini kaldırıp Kaydet | Kapatılan oyun çocuk ana sayfasında ve Slimspel ana sayfasında görünmez. |
| Düşük | GitHub'daki eski dalları sil (şu an 63 dal) | Zararsız; Claude buradan silemiyor. |

## E-posta

| Önem | İş | Not |
|---|---|---|
| Orta | "Haftanın Hollandacası" içeriği 14 Ocak 2027'de bitiyor (9 hafta) | Yeni haftalar `data/weekbrief.json` → `weken`. Liste bitince sadece admine uyarı gidiyor. |
| Düşük | Mail cevaplarının takibi (IMAP) | Ertelendi. |
| Düşük | "Kelime incelemesi" listesi 9 Mart 2027'de bitiyor | `data/woordstudie.json`; perşembe mailinin kelime bölümü de buradan geliyor. |

## Kelimeler ve tutarlılık

| Önem | İş | Not |
|---|---|---|
| Orta | 967 kelime sayfasında Hollandaca açıklama (NT2 sözlüğü kutusu) yok | Kaynak: `woorden.csv` / `uitdrukkingen.csv` → `definitie`. Partiler hâlinde, sınavdan sonra. |
| Orta | Haber metinlerinin altındaki sözlük satırları (gloss) kelime sayfalarına bağlı değil | Bir kısmı kelime kaynağında yok; önce kaynağa eklenmeli. `nieuws/index.html` (gloss). |
| Düşük | Kelime sayfasına Van Dale linki | Ücretsiz sayfanın adresi doğrulanamadı; doğrulanmadan eklenmeyecek. |

## Site özellikleri

| Önem | İş | Not |
|---|---|---|
| Orta | Öğrenci hesabı başka bir groep'un sayfasını doğrudan linkle açabiliyor mu? Gerekirse kilitle | Ana sayfada sadece kendi groep'u görünüyor; doğrudan adres kontrolü sohbette cevapsız kaldı. Önce kontrol edilecek. |
| Orta | Sınıflar: öğretmen sınıf açar, sınıftakiler birbirinin özetini görür | Profilde ve yönetimde "yakında" yazıyor. |
| Düşük | Voetbalwoorden: futbol deyimleri için sitede örnek metin (haber/lezen) | Deyimlerin çoğu şimdilik sadece kendi sayfasında geçiyor. |
| Orta | Tema yapısı: Weer ve Nacht (ve sonra Werk) Voetbal gibi tek tema sayfasına taşınacak (çocuk/yetişkin yazı tipi, test sayfanın içinde) | Şimdilik Temalar sayfası (`temalar/`) üç temayı tek yerde topluyor, eski sayfalar duruyor. Nacht cümle testi `js/themaquiz.js` motoruna taşınmalı. Eski adresler çalışmaya devam etmeli. |
| Orta | Voetbal: çapraz bulmaca ve kelime avı (motorlar `slimspel/` içinde hazır) | Zana'ya sorulacak: bulmaca ipucu Hollandaca açıklama mı, Türkçe anlam mı? |
| Düşük | Voetbal: Aston Villa–PSG maçından kelimeler | uitbraak, afleggen, ingreep / tussenkomst, kappen, appelleren, inzet, het blok, de routinier, raakelings, de marges. |
| Düşük | Yabancı diller (beklemede): İngilizce ve İspanyolca A0–A1, biraz Almanca | Sadece öğrenciler, groep 5 ve üstü. Ana sayfada Taal'ın yanında ayrı blok ("Vreemde talen"). Zana şimdilik beklemeye aldı (2026-12-12); başlamadan önce plan onaylanacak. |
| Düşük | Spreken konu anlatımı (dil eylemleri, kalıp cümleler, tuzaklar) | Spreken şimdilik duraklatıldı; ne kadarının yapıldığı kontrol edilecek. |

## Bitenler

| Tarih | İş | PR |
|---|---|---|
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
