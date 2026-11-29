"""حذف فيديوهات محددة من قناة يوتيوب نهائياً، بطلب صريح من صاحب القناة.

    python .github/scripts/youtube_delete.py publish/delete/<request>.json

الملف يحوي قائمة videos: [{"id": "...", "title": "..."}]. لا يُحذف فيديو إلا إذا
كان في القناة نفسها وعنوانه الحالي يطابق العنوان المكتوب تماماً (حماية من حذف خاطئ).
"""
import json, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from youtube_publish import http, token  # noqa: E402

API = "https://www.googleapis.com/youtube/v3"


def main():
    req = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if req.get("confirmed_by_owner") is not True:
        sys.exit("الطلب غير مؤكَّد (confirmed_by_owner = true)")
    tok = token(); auth = {"Authorization": f"Bearer {tok}"}
    with http(f"{API}/channels?part=id&mine=true", headers=auth) as r:
        mine = json.load(r)["items"][0]["id"]
    ids = ",".join(v["id"] for v in req["videos"])
    with http(f"{API}/videos?part=snippet&id={urllib.parse.quote(ids)}", headers=auth) as r:
        found = {i["id"]: i["snippet"] for i in json.load(r).get("items", [])}
    lines = ["## حذف فيديوهات من القناة", ""]
    for v in req["videos"]:
        s = found.get(v["id"])
        if not s:
            lines.append(f"- {v['title']} ({v['id']}): غير موجود (محذوف سابقاً)"); continue
        if s["channelId"] != mine or s["title"] != v["title"]:
            lines.append(f"- {v['id']}: لم يُحذف — العنوان/القناة لا يطابق ({s['title']})"); continue
        try:
            urllib.request.urlopen(urllib.request.Request(f"{API}/videos?id={urllib.parse.quote(v['id'])}", headers=auth, method="DELETE"), timeout=60).close()
            lines.append(f"- {v['title']} ({v['id']}): حُذف نهائياً ✅")
        except urllib.error.HTTPError as e:
            lines.append(f"- {v['title']} ({v['id']}): رد يوتيوب {e.code} — {e.read().decode('utf-8', 'replace')[:160]}")
    # تحقق نهائي: ما الذي بقي من هذه الفيديوهات؟
    with http(f"{API}/videos?part=snippet,status&id={urllib.parse.quote(ids)}", headers=auth) as r:
        left = json.load(r).get("items", [])
    lines += ["", f"المتبقي بعد الحذف: {len(left)}"] + [f"- {i['id']} {i['snippet']['title']} ({i['status'].get('uploadStatus')})" for i in left]
    print("\n".join(lines))
    import os
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        Path(os.environ["GITHUB_STEP_SUMMARY"]).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
