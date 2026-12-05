# Zentrale

Private Artifact-Seite: https://claude.ai/artifact/SkBCPWhqUdmUPYPvgoe11L (slug d07bbb7a-1bc8-49f9-a1da-98d9422b455b)

Lokal: `python3 make_local.py` baut dist/Zentrale-lokal.zip (Daten eingebettet, per Doppelklick nutzbar).

Aktualisieren nach jedem Schritt:
1. `now`/`pipeline` in `build_data.py` anpassen, `python3 build_data.py`
2. publish_files mit slug + base_version: index.html, data.json, dazu ep0X.mp4 und thumbnail.png der aktuellen Folge
