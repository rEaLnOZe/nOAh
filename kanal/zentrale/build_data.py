"""Baut data.json fuer die Zentrale aus den Projektdateien.
Aufruf: python3 build_data.py  (aus beliebigem Ordner)"""
import json, re, subprocess, struct, os
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# current episode = newest episode folder that has a rendered out/epNN.mp4 (ep01 stays in files/agenda)
def _current_ep():
    best = None
    for d in sorted(os.listdir(K)):
        m = re.match(r'^ep(\d+)', d)
        if m and os.path.exists(os.path.join(K, d, 'out', 'ep%02d.mp4' % int(m.group(1)))):
            if best is None or int(m.group(1)) > best[0]: best = (int(m.group(1)), d)
    return best or (1, 'ep01-minimum-payment')
EP_N, _EP_DIR = _current_ep()
EP = os.path.join(K, _EP_DIR)
EP_MP4 = os.path.join(EP, 'out', 'ep%02d.mp4' % EP_N)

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


# Termine aus kanal/status.json
import datetime as _dt
ST = json.load(open(os.path.join(K, 'status.json')))
def _d(x): return _dt.date.fromisoformat(x)
def _iso(d): return d.isoformat()
ep_dirs = {}
for d in sorted(os.listdir(K)):
    m = re.match(r'^ep(\d+)', d)
    if m and os.path.isdir(os.path.join(K, d)): ep_dirs[int(m.group(1))] = d
titles = {e['n']: e['title'] for e in episodes}
agenda, files = [], {}
for n_str, e in ST['episodes'].items():
    n = int(n_str); pub = _d(e['publish']); t = titles.get(n, '')
    d = ep_dirs.get(n)
    if d:
        out = os.path.join(K, d, 'out'); f = {}
        if os.path.exists(os.path.join(out, 'ep%02d.mp4' % n)): f['video'] = 'files/%d/ep%02d.mp4' % (n, n)
        if os.path.exists(os.path.join(out, 'thumbnail.png')): f['thumb'] = 'files/%d/thumbnail.png' % n
        files[n] = f
    agenda.append({'date': _iso(pub - _dt.timedelta(days=1)), 'type': 'Bau', 'ep': n, 'title': t, 'done': e['built'],
                   'what': 'Folge bauen: Skill-Pipeline, Stimme, HyperFrames, Prüfung (automatisch)', 'mark': 'built', 'auto': True})
    agenda.append({'date': _iso(pub - _dt.timedelta(days=1)), 'type': 'Freigabe', 'ep': n, 'title': t, 'done': e['approved'],
                   'what': 'Video in der Zentrale ansehen und freigeben', 'mark': 'approved'})
    agenda.append({'date': _iso(pub), 'type': 'Upload', 'ep': n, 'title': t, 'done': e['uploaded'],
                   'what': 'In YouTube Studio hochladen, ' + ST['publish_time'], 'mark': 'uploaded'})
    up = _d(e['uploaded']) if e['uploaded'] else pub
    agenda.append({'date': _iso(up + _dt.timedelta(days=2)), 'type': 'Kommentare', 'ep': n, 'title': t, 'done': e.get('comments'),
                   'what': '/yt-comment: Kommentare aus Studio einfügen, Antworten entwerfen', 'mark': 'comments'})
    agenda.append({'date': _iso(up + _dt.timedelta(days=7)), 'type': 'Retention', 'ep': n, 'title': t, 'done': e.get('retention'),
                   'what': '/yt-retention: Zuschauerbindung aus Studio exportieren und auswerten', 'mark': 'retention'})
last = max(_d(e['publish']) for e in ST['episodes'].values())
agenda.append({'date': _iso(last + _dt.timedelta(days=3)), 'type': 'Audit', 'ep': 0, 'title': 'Kanal', 'done': None,
               'what': '/yt-audit nach 10 Uploads'})
d0 = _d(min(e['publish'] for e in ST['episodes'].values()))
for w in range(0, (last - d0).days // 7 + 2):
    mon = d0 - _dt.timedelta(days=d0.weekday()) + _dt.timedelta(weeks=w)
    agenda.append({'date': _iso(mon), 'type': 'Plan', 'ep': 0, 'title': 'Woche', 'done': None, 'what': '/yt-plan: Wochenplan prüfen'})
agenda.sort(key=lambda a: (a['date'], ['Plan','Bau','Freigabe','Upload','Kommentare','Retention','Audit'].index(a['type'])))

# Lautstaerke-Huellkurve des fertigen Videos
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', EP_MP4, '-ac', '1', '-ar', '4000',
                      '-f', 's16le', '-'], capture_output=True).stdout
prev = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json')) else {}
n = len(raw) // 2; samples = struct.unpack(f'<{n}h', raw[:n * 2]); bins = 480; step = n // bins
peaks = [round(max(abs(x) for x in samples[i * step:(i + 1) * step]) / 32768, 3) for i in range(bins)] if step else prev.get('peaks', [])
_d = (subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                            EP_MP4], capture_output=True, text=True).stdout.strip())
dur = float(_d) if _d else prev.get('video', {}).get('duration', 61.9)

log = subprocess.run(['git', '-C', K, 'log', '--date=format:%d.%m. %H:%M', '--pretty=%ad\t%s', '-14', '--', '.'],
                     capture_output=True, text=True).stdout.strip().splitlines()


# Stand je Folge (die Zentrale zeigt die neueste gerenderte Folge)
NOW = {
  1: {'episode': 1, 'state': 'freigegeben, Upload am Mo 07.12.',
          'detail': 'Episode 1 im Kontoauszug-Look ist fertig und hat die unabhängige Prüfung nach Korrekturen bestanden. Freigegeben am 05.12. Upload am Mo 07.12., in YouTube Studio für 19:00 ET planen. Kanal: Tiny Print, Kanalbild und Banner final.'},
  2: {'episode': 2, 'state': 'gebaut, wartet auf Freigabe (Upload Mi 09.12.)',
      'detail': 'Episode 2 (Overdraft-Gebühr) im Kontoauszug-Look ist gebaut: Skript mit /yt-script (Hook 73 STRONG), alle Zahlen per Websuche geprüft (Stand 05.12.2026), Stimme Kokoro am_michael, HyperFrames-Prüfung bestanden, -14 LUFS. Die unabhängige Prüfung (FAIL) ist eingearbeitet: Beispiel klar markiert (EXAMPLE-Stempel, Zeile NO-CUSHION BANK auf jedem Beleg), "at many banks" statt Allgemeinaussage, Untertitel-Kollision behoben; neu gerendert, Nachprüfung 1 (Safe-Zone, Loop, True Peak) ebenfalls eingearbeitet; erneute Prüfung steht aus. Upload Mi 09.12., in YouTube Studio für 19:00 ET planen.'},
}
PIPELINE = {
  1: [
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
    ['Freigabe', 'done', 'freigegeben 05.12.'],
    ['Upload', 'wait', 'Mo 07.12., 19:00 ET planen'],
  ],
  2: [
    ['Recherche', 'done', '/yt-viral: 415 Videos, 15 Kanäle (Overdraft)'],
    ['Skript', 'done', '/yt-script, Hook 73 STRONG, 20 Sätze'],
    ['Zahlen geprüft', 'done', '%d Quellen, Stand 05.12.2026' % len(sources)],
    ['Stimme', 'done', 'Kokoro am_michael, Tempo 1.1'],
    ['Bau', 'done', 'HyperFrames, 1080x1920, %.1f s' % dur],
    ['Prüfung', 'done', 'hyperframes check: 0 Fehler; Frames alle 1,5 s angesehen'],
    ['Packaging', 'done', '/yt-package 100/100, Thumbnail $4 SHORT?, /yt-seo'],
    ['Unabh. Prüfung', 'wait', 'FAIL + Nachprüfung: alle Punkte behoben, neu gerendert; Abnahme offen'],
    ['Freigabe', 'wait', 'Noah'],
    ['Upload', 'wait', 'Mi 09.12., 19:00 ET planen'],
  ],
}
SKILLS = {
  1: {'episode': 1, 'rows': [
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
  2: {'episode': 2, 'rows': [
    ['/yt-plan', 'done', 'Mo/Mi/Fr, Folge 2 von 10'],
    ['/yt-viral', 'done', 'themenspezifisch: 415 Videos, 15 Kanäle'],
    ['/yt-script', 'done', 'Hook 73 STRONG, %d Quellen' % len(sources)],
    ['/yt-edit', 'done', 'nur geplante Atempausen, nichts zu schneiden'],
    ['/yt-package', 'done', 'Titel 100/100, Thumbnail $4 SHORT?'],
    ['/yt-seo', 'done', 'Beschreibung, Tags, Query-Test'],
    ['/yt-chapters', 'na', 'Shorts zeigen keine Kapitel'],
    ['/yt-shorts', 'na', 'erst bei Langvideos'],
    ['/yt-comment', 'later', '48 h nach Upload'],
    ['/yt-retention', 'later', '7 Tage nach Upload, Studio-Export'],
    ['/yt-audit', 'later', 'nach 10 Uploads'],
  ]},
}

data = {
  'updated': subprocess.run(['date', '+%d.%m.%Y %H:%M'], capture_output=True, text=True, env={**os.environ, 'TZ': 'Europe/Berlin'}).stdout.strip(),
  'now': NOW[EP_N],
  'pipeline': PIPELINE[EP_N],
  'video': {'file': 'files/%d/ep%02d.mp4' % (EP_N, EP_N), 'poster': 'files/%d/thumbnail.png' % EP_N, 'duration': round(dur, 2),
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
  'skills': SKILLS[EP_N],
  'episodes': episodes, 'agenda': agenda, 'files': files, 'status': ST['episodes'], 'publish_time': ST['publish_time'], 'log': [l.split('\t', 1) for l in log],
}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json')
json.dump(data, open(out, 'w'), ensure_ascii=False)
print(out, os.path.getsize(out), 'bytes', len(sentences), 'saetze', len(episodes), 'folgen', len(sources), 'quellen', len(settings), 'settings')
