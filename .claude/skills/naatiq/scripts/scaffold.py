"""إنشاء character.json لشخصية جديدة من مجلد صور بتسمية ثابتة، ثم لوحة معاينة لضبط نقاط التعليق بالعين.

التسمية (PNG شفافة، كلها من لوحة رسم واحدة بنفس المقياس):
  body/<إيماءة>/<أي اسم>.png      مثل body/standing/1.png  body/explain/1.png
  head/<زاوية>.png                L / M / R
  eyes/<شعور>_<نظرة>.png          happy_M.png  sad_L.png
  eyes/<شعور>_blink_<1..3>.png    happy_blink_1.png
  mouth/<شكل>_<شعور>.png          A_happy.png ... H_happy.png X_happy.png (أقلّها A B C X)
  mouth/<شكل>_<شعور>_2.png        بديل ثانٍ اختياري للشكل نفسه (C_happy_2.png) يتناوب معه تلقائياً

    python scaffold.py new  مجلد_الشخصية  [--id sanad2d]
    python scaffold.py sheet مجلد_الشخصية/character.json  out.png     # كل الأفواه والعيون على الرأس
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def new(folder, cid=None):
    d = Path(folder)
    body, head, eyes, mouth = {}, {}, {}, {}
    for png in sorted((d / "body").glob("*/*.png")):
        w, h = Image.open(png).size
        body[f"{png.parent.name}/{png.stem}"] = {"file": str(png.relative_to(d)), "tags": {"gesture": png.parent.name},
                                                 "anchors": {"head": [w // 2, int(h * 0.02)]}}
    for png in sorted((d / "head").glob("*.png")):
        w, h = Image.open(png).size
        head[png.stem] = {"file": str(png.relative_to(d)), "pivot": [w // 2, int(h * 0.95)], "tags": {"angle": png.stem},
                          "anchors": {"eyes": [w // 2, int(h * 0.45)], "mouth": [w // 2, int(h * 0.72)]}}
    for png in sorted((d / "eyes").glob("*.png")):
        w, h = Image.open(png).size
        m = re.match(r"(.+)_blink_(\d)$", png.stem)
        if m:
            tags = {"emotion": m.group(1), "blink": int(m.group(2))}
        else:
            emo, _, gz = png.stem.rpartition("_")
            tags = {"emotion": emo, "gaze": gz}
        eyes[png.stem] = {"file": str(png.relative_to(d)), "pivot": [w // 2, h // 2], "tags": tags}
    for png in sorted((d / "mouth").glob("*.png")):
        w, h = Image.open(png).size
        vis, _, emo = png.stem.partition("_")
        emo = re.sub(r"_\d+$", "", emo)               # C_happy_2.png = بديل ثانٍ لشكل C
        mouth[png.stem] = {"file": str(png.relative_to(d)), "pivot": [w // 2, h // 2], "tags": {"viseme": vis.upper(), "emotion": emo or "happy"}}
    rig = {"schema": "naatiq-rig/1", "id": cid or d.name, "root": "body", "z_order": ["body", "head", "eyes", "mouth"],
           "stage": {"flip": False, "at": [585, 0]},
           "parts": {"body": {"assets": body},
                     "head": {"parent": "body", "attach": "head", "assets": head},
                     "eyes": {"parent": "head", "attach": "eyes", "assets": eyes},
                     "mouth": {"parent": "head", "attach": "mouth", "assets": mouth}},
           "defaults": {"body": next((k for k in body if k.startswith("standing")), next(iter(body), None)), "head": "M",
                        "emotion": "happy", "gaze": "M", "mouth_emotion": "happy"},
           "emotion_sets": {"happy": ["happy", "excited", "content"], "sad": ["sad", "worried", "angry", "shock"]},
           "blink": {"every_frames": 80, "jitter": 20}}
    out = d / "character.json"
    json.dump(rig, open(out, "w"), ensure_ascii=False, indent=1)
    print(f"{out}: جسم {len(body)} رأس {len(head)} عيون {len(eyes)} أفواه {len(mouth)} — اضبط نقاط التعليق ثم راجع لوحة المعاينة")


def sheet(rig_path, out):
    sys.path.insert(0, str(Path(__file__).parent))
    from rig import Rig
    rig = Rig(rig_path)
    d = rig.data.get("defaults", {})
    base = {"body": d.get("body") or next(iter(rig.parts["body"]["assets"])), "head": d.get("head", "M"),
            "eyes": rig.find("eyes", emotion=d.get("emotion", "happy"), gaze="M"), "mouth": rig.find("mouth", viseme="X")}
    tiles = []
    for mid in rig.parts["mouth"]["assets"]:
        tiles.append(("فم " + mid, {**base, "mouth": mid}))
    for eid in rig.parts["eyes"]["assets"]:
        tiles.append(("عين " + eid, {**base, "eyes": eid}))
    for bid in rig.parts["body"]["assets"]:
        tiles.append(("جسم " + bid, {**base, "body": bid}))
    for hid in rig.parts["head"]["assets"]:
        tiles.append(("رأس " + hid, {**base, "head": hid}))
    tw, th = 240, 330
    cols = 8
    rows = (len(tiles) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * tw, rows * th), "white")
    dr = ImageDraw.Draw(canvas)
    for i, (label, st) in enumerate(tiles):
        im = rig.compose(st)
        im.thumbnail((tw - 10, th - 30))
        x, y = (i % cols) * tw, (i // cols) * th
        canvas.paste(im, (x + 5, y + 5), im)
        dr.text((x + 5, y + th - 22), label[-28:], fill="black")
    canvas.save(out)
    print(f"لوحة {len(tiles)} حالة ← {out}")


if __name__ == "__main__":
    if sys.argv[1] == "new":
        new(sys.argv[2], sys.argv[sys.argv.index("--id") + 1] if "--id" in sys.argv else None)
    else:
        sheet(sys.argv[2], sys.argv[3])
