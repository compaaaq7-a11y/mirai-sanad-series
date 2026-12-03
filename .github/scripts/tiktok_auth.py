"""ربط حساب تيك توك مرة واحدة: يحوّل «رمز الموافقة» (code) إلى refresh token ويحفظه سرّاً في المستودع.

يُشغَّل من tiktok-auth.yml بإدخال الرمز الذي تظهره صفحة site/tiktok-callback.html. لا يطبع أي سرّ.
"""
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(__file__))
from social_common import http, mask, set_secret  # noqa: E402

code = urllib.parse.unquote(os.environ["CODE"].strip()); mask(code)
key, sec = os.environ["TIKTOK_CLIENT_KEY"].strip(), os.environ["TIKTOK_CLIENT_SECRET"].strip(); mask(sec)
r = http("https://open.tiktokapis.com/v2/oauth/token/", who="تيك توك", form={
    "client_key": key, "client_secret": sec, "code": code, "grant_type": "authorization_code",
    "redirect_uri": os.environ["REDIRECT_URI"]})
if "refresh_token" not in r:
    sys.exit(f"فشل الربط: {r.get('error_description') or r.get('error') or r}")
mask(r["refresh_token"]); mask(r.get("access_token"))
if not set_secret("TIKTOK_REFRESH_TOKEN", r["refresh_token"]):
    sys.exit("لم يُحفظ السرّ: أضف GH_SECRETS_PAT أولاً (docs/social/README.md).")
print(f"✅ رُبط حساب تيك توك (صلاحيات: {r.get('scope')}).")
