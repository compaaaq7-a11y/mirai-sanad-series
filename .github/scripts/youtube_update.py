"""تعديل وصف فيديو منشور في القناة (بطلب صاحب القناة). لا يمسّ العنوان ولا الإعدادات.

    python .github/scripts/youtube_update.py publish/update/<x>.json
الملف: {"confirmed_by_owner": true, "id": "...", "title": "<العنوان الحالي حرفياً>", "description": "..."}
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
    with http(f"{API}/videos?part=snippet&id={urllib.parse.quote(req['id'])}", headers=auth) as r:
        items = json.load(r).get("items", [])
    if not items or items[0]["snippet"]["title"] != req["title"]:
        sys.exit("الفيديو غير موجود أو العنوان لا يطابق؛ لم يُغيَّر شيء")
    sn = items[0]["snippet"]
    new = {k: sn[k] for k in ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in sn}
    new["description"] = req["description"]
    body = json.dumps({"id": req["id"], "snippet": new}, ensure_ascii=False).encode()
    with http(f"{API}/videos?part=snippet", body, {**auth, "Content-Type": "application/json; charset=UTF-8"}, "PUT") as r:
        out = json.load(r)["snippet"]
    msg = f"✓ عُدّل وصف: {out['title']} (https://youtu.be/{req['id']})"
    print(msg)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text(msg, encoding="utf-8")


if __name__ == "__main__":
    main()
