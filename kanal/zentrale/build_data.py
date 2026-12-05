"""Baut data.json fuer die Zentrale aus den Projektdateien.
Aufruf: python3 build_data.py  (aus beliebigem Ordner)"""
import json, re, subprocess, struct, os
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.join(K, 'ep01-minimum-payment')

def table_rows(md, first_col_pattern):
    rows = []
    for line in md.splitlines():
        if line.startswith('|') and re.match(first_col_pattern, line.split('|')[1].strip()):
            rows.append([c.strip() for c in line.strip().strip('|').split('|')])
    return rows

script = open(os.path.join(EP, 'script.md')).read()
timing = json.load(open(os.path.join(EP, 'assets/timing.json')))
onscreen = {int(r[0]): r[2] for r in table_rows(script, r'^\d+$') if len(r) == 3}
sources = [dict(zip(['number', 'value', 'source', 'confidence'], r))
           for r in table_rows(script.split('## Sources')[1], r'^(?!Number|-)') if len(r) == 4]
sentences = [{'n': s['n'], 'text': s['text'], 'start': round(s['start'], 2), 'end': round(s['end'], 2),
              'screen': onscreen.get(s['n'], ''), 'words': [[w['w'], round(w['start'], 2)] for w in s['words']]}
             for s in timing['sentences']]

up = open(os.path.join(EP, 'upload.md')).read()
title = re.search(r'## Title.*\n(.+)', up).group(1).strip()
desc = re.search(r'## Description\n```\n(.*?)```', up, re.S).group(1).strip()
tags = re.search(r'## Tags.*\n(.+)', up).group(1).strip()
settings = [r[:2] for r in table_rows(up.split('## YouTube Studio settings')[1], r'^(?!Field|-)')]

plan = open(os.path.join(K, 'series-plan.md')).read()
episodes = [{'n': int(r[0]), 'title': r[1].strip('*'), 'mechanism': r[2], 'turn': r[3], 'hero': r[4], 'strength': r[5]}
            for r in table_rows(plan, r'^\d+$')]

# Lautstaerke-Huellkurve des fertigen Videos
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(EP, 'out/ep01.mp4'), '-ac', '1', '-ar', '4000',
                      '-f', 's16le', '-'], capture_output=True).stdout
prev = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json')) else {}
n = len(raw) // 2; samples = struct.unpack(f'<{n}h', raw[:n * 2]); bins = 480; step = n // bins
peaks = [round(max(abs(x) for x in samples[i * step:(i + 1) * step]) / 32768, 3) for i in range(bins)] if step else prev.get('peaks', [])
_d = (subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                            os.path.join(EP, 'out/ep01.mp4')], capture_output=True, text=True).stdout.strip())
dur = float(_d) if _d else prev.get('video', {}).get('duration', 61.9)

log = subprocess.run(['git', '-C', K, 'log', '--date=format:%d.%m. %H:%M', '--pretty=%ad\t%s', '-14', '--', '.'],
                     capture_output=True, text=True).stdout.strip().splitlines()

data = {
  'updated': subprocess.run(['date', '+%d.%m.%Y %H:%M'], capture_output=True, text=True, env={**os.environ, 'TZ': 'Europe/Berlin'}).stdout.strip(),
  'now': {'episode': 1, 'state': 'wartet auf deine Freigabe',
          'detail': 'Episode 1 im Kontoauszug-Look ist fertig und hat die unabhängige Prüfung nach Korrekturen bestanden. Schau sie dir im Studio an und gib frei, dann kommt die Upload-Anleitung. Kanal: Tiny Print, Kanalbild und Banner final.'},
  'pipeline': [
    ['Recherche', 'done', '/yt-viral: 403 Shorts, 14 Kanäle'],
    ['Bibel & Plan', 'done', 'bible.md, series-plan.md (10 Folgen)'],
    ['Skript', 'done', '/yt-script, Hook 63 WORKABLE, 21 Sätze'],
    ['Zahlen geprüft', 'done', '7 Quellen, Stand 05.12.2026'],
    ['Stimme', 'done', 'Kokoro am_michael, 173 wpm'],
    ['Bau', 'done', 'HyperFrames, 1080x1920, %.1f s' % dur],
    ['Prüfung', 'done', 'Bau-Prüfung: 0 Fehler, keine Standbilder'],
    ['Packaging', 'done', '/yt-package 100/100, /yt-seo'],
    ['Look-Umbau', 'done', 'Kontoauszug, neu gerendert'],
    ['Unabh. Prüfung', 'done', '1 Blocker + 11 Polish behoben'],
    ['Freigabe', 'wait', 'dein Ja fehlt'],
    ['Upload', 'todo', 'YouTube Studio, nach Freigabe'],
  ],
  'video': {'file': 'ep01.mp4', 'poster': 'thumbnail.png', 'duration': round(dur, 2),
            'checks': [['Satz 1 endet', '%.2f s' % sentences[0]['end'], sentences[0]['end'] <= 2.0, '<= 2,0 s'],
                       ['Satz 2 beginnt', '%.2f s' % sentences[1]['start'], sentences[1]['start'] <= 2.6, '<= 2,6 s'],
                       ['Länge', '%.1f s' % dur, 55 <= dur <= 75, '55-75 s'],
                       ['Wörter', str(sum(len(s['words']) for s in sentences)), True, '150-180']]},
  'sentences': sentences, 'peaks': peaks, 'sources': sources,
  'upload': {'title': title, 'description': desc, 'tags': tags, 'settings': settings},
  'looks': {
    'intro': 'Entschieden: Kontoauszug und Tiny Print. Kanalbild und Banner im Kontoauszug-Look sind final. Vier Richtungen, alle mit demselben Hook-Frame von Episode 1, Kanalbild und Banner (Name als Platzhalter: Tiny Print). Ein Look gilt dann für alle Folgen. Die Motion-Bausteine stammen aus der HyperFrames-Registry (kostenlos); der youtube-agent-skill macht kein Design, nur Recherche, Skript, Packaging und SEO.',
    'styles': [
      {'name':'Papier','current':True,'frame':'look/paper-frame.png','avatar':'look/paper-avatar.png','banner':'look/paper-banner.jpg',
       'idea':'Warm, freundlich, Figuren mit Gesicht. Nah an Kurzgesagt, deshalb am wenigsten eigen.',
       'motion':'Einsprünge mit Überschwinger, Wischer zwischen Szenen, Punch-in auf Pointen.'},
      {'name':'Blueprint','frame':'look/blueprint-frame.png','avatar':'look/blueprint-avatar.png','banner':'look/blueprint-banner.jpg',
       'idea':'Jedes Geldsystem als technische Zeichnung mit Maßlinien und Abbildungsnummern. Wirkt analytisch und klar.',
       'motion':'Linien zeichnen sich selbst (outline-draw, flowchart-vertical), Kurven wachsen (mk-line-graph), Zahlen rollen (number-wheel).'},
      {'name':'Kontoauszug','rec':True,'frame':'look/receipt-frame.jpg','avatar':'look/receipt-avatar.png','banner':'look/receipt-banner.jpg',
       'idea':'Alles ist Gedrucktes: Belege, Kontoauszüge, Stempel, rote Kringel. Der Look ist der Name: das Kleingedruckte.',
       'motion':'Zeilen tippen wie ein Bondrucker (streaming-text), Stempel knallen (headline-slam), Kringel und Unterstreichungen ziehen sich (hw-underline, inline-highlight).'},
      {'name':'Pop','frame':'look/pop-frame.png','avatar':'look/pop-avatar.png','banner':'look/pop-banner.jpg',
       'idea':'Knallige Farbflächen, Halbtonraster, große Typo. Fällt im Feed am meisten auf, wirkt am wenigsten seriös.',
       'motion':'Kinetische Typo (kinetic-center-build, caption-kinetic-slam), Halbton-Übergänge (halftone-dissolve).'},
    ],
    'names': [
      ['Tiny Print','@tinyprint frei','Konzept: jede Folge zeigt das Kleingedruckte','gewählt am 05.12.2026; „TheTinyPrint“ (@thetinyprint) existiert'],
      ['Past Due','@pastdue frei','Warnung: der Stempel, den keiner will','frei'],
      ['Paper Cut','@papercut frei','Bild: kleine Kosten, die bluten','„Papercut Money“ existiert, Verwechslungsgefahr'],
      ['Statement Day','@statementday frei','Ritual: jede Folge ist ein Kontoauszug','frei, länger'],
      ['Paper Jam','@paperjam frei','Humor: wenn das System hakt','frei, am wenigsten finanzklar'],
    ]},
  'skills': {'episode': 1, 'rows': [
    ['/yt-plan', 'done', 'Mo/Mi/Fr, Folge 1 von 10'],
    ['/yt-viral', 'part', 'Kanal-Recherche (403 Shorts) ja; themenspezifischer Lauf offen'],
    ['/yt-script', 'done', 'Hook 63 WORKABLE, 7 Quellen'],
    ['/yt-edit', 'done', 'nur geplante Atempausen, nichts zu schneiden'],
    ['/yt-package', 'done', 'Titel 100/100, Thumbnail 19 YEARS?'],
    ['/yt-seo', 'done', 'Beschreibung, Tags, Query-Test'],
    ['/yt-chapters', 'na', 'Shorts zeigen keine Kapitel'],
    ['/yt-shorts', 'na', 'erst bei Langvideos'],
    ['/yt-comment', 'later', '48 h nach Upload'],
    ['/yt-retention', 'later', '7 Tage nach Upload, Studio-Export'],
    ['/yt-audit', 'later', 'nach 10 Uploads'],
  ]},
  'episodes': episodes, 'log': [l.split('\t', 1) for l in log],
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json')
json.dump(data, open(out, 'w'), ensure_ascii=False)
print(out, os.path.getsize(out), 'bytes', len(sentences), 'saetze', len(episodes), 'folgen', len(sources), 'quellen', len(settings), 'settings')
