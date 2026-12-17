# Install di Antigravity (Windows / macOS / Linux)

1. **Cara paling mudah — Install sebagai Plugin Antigravity (disarankan):**
   Salin/clone root repo ke `~/.gemini/config/plugins/antigravity-animation-skills/`:
   - Semua skill (`cartoon-3d-short`, `captions`, `minecraft-shorts`, `minecraft-story`) dan ke-9 subagent (`agents/*.md`) langsung aktif sebagai satu unit di halaman Customizations Antigravity!
2. **Atau Install sebagai Skill standalone:**
   Salin `skills/minecraft-story` ke `~/.gemini/config/skills/minecraft-story/` (atau `<workspace>/.agents/skills/minecraft-story/`).
   - Untuk menyalin/menyesuaikan agent jika memakai folder kustom: `node <SKILL>/scripts/install.mjs`.
   - Cek kesiapan: `node <SKILL>/scripts/doctor.mjs` → harus `0 FAIL`.
   - Agentnya: `formula-analyst`, `script-writer`, `originality-checker`, `storyboard-director`, `set-builder`, `visual-director`, `camera-director`, `continuity-checker`, `packager-qa`.
3. Node 20+ (disarankan Node 24+ untuk engine Remotion Minecraft), `ffmpeg/ffprobe` di PATH, Python 3.10+ (`pillow`, `numpy`).
4. **Jalur R (DEFAULT — tanpa game):** butuh engine Minecraft Remotion (`engines/minecraft/` di repo ini) dan tekstur yang diekstrak dari `.jar` Minecraft Java milikmu sendiri (`SKILL.md`, Jalur R, R0).
5. **Jalur P1 (in-game, opsional):** dua instance **Java 1.20.1 + Fabric** (`TOOLS.md` §0):
   - `MC-Story Server`: dedicated server lokal + Carpet + WorldEdit, `enable-rcon=true`, world superflat.
   - `MC-Story Client`: Sodium + Iris + BBS + ReplayMod + skin loader, connect ke `localhost`.
6. Untuk P1, copy `scripts/mc/scarpet/*.sc` ke `<server>/config/carpet/scripts/` dan isi `.rcon.json` di root project:
   ```json
   { "host": "127.0.0.1", "port": 25575, "password": "ganti-ini",
     "tick_freeze": "tick freeze on", "tick_unfreeze": "tick freeze off" }
   ```
7. Tes app scarpet di game (`SKILL.md` Step 0.5 langkah 6), lalu `node <SKILL>/scripts/doctor.mjs --rcon`.

**Tes pipeline (tanpa server):**
```powershell
node <SKILL>/tests/run_tests.mjs
```
Hasil harus `0 gagal`. Tes memakai fixture `tests/demo/projects/demo` (2 set, 3 shot) plus verifikasi kontrak ownership & Antigravity `guard_paths`.

# Prompt pembuka di Antigravity

```text
Pakai skill minecraft-story.
Mulai project baru: <slug-project>.
Ide: <ide cerita / "bebas, kasih 5 konsep">.
Path produksi: R (render Remotion, tanpa game). Pakai P1 (in-game: Scarpet + BBS + ReplayMod) kalau engine Minecraft tidak ada di repo.
Script referensi aku taruh di projects/<slug-project>/refs/ (atau aku paste di bawah).
Jalankan step by step sesuai SKILL.md, berhenti di setiap GATE.
Durasi wajib 2:15. Transformative, jangan mirip referensi.
```

Lanjut tiap gate cukup: `lanjut` / `revisi: ...`

# File penting

| File | Isi |
|---|---|
| `SKILL.md` | alur step + gate, Wave Produksi paralel lewat `invoke_subagent` |
| `RULES.md` | durasi, struktur, gaya script, set & LAYOUT, kepemilikan file, kamera |
| `PIPELINE.md` | arsitektur, skema lapisan + hasil compile, alur take, scarpet, framing |
| `TOOLS.md` | daftar mod/tool + pembagian server/client + konflik |
| `ownership.json` | wilayah tulis tiap agent (sumber tunggal untuk audit & guard) |
| `scripts/compile_shots.mjs` | gabung lapisan → `shots/<shot>.json`, timing VO, cek clipping/bbox/framing |
| `scripts/check_ownership.mjs` | snapshot + audit kepemilikan sesudah wave |
| `scripts/guard_paths.mjs` | guard wilayah agent (mendukung Antigravity `hooks.json` & CLI test) |
| `scripts/mc/` | RCON client (mengenali balasan error), shot runner (prep/take), app scarpet |
| `scripts/assemble.mjs` | cek frame tiap render → concat → mux `mix.wav` → `final.mp4` 4050 frame |
| `scripts/install.mjs` / `doctor.mjs` | pasang/sync agent Antigravity / cek lingkungan + guard |
| `scripts/word_count.mjs` | hitung kata & durasi VO (target: 347–368 kata, VO 2:10–2:14) |
| `tests/run_tests.mjs` | regresi pipeline |
