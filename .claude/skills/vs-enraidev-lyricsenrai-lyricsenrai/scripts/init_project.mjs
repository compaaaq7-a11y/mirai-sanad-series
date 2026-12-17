#!/usr/bin/env node
// ============================================================================
// LYRICSENRAI 1-COMMAND SONG PROJECT SCAFFOLDER — By Enrai (enraidev)
// Creates a clean, self-contained 3D VS Code Lyric Typography project folder
// with templates, CascadiaCode.ttf, choreography.js, and helper scripts.
//
// Usage:
//   node scripts/init_project.mjs <project-dir> [--brand "ENRAI"] [--title "aboutYou.ts"] [--artist "The 1975"] [--fn "remember"] [--lang "TS"] [--port 4174] [--force]
// ============================================================================

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const SKILL_DIR = path.resolve(SCRIPT_DIR, '..');
const TPL_DIR = path.join(SKILL_DIR, 'templates');

const LANG_PRESETS = {
  TS: { icon: 'TS', label: 'TypeScript', col: '#3178c6', ext: 'ts' },
  JS: { icon: 'JS', label: 'JavaScript', col: '#e5c07b', ext: 'js' },
  RS: { icon: 'RS', label: 'Rust', col: '#dea584', ext: 'rs' },
  PY: { icon: 'PY', label: 'Python', col: '#61afef', ext: 'py' },
  GO: { icon: 'GO', label: 'Go', col: '#56b6c2', ext: 'go' },
  CPP: { icon: 'C+', label: 'C++', col: '#61afef', ext: 'cpp' },
};

function parseArgs(argv) {
  const positional = [];
  const flags = {};
  for (let i = 0; i < argv.length; i++) {
    if (argv[i].startsWith('--')) {
      const k = argv[i].slice(2);
      const v = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : 'true';
      flags[k] = v;
    } else {
      positional.push(argv[i]);
    }
  }
  return { positional, flags };
}

const { positional, flags } = parseArgs(process.argv.slice(2));
if (!positional[0] || flags.help) {
  console.log('Usage: node init_project.mjs <project-dir> [--brand ENRAI] [--title aboutYou.ts] [--artist "Artist"] [--fn remember] [--lang TS|RS|PY|JS|GO] [--port 4174] [--force]');
  process.exit(positional[0] ? 0 : 1);
}

const targetDir = path.resolve(positional[0]);
const brand = String(flags.brand || 'ENRAI');
const langKey = String(flags.lang || 'TS').toUpperCase();
const lang = LANG_PRESETS[langKey] || LANG_PRESETS.TS;
const title = String(flags.title || `aboutYou.${lang.ext}`);
const artist = String(flags.artist || 'Artist Name');
const fnName = String(flags.fn || 'remember');
const port = Number(flags.port || 4174);
const force = flags.force === 'true';
const brandSlug = (brand.toLowerCase().replace(/[^a-z0-9]+/g, '_') || 'enrai').replace(/^_|_$/g, '') || 'enrai';
const brandTab = String(flags['brand-tab'] || `${brandSlug}.${lang.ext}`);

fs.mkdirSync(path.join(targetDir, 'assets'), { recursive: true });
fs.mkdirSync(path.join(targetDir, 'scripts'), { recursive: true });

// 1. Copy core studio files
fs.copyFileSync(path.join(TPL_DIR, 'engine.js'), path.join(targetDir, 'engine.js'));
fs.copyFileSync(path.join(TPL_DIR, 'index.html'), path.join(targetDir, 'index.html'));
fs.copyFileSync(path.join(TPL_DIR, 'assets', 'CascadiaCode.ttf'), path.join(targetDir, 'assets', 'CascadiaCode.ttf'));

// Configure default port in server.mjs
const serverSrc = fs.readFileSync(path.join(TPL_DIR, 'server.mjs'), 'utf8')
  .replace('process.env.PORT || 4174', `process.env.PORT || ${port}`);
fs.writeFileSync(path.join(targetDir, 'server.mjs'), serverSrc, 'utf8');

// 2. Generate choreography.js if absent (or --force)
const choreoPath = path.join(targetDir, 'choreography.js');
if (!fs.existsSync(choreoPath) || force) {
  const esc = (s) => s.replace(/\\/g, '\\\\').replace(/'/g, "\\'");
  let choreo = fs.readFileSync(path.join(TPL_DIR, 'choreography.template.js'), 'utf8');
  choreo = choreo
    .replace("title: 'aboutYou.ts'", `title: '${esc(title)}'`)
    .replace("artist: 'Artist Name'", `artist: '${esc(artist)}'`)
    .replace("author: 'ENRAI'", `author: '${esc(brand)}'`)
    .replace("brandTab: 'enrai.ts'", `brandTab: '${esc(brandTab)}'`)
    .replace("fnName: 'remember'", `fnName: '${esc(fnName)}'`)
    .replace("fileIcon: 'TS'", `fileIcon: '${esc(lang.icon)}'`)
    .replace("langLabel: 'TypeScript'", `langLabel: '${esc(lang.label)}'`)
    .replace("tabIconCol: '#3178c6'", `tabIconCol: '${esc(lang.col)}'`);
  fs.writeFileSync(choreoPath, choreo, 'utf8');
}

// 3. Copy helper scripts into <project>/scripts/ for self-contained execution
const helperScripts = [
  'extract_audio_beats.mjs',
  'transcribe_lyrics.py',
  'audio_envelopes.py',
  'analyze_reference.mjs',
  'ab_compare.mjs',
  'render_120fps.mjs',
  'tiktok_prep.mjs',
];
for (const f of helperScripts) {
  const srcFile = path.join(SCRIPT_DIR, f);
  if (fs.existsSync(srcFile)) {
    let content = fs.readFileSync(srcFile, 'utf8');
    if (f === 'render_120fps.mjs' && port !== 4174) {
      content = content.replace('http://127.0.0.1:4174/?capture=1', `http://127.0.0.1:${port}/?capture=1`);
    }
    fs.writeFileSync(path.join(targetDir, 'scripts', f), content, 'utf8');
  }
}

// 4. Write minimal package.json if absent so ESM + local playwright installs cleanly
const pkgPath = path.join(targetDir, 'package.json');
if (!fs.existsSync(pkgPath)) {
  fs.writeFileSync(pkgPath, JSON.stringify({
    name: `lyricsenrai-${brandSlug}`,
    private: true,
    type: 'module',
    scripts: {
      preview: 'node server.mjs',
      render: 'node scripts/render_120fps.mjs',
    },
    dependencies: {
      'playwright-core': '^1.50.0',
    },
  }, null, 2) + '\n', 'utf8');
}

console.log('=== LYRICSENRAI PROJECT SCAFFOLDED ===');
console.log(JSON.stringify({
  projectDir: targetDir,
  brand,
  title,
  lang: lang.label,
  port,
  studioUrl: `http://127.0.0.1:${port}/`,
}, null, 2));
