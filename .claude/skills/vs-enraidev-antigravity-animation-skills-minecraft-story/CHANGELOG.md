# Perubahan Antigravity (2026-11-28): adaptasi & peningkatan untuk Antigravity

- Seluruh skill, dokumentasi, dan ke-9 subagent (`agents/*.md`) dikonversi ke format **Antigravity Plugin + Skills** (`subagent: true`, `mainAgent: false`, native tools `read_file`/`write_file`/`edit_file`/`run_command`/`manage_task`).
- `scripts/guard_paths.mjs` sekarang mendukung kontrak `hooks.json` Antigravity (`toolCall` + JSON `{"decision":"allow"|"deny"}`) selain mode CLI/test.
- `scripts/install.mjs` & `scripts/doctor.mjs` diperbarui ke struktur plugin/skill Antigravity (`~/.gemini/config/plugins/`).

# Perubahan 2026-11-26 (2): engine Minecraft ikut di repo publik

- Engine render jalur R sekarang ada di repo ini, folder `engines/minecraft/`: renderer (`src/minecraft/`), validator + stager set voxel (`npm run mc`), `scripts/mccheck`, ekstraktor tekstur, dan demo. **Tanpa tekstur Mojang**: user mengekstrak sendiri dari `.jar` Minecraft Java miliknya.
- R0: kalau engine tidak ada di project, salin dari `engines/minecraft/`, ekstrak tekstur, render demo. Berhenti dan tawarkan P1 hanya kalau user tidak punya Minecraft Java atau tes engine gagal.

# Perubahan 2026-11-26: jalur R (Remotion) jadi default

- `SKILL.md` punya bagian **"Jalur R — Render Remotion tanpa game"** (`R0–R7`): VO dikunci dulu → SHOTLIST satu dunia (`W0`) → `BUILD_PLAN` + Wave A (`world`, `fx`, `actors`, `infra`) → Wave B keying per section dengan gate `scripts/mccheck` → draft + review → suara → final 2K 60 fps + stems + captions.
- Step 0 menanyakan jalur; P1 (`Scarpet + BBS + ReplayMod`) tetap ada sebagai opsi. Step 5–9 hanya untuk P1.

# Ringkasan arsitektur pipeline P1

- `scripts/assemble.mjs`: cek jumlah frame + resolusi tiap render, concat dengan potong tepat per shot, buat `audio/mix.wav` kalau belum ada, mux → `final.mp4` tepat 4050 frame.
- `scripts/check_ownership.mjs`: snapshot + audit kepemilikan file sebelum & sesudah wave.
- Target kata `347–368` (= VO `2:10–2:14` pada `160–165` wpm), satu sumber di `word_count.mjs`.
