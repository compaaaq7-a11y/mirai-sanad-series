"""تحويل شخصيات synctoon (metadata.json + مجلدات PNG) إلى هيكل ناطق (character.json) بنفس المواضع والأحجام حرفياً،
وخلفياتها إلى backgrounds.json. لا تُنسخ الصور: تشير المسارات إلى مجلد synctoon نفسه.

    python migrate_synctoon.py tools/synctoon/core/images  tools/synctoon/naatiq
"""
import json
import os
import re
import sys
from pathlib import Path

ALIAS = {"m_b_close": "A", "d_j_ch": "B", "th": "B", "a_e": "C", "o_big": "D", "oh": "E", "o_small": "F", "f": "G", "l": "H", "trans": "X"}


def rel(p, base):
    return os.path.relpath(p, base).replace(os.sep, "/")


def migrate(images, out):
    images, out = Path(images).resolve(), Path(out).resolve()
    meta = json.load(open(images / "metadata" / "metadata.json"))
    out.mkdir(parents=True, exist_ok=True)
    for cid, m in meta.items():
        cdir = images / "characters" / cid
        if not cdir.is_dir():
            continue
        odir = out / cid
        odir.mkdir(exist_ok=True)
        body = {}
        for g in sorted(p for p in (cdir / "body").iterdir() if p.is_dir()):
            for png in sorted(g.glob("*.png")):
                md = m["body"].get(png.stem)
                if not md:
                    continue
                body[f"{g.name}/{png.stem}"] = {"file": rel(png, odir), "tags": {"gesture": g.name},
                                                "anchors": {"head": {"at": md["position"], "box": md["size"]}}}
        head = {}
        for d in sorted(p for p in (cdir / "head").iterdir() if p.is_dir()):
            pngs = sorted(d.glob("*.png"))
            if pngs:
                head[d.name] = {"file": rel(pngs[0], odir), "tags": {"angle": d.name}, "anchors": {"eyes": [0, 0], "mouth": [0, 0]}}
        eyes = {}
        for d in sorted(p for p in (cdir / "eyes").iterdir() if p.is_dir()):
            md = m["eyes"].get(d.name)
            if not md:
                continue
            emo, inten = re.match(r"(.+?)(?:_(\d))?$", d.name).groups()
            geo = {"box": md["size"], "pivot": [-md["position"][0], -md["position"][1]]}
            for png in sorted(d.glob("*.png")):
                gz = png.stem[-1]
                eyes[png.stem] = {"file": rel(png, odir), **geo, "tags": {"emotion": emo, "intensity": int(inten or 1), "gaze": gz, "set": d.name}}
            bl = d / f"{d.name}_blink"
            for k, png in enumerate(sorted(bl.glob("0*.png")), 1):
                eyes[f"{d.name}_blink_{k}"] = {"file": rel(png, odir), **geo, "tags": {"emotion": emo, "intensity": int(inten or 1), "blink": k, "set": d.name}}
        mouth = {}
        for d in sorted(p for p in (cdir / "mouth").iterdir() if p.is_dir()):
            for png in sorted(d.glob("*.png")):
                md = m["mouth"].get(png.stem)
                shape, e = png.stem.rsplit("_", 1)
                if not md or shape not in ALIAS:
                    continue
                mouth[png.stem] = {"file": rel(png, odir), "box": md["size"], "pivot": [-md["position"][0], -md["position"][1]],
                                   "tags": {"viseme": ALIAS[shape], "emotion": {"h": "happy", "s": "sad"}.get(e, d.name)}}
        rig = {
            "schema": "naatiq-rig/1", "id": cid, "source": "synctoon (GPL-3.0)", "compose": "synctoon",
            "root": "body", "z_order": ["body", "head", "eyes", "mouth"],
            "stage": {"flip": True, "box": [750, 1080], "at": [585, 0]},
            "parts": {
                "body": {"assets": body},
                "head": {"parent": "body", "attach": "head", "assets": head},
                "eyes": {"parent": "head", "attach": "eyes", "assets": eyes},
                "mouth": {"parent": "head", "attach": "mouth", "flip": True, "assets": mouth},
            },
            "defaults": {"body": "standing/body33" if "standing/body33" in body else next(iter(body)), "head": "M",
                         "emotion": "happy", "gaze": "M", "mouth_emotion": "happy"},
            "emotion_sets": {"happy": ["happy", "content", "sarcasm", "crazy", "evil_laugh", "lust", "silly", "excited", "idea"],
                             "sad": ["sad", "angry", "bore", "glare", "worried", "shock", "spoked", "confused", "cry"]},
            "blink": {"every_frames": 80, "jitter": 20},
        }
        json.dump(rig, open(odir / "character.json", "w"), ensure_ascii=False, indent=1)
        bgs = {}
        for d in sorted(p for p in (cdir / "background").iterdir() if p.is_dir()):
            pngs = sorted(d.glob("*.png"))
            md = m["background"].get(d.name)
            if pngs and md:
                bgs[d.name] = {"file": rel(pngs[0], out), "stage": {"at": md["position"], "box": md["size"]}, "zoom_point": md.get("zoom_point", [700, 400])}
        if cid == "character_1":
            json.dump(bgs, open(out / "backgrounds.json", "w"), ensure_ascii=False, indent=1)
        print(f"{cid}: جسم {len(body)} رأس {len(head)} عيون {len(eyes)} أفواه {len(mouth)} خلفيات {len(bgs)}")


if __name__ == "__main__":
    migrate(sys.argv[1], sys.argv[2])
