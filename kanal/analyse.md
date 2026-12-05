# Analyse: Kurzgesagt-Shorts als Vorbild für einen deutschen Finanz-Shorts-Kanal

Stand: 05.12.2026. Kennzeichnung: **[belegt]** = aus den geladenen Daten nachweisbar (Quelle/Zahl steht dabei). **[vermutet]** = Allgemeinwissen über den Kanal oder Interpretation.

---

## 1. Datengrundlage

| Quelle | Inhalt | Status |
|---|---|---|
| `shorts.json` (yt-dlp `--flat-playlist`) | 50 neueste Shorts: ID, Titel, gerundete Aufrufe | vollständig **[belegt]** |
| `videos.json` | 50 neueste Langvideos (Titel, Aufrufe, Dauer), nur Kontext | vollständig **[belegt]** |
| `subs/*.en.vtt` | Automatische englische Untertitel mit Wort-Zeitstempeln für 4 der Top-5-Shorts | für 2cK8l5Yg5w8 („The Deadliest Thing in Your Kitchen“) **fehlen sie** (in der info.json steht `automatic_captions` ohne `en`) **[belegt]** |
| `subs/*.info.json` | Dauer, Upload-Datum, exakte Aufrufe, Likes, Kommentare, Beschreibung, Tags, „Most replayed“-Heatmap (100 Punkte) | für alle Top 5 **[belegt]**; Kapitel: keine |
| `thumbs/*.jpg` | Shorts-Thumbnails (9:16) | 11 echte Bilder; 5 Platzhalter (~1 KB) ohne Bild: 39Hc0MZtE4w, 3X0UcSRQOY4, NKeZ_HRk_O8, YqAI0oqtt7w, hCkyIuXEGGk – also **keine Thumbnails der 4 schwächsten Shorts** und keins von „Dust Is Not What You Think“ **[belegt]** |
| `subs/*.webp` | 16:9-Varianten der Top-5-Thumbnails (gleiches Motiv, unscharf erweitert; bei tZ8i1RxGSYM anderer Frame: Erde ohne Text) | **[belegt]** |

Was fehlt und warum:
- **Keine Videodateien, keine Frames, kein Audio.** YouTube blockt die Umgebung aktuell als Bot (in `err.txt` stehen 403-Proxy-Fehler beim Abruf). Aussagen über Animation, Schnittfrequenz, Farbführung im Video, Musik und Sounddesign sind deshalb nur **[vermutet]**, außer sie sind auf einem Thumbnail sichtbar (viele Shorts-Thumbnails sind Video-Frames mit eingebrannten Untertiteln, das liefert ein paar echte Einblicke).
- **Keine Retention-Daten.** Die Heatmap ist YouTubes normierte „Most replayed“-Kurve, keine Zuschauerbindung. Sie wird unten nur vorsichtig genutzt.
- **Altersverzerrung:** In der Liste sind die Shorts neu → alt sortiert. Die 5 schwächsten sind exakt die 5 neuesten (Index 0–4) **[belegt]**. Ihre niedrigen Zahlen sind deshalb zum großen Teil Alterseffekt, kein Qualitätsurteil **[vermutet]**. Für Musteraussagen vergleiche ich deshalb zusätzlich nur die 42 Shorts ab Index 8.
- Aufrufe in `shorts.json` sind gerundet (z. B. 3,8 Mio.); exakte Werte nur für die Top 5 aus info.json.

Rahmendaten **[belegt]**: 25,8 Mio. Abonnenten (`channel_follower_count`). Median der 50 Shorts: 1,3 Mio. Aufrufe, Mittel 1,77 Mio., Summe 88,4 Mio. Index 45 („Why Does Cocaine Feel So Good?“) ist vom 19.02.2026 → 45 Shorts in rund 9,5 Monaten, also gut 1 Short pro Woche. Alle Top 5 sind 1080×1920, 60 fps, Kategorie „Education“.

---

## 2. Top 10 und Flop 5

### Top 10 (nach Aufrufen) **[belegt]**

| # | Titel | Aufrufe | Titeltyp |
|---|---|---|---|
| 1 | The Deadliest Thing in Your Kitchen | 5,39 Mio. | Superlativ + „Your“ + Gefahr |
| 2 | Why Does Cocaine Feel So Good? | 4,40 Mio. | Warum-Frage, Tabu |
| 3 | Can Earth Run Out of Water? | 4,20 Mio. | Ja/Nein-Frage, Bedrohung |
| 4 | The World’s Most Average Person | 3,92 Mio. | Superlativ, Statistik-Neugier |
| 5 | Why Being Poor Is Expensive | 3,89 Mio. | Paradoxe Behauptung |
| 6 | The Virus We Almost Beat | 3,5 Mio. | Story/Rückschlag |
| 7 | Processed Food Won’t Kill You | 3,3 Mio. | Widerspruch zu Alltagsglauben |
| 8 | What If You Never Slept? | 3,1 Mio. | What-if + „You“ |
| 9 | Dust Is Not What You Think | 3,1 Mio. | „Ist nicht, was du denkst“ |
| 10 | Could Humans Evolve Flight? | 3,1 Mio. | Ja/Nein-Frage (gleichauf: „Let’s Tie All Planets Together“, 3,1 Mio.) |

### Flop 5 (alle 50) **[belegt]**

| Titel | Aufrufe | Index (0 = neuestes) |
|---|---|---|
| Something in Your Kitchen Could Save Millions of Lives! | 284 Tsd. | 0 |
| What Happens If We Spin the Earth Twice as Fast? | 345 Tsd. | 1 |
| How Many People Can You Feed with a Dollar? | 449 Tsd. | 2 |
| Cool Down Your Room... With a FRIDGE? | 463 Tsd. | 3 |
| What Is Food Fortification? | 563 Tsd. | 4 |

### Flop 5 ohne die 8 neuesten (altersbereinigt) **[belegt]**

| Titel | Aufrufe |
|---|---|
| Your Skeleton Is Electric | 571 Tsd. |
| Building a Secret Moon Base | 703 Tsd. |
| Queen Ant Clones Another Species | 727 Tsd. |
| Pigeons Are GPS Drones | 784 Tsd. |
| What the Flu Does to Your Body | 801 Tsd. |

### Was Top von Flop unterscheidet

- **Fragezeichen-Titel:** Von den 21 stärksten der 42 Shorts ab Index 8 enden 8 mit „?“, von den 21 schwächeren nur 1 **[belegt]**. Median aller Fragetitel (n = 9): 2,7 Mio. gegenüber 1,45 Mio. Gesamtmedian (ab Index 8) **[belegt]**.
- **Direkte Ansprache („You/Your“):** obere Hälfte 8, untere Hälfte 4 Titel **[belegt]**; Median der „You“-Titel 2,15 Mio. **[belegt]**.
- **Widerspruch zum Alltagswissen** („Processed Food Won’t Kill You“, „Dust Is Not What You Think“, „Why Being Poor Is Expensive“, „Your Brain Peaked at Birth“ 1,7 Mio.): Median dieser Gruppe 2,4 Mio. (n = 8, eigene Einordnung) **[belegt]** für die Zahlen, **[vermutet]** für die Gruppierung.
- **Mechanik-Titel „How X Works“ sind schwächer:** „How ADHD Medication Works“ 1,0 Mio., „How Antidepressants Work“ 1,4 Mio., „How Caffeine Works“ 1,3 Mio., „How Does Ketamine Work?“ 1,0 Mio. – dagegen „Why Does Cocaine Feel So Good?“ 4,4 Mio. bei sehr ähnlichem Thema **[belegt]**. Gleicher Stoff, anderer Winkel: Lust/Tabu-Frage schlägt Lehrbuchfrage **[vermutet]**.
- **Reine Fakten-Aussagen ohne Bezug zum Zuschauer** stehen unten: „Pigeons Are GPS Drones“, „Queen Ant Clones Another Species“, „Your Skeleton Is Electric“ (trotz „Your“) **[belegt]**. Gemeinsam ist ihnen: Kuriosität ohne Konsequenz für dein Leben **[vermutet]**.
- **Themen:** In den Top 10 dominieren Körper/Gesundheit/Ernährung (Küche, Kokain, Schlaf, Processed Food) und Menschheitsfragen mit persönlicher Fallhöhe (Wasser, Armut, Durchschnittsmensch) **[belegt]** für die Titel. Reine Weltraum-/Tier-Fantasie schafft es nur einmal („Let’s Tie All Planets Together“) **[belegt]**.
- **Gefahr allein reicht nicht:** Titel mit Gefahr/Krankheit (z. B. „This Parasite Won’t Die“ 1,0 Mio., „Why Ebola Keeps Coming Back“ 1,0 Mio.) haben Median 1,3 Mio. – genau Kanalschnitt **[belegt]**. Gefahr funktioniert, wenn sie *dich* betrifft („in Your Kitchen“) **[vermutet]**.
- **Fortsetzung schwächer als Original:** „Something in Your Kitchen Could Save Millions of Lives!“ (284 Tsd., neuestes) greift das Top-1-Muster auf, liegt aber (noch) am Ende **[belegt]**; ob das Alter oder der positive statt bedrohliche Dreh der Grund ist, lässt sich nicht trennen **[vermutet]**.

---

## 3. Hook – Aufbau – Tempo – Look – Titel – Thumbnail

### 3.1 Kennzahlen der 4 Top-Shorts mit Untertiteln **[belegt]**

Quelle: VTT-Wortzeitstempel, Duplikatzeilen entfernt, `>>` und `[music]` nicht gezählt. Dauer aus info.json.

| Short | Dauer | Wörter | Sätze | WPM (über Dauer) | Ø Satzlänge (Median) | kürzester/längster Satz | Sätze bis erste Zahl (Ziffer) | Ziffern-Zahlen gesamt | „you/your“ | „we/our/let's“ |
|---|---|---|---|---|---|---|---|---|---|---|
| Cocaine (KTu2V65Iiho) | 72 s | 218 | 17 | 182 | 12,8 (13) | 4 / 25 | keine Ziffer; erste Mengenangabe „tens of thousands“ in Satz 15 bei 54,8 s | 0 | 18 | 2 |
| Water (tZ8i1RxGSYM) | 78 s | 207 | 14 | 159 | 14,8 (13,5) | 5 / 24 | Satz 2, bei 1,9 s („By 2030 … 40% more“) | 10 | 1 | 9 |
| Average Person (Gn-KqiRv0XI) | 71 s | 203 | 11 | 171 | 18,4 (16) | 5 / 42 | Satz 3, bei 7,5 s („2023 … just turned 31“) | 15 | 1 | 1 |
| Being Poor (VYhUa3WC4nU) | 72 s | 204 | 15 | 170 | 13,6 (14) | 4 / 25 | keine einzige Ziffer | 0 | 10 | 0 |
| Kitchen (2cK8l5Yg5w8) | 67 s | – | – | – | – | – | – | – | – | – |

Zusammengefasst **[belegt]**:
- Dauer der Top 5: 67–78 s, Mittel 72 s. Keiner unter einer Minute.
- 203–218 Wörter pro Short, 11–17 Sätze.
- Tempo 159–182 Wörter/Minute, Mittel ca. 170. Gesprochen wird praktisch durchgehend: Sprache beginnt bei 0,00 s und endet rund 1 s vor Schluss (z. B. 70,9 s bei 72 s Dauer).
- Mittlere Satzlänge 13–18 Wörter, aber jedes Skript hat 4–5-Wort-Sätze als Pointen (siehe 3.3).
- Zahlen sind kein Pflichtbestandteil: 2 der 4 kommen ohne eine einzige Ziffer aus (Cocaine, Poor), 2 sind zahlendicht (10 bzw. 15 Ziffern = alle 5–7 s eine).
- Durchgehend Musik: `[music]`-Marker über die ganze Länge, in „Being Poor“ ein hörbarer Musik-Akzent direkt nach dem Hook (3,9–4,2 s) **[belegt]** für die Marker, **[vermutet]** für deren Wirkung.

### 3.2 Hook: die ersten ~3 Sekunden, Satz für Satz **[belegt]**

| Short | Satz 1 (Zeit) | Satz 2 (Zeit) | Muster |
|---|---|---|---|
| Cocaine | „Why does cocaine feel so good?“ (0,00–1,96 s) | „Let's try it so you don't have to.“ (2,64–4,28 s) | Titel wörtlich als erster Satz → Versprechen/Spielregel mit „you“ |
| Water | „We're running out of water.“ (0,00–1,24 s) | „By 2030, we're projected to need 40% more fresh water than Earth can supply.“ (1,88 s ff.) | Titelfrage wird sofort als Behauptung beantwortet → harte Zahl als Beweis |
| Average Person | „Who's the world's most average person?“ (0,00–1,76 s) | „It's a close call, but as there are slightly more men than women, the average person is male.“ (2,44 s ff.) | Titel als Frage → erste Teilantwort noch vor Sekunde 3 |
| Being Poor | „Being poor is expensive.“ (0,00–1,20 s) | „Here's how the trap works.“ (2,08–3,20 s) | Titel wörtlich als paradoxe Behauptung → Erklärversprechen („trap“ = Problemframe) |
| Kitchen | keine Untertitel. Beschreibung: „Sugar, salt, cinnamon, saffron... which common kitchen ingredient is the deadliest?“ | – | Aufbau vermutlich Aufzählung + Rätselfrage **[vermutet]** |

Ableitbare Hook-Regeln:
- **Satz 1 = Titel** (wörtlich oder als Antwort darauf), in allen 4 Fällen **[belegt]**. Er ist 4–6 Wörter lang und nach 1,2–2,0 s fertig **[belegt]**.
- **Satz 2 startet zwischen 1,9 und 2,6 s** und liefert entweder ein Versprechen („Here's how the trap works“, „Let's try it so you don't have to“) oder sofort den ersten Beweis (Zahl/Teilantwort) **[belegt]**.
- Kein Intro, keine Begrüßung, kein Kanalname, keine Vorrede **[belegt]** (erstes Wort bei 0,00 s).
- Heatmap („Most replayed“): Bei allen 5 fällt die Kurve von 1,0 bei 0 s auf 0,27–0,42 bei 3–4 s **[belegt]**. Das ist Normierung und Wiederholungsverhalten, keine Abbruchrate; es zeigt aber, dass der Anfang mit Abstand am häufigsten gesehen wird **[vermutet]**.

### 3.3 Aufbau (Dramaturgie) **[belegt]** mit Zeitstempeln

Alle vier folgen grob: **Hook (0–4 s) → Mechanismus/Belege → Wendung → Einordnung/Lösung/Moral am Ende.**

| Short | Wendung (erster „Twist“) | Anteil der Laufzeit | Schluss |
|---|---|---|---|
| Cocaine | 29,80 s „Your brain adapts fast.“ (Kippen von Euphorie zu Abhängigkeit), danach 39,68 s „Even a single use can trigger heart attacks or strokes…“ | 41 % | 65,16 s „We're not here to tell you what to do, but … you should know what it's doing to you.“ |
| Water | 36,00 s „No one is truly safe, but the situation isn't hopeless.“ (Kippen von Bedrohung zu Lösung) | 46 % | 70,64 s „…for the price of a coffee a week, we can still protect what's left.“ |
| Being Poor | 36,80 s „As tough as this is in wealthy countries, the effects in the poorest parts of the world are brutal.“ (Skalierung auf die Welt) | 51 % | 59,44 s „poverty isn't just about having less.“ / 62,92 s „It's a downward spiral.“ / 64,64 s Lösung (Politik) |
| Average Person | 51,36 s „Chances are you both have a lot in common, but the average person is constantly changing.“ (Statisches Bild wird dynamisch) | 72 % | 62,32 s „By 2100 … they'll probably be a woman at the end of the century.“ (Überraschungs-Pointe) |

- Die Hauptwendung liegt bei 41–72 % der Laufzeit, in 3 von 4 Fällen zwischen 41 und 51 %, also ungefähr in der Mitte **[belegt]**.
- Wendungen werden mit „but“ eingeleitet oder durch einen Kurzsatz markiert **[belegt]**.
- **Kurzsätze als Pointen/Kapiteltrenner** (4–5 Wörter): „Your brain adapts fast.“ (29,8 s), „Scientists call this water bankruptcy.“ (14,4 s), „And forget about getting sick.“ (25,7 s), „It's a downward spiral.“ (62,9 s), „But what's he actually like?“ (17,8 s) **[belegt]**.
- **Begriff prägen:** „water bankruptcy“ (14,4 s), „the trap“ (2,1 s), „the cycle of poverty“ (27,9 s), „downward spiral“ (62,9 s) – ein abstraktes System bekommt ein griffiges Etikett **[belegt]**.
- **Kausalketten statt Aufzählungen:** „Being Poor“ reiht 5 Ursache-Wirkung-Glieder: Gehaltsende → Mahngebühren/Überziehung (8,2 s) → Kurzkredit mit hohen Zinsen (13,8 s) → Auto verkaufen → längerer Arbeitsweg → Jobrisiko (20,7 s) → Krankheit (25,7 s) → Stress, keine Planung (27,9 s) **[belegt]**.
- **Positiver/handlungsorientierter Abschluss** in 3 von 4 (Water: Lösung + Kosten; Poor: Politik; Cocaine: Aufklärung ohne Moralpredigt) **[belegt]**. Keine Abo-Aufforderung im gesprochenen Text **[belegt]**.
- Heatmap-Ende: Bei Cocaine steigt „Most replayed“ von ~0,00 (ab 37 s) auf 0,17 am Ende, bei Being Poor auf 0,09, bei Water auf 0,08–0,09; bei Kitchen und Average Person nicht **[belegt]**. Deutet auf Wiederholen/Loopen des Schlusses hin **[vermutet]**.

### 3.4 Tempo

- ~170 WPM, also zügig, aber nicht gehetzt **[belegt]**. Zum Vergleich: deutsches Sprechtempo liegt bei gleicher Informationsmenge meist niedriger in Wörtern, weil die Wörter länger sind; für deutsche Skripte eher 140–160 Wörter/Minute ansetzen **[vermutet]**.
- Neue Information im Schnitt alle 4–6 s (11–17 Sätze auf 71–78 s) **[belegt]**.
- Die Erzählstimme ist laut Beschreibung Steve Taylor, die feste Kurzgesagt-Stimme **[belegt]** (info.json: „The Kurzgesagt voice is from Steve Taylor“).
- Schnittfrequenz im Video: unbekannt, keine Frames **[vermutet]**: ein Bildwechsel pro Satz oder Halbsatz, also alle 2–4 s.

### 3.5 Look

Sichtbar auf den Thumbnails, die Video-Frames sind **[belegt]**:
- Flacher Vektor-/Flat-Design-Stil, keine Fotos, keine echten Menschen; runde, freundliche Formen, leichte Verläufe und Glows (alle 11 echten Thumbnails).
- Hochgesättigte Farben auf dunkelblau-violetten Hintergründen (Cocaine, Processed Food, Virus, Flight, Planets, Polio, Never Slept) oder hellen Pastellflächen (Kitchen, Average Person, Water oben).
- **Gesichter/Augen auf fast allem:** 10 von 11 Thumbnails haben eine Figur oder ein vermenschlichtes Objekt mit Augen (Burger mit Gesicht, Virus mit Grinsen, Planeten mit Gesichtern, Polio-Virus mit roten Augen). Nur der Water-Split-Screen nicht.
- **Eingebrannte Untertitel:** weiße, kleingeschriebene, runde Sans-Serif mit dünner dunkler Kontur, mittig bei ca. 75–80 % Bildhöhe, 2–4 Wörter pro Einblendung („mass migration“, „and divided it evenly,“, „That doesn't mean“, „to make a comeback.“, „20% of your body's“).
- **Datenvisualisierung als Grafik-Elemente:** „What If You Never Slept?“ zeigt Prozent-Pills („20%“, „80%“) mit Linie zum Objekt und ein Banner „Energy Consumption“.
- **Split-Screen** (Water: zwei Szenen übereinander, oben Ernte, unten Autokolonne auf Dürreboden).
- Sponsor-Hinweis als kleine Pille oben rechts: „This short was made possible through a grant by the Gates Foundation“ (Being Poor, Polio).

Nicht sichtbar, nur **[vermutet]**: weiche Kamerafahrten/Zooms, viel Bewegung in Hintergründen, Partikel, Szenenwechsel über Morphing; dichtes Sounddesign mit Effekten auf jeder Aktion.

### 3.6 Titel-Muster **[belegt]** (Zahlen aus Abschnitt 2)

- Kurz: im Schnitt 4,6–5,1 Wörter.
- Fragen („Why …?“, „Can …?“, „What If …?“) liegen deutlich über dem Median (2,7 Mio. vs. 1,45 Mio.).
- „You/Your“ im Titel hilft (Median 2,15 Mio.).
- Paradox/Widerspruch: „Being Poor Is Expensive“, „Processed Food Won’t Kill You“, „Dust Is Not What You Think“.
- Superlativ: „The Deadliest …“, „The World’s Most Average …“.
- Titel = erster gesprochener Satz (siehe 3.2).
- Beschreibung wiederholt die These in einem Satz und deutet die Auflösung an („But avoiding water bankruptcy may be surprisingly affordable.“), dann Quellenlink, Hashtags (#kurzgesagt #learnwithshorts #science + 1–3 Themen-Tags) und ein langer Standard-Block mit Kanälen/Shop/Patreon.
- Tags sind bei allen 5 identisch und bestehen nur aus Tippfehler-Varianten des Kanalnamens („kurzgezagt“, „kurzgesatg“ …) – Tags tragen hier keine Themen-Info.

### 3.7 Thumbnail-Muster **[belegt]** (11 auswertbare Bilder)

- 6 von 11 haben eine **Titel-Grafik** (Kitchen, Cocaine, Poor, Flight, Planets, Polio), 5 sind **reine Video-Frames mit Untertitel** (Water, Average Person, Processed Food, Virus, Never Slept).
- Titel-Grafik: großer, fetter, runder Schriftzug im oberen Drittel, weiß/gelb mit farbiger Kontur oder Glow, 2–3 Zeilen; Figur darunter.
- **Thumbnail-Text weicht oft vom Videotitel ab und ist zugespitzter:** „Something in Your Kitchen **Killed You!**“ (Titel: „The Deadliest Thing in Your Kitchen“), „Can **You** Evolve to **FLY?**“ (Titel: „Could Humans Evolve Flight?“), „Can We Tie All the Planets Together?“ (Titel: „Let’s Tie …“), „POLIO Is BACK“ (Titel: „Why Is Polio Back?“). Identisch nur bei Cocaine und Poor. Also 4 von 6.
- Ein Wort wird hervorgehoben (größer/andere Farbe): „COCAINE“, „FLY?“, „POLIO“, „Killed You!“.
- Bildaussage = Emotion der Figur: tote Figur mit X-Augen (Kitchen), aufgerissene Augen (Cocaine), traurig mit Geldbörse und Preisschildern (Poor).
- Einschränkung: Shorts-Thumbnails sind im Feed weniger wichtig als bei Langvideos, weil Shorts meist per Swipe ohne Thumbnail gesehen werden **[vermutet]**. Ins Gewicht fallen sie auf der Kanalseite und in der Suche **[vermutet]**.

---

## 4. Bezug zu Finanzen

### 4.1 „Why Being Poor Is Expensive“ (VYhUa3WC4nU) **[belegt]**

- 3.889.729 Aufrufe, Platz 5 von 50, ca. 3× Median. Upload 16.04.2026, 72 s.
- Likes 212.049 = **5,45 % der Aufrufe**, zweithöchste Quote der Top 5 (Cocaine 6,0 %, Water 4,8 %, Kitchen 3,66 %, Average 3,64 %). Kommentare 4.300 (0,11 %).
- Von der Gates Foundation gefördert (Hinweis auf dem Thumbnail).
- **Null Ziffern im Skript.** Die Wirkung entsteht aus einer Kausalkette, nicht aus Statistik.
- 10× „you/your“, null „we“: Der Zuschauer steht selbst in der Falle („When you live paycheck to paycheck…“, 4,16 s).
- Aufbau: These (0,0 s) → Versprechen „Here's how the trap works“ (2,1 s) → fünf Alltagsglieder der Kette (4–36 s) → Skalierung auf arme Länder (36,8 s) → Etikett „downward spiral“ (62,9 s) → Lösung über staatliche Maßnahmen (64,6 s).
- Konkrete Finanzbegriffe kommen vor: „late charges“, „overdraft fees“, „short-term loan“, „high interest rates“, „repay far more than you borrowed“, „affordable credit“.

Was das für einen Finanzkanal heißt:
- Das stärkste Finanzthema des Kanals ist **kein Spartipp und kein Investment-Thema, sondern ein Paradox über ein System, in dem der Zuschauer selbst stecken könnte** **[vermutet]** (Beleg: Titelparadox + „you“-Erzählung + hohe Like-Quote).
- Deutsche Entsprechungen mit gleicher Mechanik **[vermutet]**: Dispozins-Spirale, „Buy now, pay later“, Ratenkredite für Konsum, Schufa-Falle, Inkasso-Gebühren, Mietkaution/Kautionskredit, Prepaid-Strom-Zähler, Inflation frisst Bargeld.
- Kausalkette mit 4–6 Gliedern in ~35 s ist das Gerüst; jedes Glied ein konkreter Alltagsmoment **[belegt]** für das Vorbild.
- Die politische Schlussforderung („government intervention“) passt zu einer Stiftungsförderung; ein unabhängiger Finanzkanal sollte am Ende lieber einen konkreten, neutralen Ausweg zeigen (z. B. „So erkennst du die Falle“), ohne individuelle Anlage- oder Kreditempfehlung **[vermutet]**.

### 4.2 „How Many People Can You Feed with a Dollar?“ (39Hc0MZtE4w)

- 449.000 Aufrufe, Platz 48 von 50 **[belegt]**. Drittneuester Short (Index 2) **[belegt]** – das Ergebnis ist also stark vom Alter verzerrt **[vermutet]**.
- Keine Untertitel, keine info.json, kein Thumbnail (Platzhalter) **[belegt]**. Inhalt und Aufbau sind daher nicht auswertbar.
- Formal erfüllt der Titel die Top-Muster (Frage, „You“, konkreter Geldbetrag) **[belegt]**, liegt aber trotzdem unten. Mögliche Gründe, alle **[vermutet]**: (a) Alter; (b) Spenden-/Hilfsthema („feed“ = andere Menschen ernähren) betrifft den Zuschauer nicht selbst, anders als „Being Poor“; (c) Teil einer Ernährungs-/Fortifikationsreihe (mit „What Is Food Fortification?“ 563 Tsd. und „Something in Your Kitchen Could Save Millions of Lives!“ 284 Tsd., beide ebenfalls neu und schwach), vermutlich ebenfalls stiftungsfinanziert.
- Konsequenz für dich: **„Was kann dein Geld?“-Rechenfragen** sind als Format gut, aber der Nutzen muss beim Zuschauer landen („Wie lange reichen 100 € bei dir?“ statt „Wie viele Menschen ernährt ein Dollar?“) **[vermutet]**.

### 4.3 Geld als Übersetzungswerkzeug in Nicht-Finanz-Shorts **[belegt]**

Kurzgesagt nutzt Geldbeträge auch in Themen ohne Finanzbezug, um Größen greifbar zu machen:
- Water: „about 1% of global GDP or 29 cents per person a day“ (49,9 s), „For every dollar spent, society gets nearly seven back“ (60,8 s), „for the price of a coffee a week“ (70,6 s).
- Average Person: „He earns a little over $22 a day, or around $660 a month“ (39,3 s); „almost 8% from sugar, or around 26 sugar cubes“ (25,5 s).

Muster: **große Zahl → Pro-Kopf/Pro-Tag-Wert → Alltagsgegenstand** (Kaffee, Zuckerwürfel). Für einen Finanzkanal ist das die Kerntechnik: Jede Zahl in Euro pro Tag/Monat und in ein Alltagsobjekt übersetzen **[vermutet]**.

### 4.4 Kontext Langvideos **[belegt]**

Finanz-/Wirtschaftsnahe Langvideos laufen gut: „SOUTH KOREA IS OVER“ 16 Mio., „GERMANY IS OVER“ 5,3 Mio., „This AI Company Is Ripping Us Off“ 5,3 Mio. Langvideos dauern meist 10–17 min. Demografie-/Wirtschaftsuntergang mit Länderbezug ist für das Publikum attraktiv; ein deutscher Kanal kann das auf „Was das für dein Geld/deine Rente heißt“ herunterbrechen **[vermutet]**.

---

## 5. Übertragbare Regeln

1. **Erster Satz = Titel**, 4–6 Wörter, nach spätestens 2 s gesprochen. Kein Intro, kein „Hallo“. **[belegt]** (4/4 Shorts)
2. **Zweiter Satz ab ~2 s** liefert ein Versprechen („So funktioniert die Falle.“) oder sofort einen harten Beleg (Zahl). **[belegt]**
3. **Titel als Frage oder Paradox mit „du/dein“.** Fragetitel-Median 2,7 Mio. vs. 1,45 Mio. **[belegt]**; „Wie funktioniert X?“ vermeiden, stattdessen „Warum fühlt sich X so gut an?“-Winkel. **[belegt]** (Cocaine 4,4 Mio. vs. „How … Works“ 1,0–1,4 Mio.)
4. **Länge 65–80 s, ca. 200–220 englische Wörter**; auf Deutsch ca. 160–190 Wörter bei 140–160 WPM. **[belegt]** für Vorbild, **[vermutet]** für deutsche Umrechnung.
5. **11–17 Sätze, Mittel 13–15 Wörter**, dazwischen 4–5-Wort-Pointen als Taktgeber. **[belegt]**
6. **Wendung in der Mitte** (41–51 % der Laufzeit), eingeleitet mit „aber“. **[belegt]**
7. **Kausalkette statt Liste:** 4–6 Glieder, jedes ein konkreter Alltagsmoment (Mahngebühr, Dispo, Kredit …). **[belegt]** (Being Poor)
8. **Systemen einen Namen geben** („Armutsfalle“, „Zinsspirale“), früh einführen, am Ende wieder aufgreifen. **[belegt]** („trap“, „water bankruptcy“, „downward spiral“)
9. **Jede große Zahl übersetzen:** Gesamtbetrag → pro Person/Tag/Monat → Alltagsobjekt („so viel wie ein Kaffee pro Woche“). **[belegt]** (Water, Average Person)
10. **Zahlen gezielt, nicht pflichtschuldig:** entweder zahlendicht (alle 5–7 s eine) oder ganz ohne Ziffern mit starker Kausalkette – beides lief in den Top 5. **[belegt]**
11. **Zuschauer ins Szenario stellen:** „you“ 10–18× pro Short bei den Erzählern im Du-Modus. **[belegt]**
12. **Schluss mit Ausweg oder Einordnung**, keine Abo-Bitte im Text, keine Moralpredigt („Wir sagen dir nicht, was du tun sollst, aber …“). **[belegt]**
13. **Thumbnail: 2–3 Zeilen fetter Text oben, ein Schlüsselwort hervorgehoben, darunter eine Figur mit klarer Emotion**; Thumbnail-Text darf zugespitzter sein als der Titel. **[belegt]** (4/6 Text-Thumbnails weichen ab)
14. **Eingebrannte Untertitel**, 2–4 Wörter pro Einblendung, unteres Viertel, gut lesbar mit Kontur. **[belegt]** (5 Frame-Thumbnails)
15. **Figuren und Objekte mit Augen/Gesicht** (der Euro-Schein, die Kreditkarte, die Zinskurve). **[belegt]** (10/11 Thumbnails), Wirkung **[vermutet]**.

Für Finanzen zusätzlich **[vermutet]**: keine individuelle Anlage-, Kredit- oder Steuerberatung, Quellen in der Beschreibung verlinken (Kurzgesagt verlinkt eine Quellenseite in jeder Beschreibung, **[belegt]**), Beträge in Euro und mit deutschen Beispielen (Dispo, Schufa, Riester, ETF-Sparplan).

---

## 6. Was markenspezifisch für Kurzgesagt ist und NICHT übernommen werden darf

Übernommen werden Muster (Satzbau, Dramaturgie, Tempo, Übersetzungstechnik für Zahlen). Nicht übernommen werden:

- **Name und Wortmarke** „Kurzgesagt“ / „In a Nutshell“, das Logo und jede Anspielung darauf (auch nicht „kurz gesagt“ als Kanalname oder Slogan).
- **Die Vogel-Figuren** (Ente/Kurzgesagt-Vögel, „Bird Army“, Pinguin-Patreon-Motiv) und alle anderen wiedererkennbaren Charaktere des Kanals.
- **Die exakte Farbpalette** und deren typische Kombination (sattes Violett/Dunkelblau mit Neon-Cyan, Gelb, Magenta-Glow). Eigene Palette definieren, z. B. mit Grün/Gold als Geld-Codierung.
- **Der konkrete Zeichenstil** der Figuren (Kopfformen, Augen mit zwei Glanzpunkten, Gesichter auf Planeten/Viren) – „flach und vektorbasiert“ ist ein Genre, die Kurzgesagt-Figurensprache ist Marke.
- **Musik und Sounddesign** (die Kompositionen stammen von einem festen Komponisten/Studio des Kanals **[vermutet]**) – eigene oder sauber lizenzierte Musik nutzen.
- **Die Stimme** (Steve Taylor ist laut Beschreibung die Kurzgesagt-Stimme **[belegt]**) und jede Imitation davon.
- **Intro/Outro, Endkarten, Untertitel-Schriftart** in identischer Form, Beschreibungsblöcke mit „OUR CHANNELS“-Struktur, Shop-/Patreon-Formulierungen.
- **Bilder, Frames, Thumbnails oder Skripttexte** aus den Videos – auch nicht übersetzt. Die Zitate in dieser Analyse dienen nur dem Beleg.
- **Themen 1:1 nachbauen** („Warum Armsein teuer ist“ mit gleicher Kette) ist kein Muster mehr, sondern eine Kopie. Eigene deutsche Fallketten recherchieren.
