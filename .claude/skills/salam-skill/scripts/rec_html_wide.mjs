// إخراج متوازٍ: يقسم الفيديو إلى أجزاء تُخرَج في وقت واحد (نواة لكل جزء) ثم يلصقها بلا إعادة ترميز.
// node rec_html_par.mjs <ملف.html المطلق> out.mp4 <المدة> [عدد الأجزاء=4] [صوت.mp3]
import { createRequire } from 'module'; import { spawn, execFileSync } from 'child_process'; import fs from 'fs'; import path from 'path';
const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const [html, out, durS, partsS = '4', audio] = process.argv.slice(2), dur = +durS, parts = +partsS, FPS = 30, N = Math.round(dur * FPS);
const tmp = out.replace(/\.mp4$/, '') + '_parts'; fs.mkdirSync(tmp, { recursive: true });
const b = await chromium.launch();
async function part(k) {
  const f0 = Math.floor(N * k / parts), f1 = Math.floor(N * (k + 1) / parts), file = path.join(tmp, `p${k}.mp4`);
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); p.on('pageerror', e => console.error('err', e.message));
  await p.goto('file://' + html); await p.evaluate(() => window.engineReady);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', file], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = f0; f < f1; f++) { await p.evaluate(t => window.seek(t), f / FPS); const buf = await p.screenshot({ type: 'jpeg', quality: 93 }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((f - f0) % 300 === 0) console.log(`جزء ${k + 1}/${parts}: ${Math.round((f - f0) / (f1 - f0) * 100)}%`); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await p.close(); console.log(`انتهى الجزء ${k + 1}`); return file;
}
const files = await Promise.all([...Array(parts)].map((_, k) => part(k))); await b.close();
fs.writeFileSync(path.join(tmp, 'list.txt'), files.map(f => `file '${f}'`).join('\n'));
const silent = path.join(tmp, 'silent.mp4');
execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'), '-c', 'copy', silent]);
if (audio) execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', silent, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]);
else fs.renameSync(silent, out);
fs.rmSync(tmp, { recursive: true, force: true }); console.log('تمّ:', out);
