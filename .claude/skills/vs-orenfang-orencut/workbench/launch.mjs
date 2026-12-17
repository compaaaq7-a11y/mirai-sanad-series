import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { once } from 'node:events';
import { constants } from 'node:fs';
import { cp, mkdir, mkdtemp, open, readFile, realpath, rename, rm, stat, writeFile } from 'node:fs/promises';

import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { promisify } from 'node:util';
import { createShell } from './shell.mjs';

const localRoot = dirname(fileURLToPath(import.meta.url));

const canonical = join(localRoot, 'orencut-library');
const run = promisify(execFile);
const flags = new Set(process.argv.slice(2));
const testing = flags.has('--check') || flags.has('--e2e');
const secrets = new Set();
let workspace, lock, studio, server, editorDir;
const finish = new Promise(resolve => {
  for (const signal of ['SIGINT','SIGTERM','SIGHUP']) process.once(signal, resolve);
});

function safe(error) {
  let text = String(error?.stack || error || '未知错误');
  for (const secret of secrets) text = text.replaceAll(secret, '[已隐去]');
  return text.replace(/https?:\/\/[^\s'"<>]+/g, '[本地地址]');
}

async function seed(project) {
  let current;
  try {
    current = await stat(project);
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }
  if (current) {
    if (!current.isDirectory() || !(await stat(join(project,'film.html'))).isFile()) {
      throw new Error('试剪工程不完整，已保留原有文件。');
    }
    return;
  }
  const stage = await mkdtemp(join(dirname(project), '.seed-'));
  try {
    const fresh = join(stage, 'project');
    await cp(join(localRoot, 'fixture'), fresh, {recursive:true, force:false, errorOnExist:true});
    await rename(fresh, project);
  } finally { await rm(stage, {recursive:true, force:true}); }
}

async function main() {
  if ([...flags].some(x => !['--check','--e2e','--serve'].includes(x)) || flags.size > 1) {
    throw new Error('用法：OrenCut 剪辑试用.command [--check | --e2e | --serve]');
  }
  const app = join(localRoot, 'node_modules', 'openfilm');
  const pkg = JSON.parse(await readFile(join(app,'package.json'), 'utf8'));
  if (pkg.name !== 'openfilm' || pkg.version !== '0.5.2' || typeof pkg.exports?.['./server'] !== 'string') {
    throw new Error('需要本机固定的 OpenFilm 0.5.2，未使用其他版本启动。');
  }
  const sourceRoot = await realpath(canonical);
  const original = testing ? await readFile(join(sourceRoot,'studio.html')) : null;
  workspace = testing ? await mkdtemp(join(localRoot,'.check-')) : join(localRoot,'workspace');
  const state = join(workspace,'.studio');
  const library = join(workspace,'projects');
  const projectPath = join(library,'OrenCut 试剪');
  const isolated = {
    OPENFILM_HOME:join(state,'home'), OPENFILM_SHARED_HOME:join(state,'shared'),
    OPENFILM_LIBRARY:library, OPENFILM_SKILLS:join(state,'skills'), OPENFILM_EXPORTS:join(state,'exports'),
  };
  await mkdir(state,{recursive:true,mode:0o700});
  try { lock = await open(join(state,'workbench.lock'),'wx',0o600); }
  catch (error) {
    if (error.code === 'EEXIST') throw new Error('OrenCut 剪辑试用已启动或上次异常退出。确认试用进程结束后再移除 workspace/.studio/workbench.lock。');
    throw error;
  }
  await lock.writeFile(`${process.pid}\n`);
  await Promise.all(Object.values(isolated).map(folder => mkdir(folder,{recursive:true,mode:0o700})));
  await seed(projectPath);
  Object.assign(process.env, isolated, {OPENFILM_NO_BROWSER:'1', OPENFILM_NO_UPDATE_CHECK:'1'});
  delete process.env.OPENFILM_API_KEY;
  const entry = pathToFileURL(join(app,pkg.exports['./server']));
  const {startStudio} = await import(entry.href);
  const {agentKeyOf, listProjects} = await import(pathToFileURL(join(app,'studio/server/projects.mjs')).href);
  const key = randomBytes(32).toString('hex');
  const browserKey = agentKeyOf(key);
  secrets.add(key);
  secrets.add(browserKey);
  // Use OpenFilm's own theme preference in this editor only, without modifying the installed package.
  const editorSource = join(app, 'studio/ui/dist');
  editorDir = await mkdtemp(join(state, '.editor-ui-'));
  const html = await readFile(join(editorSource, 'index.html'), 'utf8');
  const nativeTheme = "    var t = 'dark';\n    try { t = localStorage.getItem('openfilm.theme') || 'dark'; } catch (e) {}";
  assert.equal(html.split(nativeTheme).length, 2, '内嵌剪辑器的原生主题入口不匹配');
  const darkTheme = `    var t = 'dark';
    try {
      var chosen = localStorage.getItem('openfilm.theme');
      if (chosen === 'light' || chosen === 'dark' || chosen === 'system') t = chosen;
      else localStorage.setItem('openfilm.theme', t);
    } catch (e) {}`;
  await cp(join(editorSource, 'assets'), join(editorDir, 'assets'), {recursive:true, mode:constants.COPYFILE_FICLONE});
  await cp(join(localRoot,'native-project-bridge.js'), join(editorDir,'assets/orencut-project-bridge.js'), {force:false,errorOnExist:true});
  await writeFile(join(editorDir, 'index.html'), html.replace(nativeTheme, darkTheme).replace('</head>',
    '<script defer src="/assets/orencut-project-bridge.js"></script>\n</head>'), {flag:'wx'});
  studio = await startStudio({port:0, key, editorDir, advertise:false, openBrowser:()=>{}});
  const studioUrl = new URL(studio.origin);
  if (studioUrl.hostname !== '127.0.0.1' || studioUrl.protocol !== 'http:') throw new Error('编辑器不是本机 IPv4 监听。');
  const api = async (path, method = 'GET', value) => {
    const res = await fetch(studio.origin + path,{method, headers:{'x-studio-key':browserKey, 'content-type':'application/json'},
      body:value === undefined ? undefined : JSON.stringify(value), signal:AbortSignal.timeout(10000)});
    if (!res.ok) throw new Error(`OpenFilm ${method} ${path} HTTP ${res.status}。`);
    return res.json();
  };
  const health = await api('/api/health');
  if (health.version !== '0.5.2' || health.product !== 'openfilm-studio') throw new Error('独立 OpenFilm 实例校验失败。');
  const demoPath = await realpath(projectPath);
  const project = (await listProjects()).find(p => p.path === demoPath && !p.missing)
    ?? (await api('/api/projects','POST',{path:demoPath,create:false})).project;
  const actual = await api(`/api/projects/${encodeURIComponent(project.id)}`);
  if (!actual.value?.tracks) throw new Error('OpenFilm 未读到独立试剪工程的时间线。');
  async function nativeOpenForProject(requested) {
    const projects = (await listProjects({listedOnly: requested === null})).filter(p => !p.missing);
    // A demo shown by the old shell is not evidence that the person chose it over their edits.
    const selected = requested === null
      ? projects.find(p => p.id !== project.id) ?? projects.find(p => p.id === project.id)
      : projects.find(p => p.id === requested);
    const native = new URL('/open', studio.origin);
    native.searchParams.set('key', browserKey);
    native.searchParams.set('to', selected ? `/projects/${encodeURIComponent(selected.id)}` : '/');
    return native.href;
  }
  server = await createShell({sourceRoot,localRoot,studioOrigin:studio.origin,nativeOpenForProject});
  server.listen(testing ? 0 : 4184,'127.0.0.1');
  await once(server,'listening');
  const origin = `http://127.0.0.1:${server.address().port}`;
  if (testing) {
    const { checkShell } = await import('./verify.mjs');
    const count = await checkShell(origin, sourceRoot);
    let report = { version:health.version, cards:count, projectOpened:true, localReadOnlyRoutes:true, browserBootstrapGated:true };
    if (flags.has('--e2e')) {
      const { checkBrowser } = await import('./browser-test.mjs');
      report = {...report,...await checkBrowser({origin,app,project,api,evidence:join(localRoot,'evidence')})};
    }
    assert.ok((await readFile(join(sourceRoot,'studio.html'))).equals(original), '原始 Studio 页面须保持不变');
    await new Promise(resolve => process.stdout.write(JSON.stringify(report) + '\n',resolve));
    return;
  }
  if (!flags.has('--serve')) {
    try { await run('/usr/bin/open',['-b','com.citrolabs.ego.lite',origin + '/']); }
    catch { await run('/usr/bin/open',[origin + '/']); }
  }
  console.log(`OrenCut 剪辑试用 · ${origin}/`);
  console.log('在顶栏切换「动效组件」与「剪辑」。退出试用请在本窗口按 Ctrl+C。');
  await finish;
}

async function fail(error) {
  await new Promise(resolve => process.stderr.write(safe(error) + '\n',resolve));
  process.exitCode = 1;
}

try { await main(); }
catch (error) { await fail(error); }
finally {
  try {
    if (server?.listening) await new Promise(done => {server.close(done); server.closeAllConnections();});
    await studio?.close();
  } catch (error) { await fail(error); }
  finally {
    if (editorDir) await rm(editorDir,{recursive:true,force:true});
    if (lock) {
      await lock.close();
      await rm(join(workspace,'.studio/workbench.lock'),{force:true});
    }
    if (testing && workspace) await rm(workspace,{recursive:true,force:true});
  }
}
// 0.5.2 starts auxiliary catalog/provider reads without awaiting or cancelling them.
// After the native editor and all local files are closed, do not retain those sockets.
process.exit(process.exitCode || 0);
