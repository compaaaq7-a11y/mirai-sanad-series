"""«من جدّ وجد» — فيلم سينمائي ملهم (1:45، 30 إطاراً/ث). البطل التركوازي يتعلّم الكونغ فو:
فشل وسقوط ← مونتاج تدريب ← مرور الأيام ← نزال بالمراوغة والدفاع ← القمة عند الشروق.
python3 render.py --still 3,12.5 | --frames A B | --events"""
import sys, os, json, math, random, subprocess
from hero import figure, foe, POSES, mix, TEAL, GOLD, LEG_W
import world as Wd
from world import W, H

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/kungfu"
FPS, DUR = 30, 105.0
GY = 880                                   # خط الأرض


# ---------------------------------------------------------------- أدوات الحركة (بلا حركة خطية)
def clamp(u, a=0.0, b=1.0):
    return max(a, min(b, u))


def sm(u):
    u = clamp(u); return u * u * (3 - 2 * u)


def eio(u):
    u = clamp(u); return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def eout(u):
    u = clamp(u); return 1 - (1 - u) ** 3


def spring(u):
    u = clamp(u, 0, 3); return 1 - math.exp(-6 * u) * math.cos(9 * u)


def rng(t, a, b, f=sm):
    return f(clamp((t - a) / (b - a))) if b > a else float(t >= a)


def lerp(a, b, u):
    if isinstance(a, tuple):
        return tuple(lerp(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


def kf(t, keys, f=eio):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, f((t - t0) / (t1 - t0)) if t1 > t0 else 1)
    return keys[-1][1]


def ptrack(t, keys):
    """مسار وضعيات: [(زمن، اسم أو dict)] بمزج ناعم."""
    def get(v):
        return POSES[v] if isinstance(v, str) else v
    if t <= keys[0][0]:
        return mix(get(keys[0][1]), get(keys[0][1]), 0)
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return mix(get(a), get(b), eio((t - t0) / (t1 - t0)) if t1 > t0 else 1)
    return mix(get(keys[-1][1]), get(keys[-1][1]), 0)


def hero(x, pose, t, air=0.0, rot=0.0, k=1.2, flip=False, gy=GY, wind=0.0, who="hero", lie=0.0):
    """يرسم الشخصية واقفة على الأرض تلقائياً (أدنى قدم على gy) + air للارتفاع + rot دوران حول القدمين."""
    g, info = (figure(pose, t, wind=wind) if who == "hero" else foe(pose, t))
    foot = max(info["foot_l"][1], info["foot_r"][1]) + LEG_W / 2
    sx = -1 if flip else 1
    y = gy - foot * k - 30 * lie * k - air
    tr = f'translate({x:.1f},{y:.1f}) rotate({rot:.1f} 0 {foot * k:.1f}) scale({sx * k:.3f},{k:.3f})'
    return f'<g transform="{tr}">{g}</g>', info


def shadow(x, k=1.0, air=0.0, gy=GY):
    s = 1 / (1 + air / 200)
    return f'<ellipse cx="{x:.0f}" cy="{gy + 4}" rx="{70 * k * s:.0f}" ry="{12 * k * s:.0f}" fill="#000" opacity="{0.25 * s:.2f}"/>'


def dust(x, y, t, t0, n=6, big=1.0):
    u = (t - t0) / 0.9
    if not 0 <= u <= 1:
        return ""
    o = ""
    for i in range(n):
        a = math.pi * (0.1 + 0.8 * i / (n - 1))
        r = 20 + 90 * eout(u) * big
        o += (f'<circle cx="{x + r * math.cos(a) * (1 if i % 2 else -1):.0f}" cy="{y - r * math.sin(a) * 0.35:.0f}" '
              f'r="{(14 + 24 * u) * big:.0f}" fill="#E9DCC4" opacity="{0.55 * (1 - u):.2f}"/>')
    return o


def flash(x, y, t, t0, r=90):
    u = (t - t0) / 0.35
    if not 0 <= u <= 1:
        return ""
    o = f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * (0.4 + eout(u)):.0f}" fill="none" stroke="{GOLD}" stroke-width="{10 * (1 - u):.1f}" opacity="{1 - u:.2f}"/>'
    for i in range(8):
        a = i * math.pi / 4 + 0.3
        r1, r2 = r * (0.5 + u), r * (0.9 + 1.2 * u)
        o += (f'<line x1="{x + r1 * math.cos(a):.0f}" y1="{y + r1 * math.sin(a):.0f}" x2="{x + r2 * math.cos(a):.0f}" y2="{y + r2 * math.sin(a):.0f}" '
              f'stroke="#FFF3C8" stroke-width="6" stroke-linecap="round" opacity="{1 - u:.2f}"/>')
    return o


def speedlines(t, y0, y1, op):
    if op <= 0:
        return ""
    rnd = random.Random(int(t * 30))
    o = ""
    for i in range(14):
        y = rnd.uniform(y0, y1); x = rnd.uniform(-200, W); L = rnd.uniform(120, 420)
        o += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + L:.0f}" y2="{y:.0f}" stroke="#FFF" stroke-width="3" opacity="{op * rnd.uniform(0.2, 0.6):.2f}"/>'
    return o


# ---------------------------------------------------------------- الكاميرا والطبقات
def layer(content, cam, par=1.0):
    cx, cy, z = cam
    zl = 1 + (z - 1) * par
    ox, oy = cx * par + 960 * (1 - par), cy * par + 540 * (1 - par)
    return f'<g transform="translate(960,540) scale({zl:.4f}) translate({-ox:.1f},{-oy:.1f})">{content}</g>'


def treeline(p, y, s, seed, col, x0=-1500, x1=4500, step=230):
    rnd = random.Random(seed); o = ""
    x = x0
    i = 0
    while x < x1:
        o += Wd.pine(x + rnd.randint(-50, 50), y, s * (0.8 + rnd.random() * 0.4), col, seed + i)
        x += step; i += 1
    return o


def mtn(p, y0, seed, col, amp, x0=-1500, x1=4500):
    rnd = random.Random(seed)
    o = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{H}" fill="{col}"/>'
    x = x0
    while x < x1:
        w = rnd.randint(110, 230); h = rnd.randint(int(amp * 0.5), amp + 80); top = y0 - h
        o += (f'<path d="M{x},{y0 + 2} C{x + w * 0.05:.0f},{top + h * 0.35:.0f} {x + w * 0.15:.0f},{top:.0f} {x + w * 0.5:.0f},{top:.0f} '
              f'C{x + w * 0.85:.0f},{top:.0f} {x + w * 0.95:.0f},{top + h * 0.35:.0f} {x + w},{y0 + 2}Z" fill="{col}"/>')
        x += int(w * rnd.uniform(0.55, 0.9))
    return o


def lantern(x, y, glow):
    return (f'<line x1="{x}" y1="{y - 40}" x2="{x}" y2="{y - 18}" stroke="#2A1E1A" stroke-width="3"/>'
            f'<circle cx="{x}" cy="{y + 10}" r="{90 * glow:.0f}" fill="#FFB347" opacity="{0.25 * glow:.2f}"/>'
            f'<ellipse cx="{x}" cy="{y + 10}" rx="24" ry="30" fill="{Wd.lerpc("#7A2420", "#FF8A3D", glow)}"/>'
            f'<rect x="{x - 14}" y="{y - 22}" width="28" height="6" fill="#2A1E1A"/><rect x="{x - 14}" y="{y + 38}" width="28" height="6" fill="#2A1E1A"/>')


def tod_at(t):
    """لوحة الألوان حسب الزمن: فجر ← نهار ← غروب ← ليل ← شروق ← نهار ذهبي ← شروق القمة."""
    keys = [(0, "predawn"), (9, "dawn"), (30, "dawn"), (44, "day"), (50, "sunset"), (54, "sunset"), (56.5, "night"),
            (59.5, "night"), (62.5, "sunrise"), (64.0, "sunset"), (90, "sunset"), (90.01, "sunrise")]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= t < t1:
            return Wd.pal(a, b, sm((t - t0) / (t1 - t0)) if b != a else 0)
    return Wd.pal(keys[-1][1])


def sun_pos(t):
    if t < 50:
        return (1380, kf(t, [(0, 720), (10, 600), (44, 300), (50, 520)]), 46)
    if t < 56:
        return (1380, kf(t, [(50, 520), (56, 820)]), 52)
    if t < 59:
        return None
    if t < 64:
        return (500, kf(t, [(59, 820), (64, 560)]), 52)
    if t < 90:
        return (1500, 520, 50)
    return (1180, kf(t, [(90, 660), (105, 560)]), 60)


def courtyard_bg(t, p, cam, extra_far="", night=0.0):
    f = layer(mtn(p, 640, 3, p[3], 200), cam, 0.08) + layer(Wd.mist(p, 600, 220, 0.8, t), cam, 0.1)
    f += layer(treeline(p, 770, 0.9, 5, Wd.lerpc(p[3], "#1C2438", 0.45)), cam, 0.35)
    f += layer(Wd.mist(p, 730, 180, 0.6, t, 14), cam, 0.4)
    gl = night
    mid = Wd.gate(960, 820, 1.0)
    if gl > 0:
        mid += lantern(760, 600, gl) + lantern(1160, 600, gl)
    mid += (f'<rect x="-3000" y="820" width="9000" height="400" fill="{p[4]}"/>'
            f'<rect x="-3000" y="820" width="9000" height="6" fill="#000" opacity="0.18"/>')
    for i in range(-30, 60):
        mid += f'<line x1="{i * 140}" y1="820" x2="{i * 140 + (i * 140 - 960) * 0.6:.0f}" y2="1200" stroke="#000" stroke-opacity="0.10" stroke-width="2"/>'
    for yy in (850, 900, 980, 1090):
        mid += f'<line x1="-3000" y1="{yy}" x2="6000" y2="{yy}" stroke="#000" stroke-opacity="0.09" stroke-width="2"/>'
    return f + extra_far, mid


# ---------------------------------------------------------------- المشاهد
def s1(t):
    """الفجر: الساحة في الضباب، البطل يدخل ويقف."""
    p = tod_at(t)
    cam = kf(t, [(0, (960, 520, 1.0)), (10, (880, 640, 1.3))], sm)
    far, mid = courtyard_bg(t, p, cam)
    mid += Wd.dummy(1500, 860, 1.0) + Wd.stump(380, 900, 90) + Wd.stump(470, 900, 120)
    x = kf(t, [(1.5, -200.0), (6.5, 860.0)], eout)
    walk = 1.5 < t < 6.5
    ph = t * 7
    if walk:
        pose = mix(POSES["stand"], {"hl": (28 * math.sin(ph), -20 * max(0, -math.sin(ph))), "hr": (-28 * math.sin(ph), -20 * max(0, math.sin(ph))),
                                    "al": (-20 * math.sin(ph), 20), "ar": (20 * math.sin(ph), 20), "lean": 4}, 1)
    else:
        pose = ptrack(t, [(6.5, "stand"), (7.4, "bow"), (8.3, "stand"), (9.2, "stance")])
    g, _ = hero(x, pose, t)
    mid += shadow(x) + g
    fg = Wd.mist(p, 1000, 120, 0.3, t, 30)
    return far + layer(mid, cam) + layer(fg, cam, 1.2), cam


def s2(t):
    """محاولات فاشلة: ركلة فسقوط بطيء، نهوض، قفزة فسقوط، يد على الأرض، نهوض متعب."""
    p = tod_at(t)
    x = 860
    rot, lie, air = 0.0, 0.0, 0.0
    if t < 14.6:
        pose = ptrack(t, [(10, "stance"), (11.0, "kick"), (11.6, "kick"), (12.4, FLAIL), (13.4, LIE)])
        rot = -88 * rng(t, 11.7, 13.4, lambda u: u * u)
        lie = rng(t, 12.8, 13.4)
        x = kf(t, [(11.6, 860.0), (13.4, 820.0)])
    elif t < 16.6:
        pose = ptrack(t, [(14.6, LIE), (15.4, "crouch"), (16.6, "stance")])
        rot = -88 * (1 - rng(t, 14.6, 15.6)); lie = 1 - rng(t, 14.6, 15.4); x = 820
    elif t < 20.4:
        pose = ptrack(t, [(16.6, "stance"), (17.2, "crouch"), (17.6, "jump"), (18.4, "kick"), (18.9, FLAIL), (19.8, LIE)])
        air = 220 * math.sin(math.pi * rng(t, 17.5, 19.3, lambda u: u))
        rot = -88 * rng(t, 18.6, 19.8, lambda u: u * u); lie = rng(t, 19.3, 19.8)
        x = kf(t, [(17.4, 820.0), (19.3, 940.0)])
    elif t < 22.0:
        pose = ptrack(t, [(20.4, LIE), (21.0, LIE), (21.8, PUSH)]); rot = -88; lie = 1; x = 940
    else:
        pose = ptrack(t, [(22.0, PUSH), (22.8, "crouch"), (23.6, "tired")])
        rot = -88 * (1 - rng(t, 22.0, 22.9)); lie = 1 - rng(t, 22.0, 22.6); x = 940
    if t > 20:
        pose = dict(pose); pose["sweat"] = 1.0
    cam = kf(t, [(10, (860, 820, 2.1)), (11.2, (860, 760, 1.6)), (12.0, (840, 650, 1.25)), (14.6, (840, 640, 1.2)),
                 (16.6, (860, 640, 1.15)), (18.0, (880, 560, 1.05)), (20.0, (920, 700, 1.4)),
                 (20.6, (820, 800, 2.0)), (21.9, (840, 790, 1.9)), (22.2, (940, 680, 1.4)), (24, (940, 650, 1.3))], eio)
    far, mid = courtyard_bg(t, p, cam)
    mid += Wd.dummy(1500, 860, 1.0) + Wd.stump(380, 900, 90) + Wd.stump(470, 900, 120)
    g, info = hero(x, pose, t, air=air, rot=rot, lie=lie)
    mid += shadow(x, air=air) + g
    mid += dust(780, GY, t, 13.35, big=1.1) + dust(900, GY, t, 19.75, big=1.2)
    mid += dust(860, GY, t, 21.4, 4, 0.5)
    return far + layer(mid, cam) + layer(Wd.mist(p, 1000, 120, 0.25, t, 30), cam, 1.2), cam


FLAIL = {"lean": -10, "hl": (70, -30), "hr": (20, -20), "al": (160, 20), "ar": (130, 30), "head": (-4, 0)}
LIE = {"lean": 0, "hl": (6, 0), "hr": (-4, 0), "al": (165, 0), "ar": (150, 10)}
PUSH = {"lean": 0, "hl": (30, -40), "hr": (-4, 0), "al": (95, 60), "ar": (150, 10)}


def run_pose(t, speed=9.0, lean=18):
    ph = t * speed
    return {"lean": lean, "hl": (55 * math.sin(ph) + 10, -70 * max(0.2, -math.sin(ph) + 0.4)), "hr": (-55 * math.sin(ph) + 10, -70 * max(0.2, math.sin(ph) + 0.4)),
            "al": (-50 * math.sin(ph) + 10, 80), "ar": (50 * math.sin(ph) + 10, 80), "head": (0, 0)}


HURDLES = (900, 1500, 2100)


def s3(t):
    """مونتاج التدريب بلقطات قصيرة."""
    p = tod_at(t)
    sweat = 0.8
    if t < 29:                     # أ) الحواجز
        tt = t - 24
        x = kf(tt, [(0, 300.0), (5, 2500.0)], lambda u: u)
        air = 0.0
        for hx in HURDLES:
            d = (x - hx) / 150
            if -1 < d < 1:
                air = max(air, 160 * math.cos(d * math.pi / 2))
        pose = run_pose(t) if air < 20 else mix(POSES["jump"], POSES["kick"], 0.2)
        cam = (x + 120, 640, 1.15)
        far, mid = courtyard_bg(t, p, cam)
        for hx in HURDLES:
            mid += Wd.hurdle(hx, GY, 1.2)
        g, _ = hero(x, dict(pose, sweat=sweat), t, air=air)
        mid += shadow(x, air=air) + g
        return far + layer(mid, cam) + speedlines(t, 300, 900, 0.3), cam
    if t < 33.5:                   # ب) الركض: لقطة قريبة للقدمين ثم واسعة
        tt = t - 29
        x = 400 + 700 * tt
        z = kf(tt, [(0, 2.4), (1.8, 2.4), (2.6, 1.1)])
        cy = kf(tt, [(0, 820.0), (1.8, 820.0), (2.6, 620.0)])
        cam = (x + 60, cy, z)
        far, mid = courtyard_bg(t, p, cam)
        g, _ = hero(x, dict(run_pose(t, 12, 24), sweat=sweat), t)
        mid += shadow(x) + g + dust(x - 60, GY, t, 29 + math.floor(tt * 3) / 3, 3, 0.4)
        return far + layer(mid, cam) + speedlines(t, 200, 1000, 0.55), cam
    if t < 38.5:                   # ج) تفادي الأكياس المتأرجحة
        tt = t - 33.5
        a1 = 48 * math.sin(tt * 2.6); a2 = 48 * math.sin(tt * 2.6 + 2.1)
        hit = 0.8 < tt < 1.4
        pose = ptrack(tt, [(0, "guard"), (0.7, "guard"), (1.0, "dodge"), (1.5, "guard"), (2.2, "dodge"), (2.8, "guard"),
                           (3.3, "crouch"), (3.9, "guard"), (4.4, "dodge"), (5.0, "guard")])
        x = 960 + (-60 * rng(tt, 0.9, 1.2) * (1 - rng(tt, 1.4, 2.0)))
        cam = kf(tt, [(0, (960, 600, 1.35)), (5, (960, 640, 1.5))])
        far, mid = courtyard_bg(t, p, cam)
        mid += Wd.bag(1040, 300, a1, 1.0) + Wd.bag(860, 300, a2, 1.0)
        g, _ = hero(x, dict(pose, sweat=sweat), t, rot=-18 * (rng(tt, 0.9, 1.1) * (1 - rng(tt, 1.2, 1.6))))
        mid += shadow(x) + g + flash(920, 640, t, 34.4, 70)
        return far + layer(mid, cam), cam
    if t < 43.5:                   # د) اللكمات على الدمية: قريبة للقبضات
        tt = t - 38.5
        sp = 1.6 + 1.6 * tt / 5
        ph = (tt * sp) % 1
        side = int(tt * sp) % 2
        ext = math.sin(math.pi * ph) ** 0.6
        base = POSES["guard"]
        pose = dict(mix(base, POSES["punch"], ext))
        if side:
            pose["al"], pose["ar"] = mix(base, POSES["guard"], 0)["al"], (lerp(35, 88, ext), lerp(110, 0, ext))
        pose["sweat"] = sweat
        x = 1330
        cam = kf(tt, [(0, (1420, 640, 2.0)), (2.6, (1420, 640, 2.0)), (3.4, (1380, 620, 1.3)), (5, (1380, 620, 1.3))])
        far, mid = courtyard_bg(t, p, cam)
        mid += Wd.dummy(1500, 880, 1.0, arm=4 * ext)
        g, _ = hero(x, pose, t)
        mid += shadow(x) + g
        hits = [38.5 + (i + 0.5) / sp for i in range(12)]
        for h in hits:
            mid += flash(1470, 620, t, h, 34)
        return far + layer(mid, cam), cam
    if t < 48:                     # هـ) الركلات العالية: واسعة
        tt = t - 43.5
        pose = ptrack(tt, [(0, "stance"), (0.5, "kick"), (0.9, "stance"), (1.4, "kick"), (1.8, "stance"), (2.2, "crouch"),
                           (2.6, "jump"), (3.2, "kick"), (3.8, "stance"), (4.5, "guard")])
        air = 200 * math.sin(math.pi * rng(tt, 2.4, 3.6, lambda u: u))
        cam = kf(tt, [(0, (960, 600, 1.2)), (4.5, (960, 560, 1.05))])
        far, mid = courtyard_bg(t, p, cam)
        mid += Wd.dummy(1500, 860, 1.0) + Wd.stump(380, 900, 90)
        g, _ = hero(860, dict(pose, sweat=sweat), t, air=air, rot=-360 * rng(tt, 2.6, 3.4) if 2.6 < tt < 3.4 else 0)
        mid += shadow(860, air=air) + g + dust(860, GY, t, 47.1, 5, 0.6)
        return far + layer(mid, cam), cam
    tt = t - 48                    # و) التوازن فوق الجذوع
    wob = 14 * math.sin(tt * 5) * (1 - rng(tt, 0.5, 3.0))
    pose = dict(POSES["balance"]); pose["lean"] = wob; pose["sweat"] = 0.6
    cam = kf(tt, [(0, (560, 470, 1.45)), (4, (560, 450, 1.3))])
    far, mid = courtyard_bg(t, p, cam)
    for i, (sx, h) in enumerate(((380, 120), (470, 200), (560, 280), (650, 200), (740, 120))):
        mid += Wd.stump(sx, 900, h)
    g, _ = hero(560, pose, t, gy=900 - 280 - 9)
    mid += g
    return far + layer(mid, cam), cam


def s4(t):
    """مرور الأيام: نهار ← غروب ← ليل بالفوانيس ← شروق؛ الحركات تصبح أسرع."""
    p = tod_at(t)
    tt = t - 52
    night = rng(t, 54.5, 56) * (1 - rng(t, 60, 62))
    cam = kf(tt, [(0, (960, 560, 1.0)), (12, (960, 600, 1.12))])
    far, mid = courtyard_bg(t, p, cam, night=night)
    stars = night
    far = Wd.sky(p, sun_pos(t), stars, t)[0:0] + far
    mid += Wd.dummy(1500, 860, 1.0) + Wd.stump(380, 900, 90) + Wd.stump(470, 900, 120)
    seq = ["guard", "punch", "guard", "kick", "stance", "jump", "kick", "guard", "dodge", "punch", "kick", "guard"]
    sp = 1.2 + 2.2 * rng(tt, 0, 12)            # تسارع
    ph = tt * sp
    i = int(ph) % len(seq); u = ph - int(ph)
    pose = mix(POSES[seq[i]], POSES[seq[(i + 1) % len(seq)]], eio(u))
    air = 140 * math.sin(math.pi * u) if seq[(i + 1) % len(seq)] == "jump" or seq[i] == "jump" else 0
    # أثر حركة (نسخ شفافة سابقة)
    for j, lag in enumerate((0.12, 0.06)):
        ph2 = max(0, (tt - lag) * sp); i2 = int(ph2) % len(seq); u2 = ph2 - int(ph2)
        g2, _ = hero(960, mix(POSES[seq[i2]], POSES[seq[(i2 + 1) % len(seq)]], eio(u2)), t)
        mid += f'<g opacity="{0.12 + 0.08 * j:.2f}">{g2}</g>'
    g, _ = hero(960, pose, t, air=air)
    mid += shadow(960, air=air) + g
    return far + layer(mid, cam) + layer(Wd.mist(p, 1000, 120, 0.25, t, 30), cam, 1.2), cam


def arena_bg(t, p, cam):
    f = layer(mtn(p, 660, 21, p[3], 260), cam, 0.08) + layer(Wd.mist(p, 640, 240, 0.8, t, 10), cam, 0.1)
    f += layer(mtn(p, 760, 23, Wd.lerpc(p[3], "#2B2F45", 0.4), 140), cam, 0.25) + layer(Wd.mist(p, 760, 200, 0.6, t, 16), cam, 0.3)
    mid = (f'<rect x="-3000" y="840" width="9000" height="400" fill="{Wd.lerpc(p[4], "#C9A46A", 0.35)}"/>'
           f'<ellipse cx="960" cy="905" rx="760" ry="70" fill="#000" opacity="0.07"/>')
    for x in (180, 1740):     # رايتان على الأطراف
        wv = 12 * math.sin(t * 3 + x)
        mid += (f'<rect x="{x - 5}" y="460" width="10" height="400" fill="#3A2A20"/>'
                f'<path d="M{x + 5},470 q60,{wv:.0f} 120,0 l0,140 q-60,{-wv:.0f} -120,0Z" fill="#9B3128"/>'
                f'<circle cx="{x + 65}" cy="540" r="26" fill="{GOLD}" opacity="0.85"/>')
    return f, mid


def s5(t):
    """النزال: مراوغة وقفز ودفاع، الخصم يختلّ ويسقط، ثم مساعدة وانحناءة."""
    p = tod_at(t)
    tt = t - 64
    gy = 900
    # مواقع ووضعيات البطل والخصم
    hx = kf(tt, [(0, 640.0), (10, 640.0), (11.5, 760.0), (13.5, 1180.0), (15, 1200.0), (17, 1150.0), (20.5, 1180.0), (22, 1080.0), (26, 1080.0)])
    fx = kf(tt, [(0, 1320.0), (3, 1180.0), (4.5, 860.0), (5.5, 900.0), (7.4, 820.0), (8, 860.0), (10.5, 900.0), (12.8, 600.0), (13.8, 560.0),
                 (15.5, 760.0), (16.3, 960.0), (17.2, 940.0), (18.4, 900.0), (19.3, 1000.0), (20.6, 860.0), (26, 860.0)])
    hpose = ptrack(tt, [(0, "stand"), (1.2, "guard"), (4.2, "guard"), (4.8, "dodge"), (5.6, "guard"), (6.8, "crouch"), (7.2, "jump"),
                        (8.2, "jump"), (8.7, "guard"), (10.5, "guard"), (11.5, "run"), (13.5, "run"), (14.2, "guard"), (16.0, "guard"),
                        (16.4, "dodge"), (17.0, "guard"), (18.5, "guard"), (19.0, "crouch"), (19.6, "guard"), (21.4, "stand"),
                        (22.0, {"lean": 30, "al": (80, 10), "ar": (10, 0)}), (23.4, {"lean": 30, "al": (80, 10), "ar": (10, 0)}), (24.2, "bow"), (25.5, "bow")])
    hair = 230 * math.sin(math.pi * rng(tt, 7.0, 8.6, lambda u: u))
    fpose = ptrack(tt, [(0, "guard"), (3.6, "guard"), (4.4, "punch"), (5.2, "guard"), (6.6, "crouch"),
                        (7.3, {"lean": 30, "hl": (90, -40), "hr": (-60, -30), "al": (60, 90), "ar": (-60, 40)}), (8.4, "guard"),
                        (10.5, "guard"), (11.3, "run"), (12.6, "run"), (13.4, FLAIL), (14.6, "guard"), (15.8, "guard"),
                        (16.3, "punch"), (17.2, "guard"), (18.4, "guard"), (19.2, "kick"), (19.8, FLAIL), (20.4, LIE), (21.6, LIE),
                        (22.4, "stand"), (23.4, "stand"), (24.2, "bow"), (25.5, "bow")])
    frot = -30 * rng(tt, 12.8, 13.3) * (1 - rng(tt, 13.6, 14.4)) - 88 * rng(tt, 19.5, 20.4, lambda u: u * u) * (1 - rng(tt, 21.6, 23.2))
    flie = rng(tt, 20.0, 20.4) * (1 - rng(tt, 21.6, 22.6))
    cam = kf(tt, [(0, (980, 560, 1.0)), (3, (960, 620, 1.2)), (4.4, (820, 640, 1.6)), (5.8, (820, 640, 1.3)), (7.0, (720, 560, 1.15)),
                  (8.6, (720, 560, 1.1)), (10.5, (900, 600, 1.05)), (13.8, (900, 600, 1.0)), (16.2, (1080, 600, 1.5)), (17.2, (1080, 620, 1.35)),
                  (19.0, (1060, 620, 1.3)), (20.5, (1000, 660, 1.2)), (22.0, (980, 640, 1.35)), (26, (980, 600, 1.15))])
    far, mid = arena_bg(t, p, cam)
    fg, _ = hero(fx, fpose, t, rot=frot, k=1.55, flip=True, gy=gy, who="foe", lie=flie)
    hg, _ = hero(hx, hpose, t, air=hair, flip=hx > fx + 40, gy=gy, wind=0.4)
    mid += shadow(fx, 1.55, gy=gy) + shadow(hx, air=hair, gy=gy) + fg + hg
    mid += flash(hx + 40, 640, t, 64 + 16.4, 80) + dust(fx - 120, gy, t, 64 + 13.4) + dust(fx - 150, gy, t, 64 + 20.3, big=1.3)
    mid += dust(hx, gy, t, 64 + 8.6, 5, 0.6)
    return far + layer(mid, cam), cam


def s6(t):
    """القمة عند الشروق والعبارة."""
    p = tod_at(t)
    tt = t - 90
    cam = kf(tt, [(0, (900, 520, 1.7)), (8, (930, 540, 1.15)), (15, (960, 540, 1.0))], eio)
    f = layer(mtn(p, 700, 8, "#6E79A0", 240), cam, 0.06) + layer(Wd.mist(p, 700, 260, 0.9, t, 8), cam, 0.08)
    f += layer(mtn(p, 820, 11, "#454E73", 160), cam, 0.2) + layer(Wd.mist(p, 840, 200, 0.6, t, 12), cam, 0.25)
    pose = ptrack(tt, [(0, "stand"), (2.5, "stand"), (3.6, "hero"), (15, "hero")])
    g, _ = hero(900, pose, t, gy=772, wind=1.0)
    mid = Wd.peak(p, 900, 760) + g
    # أوراق/ذرات تحملها الريح
    rnd = random.Random(3)
    for i in range(18):
        x = (rnd.uniform(0, 2400) - tt * rnd.uniform(140, 260)) % 2400 - 240
        y = rnd.uniform(200, 900) + 20 * math.sin(tt * 2 + i)
        mid += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="7" ry="3" fill="{GOLD}" opacity="0.5" transform="rotate({tt * 90 + i * 20:.0f} {x:.0f} {y:.0f})"/>'
    txt = ""
    u = rng(tt, 8.6, 10.0)
    if u > 0:
        txt = (f'<g opacity="{u:.2f}" transform="translate(0,{12 * (1 - u):.1f})"><text x="960" y="250" font-family="DejaVu Sans" font-weight="bold" font-size="76" '
               'fill="#FFF3D6" stroke="#000" stroke-opacity="0.35" stroke-width="6" paint-order="stroke" text-anchor="middle" direction="rtl">من جدّ وجد، ومن زرع حصد</text></g>')
    return f + layer(mid, cam) + txt, cam


SCENES = [(0, 10, s1), (10, 24, s2), (24, 52, s3), (52, 64, s4), (64, 90, s5), (90, 105.1, s6)]
CUTS = [10, 24, 29, 33.5, 38.5, 43.5, 48, 52, 64, 90]


def frame(t):
    p = tod_at(t)
    for a, b, fn in SCENES:
        if a <= t < b:
            body, cam = fn(t)
            break
    night = rng(t, 54.5, 56) * (1 - rng(t, 60, 62)) if 52 <= t < 64 else 0
    out = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
    sun = sun_pos(t)
    if sun:
        sx, sy, r = sun
        sun = (960 + (sx - 960) * 0.92, sy, r)
    out += Wd.sky(p, sun, night if 52 <= t < 64 else 0, t)
    if 52 <= t < 64 and 56 < t < 61:
        out += f'<circle cx="1500" cy="200" r="44" fill="#FFF1C4" opacity="{night:.2f}"/><circle cx="1520" cy="186" r="40" fill="{p[0]}" opacity="{night:.2f}"/>'
    out += body
    out += Wd.finish(t, grade=0.12 if not (55 < t < 61) else 0.04)
    # قطع سريع بطرفة سوداء + افتتاح وختام
    blink = max([1 - abs(t - c) / 0.12 for c in CUTS if abs(t - c) < 0.12] + [0])
    fade = max(blink, 1 - rng(t, 0, 1.6), rng(t, 103.6, 105))
    if fade > 0:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{clamp(fade):.2f}"/>'
    out += Wd.bars(72)
    return out + "</svg>"


LEAD = 0.07
VO = [(11.5, "l1"), (16.5, "l2"), (31.0, "l3"), (55.0, "l4"), (95.5, "l5")]
EVENTS = sorted([(round(x - LEAD, 3), k) for x, k in [
    (0.0, "dawn"), (2.0, "steps"), (7.4, "bow"), (11.0, "whoosh"), (13.35, "fall"), (15.2, "rise"), (17.6, "whoosh"), (19.75, "fall"),
    (21.2, "hand"), (24.0, "run"), (24.75, "jump"), (26.0, "jump"), (27.4, "jump"), (29.0, "run_fast"), (34.4, "hit"),
    (35.6, "whoosh"), (36.8, "whoosh"), (37.9, "whoosh"), (38.5, "punches"), (44.0, "kick"), (44.9, "kick"), (46.1, "spin"), (47.1, "land"),
    (48.2, "creak"), (52.0, "days"), (55.5, "night"), (61.0, "birds"), (64.0, "wind"), (68.4, "whoosh"), (71.0, "jump"), (72.6, "land"),
    (75.5, "run"), (77.4, "fall_big"), (80.4, "block"), (83.4, "whoosh"), (84.3, "fall_big"), (86.0, "rise"), (88.2, "bow"),
    (90.0, "wind_peak"), (93.6, "swell"), (98.6, "text")]] + [(round(x, 3), "vo:" + k) for x, k in VO])


if __name__ == "__main__":
    mode = sys.argv[1]
    out = f"{S}/frames"
    os.makedirs(out, exist_ok=True)
    if mode == "--still":
        man = []
        for t in [float(x) for x in sys.argv[2].split(",")]:
            open(f"{S}/st_{t}.svg", "w").write(frame(t))
            man.append({"svg": f"{S}/st_{t}.svg", "png": f"{S}/st_{t}.png", "w": W, "h": H})
        json.dump(man, open(f"{S}/st.json", "w"))
        subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/st.json"], check=True, stdout=subprocess.DEVNULL)
    elif mode == "--frames":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i in range(a, b):
            open(f"{out}/{i:05d}.svg", "w").write(frame(i / FPS))
    elif mode == "--events":
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        print(len(EVENTS))
