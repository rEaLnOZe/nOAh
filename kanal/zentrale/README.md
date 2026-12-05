# Tiny Print Zentrale

Online (privat): https://claude.ai/artifact/SkBCPWhqUdmUPYPvgoe11L (slug d07bbb7a-1bc8-49f9-a1da-98d9422b455b). "An Claude senden" geht dort als Kommentar an die Cloud-Sitzung.

## Lokal mit Claude Code (empfohlen)
Voraussetzung: Node 18+, Claude Code installiert und angemeldet (`claude` läuft im Terminal), dieses Repo geklont, Branch `claude/kind-ramanujan-8ygjjz`.
- Mac: `kanal/zentrale/start-zentrale.command` doppelklicken. Windows: `kanal\zentrale\start-zentrale.bat`. Oder im Repo: `node kanal/zentrale/bridge.mjs`, dann http://localhost:4747
- "An Claude senden" startet `claude -p` im Repo, Antwort live auf der Seite. Folgeaufträge setzen dieselbe Sitzung fort ("Neue Sitzung" beginnt frisch).
- Claude darf ohne Rückfrage: Read Edit Write Glob Grep Bash WebSearch WebFetch Skill Agent TodoWrite (änderbar über ZENTRALE_TOOLS). Nur auf 127.0.0.1, fremde Webseiten werden abgewiesen.
- Video und Thumbnail kommen direkt aus `kanal/ep*/out/` (Renders sind nicht im Git: auf dem eigenen Rechner rendern oder aus der ZIP kopieren).

## Offline ohne Claude
`python3 make_local.py` baut dist/Zentrale-lokal.zip (Daten eingebettet, per Doppelklick lesbar, Senden nur per Kopieren).

## Aktualisieren
1. `now`/`pipeline`/`skills` in `build_data.py` anpassen, `python3 build_data.py`
2. Online: publish_files mit slug + base_version (index.html, data.json, ep0X.mp4, thumbnail.png)
