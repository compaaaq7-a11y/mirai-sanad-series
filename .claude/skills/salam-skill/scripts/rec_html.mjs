// تسجيل صفحة HTML متحركة (فيها window.seek) إلى فيديو 1080×1920: node rec_html.mjs <ملف.html المطلق> out.mp4 <المدة> [لقطات 0.5,1.2]
import { createRequire } from 'module'; import { spawn } from 'child_process'; const require = createRequire(import.meta.url); const { chromium } = require('playwright');
const [html, out, dur, stills] = process.argv.slice(2);
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('pageerror', e => console.error('err', e.message));
await p.goto('file://' + html); await p.evaluate(() => window.engineReady); await p.addStyleTag({ content: '#replay{display:none}' });
if (stills) { for (const s of stills.split(',')) { await p.evaluate(t => window.seek(+t), s); await p.screenshot({ path: out.replace('.mp4', `_${s}.jpg`), type: 'jpeg' }); } await b.close(); process.exit(0); }
const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
for (let f = 0; f < Math.round(+dur * 30); f++) { await p.evaluate(t => window.seek(t), f / 30); const buf = await p.screenshot({ type: 'jpeg', quality: 93 }); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close(); console.log('wrote', out);
