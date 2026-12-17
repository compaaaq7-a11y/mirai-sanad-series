// Renders an HTML file to a PNG with headless Chrome. Usage in a demo script: await htmlToPng(htmlPath, pngPath, width, height, scale)
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
export async function htmlToPng(html, out, width, height, scale = 1, transparent = false) {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'cs-chrome-'));
  const args = ['--headless=new', '--disable-gpu', '--hide-scrollbars', `--user-data-dir=${profile}`, `--window-size=${width},${height}`,
    `--force-device-scale-factor=${scale}`, '--virtual-time-budget=4000', `--screenshot=${out}`];
  if (transparent) args.push('--default-background-color=00000000');
  args.push('file://' + path.resolve(html));
  execFileSync(CHROME, args, {stdio: ['ignore', 'ignore', 'ignore']});
}
