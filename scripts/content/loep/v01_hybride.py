"""Video 1: Zijn wij klaar voor de hybride oorlog? (LUBACH, 23:11, six parts + a closing song).
Written from the Dutch subtitles of the video, retold in our own words; the subtitles themselves are not stored here.
The show is satire with an opinion, so claims are written as what the presenter or the programme says ("volgens ...").
Private people in the clips are not named. The closing song (from 19:34) has no text here.
Part questions: 5 per part (2 begrip, 1 woorden, 1 uitdrukkingen, 1 grammatica). The final test ("toets") has 12 own
questions; the page adds 8 review questions from the parts.
"""

def mc(id, niveau, cat, vraag, opties, uitleg, juist=0):
    return {"id": id, "type": "mc", "niveau": niveau, "cat": cat, "vraag": vraag, "opties": opties, "juist": juist, "uitleg": uitleg}

def gap(id, niveau, cat, vraag, opties, uitleg):
    return {**mc(id, niveau, cat, vraag, opties, uitleg), "type": "gap"}

def tf(id, niveau, vraag, waar, uitleg):
    return {**mc(id, niveau, "begrip", vraag, ["Waar", "Niet waar"], uitleg, 0 if waar else 1), "type": "tf"}


ITEM = {
    "id": "hybride-oorlog",
    "nr": 1,
    "titel": "Zijn wij klaar voor de hybride oorlog?",
    "titel_tr": "Hibrit savaşa hazır mıyız?",
    "bron": "LUBACH",
    "video_url": "https://www.youtube.com/watch?v=Icr5PnyEfZ4",
    "duur": 1391,
    "niveau_video": "B2–C1",
    "niveau_uitleg": "Arjen Lubach hızlı konuşuyor, araya espri ve kelime oyunu sıkıştırıyor; bu yüzden video B2–C1. Konu ise örneklerle anlatıldığı için bölüm bölüm takip edilebilir.",
    "let_op": "Bu bir mizah programı (satire): haberleri şakayla ve kendi görüşüyle anlatıyor. Metinlerde bunlar “volgens Lubach” diye, programın söylediği şekliyle geçiyor. Dil yer yer kaba olabilir.",
    "slot": "19:34'ten sonrası kapanış şarkısı ve oom Oscar skeci. Orayı metin yapmadık, keyif için izle.",

    "delen": [
        # ------------------------------------------------------------------ 1
        {
            "titel": "Wat is een hybride oorlog?", "titel_tr": "Hibrit savaş nedir?", "start": 0, "end": 171,
            "luister": "Normal savaştan farkı ne? Hangi üç örneği sayıyor?",
            "a0": """Dit is Arjen. Hij praat op <strong>tv</strong>.

Hij praat over <strong>oorlog</strong>. Het is geen gewone oorlog.

Er zijn niet veel soldaten. Er zijn wel hackers. Er is nep <strong>nieuws</strong>.

Dat is niet goed.""",
            "gloss_a0": "praten over = hakkında konuşmak • de oorlog = savaş • gewoon = normal, sıradan • geen = değil, hiç • de soldaat = asker • de hacker = hacker • nep = sahte • het nieuws = haber",
            "a1": """Arjen Lubach maakt een programma op tv. Vandaag praat hij over een <strong>hybride oorlog</strong>.

Dat is een andere soort oorlog. Een land stuurt niet alleen soldaten. Het maakt ook computers kapot of het vertelt <strong>nepnieuws</strong>.

Arjen zegt: Rusland doet dit al jaren in Europa. Er was bijvoorbeeld een brand in een groot gebouw in Polen.

Het wordt steeds erger.""",
            "gloss_a1": "het programma = program • de soort = tür • sturen = göndermek • kapotmaken = bozmak • het nepnieuws = sahte haber • al jaren = yıllardır • de brand = yangın • het gebouw = bina • steeds erger = gittikçe daha kötü",
            "a2": """Het is de laatste uitzending van het jaar. Arjen Lubach wil het hebben over iets belangrijks: de <strong>hybride oorlog</strong>.

In zo'n oorlog gebruikt een land niet alleen wapens. Het gebruikt ook andere <strong>middelen</strong>: <strong>sabotage</strong>, hacks en <strong>nepnieuws</strong>. Volgens Lubach voert Rusland al jaren zo'n oorlog tegen Europa.

Hij laat voorbeelden zien. Er zat een bom in een pakketje. In Warschau was een grote brand. En in Litouwen was er een <strong>aanslag</strong> op een IKEA.

Dit zijn geen wilde verhalen, zegt Lubach. Er zijn mensen opgepakt en de politie heeft hun telefoons bekeken.""",
            "gloss_a2": "de uitzending = yayın • het hebben over = -den söz etmek • het wapen = silah • het middel = araç, yol • de sabotage = sabotaj • een oorlog voeren = savaş yürütmek • het pakketje = küçük paket • de aanslag = saldırı, suikast • oppakken = (polis) yakalamak",
            "b1": """In de laatste uitzending van het jaar heeft Arjen Lubach het over een serieus onderwerp: de <strong>hybride oorlog</strong>. Dat is een oorlog waarin zowel militaire als niet-militaire <strong>middelen</strong> worden gebruikt, zoals <strong>sabotage</strong>, hacks en <strong>nepnieuws</strong>.

Die oorlog is al jaren <strong>aan de gang</strong>, zegt hij, en het wordt steeds erger. Ook officiële instanties waarschuwen. Het is niet de vraag óf er een grote cyberaanval komt, maar wanneer.

Daarna volgt een rij voorbeelden uit Europa: een bom in een pakketje, een drone met explosieven bij een vliegveld, een enorme brand in Warschau en een <strong>aanslag</strong> op een IKEA in Litouwen.

Volgens Lubach gaat het niet om losse geruchten. Het is bewezen dat Russen <strong>achter</strong> deze acties <strong>zaten</strong>: er zijn verdachten gearresteerd en veroordeeld, en vaak is bekend waar de <strong>opdracht</strong> vandaan kwam.""",
            "gloss_b1": "het onderwerp = konu • zowel … als … = hem … hem de … • aan de gang zijn = sürmek, devam etmek • de instantie = kurum • waarschuwen = uyarmak • niet de vraag óf, maar wanneer = olup olmayacağı değil, ne zaman olacağı • een rij = bir dizi • het gerucht = söylenti • ergens achter zitten = bir şeyin arkasında olmak • de verdachte = zanlı • veroordelen = mahkûm etmek • de opdracht = görev, emir",
            "b2": """Arjen Lubach sluit het jaar af met een zwaar onderwerp: de <strong>hybride oorlog</strong>, een conflict waarin militaire middelen worden gecombineerd met <strong>sabotage</strong>, hacks en desinformatie. Volgens hem is die oorlog al jaren <strong>aan de gang</strong> en neemt de <strong>dreiging</strong> alleen maar toe.

Hij staat daarin niet alleen. De toezichthouder op de financiële markten en de terrorismebestrijder van de overheid gebruiken volgens het programma opvallend duidelijke taal. De minister van Defensie hield het vager; haar beeldspraak over tinten grijs levert dan ook een grap op.

De voorbeelden <strong>liegen er niet om</strong>: een pakketje dat vlam vatte, een drone met explosieven naast een vrachtvliegtuig, een brand in Warschau en een <strong>aanslag</strong> op een Litouwse IKEA.

Lubach benadrukt dat dit geen paniekerige speculaties zijn. Van deze acties zou inmiddels <strong>aantoonbaar</strong> zijn dat Russen <strong>erachter zaten</strong>: verdachten zijn veroordeeld en hun telefoons uitgelezen.""",
            "gloss_b2": "afsluiten = kapatmak, bitirmek • de dreiging = tehdit • toenemen = artmak • de toezichthouder = denetleme kurumu • opvallend = dikkat çekici biçimde • vaag = belirsiz • de beeldspraak = mecazlı anlatım • de tint = renk tonu • er niet om liegen = açık ve sert olmak, hafife alınmamak • vlam vatten = alev almak • benadrukken = vurgulamak • aantoonbaar = kanıtlanabilir • uitlezen = (cihazdaki veriyi) okumak",
            "c1": """Ter afsluiting van het seizoen snijdt Arjen Lubach een beladen thema aan: de hybride oorlog, waarin militair vertoon hand in hand gaat met sabotage, digitale inbraken en desinformatie. De grens tussen vrede en oorlog <strong>vervaagt</strong> daardoor, en juist dat maakt deze vorm van agressie zo lastig te benoemen.

Lubach zet de heldere waarschuwingen van toezichthouders af tegen de wollige beeldspraak van de minister van Defensie. Daarmee stelt hij <strong>impliciet</strong> de vraag of de politiek de ernst van de situatie wel durft uit te spreken.

Vervolgens passeert een reeks incidenten <strong>de revue</strong>, van een brandbom in een postpakket tot een <strong>aanslag</strong> op een Litouwse meubelzaak. Hij haast zich te zeggen dat het niet om stemmingmakerij gaat: volgens het programma hebben rechters en rechercheurs het Russische spoor bevestigd, en is doorgaans vrij precies te herleiden wie de <strong>opdracht</strong> gaf.""",
            "gloss_c1": "een thema aansnijden = bir konuyu açmak • beladen = hassas, yüklü • het vertoon = gösteri • hand in hand gaan met = birlikte yürümek • vervagen = bulanıklaşmak • iets afzetten tegen = karşılaştırmak, zıtlığını göstermek • wollig = dolambaçlı • impliciet = üstü kapalı • de revue passeren = tek tek ele alınmak • de stemmingmakerij = kışkırtma, hava yaratma • de rechercheur = dedektif • het spoor = iz • herleiden = kaynağına kadar izlemek",
            "woorden": ["n-station-w5", "l-hybride-w1", "l-hybride-w2", "l-hybride-w3", "l-hybride-w4", "l-hybride-w5", "l-hybride-w6", "k453"],
            "uitdrukkingen": ["l-hybride-u1", "l-hybride-u2", "l-hybride-u3"],
            "toets": [
                mc("d1q1", "A2", "begrip", "Wat is een hybride oorlog?", ["Een oorlog met wapens én met bijvoorbeeld hacks en nepnieuws", "Een oorlog tussen twee kleine landen", "Een oorlog met alleen soldaten"], "Hybride = gemengd: militaire en niet-militaire middelen samen."),
                tf("d1q2", "B1", "Volgens Lubach weet niemand wie er achter deze aanslagen zat.", False, "Hij zegt juist dat het bewezen is: er zijn mensen opgepakt en veroordeeld."),
                gap("d1q3", "B1", "woorden", "Op internet lees ik veel ___: verhalen die niet waar zijn.", ["nepnieuws", "voorraad", "steun"], "Nepnieuws = nieuws dat niet klopt en vaak met opzet is gemaakt."),
                gap("d1q4", "B1", "uitdrukkingen", "De vergadering is al ___ de gang; kom zachtjes binnen.", ["aan", "op", "in"], "Aan de gang zijn = bezig zijn, al begonnen zijn."),
                gap("d1q5", "B1", "grammatica", "Er worden ___ militaire als niet-militaire middelen gebruikt.", ["zowel", "zoveel", "ook"], "Vaste combinatie: zowel … als … (hem … hem de …)."),
            ],
        },
        # ------------------------------------------------------------------ 2
        {
            "titel": "Waarom doet Rusland dit?", "titel_tr": "Rusya bunu neden yapıyor?", "start": 171, "end": 326,
            "luister": "İki amaç duyacaksın: biri Ukrayna ile ilgili, öbürü insanların arasını açmak.",
            "a0": """Oekraïne is een land. Daar is <strong>oorlog</strong>.

Nederland <strong>helpt</strong> Oekraïne. Nederland geeft geld.

Rusland is <strong>boos</strong>. Rusland wil: Nederland stopt met helpen.""",
            "gloss_a0": "het land = ülke • daar = orada • helpen = yardım etmek • geven = vermek • het geld = para • boos = kızgın • stoppen met = bırakmak",
            "a1": """Waarom doet Rusland dit? Arjen legt het uit.

Europa helpt Oekraïne met geld en wapens. Nederland geeft ook veel. Rusland wil dat dit <strong>stopt</strong>.

Er is nog iets. Rusland wil dat mensen in Europa <strong>ruzie</strong> krijgen. Dan zijn we niet meer sterk samen.

In Hengelo is een bedrijf dat wapens maakt voor Oekraïne. Rusland kent dat bedrijf. Maar de mensen in Hengelo zijn niet <strong>bang</strong>.""",
            "gloss_a1": "uitleggen = açıklamak • het wapen = silah • ook veel = çok da • willen dat = -mesini istemek • de ruzie = kavga • samen sterk = birlikte güçlü • het bedrijf = şirket • kennen = bilmek, tanımak • bang = korkmuş",
            "a2": """Europa geeft militaire <strong>steun</strong> aan Oekraïne en Rusland wil dat we daarmee stoppen. Nederland geeft veel. Daarom zijn wij ook een <strong>doelwit</strong>, zegt Lubach.

Rusland maakte een lijst met bedrijven. Op die lijst staat ook een bedrijf in Hengelo. Daar maken ze raketten voor Oekraïne. Een inwoner ligt er niet <strong>wakker van</strong>. Hij blijft heel rustig.

Rusland probeert ook ruzie te maken tussen groepen mensen in Europa. Het land weet bijvoorbeeld dat we snel ruzie krijgen over migratie. Daarom worden <strong>vluchtelingen</strong> via Wit-Rusland naar de <strong>grens</strong> gebracht. In Letland zijn daar dit jaar al twaalf geheime tunnels gevonden.""",
            "gloss_a2": "de steun = destek • het doelwit = hedef • de lijst = liste • de raket = roket, füze • de inwoner = sakin, orada yaşayan • ergens wakker van liggen = bir şey yüzünden uykusu kaçmak • proberen = denemek • de vluchteling = mülteci • via = üzerinden • de grens = sınır • geheim = gizli",
            "b1": """Waarom doet Rusland dit? Europa geeft militaire <strong>steun</strong> aan Oekraïne en Rusland wil dat we daarmee ophouden. Omdat Nederland een van de grootste donoren is, zijn wij zelf ook <strong>doelwit</strong>.

Het Russische ministerie van Defensie publiceerde eerder dit jaar een lijst met bedrijven. Op nummer acht staat een fabriek in Hengelo, waar kruisraketten voor Oekraïne worden gemaakt. Inwoners reageren <strong>nuchter</strong>: ze liggen er niet <strong>wakker van</strong>. Je kunt ook té nuchter zijn, vindt Lubach.

Daarnaast probeert Rusland <strong>onrust te zaaien</strong>. Groepen worden <strong>tegen elkaar opgezet</strong>, bijvoorbeeld met acties bij een moskee en bij Joodse gebouwen in Parijs.

Ook migratie wordt gebruikt. <strong>Vluchtelingen</strong> worden via Wit-Rusland de <strong>grens</strong> over geduwd, in de hoop dat wij daar ruzie over krijgen. Dit jaar vond Letland al twaalf tunnels. Grenswachters vermoeden dat de migranten die niet zelf hebben gegraven.""",
            "gloss_b1": "ophouden met = bırakmak • de donor = bağışçı • de kruisraket = seyir füzesi • nuchter = soğukkanlı, ayağı yere basan • té = fazlasıyla • daarnaast = bunun yanında • onrust zaaien = huzursuzluk yaymak • tegen elkaar opzetten = birbirine düşürmek • in de hoop dat = -sın umuduyla • de grenswachter = sınır muhafızı • vermoeden = sanmak, tahmin etmek • graven = kazmak",
            "b2": """Achter de acties zit volgens Lubach een duidelijk motief. Rusland wil dat Europa de militaire <strong>steun</strong> aan Oekraïne staakt, en Nederland behoort tot de grootste donoren. Geen wonder dus dat een raketfabrikant in Hengelo op een Russische lijst met <strong>doelwitten</strong> prijkt. De <strong>nuchtere</strong> reactie van de inwoners vindt hij grappig, maar ook een tikje zorgelijk.

Naast concrete aanvallen, zoals brandstichting bij defensiebedrijven, is er een tweede strategie: <strong>verdeeldheid</strong> en <strong>onrust zaaien</strong>. Bevolkingsgroepen worden bewust <strong>tegen elkaar opgezet</strong>.

Migratie leent zich daar goed voor. Via bondgenoot Wit-Rusland worden <strong>vluchtelingen</strong> naar de Europese <strong>grens</strong> gestuurd, soms zelfs door tunnels waarvoor vermoedelijk technische hulp nodig was.

Lubach kan het cynisme ervan <strong>nauwelijks</strong> geloven. Tegelijk houdt hij de kijker een spiegel voor: om ruzie met elkaar te maken hebben wij de Russen helemaal niet nodig.""",
            "gloss_b2": "het motief = güdü, neden • staken = durdurmak • behoren tot = -den biri olmak • geen wonder dat = … olması şaşırtıcı değil • prijken op = (listede) göze çarpmak • een tikje = birazcık • de brandstichting = kundaklama • de verdeeldheid = bölünmüşlük • bewust = bilerek • zich lenen voor = -e elverişli olmak • de bondgenoot = müttefik • nauwelijks = neredeyse hiç, zar zor • iemand een spiegel voorhouden = birine ayna tutmak",
            "c1": """Het motief laat zich raden: wie Oekraïne bewapent, komt in het <strong>vizier</strong> van Moskou. Als een van de royaalste donoren kan Nederland zich volgens Lubach dan ook niet afzijdig wanen. Dat een raketbouwer uit Hengelo op een Russische lijst belandde, onderstreept dat. De laconieke houding van de plaatselijke bevolking oogst gelach, al klinkt er bezorgdheid in door.

<strong>Geraffineerder</strong> dan brandstichting is de poging om samenlevingen van binnenuit te <strong>ontwrichten</strong>. Door bestaande spanningen aan te wakkeren, hoopt Rusland <strong>verdeeldheid</strong> te zaaien zonder zelf in beeld te komen.

Dat <strong>vluchtelingen</strong> daarbij als pressiemiddel worden ingezet, noemt Lubach ronduit ziek. Maar zijn scherpste observatie geldt <strong>onszelf</strong>: een tegenstander kan slechts uitvergroten wat er al sluimert. Voor <strong>onderling</strong> gekrakeel hebben we, zo suggereert hij, geen buitenlandse hulp nodig.""",
            "gloss_c1": "zich laten raden = tahmin edilebilir olmak • in het vizier komen = hedefe girmek • royaal = cömert • zich afzijdig wanen = kendini işin dışında sanmak • laconiek = umursamaz, sakin • oogsten = (burada) toplamak, almak • geraffineerd = ince hesaplanmış • ontwrichten = düzenini bozmak • aanwakkeren = körüklemek • het pressiemiddel = baskı aracı • ronduit = açıkça, düpedüz • sluimeren = uyuklamak, gizlice var olmak • onderling gekrakeel = kendi aralarında dırdır, kavga",
            "woorden": ["k637", "l-hybride-w7", "l-hybride-w8", "l-hybride-w9", "l-hybride-w10", "k894", "w081"],
            "uitdrukkingen": ["l-hybride-u4", "l-hybride-u5", "l-hybride-u6"],
            "toets": [
                mc("d2q1", "A2", "begrip", "Waarom is Nederland volgens Lubach ook een doelwit?", ["Omdat Nederland Oekraïne veel steun geeft", "Omdat Nederland veel water heeft", "Omdat Nederland ruzie heeft met Letland"], "Nederland is een van de grootste donoren van Oekraïne."),
                mc("d2q2", "B1", "begrip", "Waarom zou Rusland vluchtelingen naar de Europese grens sturen?", ["Het hoopt dat wij daar ruzie over krijgen", "Het wil de vluchtelingen helpen", "Het wil geld verdienen met tunnels"], "Migratie is een onderwerp waar mensen in Europa snel ruzie over krijgen."),
                gap("d2q3", "B2", "woorden", "Hij blijft altijd rustig en overdrijft nooit. Hij is heel ___.", ["nuchter", "kwetsbaar", "bang"], "Nuchter = rustig en realistisch. (Ook: niet dronken.)"),
                gap("d2q4", "B1", "uitdrukkingen", "Maak je geen zorgen, ik lig er niet wakker ___.", ["van", "over", "voor"], "Ergens wakker van liggen = je er zoveel zorgen over maken dat je niet slaapt."),
                mc("d2q5", "B1", "grammatica", "Welke zin is goed?", ["Rusland wil dat we daarmee stoppen.", "Rusland wil dat stoppen we daarmee.", "Rusland wil dat we daarmee stopt."], "Stoppen met + ding = daarmee stoppen. In de dat-zin staat het werkwoord achteraan."),
            ],
        },
        # ------------------------------------------------------------------ 3
        {
            "titel": "Rusland in Nederland", "titel_tr": "Rusya Hollanda'da", "start": 326, "end": 481,
            "luister": "Rusya işini kime yaptırıyor? Epe'de ne olmuş?",
            "a0": """Er is ook iets in <strong>Nederland</strong>.

Twee <strong>jongens</strong> zijn zeventien. Ze werken misschien voor Rusland. De <strong>politie</strong> pakt ze.

Er is ook een <strong>hacker</strong>. Hij zit in de computers van Epe.""",
            "gloss_a0": "ook = de, da • de jongen = oğlan, genç • misschien = belki • de politie = polis • pakken = yakalamak • de hacker = hacker • hij zit in = (burada) içine girmiş",
            "a1": """Rusland is ook actief in Nederland, zegt Arjen.

De politie pakt twee jongens van zeventien. Ze waren misschien <strong>spionnen</strong> voor Rusland. Ze gebruikten een klein apparaat. Daarmee kun je zien welke <strong>wifi</strong> er is.

Een vader is heel verbaasd. Zijn zoon is bijna altijd thuis, zegt hij. Hij <strong>gamet</strong> veel.

Er zijn ook veel <strong>hackers</strong>. De gemeente Epe is gehackt.""",
            "gloss_a1": "actief = etkin • de spion = casus • het apparaat = cihaz • daarmee = onunla • verbaasd = şaşkın • bijna altijd = neredeyse her zaman • gamen = oyun oynamak • de gemeente = belediye • gehackt = hacklenmiş",
            "a2": """Hoe zit het in Nederland? Ook hier is Rusland actief. Twee jongens van zeventien werden opgepakt. De politie denkt dat ze <strong>spionnen</strong> waren. Met een speciaal apparaat zochten ze wifi-netwerken in Den Haag.

Rusland zoekt steeds vaker jonge mensen voor dit <strong>vuile werk</strong>. Dat is veilig voor Rusland, want het land zit zelf ver weg. Een van de vaders had niets gemerkt. Zijn zoon gaat nooit uit en heeft een baantje in de supermarkt.

Maar Rusland doet in Nederland vooral één ding: hacken. De politie is gehackt en ook de gemeente Epe. Toch had niet iedereen in Epe het nieuws gehoord.""",
            "gloss_a2": "hoe zit het = durum nasıl • oppakken = (polis) yakalamak • steeds vaker = gittikçe daha sık • het vuile werk = pis iş • ver weg = uzakta • merken = fark etmek • uitgaan = dışarı çıkmak, gezmek • het baantje = küçük iş, yan iş • vooral = özellikle • toch = yine de",
            "b1": """Ook in Nederland is Rusland actief. Twee zeventienjarige jongens werden aangehouden op <strong>verdenking</strong> van <strong>spionage</strong>. Ze zouden met een speciaal apparaat wifi-netwerken in Den Haag in kaart hebben gebracht.

Volgens Lubach worden tieners steeds vaker gezocht voor dit soort klussen. Zo blijft Rusland zelf buiten schot en <strong>knappen</strong> anderen <strong>het vuile werk op</strong>. Ze worden ook wel wegwerpspionnen genoemd: je gebruikt ze één keer.

Een van de vaders was stomverbaasd. Zijn zoon gaat niet uit, heeft een baantje bij de supermarkt en gamet fanatiek. Lubach maakt er grappen over: wat is erger, opgepakt worden of zo'n vader in de krant?

Wat Rusland hier vooral doet, is hacken. Het aantal cyberaanvallen <strong>neemt toe</strong>. Websites van provincies worden <strong>platgelegd</strong> en ook de gemeente Epe werd getroffen. Van veel aanvallen is nog niet zeker wie erachter zit.""",
            "gloss_b1": "op verdenking van = … şüphesiyle • de spionage = casusluk • zouden … hebben = … -mış (iddia) • in kaart brengen = haritasını çıkarmak • de klus = iş, görev • buiten schot blijven = zarar görmeden kenarda kalmak • het vuile werk opknappen = pis işi halletmek • wegwerp- = kullan-at • stomverbaasd = şaşkınlıktan donakalmış • toenemen = artmak • platleggen = işlemez hâle getirmek • getroffen worden = (saldırıdan) etkilenmek",
            "b2": """Nederland blijft evenmin gespaard. Twee zeventienjarigen werden aangehouden op <strong>verdenking</strong> van <strong>spionage</strong>: ze zouden met zogenoemde wifi-sniffers belangrijke netwerken in Den Haag in kaart hebben gebracht.

Het past volgens Lubach in een patroon. Rusland <strong>ronselt</strong> tieners en <strong>laat hen het vuile werk opknappen</strong>. Voor de opdrachtgever is dat ideaal: de risico's liggen bij de uitvoerder, die na gebruik wordt afgedankt. Vandaar de term wegwerpspion.

De ouders merken er vaak niets van. Eén vader beschreef zijn zoon als een huismus met een bijbaantje. Die goedbedoelde verdediging pakt zo pijnlijk uit dat Lubach er dankbaar gebruik van maakt.

De meeste Russische activiteit speelt zich echter <strong>ongemerkt</strong> af, achter een beeldscherm. Camera's langs militaire routes werden gehackt, provinciale websites <strong>platgelegd</strong> en de gemeente Epe werd getroffen. Dat nieuws was overigens niet tot iedere inwoner doorgedrongen.""",
            "gloss_b2": "evenmin = keza … değil • gespaard blijven = zarar görmemek • het patroon = kalıp, örüntü • ronselen = (kötü iş için) adam toplamak • de opdrachtgever = işi veren • de uitvoerder = işi yapan • afdanken = işi bitince kenara atmak • de huismus = evden çıkmayan kişi (ev kuşu) • goedbedoeld = iyi niyetli • uitpakken = sonuçlanmak • zich afspelen = geçmek, cereyan etmek • ongemerkt = fark edilmeden • doordringen tot = -e ulaşmak",
            "c1": """Dat Nederland geen toeschouwer is, blijkt uit de <strong>aanhouding</strong> van twee minderjarigen die voor Rusland gespioneerd zouden hebben. Hun vermeende werkwijze – draadloze netwerken aftasten – is even eenvoudig als verontrustend.

Het <strong>ronselen</strong> van jongeren kent een kille logica. De opdrachtgever blijft op veilige afstand, terwijl de jongere voor de gevolgen opdraait. Wie gesnapt wordt, is <strong>inwisselbaar</strong>.

Lubach put vooral humor uit de verklaringen van een vader, die zijn zoon in bescherming wil nemen maar hem onbedoeld te kijk zet. Onder die grap schuilt een ongemakkelijke waarheid: wat zich op een tienerkamer voltrekt, blijft voor de <strong>omgeving</strong> vaak onzichtbaar.

Ondertussen <strong>neemt</strong> het aantal digitale aanvallen gestaag <strong>toe</strong>. Niet altijd valt met zekerheid te zeggen wie de dader is, en juist die mist is een wapen. Het straatinterview in Epe laat bovendien zien dat zelfs een gehackte gemeente haar eigen inwoners nauwelijks wakker schudt.""",
            "gloss_c1": "de toeschouwer = seyirci • de aanhouding = gözaltı • vermeend = iddia edilen • de werkwijze = çalışma yöntemi • aftasten = yoklamak • kil = soğuk, duygusuz • opdraaien voor = (cezasını) çekmek • inwisselbaar = yeri doldurulabilir • te kijk zetten = rezil etmek • schuilen = gizlenmek • zich voltrekken = gerçekleşmek • gestaag = durmadan, istikrarlı • de dader = fail • wakker schudden = silkeleyip uyandırmak",
            "woorden": ["n-albertheijn-w15", "l-hybride-w11", "l-hybride-w12", "l-hybride-w13", "l-hybride-w14", "l-hybride-w15", "k500"],
            "uitdrukkingen": ["l-hybride-u7", "l-hybride-u8"],
            "toets": [
                mc("d3q1", "A2", "begrip", "Waarom gebruikt Rusland volgens Lubach graag tieners?", ["Het blijft zelf veilig ver weg", "Tieners spreken goed Russisch", "Tieners hebben dure computers"], "Anderen doen het gevaarlijke werk; de opdrachtgever blijft buiten schot."),
                tf("d3q2", "B1", "Bij elke cyberaanval is het zeker dat de Russen het gedaan hebben.", False, "Van veel aanvallen is nog niet zeker wie erachter zit."),
                gap("d3q3", "B1", "woorden", "Het aantal aanvallen neemt ___: het zijn er elk jaar meer.", ["toe", "af", "mee"], "Toenemen = meer worden. Afnemen = minder worden."),
                mc("d3q4", "B2", "uitdrukkingen", "'Hij laat zijn broertje het vuile werk opknappen.' Wat doet hij?", ["Hij laat zijn broertje de vervelende taak doen", "Hij helpt zijn broertje met wassen", "Hij maakt de kamer van zijn broertje vies"], "Het vuile werk = het vervelende of gevaarlijke deel dat je zelf niet wilt doen."),
                mc("d3q5", "B2", "grammatica", "'Ze zouden netwerken in kaart hebben gebracht.' Wat betekent 'zouden' hier?", ["Dat wordt gezegd, maar het is nog niet zeker", "Ze willen het later doen", "Ze moeten het van de politie doen"], "Zouden + voltooid deelwoord + hebben: zo schrijft de krant iets dat nog niet bewezen is. Türkçedeki '-mış / iddiaya göre'."),
            ],
        },
        # ------------------------------------------------------------------ 4
        {
            "titel": "Wat doen we terug?", "titel_tr": "Karşılığında ne yapıyoruz?", "start": 481, "end": 668,
            "luister": "Cevap vermenin zorluğu ne? Hangi yerler kolay hedef sayılıyor?",
            "a0": """Wat doet Europa nu? Dat is <strong>moeilijk</strong>.

Wij hebben <strong>stroom</strong>. Wij hebben vliegtuigen. Wij hebben computers. Een hacker kan alles <strong>stoppen</strong>.

Een goed <strong>wachtwoord</strong> helpt. 12345 is niet goed.""",
            "gloss_a0": "nu = şimdi • moeilijk = zor • de stroom = elektrik • het vliegtuig = uçak • alles = her şey • het wachtwoord = şifre",
            "a1": """Wat moeten wij doen? Dat is een moeilijke vraag.

Doe je veel terug? Dan wordt de oorlog misschien groter. Doe je <strong>niets</strong>? Dan gaat Rusland verder.

Eén ding is duidelijk: we moeten goed <strong>opletten</strong>. Hackers kunnen de <strong>stroom</strong> uitzetten. Ook vliegvelden zijn in gevaar.

Veel bedrijven zijn te langzaam. Ze hebben oude programma's en slechte <strong>wachtwoorden</strong>.""",
            "gloss_a1": "terugdoen = karşılık vermek • groter worden = büyümek • verdergaan = devam etmek • duidelijk = açık, net • opletten = dikkat etmek • de stroom uitzetten = elektriği kesmek • in gevaar = tehlikede • langzaam = yavaş • het wachtwoord = şifre",
            "a2": """Wat kan Europa terugdoen? Volgens de baas van de NAVO kan er veel, maar hij vertelt niet alles. We hoeven ook niet altijd precies hetzelfde terug te doen.

Het blijft een moeilijke keuze. Als je hard reageert, kan er een grotere oorlog komen. Als je niets doet, gaat Poetin misschien steeds een stap verder.

Daarom moeten we in ieder geval onze <strong>verdediging op orde hebben</strong>. Alles met internet is een <strong>doelwit</strong>: elektriciteitscentrales, vliegvelden en zelfs zonnepanelen.

Bedrijven en de overheid zijn nog niet klaar. Ze <strong>updaten</strong> hun software te laat of gebruiken te simpele <strong>wachtwoorden</strong>.""",
            "gloss_a2": "de baas = başkan, patron • de NAVO = NATO • niet hoeven te = gerek olmamak • de keuze = seçim • reageren = tepki vermek • in ieder geval = her hâlükârda • de verdediging = savunma • op orde hebben = düzgün, hazır durumda tutmak • de elektriciteitscentrale = elektrik santrali • het zonnepaneel = güneş paneli • simpel = basit",
            "b1": """Hoe moeten we reageren? Volgens NAVO-chef Mark Rutte zijn er genoeg mogelijkheden, al vertelt hij niet welke. We hoeven in elk geval niet altijd <strong>met gelijke munt terug te betalen</strong>.

Het is een dilemma. Sla je hard terug, dan <strong>lok</strong> je misschien een groter conflict <strong>uit</strong>. Doe je niets, dan gaat Poetin steeds een stapje verder.

Het minste wat we kunnen doen, is onze verdediging <strong>op orde hebben</strong>, want we zijn <strong>kwetsbaar</strong>. Elektriciteitscentrales, luchthavens, sluizen: alle infrastructuur kan een doelwit zijn. Iemand wijst zelfs op zonnepanelen. Als je die allemaal op afstand uitzet, valt de stroom uit tot in Berlijn.

Intussen kunnen overheden en bedrijven het tempo van de hackers niet <strong>bijhouden</strong>. Soms gaat het om de basis: software die te laat wordt geüpdatet, of het wachtwoord 12345. Ze moeten dus hard <strong>aan de bak</strong>.""",
            "gloss_b1": "de mogelijkheid = olanak • al = -se de • met gelijke munt terugbetalen = aynı şekilde karşılık vermek • terugslaan = karşı vurmak • uitlokken = kışkırtmak, yol açmak • het minste = en azı • kwetsbaar = savunmasız, kırılgan • de luchthaven = havalimanı • de sluis = su seti kapağı, kanal havuzu • op afstand = uzaktan • uitvallen = (elektrik) kesilmek • bijhouden = ayak uydurmak • aan de bak moeten = işe koyulmak zorunda olmak",
            "b2": """Over het antwoord op de Russische acties doet NAVO-chef Mark Rutte geheimzinnig: er zijn opties genoeg, maar niet allemaal openbaar. Dat we niet per se <strong>met gelijke munt hoeven terug te betalen</strong>, herhaalt hij zo vaak dat Lubach het een stokpaardje vindt.

Intussen blijft het dilemma bestaan. Een harde reactie kan een veel groter conflict <strong>uitlokken</strong>; terughoudendheid kan Poetin juist aanmoedigen.

Dan is je eigen verdediging <strong>op orde</strong> brengen wel het minste. Nederland is <strong>kwetsbaar</strong>, want alles wat aan het internet hangt, is in principe aan te vallen. Een deskundige noemt de vele zonnepanelen: zou iemand die tegelijk op afstand uitschakelen, dan zit je tot in Berlijn in het donker en moet alles <strong>op de tast</strong>.

De waarschuwing van de terrorismebestrijder stemt somber. Overheden en bedrijven kunnen de aanvallers niet <strong>bijhouden</strong> en doen zelfs aan de basis <strong>onvoldoende</strong>. Een supermarkt die 12345 als wachtwoord gebruikt, moet inderdaad flink <strong>aan de bak</strong>.""",
            "gloss_b2": "geheimzinnig doen over = gizemli davranmak • openbaar = herkese açık • niet per se = illa … değil • het stokpaardje = sürekli tekrarlanan favori konu • de terughoudendheid = çekingenlik, ölçülülük • aanmoedigen = cesaretlendirmek • in principe = prensip olarak • de deskundige = uzman • uitschakelen = kapatmak • op de tast = el yordamıyla • somber stemmen = karamsarlığa itmek • onvoldoende = yetersiz • flink = epey",
            "c1": """Over de westerse respons blijft NAVO-chef Mark Rutte bewust in het vage. Zijn mantra dat vergelding niet <strong>met gelijke munt</strong> hoeft te geschieden, herhaalt hij met zoveel genoegen dat Lubach er een running gag van maakt.

Het onderliggende dilemma is er niet minder reëel om. Wie hard terugslaat, riskeert escalatie; wie zich inhoudt, nodigt uit tot een volgende provocatie. Zolang dat evenwicht zoek is, rest vooral <strong>weerbaarheid</strong>.

En juist daar wringt de schoen. De vitale infrastructuur is verweven met het internet, waardoor één zwakke schakel een kettingreactie kan veroorzaken. Het voorbeeld van de zonnepanelen maakt dat treffend duidelijk: wat verduurzaming brengt, schept tegelijk nieuwe <strong>kwetsbaarheid</strong>.

Dat overheden en bedrijven achter de feiten aanlopen, wijt het programma niet aan een gebrek aan techniek, maar aan nalatigheid: updates die blijven liggen en wachtwoorden die een kind kan raden. Er is dus werk aan de winkel.""",
            "gloss_c1": "in het vage blijven = belirsiz bırakmak • de vergelding = misilleme • geschieden = gerçekleşmek (resmî) • het genoegen = keyif • er niet minder … om = bu yüzden daha az … değil • de weerbaarheid = direnç, dayanıklılık • daar wringt de schoen = asıl sorun orada • vitaal = hayati • verweven met = iç içe • de schakel = halka • wijten aan = (kötü bir şeyi) -e bağlamak • de nalatigheid = ihmal • achter de feiten aanlopen = olayların gerisinde kalmak • er is werk aan de winkel = yapılacak iş çok",
            "woorden": ["k597", "l-hybride-w16", "l-hybride-w17", "l-hybride-w18", "k402", "k454", "v137"],
            "uitdrukkingen": ["l-hybride-u9", "l-hybride-u10", "l-hybride-u11", "l-hybride-u12"],
            "toets": [
                mc("d4q1", "B1", "begrip", "Wat is het dilemma?", ["Hard reageren kan gevaarlijk zijn, maar niets doen ook", "Rutte wil niet met Lubach praten", "Zonnepanelen zijn te duur"], "Hard terugslaan kan een groter conflict uitlokken; niets doen kan Poetin aanmoedigen."),
                mc("d4q2", "B1", "begrip", "Waarom noemt iemand zonnepanelen als gevaar?", ["Als iemand ze op afstand uitzet, valt op veel plekken de stroom uit", "Ze vatten snel vlam", "Ze komen uit Rusland"], "Er liggen er zoveel dat de stroom dan zelfs tot in Berlijn uitvalt."),
                gap("d4q3", "B2", "woorden", "Oude mensen zijn extra ___ in een hete zomer.", ["kwetsbaar", "nuchter", "verdacht"], "Kwetsbaar = makkelijk te raken of pijn te doen; je moet er extra op passen."),
                mc("d4q4", "B2", "uitdrukkingen", "'We moeten hard aan de bak.' Wat betekent dat?", ["We moeten flink gaan werken", "We gaan samen koken", "We moeten stil zijn"], "Aan de bak moeten = aan het werk moeten, je best moeten doen."),
                mc("d4q5", "B1", "grammatica", "'Doe je niets, dan gaat hij steeds verder.' Welke zin betekent hetzelfde?", ["Als je niets doet, gaat hij steeds verder.", "Omdat je niets doet, gaat hij steeds verder.", "Je doet niets, hoewel hij steeds verder gaat."], "Een zin die met het werkwoord begint (Doe je …, dan …) kan een als-zin vervangen."),
            ],
        },
        # ------------------------------------------------------------------ 5
        {
            "titel": "Heb jij een noodpakket?", "titel_tr": "Acil durum çantan var mı?", "start": 668, "end": 891,
            "luister": "Sokaktaki insanlar ne cevap veriyor? Elektrik kesilince markete ne oluyor?",
            "a0": """Er is geen stroom. Het <strong>licht</strong> is uit.

Heb jij <strong>water</strong> in huis? Heb jij eten in huis?

Veel mensen zeggen: <strong>nee</strong>.

De winkel is <strong>dicht</strong>.""",
            "gloss_a0": "het licht = ışık • uit = kapalı, sönük • in huis = evde • het eten = yemek • zeggen = söylemek • de winkel = dükkân • dicht = kapalı",
            "a1": """Wat doen gewone mensen? Arjen vraagt het op straat.

Eerst vraagt hij naar wachtwoorden. Sommige mensen <strong>vertellen</strong> hun wachtwoord op tv! Dat is niet slim.

Dan vraagt hij: heb je een <strong>noodpakket</strong>? Daarin zitten water, eten en een <strong>zaklamp</strong>. Veel mensen zeggen nee.

Maar wat als er drie dagen geen stroom is? Dan heb je geen licht en is het koud. En de <strong>supermarkt</strong> is dicht.""",
            "gloss_a1": "gewoon = sıradan • op straat = sokakta • sommige = bazı • vertellen = anlatmak, söylemek • slim = akıllı • het noodpakket = acil durum çantası • de zaklamp = el feneri • wat als … = ya … olursa • koud = soğuk",
            "a2": """Zijn de mensen zelf goed voorbereid? Op straat blijkt van niet. Sommige mensen noemen hun wachtwoord gewoon voor de camera.

Ook een <strong>noodpakket</strong> hebben veel mensen niet. De overheid heeft iedereen een boekje gestuurd. Daarin staat dat je extra drinkwater, een <strong>zaklamp</strong> en batterijen <strong>in huis moet halen</strong>. Toch heeft minder dan de helft van de Nederlanders zo'n pakket.

Sommige mensen geloven niet in het gevaar. Maar de stroom kan ook door iets anders uitvallen. In 2007 vloog een helikopter tegen een kabel. Toen zaten mensen drie dagen zonder stroom.

Bij een <strong>stroomuitval</strong> gaan ook de supermarkten dicht. Je kunt dan geen eten meer kopen.""",
            "gloss_a2": "voorbereid = hazırlıklı • blijken = ortaya çıkmak • gewoon = (burada) resmen, öylece • het boekje = kitapçık • extra = fazladan • in huis halen = alıp eve koymak • minder dan de helft = yarısından azı • geloven in = -e inanmak • de kabel = kablo • de stroomuitval = elektrik kesintisi",
            "b1": """En wij, de gewone mensen? Op straat noemen sommigen vrolijk hun wachtwoord voor de camera. Alleen wie zegt 'Dat vertel ik niet' heeft het begrepen.

Daarna gaat het over <strong>noodpakketten</strong>. De overheid voert al jaren campagne: haal op zijn minst extra drinkwater, een <strong>zaklamp</strong> en batterijen <strong>in huis</strong>. Toch heeft minder dan de helft van Nederland zo'n pakket, en bijna een derde is het ook niet van plan.

Volgens één man is het <strong>bangmakerij</strong>. Maar ook als je niet in het Russische gevaar gelooft, is een <strong>voorraad</strong> slim. In 2007 raakte een helikopter de hoogspanningskabels in de Bommelerwaard. De mensen daar zaten drie dagen zonder stroom.

Denk eens na over wat er bij een <strong>stroomuitval</strong> allemaal stopt: het licht, de verwarming en de supermarkt. Na 72 uur ligt het eten binnen te rotten, terwijl er buiten mensen met honger staan.""",
            "gloss_b1": "vrolijk = neşeyle • campagne voeren = kampanya yürütmek • op zijn minst = en azından • van plan zijn = niyetinde olmak • de bangmakerij = korku salma • de hoogspanningskabel = yüksek gerilim hattı • zonder stroom zitten = elektriksiz kalmak • nadenken over = üzerine düşünmek • de verwarming = ısıtma, kalorifer • rotten = çürümek • terwijl = -ken, oysa",
            "b2": """Met de gewone burger is het al niet veel beter gesteld. In een straatinterview geven mensen zonder blikken of blozen hun wachtwoord prijs. Daar valt dus nog winst te behalen.

Met het <strong>noodpakket</strong> gaat het net zo. Hoewel de overheid al jaren campagne voert, heeft minder dan de helft van de Nederlanders er een <strong>in huis</strong>. Bijna een derde is het niet eens van plan. Iemand doet het af als <strong>bangmakerij</strong>, een mening waar Lubach hem spottend mee feliciteert.

Zijn tegenargument is praktisch: voor een <strong>stroomuitval</strong> heb je helemaal geen vijand nodig. In 2007 vloog een helikopter in de Bommelerwaard tegen een hoogspanningskabel, waarna het gebied drie dagen zonder stroom zat. Dat liep goed af, maar in een grote stad ligt dat anders.

Want dan gaan ook de rolluiken van de supermarkt automatisch dicht. Binnen ligt het eten te bederven, buiten krijgen mensen honger. Wie dan geen <strong>voorraad</strong> heeft, heeft ook geen <strong>vangnet</strong>.""",
            "gloss_b2": "(goed) gesteld zijn met = durumu (iyi) olmak • zonder blikken of blozen = hiç utanıp sıkılmadan • prijsgeven = açık etmek • winst behalen = kazanç sağlamak, ilerleme kaydetmek • afdoen als = … deyip geçmek • spottend = alaycı • goed aflopen = iyi bitmek • dat ligt anders = orada durum farklı • het rolluik = kepenk • bederven = bozulmak • het vangnet = güvenlik ağı",
            "c1": """Wie hoopt dat de burger het beter doet dan de overheid, komt bedrogen uit. Voor een draaiende camera wordt het ene na het andere wachtwoord prijsgegeven; slechts een enkeling houdt de kaken op elkaar.

De campagne voor het <strong>noodpakket</strong> lijkt al evenzeer aan dovemansoren gericht. Ondanks een folder in elke brievenbus blijft de meerderheid zonder <strong>voorraad</strong>, en een aanzienlijk deel wuift het idee weg als <strong>bangmakerij</strong>.

Lubach <strong>omzeilt</strong> de discussie over de Russische dreiging handig door op een alledaags risico te wijzen. Eén helikopter die in 2007 een hoogspanningskabel raakte, volstond om de Bommelerwaard dagenlang in het duister te hullen.

Zo'n storing in een dichtbevolkt gebied zou van een andere orde zijn. Zonder stroom sluiten supermarkten hun rolluiken, en na enkele dagen scheidt slechts een dun laagje metaal het bedervende voedsel van de hongerige menigte. Die combinatie, zo is de boodschap, is een recept voor ontwrichting.""",
            "gloss_c1": "bedrogen uitkomen = hayal kırıklığına uğramak • een enkeling = tek tük kişi • de kaken op elkaar houden = ağzını sıkı tutmak • aan dovemansoren gericht = sağır kulaklara söylenmiş • aanzienlijk = kayda değer • wegwuiven = elinin tersiyle itmek • omzeilen = etrafından dolaşmak • volstaan = yetmek • in het duister hullen = karanlığa gömmek • de storing = arıza • van een andere orde = bambaşka boyutta • de menigte = kalabalık",
            "woorden": ["l-hybride-w19", "l-hybride-w20", "k236", "n-albertheijn-w11", "l-hybride-w21", "l-hybride-w22", "w167"],
            "uitdrukkingen": ["l-hybride-u13", "l-hybride-u14"],
            "toets": [
                mc("d5q1", "A2", "begrip", "Wat zit er in een noodpakket?", ["Water, eten en een zaklamp", "Een raket en een drone", "Een wachtwoord en een camera"], "De overheid vraagt om extra drinkwater, een zaklamp, batterijen en eten."),
                tf("d5q2", "B1", "Meer dan de helft van Nederland heeft volgens de video een noodpakket.", False, "Het is minder dan de helft, en bijna een derde is het ook niet van plan."),
                gap("d5q3", "A2", "woorden", "Het is donker in de tent. Waar is de ___?", ["zaklamp", "voorraad", "grens"], "Een zaklamp = een kleine lamp die je in je hand houdt."),
                gap("d5q4", "B1", "uitdrukkingen", "Er komt sneeuw. Ik ga wat extra eten ___ huis halen.", ["in", "op", "bij"], "In huis halen = kopen en thuis bewaren."),
                gap("d5q5", "B1", "grammatica", "Het eten ligt binnen ___ rotten.", ["te", "om", "aan"], "Liggen/staan/zitten + te + infinitief = ergens mee bezig zijn (ligt te rotten, staat te wachten)."),
            ],
        },
        # ------------------------------------------------------------------ 6
        {
            "titel": "Wees een oom Oscar", "titel_tr": "Oscar amca gibi ol", "start": 891, "end": 1174,
            "luister": "Kim hazırlıklı, kim değil? Sondaki mesaj ne?",
            "a0": """Oom Oscar heeft <strong>water</strong>. Hij heeft eten. Hij heeft een <strong>lamp</strong>.

Oom Oscar is <strong>klaar</strong>.

En jij? Koop water. Koop <strong>bonen</strong>.""",
            "gloss_a0": "de oom = amca, dayı • de lamp = lamba • klaar = hazır • kopen = satın almak • de boon = fasulye",
            "a1": """Veel mensen willen geen water kopen. Er is toch een supermarkt, zeggen ze.

In Apeldoorn was het water een keer niet goed. Mensen moesten het eerst <strong>koken</strong>. Toen gingen ze allemaal naar de winkel voor flesjes. Er was <strong>paniek</strong>.

In Roermond doen oude mensen het beter. Zij maken <strong>samen</strong> een kamer klaar in de kelder.

Arjen zegt: koop water en <strong>bonen</strong>. Dan kun je ook je <strong>buren</strong> helpen.""",
            "gloss_a1": "toch = ya, nasılsa • een keer = bir kere • koken = kaynatmak • het flesje = küçük şişe • de paniek = panik • klaarmaken = hazırlamak • de kelder = bodrum • de buren = komşular",
            "a2": """Veel mensen vinden een voorraad niet nodig. Zelfs een minister zegt dat hij gewoon naar de winkel of naar de boer gaat. Maar bij een stroomuitval is de winkel dicht.

Als er echt iets gebeurt, is er meteen <strong>paniek</strong>. In Apeldoorn moesten mensen het <strong>kraanwater</strong> eerst koken. Iedereen rende naar de supermarkt, terwijl er gewoon water was.

Een zangeres heeft zelf niets geregeld. Maar haar huisgenoot heeft misschien wat blikken bonen, zegt ze. Mensen die niets hebben, gaan dus <strong>aankloppen</strong> bij iemand die wel iets heeft.

In Roermond doen ouderen <strong>geen half werk</strong>. Ze hebben samen een crisisruimte gemaakt. Het is een kleine moeite, zegt Lubach: kies een goed wachtwoord en haal water en bonen in huis.""",
            "gloss_a2": "zelfs = bile • de boer = çiftçi • meteen = hemen • het kraanwater = musluk suyu • rennen = koşmak • regelen = ayarlamak, halletmek • de huisgenoot = ev arkadaşı • het blik = konserve, teneke kutu • aankloppen bij = kapısını çalmak, yardım istemek • geen half werk doen = işi yarım yapmamak • een kleine moeite = küçük bir zahmet",
            "b1": """De <strong>weerstand</strong> tegen een simpele voorraad water verbaast Lubach. Zelfs een minister vindt het niet nodig: er is toch een supermarkt in het dorp? Maar die is bij een stroomuitval juist dicht.

Door die houding raken we snel in <strong>paniek</strong>. Toen mensen in Apeldoorn het advies kregen om hun water eerst te koken, werden de schappen leeggehaald. Zelfs de pinguïns in de dierentuin van Kopenhagen <strong>hebben hun zaken beter voor elkaar</strong>: voor hen ligt er een noodpakket klaar.

Een zangeres die zich zorgen maakt over de wereld, heeft zelf niets geregeld. In haar woongroep zorgen ze <strong>voor elkaar</strong>, zegt ze, en een huisgenoot van 72 heeft vast wel bonen. Lubach vraagt zich af wat die huisgenoot daarvan vindt.

Vroeger werd oom Oscar met zijn voorraad <strong>uitgelachen</strong>; nu vraagt iedereen hem om tips. In Roermond richtten ouderen samen een crisisruimte in. <strong>Het is een kleine moeite</strong>, en je helpt liever een ander dan dat je zelf na één dag bij de buren moet <strong>aankloppen</strong>.""",
            "gloss_b1": "de weerstand = direnç, karşı çıkma • juist = tam da, aksine • in paniek raken = paniğe kapılmak • het schap = raf • zijn zaken voor elkaar hebben = işleri yolunda olmak • klaarliggen = hazır durmak • de woongroep = ortak yaşam evi • vast wel = mutlaka • zich afvragen = merak etmek • uitlachen = biriyle alay etmek, gülmek • inrichten = döşemek, düzenlemek • liever … dan = -mektense … tercih etmek",
            "b2": """Dat er zoveel <strong>weerstand</strong> is tegen het <strong>inslaan</strong> van wat flessen water, vindt Lubach fascinerend. Een minister vertrouwt op de winkel in zijn dorp, alsof die bij een stroomuitval gewoon open blijft.

Die collectieve <strong>laksheid</strong> maakt ons volgens hem makkelijk te ontregelen. In Apeldoorn volstond het advies om kraanwater te koken voor een stormloop op flesjes. In Kopenhagen hebben zelfs de pinguïns <strong>hun zaken beter voor elkaar</strong>.

Opvallend is dat ook mensen die zich druk maken over de toestand in de wereld, er zelf vaak <strong>van uitgaan</strong> dat een ander het wel regelt. Een zangeres rekent op de bonen van haar 72-jarige huisgenoot. Wie niets in huis heeft, klopt straks aan bij wie dat wel heeft.

Je hoeft geen prepper te worden, maar een beetje oom Oscar kan geen kwaad. In Roermond hebben senioren hun kelder als crisisruimte <strong>ingericht</strong> om minstens drie dagen <strong>zelfredzaam</strong> te zijn. Ze <strong>deden geen half werk</strong>: er staat zelfs een noodaggregaat. Dat ze het niet aan de praat kregen? <strong>Zul je altijd zien.</strong>""",
            "gloss_b2": "inslaan = stoklamak, bol bol almak • alsof = sanki • de laksheid = gevşeklik, umursamazlık • ontregelen = düzenini bozmak • de stormloop = hücum • zich druk maken over = dert etmek • ervan uitgaan dat = varsaymak • rekenen op = güvenmek • kan geen kwaad = zararı olmaz • zelfredzaam = kendi başının çaresine bakabilen • het noodaggregaat = acil durum jeneratörü • aan de praat krijgen = çalıştırmayı başarmak • zul je altijd zien = hep böyle olur zaten",
            "c1": """Niets illustreert onze welvaart beter dan de <strong>weerstand</strong> tegen een paar flessen water. Dat drinkwater ooit schaars zou kunnen worden, gaat velen het voorstellingsvermogen te boven, tot en met een minister die blindvaart op de dorpswinkel.

Lubach spreekt van collectieve <strong>laksheid</strong>, die ons bovendien uiterst ontregelbaar maakt. Een kookadvies in Apeldoorn ontaardde binnen een dag in gegraai bij de schappen.

Zijn scherpste pijlen bewaart hij voor wie wél de noodklok luidt, maar zelf niets regelt. Solidariteit klinkt sympathiek, maar komt in de praktijk neer op teren op andermans voorraad. Achter het vriendelijke 'we zorgen voor elkaar' schuilt zo een <strong>scheve</strong> verdeling: de een bereidt zich voor, de ander schuift aan.

Daartegenover staat oom Oscar, de ooit bespotte prepper die alsnog gelijk krijgt, en een groep Roermondse senioren die hun kelder tot schuilplaats ombouwde. <strong>Zelfredzaamheid</strong> is in deze lezing geen egoïsme, maar juist een voorwaarde om anderen te kunnen bijstaan. Dat is de ernstige kern van een verder uitgelaten slotpleidooi.""",
            "gloss_c1": "schaars = kıt • het voorstellingsvermogen te boven gaan = hayal gücünü aşmak • blindvaren op = körü körüne güvenmek • ontaarden in = (kötü bir şeye) dönüşmek • het gegraai = kapışma • de noodklok luiden = alarm zilini çalmak • neerkomen op = … demeye gelmek • teren op = -in sırtından geçinmek • scheef = dengesiz, eğri • aanschuiven = sofraya oturmak • bespot = alay edilen • alsnog = sonunda yine de • bijstaan = destek olmak • uitgelaten = coşkulu",
            "woorden": ["l-hybride-w23", "l-hybride-w24", "l-hybride-w25", "l-hybride-w26", "l-hybride-w27", "l-hybride-w28", "k485", "n-station-w3"],
            "uitdrukkingen": ["l-hybride-u15", "l-hybride-u16", "l-hybride-u17", "l-hybride-u18", "l-hybride-u19", "l-hybride-u20"],
            "toets": [
                mc("d6q1", "A2", "begrip", "Waarom was er paniek in Apeldoorn?", ["Mensen moesten hun kraanwater eerst koken", "De supermarkt was gehackt", "Er was drie dagen geen stroom"], "Er was gewoon water; het moest alleen eerst gekookt worden."),
                mc("d6q2", "B1", "begrip", "Wat is de boodschap van Lubach aan het eind?", ["Bereid je een beetje voor, dan kun je ook anderen helpen", "Verhuis naar Roermond", "Je buren regelen het wel voor je"], "Wees niet degene die na één dag al bij de buren moet aankloppen."),
                gap("d6q3", "B1", "woorden", "Vroeger werd oom Oscar ___, maar nu vraagt iedereen hem om tips.", ["uitgelachen", "ingeslagen", "aangeklopt"], "Iemand uitlachen = lachen om iemand omdat je hem dom of raar vindt."),
                mc("d6q4", "B2", "uitdrukkingen", "Je staat eindelijk bij de bus en dan gaat het regenen. Wat zeg je?", ["Zul je altijd zien!", "Geen half werk!", "Voor elkaar!"], "Zul je altijd zien = typisch, zo gaat het altijd (over iets vervelends)."),
                gap("d6q5", "B2", "grammatica", "Je helpt liever een ander ___ dat je zelf gered moet worden.", ["dan", "als", "omdat"], "Liever … dan (dat) …: vergelijken met twee hele zinnen."),
            ],
        },
    ],

    "grammatica": """1) Zowel … als … : twee dingen samen
• Er worden zowel militaire als niet-militaire middelen gebruikt.
• Zowel bedrijven als overheden zijn te laat.
2) Zouden + voltooid deelwoord: het is nog niet zeker
De krant schrijft zo over een verdachte. (Türkçedeki 'iddiaya göre, -mış')
• De jongens zouden netwerken in kaart hebben gebracht.
• Hij zou voor Rusland hebben gewerkt.
3) Als-zin zonder 'als': het werkwoord komt vooraan
• Als je niets doet, gaat hij verder. → Doe je niets, dan gaat hij verder.
• Als de stroom uitvalt, is de winkel dicht. → Valt de stroom uit, dan is de winkel dicht.
4) Liggen / staan / zitten + te + infinitief
• Het eten ligt te rotten. • Mensen staan buiten te wachten.""",

    "toets": [
        mc("t1", "B1", "begrip", "Wat is de hoofdvraag van de hele video?", ["Is Nederland klaar voor de hybride oorlog?", "Hoe word je een goede hacker?", "Wie wint de oorlog in Oekraïne?"], "Lubach onderzoekt of overheid, bedrijven en gewone mensen zijn voorbereid."),
        mc("t2", "B1", "begrip", "Wie is volgens de video het best voorbereid?", ["De ouderen in Roermond", "De mensen in het straatinterview", "De zangeres in de woongroep"], "Zij hebben samen een crisisruimte met een noodaggregaat ingericht."),
        mc("t3", "B2", "begrip", "Wat hebben de supermarkt met wachtwoord 12345 en de mensen op straat gemeen?", ["Ze nemen hun digitale veiligheid niet serieus genoeg", "Ze zijn door de politie opgepakt", "Ze hebben allemaal een noodpakket"], "Beide voorbeelden laten zien dat zelfs de basis vaak niet op orde is."),
        mc("t4", "B2", "begrip", "Waarom vertelt Lubach over de helikopter van 2007?", ["Om te laten zien dat de stroom ook zonder vijand kan uitvallen", "Om te laten zien dat Rusland toen al aanviel", "Omdat helikopters verboden moeten worden"], "Ook wie niet in het Russische gevaar gelooft, heeft dus iets aan een voorraad."),
        gap("t5", "B1", "woorden", "Door de ___ werkte de verwarming twee dagen niet.", ["stroomuitval", "steun", "opdracht"], "De stroomuitval = het moment dat er geen elektriciteit meer is."),
        gap("t6", "B2", "woorden", "Vanwege de storm moeten we wat extra eten en water ___.", ["inslaan", "uitlokken", "platleggen"], "Inslaan = veel tegelijk kopen als voorraad."),
        mc("t7", "B2", "woorden", "Wat is een doelwit?", ["Iets of iemand die wordt aangevallen", "Een plan voor de toekomst", "Een doelpunt bij voetbal"], "Het doelwit = waar de aanval op gericht is."),
        mc("t8", "B1", "uitdrukkingen", "'Wie zit hierachter?' Wat wil je weten?", ["Wie dit geregeld of gedaan heeft", "Wie er op de stoel achter je zit", "Wie er te laat is"], "Ergens achter zitten = de (geheime) organisator of oorzaak zijn."),
        gap("t9", "B1", "uitdrukkingen", "Heb je al je papieren op ___? Morgen is de afspraak.", ["orde", "werk", "moeite"], "Iets op orde hebben = alles is geregeld en klopt."),
        mc("t10", "C1", "uitdrukkingen", "Iemand groet jou nooit en nu groet jij hem ook niet meer. Wat doe je?", ["Je betaalt hem met gelijke munt terug", "Je ligt er wakker van", "Je doet geen half werk"], "Met gelijke munt terugbetalen = iemand precies zo behandelen als hij jou behandelt."),
        gap("t11", "B2", "grammatica", "Valt de stroom uit, ___ gaat de winkel dicht.", ["dan", "dat", "omdat"], "Als-zin zonder als: werkwoord vooraan, en daarna vaak 'dan'."),
        mc("t12", "B2", "grammatica", "Welke zin zegt dat iets nog niet bewezen is?", ["De man zou de brand hebben gesticht.", "De man heeft de brand gesticht.", "De man sticht een brand."], "Zou … hebben gesticht = men zegt het, maar het staat nog niet vast."),
    ],
}
