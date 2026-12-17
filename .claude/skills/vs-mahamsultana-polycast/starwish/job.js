#!/usr/bin/env node
// PolyCast on Starwish: one job = one finished video, no AI model needed.
// Runs on the workspace VM:  node starwish/job.js <request.json> [work-dir] [out-dir]
// Also runs locally for testing: node starwish/job.js starwish/sample-request.json videos/_job out
//
// The customer sends a two-person script, either as params.lines ([{ who, text, say? }])
// or as plain text in the request, one line per speaker turn ("Host: ..." / "Orb: ...").
// Everything else (camera, expressions, screens, cards, end card) is directed automatically.
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const ROOT = path.resolve(__dirname, '..');
const [reqPath, workArg = '/tmp/polycast-ep', outArg = '/job/output'] = process.argv.slice(2);
if (!reqPath) { console.error('usage: node starwish/job.js <request.json> [work-dir] [out-dir]'); process.exit(2); }
const stage = (m) => console.log('STAGE ' + m);
if (!process.env.CHROME_PATH && process.platform === 'linux') {
  const c = require('child_process').spawnSync('sh', ['-c', 'for b in google-chrome google-chrome-stable chromium chromium-browser chrome; do command -v $b && break; done'], { encoding: 'utf8' }).stdout.trim();
  if (c) process.env.CHROME_PATH = c;
}
const fail = (m) => { console.log('FAILED ' + m); process.exit(3); };

// ---------------------------------------------------------------- read the request
const req = JSON.parse(fs.readFileSync(reqPath, 'utf8'));
const P = req.params || {};
const requestText = String(req.request ?? req.request_text ?? req.text ?? req.task ?? '');
const clean = (s, n) => String(s ?? '').replace(/\s+/g, ' ').trim().slice(0, n);
const ORBISH = /^(orb|ai|bot|robot|assistant|claude|sidekick|co-?host)$/i;

function parseScript(text) {
  const out = [], names = [];
  for (const raw of text.split(/\r?\n/)) {
    const m = raw.match(/^\s*[-*•]?\s*\**([A-Za-z][\w .'-]{0,24}?)\**\s*[:：]\s*(.+)$/);
    if (!m) continue;
    const name = m[1].trim(), said = m[2].trim().replace(/^["“]|["”]$/g, '');
    if (!said || /^(title|tagline|topic|subtitle|format|end|contact|note|request|script)$/i.test(name)) continue;
    if (!names.includes(name.toLowerCase())) names.push(name.toLowerCase());
    out.push({ name: name.toLowerCase(), text: said });
  }
  // map speakers: "orb"-like names -> orb, the rest -> host; with two unknown names, the first is the host
  const role = {};
  for (const n of names) role[n] = /host/i.test(n) ? 'host' : ORBISH.test(n) ? 'orb' : null;
  const unknown = names.filter(n => !role[n]);
  for (const n of unknown) role[n] = !Object.values(role).includes('host') ? 'host' : 'orb';
  return out.map(l => ({ who: role[l.name], text: l.text }));
}

let lines = Array.isArray(P.lines) && P.lines.length
  ? P.lines.map(l => ({ who: /orb|ai|bot/i.test(l.who || l.speaker || '') ? 'orb' : 'host', text: clean(l.text, 300), say: l.say ? clean(l.say, 300) : undefined }))
  : parseScript(requestText).map(l => ({ ...l, text: clean(l.text, 300) }));
lines = lines.filter(l => l.text);
if (lines.length < 2) fail('No script found. Send at least 2 lines as params.lines [{"who":"host","text":"..."},{"who":"orb","text":"..."}] or as text, one turn per line: "Host: ..." / "Orb: ...".');
if (lines.length > 30) fail(`The script has ${lines.length} lines; one video takes at most 30 (about 90 seconds).`);
const chars = lines.reduce((n, l) => n + l.text.length, 0);
if (chars > 2400) fail(`The script is ${chars} characters; one video takes at most 2400 (about 90 seconds of speech).`);

const title = clean(P.title, 22) || 'POLYCAST';
const tagline = clean(P.tagline, 28);
const vertical = /vert|9:16|portrait|short|reel|tiktok/i.test(String(P.format || '')) || /\b(vertical|9:16|portrait)\b/i.test(requestText);

// ---------------------------------------------------------------- the episode folder
const ep = path.resolve(workArg), out = path.resolve(outArg);
fs.rmSync(ep, { recursive: true, force: true });
fs.mkdirSync(path.join(ep, 'img'), { recursive: true }); fs.mkdirSync(out, { recursive: true });
const tpl = path.join(ROOT, 'templates', 'studio');
for (const f of ['mix.js', 'scene.js']) fs.copyFileSync(path.join(tpl, f), path.join(ep, f));

// screenshots from the customer, anywhere under /job/input, go on the wall monitors
const imgs = [];
(function walk(d) { if (!fs.existsSync(d)) return; for (const f of fs.readdirSync(d)) { const p = path.join(d, f);
  if (fs.statSync(p).isDirectory()) walk(p); else if (/\.(png|jpe?g|webp)$/i.test(f) && imgs.length < 8) {
    const name = `shot${imgs.length + 1}${path.extname(f).toLowerCase()}`; fs.copyFileSync(p, path.join(ep, 'img', name)); imgs.push(name); } } })(P.input_dir || '/job/input');

// lines.json: keep the template's voices, give every line an id
const base = JSON.parse(fs.readFileSync(path.join(tpl, 'lines.json'), 'utf8'));
// the free Linux voice is already buzzy; the template's "robot" echo on top sounds tinny, so the orb
// only gets a slightly lower pitch here
if (base.voices?.orb) base.voices.orb.fx = 'asetrate=44100*0.93,aresample=44100,atempo=1.0753';
const n = { host: 0, orb: 0 };
const L = lines.map((l, i) => ({ id: (l.who === 'orb' ? 'o' : 'h') + String(++n[l.who]).padStart(2, '0'), who: l.who, text: l.text,
  ...(l.say ? { say: l.say } : {}), after: i === lines.length - 1 ? 1.8 : /[?!]$/.test(l.text) ? 0.25 : 0.3 }));
// voices: Piper (installed to /opt/piper by agent.yaml's workspace.install), else espeak-ng
const PIPER = process.env.PIPER_HOME || '/opt/piper';
let provider = 'system';
const piperBin = ['piper', 'piper.exe'].map(f => path.join(PIPER, 'piper', f)).find(f => fs.existsSync(f));
if (piperBin) { process.env.PIPER_BIN = piperBin; process.env.PIPER_VOICES = path.join(PIPER, 'voices'); provider = 'piper'; }
fs.writeFileSync(path.join(ep, 'lines.json'), JSON.stringify({ ...base, provider, lines: L }, null, 2));

// ---------------------------------------------------------------- automatic direction
const next = (i) => L[i + 1] ? [L[i + 1].id] : null;
const camera = [], monitors = [], acting = [];
let hostN = 0, orbN = 0, imgI = 0, left = imgs[0] ? 'img:' + imgs[0] : 'chart', right = imgs[1] ? 'img:' + imgs[1] : imgs[0] ? 'img:' + imgs[0] : 'chart';
if (imgs.length) imgI = Math.min(2, imgs.length);
monitors.push([[L[0].id], left, right]);
L.forEach((l, i) => {
  let shot;
  if (i === 0) shot = 'two';
  else if (i === L.length - 1) shot = 'wide';
  else if (l.who === 'orb') shot = ['orbClose', 'orbClose', 'two'][orbN++ % 3];
  else shot = (imgs.length ? ['hostClose', 'monL', 'two', 'monR'] : ['hostClose', 'two', 'hostClose', 'wide'])[hostN++ % 4];
  camera.push([[l.id], shot]);
  // a new screenshot slides onto the monitor just before the camera looks at it
  if (imgs.length > 2 && (shot === 'monL' || shot === 'monR')) {
    const s = 'img:' + imgs[imgI++ % imgs.length];
    if (shot === 'monL') left = s; else right = s;
    monitors.push([[l.id], left, right]);
  }
  const t = l.text;
  const face = l.who === 'orb'
    ? (/\?\s*$/.test(t) ? 'side' : /!\s*$/.test(t) ? 'happy' : /\.\.\./.test(t) ? 'dots' : ['smug', 'flat', 'normal'][i % 3])
    : (/\?\s*$/.test(t) ? 'side' : /!\s*$/.test(t) ? 'shock' : ['normal', 'happy', 'smug'][i % 3]);
  acting.push([[l.id], next(i), { orb: face, hostTurn: l.who === 'orb' ? 0.5 : 0.05, ...(i === L.length - 1 ? { wave: true, hostTurn: 0 } : {}) }]);
});

// optional pop-in cards: params.cards [{ line: 1-based line number, big, small }]
const COL = ['#7fd8ff', '#f5c542', '#5cc98a', '#ff9a3c'];
const cards = (Array.isArray(P.cards) ? P.cards : []).slice(0, 8).map((c, k) => {
  const i = Math.min(L.length - 1, Math.max(0, (+c.line || 1) - 1));
  return [[L[i].id], next(i), clean(c.big, 18).toUpperCase(), clean(c.small, 30), COL[k % COL.length]];
}).filter(c => c[2]);

const end = { title: clean(P.end_title, 22) || (title === 'POLYCAST' ? 'PolyCast' : clean(P.title, 22)), sub: clean(P.end_subtitle, 40) || tagline || ' ', pill: clean(P.end_pill, 28) || clean(P.contact, 28) || 'thanks for watching' };
const contact = P.contact ? { at: [L[L.length - 1].id], until: null, big: clean(P.contact, 30), small: clean(P.contact_note, 40) || ' ' } : { at: null, until: null, big: ' ', small: ' ' };
const words = [...new Set((title + ' ' + tagline).toLowerCase().split(/[^a-z0-9.]+/).filter(w => w.length > 3))];

const CONFIG = {
  host: { skin: 0xd9a77f, shirt: 0x2f8f83, hair: 0x2a1c14, hairStyle: 'swoop', pants: 0x2a2f4a },
  orbColor: 0xe0703f,
  neon: title.toUpperCase().slice(0, 14),
  note: ['SCRIPT', 'DRAFT'],
  piggy: ['BUDGET', '$0.00'],
  topic: { title: title.toUpperCase(), pill: (tagline || 'NEW EPISODE').toUpperCase() },
  camera, monitors, acting, cards,
  captionHighlights: words,
  contact, end,
};
let scene = fs.readFileSync(path.join(ep, 'scene.js'), 'utf8');
const a = scene.indexOf('export const CONFIG = {'), b = scene.indexOf('\n};\n', a);
if (a < 0 || b < 0) fail('internal: template CONFIG block not found');
scene = scene.slice(0, a) + 'export const CONFIG = ' + JSON.stringify(CONFIG, null, 1) + ';\n' + scene.slice(b + 4);
if (vertical) scene = scene.replace(/export const RES = \[[^\]]*\]/, 'export const RES = [720, 1280, 1080, 1920]');
fs.writeFileSync(path.join(ep, 'scene.js'), scene);
console.log(`script: ${L.length} lines, ${chars} chars, ${imgs.length} screenshot(s), ${vertical ? 'vertical 1080x1920' : 'landscape 1920x1080'}`);

// ---------------------------------------------------------------- voices -> render -> mix -> encode
const run = (args, label) => new Promise((res, rej) => {
  const p = spawn(process.execPath, args, { cwd: ROOT, env: process.env });
  const onData = (d) => { for (const s of String(d).split('\n')) if (s.trim()) {
    console.log(s);
    const m = s.match(/^frame (\d+)\/(\d+)/); if (m && label) stage(`${label} ${Math.round(100 * m[1] / m[2])}%`);
  } };
  p.stdout.on('data', onData); p.stderr.on('data', onData);
  p.on('close', c => c === 0 ? res() : rej(new Error(`${path.basename(args[0])} exited ${c}`)));
});
(async () => {
  const mp4 = path.join(out, 'polycast.mp4');
  stage('Voicing ' + L.length + ' lines');
  await run([path.join(ROOT, 'scripts', 'voice.js'), ep]);
  const tl = JSON.parse(fs.readFileSync(path.join(ep, 'timeline.json'), 'utf8'));
  stage(`Rendering ${tl.duration.toFixed(0)}s of 3D video`);
  const t0 = Date.now();
  const gpu = process.platform === 'linux' && require('child_process').spawnSync('nvidia-smi', ['-L']).status === 0;
  if (gpu) {
    // a GPU machine: render through Vulkan; if Chrome can't use it, fall back to software rendering
    process.env.POLYCAST_GL_ARGS = '--use-angle=vulkan --enable-features=Vulkan --disable-vulkan-surface --ignore-gpu-blocklist';
    try { await run([path.join(ROOT, 'scripts', 'build.js'), ep, mp4], 'Rendering'); }
    catch (e) { console.log('GPU render failed (' + e.message + '), retrying in software'); delete process.env.POLYCAST_GL_ARGS; await run([path.join(ROOT, 'scripts', 'build.js'), ep, mp4], 'Rendering'); }
  } else await run([path.join(ROOT, 'scripts', 'build.js'), ep, mp4], 'Rendering');
  console.log(`render+encode took ${((Date.now() - t0) / 1000).toFixed(0)}s (${gpu ? 'GPU machine' : 'CPU'})`);
  stage('Saving thumbnail');
  await new Promise(r => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-ss', String(Math.max(0.5, tl.duration * 0.3)), '-i', mp4, '-frames:v', '1', '-q:v', '3', path.join(out, 'thumbnail.jpg')]).on('close', r));
  fs.writeFileSync(path.join(out, 'script.txt'), L.map(l => `${l.who === 'orb' ? 'Orb' : 'Host'}: ${l.text}`).join('\n') + '\n');
  console.log('DONE ' + mp4);
})().catch(e => fail(e.message));
