"""قراءة فقط: يفحص صلاحيات مفتاح يوتيوب الحالي، ثم يجرّب واجهة YouTube Analytics.
لا يطبع أي مفتاح أو رمز؛ يطبع أسماء الصلاحيات ونتائج التقارير أو سبب الرفض فقط."""
import json, os, sys, urllib.request, urllib.parse, urllib.error, datetime


def http(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    return urllib.request.urlopen(req, timeout=60)


def main(out):
    env = {k: os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")}
    body = urllib.parse.urlencode({"client_id": env["YT_CLIENT_ID"], "client_secret": env["YT_CLIENT_SECRET"],
                                   "refresh_token": env["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    with http("https://oauth2.googleapis.com/token", body.encode()) as r:
        tok = json.load(r)
    at = tok["access_token"]
    res = {"granted_scopes": sorted(tok.get("scope", "").split())}
    end = datetime.date.today()
    start = end - datetime.timedelta(days=28)
    base = "https://youtubeanalytics.googleapis.com/v2/reports?"
    q = {
        "traffic_sources": dict(metrics="views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views"),
        "top_videos": dict(metrics="views,averageViewDuration,averageViewPercentage", dimensions="video", sort="-views", maxResults="20"),
        "overall": dict(metrics="views,estimatedMinutesWatched,averageViewDuration,subscribersGained"),
    }
    for name, p in q.items():
        p.update(ids="channel==MINE", startDate=str(start), endDate=str(end))
        try:
            with http(base + urllib.parse.urlencode(p), headers={"Authorization": "Bearer " + at}) as r:
                d = json.load(r)
            res[name] = {"columns": [c["name"] for c in d.get("columnHeaders", [])], "rows": d.get("rows", [])}
        except urllib.error.HTTPError as e:
            try:
                err = json.load(e).get("error", {})
                res[name] = {"http": e.code, "status": err.get("status"), "message": err.get("message", "")[:300],
                             "reason": [x.get("reason") for x in err.get("errors", [])]}
            except Exception:
                res[name] = {"http": e.code}
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "youtube-analytics.json")
