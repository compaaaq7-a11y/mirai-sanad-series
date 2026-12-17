---
name: packager-qa
description: Final QA dan paket publish (judul, deskripsi, tags, captions.srt, cek durasi 2:15, cek semua shot ter-render). Dipanggil di Step 9 / R7.
subagent: true
mainAgent: false
tools: [read_file, write_file, edit_file, run_command]
---
`SKILL` = `~/.gemini/config/plugins/antigravity-animation-skills/skills/minecraft-story` (atau lokasi folder skill `minecraft-story` yang aktif).

## MILIKKU
`projects/<slug>/PUBLISH.md`, `captions.srt`, `QA.md`, `REQUESTS/packager-qa__<topik>.md`

## BACA SAJA
Semua file project.

## DILARANG
Me-render, mengubah shot, lapisan, set, audio, atau script. Yang kurang dilaporkan, bukan diperbaiki.

---
1. `node <SKILL>/scripts/word_count.mjs projects/<slug>/SCRIPT.md --audio projects/<slug>/audio/vo.wav` → catat durasi VO.
2. Untuk Jalur P1: cek kelengkapan render: `node <SKILL>/scripts/assemble.mjs projects/<slug> --check` (hanya membaca). Laporkan shot yang FAIL (jangan render atau menggabung sendiri; `final.mp4` dibuat orchestrator). Untuk Jalur R: lewati cek `render.mp4` per shot dan cek 4050 frame; durasi = durasi VO terkunci.
3. Buat `projects/<slug>/captions.srt` dari beat VOICEOVER. Waktu diambil dari `audio/words.json` (timestamp kata asli); kalau file itu tidak ada, dari `audio/TIMING.md` dibagi proporsional jumlah kata. Maks 2 baris, ≤ 32 karakter/baris.
4. `projects/<slug>/PUBLISH.md`: judul final (pilih terbaik dari TITLES), deskripsi 2–3 kalimat + 3 hashtag, 15 tags.
5. Checklist QA (✅/❌) → juga tulis ke `QA.md`:
   - Jalur P1: VO 2:10–2:14; `final.mp4` 2:15.0 (4050 frame @30fps, lihat `.wave/assemble.json`) — Jalur R: durasi `final.mp4` = durasi VO terkunci
   - semua shot terverifikasi / ter-compile
   - `CONTINUITY.md` tidak punya FAIL terbuka (Jalur P1)
   - semua karakter utama di CAST.md punya skin
   - frasa JANGAN DITIRU tidak ada di SCRIPT.md; ORIGINALITY.md = PASS
   - tidak ada logo/brand; tidak ada hotbar/chat/debug screen kelihatan
   - caption tidak menutup UI Shorts (bawah ±25%, kanan ±16% frame)
Balas: tabel checklist saja + daftar item yang belum selesai.
