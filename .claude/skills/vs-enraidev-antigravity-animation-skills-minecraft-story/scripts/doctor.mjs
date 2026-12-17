#!/usr/bin/env node
// Cek instalasi Antigravity sebelum mulai project / sebelum Wave Produksi. Exit 1 kalau ada FAIL.
//   node <skill>/scripts/doctor.mjs            cek lokal (Node, ffmpeg, agent Antigravity, guard_paths)
//   node <skill>/scripts/doctor.mjs --rcon     + tes koneksi server (hanya `list` dan `script run 1+1`)
//   node <skill>/scripts/doctor.mjs --agents-dir <folder>
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { SKILL_DIR, defaultAgentsDir, sourceAgents, renderAgent, parseAgentFrontmatter } from "./lib/agents.mjs";

const argv = process.argv.slice(2);
const ai = argv.indexOf("--agents-dir");
const agentsDir = ai >= 0 ? path.resolve(argv[ai + 1]) : defaultAgentsDir();
let fails = 0, warns = 0;
const ok = (m) => console.log(`  OK    ${m}`);
const warn = (m) => { warns++; console.log(`  WARN  ${m}`); };
const fail = (m) => { fails++; console.log(`  FAIL  ${m}`); };

console.log("Lingkungan");
const major = +process.versions.node.split(".")[0];
major >= 20 ? ok(`Node ${process.versions.node}`) : major >= 18 ? warn(`Node ${process.versions.node} (disarankan 20+ / 24+ untuk engine Remotion)`) : fail(`Node ${process.versions.node} — butuh 18+`);
for (const bin of ["ffmpeg", "ffprobe"]) {
  const r = spawnSync(bin, ["-version"], { encoding: "utf8" });
  r.status === 0 ? ok(`${bin} ada di PATH`) : fail(`${bin} tidak ada di PATH (dipakai word_count --audio dan assemble.mjs)`);
}
path.basename(SKILL_DIR) === "minecraft-story" ? ok(`folder skill: ${SKILL_DIR}`) : warn(`folder skill bernama "${path.basename(SKILL_DIR)}", bukan "minecraft-story" — /minecraft-story mungkin tidak dikenali`);

console.log(`Agent Antigravity (${agentsDir})`);
const ANTIGRAVITY_TOOLS = new Set(["read_file", "edit_file", "write_file", "run_command", "manage_task", "search_web"]);
for (const a of sourceAgents()) {
  const inst = path.join(agentsDir, a.name);
  if (!fs.existsSync(inst)) {
    warn(`${a.name} belum dipasang di ${agentsDir} (bisa pakai define_subagent atau jalankan install.mjs)`);
    continue;
  }
  const text = fs.readFileSync(inst, "utf8");
  const fm = parseAgentFrontmatter(text);
  if (!fm) { fail(`${a.name}: frontmatter YAML tidak valid`); continue; }
  if (fm.subagent !== "true" || fm.mainAgent !== "false") {
    fail(`${a.name}: frontmatter Antigravity butuh subagent: true dan mainAgent: false`);
    continue;
  }
  const tools = (fm.tools || "").replace(/^\[|\]$/g, "").split(",").map((s) => s.trim()).filter(Boolean);
  const badTools = tools.filter((t) => !ANTIGRAVITY_TOOLS.has(t));
  if (badTools.length) { fail(`${a.name}: tool tidak dikenal Antigravity: ${badTools.join(", ")}`); continue; }
  const rawSrc = fs.readFileSync(a.src, "utf8");
  const norm = (p) => fs.existsSync(p) ? fs.realpathSync(p).toLowerCase() : path.resolve(p).toLowerCase();
  const isBundledPluginDir = norm(agentsDir) === norm(path.join(SKILL_DIR, "..", "..", "agents"));
  if (text !== renderAgent(a.src) && !(isBundledPluginDir && text === rawSrc)) warn(`${a.name}: beda dari agents/${a.name} di skill → jalankan install.mjs lagi`);
  else ok(`${a.name} (tools: ${tools.join(", ")})`);
}

console.log("Ownership guard (guard_paths.mjs)");
const gp = path.join(SKILL_DIR, "scripts", "guard_paths.mjs");
if (!fs.existsSync(gp)) {
  fail("guard_paths.mjs tidak ditemukan");
} else {
  const cliDeny = spawnSync(process.execPath, [gp, "camera-director"], {
    encoding: "utf8",
    input: JSON.stringify({ tool_name: "Write", tool_input: { file_path: path.join(SKILL_DIR, "_outside.md") } }),
  });
  const agyDeny = spawnSync(process.execPath, [gp, "camera-director"], {
    encoding: "utf8",
    input: JSON.stringify({ hookEventName: "PreToolUse", toolCall: { name: "write_file", args: { Path: path.join(SKILL_DIR, "_outside.md") } } }),
  });
  let agyDecision = null;
  try { agyDecision = JSON.parse((agyDeny.stdout || "{}").trim()).decision; } catch {}
  cliDeny.status === 2 && agyDeny.status === 0 && agyDecision === "deny"
    ? ok("guard_paths.mjs aktif (mode CLI & kontrak hooks.json Antigravity)")
    : fail(`guard_paths.mjs gagal cek (cli=${cliDeny.status}, agy=${agyDeny.status}/${agyDecision})`);
}

console.log("Project (folder kerja sekarang)");
const rc = path.resolve(".rcon.json");
let cfg = null;
if (!fs.existsSync(rc)) warn(`.rcon.json tidak ada di ${process.cwd()} — hanya wajib untuk Jalur P1 (RCON server)`);
else {
  try { cfg = JSON.parse(fs.readFileSync(rc, "utf8")); ok(".rcon.json terbaca"); } catch (e) { fail(`.rcon.json rusak: ${e.message}`); }
  if (cfg && !(cfg.tick_freeze && cfg.tick_unfreeze))
    warn('.rcon.json belum punya "tick_freeze"/"tick_unfreeze". Di Carpet 1.20.1 `tick freeze` adalah TOGGLE: cek `/tick freeze status` di server, lalu isi mis. "tick_freeze": "tick freeze on", "tick_unfreeze": "tick freeze off"');
}
fs.existsSync(path.resolve("projects")) ? ok("folder projects/ ada") : warn("folder projects/ belum ada di sini");

if (argv.includes("--rcon")) {
  console.log("Server (RCON)");
  const { Rcon, resolveConfig, failureOf } = await import("./mc/rcon.mjs");
  const r = new Rcon(resolveConfig({}));
  try {
    await r.connect();
    ok(`terhubung: ${(await r.send("list")).trim()}`);
    const s = await r.send("script run 1+1");
    failureOf(s) ? fail(`scarpet tidak menjawab (Carpet terpasang di server?): ${failureOf(s)}`) : ok(`scarpet aktif: ${s.trim()}`);
  } catch (e) { fail(`RCON: ${e.message}`); } finally { r.close(); }
}

console.log(`\n${fails} FAIL, ${warns} WARN`);
process.exit(fails ? 1 : 0);
