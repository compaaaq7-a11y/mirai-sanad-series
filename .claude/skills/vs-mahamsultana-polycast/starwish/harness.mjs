#!/usr/bin/env node
// PolyCast's Starwish harness (runs on the harness VM, no AI model, no packages).
// It hands the job to starwish/job.js on the workspace VM, relays progress, and checks the result.
import fs from 'node:fs';

const head = { 'content-type': 'application/json', accept: 'application/json, text/event-stream',
  authorization: `Bearer ${process.env.STARWISH_MCP_TOKEN}` };
let n = 0;
async function rpc(method, params = {}) {
  const msg = { jsonrpc: '2.0', method, params };
  if (!method.startsWith('notifications/')) msg.id = ++n;
  const r = await fetch(process.env.STARWISH_MCP_URL, { method: 'POST', headers: head, body: JSON.stringify(msg) });
  if (r.headers.get('mcp-session-id')) head['mcp-session-id'] = r.headers.get('mcp-session-id');
  const text = await r.text();
  const reply = text ? JSON.parse(text) : {};
  if (reply.error) throw new Error(reply.error.message);
  return reply.result;
}
const call = async (name, args) => {
  const res = await rpc('tools/call', { name, arguments: args });
  let text = (res?.content || []).map(c => c.text || '').join('\n');
  let code = res?.isError ? 1 : 0;
  // run_command answers with JSON: { exit_code, stdout, stderr, timed_out }
  try { const o = JSON.parse(text); if (o && typeof o === 'object' && 'stdout' in o) { code = o.exit_code ?? code; text = o.stdout + (o.stderr ? '\n' + o.stderr : ''); } } catch {}
  return { text, code, isError: !!res?.isError || code !== 0 };
};
const sh = (command, timeout_seconds = 120) => call('run_command', { command, timeout_seconds });
const progress = (message) => call('progress', { message }).catch(() => {});
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

async function main() {
  const request = JSON.parse(fs.readFileSync('/job/request.json', 'utf8'));
  await rpc('initialize', { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'polycast', version: '1' } });
  await rpc('notifications/initialized');

  // the job's request goes to the workspace VM as a file; job.js does the rest
  await call('write_file', { path: '/tmp/polycast-request.json', content: JSON.stringify(request) });
  const where = await sh('for d in /agent "$PWD"; do [ -f "$d/starwish/job.js" ] && { echo "$d"; break; }; done');
  const root = where.text.trim().split('\n').pop();
  if (!root) throw new Error('PolyCast files not found on the workspace VM:\n' + where.text);

  await progress('Reading your script');
  const start = await sh(`cd '${root}' && (setsid nohup node starwish/job.js /tmp/polycast-request.json /tmp/polycast-ep /job/output > /tmp/polycast.log 2>&1 < /dev/null & echo $! > /tmp/polycast.pid) && cat /tmp/polycast.pid`);
  if (start.isError) throw new Error('could not start the render: ' + start.text);

  // follow the log until job.js says DONE or FAILED
  let last = '', status = '';
  for (let i = 0; i < 720; i++) {       // up to 2 hours; max_response_time ends the job sooner
    await sleep(10000);
    const r = await sh('L=$(grep -E "^(STAGE|DONE|FAILED)" /tmp/polycast.log 2>/dev/null | tail -n 1); echo "${L:--}"; kill -0 $(cat /tmp/polycast.pid) 2>/dev/null && echo RUNNING || echo STOPPED');
    const [line = '', state = ''] = r.text.trim().split('\n').slice(0, 2);
    if (line.startsWith('STAGE ') && line !== last) { last = line; await progress(line.slice(6)); }
    if (line.startsWith('DONE') || line.startsWith('FAILED')) { status = line; break; }
    if (state === 'STOPPED') { status = 'FAILED job stopped unexpectedly'; break; }
  }
  if (!status.startsWith('DONE')) {
    const tail = await sh('tail -n 40 /tmp/polycast.log');
    console.error(tail.text);
    throw new Error(status.replace(/^FAILED\s*/, '') || 'timed out');
  }
  await progress('Video ready');
  console.log(status);
}

main().catch((e) => { console.error('PolyCast failed:', e.message); process.exit(1); });
