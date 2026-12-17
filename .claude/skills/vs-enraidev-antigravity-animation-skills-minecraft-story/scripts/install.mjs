#!/usr/bin/env node
// Pasang agent subagent Antigravity untuk minecraft-story ke folder plugin/agents (atau --dest <folder-agents>).
//   node <skill>/scripts/install.mjs            pasang / perbarui semua agent
//   node <skill>/scripts/install.mjs --dry      tampilkan saja apa yang akan ditulis
//   node <skill>/scripts/install.mjs --dest <folder-agents>
import fs from "node:fs";
import path from "node:path";
import { SKILL_DIR, DEFAULT_SKILL, defaultAgentsDir, sourceAgents, renderAgent } from "./lib/agents.mjs";

const argv = process.argv.slice(2);
const dry = argv.includes("--dry");
const di = argv.indexOf("--dest");
const dest = di >= 0 ? path.resolve(argv[di + 1]) : defaultAgentsDir();

console.log(`skill : ${SKILL_DIR}${SKILL_DIR === DEFAULT_SKILL ? "" : `  (path skill disesuaikan dari ${DEFAULT_SKILL})`}`);
console.log(`tujuan: ${dest}`);
if (!dry) fs.mkdirSync(dest, { recursive: true });

let n = 0;
for (const a of sourceAgents()) {
  const want = renderAgent(a.src);
  const out = path.join(dest, a.name);
  const have = fs.existsSync(out) ? fs.readFileSync(out, "utf8") : null;
  const state = have === null ? "baru" : have === want ? "sama" : "diperbarui";
  if (state !== "sama") { n++; if (!dry) fs.writeFileSync(out, want); }
  console.log(`  ${state.padEnd(10)} ${a.name}`);
}
console.log(dry ? `(--dry) ${n} file akan ditulis.` : `${n} file ditulis. Jalankan doctor.mjs untuk verifikasi.`);
