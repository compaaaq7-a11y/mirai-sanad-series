"""أدوات مشتركة لنشر إنستغرام وتيك توك: طلبات HTTP بلا مكتبات خارجية، وإخفاء الأسرار، وتحديث سرّ في GitHub."""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request


def mask(v):
    if v:
        print(f"::add-mask::{v}")


def http(url, data=None, headers=None, method=None, form=None, js=None, raw=False, who="الخادم"):
    headers = dict(headers or {})
    if form is not None:
        data = urllib.parse.urlencode(form).encode(); headers["Content-Type"] = "application/x-www-form-urlencoded"
    if js is not None:
        data = json.dumps(js).encode(); headers["Content-Type"] = "application/json; charset=UTF-8"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body = r.read()
            return body if raw else json.loads(body or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"خطأ من {who} ({e.code}): {e.read().decode('utf-8', 'replace')[:600]}")


def set_secret(name, value):
    """يحفظ قيمة جديدة في أسرار المستودع (يحتاج GH_SECRETS_PAT بصلاحية Secrets: write). لا يطبع القيمة."""
    pat, repo = os.environ.get("GH_SECRETS_PAT", "").strip(), os.environ.get("GITHUB_REPOSITORY", "")
    if not pat or not repo:
        print(f"تنبيه: لم يُحدَّث {name} (لا يوجد GH_SECRETS_PAT)."); return False
    r = subprocess.run(["gh", "secret", "set", name, "--repo", repo], input=value, text=True,
                       env={**os.environ, "GH_TOKEN": pat}, capture_output=True)
    print(f"تحديث السرّ {name}: {'تمّ' if r.returncode == 0 else 'فشل — ' + r.stderr[:200]}")
    return r.returncode == 0


def summary(line):
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        open(p, "a", encoding="utf-8").write(line + "\n")
    print(line)
