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
const CLAUDE = process.env.CLAUDE_BIN || 'claude';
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

function findFile(urlPath) {
  const rel = decodeURIComponent(urlPath.split('?')[0]).replace(/^\/+/, '') || 'index.html';
  if (rel.includes('..')) return null;
  const direct = path.join(ZENTRALE, rel);
  if (fs.existsSync(direct) && fs.statSync(direct).isFile()) return direct;
  // Video, Thumbnail usw. aus der aktuellen Folge (kanal/ep*/out/)
  const eps = fs.readdirSync(KANAL).filter(d => /^ep\d+/.test(d)).sort().reverse();
  for (const d of eps) { const f = path.join(KANAL, d, 'out', path.basename(rel)); if (fs.existsSync(f)) return f; }
  return null;
}

function serve(req, res) {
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
    const child = spawn(CLAUDE, args, { cwd: REPO, shell: process.platform === 'win32', env: process.env, stdio: ['ignore', 'pipe', 'pipe'] });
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

http.createServer((req, res) => {
  if (req.method === 'POST' && req.url === '/ask') return ask(req, res);
  if (req.method === 'POST' && req.url === '/stop') { if (running) running.kill(); res.writeHead(204); return res.end(); }
  if (req.method === 'POST' && req.url === '/new') { fs.rmSync(SESSION_FILE, { force: true }); res.writeHead(204); return res.end(); }
  if (req.method === 'GET' && req.url === '/bridge') { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ ok: true, busy: !!running, session: fs.existsSync(SESSION_FILE) })); }
  if (req.method === 'GET' || req.method === 'HEAD') return serve(req, res);
  res.writeHead(405); res.end();
}).listen(PORT, '127.0.0.1', () => console.log(`Tiny Print Zentrale: http://localhost:${PORT}  (Repo: ${REPO})  Beenden mit Strg+C`));
