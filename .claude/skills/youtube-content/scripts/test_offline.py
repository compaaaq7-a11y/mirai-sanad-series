#!/usr/bin/env python3
"""اختبار بلا شبكة: تحليل الروابط، رفض الأرقام الخطرة، الحفظ ثم البحث في مجلد مؤقت."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
spec = importlib.util.spec_from_file_location("vi", ROOT / ".github/scripts/youtube_video_info.py")
src = (ROOT / ".github/scripts/youtube_video_info.py").read_text(encoding="utf-8")
ns = {}
exec(compile(src.split("sys.path.insert")[0] + src[src.index("API ="):src.index("def main")], "vi", "exec"), ns)

VID = "dQw4w9WgXcQ"
ok = True
for u in [VID, f"https://www.youtube.com/watch?v={VID}", f"https://youtu.be/{VID}", f"https://youtube.com/watch?v={VID}&t=30",
          f"https://www.youtube.com/embed/{VID}", f"https://youtube.com/shorts/{VID}?feature=share"]:
    r = ns["video_id"](u) == VID
    ok &= r
    print("PASS" if r else "FAIL", u)
for bad in ["not-a-valid-url", "../../etc/passwd"]:
    r = ns["video_id"](bad) is None
    ok &= r
    print("PASS" if r else "FAIL", "رفض:", bad)
r = ns["secs"]("PT1M14S") == 74
ok &= r
print("PASS" if r else "FAIL", "المدة PT1M14S = 74")

with tempfile.TemporaryDirectory() as t:
    env = dict(os.environ, YT_KNOWLEDGE_DIR=t)
    data = {"video_id": VID, "metadata": {"title": "عنوان | تجريبي", "channel": "قناة", "view_count": 10,
                                          "duration_seconds": 30, "views_per_sub": 2.5},
            "transcript": None, "errors": [], "analysis": "## الخلاصة\nتحليل تجريبي عن الحيوانات"}
    run = lambda args, inp=None: subprocess.run([sys.executable, "-I", *args], input=inp, capture_output=True, text=True, env=env)
    out = run([str(HERE / "save_analysis.py"), "--mode", "formula", "--tags", "كرتون,اختبار"], json.dumps(data))
    r = out.returncode == 0 and json.loads(out.stdout)["saved"]
    ok &= bool(r)
    print("PASS" if r else "FAIL", "الحفظ", out.stderr[-300:])
    out = run([str(HERE / "save_analysis.py")], json.dumps(dict(data, video_id="../../evil_x")))
    r = out.returncode == 1 and not any(Path(t).parent.glob("evil*"))
    ok &= r
    print("PASS" if r else "FAIL", "رفض الكتابة خارج المجلد")
    out = run([str(HERE / "search_knowledge.py"), "الحيوانات", "--json"])
    r = out.returncode == 0 and json.loads(out.stdout)[0]["video_id"] == VID
    ok &= r
    print("PASS" if r else "FAIL", "البحث بكلمة من المحتوى")
    out = run([str(HERE / "search_knowledge.py"), "--tag", "كرتون", "--json"])
    r = len(json.loads(out.stdout)) == 1
    ok &= r
    print("PASS" if r else "FAIL", "التصفية بوسم")
    idx = (Path(t) / "index.md").read_text(encoding="utf-8")
    r = "عنوان تجريبي" in idx and idx.count(VID) == 1
    ok &= r
    print("PASS" if r else "FAIL", "الفهرس (تنظيف | وعدم تكرار)")

print("\nكل الاختبارات نجحت" if ok else "\nبعض الاختبارات فشلت")
sys.exit(0 if ok else 1)
