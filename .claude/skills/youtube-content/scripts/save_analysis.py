#!/usr/bin/env python3
"""حفظ تحليل فيديو يوتيوب في أرشيف المشروع (مكتبة بايثون القياسية فقط، بلا شبكة).

مقتبس بتصرّف من مهارة youtube-content (save_analysis.py)، مع:
- الحفظ داخل المستودع: reports/competitors/youtube/ (أو YT_KNOWLEDGE_DIR)
- فحص رقم الفيديو (11 حرفاً من [A-Za-z0-9_-]) لمنع الكتابة خارج المجلد
- رأس الملف بـ JSON-في-YAML بدل pyyaml

    python3 save_analysis.py --mode wisdom --tags "كرتون,حيوانات" < data.json
data.json: {"video_id": "...", "metadata": {...}, "transcript": {...}|null, "errors": [], "analysis": "..."}
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def base_dir() -> Path:
    d = Path(os.environ.get("YT_KNOWLEDGE_DIR") or ROOT / "reports" / "competitors" / "youtube")
    (d / "analyses").mkdir(parents=True, exist_ok=True)
    (d / "raw").mkdir(parents=True, exist_ok=True)
    return d


def clean(s) -> str:
    """نص سطر واحد آمن داخل جدول Markdown."""
    return re.sub(r"\s+", " ", re.sub(r"[\r\n|]+", " ", str(s or ""))).strip()


def update_index(d: Path, fm: dict, fname: str) -> None:
    idx = d / "index.md"
    row = (f"| {fm['analyzed'][:10]} | [{clean(fm['title'])}](analyses/{fname}) | {clean(fm['channel'])} "
           f"| {fm.get('views', '')} | {fm.get('views_per_sub', '')} | {fm['analysis_mode']} | {', '.join(map(clean, fm['tags']))} |")
    head = ("# أرشيف تحليلات يوتيوب\n\nكل فيديو حُلِّل مرة واحدة؛ ابحث هنا قبل التحليل من جديد "
            "(`search_knowledge.py`).\n\n| التاريخ | العنوان | القناة | المشاهدات | مشاهدات/مشترك | الأسلوب | الوسوم |\n"
            "|---|---|---|---|---|---|---|\n")
    lines = (idx.read_text(encoding="utf-8") if idx.exists() else head).rstrip("\n").split("\n")
    lines = [l for l in lines if f"(analyses/{fname})" not in l]  # استبدال لا تكرار
    pos = next((i + 2 for i, l in enumerate(lines) if l.startswith("| التاريخ |")), len(lines))
    lines.insert(pos, row)
    idx.write_text("\n".join(lines) + "\n", encoding="utf-8")


def save(data: dict, mode: str, tags: list) -> tuple:
    vid = data.get("video_id", "")
    if not ID_RE.match(vid):
        raise ValueError(f"رقم فيديو غير صالح: {vid!r}")
    md = data.get("metadata") or {}
    now = datetime.now(timezone.utc)
    d = base_dir()
    fname = f"{now:%Y-%m-%d}_{vid}.md"
    fm = {
        "video_id": vid, "url": f"https://youtube.com/watch?v={vid}",
        "title": md.get("title", "?"), "channel": md.get("channel", "?"),
        "duration_seconds": md.get("duration_seconds"), "views": md.get("view_count"),
        "views_per_sub": md.get("views_per_sub"), "analyzed": now.isoformat(timespec="seconds"),
        "analysis_mode": mode, "tags": tags,
    }
    head = "---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in fm.items()) + "---\n\n"
    body = (f"# {clean(fm['title'])}\n\n**القناة:** {clean(fm['channel'])} — **المدة:** {fm['duration_seconds']} ث — "
            f"**المشاهدات:** {fm['views']} — **مشاهدات/مشترك:** {fm['views_per_sub']}\n\n")
    ap = d / "analyses" / fname
    ap.write_text(head + body + data.get("analysis", "").strip() + "\n", encoding="utf-8")
    rp = d / "raw" / fname.replace(".md", ".json")
    rp.write_text(json.dumps({k: data.get(k) for k in ("video_id", "metadata", "transcript", "errors")}
                             | {"fetched": now.isoformat()}, ensure_ascii=False, indent=1), encoding="utf-8")
    update_index(d, fm, fname)
    return ap, rp


def main():
    ap = argparse.ArgumentParser(description="احفظ تحليل فيديو في الأرشيف")
    ap.add_argument("--mode", default="summary", help="wisdom | summary | qa | quotes | formula | custom")
    ap.add_argument("--tags", default="")
    a = ap.parse_args()
    try:
        data = json.load(sys.stdin)
        p1, p2 = save(data, a.mode, [t.strip() for t in a.tags.split(",") if t.strip()])
    except (json.JSONDecodeError, ValueError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        sys.exit(1)
    print(json.dumps({"saved": True, "analysis_path": str(p1), "raw_path": str(p2)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
