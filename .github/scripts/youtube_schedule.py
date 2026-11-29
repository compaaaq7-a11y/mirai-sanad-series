"""جدولة نشر فيديو موجود في القناة: يصبح خاصاً الآن ويُنشر تلقائياً في publishAt.

    python .github/scripts/youtube_schedule.py publish/schedule/<x>.json
الملف: {"confirmed_by_owner": true, "id": "...", "title": "...", "publishAt": "2026-12-01T15:00:00Z"}
"""
import json, os, sys, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from youtube_publish import http, token  # noqa: E402

API = "https://www.googleapis.com/youtube/v3"


def main():
    req = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if req.get("confirmed_by_owner") is not True:
        sys.exit("الطلب غير مؤكَّد (confirmed_by_owner = true)")
    auth = {"Authorization": f"Bearer {token()}"}
    with http(f"{API}/videos?part=snippet,status&id={urllib.parse.quote(req['id'])}", headers=auth) as r:
        items = json.load(r).get("items", [])
    if not items or items[0]["snippet"]["title"] != req["title"]:
        sys.exit("الفيديو غير موجود أو العنوان لا يطابق؛ لم يُغيَّر شيء")
    st = items[0]["status"]
    new = {k: st[k] for k in ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids") if k in st}
    # يوتيوب لا يقبل publishAt لفيديو سبق نشره؛ عندها نستخدم privacy مباشرة (private الآن، public يوم النشر)
    new["privacyStatus"] = req.get("privacy", "private")
    if req.get("publishAt"):
        new["publishAt"] = req["publishAt"]
    body = json.dumps({"id": req["id"], "status": new}).encode()
    with http(f"{API}/videos?part=status", body, {**auth, "Content-Type": "application/json"}, "PUT") as r:
        out = json.load(r)["status"]
    msg = f"✓ {req['title']} ({req['id']}): الحالة الآن {out.get('privacyStatus')}" + (f"، يُنشر تلقائياً في {out['publishAt']}" if out.get('publishAt') else "")
    print(msg)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(msg, encoding="utf-8")


if __name__ == "__main__":
    main()
