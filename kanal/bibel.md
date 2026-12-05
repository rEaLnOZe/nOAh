# Serienbibel – Finanz-Shorts im Motion-Design

Arbeitstitel Kanal: **Geldmechanik** (Name vor dem Launch auf Verfügbarkeit prüfen; kein Bezug zu „kurz gesagt“).
Grundlage: `analyse.md`. Jede Regel hier ist ein Muster aus dem Vorbild, übertragen auf Geld im deutschen Alltag. Inhalte, Figuren, Farben, Musik und Stimme des Vorbilds werden nicht übernommen.

## 1. Format

| Punkt | Regel |
|---|---|
| Plattform | YouTube Shorts, zusätzlich TikTok/Reels möglich |
| Auflösung | 1080×1920, 30 fps |
| Länge | 55–75 s (Ziel 65 s) |
| Text | 150–185 gesprochene Wörter, 11–17 Sätze |
| Sprechtempo | 145–165 Wörter/Minute (Piper „Thorsten“, length_scale ~0,95) |
| Stimme | deutsche Offline-Stimme, gleichbleibend in jeder Folge |
| Untertitel | eingebrannt, immer, weil viele ohne Ton schauen |
| Musik | leises, ruhiges Bett (eigenes oder lizenzfrei mit Nachweis), −20 dB unter der Stimme |
| Ansprache | „du“, 8–15× pro Folge |
| Thema | ein Geld-Mechanismus aus dem deutschen Alltag, der dich direkt betrifft |
| Tabu | keine Anlage-, Kredit- oder Steuerberatung für Einzelne, keine Produktempfehlungen, keine Affiliate-Links |

## 2. Hook-Regeln (0–3 s)

1. **Frame 0 zeigt schon die Aussage**: Titelzeile groß im Bild plus Hauptobjekt. Nie schwarz, nie Logo.
2. **Satz 1 = Titel** (wörtlich oder als Antwort), 4–7 Wörter, nach spätestens 2,0 s fertig gesprochen.
3. **Satz 2 beginnt vor 2,6 s** und liefert entweder ein **Versprechen** („So funktioniert die Falle.“) oder einen **harten Beleg** (eine geprüfte Zahl).
4. Kein Intro, keine Begrüßung, kein Kanalname, kein „In diesem Video“.
5. Der Hook ist ein **Paradox** oder eine **Frage mit Fallhöhe für dich**, kein neutraler Fakt.

## 3. Aufbau (Dramaturgie)

| Zeit | Block | Inhalt |
|---|---|---|
| 0–3 s | Hook | Titel-Satz + Versprechen/Zahl |
| 3–30 s | Mechanik | Kausalkette mit 4–6 Gliedern, jedes ein konkreter Alltagsmoment; das System bekommt früh einen **Namen** („Dispo-Spirale“) |
| ~45 % | Wendung | „Aber …“: Skalierung, Gegenrechnung oder überraschende Ursache |
| 30–55 s | Beweis | 1–3 Zahlen, jede übersetzt: Gesamtzahl → pro Monat/Tag → Alltagsobjekt (Döner, Netflix-Abo, Tankfüllung) |
| 55–65 s | Ausweg | ein neutraler, allgemeiner Ausweg oder eine Einordnung, Name des Systems wieder aufgreifen |
| letzte 1–2 s | Schluss | Kurzsatz als Pointe, der zum Loop zurück auf den Anfang passt; keine Abo-Bitte |

Sprachregeln: Sätze im Mittel 10–14 Wörter, alle 3–4 Sätze ein **Kurzsatz mit 3–5 Wörtern** als Taktgeber. Kausalketten statt Aufzählungen. Jede Zahl mit Quelle in `quellen` der Folge.

## 4. Look

**Grammatik vom Vorbild übernommen:** flaches Vektor-Motion-Design, keine Fotos, keine echten Personen, Objekte mit Gesichtern, ein wachsendes Diagramm statt Folien, Bildwechsel alle 2–4 s, Untertitel im unteren Bereich.

**Eigene Marke, bewusst anders:** heller Papiergrund statt dunklem Weltraum, dicke Tinten-Outlines, Geldfarben.

| Rolle | Wert |
|---|---|
| Grund | `#F3EDE2` (warmes Papier), Szenenflächen `#E6DCCB` |
| Tinte (Outlines, Text) | `#1D2130`, Outline 6 px, Ecken rund |
| Geld/positiv | `#1E9E6A` |
| Gold/Hervorhebung | `#F2B33D` |
| Warnung/Kosten | `#E5533C` |
| Kühl/Neutral | `#5A9BD8` |
| Schatten | flacher Versatz 8 px in `#1D2130` mit 100 %, kein Blur |
| Headline-Schrift | Archivo Black (bundled), 92–130 px |
| Untertitel-Schrift | Nunito 900 (bundled), 64 px, Tinte auf Gold-Pille für Schlüsselwörter |
| Figuren | geometrische Objekte (Münze, Karte, Konto, Kalender) mit **zwei Punktaugen + Strichmund**, keine Pupillen-Glanzpunkte |
| Bewegung | Ein-/Ausblenden mit `back.out(1.6)` 0,35 s, Wechsel per Wisch oder Morph, Kamera-Punch-in auf Pointen 1,0 → 1,08 |
| Safe Zone | alles Lesbare zwischen 288 und 1248 px Höhe, 120–888 px Breite |

Verboten: dunkelvioletter/blauer Weltraumgrund, Vögel, Neon-Glow, Fotos, Stock-Footage, Emojis als Icons, Bullet-Slides, drei Karten nebeneinander.

## 5. Untertitel

- 2–4 Wörter pro Einblendung, wortgenau zur Stimme getimed.
- Position: Mitte bei 1120–1240 px Höhe (innerhalb der Safe Zone).
- Schlüsselwörter (Zahlen, Systemname) auf Gold-Pille, sonst Tinte auf Papier mit 6 px Papierkontur.

## 6. Titel-Formel

Muster (Fragezeichen und „du/dein“ bevorzugt, max. 50 Zeichen):

- **Warum [Alltagsding] dich [Verlust] kostet** – „Warum dein Dispo dich arm macht“
- **Paradox:** „Arm sein ist teuer“-Typ – „Sparen macht dich ärmer“
- **Was passiert, wenn du …?**
- **Wie viel kostet dich [X] wirklich?**

Vermeiden: „Wie funktioniert X?“, Clickbait ohne Einlösung, Großbuchstaben-Titel.

Beschreibung: 1 Satz These + 1 Satz Andeutung der Auflösung, dann „Quellen:“ mit Links, dann Hinweis „Keine Anlage-, Kredit- oder Steuerberatung.“, dann 3–5 Hashtags (#geld #finanzen #shorts + Thema).

## 7. Thumbnail-Stil

- 1080×1920, Text im oberen Drittel (300–700 px), 2–3 Zeilen Archivo Black, ein Wort in Gold oder Warnrot.
- Text darf zugespitzter sein als der Titel.
- Darunter **eine** Figur mit klarer Emotion (Angst, Schock, Zufriedenheit) und eine Zahl.
- Papiergrund, keine Collagen, nicht mehr als 7 Wörter.

## 8. Eigenständigkeit (Monetarisierung)

Jede Folge: eigenes Thema, eigenes Skript, eigene Szenen und eigene Zahlen. Keine Vorlagen-Massenproduktion mit ausgetauschten Wörtern, kein Wiederverwerten fremder Clips. Wiederkehrend sind nur Look, Stimme und Struktur.

## 9. Prüfliste je Folge

- [ ] Hook-Satz nach ≤ 2,0 s fertig, Satz 2 startet ≤ 2,6 s
- [ ] Frame 0 zeigt Titelzeile + Hauptobjekt
- [ ] jede Zahl mit Quelle geprüft
- [ ] kein Bild länger als 4 s ohne Bewegung oder Neuigkeit
- [ ] alle Texte in der Safe Zone und ≥ 48 px
- [ ] roter Faden: ein System, ein Name, Kausalkette, Wendung, Ausweg
- [ ] Länge 55–75 s
- [ ] keine individuelle Beratung
