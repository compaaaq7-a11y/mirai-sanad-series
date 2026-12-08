"""بيانات فيديوهات يوتيوب العامة (قراءة فقط) عبر googleapis.com — بديل آمن لـ yt-dlp.

    python .github/scripts/youtube_video_info.py out.json "URL أو ID" ["..."]
يحتاج: YT_CLIENT_ID و YT_CLIENT_SECRET و YT_REFRESH_TOKEN (أسرار GitHub).
يعيد لكل فيديو: العنوان، القناة ومشتركيها، الوصف، الوسوم، المدة، المشاهدات، الإعجابات، التعليقات،
اللغة، «مخصص للأطفال»، وجود ترجمة، والصورة المصغّرة، ونسبة المشاهدات إلى المشتركين (مقياس الرواج).
نص الفيديو غير متاح رسمياً لفيديوهات الآخرين، فلا يُجلب.
"""

import json
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from youtube_publish import http, token  # noqa: E402

API = "https://www.googleapis.com/youtube/v3"
ID_RE = re.compile(r"(?:v=|youtu\.be/|/shorts/|/embed/|/v/|^)([A-Za-z0-9_-]{11})(?:$|[?&/#])")


def video_id(s: str):
    m = ID_RE.search(s.strip())
    return m.group(1) if m else None


def secs(iso: str) -> int:
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def main():
    ids = [i for i in (video_id(a) for a in sys.argv[2:]) if i][:50]
    bad = [a for a in sys.argv[2:] if not video_id(a)]
    if not ids:
        print(json.dumps({"videos": [], "invalid": bad}, ensure_ascii=False))
        return
    auth = {"Authorization": f"Bearer {token()}"}
    q = urllib.parse.urlencode({"part": "snippet,statistics,contentDetails,status", "id": ",".join(ids)})
    with http(f"{API}/videos?{q}", headers=auth) as r:
        items = json.load(r).get("items", [])
    chans = sorted({v["snippet"]["channelId"] for v in items})
    subs = {}
    if chans:
        q = urllib.parse.urlencode({"part": "statistics", "id": ",".join(chans)})
        with http(f"{API}/channels?{q}", headers=auth) as r:
            for c in json.load(r).get("items", []):
                subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
    out = []
    for v in items:
        sn, st, cd = v["snippet"], v.get("statistics", {}), v["contentDetails"]
        views, sc = int(st.get("viewCount", 0)), subs.get(sn["channelId"], 0)
        th = sn.get("thumbnails", {})
        out.append({
            "video_id": v["id"],
            "metadata": {
                "title": sn["title"], "channel": sn["channelTitle"], "channel_id": sn["channelId"],
                "channel_subscribers": sc, "description": sn.get("description", ""),
                "tags": sn.get("tags", []), "published": sn["publishedAt"],
                "duration_seconds": secs(cd.get("duration")), "view_count": views,
                "like_count": int(st.get("likeCount", 0)),
                "comment_count": int(st["commentCount"]) if "commentCount" in st else None,
                "language": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage"),
                "made_for_kids": v.get("status", {}).get("madeForKids"),
                "has_captions": cd.get("caption") == "true",
                "thumbnail": (th.get("maxres") or th.get("high") or th.get("default") or {}).get("url"),
                "views_per_sub": round(views / sc, 1) if sc else None,
            },
            "transcript": None,
            "errors": ["transcript: not available via official API for others' videos"],
        })
    found = {o["video_id"] for o in out}
    res = {"videos": out, "missing": [i for i in ids if i not in found], "invalid": bad}
    Path(sys.argv[1]).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
