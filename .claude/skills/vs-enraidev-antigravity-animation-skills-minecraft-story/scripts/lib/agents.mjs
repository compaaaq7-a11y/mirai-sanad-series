// Helper bersama install.mjs + doctor.mjs: daftar agent sumber Antigravity dan path skill aktif.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const SKILL_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..").replace(/\\/g, "/");
export const DEFAULT_SKILL = "~/.gemini/config/plugins/antigravity-animation-skills/skills/minecraft-story";

export const defaultAgentsDir = () => {
  const parent = path.resolve(SKILL_DIR, "..", "..");
  if (fs.existsSync(path.join(parent, "plugin.json"))) {
    return path.join(parent, "agents");
  }
  return path.join(os.homedir(), ".gemini", "config", "plugins", "antigravity-animation-skills", "agents");
};

export function sourceAgents() {
  const dir = path.join(SKILL_DIR, "agents");
  return fs.readdirSync(dir).filter((f) => f.endsWith(".md")).sort().map((f) => ({ name: f, src: path.join(dir, f) }));
}

/** Isi agent untuk dipasang di Antigravity: ganti placeholder <SKILL> / DEFAULT_SKILL dengan lokasi skill aktual. */
export function renderAgent(srcFile, skillDir = SKILL_DIR) {
  let s = fs.readFileSync(srcFile, "utf8");
  s = s.replaceAll(DEFAULT_SKILL, skillDir);
  s = s.replaceAll("<SKILL>", skillDir);
  return s;
}

/** Parse frontmatter YAML ringkas pada file agent Antigravity. */
export function parseAgentFrontmatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!m) return null;
  const out = {};
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([A-Za-z0-9_]+):\s*(.*)$/);
    if (kv) out[kv[1]] = kv[2].trim();
  }
  return out;
}
