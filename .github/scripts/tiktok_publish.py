"""نشر فيديو على تيك توك مباشرة (Content Posting API — Direct Post، مجاني).

    python .github/scripts/tiktok_publish.py publish/social/x.json

يحتاج أسرار المستودع: TIKTOK_CLIENT_KEY و TIKTOK_CLIENT_SECRET و TIKTOK_REFRESH_TOKEN (من tiktok-auth.yml).
ملاحظة تيك توك: قبل أن يراجع تيك توك التطبيق ويوافق عليه، يُنشر الفيديو «خاصاً» (SELF_ONLY) فقط —
فيظهر في حسابك وتجعله عاماً بلمسة. بعد الموافقة يُنشر عاماً مباشرة. يتصل فقط بـ open.tiktokapis.com.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from social_common import http, mask, set_secret, summary  # noqa: E402

API = "https://open.tiktokapis.com/v2"


def access_token():
    k = {n: os.environ.get(n, "").strip() for n in ("TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET", "TIKTOK_REFRESH_TOKEN")}
    if not all(k.values()):
        sys.exit("ينقص سرّ تيك توك (TIKTOK_CLIENT_KEY/SECRET/REFRESH_TOKEN) — انظر docs/social/README.md.")
    for v in k.values(): mask(v)
    r = http(f"{API}/oauth/token/", form={"client_key": k["TIKTOK_CLIENT_KEY"], "client_secret": k["TIKTOK_CLIENT_SECRET"],
                                          "grant_type": "refresh_token", "refresh_token": k["TIKTOK_REFRESH_TOKEN"]}, who="تيك توك")
    if "access_token" not in r:
        sys.exit(f"فشل تجديد دخول تيك توك: {r.get('error_description') or r}")
    mask(r["access_token"]); mask(r.get("refresh_token"))
    if r.get("refresh_token") and r["refresh_token"] != k["TIKTOK_REFRESH_TOKEN"]:
        set_secret("TIKTOK_REFRESH_TOKEN", r["refresh_token"])
    return r["access_token"]


def main(meta_path):
    meta = json.load(open(meta_path, encoding="utf-8"))
    if meta.get("deeni") is not True:   # الحساب @p.spo للمحتوى الديني فقط، لا لسند وميراي
        sys.exit("رُفض: حسابا @p.spo للمحتوى الديني فقط — أضف \"deeni\": true لعمل من docs/deeni.")
    tt = meta.get("tiktok")
    if not tt:
        return print("لا يوجد قسم tiktok — تخطٍّ.")
    auth = {"Authorization": f"Bearer {access_token()}"}
    data = open(meta["video"], "rb").read(); size = len(data)
    src = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": size, "total_chunk_count": 1}
    draft = tt.get("mode", "draft") == "draft"
    if draft:   # مسودة في صندوق تيك توك: يصل إشعار فيضغط صاحب الحساب «نشر» بنفسه (يعمل قبل مراجعة التطبيق، والحساب يبقى عاماً)
        init = http(f"{API}/post/publish/inbox/video/init/", headers=auth, who="تيك توك", js={"source_info": src})["data"]
    else:       # نشر مباشر (بعد موافقة تيك توك على التطبيق)
        info = http(f"{API}/post/publish/creator_info/query/", js={}, headers=auth, who="تيك توك")["data"]
        opts = info.get("privacy_level_options", ["SELF_ONLY"])
        want = tt.get("privacy", "PUBLIC_TO_EVERYONE")
        privacy = want if want in opts else ("SELF_ONLY" if "SELF_ONLY" in opts else opts[0])
        print(f"خيارات الخصوصية المسموحة: {opts} — المطلوب {want} — المستعمل {privacy}")
        init = http(f"{API}/post/publish/video/init/", headers=auth, who="تيك توك", js={
            "post_info": {"title": tt["caption"][:2200], "privacy_level": privacy, "disable_duet": False, "disable_comment": False,
                          "disable_stitch": False, "is_aigc": bool(tt.get("is_aigc", True)), "brand_content_toggle": False, "brand_organic_toggle": False},
            "source_info": src})["data"]
    http(init["upload_url"], data=data, method="PUT", raw=True, who="تيك توك",
         headers={"Content-Type": "video/mp4", "Content-Length": str(size), "Content-Range": f"bytes 0-{size - 1}/{size}"})
    st = {}
    for _ in range(60):
        st = http(f"{API}/post/publish/status/fetch/", js={"publish_id": init["publish_id"]}, headers=auth, who="تيك توك")["data"]
        if st.get("status") in ("PUBLISH_COMPLETE", "SEND_TO_USER_INBOX"):
            break
        if st.get("status") == "FAILED":
            sys.exit(f"فشل الرفع إلى تيك توك: {st.get('fail_reason')}")
        time.sleep(10)
    if draft:
        summary(f"✅ تيك توك: وصل المقطع إلى صندوق حسابك ({st.get('status')}). افتح تطبيق تيك توك ← الإشعارات، والصق الوصف من publish/social ثم اضغط «نشر».\nالوصف:\n{tt['caption']}")
    else:
        note = "" if privacy == want else f" — نُشر «{privacy}» لأن التطبيق لم يُراجَع بعد: افتحه في تيك توك واجعله عاماً"
        summary(f"✅ تيك توك ({info.get('creator_username', '')}): publish_id {init['publish_id']}{note}")

if __name__ == "__main__":
    main(sys.argv[1])
