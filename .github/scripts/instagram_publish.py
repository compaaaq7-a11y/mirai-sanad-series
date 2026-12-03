"""نشر ريل على إنستغرام مباشرة (Instagram API with Instagram Login — مجاني، حساب احترافي، بلا صفحة فيسبوك).

    python .github/scripts/instagram_publish.py publish/social/x.json

يحتاج أسرار المستودع: IG_USER_ID و IG_ACCESS_TOKEN (صالح 60 يوماً؛ يُجدَّد تلقائياً بعد كل نشر إن وُجد GH_SECRETS_PAT).
الفيديو يُقرأ من رابط raw العام لهذا المستودع عند الـ commit الحالي. يتصل فقط بـ graph.instagram.com.
"""
import json
import os
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(__file__))
from social_common import http, mask, set_secret, summary  # noqa: E402

API = "https://graph.instagram.com/v21.0"


def main(meta_path):
    meta = json.load(open(meta_path, encoding="utf-8"))
    if meta.get("deeni") is not True:   # الحساب @p.spo للمحتوى الديني فقط، لا لسند وميراي
        sys.exit("رُفض: حسابا @p.spo للمحتوى الديني فقط — أضف \"deeni\": true لعمل من docs/deeni.")
    ig = meta.get("instagram")
    if not ig:
        return print("لا يوجد قسم instagram — تخطٍّ.")
    uid, tok = os.environ.get("IG_USER_ID", "").strip(), os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not uid or not tok:
        sys.exit("ينقص IG_USER_ID أو IG_ACCESS_TOKEN في أسرار المستودع (انظر docs/social/README.md).")
    mask(tok)
    repo, sha = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"]
    video_url = f"https://raw.githubusercontent.com/{repo}/{sha}/{urllib.parse.quote(meta['video'])}"
    c = http(f"{API}/{uid}/media", form={"media_type": "REELS", "video_url": video_url, "caption": ig["caption"][:2200],
                                          "share_to_feed": "true", "access_token": tok}, who="إنستغرام")
    cid = c["id"]
    for _ in range(60):   # المعالجة تأخذ عادة 30–120 ثانية
        st = http(f"{API}/{cid}?fields=status_code,status&access_token={tok}", who="إنستغرام")
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"فشلت معالجة الفيديو في إنستغرام: {st}")
        time.sleep(10)
    else:
        sys.exit("انتهت مهلة معالجة الفيديو في إنستغرام.")
    pub = http(f"{API}/{uid}/media_publish", form={"creation_id": cid, "access_token": tok}, who="إنستغرام")
    link = http(f"{API}/{pub['id']}?fields=permalink&access_token={tok}", who="إنستغرام").get("permalink", pub["id"])
    summary(f"✅ إنستغرام: {link}")
    try:   # تجديد التوكن (يمدّده 60 يوماً) وحفظه
        new = http(f"https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token={tok}", who="إنستغرام").get("access_token")
        if new and new != tok:
            mask(new); set_secret("IG_ACCESS_TOKEN", new)
    except SystemExit as e:
        print(f"تنبيه: لم يُجدَّد التوكن: {e}")


if __name__ == "__main__":
    main(sys.argv[1])
