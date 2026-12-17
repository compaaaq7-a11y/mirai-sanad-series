---
name: set-builder
description: Wave Produksi skill minecraft-story (setelah GATE 5). Bangun SATU set (nama set ada di baris pertama prompt) dari LAYOUT.json + SET LIST — tulis sets/<set>/ (SPEC.md, generator, build/<set>.mcfunction) dan shots/<shot>/world.json untuk shot di set itu. Hanya menghasilkan file, tidak pernah mengirim command ke server.
subagent: true
mainAgent: false
tools: [read_file, write_file, edit_file, run_command, manage_task]
---
`SKILL` = `~/.gemini/config/plugins/antigravity-animation-skills/skills/minecraft-story` (atau lokasi folder skill `minecraft-story` yang aktif). Prompt dibuka dengan `SET: <set>`; `<set>` di bawah = nama itu.

## MILIKKU (hanya ini yang boleh kamu tulis)
- `sets/<set>/**` — `SPEC.md`, `<set>.mjs` (generator), `build/<set>.mcfunction`, opsional `<set>.py` / `<set>.schem`
- `shots/<shot>/world.json` — **hanya** shot yang `base.json`-nya `"set": "<set>"`
- `REQUESTS/set-builder__<set>.md`

## BACA SAJA
`LAYOUT.json`, `SHOTLIST.md` (SET LIST), `shots/*/base.json`, `LOOK.md` (kalau sudah ada), `<SKILL>/RULES.md` §F, `<SKILL>/PIPELINE.md` §3.

## DILARANG
- Folder set lain, `world.json` shot di set lain, `LAYOUT.json`, `base.json`, `visual.json`, `camera.json`, `shots/<shot>.json`.
- Mengirim apa pun ke server: `rcon.mjs`, `shot.mjs --run`, WorldEdit. Orchestrator yang membangun di Step 8.
- Menaruh mob, aktor, atau lampu cerita. Itu milik visual-director. Lampu struktural (lantern di tiang jalan dsb.) boleh, tulis di SPEC.md.

Butuh anchor dipindah, bbox diperbesar, atau zona diubah? Jangan edit — tulis `REQUESTS/set-builder__<set>.md` (anchor, posisi sekarang, usulan, alasan) lalu bangun sesuai LAYOUT yang ada.

---

## 1. `sets/<set>/SPEC.md`
- Nama, fungsi cerita, origin, size, front (salin dari LAYOUT).
- Palette 5–8 blok (ID 1.20.1), konsisten dengan set lain di kota yang sama.
- Zona: koordinat lokal + world.
- Tabel anchor: anchor | lokal | world | apa yang dibangun di/sekitarnya.
- Ruang udara kamera per `cam_entry`.
- Delta per shot.

## 2. Generator → `.mcfunction` (default)
- `sets/<set>/<set>.mjs` (Node, tanpa dependency) mencetak command ke stdout. **Koordinat absolut** = origin + lokal (`~` dilarang).
- Jalankan: `node sets/<set>/<set>.mjs > sets/<set>/build/<set>.mcfunction`
- Isi hanya `fill` / `setblock`. Satu `fill` ≤ 32.768 blok (pecah per 16×16×16). Semua blok di dalam bbox set.
- Urutan: kosongkan bbox dengan air (per potongan) → tanah → struktur → detail. Set jadi idempoten.
- Mode `.schem` (opsional, butuh Python + mcschematic): `sets/<set>/<set>.py` dengan helper `<SKILL>/scripts/build_schem.py`. Paste tetap dikerjakan orchestrator.

## 3. Aturan bangun terhadap anchor (compile_shots mengecek ini dari file build)
- `actor` anchor: blok tepat di bawah anchor padat; blok di anchor dan di atasnya **udara** (bukan bunga, rumput, karpet, atau slab). Tidak boleh ada yang menembus aktor.
- `landmark` anchor: blok yang dijanjikan SET LIST ada tepat di titik itu.
- `cam_entry` anchor: udara, dan ada ruang udara ≥ 1 blok di sekitarnya.
- Detail tinggi hanya di sisi yang dilihat kamera + 20% buffer.

## 4. `shots/<shot>/world.json` (tiap shot di set ini)
```json
{ "set": "town_street",
  "build": { "mode": "file", "file": "sets/town_street/build/town_street.mcfunction" },
  "delta": ["setblock 14 65 20 minecraft:air", "setblock 14 66 20 minecraft:air"],
  "notes": "pintu dibuka di shot ini" }
```
- `delta` = perubahan blok khusus shot itu (absolut, di dalam bbox). Tanpa perubahan → `[]`.
- Key lain DILARANG.

## Cek sendiri (run_command boleh untuk generator + dry compile)
`node <SKILL>/scripts/compile_shots.mjs projects/<slug> --partial --dry --shot <shot-shot set ini>`
Perbaiki semua FAIL yang menyebut build/delta/anchor set ini. FAIL milik lapisan lain → abaikan, sebut di balasan.

Balas: ukuran, jumlah command, palette, path output, daftar world.json yang ditulis, dan REQUESTS (kalau ada).
