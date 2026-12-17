#!/usr/bin/env node
// Ownership guard untuk wilayah agent (ownership.json), mendukung dua kontrak:
//   1. Kontrak Antigravity hooks.json (PreToolUse): stdin { hookEventName: "PreToolUse", toolCall: { name, args } }
//      -> stdout JSON {"decision": "allow"} atau {"decision": "deny", "reason": "..."} (exit 0)
//   2. Kontrak CLI / test suite: stdin { tool_name, tool_input }
//      -> exit 0 (boleh) atau exit 2 + stderr (ditolak)
// Pemakaian:
//   node <skill>/scripts/guard_paths.mjs <agent>
//   node <skill>/scripts/guard_paths.mjs <agent> --bash
import { OWNERSHIP, ownGlobs, matchAny, splitProject } from "./lib/ownership.mjs";

const agent = process.argv[2];
const bashMode = process.argv.includes("--bash");

let raw = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (c) => (raw += c));
process.stdin.on("end", () => {
  let input = {};
  try { input = JSON.parse(raw || "{}"); } catch { return respondDeny(false, "input hook bukan JSON"); }

  const isAgyHook = Boolean(input.toolCall || input.hookEventName === "PreToolUse");
  if (!agent || !OWNERSHIP.agents[agent]) return respondDeny(isAgyHook, `agent tidak dikenal di ownership.json: ${agent}`);

  if (isAgyHook) {
    const tc = input.toolCall ?? {};
    const name = String(tc.name ?? "");
    const args = tc.args ?? {};
    if (bashMode || name === "run_command") {
      const cmd = String(args.CommandLine ?? args.command ?? "");
      for (const pat of OWNERSHIP.bash_forbidden?.[agent] ?? []) {
        if (new RegExp(pat, "i").test(cmd)) {
          return respondDeny(true, `${agent} tidak boleh mengirim command ke server (pola /${pat}/). Selama Wave Produksi semua agent hanya menghasilkan file; orchestrator yang menjalankan RCON di Step 8.`);
        }
      }
      return respondAllow(true);
    }
    const file = args.Path ?? args.path ?? args.file_path;
    if (!file) return respondAllow(true);
    return checkFile(true, file);
  }

  const ti = input.tool_input ?? {};
  if (bashMode) {
    const cmd = String(ti.command ?? "");
    for (const pat of OWNERSHIP.bash_forbidden?.[agent] ?? []) {
      if (new RegExp(pat, "i").test(cmd)) {
        return respondDeny(false, `${agent} tidak boleh mengirim command ke server (pola /${pat}/). Selama Wave Produksi semua agent hanya menghasilkan file; orchestrator yang menjalankan RCON di Step 8.`);
      }
    }
    return respondAllow(false);
  }

  const file = ti.file_path ?? ti.notebook_path ?? ti.path;
  if (!file) return respondAllow(false);
  return checkFile(false, file);
});

function checkFile(isAgyHook, file) {
  const sp = splitProject(file);
  if (!sp) return respondDeny(isAgyHook, `${agent} hanya boleh menulis di dalam projects/<slug>/ — ditolak: ${file}`);

  const own = ownGlobs(agent);
  if (matchAny(sp.rel, own)) return respondAllow(isAgyHook);

  const ro = matchAny(sp.rel, OWNERSHIP.readonly_after_gate5) ? " File ini BACA SAJA setelah GATE 5." : "";
  return respondDeny(
    isAgyHook,
    `${agent} tidak memiliki ${sp.rel}.${ro}\n` +
      `MILIKKU: ${own.join(", ") || "(tidak ada)"}\n` +
      `Butuh perubahan di file ini? Jangan edit — tulis permintaan ke REQUESTS/${agent}__<topik>.md (file, alasan, perubahan yang diminta).`
  );
}

function respondAllow(isAgyHook) {
  if (isAgyHook) process.stdout.write(JSON.stringify({ decision: "allow" }) + "\n");
  process.exit(0);
}

function respondDeny(isAgyHook, msg) {
  if (isAgyHook) {
    process.stdout.write(JSON.stringify({ decision: "deny", reason: `[guard_paths] DITOLAK: ${msg}` }) + "\n");
    process.exit(0);
  }
  process.stderr.write(`[guard_paths] DITOLAK: ${msg}\n`);
  process.exit(2);
}
