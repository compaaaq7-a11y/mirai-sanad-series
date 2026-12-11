"""ناطق: كرتون ثنائي الأبعاد يتكلّم/يغنّي بمزامنة الشفاه — محلي ومجاني.

    # كل شيء بخطوة: صوت (+ نص اختياري) ← توقيت ← خط زمني ← فيديو بالصوت
    python naatiq.py make --audio song.mp3 --script lyrics.txt --cast شخصية.json [--cast أخرى.json] \
        --backgrounds bgs.json --background kitchen --out build/scene1

    python naatiq.py align  --audio a.mp3 [--script s.txt] --out words.json
    python naatiq.py plan   --words words.json --cast c.json --audio a.mp3 --out timeline.json
    python naatiq.py render --timeline timeline.json --out video.mp4 [--still 120,240 --frames-dir d]
    python naatiq.py check  --timeline timeline.json
    python naatiq.py migrate-synctoon tools/synctoon/core/images tools/synctoon/naatiq
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import align as A  # noqa: E402
import plan as P  # noqa: E402
import rig as R  # noqa: E402


def audio_duration(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip())


def parse_cast(items, out_dir, n_words):
    cast = []
    n = len(items)
    for i, it in enumerate(items):
        spec = {}
        path = it
        if "::" in it:                                    # مسار::speaks=0-10,25-40::at=100,0::flip=0
            path, *opts = it.split("::")
            for o in opts:
                k, v = o.split("=", 1)
                if k == "speaks":
                    idx = []
                    for part in v.split(","):
                        a, _, b = part.partition("-")
                        idx += list(range(int(a), int(b or a) + 1))
                    spec["speaks"] = idx
                elif k == "at":
                    spec.setdefault("stage", {})["at"] = [int(x) for x in v.split(",")]
                elif k == "flip":
                    spec.setdefault("stage", {})["flip"] = v not in ("0", "false")
        if n > 1 and "stage" not in spec:                 # توزيع تلقائي مع مسافة ظاهرة بين الشخصيات
            spec["stage"] = {"at": [int(60 + i * (1920 - 120) / n), 0], "flip": i == 0}
        spec["character"] = os.path.relpath(os.path.abspath(path), out_dir)
        cast.append(spec)
    return cast


def cmd_align(a):
    text = open(a.script, encoding="utf-8").read() if a.script else None
    dur = audio_duration(a.audio)
    res = A.align(a.audio, text, a.language, a.model, dur, a.no_asr)
    A.save(res, a.out)
    print(f"{len(res['words'])} كلمة ← {a.out} ({res['source']})")
    return res


def cmd_plan(a, words=None):
    out_dir = os.path.dirname(os.path.abspath(a.out)) or "."
    os.makedirs(out_dir, exist_ok=True)
    words = words or json.load(open(a.words, encoding="utf-8"))["words"]
    dur = audio_duration(a.audio) if a.audio else max(w["end"] for w in words) + 1.0
    frames = int(round(dur * a.fps))
    cast = parse_cast(a.cast, out_dir, len(words))
    cwd = os.getcwd()
    os.chdir(out_dir)
    try:
        tl = P.build(words, cast, a.fps, frames, a.seed, a.background, a.llm, tuple(int(x) for x in a.size.split("x")),
                     os.path.relpath(os.path.abspath(os.path.join(cwd, a.audio)), out_dir) if a.audio else None,
                     os.path.relpath(os.path.abspath(os.path.join(cwd, a.backgrounds)), out_dir) if a.backgrounds else None)
    finally:
        os.chdir(cwd)
    if a.zoom:
        for spec in a.zoom:                               # من-إلى:تكبير مثل 5.0-8.0:1.6
            span, z = spec.split(":")
            s, e = (float(x) for x in span.split("-"))
            tl["scene"].setdefault("camera", []).append({"from": int(s * a.fps), "to": int(e * a.fps), "zoom": float(z), "ramp": 12})
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(tl, f, ensure_ascii=False, indent=1)
    print(f"خط زمني: {frames} إطار، {len(tl['tracks'])} شخصية ← {a.out}")


def cmd_render(a):
    size = tuple(int(x) for x in a.size.split("x")) if a.size else None
    if a.still:
        tl = R.load_json(a.timeline)
        os.makedirs(a.frames_dir, exist_ok=True)
        for t in a.still.split(","):
            f = int(float(t) * tl["fps"])
            R.render(a.timeline, None, size, a.frames_dir, f, f + 1)
        print("صور ثابتة ←", a.frames_dir)
        return
    R.render(a.timeline, a.out, size, a.frames_dir)
    print("فيديو ←", a.out)


def cmd_check(a):
    tl = R.load_json(a.timeline)
    base = os.path.dirname(os.path.abspath(a.timeline))
    rigs = [R.Rig(os.path.join(base, t["character"])) for t in tl["tracks"]]
    bgs = R.load_json(os.path.join(base, tl["backgrounds"])) if tl.get("backgrounds") else {}
    errs = R.validate(tl, rigs, bgs)
    print("\n".join(errs) or "لا أخطاء")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common_plan(p):
        p.add_argument("--cast", action="append", required=True)
        p.add_argument("--fps", type=int, default=24)
        p.add_argument("--seed", type=int, default=7)
        p.add_argument("--background")
        p.add_argument("--backgrounds")
        p.add_argument("--size", default="1920x1080")
        p.add_argument("--llm", action="store_true", help="وسوم لكل كلمة من Claude المحلي")
        p.add_argument("--zoom", action="append", help="ثانية-ثانية:تكبير")

    p = sub.add_parser("align")
    p.add_argument("--audio", required=True)
    p.add_argument("--script")
    p.add_argument("--language")
    p.add_argument("--model", default="medium")
    p.add_argument("--no-asr", action="store_true")
    p.add_argument("--out", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--words", required=True)
    p.add_argument("--audio")
    p.add_argument("--out", required=True)
    common_plan(p)
    p = sub.add_parser("render")
    p.add_argument("--timeline", required=True)
    p.add_argument("--out")
    p.add_argument("--size")
    p.add_argument("--still")
    p.add_argument("--frames-dir")
    p = sub.add_parser("check")
    p.add_argument("--timeline", required=True)
    p = sub.add_parser("make")
    p.add_argument("--audio", required=True)
    p.add_argument("--script")
    p.add_argument("--language")
    p.add_argument("--model", default="medium")
    p.add_argument("--no-asr", action="store_true")
    p.add_argument("--out", required=True, help="مجلد الإخراج")
    common_plan(p)
    p = sub.add_parser("migrate-synctoon")
    p.add_argument("images")
    p.add_argument("out")
    a = ap.parse_args()

    if a.cmd == "align":
        cmd_align(a)
    elif a.cmd == "plan":
        cmd_plan(a)
    elif a.cmd == "render":
        cmd_render(a)
    elif a.cmd == "check":
        cmd_check(a)
    elif a.cmd == "migrate-synctoon":
        import migrate_synctoon
        migrate_synctoon.migrate(a.images, a.out)
    elif a.cmd == "make":
        os.makedirs(a.out, exist_ok=True)
        wa = argparse.Namespace(**vars(a))
        wa.out = os.path.join(a.out, "words.json")
        res = cmd_align(wa)
        pa = argparse.Namespace(**vars(a))
        pa.out = os.path.join(a.out, "timeline.json")
        cmd_plan(pa, res["words"])
        ra = argparse.Namespace(timeline=pa.out, out=os.path.join(a.out, "video.mp4"), size=None, still=None, frames_dir=None)
        cmd_render(ra)


if __name__ == "__main__":
    main()
