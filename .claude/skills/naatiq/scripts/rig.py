"""هيكل الشخصية (character.json) والخط الزمني (timeline.json) والرسم إطاراً إطاراً بطبقات PNG.

الشخصية أجزاء متداخلة: الجسم ← الرأس ← العينان والفم. كل أصل (PNG) قد يحمل نقاط تعليق (anchors) لأبنائه.
مكان الابن = نقطة التعليق في صورة الأب − محور الابن (pivot)، بعد تحجيمه إلى صندوقه (box) إن وُجد.
أولوية الصندوق: صندوق نقطة التعليق ← صندوق أصل الابن ← صندوق جزء الابن ← حجمه الأصلي.
"""
import hashlib
import json
import os
import subprocess
from PIL import Image, ImageOps

MOUTH_FALLBACK = {"D": "C", "E": "F", "G": "B", "H": "B", "X": "A", "F": "C", "B": "C", "C": "B", "A": "X"}


def transform_piece(img, scale=1.0, rot=0.0, mirror=False, shift=(0, 0)):
    """يكبّر/يدير/يعكس الجزء المرئي من صورة الابن حول مركزه هو (لا حول زاوية اللوحة)،
    فيصلح للأفواه المقصوصة والأفواه المرسومة على لوحة الرأس كاملة. يعيد (الصورة، إزاحة الزاوية العليا)."""
    bb = img.getchannel("A").getbbox()
    if not bb:
        return img, (0, 0)
    piece = img.crop(bb)
    cx, cy = (bb[0] + bb[2]) / 2 + shift[0], (bb[1] + bb[3]) / 2 + shift[1]
    if mirror:
        piece = ImageOps.mirror(piece)
    sx, sy = (scale, scale) if isinstance(scale, (int, float)) else scale
    if (sx, sy) != (1, 1):
        piece = piece.resize((max(1, round(piece.width * sx)), max(1, round(piece.height * sy))), Image.LANCZOS)
    if rot:
        piece = piece.rotate(rot, resample=Image.BICUBIC, expand=True)
    return piece, (round(cx - piece.width / 2), round(cy - piece.height / 2))


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


class Rig:
    def __init__(self, path):
        self.path = os.path.abspath(path)
        self.dir = os.path.dirname(self.path)
        self.data = load_json(path)
        self.parts = self.data["parts"]
        self.root = self.data.get("root", "body")
        self.children = {}
        for name, p in self.parts.items():
            if p.get("parent"):
                self.children.setdefault(p["parent"], []).append(name)
        order = self.data.get("z_order", list(self.parts))
        for k in self.children:
            self.children[k].sort(key=lambda n: order.index(n) if n in order else 99)
        self._img = {}
        self._cache = {}
        self.legacy = self.data.get("compose") == "synctoon"
        self.resample = Image.BICUBIC if self.legacy else Image.LANCZOS

    # ------------------------------------------------ الأصول
    def asset(self, part, aid):
        return self.parts[part]["assets"][aid]

    def image(self, part, aid):
        key = (part, aid)
        if key not in self._img:
            a = self.asset(part, aid)
            self._img[key] = Image.open(os.path.join(self.dir, a["file"])).convert("RGBA")
        return self._img[key]

    def find(self, part, **tags):
        """أول أصل تطابق وسومه المطلوبة؛ يتنازل عن الوسوم من الآخر حتى يجد."""
        assets = self.parts[part]["assets"]
        keys = list(tags)
        while True:
            for aid, a in assets.items():
                t = a.get("tags", {})
                if all(str(t.get(k)) == str(tags[k]) for k in keys):
                    return aid
            if not keys:
                return next(iter(assets))
            keys.pop()

    def mouth_variants(self, viseme):
        """أكبر عدد بدائل لهذا الشكل في أي شعور (1 إن لم يكن له بديل)."""
        from collections import Counter
        c = Counter(a.get("tags", {}).get("emotion") for a in self.parts["mouth"]["assets"].values()
                    if a.get("tags", {}).get("viseme") == viseme)
        return max(c.values()) if c else 1

    def tag_values(self, part, tag):
        return sorted({str(a.get("tags", {}).get(tag)) for a in self.parts[part]["assets"].values() if tag in a.get("tags", {})})

    def mouth_id(self, value, emotion=None):
        assets = self.parts["mouth"]["assets"]
        if value in assets:
            return value
        if value.startswith("@"):
            return value[1:]
        v, _, var = value.partition(":")                 # "C:1" = البديل الثاني لشكل C إن وُجد (مأخوذ من pytoon)
        var = int(var or 0)
        seen = set()
        while v and v not in seen:
            seen.add(v)
            for want_emotion in ([emotion] if emotion else []) + [None]:
                hits = [aid for aid, a in assets.items() if a.get("tags", {}).get("viseme") == v
                        and (want_emotion is None or a.get("tags", {}).get("emotion") == want_emotion)]
                if hits:
                    return hits[var % len(hits)]
            v = MOUTH_FALLBACK.get(v)
        return next(iter(assets))

    # ------------------------------------------------ التركيب
    def descendants(self, part):
        out = []
        for c in self.children.get(part, []):
            out += [c] + self.descendants(c)
        return out

    def compose(self, state):
        return self._compose_part(self.root, state)

    def _compose_part(self, part, state):
        aid = state[part]
        key = (part, aid) + tuple((d, state.get(d)) for d in self.descendants(part))
        hit = self._cache.get(key)
        if hit is not None:
            return hit
        img = self.image(part, aid).copy()
        a = self.asset(part, aid)
        for child in self.children.get(part, []):
            if child not in state:
                continue
            cid = state[child]
            cimg = self._compose_part(child, state)
            cpart, casset = self.parts[child], self.asset(child, cid)
            anc = a.get("anchors", {}).get(cpart.get("attach", child))
            if anc is None:
                continue
            at, box = (anc["at"], anc.get("box")) if isinstance(anc, dict) else (anc, None)
            tf = {k: anc[k] for k in ("scale", "rot", "mirror", "shift") if isinstance(anc, dict) and k in anc}
            box = box or casset.get("box") or cpart.get("box")
            flip = casset.get("flip", cpart.get("flip", False))
            if flip and self.legacy:
                cimg = ImageOps.mirror(cimg)
            if box:
                cimg = cimg.resize((int(box[0]), int(box[1])), self.resample)
            if flip and not self.legacy:
                cimg = ImageOps.mirror(cimg)
            pv = casset.get("pivot", cpart.get("pivot", [0, 0]))
            pos = (int(at[0] - pv[0]), int(at[1] - pv[1]))
            if tf:                                       # ضبط الابن لهذه الوضعية بعينها (مأخوذ من pytoon)
                cimg, off = transform_piece(cimg, **tf)
                pos = (pos[0] + off[0], pos[1] + off[1])
            if self.legacy:                             # لصق synctoon نفسه (قناع ألفا) لمطابقة حرفية
                img.paste(cimg, pos, cimg)
            else:
                layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
                layer.paste(cimg, pos, cimg)
                img = Image.alpha_composite(img, layer)
        if len(self._cache) > 400:
            self._cache.clear()
        self._cache[key] = img
        return img


# ------------------------------------------------ الخط الزمني
def resolve_track(track, frames):
    """حالة كل إطار لمسار شخصية: المقاطع ترث ما قبلها، ثم التعديلات (overrides) فوقها بالترتيب."""
    base = [None] * frames
    cur = {}
    for r in sorted(track.get("runs", []), key=lambda r: r["from"]):
        cur = {**cur, **r.get("layers", {})}
        for f in range(max(0, r["from"]), min(frames, r["to"] + 1)):
            base[f] = dict(cur)
    last = {}
    for f in range(frames):
        if base[f] is None:
            base[f] = dict(last)
        last = base[f]
    for o in track.get("overrides", []):
        for f in range(max(0, o["from"]), min(frames, o["to"] + 1)):
            base[f] = {**base[f], **o.get("layers", {})}
            for layer, seq in o.get("seq", {}).items():
                base[f][layer] = seq[(f - o["from"]) % len(seq)]
    return base


def resolve_scene(scene, frames):
    st = resolve_track(scene, frames)
    zooms = [1.0] * frames
    at = [None] * frames
    for o in scene.get("camera", []):
        ramp = max(1, o.get("ramp", 12))
        for f in range(max(0, o["from"]), min(frames, o["to"] + 1)):
            u = min(1.0, (f - o["from"] + 1) / ramp, (o["to"] - f + 1) / ramp)
            u = u * u * (3 - 2 * u)
            zooms[f] = 1 + (o["zoom"] - 1) * u
            at[f] = o.get("at")
    return st, zooms, at


def zoom_at(img, x, y, z):
    if z <= 1.001:
        return img
    w, h = img.size
    cw, ch = w / z, h / z
    left = min(max(x - cw / 2, 0), w - cw)
    top = min(max(y - ch / 2, 0), h - ch)
    return img.crop((int(left), int(top), int(left + cw), int(top + ch))).resize((w, h), Image.LANCZOS)


def validate(tl, rigs, backgrounds):
    errs = []
    n = tl["frames"]
    for i, (tr, rig) in enumerate(zip(tl["tracks"], rigs)):
        for f, st in enumerate(resolve_track(tr, n)):
            for part, v in st.items():
                if part in ("mouth", "mouth_emotion"):
                    continue
                if part in rig.parts and v not in rig.parts[part]["assets"]:
                    errs.append(f"مسار {i} إطار {f}: {part}={v} غير موجود")
                    break
            if len(errs) > 20:
                return errs
    for f, st in enumerate(resolve_track(tl.get("scene", {}), n)):
        bg = st.get("background")
        if bg and bg not in backgrounds:
            errs.append(f"إطار {f}: خلفية {bg} غير موجودة")
            break
    return errs


def render(tl_path, out, size=None, frames_dir=None, start=0, end=None):
    tl = load_json(tl_path)
    base = os.path.dirname(os.path.abspath(tl_path))
    fps, n = tl["fps"], tl["frames"]
    W, H = size or tl.get("size", [1920, 1080])
    rigs = [Rig(os.path.join(base, t["character"])) for t in tl["tracks"]]
    bgs = load_json(os.path.join(base, tl["backgrounds"])) if tl.get("backgrounds") else {}
    bg_dir = os.path.dirname(os.path.join(base, tl["backgrounds"])) if tl.get("backgrounds") else base
    errs = validate(tl, rigs, bgs)
    if errs:
        raise SystemExit("الخط الزمني فيه أخطاء:\n" + "\n".join(errs))
    tracks = [resolve_track(t, n) for t in tl["tracks"]]
    scene, zooms, zat = resolve_scene(tl.get("scene", {}), n)
    end = n if end is None else min(n, end)
    bg_cache = {}

    def background(name):
        if name not in bg_cache:
            if name and name in bgs:
                im = Image.open(os.path.join(bg_dir, bgs[name]["file"])).convert("RGBA").resize((W, H), Image.LANCZOS)
            else:
                im = Image.new("RGBA", (W, H), tuple(tl.get("bg_color", [245, 240, 230])) + (255,))
            bg_cache[name] = im
        return bg_cache[name]

    proc = None
    if out:
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
        if tl.get("audio"):
            cmd += ["-ss", str(start / fps), "-i", os.path.join(base, tl["audio"]), "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last_key, last_bytes = None, None
    sx, sy = W / 1920, H / 1080
    for f in range(start, end):
        bgname = scene[f].get("background")
        key = hashlib.sha1(json.dumps([bgname, round(zooms[f], 4), zat[f], [t[f] for t in tracks]], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        if key != last_key:
            frame = background(bgname).copy()
            bginfo = bgs.get(bgname, {})
            for tr, rig, st in zip(tl["tracks"], rigs, (t[f] for t in tracks)):
                if not st:
                    continue
                state = {p: v for p, v in st.items() if p in rig.parts}
                if "mouth" in state:
                    state["mouth"] = rig.mouth_id(state["mouth"], st.get("mouth_emotion"))
                char = rig.compose(state)
                stage = {**rig.data.get("stage", {}), **bginfo.get("stage", {}), **tr.get("stage", {})}
                if stage.get("flip"):
                    char = ImageOps.mirror(char)
                box = stage.get("box", list(char.size))
                char = char.resize((int(box[0] * sx), int(box[1] * sy)), rig.resample)
                at = stage.get("at", [0, 0])
                if rig.legacy:
                    frame.paste(char, (int(at[0] * sx), int(at[1] * sy)), char)
                else:
                    layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
                    layer.paste(char, (int(at[0] * sx), int(at[1] * sy)), char)
                    frame = Image.alpha_composite(frame, layer)
            zp = zat[f] or bginfo.get("zoom_point") or [960, 400]
            frame = zoom_at(frame, zp[0] * sx, zp[1] * sy, zooms[f]).convert("RGB")
            last_key, last_bytes = key, frame
        if frames_dir:
            last_bytes.save(os.path.join(frames_dir, f"f_{f + 1:05d}.png"))
        if proc:
            proc.stdin.write(last_bytes.tobytes())
    if proc:
        proc.stdin.close()
        proc.wait()
        if proc.returncode:
            raise SystemExit("فشل ffmpeg")
