// Tiny Print Zentrale – lokale Brücke zu Claude Code
// Start (im Repo-Ordner):  node kanal/zentrale/bridge.mjs   ->  http://localhost:4747
// Voraussetzung: Claude Code ist installiert und angemeldet (`claude` im Terminal funktioniert).
// Die Seite schickt Aufträge an POST /ask, der Server startet `claude -p` im Repo und streamt die Antwort zurück.
// Nur auf 127.0.0.1 erreichbar; Anfragen anderer Webseiten werden abgewiesen.
import http from 'node:http';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ZENTRALE = path.dirname(fileURLToPath(import.meta.url));
const KANAL = path.dirname(ZENTRALE);
const REPO = path.dirname(KANAL);
const PORT = Number(process.env.ZENTRALE_PORT || 4747);
const WIN_CLI = process.env.USERPROFILE ? path.join(process.env.USERPROFILE, '.local', 'bin', 'claude.exe') : '';
// Auf Windows den Claude-Code-Pfad nehmen: "claude" im PATH kann sonst Claude Desktop starten
const CLAUDE = process.env.CLAUDE_BIN || (process.platform === 'win32' && WIN_CLI && fs.existsSync(WIN_CLI) ? WIN_CLI : 'claude');
// Was Claude ohne Rückfrage darf. Bash ist nötig für Rendern (HyperFrames, ffmpeg) und yt-Skill-Tools.
const ALLOWED = (process.env.ZENTRALE_TOOLS || 'Read Edit Write Glob Grep Bash WebSearch WebFetch Skill Agent TodoWrite').split(' ');
const SESSION_FILE = path.join(ZENTRALE, '.bridge-session');
const RULES = [
  'Du arbeitest für Noah aus seiner Tiny-Print-Zentrale (lokale Seite). Antworte auf Deutsch, kurz, Ergebnis zuerst.',
  'Kanal: kanal/bible.md, kanal/voice.md, kanal/series-plan.md, kanal/skill-pipeline.md. Inhalte auf Englisch.',
  'Nutze für jede Folge die youtube-agent-skills nach kanal/skill-pipeline.md. Video-Bau mit HyperFrames.',
  'Lade NIE etwas hoch und gib nichts aus, was Geld kostet, ohne Noahs ausdrückliches Ja.',
  'Nach jeder Änderung: python3 kanal/zentrale/build_data.py ausführen, damit die Zentrale den neuen Stand zeigt; dann committen.',
].join(' ');

const TYPES = { '.html': 'text/html; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.mp4': 'video/mp4', '.srt': 'text/plain; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript' };
let running = null;

function epDir(n) { return fs.readdirSync(KANAL).find(d => new RegExp('^ep0*' + n + '(\\D|$)').test(d)); }
function findFile(urlPath) {
  const rel = decodeURIComponent(urlPath.split('?')[0]).replace(/^\/+/, '') || 'index.html';
  if (rel.includes('..')) return null;
  const fm = /^files\/(\d+)\/([\w.-]+)$/.exec(rel); // files/<Folge>/<Datei> aus kanal/epXX/out/
  if (fm) { const d = epDir(fm[1]); const f = d && path.join(KANAL, d, 'out', fm[2]); return f && fs.existsSync(f) ? f : null; }
  if (rel === 'status.json') return path.join(KANAL, 'status.json');
  const direct = path.join(ZENTRALE, rel);
  if (fs.existsSync(direct) && fs.statSync(direct).isFile()) return direct;
  // Video, Thumbnail usw. aus der aktuellen Folge (kanal/ep*/out/)
  const eps = fs.readdirSync(KANAL).filter(d => /^ep\d+/.test(d)).sort().reverse();
  for (const d of eps) { const f = path.join(KANAL, d, 'out', path.basename(rel)); if (fs.existsSync(f)) return f; }
  return null;
}

function serve(req, res) {
  if (req.url.split('?')[0] === '/data.json') { // Daten mit aktuellem Status aus kanal/status.json
    try { const d = JSON.parse(fs.readFileSync(path.join(ZENTRALE, 'data.json'), 'utf8')); d.status = JSON.parse(fs.readFileSync(path.join(KANAL, 'status.json'), 'utf8')).episodes;
      res.writeHead(200, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }); return res.end(JSON.stringify(d)); } catch { }
  }
  const f = findFile(req.url);
  if (!f) { res.writeHead(404); return res.end('nicht gefunden'); }
  const size = fs.statSync(f).size, type = TYPES[path.extname(f)] || 'application/octet-stream';
  const range = req.headers.range && /bytes=(\d*)-(\d*)/.exec(req.headers.range);
  if (range) { // Video-Spulen braucht Range-Requests
    const start = range[1] ? +range[1] : 0, end = range[2] ? +range[2] : size - 1;
    res.writeHead(206, { 'Content-Type': type, 'Content-Range': `bytes ${start}-${end}/${size}`, 'Accept-Ranges': 'bytes', 'Content-Length': end - start + 1 });
    return fs.createReadStream(f, { start, end }).pipe(res);
  }
  res.writeHead(200, { 'Content-Type': type, 'Content-Length': size, 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-store' });
  fs.createReadStream(f).pipe(res);
}

function ask(req, res) {
  // Schutz: nur die eigene Seite darf senden (Origin + eigener Header erzwingen CORS-Preflight, den wir nie beantworten)
  const origin = req.headers.origin || '';
  if (req.headers['x-zentrale'] !== '1' || (origin && !/^http:\/\/(localhost|127\.0\.0\.1):\d+$/.test(origin))) { res.writeHead(403); return res.end(); }
  if (running) { res.writeHead(409, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ error: 'Es läuft schon ein Auftrag.' })); }
  let body = '';
  req.on('data', c => { body += c; if (body.length > 20000) req.destroy(); });
  req.on('end', () => {
    let text = '';
    try { text = String(JSON.parse(body).text || '').trim(); } catch { }
    if (!text) { res.writeHead(400); return res.end(); }
    res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-store', Connection: 'keep-alive' });
    const send = (t, v) => res.write(`data: ${JSON.stringify({ t, v })}\n\n`);
    const args = ['-p', text, '--output-format', 'stream-json', '--verbose', '--permission-mode', 'acceptEdits',
      '--allowedTools', ...ALLOWED, '--append-system-prompt', RULES];
    const prev = fs.existsSync(SESSION_FILE) ? fs.readFileSync(SESSION_FILE, 'utf8').trim() : '';
    if (prev) args.push('--resume', prev);
    const child = spawn(CLAUDE, args, { cwd: REPO, env: process.env, stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
    running = child;
    send('start', prev ? 'Sitzung wird fortgesetzt' : 'Neue Sitzung');
    let buf = '';
    child.stdout.on('data', d => {
      buf += d; let i;
      while ((i = buf.indexOf('\n')) >= 0) {
        const line = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
        if (!line) continue;
        let m; try { m = JSON.parse(line); } catch { continue; }
        if (m.session_id) fs.writeFileSync(SESSION_FILE, m.session_id);
        if (m.type === 'assistant') for (const c of m.message?.content || []) {
          if (c.type === 'text' && c.text) send('text', c.text);
          if (c.type === 'tool_use') send('tool', c.name + (c.input?.description ? ': ' + c.input.description : c.input?.skill ? ': ' + c.input.skill : ''));
        }
        if (m.type === 'result') send('result', m.is_error ? 'Fehler: ' + (m.result || m.subtype) : 'fertig');
      }
    });
    child.stderr.on('data', d => send('err', String(d).slice(0, 500)));
    child.on('error', e => { send('err', 'Claude Code nicht gefunden (' + e.message + '). Ist `claude` installiert und im PATH?'); });
    child.on('close', code => { running = null; send('done', code); res.end(); });
    req.on('close', () => { /* Seite geschlossen: Auftrag läuft weiter bis zum Ende */ });
  });
}

function git(args) { return new Promise(r => { const g = spawn('git', args, { cwd: REPO, stdio: 'ignore', windowsHide: true }); g.on('close', c => r(c)); g.on('error', () => r(-1)); }); }
let gitQueue = Promise.resolve();
function syncUp(msg) { gitQueue = gitQueue.then(async () => { await git(['add', 'kanal/status.json']); await git(['commit', '-m', msg]); await git(['pull', '--rebase', '--autostash']); return git(['push']); }); return gitQueue; }
function pull() { if (!running) gitQueue = gitQueue.then(() => git(['pull', '--ff-only'])); }

function mark(req, res) {
  if (req.headers['x-zentrale'] !== '1') { res.writeHead(403); return res.end(); }
  let body = ''; req.on('data', c => body += c);
  req.on('end', () => {
    try {
      const { ep, field } = JSON.parse(body);
      if (!['built', 'approved', 'uploaded', 'comments', 'retention'].includes(field)) throw 0;
      const file = path.join(KANAL, 'status.json'), st = JSON.parse(fs.readFileSync(file, 'utf8'));
      const d = new Date(), date = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
      if (!st.episodes[String(ep)]) throw 0;
      st.episodes[String(ep)][field] = date;
      fs.writeFileSync(file, JSON.stringify(st, null, 2) + '\n');
      syncUp(`Zentrale: Folge ${ep} ${field} ${date}`);
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ date, episodes: st.episodes, git: 'Wird ins Repo übertragen, damit die automatische Aufgabe es sieht.' }));
    } catch { res.writeHead(400); res.end(); }
  });
}

http.createServer((req, res) => {
  if (req.method === 'POST' && req.url === '/mark') return mark(req, res);
  if (req.method === 'POST' && req.url === '/ask') return ask(req, res);
  if (req.method === 'POST' && req.url === '/stop') { if (running) running.kill(); res.writeHead(204); return res.end(); }
  if (req.method === 'POST' && req.url === '/new') { fs.rmSync(SESSION_FILE, { force: true }); res.writeHead(204); return res.end(); }
  if (req.method === 'GET' && req.url === '/bridge') { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ ok: true, busy: !!running, session: fs.existsSync(SESSION_FILE) })); }
  if (req.method === 'GET' || req.method === 'HEAD') return serve(req, res);
  res.writeHead(405); res.end();
}).listen(PORT, '127.0.0.1', () => { pull(); setInterval(pull, 15 * 60 * 1000); console.log(`Tiny Print Zentrale: http://localhost:${PORT}  (Repo: ${REPO})  Beenden mit Strg+C`); });
