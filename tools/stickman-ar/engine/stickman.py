# -*- coding: utf-8 -*-
"""Stickman engine: python stickman.py <check|character|sheet|draft|final> story.py"""
import array, concurrent.futures as cf, math, os, random, runpy, subprocess, sys, tempfile, wave
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper, imageio_ffmpeg
from bidi.algorithm import get_display

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

# ---------- helpers ----------
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, u): return a + (b - a) * u
def smooth(u): u = clamp(u); return u * u * (3 - 2 * u)
def mix(a, b, u): return {k: lerp(a[k], b[k], u) for k in a}
def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)
def blend(a, b, u): return tuple(int(lerp(x, y, u)) for x, y in zip(rgb(a), rgb(b)))

def key(v, t):
    """A value can be a number, a function of t, or keyframes [(t, value), ...]."""
    if callable(v): return v(t)
    if isinstance(v, list):
        if t <= v[0][0]: return v[0][1]
        for (t0, a), (t1, b) in zip(v, v[1:]):
            if t < t1: return lerp(a, b, smooth((t - t0) / max(1e-6, t1 - t0)))
        return v[-1][1]
    return v

FONTS = ["C:/Windows/Fonts/tahomabd.ttf", "C:/Windows/Fonts/arialbd.ttf",
         "/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf",
         "/System/Library/Fonts/Supplemental/Tahoma Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
FONT = None
_cache = {}
def font(size):
    size = max(6, int(size))
    if size not in _cache:
        path = FONT or next((f for f in FONTS if os.path.exists(f)), None)
        if not path: sys.exit('No Arabic font found. Set "font": "path/to/font.ttf" in STORY.')
        _cache[size] = ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.BASIC)
    return _cache[size]
def shape(s): return get_display(arabic_reshaper.reshape(s))
def wrap(s, size, width):
    f, out = font(size), []
    for para in s.split("\n"):
        line = ""
        for w in para.split():
            trial = (line + " " + w).strip()
            if line and f.getlength(shape(trial)) > width: out.append(line); line = w
            else: line = trial
        out.append(line)
    return out

# ---------- drawing ----------
class Pen:
    """Draws in stage units (1080x1920 for vertical). y grows downward."""
    def __init__(s, img, k, W, H, cam=(1, None, None)):
        s.d, s.W, s.H = ImageDraw.Draw(img), W, H
        s.z = cam[0]; s.cx = W / 2 if cam[1] is None else cam[1]; s.cy = H / 2 if cam[2] is None else cam[2]
        s.k = k * s.z; s.ox = W / 2 * k - s.cx * s.k; s.oy = H / 2 * k - s.cy * s.k
    def p(s, x, y): return (x * s.k + s.ox, y * s.k + s.oy)
    def circle(s, x, y, r, fill=None, outline=None, w=0): s.ellipse(x, y, r, r, fill, outline, w)
    def ellipse(s, x, y, rx, ry, fill=None, outline=None, w=0):
        a, b = s.p(x - rx, y - ry), s.p(x + rx, y + ry)
        s.d.ellipse([*a, *b], fill=fill and rgb(fill), outline=outline and rgb(outline), width=max(0, round(w * s.k)))
    def line(s, pts, w, color):
        q = [s.p(*a) for a in pts]; c = rgb(color); r = w * s.k / 2
        s.d.line(q, fill=c, width=max(1, round(w * s.k)))
        for x, y in q: s.d.ellipse([x - r + .5, y - r + .5, x + r - .5, y + r - .5], fill=c)
    def curve(s, a, b, c, w, color, n=14):
        s.line([((1-u)**2*a[0] + 2*u*(1-u)*b[0] + u*u*c[0], (1-u)**2*a[1] + 2*u*(1-u)*b[1] + u*u*c[1])
                for u in (i / n for i in range(n + 1))], w, color)
    def poly(s, pts, fill): s.d.polygon([s.p(*a) for a in pts], fill=rgb(fill))
    def rect(s, x0, y0, x1, y1, fill, r=0, outline=None, w=0):
        s.d.rounded_rectangle([*s.p(x0, y0), *s.p(x1, y1)], radius=r * s.k, fill=fill and rgb(fill),
                              outline=outline and rgb(outline), width=round(w * s.k))
    def text(s, x, y, txt, size, color, anchor="mm"):
        s.d.text(s.p(x, y), shape(txt), font=font(size * s.k), fill=rgb(color), anchor=anchor)
    def textbox(s, x, y, txt, size, color, fill, width, pad=24):
        """Centred wrapped text on a rounded box; y is the box centre. Returns (w, h)."""
        lines = wrap(txt, size, width); lh = size * 1.45
        w = max(font(size).getlength(shape(l)) for l in lines) + pad * 2; h = lh * len(lines) + pad
        if fill: s.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, fill, 26)
        for i, l in enumerate(lines): s.text(x, y - h / 2 + pad / 2 + lh * (i + .5), l, size, color)
        return w, h

# ---------- poses ----------
HEAD, TORSO, LEG, ARM = 50, 96, 64, 48
STAND = dict(hipx=0, hipy=130, lean=0, head=0, up=0, lfx=-15, lfy=0, rfx=15, rfy=0,
             lhx=-22, lhy=86, rhx=22, rhy=86, lb=1, rb=1)
def P(**k): return {**STAND, **k}

def gait(dist, S, stance, lift, hip, bob, lean, swing, ramp):
    p = dict(STAND); a = S * stance / 2; ph = dist / S + stance / 2
    for n, off in (("l", 0), ("r", .5)):
        q = (ph + off) % 1
        if q < stance: x, y = a - S * q, 0
        else:
            u = (q - stance) / (1 - stance); x, y = lerp(-a, a, smooth(u)), lift * math.sin(math.pi * u) * ramp
        p[n + "fx"], p[n + "fy"] = x, y
    s = math.sin(2 * math.pi * (ph - stance / 2 + .25)) * ramp
    p.update(hipy=hip + bob * math.cos(4 * math.pi * ph), lean=lean,
             lhx=-swing * s, rhx=swing * s, lhy=84 - abs(s) * 10, rhy=84 - abs(s) * 10)
    return p

def pose(a, t):
    """Pose of action a at its own local time t."""
    n, D = a["do"], a["dur"]; s = lambda f, amp: amp * math.sin(2 * math.pi * f * t); u = clamp(t / D)
    if n in ("walk", "back", "run"):
        d = travel(a, t); total = abs(a["x1"] - a["x0"]); ramp = clamp(min(d, total - d) / 30)
        base = 250 if n == "run" else 90 if n == "back" else 160
        S = total / (max(1, round(total / base * 2)) / 2) if total else base
        if n == "run":
            q = gait(d, S, .36, 46, 118, 5, 14, 55, ramp); q.update(lhy=q["lhy"] - 28, rhy=q["rhy"] - 28); return q
        return gait(-d if n == "back" else d, S, .6, 24, 122, 2, -7 if n == "back" else 4, 34, ramp)
    if n == "jump":
        if u < .22: return mix(STAND, P(hipy=84, lean=16, lhx=-50, rhx=-40, lhy=62, rhy=62), smooth(u / .22))
        if u < .8:
            v = (u - .22) / .58; h = 4 * v * (1 - v)
            return P(up=a.get("height", 130) * h, hipy=130 - 14 * h, lfy=10 * h, rfy=16 * h, lhx=-70, lhy=-60 * h + 30, rhx=70, rhy=-60 * h + 30, lb=-1)
        return mix(P(hipy=88, lean=12, lhx=-40, rhx=40, lhy=60, rhy=60, lb=-1), STAND, smooth((u - .8) / .2))
    if n == "wave":  return P(rhx=76 + s(2.2, 14), rhy=-42 - s(2.2, 8), head=-4)
    if n == "point": return P(rhx=94, rhy=-6 + s(.8, 2), lean=4)
    if n == "reach": return P(rhx=80, rhy=34, lhx=60, lhy=48, lean=20, hipy=120, hipx=-8)
    if n == "carry": return P(rhx=62, rhy=44, lhx=56, lhy=50, lean=-4)
    if n == "cheer": return P(up=abs(s(1.4, 26)), lhx=-76 + s(2.8, 6), lhy=-50, rhx=76 - s(2.8, 6), rhy=-50, lb=-1)
    if n == "think": return P(rhx=42, rhy=-4, lhx=34, lhy=44, head=8 + s(.4, 3))
    if n == "talk":  return P(rhx=54 + s(1.1, 14), rhy=36 + s(1.7, 14), lhx=20 + s(.9, 14), lhy=60 + s(1.3, 10), head=s(.9, 3))
    if n == "shrug": return P(rhx=66, rhy=18, lhx=-66, lhy=18, lb=-1, head=8)
    if n == "scared":return P(rhx=40 + s(9, 3), rhy=-22, lhx=26 + s(9, 3), lhy=-16, lean=-12 + s(9, 1), hipy=116, hipx=-6, lfx=-30)
    if n == "surprised": return P(rhx=64, rhy=0, lhx=-60, lhy=6, lb=-1, lean=-9, hipy=127, lfx=-26)
    if n == "sad":   return P(lean=10, head=20, rhx=14, lhx=2, hipy=126)
    if n == "angry": return P(rhx=26, rhy=58, lhx=-26, lhy=56, lb=1, rb=1, lean=7 + s(5, 1), lfx=-26, rfx=26)
    if n == "facepalm": return P(rhx=38, rhy=-46, head=14, lean=6)
    if n == "crouch":return P(hipy=66, lean=26, rhx=52, rhy=66, lhx=30, lhy=70, hipx=-18)
    if n == "sit":   return P(hipy=70, hipx=-10, lfx=52, rfx=66, rhx=44, rhy=66, lhx=32, lhy=66)
    if n == "fall":
        L = P(hipy=20, lean=-75, lfx=100, rfx=116, lfy=2, rfy=6, lhx=-40, lhy=28, rhx=50, rhy=28)
        return mix(STAND, L, clamp(t / .45) ** 2)
    if n == "sleep": return P(hipy=20, lean=-75, lfx=104, rfx=118, lfy=2, rfy=6, lhx=30, lhy=24, rhx=52, rhy=2 + s(.3, 2))
    if n == "dance": return P(hipx=s(1.1, 16), hipy=121 + abs(s(1.1, 8)) - 4, lean=s(1.1, 9), rhx=72, rhy=-30 + s(1.1, 26), lhx=-72, lhy=-30 - s(1.1, 26), lb=-1, head=s(1.1, 8))
    return P(hipy=129 + s(.35, 1), lhy=86 + s(.35, 1), rhy=86 + s(.35, 1))      # idle / turn

ACTIONS = "idle turn walk run back jump wave point reach carry cheer think talk shrug scared surprised sad angry facepalm crouch sit fall sleep dance".split()

def travel(a, t):
    u = clamp(t / a["dur"]); return abs(a["x1"] - a["x0"]) * lerp(u, smooth(u), .5)

FACES = {  # eye w/h, brow height/tilt, mouth curve/open/width
    "neutral":   dict(ew=5, eh=7,  by=17, bt=0,  mc=3,   mo=0,  mw=12),
    "happy":     dict(ew=5, eh=7,  by=20, bt=0,  mc=13,  mo=0,  mw=18),
    "laugh":     dict(ew=6, eh=2,  by=20, bt=0,  mc=4,   mo=11, mw=15),
    "sad":       dict(ew=5, eh=6,  by=18, bt=-6, mc=-10, mo=0,  mw=14),
    "angry":     dict(ew=5, eh=6,  by=12, bt=7,  mc=-6,  mo=0,  mw=14),
    "scared":    dict(ew=8, eh=11, by=23, bt=-5, mc=-5,  mo=5,  mw=13),
    "surprised": dict(ew=7, eh=11, by=25, bt=0,  mc=0,   mo=11, mw=8),
    "curious":   dict(ew=6, eh=9,  by=21, bt=-3, mc=2,   mo=0,  mw=8),
    "sleepy":    dict(ew=6, eh=1.5,by=14, bt=-2, mc=2,   mo=0,  mw=9),
}
ACCESSORIES = "scarf cap glasses hat tie bow hair".split()

def ik(ax, ay, bx, by, l, bend):
    dx, dy = bx - ax, by - ay; d = math.hypot(dx, dy) or 1e-6
    if d > 2 * l * .999: dx, dy = dx * 2 * l * .999 / d, dy * 2 * l * .999 / d; d = 2 * l * .999
    h = math.sqrt(max(0, l * l - d * d / 4)) * bend
    return (ax + dx / 2 - dy / d * h, ay + dy / 2 + dx / d * h), (ax + dx, ay + dy)

class Actor:
    def __init__(s, name, look, spec, dur, W):
        s.name, s.spec, s.dur = name, spec, dur
        s.look = {"color": "#F4F1EA", "accent": "#FF8A1F", "line": 12, "scale": 1.35, "accessories": ["scarf"], **look}
        s.x0 = spec.get("x", W / 2); x, f, s.acts = s.x0, spec.get("facing", 1), []
        raw = sorted(spec.get("actions", []), key=lambda a: a[0])
        if not raw or raw[0][0] > 0: raw = [(0, "idle")] + raw
        for i, r in enumerate(raw):
            o = dict(r[2]) if len(r) > 2 else {}; end = raw[i + 1][0] if i + 1 < len(raw) else dur
            if r[1] not in ACTIONS: sys.exit(f"Unknown action '{r[1]}' ({name}). Use: {' '.join(ACTIONS)}")
            a = {**o, "do": r[1], "t": r[0], "x0": x, "x1": x}
            if r[1] in ("walk", "run", "back"):
                if "to" not in o: sys.exit(f"'{r[1]}' needs {{'to': x}} ({name}, t={r[0]})")
                a["x1"] = o["to"]; v = {"walk": 230, "run": 560, "back": 170}[r[1]]
                a.setdefault("dur", max(.3, abs(o["to"] - x) / v)); d = 1 if o["to"] > x else -1
                f = -d if r[1] == "back" else d
            elif r[1] == "turn": f = o.get("facing", -f)
            else: f = o.get("facing", f)
            a.setdefault("dur", .9 if r[1] == "jump" else max(.1, end - r[0])); a["f"] = f; a["end"] = end
            x = s.pos(a, end); s.acts.append(a)
    @staticmethod
    def pos(a, t):
        return a["x0"] + math.copysign(travel(a, t - a["t"]), a["x1"] - a["x0"]) / Actor.k if a["x0"] != a["x1"] else a["x0"]
    k = 1
    def raw(s, a, t):
        lt = t - a["t"]
        if a["do"] in ("walk", "run", "back", "jump") and lt > a["dur"]:
            e = pose(a, a["dur"]); return mix(e, pose({"do": "idle", "dur": 1}, lt), smooth((lt - a["dur"]) / .2))
        if a["do"] in ("walk", "run", "back"):     # stride is in body units, so feet stay planted at any scale
            q = {**a, "x0": a["x0"] / s.look["scale"], "x1": a["x1"] / s.look["scale"]}; return pose(q, lt)
        return pose(a, lt)
    def state(s, t):
        i = max(j for j, a in enumerate(s.acts) if a["t"] <= t or j == 0); a = s.acts[i]
        p, f = s.raw(a, t), a["f"]
        if i:
            b = s.acts[i - 1]; u = smooth((t - a["t"]) / a.get("blend", .22))
            if u < 1: p = mix(s.raw(b, t), p, u); f = lerp(b["f"], f, clamp((t - a["t"]) / .16))
        return s.pos(a, t), p, f
    def face(s, t):
        fs = s.spec.get("faces") or [(0, "neutral")]; cur, prev, t0 = FACES["neutral"], None, 0
        for ft, n in fs:
            if n not in FACES: sys.exit(f"Unknown face '{n}'. Use: {' '.join(FACES)}")
            if ft <= t: prev, cur, t0 = cur, FACES[n], ft
        f = dict(mix(prev, cur, smooth((t - t0) / .14)) if prev and t0 > 0 else cur)
        b = (t + (sum(map(ord, s.name)) % 7) * .4) % 3.1
        if b < .13 and f["eh"] > 3: f["eh"] *= .15
        if any(a <= t < e for a, e, _ in s.spec.get("says", [])) or any(a["do"] == "talk" and a["t"] <= t < a["end"] for a in s.acts):
            f["mo"] = max(f["mo"] * .5, 2 + 7 * abs(math.sin(t * 13) * math.sin(t * 5.3 + 1))); f["mw"] = min(f["mw"], 13)
        return f
    def draw(s, pen, t, ground):
        L, k = s.look, s.look["scale"]; x, p, f = s.state(t); y0 = ground + s.spec.get("y", 0)
        col, back, acc, w = L["color"], blend(L["color"], L.get("bg", "#1E222D"), .42), L["accent"], L["line"] * k
        sg = 1 if f >= 0 else -1; T = lambda q: (x + q[0] * k * sg, y0 - p["up"] * k + q[1] * k)
        sh = clamp(1 - p["up"] / 260, .3); pen.ellipse(x, y0 + 7 * k, 52 * k * sh, 6 * k * sh, blend(L.get("bg", "#1E222D"), "#000000", .35))
        hip = (p["hipx"], -p["hipy"]); an = math.radians(p["lean"]); neck = (hip[0] + TORSO * math.sin(an), hip[1] - TORSO * math.cos(an))
        sho = (lerp(hip[0], neck[0], .86), lerp(hip[1], neck[1], .86)); ha = math.radians(p["lean"] + p["head"])
        hd = (neck[0] + (HEAD - 2) * math.sin(ha), neck[1] - (HEAD - 2) * math.cos(ha))
        def limb(a, bx, by, l, bend, c):
            m, e = ik(a[0], a[1], bx, by, l, bend); pen.line([T(a), T(m), T(e)], w, c); return e
        def leg(n, c):
            e = limb(hip, p[n + "fx"], -p[n + "fy"] - 5, LEG, -1, c); pen.line([T(e), T((e[0] + 15, e[1] + 1))], w, c)
        def arm(n, c, halo=None):
            hx, hy = sho[0] + p[n + "hx"], sho[1] + p[n + "hy"]
            if halo and math.hypot(hx - hd[0], hy - hd[1]) < HEAD + 12:      # outline a hand that covers the face
                m, e = ik(*sho, hx, hy, ARM, p[n + "b"]); pen.line([T(m), T(e)], w * 1.7, halo); pen.circle(*T(e), w * 1.05, halo)
            e = limb(sho, sho[0] + p[n + "hx"], sho[1] + p[n + "hy"], ARM, p[n + "b"], c); q = T(e); pen.circle(*q, w * .72, c); return q
        A = L["accessories"]
        arm("l", back); leg("l", back); pen.line([T(hip), T(neck)], w * 1.1, col); leg("r", col)
        if "tie" in A:
            m = (lerp(neck[0], hip[0], .5), lerp(neck[1], hip[1], .5)); pen.poly([T((neck[0] + 2, neck[1] + 4)), T((m[0] + 13, m[1])), T((m[0] + 5, m[1] + 12)), T((m[0] - 6, m[1]))], acc)
        ca, sa = math.cos(ha), math.sin(ha); H = lambda a, b: T((hd[0] + a * ca - b * sa, hd[1] + a * sa + b * ca))
        if "hair" in A:
            for i in range(-3, 4): pen.line([H(i * 11, -36), H(i * 14 - 6, -HEAD - 10 + abs(i) * 4)], w * 1.5, acc)
        pen.circle(*T(hd), HEAD * k, col)
        v = (s.state(t)[0] - s.state(max(0, t - .12))[0]) / .12 * sg / 300
        if "scarf" in A:
            wob = 5 * math.sin(t * 5); n = (neck[0], neck[1] + 6)
            pen.curve(T((n[0] - 8, n[1])), T((n[0] - 26 - v * 18, n[1] + 22)), T((n[0] - 24 - 46 * clamp(abs(v)) + wob * .5, n[1] + 60 - 34 * clamp(abs(v)) + wob)), 15 * k, blend(acc, "#000000", .12))
            pen.line([T((n[0] - 17, n[1])), T((n[0] + 17, n[1]))], 18 * k, acc)
        if "bow" in A:
            for d in (-1, 1): pen.poly([T((neck[0], neck[1] + 5)), T((neck[0] + d * 22, neck[1] - 6)), T((neck[0] + d * 22, neck[1] + 17))], acc)
            pen.circle(*T((neck[0], neck[1] + 5)), 6 * k, blend(acc, "#000000", .2))
        F, ink = s.face(t), L.get("ink", "#20232B"); ox = 13 * abs(f)
        for d in (-1, 1):
            ex = ox + d * 14; pen.ellipse(*H(ex, -5), F["ew"] * k, F["eh"] * k, ink)
            pen.line([H(ex - 7, -5 - F["by"] + d * F["bt"] * .5), H(ex + 7, -5 - F["by"] - d * F["bt"] * .5)], 3.6 * k, ink)
        if F["mo"] > 1.2: pen.ellipse(*H(ox, 21), F["mw"] * .8 * k, F["mo"] * k, ink)
        else: pen.curve(H(ox - F["mw"], 19 - F["mc"] * .3), H(ox, 19 + F["mc"]), H(ox + F["mw"], 19 - F["mc"] * .3), 4 * k, ink)
        if "glasses" in A:
            for d in (-1, 1): pen.circle(*H(ox + d * 15, -5), 14 * k, None, acc, 4 * k)
            pen.line([H(ox - 29, -5), H(-44, -9)], 4 * k, acc)
        if "cap" in A:
            pen.poly([H(HEAD * 1.03 * math.cos(math.radians(g)), HEAD * 1.03 * math.sin(math.radians(g))) for g in range(203, 339, 6)], acc)
            pen.line([H(8, -21), H(70, -19)], 10 * k, blend(acc, "#000000", .15))
        if "hat" in A:
            pen.poly([H(-32, -40), H(-27, -90), H(27, -90), H(32, -40)], acc); pen.line([H(-56, -38), H(56, -38)], 10 * k, blend(acc, "#000000", .15))
        s.hand = arm("r", col, back); s.top = T((hd[0], hd[1] - HEAD))

# ---------- props ----------
def prop(pen, q, t, x, y, bg):
    k = key(q.get("scale", 1), t); c = q.get("color", "#FF8A1F"); n = q["kind"]; dk = blend(c, "#000000", .3); X = lambda a, b: (x + a * k, y + b * k)
    R = lambda a, b, d, e, col, r=0: pen.rect(*X(a, b), *X(d, e), col, r * k)
    if n == "box":
        o = key(q.get("open", 0), t); R(-60, -84, 60, 0, c, 6); R(-10, -84, 10, 0, dk)
        a = math.radians(-115 * o); pen.line([X(-62, -88), X(-62 + 124 * math.cos(a), -88 + 124 * math.sin(a))], 14 * k, dk)
        if o > .5:
            for g in (-70, -45, -20): r = 110 + 12 * math.sin(t * 9); a = math.radians(g); pen.line([X(20 + 60 * math.cos(a), -90 + 60 * math.sin(a)), X(20 + r * math.cos(a), -90 + r * math.sin(a))], 7 * k, "#FFD65A")
    elif n == "ball":
        pen.circle(*X(0, -34), 34 * k, c); a = x / (34 * k); pen.line([X(-24 * math.cos(a), -34 - 24 * math.sin(a)), X(24 * math.cos(a), -34 + 24 * math.sin(a))], 5 * k, dk)
    elif n == "tree":
        R(-14, -170, 14, 0, "#7A5236", 6); g = q.get("color", "#4E9A62"); [pen.circle(*X(a, b), r * k, g) for a, b, r in ((-52, -190, 58), (52, -190, 58), (0, -245, 74))]
    elif n == "house":
        R(-150, -200, 150, 0, c, 6); pen.poly([X(-180, -196), X(0, -330), X(180, -196)], dk); R(-34, -120, 34, 0, dk, 4); R(66, -150, 118, -98, "#FFE9A8", 4)
    elif n == "door":
        R(-84, -330, 84, 0, dk, 6); o = key(q.get("open", 0), t); R(-72, -318, 72, 0, blend(bg, "#000000", .5)); R(-72, -318, lerp(72, -48, o), 0, c, 4); pen.circle(*X(lerp(52, -56, o), -150), 7 * k, "#FFD65A")
    elif n == "chair": R(-50, -78, 50, -62, c, 5); R(-56, -170, -42, 0, dk, 4); R(36, -66, 48, 0, dk, 4)
    elif n == "table": R(-130, -126, 130, -106, c, 6); R(-112, -110, -96, 0, dk, 4); R(96, -110, 112, 0, dk, 4)
    elif n == "phone": R(-17, -32, 17, 32, "#11131A", 6); R(-13, -26, 13, 24, c, 3)
    elif n == "sign": R(-8, -150, 8, 0, "#7A5236", 3); R(-120, -260, 120, -140, c, 12); pen.text(*X(0, -200), q.get("text", ""), 44 * k, q.get("ink", "#FFFFFF"))
    elif n == "sun": pen.circle(x, y, 80 * k, q.get("color", "#FFD65A"))
    elif n == "moon": pen.circle(x, y, 66 * k, q.get("color", "#F3EBCF")); pen.circle(*X(28, -14), 58 * k, bg)
    elif n == "cloud": [pen.circle(*X(a, b), r * k, q.get("color", "#FFFFFF")) for a, b, r in ((-60, 0, 40), (0, -22, 56), (60, 0, 42))]
    elif n == "heart":
        pen.circle(*X(-17, -12), 20 * k, c); pen.circle(*X(17, -12), 20 * k, c); pen.poly([X(-35, -3), X(0, 38), X(35, -3), X(0, -14)], c)
    elif n == "star": pen.poly([X((40 if i % 2 == 0 else 17) * math.sin(i * math.pi / 5), -(40 if i % 2 == 0 else 17) * math.cos(i * math.pi / 5)) for i in range(10)], q.get("color", "#FFD65A"))
    elif n == "text": pen.text(x, y, q["text"], q.get("size", 90) * k, c)
    elif n == "coin": pen.circle(x, y, 26 * k, "#FFC93C"); pen.circle(x, y, 18 * k, None, "#C98A12", 4 * k)
    elif n == "rock": pen.poly([X(-52, 0), X(-40, -34), X(-8, -52), X(32, -40), X(54, 0)], q.get("color", "#8A8F9C"))
PROPS = "box ball tree house door chair table phone sign sun moon cloud heart star text coin rock".split()
THEMES = {"dark": ("#1E222D", "#3A4152"), "paper": ("#F6EFE0", "#CBBFA6"), "sky": ("#BFE3F5", "#6FB07F"),
          "night": ("#131A33", "#2E3A63"), "sunset": ("#F7B58A", "#A8604A"), "room": ("#E9D8C3", "#A98B6D")}

# ---------- story ----------
_movie = None
def _load(path):
    global _movie; _movie = Movie(path)
def _job(a): return _movie.frame(*a).tobytes()

class Movie:
    def __init__(s, path):
        global FONT
        s.path = os.path.abspath(path); s.dir = os.path.dirname(s.path); sys.path.insert(0, s.dir)
        st = s.st = runpy.run_path(path, init_globals={"key": key, "clamp": clamp, "lerp": lerp, "smooth": smooth})["STORY"]
        FONT = st.get("font") and s.file(st["font"]); s.W, s.H = st.get("size", (1080, 1920)); s.fps = st.get("fps", 30); s.scenes, T = [], 0
        for sc in st["scenes"]:
            th = sc.get("bg", "dark"); bg, gr = THEMES[th] if isinstance(th, str) else th
            acts = {n: Actor(n, {"bg": bg, **st["characters"][n]}, a, sc["dur"], s.W) for n, a in sc.get("actors", {}).items()}
            s.scenes.append((T, sc, acts, bg, gr)); T += sc["dur"]
        s.dur = T
    def file(s, f): return f if os.path.isabs(f) else os.path.join(s.dir, f)
    def frame(s, t, out=1.0, ss=2):
        T, sc, acts, bg, gr = next(q for q in reversed(s.scenes) if q[0] <= t + 1e-9); lt = min(t - T, sc["dur"]); W, H = s.W, s.H
        size = (round(W * out) // 2 * 2, round(H * out) // 2 * 2); img = Image.new("RGB", (size[0] * ss, size[1] * ss), rgb(bg)); k = out * ss
        cam = sc.get("camera"); g = sc.get("ground", H * .68)
        pen = Pen(img, k, W, H, (key([(c[0], c[1]) for c in cam], lt), key([(c[0], c[2]) for c in cam], lt), key([(c[0], c[3]) for c in cam], lt)) if cam else (1, None, None))
        pen.rect(-W, g + 8, 2 * W, 2 * H, blend(bg, gr, .45)); pen.rect(-W, g + 6, 2 * W, g + 12, gr)
        def props(layer):
            for q in sc.get("props", []):
                if q.get("layer", "back") != layer: continue
                a, b = q.get("show", (0, 1e9))
                if not a <= lt < b: continue
                if "draw" in q: q["draw"](pen, lt, g); continue
                if q["kind"] not in PROPS: sys.exit(f"Unknown prop '{q['kind']}'. Use: {' '.join(PROPS)} or 'draw': function(pen, t, ground)")
                if "held_by" in q: x, y = acts[q["held_by"]].hand; x += q.get("dx", 0); y += q.get("dy", 0)
                else: x, y = key(q.get("x", W / 2), lt), key(q.get("y", g), lt)
                prop(pen, q, lt, x, y, bg)
        props("back")
        for a in acts.values(): a.draw(pen, lt, g)
        props("front"); ui = Pen(img, k, W, H)
        for a in acts.values():
            for b, e, txt in a.spec.get("says", []):
                if b <= lt < e:
                    ls = wrap(txt, 40, 420); hh = 58 * len(ls) + 24; ww = max(font(40).getlength(shape(l)) for l in ls) + 48; X, Y = a.top
                    cx = min(max(X, ww / 2 + 30), W - ww / 2 - 30); cy = Y - 44 - hh / 2
                    pen.poly([(X - 16, cy + hh / 2 - 6), (X + 16, cy + hh / 2 - 6), (X, Y - 14)], "#FFFFFF"); pen.textbox(cx, cy, txt, 40, "#20232B", "#FFFFFF", 420)
        for b, e, txt in sc.get("captions", []):
            if b <= lt < e: ui.textbox(W / 2, sc.get("caption_y", H * .2), txt, s.st.get("caption_size", 58), "#FFFFFF", "#0E1016", W * .74)
        return img.resize(size, Image.LANCZOS)
    def check(s):
        warn = []
        for i, (T, sc, acts, *_ ) in enumerate(s.scenes, 1):
            for a in acts.values():
                for q in a.acts:
                    if q["t"] >= sc["dur"]: warn.append(f"scene {i}: {a.name} '{q['do']}' starts after the scene ends")
                    if q["x0"] != q["x1"] and q["dur"] > q["end"] - q["t"] + .05: warn.append(f"scene {i}: {a.name} '{q['do']}' at {q['t']}s needs {q['dur']:.1f}s but is cut after {q['end'] - q['t']:.1f}s")
            for b, e, txt in sc.get("captions", []):
                if e > sc["dur"] + .01: warn.append(f"scene {i}: caption ends after the scene: {txt}")
                if len(txt.split()) / max(.1, e - b) > 3.6: warn.append(f"scene {i}: caption too fast to read: {txt}")
        print(f"{len(s.scenes)} scenes, {s.dur:.1f}s, {s.W}x{s.H}"); print("\n".join("WARNING " + w for w in warn) or "OK: no problems found")
    def sfx(s, path):
        R = 44100; buf = array.array("f", bytes(4 * int(R * (s.dur + .1)))); rnd = random.Random(1)
        def add(t, n):
            if n not in SFX: sys.exit(f"Unknown sfx '{n}'. Use: {' '.join(SFX)}")
            d, f = SFX[n]; o = int(t * R)
            for i in range(int(d * R)):
                if o + i < len(buf): buf[o + i] += f(i / R, i / R / d, rnd)
        for T, sc, acts, *_ in s.scenes:
            for t, n in sc.get("sfx", []): add(T + t, n)
            for a in acts.values():
                for q in a.acts:
                    if q["do"] in ("walk", "run", "back") and s.st.get("footsteps", True):
                        n = max(1, round(abs(q["x1"] - q["x0"]) / a.look["scale"] / {"walk": 80, "run": 125, "back": 45}[q["do"]]))
                        for i in range(1, n + 1):
                            tt = q["dur"] * i / n
                            if q["t"] + tt <= q["end"] and 0 < Actor.pos(q, q["t"] + tt) < s.W: add(T + q["t"] + tt, "step")
        with wave.open(path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(array.array("h", (int(clamp(v, -1, 1) * 32000) for v in buf)).tobytes())
    def render(s, path, out, ss):
        n = round(s.dur * s.fps); w, h = s.frame(0, out, 1).size; tmp = tempfile.mkdtemp(); wav = os.path.join(tmp, "sfx.wav"); s.sfx(wav)
        cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(s.fps), "-i", "-", "-i", wav]
        fl, mixin = "[1:a]volume=0.8[a1]", "[a1]"
        for i, (n_, vol) in enumerate((("voice", 1.0), ("music", .14)), 2):
            if s.st.get(n_):
                f = s.file(s.st[n_]); j = cmd.count("-i")
                if not os.path.exists(f): sys.exit(f"{n_} file not found: {f}")
                cmd += (["-stream_loop", "-1"] if n_ == "music" else []) + ["-i", f]; fl += f";[{j}:a]volume={vol}[a{j}]"; mixin += f"[a{j}]"
        fl += f";{mixin}amix=inputs={mixin.count('[')}:duration=first:normalize=0,alimiter=limit=0.95[a]"
        cmd += ["-filter_complex", fl, "-map", "0:v", "-map", "[a]", "-t", f"{s.dur:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", path]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        jobs = max(1, min(6, (os.cpu_count() or 2) // 2))       # leave half the CPU free
        with cf.ProcessPoolExecutor(jobs, initializer=_load, initargs=(s.path,)) as pool:
            for a in range(0, n, 60):                             # small batches keep memory low
                for fr in pool.map(_job, [(i / s.fps, out, ss) for i in range(a, min(n, a + 60))], chunksize=4): p.stdin.write(fr)
                print(f"{100 * min(n, a + 60) // n}%", flush=True)
        p.stdin.close()
        if p.wait(): sys.exit("ffmpeg failed")
        os.remove(wav); os.rmdir(tmp); print("saved", path)
    def sheet(s, path, n=12):
        fr = []
        for i in range(n):
            t = s.dur * (i + .5) / n; f = s.frame(t, 300 / s.W, 2); ImageDraw.Draw(f).text((6, 4), f"{t:.1f}s", fill=(255, 60, 60), font=font(18)); fr.append(f)
        w, h = fr[0].size; c = 6 if h > w else 3; o = Image.new("RGB", (w * c, h * -(-n // c)))
        for i, f in enumerate(fr): o.paste(f, (i % c * w, i // c * h))
        o.save(path); print("saved", path)
    def character(s, path):
        cells = [("idle", "neutral"), ("walk", "happy"), ("run", "scared"), ("wave", "laugh"), ("think", "curious"), ("surprised", "surprised"), ("angry", "angry"), ("sad", "sad"), ("sit", "sleepy"), ("cheer", "laugh")]
        names = list(s.st["characters"]); o = Image.new("RGB", (300 * 5, 420 * 2 * len(names)), rgb(THEMES["dark"][0]))
        for r, nm in enumerate(names):
            for i, (a, f) in enumerate(cells):
                img = Image.new("RGB", (600, 840), rgb(THEMES["dark"][0])); mv = a in ("walk", "run")
                act = Actor(nm, {**s.st["characters"][nm], "scale": .95}, {"x": 150 - (100 if mv else 0), "actions": [(0, a, {"to": 250, "dur": 1} if mv else {})], "faces": [(0, f)]}, 2, 300)
                act.draw(Pen(img, 2, 300, 420), .56 if mv else 1.3, 370); o.paste(img.resize((300, 420), Image.LANCZOS), (i % 5 * 300, (r * 2 + i // 5) * 420))
        o.save(path); print("saved", path)

_n = lambda r: r.uniform(-1, 1)
SFX = {"step": (.05, lambda t, u, r: .10 * _n(r) * (1 - u) ** 3 + .16 * math.sin(2 * math.pi * 95 * t) * (1 - u) ** 2),
       "pop": (.12, lambda t, u, r: .45 * math.sin(2 * math.pi * (420 + 900 * t / .12) * t) * (1 - u) ** 2),
       "boing": (.45, lambda t, u, r: .35 * math.sin(2 * math.pi * 170 * t + 9 * math.sin(2 * math.pi * 9 * t)) * (1 - u) ** 1.5),
       "whoosh": (.35, lambda t, u, r: .16 * _n(r) * math.sin(math.pi * u) ** 2),
       "ding": (.9, lambda t, u, r: .25 * (math.sin(2 * math.pi * 1320 * t) + .5 * math.sin(2 * math.pi * 1980 * t)) * math.exp(-5 * t)),
       "thud": (.25, lambda t, u, r: .6 * math.sin(2 * math.pi * (75 - 90 * t) * t) * (1 - u) ** 2 + .08 * _n(r) * (1 - u) ** 6)}

if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    cmd, path = sys.argv[1:]; m = Movie(path); base = os.path.join(m.dir, os.path.splitext(os.path.basename(path))[0])
    if cmd == "check": m.check()
    elif cmd == "character": m.character(base + "_character.png")
    elif cmd == "sheet": m.check(); m.sheet(base + "_sheet.png")
    elif cmd == "draft": m.check(); m.render(base + "_draft.mp4", .5, 1)
    elif cmd == "final": m.check(); m.render(base + "_final.mp4", 1, 2)
    else: sys.exit(__doc__)
