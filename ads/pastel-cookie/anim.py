"""«الكعكة الواحدة» — سند وميراي، رسم مسطّح باستيل وتكوين متناظر (عمودي 1080×1920، 30 ث، بلا كلام ولا نص).

    python3 anim.py still 5,12,18,23,28 OUTDIR     # صور مراجعة
    python3 anim.py check                          # فحص الهيكل والمسافة بين اليدين
    python3 anim.py video OUT.mp4                  # الفيديو الصامت

كل إطار SVG واحد (الشخصيتان + الطاولة + الميزان + قطع الكعكة) يُرسم بـ Chromium فوق الغرفة الثابتة.
"""
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
C2 = os.path.join(HERE, "..", "characters", "2d")
sys.path.insert(0, os.path.join(C2, "views"))
import build as PB  # noqa: E402
from build import B, SK, P, INK, W, H  # noqa: E402
import sanad_views as SV  # noqa: E402
import mirai_views as MV  # noqa: E402

FPS, DUR = 30, 30.0
S, ANK = 0.80, 1500
KX = {"sanad": 325, "mirai": 755}
SH = {"sanad": ((172, 520), (348, 520)), "mirai": ((182, 520), (338, 520))}
REST = {"sanad": B.gestures((172, 520), (348, 520), (150, 705), (370, 705))["standing"],
        "mirai": B.gestures((182, 520), (338, 520), (160, 690), (360, 690))["standing"]}
SCX, SBASE, SARM = 540, 1215, 56
PC = 0.60
TY = -35                                   # رفع الطاولة
PLAT = 1150                                # ارتفاع صحنَي الميزان                                  # مقياس الكعكة وقطعها          # الميزان: المركز، القاعدة، نصف العاتق


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def at(t, keys):
    v = keys[0][1]
    for k, val in keys:
        if t >= k:
            v = val
    return v


def kf(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = smooth((t - t0) / max(1e-6, t1 - t0))
            if isinstance(v0, tuple):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def to_screen(cid, u, v):
    return KX[cid] - 260 * S + u * S, ANK - 985 * S + v * S


def to_canvas(cid, x, y):
    return (x - (KX[cid] - 260 * S)) / S, (y - (ANK - 985 * S)) / S


# ------------------------------------------------------------------ الميزان: الميل يتبع الأوزان بتأرجح مخمَّد
TILT = [(0, 0.0), (11.1, -1.0), (13.4, -0.65), (20.4, 0.92), (21.8, -0.33), (23.2, 0.0)]


def tilt_at(t):
    cur = TILT[0][1]
    for k, (t0, target) in enumerate(TILT[1:]):
        if t < t0:
            break
        prev = cur
        dt = t - t0
        cur = target + (prev - target) * math.exp(-3.2 * dt) * math.cos(9.0 * dt)
        if k + 2 < len(TILT) and t >= TILT[k + 2][0]:
            cur = target + (prev - target) * math.exp(-3.2 * (TILT[k + 2][0] - t0)) * math.cos(9.0 * (TILT[k + 2][0] - t0))
    return cur


def spin_k(t):
    """دوران الميزان حول محوره العمودي (17.4–19.0): عامل الأفق من 1 إلى −1."""
    return math.cos(math.pi * smooth((t - 17.4) / 1.6)) if t > 17.4 else 1.0


def pan_pos(t, side):
    """سطح صحن الميزان (side بإطار العاتق: L/R) على الشاشة، مع الميل والدوران (ميزان صحنين فوق العاتق)."""
    sx = -1 if side == "L" else 1
    return SCX + spin_k(t) * sx * SARM, PLAT + sx * tilt_at(t) * 12


# ------------------------------------------------------------------ قطع الكعكة
CH = ((-40, -20), (10, -45), (45, 5), (-15, 30), (30, 40), (-55, 25), (0, 0), (52, -30), (-30, 52))
RANGES = {"W": (-70, 70), "A": (-14, 70), "B": (-70, -14), "A2": (-14, 44), "C": (44, 70)}   # A الكبيرة، B الصغيرة، A2 بعد الفتات C
R0 = 70


def zig(xc, sign):
    """خط كسر مسنّن عند x = xc من الأسفل إلى الأعلى (sign يحدّد اتجاه البداية)."""
    return [(xc + (6 if j % 2 else -6) * sign, 80 - 20 * j) for j in range(9)]


def piece_svg(kind, x, y, flip=False, bite=False, sc=1.0):
    x0, x1 = RANGES[kind]
    cxm = (x0 + x1) / 2
    L = zig(x0, 1) if x0 > -70 else [(-90, 80), (-90, -80)]
    Rr = zig(x1, -1)[::-1] if x1 < 70 else [(90, -80), (90, 80)]
    region = L + Rr
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in region) + " Z"
    uid = f"{kind}{int(x * 10)}{int(y * 10)}{int(flip)}{int(bite)}"
    chips = "".join(f'<circle cx="{cx}" cy="{cy}" r="9" fill="#8a5a3c" stroke="none"/>' for cx, cy in CH)
    cuts = ""
    for xc, on in ((x0, x0 > -70), (x1, x1 < 70)):
        if on:
            cuts += '<path d="M' + " L".join(f"{px:.1f} {py:.1f}" for px, py in zig(xc, 1 if xc == x0 else -1)) + f'" fill="none" stroke="{INK}" stroke-width="6"/>'
    defs = (f'<clipPath id="r{uid}"><path d="{d}"/></clipPath>'
            f'<clipPath id="c{uid}"><circle r="{R0 + 3}"/></clipPath>')
    body = (f'<g clip-path="url(#r{uid})"><circle r="{R0}" fill="#e9b97c" stroke="{INK}" stroke-width="6"/>{chips}</g>'
            f'<g clip-path="url(#c{uid})">{cuts}</g>')
    if bite:
        bx = x1 if kind != "B" else x0
        defs += (f'<mask id="m{uid}" maskUnits="userSpaceOnUse" x="-200" y="-200" width="400" height="400">'
                 f'<rect x="-200" y="-200" width="400" height="400" fill="#fff"/>'
                 + "".join(f'<circle cx="{bx}" cy="{dy}" r="19" fill="#000"/>' for dy in (-36, -8, 20)) + "</mask>")
        body = f'<g mask="url(#m{uid})">{body}</g>'
    tf = f"translate({x:.1f} {y:.1f}) scale({-sc if flip else sc} {sc}) translate({-cxm:.1f} 0)"
    return f'<defs>{defs}</defs><g transform="{tf}">{body}</g>'


# ------------------------------------------------------------------ اليدان (إحداثيات الشاشة)؛ "rest" = الوقوف
PAN_L, PAN_R = "panL", "panR"      # كفّتا الشاشة (يسار سند، يمين ميراي) — تُحسب لحظياً
HANDS = {
    ("sanad", 1): [(0, "rest"), (5.0, "rest"), (5.5, (505, 1178)), (6.6, (505, 1178)), (7.0, "rest"),
                   (8.4, "rest"), (8.8, (530, 1180)), (9.4, (450, 1180)), (9.8, (450, 1180)), (10.25, (450, 1180)),
                   (10.55, (470, 1180)), (11.1, PAN_L), (11.15, PAN_L), (11.5, (345, 1190)), (11.55, (345, 1190)),
                   (12.1, (530, 1180)), (12.15, (530, 1180)), (12.5, "rest"),
                   (16.9, "rest"), (17.3, PAN_L), (17.4, PAN_L), (17.8, "rest"),
                   (26.0, "rest"), (26.4, PAN_L), (26.5, PAN_L), (26.9, (432, 1170)), (30, (432, 1170))],
    ("sanad", 0): [(0, "rest"), (9.4, "rest"), (9.8, (370, 1180)), (10.25, (370, 1180)), (10.55, (352, 1180)),
                   (11.1, (352, 1180)), (11.5, (318, 1190)), (11.55, (318, 1190)), (11.95, "rest")],
    ("mirai", 0): [(0, "rest"), (5.0, "rest"), (5.5, (575, 1178)), (6.6, (575, 1178)), (7.0, "rest"),
                   (12.6, "rest"), (13.0, (552, 1180)), (13.05, (552, 1180)), (13.4, PAN_R), (13.45, PAN_R), (13.8, "rest"),
                   (20.0, "rest"), (20.4, PAN_R), (20.45, PAN_R), (20.8, (652, 1150)), (21.2, (652, 1150)),
                   (21.8, PAN_R), (21.85, PAN_R), (22.3, (690, 1180)), (22.45, (620, 1150)), (22.6, (620, 1150)), (23.0, "rest"),
                   (26.0, "rest"), (26.4, PAN_R), (26.5, PAN_R), (26.9, (650, 1170)), (30, (650, 1170))],
    ("mirai", 1): [(0, "rest"), (30, "rest")],
}


def hand(cid, side, t):
    keys = HANDS[(cid, side)]

    def val(v):
        if v == "rest":
            return to_screen(cid, *REST[cid][side][1])
        if v == PAN_L:
            x, y = pan_pos(t, "L" if spin_k(t) > 0 else "R")
            return x, y - 6
        if v == PAN_R:
            x, y = pan_pos(t, "R" if spin_k(t) > 0 else "L")
            return x, y - 6
        return v
    if t <= keys[0][0]:
        return val(keys[0][1])
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            a, b = val(v0), val(v1)
            u = smooth((t - t0) / max(1e-6, t1 - t0))
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
    return val(keys[-1][1])


def arms(cid, t):
    out = []
    for side in (0, 1):
        x, y = hand(cid, side, t)
        ex, ey = to_canvas(cid, x, y)
        sx, sy = SH[cid][side]
        rest = REST[cid][side]
        if abs(ex - rest[1][0]) < 0.5 and abs(ey - rest[1][1]) < 0.5:
            out.append(rest)
            continue
        out_dir = -1 if side == 0 else 1
        if (cid == "sanad" and side == 1) or (cid == "mirai" and side == 0):
            out_dir = -out_dir * 0.2                          # الذراع الممدودة نحو الوسط: المرفق للأسفل
        ctrl = ((sx + ex) / 2 + out_dir * 45, max(sy, ey) + 70)
        out.append((ctrl, (ex, ey)))
    return tuple(out)


# ------------------------------------------------------------------ أماكن القطع: (من، إلى) بالزمن
def items(t):
    """[(نوع، x، y، مقلوبة، مقضومة)] — القطع في الكفّة بإطار العاتق (L/R) فتتبادل مكانيهما بالدوران."""
    res = []
    k = spin_k(t)
    sR, sL, mL = hand("sanad", 1, t), hand("sanad", 0, t), hand("mirai", 0, t)
    bite = t >= 27.5
    up = -12

    def pan(side, dx=0.0):
        x, y = pan_pos(t, side)
        return x + dx * k, y - 30
    # الكعكة الكاملة
    if t < 8.8:
        res.append(("W", 540, 1182, False, False))
    elif t < 10.25:
        res.append(("W", sR[0] - 40, 1182, False, False))
    # A الكبيرة (يمين الكعكة) ← كفّة سند (L بإطار العاتق) ← بعد الدوران عند ميراي
    if 10.25 <= t < 11.1:
        res.append(("A", sR[0] - 4, sR[1] + up, False, False))
    elif 11.1 <= t < 20.4:
        res.append(("A", *pan("L"), k < 0, False))
    elif 20.4 <= t < 21.1:
        res.append(("A", mL[0], mL[1] + up, True, False))
    if 21.1 <= t < 21.8:
        res.append(("A2", mL[0], mL[1] + up, True, False))
    elif 21.8 <= t < 26.4:
        res.append(("A2", *pan("L"), True, False))
    elif t >= 26.4:
        res.append(("A2", mL[0], mL[1] + up, True, bite))
    # الفتات C
    if 21.1 <= t < 22.45:
        res.append(("C", mL[0] - 20, mL[1] + up, True, False))
    elif 22.45 <= t < 23.2:
        u = (t - 22.45) / 0.75
        x0, y0 = 620 - 20, 1150 + up
        x1, y1 = pan("R", 13)
        res.append(("C", x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 240 * math.sin(math.pi * u), True, False))
    elif 23.2 <= t < 26.4:
        res.append(("C", *pan("R", 13), True, False))
    elif t >= 26.4:
        res.append(("C", sR[0] + 14, sR[1] + up, True, False))
    # B الصغيرة (يسار الكعكة)
    if 10.25 <= t < 11.55:
        res.append(("B", sL[0] + 4, sL[1] + up, False, False))
    elif 11.55 <= t < 12.1:
        res.append(("B", sR[0], sR[1] + up, False, False))
    elif 12.1 <= t < 13.05:
        res.append(("B", 540, 1182, False, False))
    elif 13.05 <= t < 13.4:
        res.append(("B", mL[0] - 7, mL[1] + up, False, False))
    elif 13.4 <= t < 26.4:
        res.append(("B", *pan("R", -10 if t >= 23.2 else 0), k < 0, False))
    elif t >= 26.4:
        res.append(("B", sR[0] - 8, sR[1] + up, False, bite))
    return res


# ------------------------------------------------------------------ الوجوه
FACE = {
    "sanad": {"head": [(0, 0), (4.0, 14), (5.6, 14), (6.0, 14), (7.0, 0), (14.0, 0), (14.4, 14), (15.2, 14), (15.6, -0.0),
                       (16.0, 14), (19.6, 14), (20.0, 0), (24.0, 14), (26.0, 0)],
              "gaze": [(0, "R"), (4.0, "R"), (7.0, "M"), (8.4, "R"), (14.0, "M"), (14.4, "R"), (15.6, "M"), (16.0, "R"),
                       (20.0, "R"), (22.6, "R"), (23.4, "M"), (24.0, "R"), (26.0, "M")],
              "emo": [(0, "happy"), (5.6, "surprised"), (6.4, "happy"), (15.2, "worried"), (16.6, "happy"), (27.4, "happy")],
              "bob": [(7.4, 7.9), (16.6, 17.0), (24.4, 24.8), (25.2, 25.6), (27.5, 28.0)]},
    "mirai": {"head": [(0, 0), (4.0, -14), (5.6, -14), (7.0, 0), (13.8, 0), (14.2, -14), (15.4, -14), (16.0, -14),
                       (19.0, 0), (22.0, -14), (24.0, -14), (26.0, 0)],
              "gaze": [(0, "L"), (4.0, "L"), (7.0, "M"), (13.8, "R"), (14.2, "L"), (16.0, "L"), (19.0, "M"), (20.0, "R"),
                       (22.4, "L"), (23.4, "M"), (24.0, "L"), (26.0, "M")],
              "emo": [(0, "happy"), (5.6, "surprised"), (6.4, "happy"), (14.2, "sad"), (19.0, "surprised"), (19.6, "happy")],
              "bob": [(7.4, 7.9), (19.6, 20.0), (24.4, 24.8), (25.2, 25.6), (27.5, 28.0)]},
}


def blink(cid, t):
    period = 3.3 if cid == "sanad" else 3.7
    f = int(((t + (0.9 if cid == "mirai" else 0.0)) % period) * FPS)
    return {0: 1, 1: 2, 2: 2, 3: 3}.get(f, 0)


def front(cid, t):
    c = B.CHARS[cid]
    SK.CONTEXT["who"] = f"{cid}@{t:.2f}"
    body = c["body"](arms(cid, t))
    fx = FACE[cid]
    dx = kf(t, fx["head"])
    bob = 0.0
    for b0, b1 in fx["bob"]:
        if b0 <= t < b1:
            bob = -12 * math.sin(math.pi * (t - b0) / (b1 - b0))
    head = c["head"].format(**c["head_args"](dx))
    emo = at(t, fx["emo"])
    face = (B.eyes_svg(c["eyes"], emo, at(t, fx["gaze"]), blink(cid, t))
            + B.mouth_svg(c["mouth"], "X", "sad" if emo in ("sad", "worried") else "happy"))
    face = face.replace('id="eye', f'id="{cid}eye').replace('url(#eye', f'url(#{cid}eye')
    hb = f'<g transform="translate(0 {bob:.1f})"><g transform="{c["T"]}">{head}<g transform="translate({dx:.2f} 0)">{face}</g></g></g>'
    return body + hb


def side(cid, t, x, p):
    mod = SV if cid == "sanad" else MV
    facing = "R" if cid == "sanad" else "L"
    SK.CONTEXT["who"] = f"{cid}/side@{t:.2f}"
    b = mod.side_walk(p, facing)
    hip = 262 if cid == "sanad" else 258
    return b, x - hip * S


def kid_layer(cid, t):
    if t < 3.8:
        x0, x1 = (-160, KX["sanad"]) if cid == "sanad" else (1240, KX["mirai"])
        u = clamp(t / 3.6)
        x = x0 + (x1 - x0) * u
        p = None if t >= 3.6 else (t * 0.69) % 1.0
        b, left = side(cid, t, x, p)
    else:
        b, left = front(cid, t), KX[cid] - 260 * S
    b = PB.recolor(b)
    return (f'<g transform="translate({left:.1f} {ANK - 985 * S:.1f}) scale({S})">'
            f'<g filter="url(#ol)" stroke="{INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">{b}</g></g>')


def scale_layer(t):
    k = spin_k(t)
    tl = tilt_at(t)
    s = f'<rect x="{SCX - 70}" y="{SBASE - 26}" width="140" height="26" rx="8" fill="{P["butter"]}" stroke="{INK}" stroke-width="6"/>'
    up = ""
    yl, yr = PLAT - tl * 12, PLAT + tl * 12
    up += f'<path d="M{-SARM - 6} {yl + 22:.1f} L{SARM + 6} {yr + 22:.1f}" stroke="{INK}" stroke-width="18"/><path d="M{-SARM - 6} {yl + 22:.1f} L{SARM + 6} {yr + 22:.1f}" stroke="{P["butter"]}" stroke-width="7"/>'
    for x, y in ((-SARM, yl), (SARM, yr)):
        up += f'<rect x="{x - 5}" y="{y:.1f}" width="10" height="24" fill="{P["butter"]}" stroke="{INK}" stroke-width="4"/>'
        up += f'<ellipse cx="{x}" cy="{y:.1f}" rx="40" ry="9" fill="{P["mint"]}" stroke="{INK}" stroke-width="5"/>'
    s += f'<rect x="{SCX - 7}" y="{PLAT + 18}" width="14" height="{SBASE - PLAT - 42}" fill="{P["butter"]}" stroke="{INK}" stroke-width="5"/>'
    s += f'<g transform="translate({SCX} 0) scale({k:.4f} 1)">{up}</g>'
    s += f'<circle cx="{SCX}" cy="{PLAT + 22}" r="11" fill="{P["rose"]}" stroke="{INK}" stroke-width="5"/>'
    return s


DEFS = None


def defs():
    global DEFS
    if DEFS is None:
        extra = re.sub(r"<filter.*?</filter>", "", SV.DEFS_EXTRA + MV.DEFS_EXTRA, flags=re.S)
        allg = B.DEFS + extra
        flat = PB.flat_defs(allg)
        # التدرّجات الداكنة للطرف البعيد في الجانبي: نسخة أغمق قليلاً من لونها المسطّح
        def dark(m):
            gid = m.group(2)
            base = PB.FLAT.get(gid[:-1]) if gid.endswith("D") else None
            inner = m.group(3)
            if base:
                r, g, b = (int(base[i:i + 2], 16) for i in (1, 3, 5))
                c = "#%02x%02x%02x" % (int(r * .9), int(g * .9), int(b * .9))
                inner = re.sub(r'stop-color="#\w+"', f'stop-color="{c}"', inner)
            return m.group(1) + inner + m.group(4)
        DEFS = re.sub(r'(<(?:linear|radial)Gradient id="(\w+)"[^>]*>)(.*?)(</(?:linear|radial)Gradient>)', dark, flat, flags=re.S) + PB.OL
    return DEFS


def frame_svg(t):
    body = kid_layer("sanad", t) + kid_layer("mirai", t) + f'<g transform="translate(0 {TY})">{PB.table()}</g>'
    body += scale_layer(t)
    body += f'<ellipse cx="540" cy="1222" rx="80" ry="14" fill="{P["cream"]}" stroke="{INK}" stroke-width="6"/>'   # الصحن
    for kind, x, y, flip, bite in items(t):
        body += piece_svg(kind, x, y, flip, bite, PC)
    fade = clamp((t - 29.0) / 0.9)
    if t < 0.4:
        fade = 1 - t / 0.4
    if fade > 0:
        body += f'<rect width="{W}" height="{H}" fill="{P["wall"]}" opacity="{fade:.3f}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs()}</defs>'
            f'<g stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def render_frames(times, outdir):
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, "_svg")
    os.makedirs(tmp, exist_ok=True)
    jobs, seen, dup = [], {}, []
    for i, t in enumerate(times):
        s = frame_svg(t)
        h = hashlib.md5(s.encode()).hexdigest()
        png = os.path.join(outdir, f"f{i:04d}.png")
        if h in seen:
            dup.append((seen[h], png))
            continue
        seen[h] = png
        sp = os.path.join(tmp, f"{h}.svg")
        open(sp, "w", encoding="utf-8").write(s)
        jobs.append({"svg": sp, "png": png, "w": W, "h": H})
    man = os.path.join(tmp, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(C2, "render_svgs.js"), man], check=True)
    for a, b in dup:
        shutil.copy(a, b)
    shutil.rmtree(tmp)
    return len(jobs)


def room_png(path):
    if not os.path.exists(path):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
               f'<g stroke-linejoin="round" stroke-linecap="round">{PB.room()}</g></svg>')
        sp = path + ".svg"
        open(sp, "w").write(svg)
        json.dump([{"svg": sp, "png": path, "w": W, "h": H}], open(sp + ".json", "w"))
        subprocess.run(["node", os.path.join(C2, "render_svgs.js"), sp + ".json"], check=True)
    return path


def compose(frames_dir, room, out_dir_or_mp4, video=True):
    if video:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", room, "-framerate", str(FPS), "-i",
                        os.path.join(frames_dir, "f%04d.png"), "-filter_complex", "[0][1]overlay=shortest=1,format=yuv420p",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", str(FPS), out_dir_or_mp4], check=True)


def hand_gap(t):
    a, b = hand("sanad", 1, t), hand("mirai", 0, t)
    return math.hypot(a[0] - b[0], a[1] - b[1]) - 2 * 28 * S


if __name__ == "__main__":
    mode = sys.argv[1]
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    room = room_png(os.path.join(out, "room.png"))
    if mode == "check":
        worst = min((hand_gap(i / FPS), i / FPS) for i in range(int(DUR * FPS)))
        for i in range(int(DUR * FPS)):
            frame_svg(i / FPS)
        print(f"أقلّ مسافة بين يدَي سند وميراي: {worst[0]:.0f} بكسل عند {worst[1]:.2f} ث")
        ok = SK.report("(الكعكة الواحدة — كل الإطارات)")
        sys.exit(0 if ok and worst[0] > 12 else 1)
    if mode == "still":
        times = [float(x) for x in sys.argv[2].split(",")]
        d = sys.argv[3]
        render_frames(times, d)
        from PIL import Image
        bg = Image.open(room).convert("RGBA")
        for i, t in enumerate(times):
            im = bg.copy()
            im.alpha_composite(Image.open(os.path.join(d, f"f{i:04d}.png")).convert("RGBA"))
            im.convert("RGB").save(os.path.join(d, f"t{t:05.2f}.png"))
            os.remove(os.path.join(d, f"f{i:04d}.png"))
        SK.report("(صور المراجعة)")
    if mode == "video":
        d = os.path.join(out, "frames")
        shutil.rmtree(d, ignore_errors=True)
        n = render_frames([i / FPS for i in range(int(DUR * FPS))], d)
        print("إطارات فريدة:", n)
        compose(d, room, sys.argv[2])
        SK.report("(الكعكة الواحدة)")
