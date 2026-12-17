#!/usr/bin/env node
// ============================================================================
// LYRICSENRAI ENVIRONMENT DOCTOR — By Enrai (enraidev)
// Verifies Node.js, FFmpeg, FFprobe, Python, faster-whisper (optional),
// Playwright / local Chromium browser, and bundled skill assets.
// Usage:
//   node scripts/doctor.mjs [--json]
// ============================================================================

import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const SKILL_DIR = path.resolve(SCRIPT_DIR, '..');
const jsonMode = process.argv.includes('--json');

function checkCmd(cmd, args = ['--version']) {
  const res = spawnSync(cmd, args, { encoding: 'utf8', windowsHide: true });
  if (res.error || res.status !== 0) return { ok: false, detail: 'not found in PATH' };
  const firstLine = ((res.stdout || '') + '\n' + (res.stderr || '')).trim().split(/\r?\n/)[0] || 'ok';
  return { ok: true, detail: firstLine.slice(0, 90) };
}

function findSystemBrowser() {
  if (process.env.CHROME && fs.existsSync(process.env.CHROME)) return process.env.CHROME;
  const candidates = process.platform === 'win32'
    ? [
        path.join(process.env['PROGRAMFILES'] || 'C:\\Program Files', 'Google\\Chrome\\Application\\chrome.exe'),
        path.join(process.env['PROGRAMFILES(X86)'] || 'C:\\Program Files (x86)', 'Google\\Chrome\\Application\\chrome.exe'),
        path.join(process.env['LOCALAPPDATA'] || '', 'Google\\Chrome\\Application\\chrome.exe'),
        path.join(process.env['PROGRAMFILES(X86)'] || 'C:\\Program Files (x86)', 'Microsoft\\Edge\\Application\\msedge.exe'),
        path.join(process.env['PROGRAMFILES'] || 'C:\\Program Files', 'Microsoft\\Edge\\Application\\msedge.exe'),
      ]
    : process.platform === 'darwin'
      ? [
          '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
          '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
        ]
      : ['/usr/bin/google-chrome', '/usr/bin/chromium-browser', '/usr/bin/chromium', '/usr/bin/microsoft-edge'];
  return candidates.find((p) => p && fs.existsSync(p)) || null;
}

const nodeMajor = Number(process.versions.node.split('.')[0]);
const ffmpeg = checkCmd('ffmpeg', ['-version']);
const ffprobe = checkCmd('ffprobe', ['-version']);
const pyCmd = process.platform === 'win32' ? 'python' : 'python3';
const py = checkCmd(pyCmd, ['--version']);

let whisperOk = false;
if (py.ok) {
  const w = spawnSync(pyCmd, ['-I', '-c', 'import faster_whisper; print("faster-whisper ok")'], { encoding: 'utf8', windowsHide: true });
  whisperOk = w.status === 0;
}

let playwrightOk = false;
for (const pkg of ['playwright', 'playwright-core']) {
  try {
    await import(pkg);
    playwrightOk = true;
    break;
  } catch {}
}
if (!playwrightOk) {
  const npmRoot = spawnSync(process.platform === 'win32' ? 'npm.cmd' : 'npm', ['root', '-g'], { encoding: 'utf8', windowsHide: true });
  if (npmRoot.status === 0) {
    for (const pkg of ['playwright', 'playwright-core']) {
      if (fs.existsSync(path.join(npmRoot.stdout.trim(), pkg))) playwrightOk = true;
    }
  }
}

const browserPath = findSystemBrowser();
const requiredAssets = [
  'SKILL.md',
  'templates/engine.js',
  'templates/choreography.template.js',
  'templates/index.html',
  'templates/server.mjs',
  'templates/assets/CascadiaCode.ttf',
];
const missingAssets = requiredAssets.filter((rel) => !fs.existsSync(path.join(SKILL_DIR, rel)));

const report = {
  skill: 'lyricsenrai',
  command: '/lyricsenrai',
  skillDir: SKILL_DIR,
  checks: {
    node: { ok: nodeMajor >= 18, required: true, detail: `v${process.versions.node}` },
    ffmpeg: { ok: ffmpeg.ok, required: true, detail: ffmpeg.detail },
    ffprobe: { ok: ffprobe.ok, required: true, detail: ffprobe.detail },
    assets: { ok: missingAssets.length === 0, required: true, detail: missingAssets.length === 0 ? 'all templates & CascadiaCode.ttf present' : `missing: ${missingAssets.join(', ')}` },
    python: { ok: py.ok, required: false, detail: py.detail },
    fasterWhisper: { ok: whisperOk, required: false, detail: whisperOk ? 'installed (word-level auto lyrics ready)' : 'optional — install with: pip install faster-whisper' },
    playwright: { ok: playwrightOk, required: false, detail: playwrightOk ? 'installed' : 'install per-project or globally: npm install playwright' },
    systemBrowser: { ok: Boolean(browserPath), required: false, detail: browserPath || 'Playwright Chromium can be installed via: npx playwright install chromium' },
  },
};

const allRequiredOk = Object.values(report.checks).every((c) => !c.required || c.ok);
report.ready = allRequiredOk;

if (jsonMode) {
  console.log(JSON.stringify(report, null, 2));
} else {
  console.log('=== LyricsEnrai Studio Doctor (/lyricsenrai) ===');
  for (const [name, c] of Object.entries(report.checks)) {
    const tag = c.ok ? '[OK]  ' : c.required ? '[MISS]' : '[INFO]';
    console.log(`  ${tag} ${name.padEnd(15)} ${c.detail}`);
  }
  console.log(allRequiredOk
    ? '\nResult: READY — Invoke anytime with /lyricsenrai'
    : '\nResult: MISSING REQUIRED TOOLS — Install Node.js 18+ and FFmpeg/FFprobe in PATH.');
}

process.exit(allRequiredOk ? 0 : 1);
