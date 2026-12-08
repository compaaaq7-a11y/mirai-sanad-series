#!/usr/bin/env python3
"""البحث في أرشيف تحليلات يوتيوب (مكتبة بايثون القياسية فقط، بلا شبكة).

    python3 search_knowledge.py --list          # الأحدث
    python3 search_knowledge.py "حيوانات"        # بحث بكلمة في العنوان والقناة والوسوم والمحتوى
    python3 search_knowledge.py --tag كرتون      # تصفية بوسم
    python3 search_knowledge.py --id dQw4w9WgXcQ # هل حُلّل هذا الفيديو من قبل؟
"""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def base_dir() -> Path:
    return Path(os.environ.get("YT_KNOWLEDGE_DIR") or ROOT / "reports" / "competitors" / "youtube")


def front(p: Path):
    t = p.read_text(encoding="utf-8")
    if not t.startswith("---\n") or "\n---\n" not in t[4:]:
        return None, t
    head, body = t[4:].split("\n---\n", 1)
    fm = {}
    for line in head.splitlines():
        k, _, v = line.partition(": ")
        try:
            fm[k] = json.loads(v)
        except json.JSONDecodeError:
            fm[k] = v
    fm["path"] = str(p)
    return fm, body


def main():
    ap = argparse.ArgumentParser(description="ابحث في أرشيف تحليلات يوتيوب")
    ap.add_argument("query", nargs="?")
    ap.add_argument("--list", "-l", action="store_true")
    ap.add_argument("--tag", "-t")
    ap.add_argument("--id")
    ap.add_argument("--limit", "-n", type=int, default=20)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    d = base_dir() / "analyses"
    rows = []
    for p in sorted(d.glob("*.md"), reverse=True) if d.exists() else []:
        fm, body = front(p)
        if not fm:
            continue
        tags = [str(t).lower() for t in fm.get("tags") or []]
        if a.tag and a.tag.lower() not in tags:
            continue
        if a.id and fm.get("video_id") != a.id:
            continue
        if a.query:
            q = a.query.lower()
            hay = " ".join([str(fm.get("title", "")), str(fm.get("channel", "")), " ".join(tags), body]).lower()
            if q not in hay:
                continue
        rows.append(fm)
    rows = rows[: a.limit]
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    if not rows:
        print("لا نتائج في", d)
        return
    for r in rows:
        print(f"{str(r.get('analyzed',''))[:10]}  {str(r.get('title',''))[:50]:<50}  {str(r.get('channel',''))[:20]:<20}  "
              f"{r.get('analysis_mode','')}  {r.get('video_id')}")
    print(f"\n{len(rows)} نتيجة من {d}")


if __name__ == "__main__":
    sys.exit(main())
