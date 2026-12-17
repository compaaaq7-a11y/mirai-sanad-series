"""«وليمة القمل» — فيلم كوميدي صامت بعناوين عربية/إنكليزية.
الاستعمال: --still t1,t2 | --frames A B | --events   (VERT=1 لنسخة الشورتس العمودية)"""
import math, os, sys, json, random, subprocess
import lice as L
import world as Wd
from lice import louse, grad, lgrad, mixc, DEFS

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/lice"
FPS, DUR = 30, 95.0
VERT = os.environ.get("VERT") == "1"
W, H = (1080, 1920) if VERT else (1920, 1080)


def clamp(u, a=0.0, b=1.0):
    return max(a, min(b, u))


def sm(u):
    u = clamp(u); return u * u * (3 - 2 * u)


def eio(u):
    u = clamp(u); return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def eout(u):
    u = clamp(u); return 1 - (1 - u) ** 3


def back(u):
    """تجاوز ثم استقرار (overshoot)."""
    u = clamp(u); c = 1.9; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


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


def hop(t, a, b, h):
    """قفزة قوسية بين a و b بارتفاع h."""
    u = clamp((t - a) / (b - a))
    return h * 4 * u * (1 - u) if a <= t <= b else 0.0


def ch(x, y, s, kind, t, expr="happy", rot=0.0, flip=False, extra="", **kw):
    g = louse(kind, t, expr, **kw)
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-s if flip else s:.3f},{s:.3f})">'
            f'{g}{extra}</g>')


def cam_g(body, cam, shake=0.0, t=0.0):
    cx, cy, z = cam
    z = max(z, 1.0) * (1 + shake / 250)
    cx = clamp(cx, 960 / z, 1920 - 960 / z)
    cy = clamp(cy, 540 / z, 1080 - 540 / z)
    sx = math.sin(t * 53) * shake + math.sin(t * 31) * shake * 0.6
    sy = math.cos(t * 47) * shake
    return f'<g transform="translate({960 + sx:.1f},{540 + sy:.1f}) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{body}</g>'


TQ = []


def split2(txt, maxw, cw):
    """يقسم السطر إلى سطرين عند أقرب فراغ من المنتصف إن كان أعرض من maxw."""
    if len(txt) * cw <= maxw:
        return [txt]
    if "… " in txt:
        a, b = txt.split("… ", 1)
        return [a + "…", b]
    mid = len(txt) // 2
    sp = [i for i, c in enumerate(txt) if c == " "]
    i = min(sp, key=lambda k: abs(k - mid))
    return [txt[:i], txt[i + 1:]]


def vtitles():
    """عناوين نسخة الشورتس مرسومة في إحداثيات الكادر العمودي (عرض 1080)."""
    o = ""
    k = 1920 / 1080
    for ar, en, y, u, size, col in TQ:
        sc = 0.85 + 0.15 * back(u)
        size = min(size, 96)
        yy = 960 + (y - 540) * k
        g = ""
        ly = 0
        for line in split2(ar, 960, size * 0.5):
            g += (f'<text x="0" y="{ly:.0f}" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" fill="{col}" stroke="#5A2340" '
                  f'stroke-width="{size * 0.16:.0f}" paint-order="stroke" stroke-linejoin="round" text-anchor="middle" direction="rtl">{line}</text>')
            ly += size * 1.12
        es = size * 0.55
        for line in split2(en, 980, es * 0.56):
            g += (f'<text x="0" y="{ly - size * 0.15:.0f}" font-family="DejaVu Sans" font-weight="bold" font-size="{es:.0f}" fill="#FFE27A" stroke="#5A2340" '
                  f'stroke-width="{es * 0.18:.0f}" paint-order="stroke" stroke-linejoin="round" text-anchor="middle">{line}</text>')
            ly += es * 1.15
        o += f'<g opacity="{clamp(u * 1.6):.2f}" transform="translate(540,{yy:.0f}) scale({sc:.3f})">{g}</g>'
    TQ.clear()
    return o


def title(ar, en, y, u, size=84, col="#FFF7E6"):
    """عنوان ثنائي اللغة على شريط حلوى ناعم."""
    if u <= 0:
        return ""
    s = 0.85 + 0.15 * back(u)
    if VERT:
        TQ.append((ar, en, y, u, size, col))
        return ""
    return (f'<g opacity="{clamp(u * 1.6):.2f}" transform="translate(960,{y}) scale({s:.3f})">'
            f'<text x="0" y="0" font-family="DejaVu Sans" font-weight="bold" font-size="{size}" fill="{col}" stroke="#5A2340" '
            f'stroke-width="{size * 0.16:.0f}" paint-order="stroke" stroke-linejoin="round" text-anchor="middle" direction="rtl">{ar}</text>'
            f'<text x="0" y="{size * 0.95:.0f}" font-family="DejaVu Sans" font-weight="bold" font-size="{size * 0.52:.0f}" fill="#FFE27A" stroke="#5A2340" '
            f'stroke-width="{size * 0.1:.0f}" paint-order="stroke" stroke-linejoin="round" text-anchor="middle">{en}</text></g>')


# ───────────────────────── أدوات ─────────────────────────
def horn_prop(blow=0.0):
    b = 1 + 0.15 * blow
    return (f'<g transform="translate(14,-82)"><path d="M0,0 L70,-6 L70,6 Z" fill="{grad("#F4C440", "gold")}"/>'
            f'<path d="M66,-6 Q90,-30 {96 * b:.0f},-34 L{96 * b:.0f},34 Q90,30 66,6 Z" fill="{grad("#F4C440", "gold")}"/></g>')


def drum_prop(hit=0.0):
    return (f'<g transform="translate(0,-30)"><ellipse cx="0" cy="10" rx="64" ry="18" fill="#B5432F"/>'
            f'<rect x="-64" y="-40" width="128" height="50" fill="{grad("#E8597A")}"/>'
            f'<ellipse cx="0" cy="-40" rx="64" ry="18" fill="#FFF7E6" stroke="#B5432F" stroke-width="4"/>'
            f'<path d="M-64,-30 L-30,8 L0,-30 L30,8 L64,-30" fill="none" stroke="#F7C948" stroke-width="5"/>'
            f'<ellipse cx="0" cy="-40" rx="{30 * hit:.0f}" ry="{8 * hit:.0f}" fill="#FFF" opacity="{0.6 * hit:.2f}"/></g>')


def sticks(t, ph=0.0):
    o = ""
    for s in (-1, 1):
        a = math.sin(t * 14 + ph + (0 if s < 0 else math.pi)) * 25
        o += f'<path d="M{70 * s},-110 L{30 * s},{-60 + a:.0f}" stroke="#8E6440" stroke-width="7" stroke-linecap="round"/>'
    return o


def zz(x, y, t):
    o = ""
    for i in range(3):
        u = (t * 0.6 + i / 3) % 1
        o += (f'<text x="{x + 30 * u + i * 6:.0f}" y="{y - 80 * u:.0f}" font-family="DejaVu Sans" font-weight="bold" '
              f'font-size="{26 + 20 * u:.0f}" fill="#FFF" opacity="{1 - u:.2f}" stroke="#5A2340" stroke-width="3" paint-order="stroke">z</text>')
    return o


def notes(x, y, t, n=4):
    o = ""
    for i in range(n):
        u = (t * 0.7 + i / n) % 1
        xx = x + math.sin(u * 6 + i) * 40 + i * 20
        o += (f'<g opacity="{1 - u:.2f}" transform="translate({xx:.0f},{y - 160 * u:.0f}) rotate({math.sin(u * 5) * 20:.0f})">'
              f'<ellipse cx="0" cy="0" rx="12" ry="9" fill="{["#E8597A", "#5BC0EB", "#F7C948", "#7FD3B5"][i % 4]}"/>'
              f'<path d="M11,0 V-36 q10,4 16,14" fill="none" stroke="{["#E8597A", "#5BC0EB", "#F7C948", "#7FD3B5"][i % 4]}" stroke-width="4"/></g>')
    return o


def confetti(t, t0, n=40, seed=1, area=(0, 1920)):
    if t < t0:
        return ""
    rnd = random.Random(seed)
    o = ""
    for i in range(n):
        x = rnd.uniform(*area) + math.sin((t - t0) * 2 + i) * 30
        y = -40 + ((t - t0) * rnd.uniform(160, 300) + rnd.uniform(0, 1100)) % 1200
        c = rnd.choice(["#E8597A", "#F7C948", "#5BC0EB", "#7FD3B5", "#B9A2E8"])
        o += f'<rect x="{x:.0f}" y="{y:.0f}" width="14" height="8" fill="{c}" transform="rotate({(t * 200 + i * 40) % 360:.0f} {x:.0f} {y:.0f})"/>'
    return o


def burst(x, y, t, t0, n=12, cols=("#E3A857", "#F27A9A", "#7FD3B5", "#FFF7F0"), dist=260, dur=1.2, g=500):
    u = t - t0
    if not 0 <= u <= dur:
        return ""
    rnd = random.Random(int(t0 * 10))
    o = ""
    for i in range(n):
        a = rnd.uniform(-math.pi * 0.95, -math.pi * 0.05)
        v = rnd.uniform(0.5, 1) * dist * 2
        xx = x + math.cos(a) * v * u
        yy = y + math.sin(a) * v * u + g * u * u
        o += f'<circle cx="{xx:.0f}" cy="{yy:.0f}" r="{rnd.uniform(9, 20):.0f}" fill="{rnd.choice(cols)}" opacity="{1 - u / dur:.2f}"/>'
    return o


def stars(x, y, t, t0, dur=0.5):
    u = (t - t0) / dur
    if not 0 <= u <= 1:
        return ""
    o = ""
    for i in range(8):
        a = i * math.pi / 4
        r = 40 + 120 * eout(u)
        o += (f'<path d="M{x + math.cos(a) * r:.0f},{y + math.sin(a) * r:.0f} l{math.cos(a) * 30:.0f},{math.sin(a) * 30:.0f}" '
              f'stroke="#FFF2A8" stroke-width="{8 * (1 - u):.1f}" stroke-linecap="round"/>')
    return o


def bowl(x, y, cream=True):
    return (f'{Wd.soft_shadow(x, y + 10, 120, 14, 0.25)}<path d="M{x - 120},{y - 70} Q{x - 110},{y + 10} {x},{y + 10} Q{x + 110},{y + 10} {x + 120},{y - 70} Z" fill="{grad("#5BC0EB")}"/>'
            f'<ellipse cx="{x}" cy="{y - 70}" rx="120" ry="22" fill="#3C8FB8"/>'
            + (f'<path d="M{x - 110},{y - 72} Q{x - 80},{y - 130} {x - 30},{y - 110} Q{x},{y - 170} {x + 40},{y - 112} Q{x + 90},{y - 130} {x + 110},{y - 72} Z" fill="{grad("#FFF4E8")}"/>'
               f'<circle cx="{x + 4}" cy="{y - 160}" r="16" fill="#E8435A"/>' if cream else ""))


def comb(x, y, rot=0.0, s=1.0):
    """مشط عملاق كآلة: أسنان طويلة لامعة ومسامير."""
    o = f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({s:.2f})">'
    o += f'<rect x="-700" y="-120" width="1400" height="150" rx="40" fill="{grad("#3FB7A8", "combb", 0.35, 0.4)}"/>'
    for i in range(22):
        tx = -660 + i * 62
        o += f'<rect x="{tx}" y="20" width="34" height="520" rx="17" fill="{lgrad("#5FD3C2", "#2A8F84", "combt", False)}"/>'
        o += f'<rect x="{tx + 6}" y="40" width="8" height="460" rx="4" fill="#FFF" opacity="0.35"/>'
    for i in range(6):
        o += f'<circle cx="{-560 + i * 224}" cy="-46" r="20" fill="{grad("#C9CED6")}"/><path d="M{-572 + i * 224},-46 h24" stroke="#6A7080" stroke-width="5"/>'
    o += '<rect x="-640" y="-100" width="1280" height="22" rx="11" fill="#FFF" opacity="0.25"/>'
    return o + "</g>"


def lying_strand(x1, y1, x2, y2, w=46):
    return (f'<path d="M{x1},{y1} Q{(x1 + x2) / 2},{min(y1, y2) - 40} {x2},{y2}" fill="none" stroke="{Wd.HAIR}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="M{x1},{y1 - w * 0.22} Q{(x1 + x2) / 2},{min(y1, y2) - 40 - w * 0.22} {x2},{y2 - w * 0.22}" fill="none" stroke="#B0805F" stroke-width="{w * 0.18:.0f}" stroke-linecap="round" opacity="0.7"/>')


def fg_strands(t, cam_x=0.0, shake=0.0):
    """شعرتان قريبتان جداً في المقدّمة (عمق)."""
    o = ""
    for x, b in ((-60 - cam_x * 0.4, 160), (2000 - cam_x * 0.4, -200)):
        o += Wd.strand(x, 1150, 1400, 150, b + math.sin(t * 20) * 60 * shake, 0.0, t, 0.6)
    return f'<g opacity="0.95">{o}</g>'


def ground(t, cam_x=0.0, shake=0.0):
    return Wd.village_bg(t + shake * math.sin(t * 25) * 0.3, cam_x) + Wd.scalp(880)


# ───────────────────────── المشاهد ─────────────────────────
def s1(t):
    """الغرفة ← الغوص في الشعر + العنوان."""
    cam = kf(t, [(0, (960, 540, 1.0)), (2.0, (960, 540, 1.0)), (6.5, (1000, 430, 2.2)), (8.4, (1010, 400, 7.0))], eio)
    body = cam_g(Wd.room(t) + Wd.person(t), cam)
    u = rng(t, 7.6, 8.6)
    if u > 0:
        body += f'<rect width="1920" height="1080" fill="#5A3A28" opacity="{u:.2f}"/>'
    if t > 8.0:
        v = rng(t, 8.4, 9.0)
        body += f'<g opacity="{v:.2f}">{s2(9.0 + (t - 9.0) * 0.3, intro=True)}</g>'
    body += title("وليمة القمل", "The Lice Feast", 230, rng(t, 1.0, 1.9, eout) * (1 - rng(t, 5.2, 5.8)), 120)
    return body


def s2(t, intro=False):
    """القرية نائمة، البوق يوقظ الجميع."""
    tt = t - 9
    cam = kf(tt, [(0, (960, 600, 1.15)), (6, (960, 580, 1.0))], eio)
    o = ground(t) + Wd.bunting(-40, 300, 700, 340, 10, t) + Wd.bunting(700, 340, 1960, 280, 14, t)
    o += Wd.hut(330, 900, 1.0, "#5BC0EB") + Wd.hut(1600, 905, 0.9, "#F7C948", "#F6D8C0")
    o += Wd.platform(1240, 660, 300)
    blow = rng(tt, 1.3, 1.5) * (1 - rng(tt, 3.2, 3.6))
    o += ch(1240, 660, 0.9, "horn", t, "happy" if tt > 1.2 else "sleep", arms=(0.6, 0.6), squash=-0.3 * blow,
            extra=horn_prop(blow))
    if 1.5 < tt < 3.4:
        o += notes(1360, 560, t, 4)
    wake = [(560, 900, "guest", 0.95, 2.0), (760, 910, "kid", 0.8, 2.2), (960, 905, "chef", 0.95, 2.35), (1420, 910, "fat", 0.95, 2.5),
            (1780, 920, "snob", 0.85, 2.7), (180, 920, "drum", 0.85, 2.15)]
    for x, y, kd, s, tw in wake:
        jump = hop(tt, tw, tw + 0.6, 110)
        ex = "sleep" if tt < tw else ("shock" if tt < tw + 1.2 else "happy")
        sq = 0.4 * rng(tt, tw - 0.12, tw) * (1 - rng(tt, tw, tw + 0.1))
        o += ch(x, y - jump, s, kd, t, ex, arms=(0.9, 0.9) if ex == "shock" else (0.2, 0.2), squash=sq, ph=x)
        if tt < tw:
            o += zz(x + 40 * s, y - 200 * s, t + x)
    o += fg_strands(t)
    return cam_g(o, cam) if not intro else cam_g(o, cam)


def s3(t):
    """الزعيم يعلن الوليمة ولافتة تنزل."""
    tt = t - 15
    cam = kf(tt, [(0, (960, 520, 1.45)), (1.6, (960, 500, 1.6)), (2.0, (960, 560, 1.0)), (6, (960, 560, 1.05))], eio)
    o = ground(t) + Wd.bunting(-40, 240, 1960, 260, 18, t, 70)
    o += Wd.platform(960, 640, 420)
    o += ch(960, 640, 1.2, "leader", t, "shout" if tt < 3.5 else "laugh", arms=(1.0, 0.95 if tt > 1.6 else 0.5),
            squash=-0.25 * math.sin(clamp(tt / 0.4) * math.pi), dance=0.3 if tt > 3.5 else 0)
    # لافتة تنزل
    by = kf(tt, [(1.5, -420.0), (2.3, 60.0)], back)
    if tt > 1.4:
        sw = math.sin(tt * 3) * 2 * (1 - rng(tt, 2.3, 4))
        o += (f'<g transform="translate(960,{by:.0f}) rotate({sw:.1f})"><path d="M-430,0 L-300,-200 M430,0 L300,-200" stroke="#3B2238" stroke-width="4"/>'
              f'<path d="M-430,0 L430,0 L430,190 Q0,230 -430,190 Z" fill="{grad("#E8597A", "ban", 0.35, 0.3)}"/>'
              f'<text x="0" y="110" font-family="DejaVu Sans" font-weight="bold" font-size="110" fill="#FFF7E6" text-anchor="middle" direction="rtl">وليمة!</text>'
              f'<text x="0" y="178" font-family="DejaVu Sans" font-weight="bold" font-size="54" fill="#FFE27A" text-anchor="middle">FEAST!</text></g>')
    for i, (x, kd) in enumerate([(300, "guest"), (520, "kid"), (1400, "fat"), (1640, "drum"), (1830, "chef")]):
        if tt < 2.0:
            continue
        j = hop((tt + i * 0.17) % 0.7, 0, 0.7, 70) if tt > 2.4 else 0
        o += ch(x, 930 - j, 0.95, kd, t, "laugh" if tt > 2.4 else "shock", arms=(1, 1) if tt > 2.4 else (0.4, 0.4), ph=i)
    o += confetti(t, 15 + 2.3, 50, 3)
    o += fg_strands(t)
    return cam_g(o, cam)


def s4(t):
    """المطبخ: فتات الخبز والبسكويت يتحوّل إلى أطباق."""
    tt = t - 21
    cam = kf(tt, [(0, (900, 620, 1.35)), (4, (1000, 620, 1.35)), (6.5, (960, 600, 1.15)), (9, (960, 600, 1.2))], eio)
    o = ground(t, 200) + Wd.bunting(-40, 200, 1960, 230, 18, t, 60)
    kn = math.sin(tt * 10) * 0.12 if tt < 3.5 else 0
    fy = hop(tt, 3.6, 4.8, 330)
    fr = 360 * rng(tt, 3.6, 4.8, eio)
    px = kf(tt, [(3.6, 1020.0), (4.8, 1080.0)])
    o += ch(700, 850, 1.1, "chef", t, "happy", arms=(0.55 + 0.15 * math.sin(tt * 10), 0.55 - 0.15 * math.sin(tt * 10)))
    o += ch(1020, 850, 1.1, "chef", t, "shock" if 3.6 < tt < 4.8 else "laugh", arms=(0.85 if tt > 3.4 else 0.55, 0.55), ph=2)
    o += ch(860, 845, 0.9, "kid", t, "laugh" if tt > 5.5 else "happy", arms=(0.95, 0.6), ph=4)
    # منضدة المطبخ أمامهم
    o += (f'{Wd.soft_shadow(960, 975, 560, 20, 0.25)}<rect x="400" y="800" width="1120" height="40" rx="10" fill="{lgrad("#D9A86A", "#A8774B", "plank")}"/>'
          f'<rect x="420" y="840" width="1080" height="130" rx="8" fill="{lgrad("#C08A55", "#8E6440", "cfront")}"/>'
          f'<path d="M700,860 V950 M960,860 V950 M1220,860 V950" stroke="#7A5434" stroke-width="5" opacity="0.6"/>')
    # كشتبان يغلي
    o += (f'<path d="M1300,800 L1285,700 L1395,700 L1380,800 Z" fill="{grad("#C9CED6")}"/>'
          + "".join(f'<circle cx="{1300 + 50 * i}" cy="730" r="5" fill="#9AA0AE"/>' for i in range(3))
          + "".join(f'<circle cx="{1340 + 20 * math.sin(t * 2 + i):.0f}" cy="{690 - (t * 60 + i * 30) % 120:.0f}" r="{10 + i * 2}" fill="#FFF" opacity="{0.5 - ((t * 60 + i * 30) % 120) / 260:.2f}"/>' for i in range(4)))
    # كومة فتات تُعجن
    o += f'<ellipse cx="700" cy="790" rx="{90 * (1 + kn):.0f}" ry="{36 * (1 - kn):.0f}" fill="{grad("#E3A857")}"/>'
    o += f'<g transform="translate({px:.0f},{770 - fy:.0f}) rotate({fr:.0f})"><ellipse cx="0" cy="0" rx="70" ry="16" fill="{grad("#E9B56A")}"/></g>'
    o += f'<ellipse cx="1080" cy="796" rx="90" ry="14" fill="#F4F1EA"/>'
    if 5.5 < tt < 8:
        o += "".join(f'<circle cx="{860 + 30 * math.sin(i * 7 + tt * 4):.0f}" cy="{660 + ((tt - 5.5) * 220 + i * 40) % 140:.0f}" r="5" fill="#FFF7C8" opacity="0.9"/>' for i in range(10))
    if tt > 6.8:
        u = rng(tt, 6.8, 7.4, back)
        o += (f'<g transform="translate(960,660) scale({u:.3f})">{Wd.soft_shadow(0, 40, 160, 16, 0.2)}'
              f'<ellipse cx="0" cy="30" rx="160" ry="26" fill="#FFF7F0"/>'
              f'<path d="M-110,30 Q-110,-90 0,-100 Q110,-90 110,30 Z" fill="{grad("#E3A857")}"/>'
              f'<path d="M-100,-30 q25,20 50,0 q25,20 50,0 q25,20 50,0 q25,20 50,0" fill="none" stroke="#FFF7F0" stroke-width="14" stroke-linecap="round"/>'
              f'<circle cx="0" cy="-106" r="16" fill="#E8435A"/></g>' + stars(960, 580, t, 21 + 7.0, 0.6))
    o += fg_strands(t, 200)
    return cam_g(o, cam)


def feast_table_scene(t, cam, mess=0.0, hats=1.0, wob=0.0, extra_front=""):
    o = ground(t, 300) + Wd.bunting(-40, 200, 1960, 240, 18, t, 80)
    o += Wd.table(960, 760, 760, t, mess)
    return o


def s5(t):
    """الشراب الاحتفالي: قبعات تطير إلى الرؤوس والجميع يترنّح."""
    tt = t - 30
    cam = kf(tt, [(0, (1100, 640, 1.5)), (2.5, (1100, 640, 1.6)), (3.2, (960, 600, 1.05)), (8, (960, 600, 1.1))], eio)
    o = feast_table_scene(t, cam)
    # الساقي يصبّ
    pour = rng(tt, 0.6, 1.2) * (1 - rng(tt, 2.2, 2.6))
    o += ch(1260, 980, 1.05, "guest", t, "happy", arms=(0.55 + 0.3 * pour, 0.3),
            extra=f'<g transform="translate(70,{-150 - 30 * pour:.0f}) rotate({-60 * pour:.0f})"><path d="M-20,0 L-15,70 L25,70 L30,0 Z" fill="{grad("#C9CED6")}"/></g>')
    if pour > 0.3:
        o += f'<path d="M1180,830 Q1170,860 1170,900" stroke="#7FD3B5" stroke-width="10" stroke-linecap="round" opacity="0.9"/>'
    wob = rng(tt, 3.6, 4.4)
    cols = ["#5BC0EB", "#F7C948", "#E8597A", "#7FD3B5", "#B9A2E8"]
    for i, (x, kd, s) in enumerate([(300, "drum", 1.0), (560, "kid", 0.9), (800, "chef", 1.0), (1500, "fat", 1.1), (1720, "horn", 1.0)]):
        sip = 2.6 + i * 0.08
        hat_drop = rng(tt, 3.0 + i * 0.1, 3.5 + i * 0.1, back)
        ex = "happy" if tt < sip else ("shock" if tt < 3.6 else ("dizzy" if (i + int(tt)) % 2 == 0 else "laugh"))
        rot = math.sin(t * 3 + i) * 12 * wob
        g = louse(kd, t, ex, arms=(0.6, 0.3 + 0.5 * wob), dance=0.4 * wob, ph=i, hat=cols[i] if hat_drop > 0.98 else None)
        hat = ""
        if 0 < hat_drop <= 0.98:
            hy = -600 * (1 - hat_drop)
            hat = f'<g transform="translate(0,{hy:.0f})">{L.party_hat(cols[i], t)}</g>'
        o += f'<g transform="translate({x},{960}) rotate({rot:.1f} 0 0) scale({s})">{g}{hat}</g>'
    o += stars(960, 500, t, 30 + 3.0, 0.5)
    o += fg_strands(t, 300)
    return cam_g(o, cam)


def band_and_dancers(t, energy=1.0, hide=0.0, shock=False):
    o = ""
    # الفرقة على المنصة
    o += Wd.platform(380, 700, 380)
    o += ch(300, 700, 0.95, "drum", t, "laugh", arms=(0.55, 0.55), dance=0.4 * energy, extra=drum_prop(abs(math.sin(t * 7))) + sticks(t))
    o += ch(470, 700, 0.95, "horn", t, "happy", arms=(0.6, 0.6), dance=0.4 * energy, extra=horn_prop(abs(math.sin(t * 7))), ph=1)
    o += notes(500, 560, t, 5)
    for i, (x, kd, s) in enumerate([(820, "guest", 1.0), (1060, "kid", 0.85), (1300, "chef", 1.0), (1560, "leader", 1.1), (1800, "snob", 1.0)]):
        e = energy
        arms = (0.5 + 0.5 * math.sin(t * 6 * e + i), 0.5 + 0.5 * math.cos(t * 6 * e + i * 2))
        j = abs(math.sin(t * 4.5 * e + i)) * 60 * e
        o += ch(x, 960 - j, s, kd, t, "shock" if shock else ("laugh" if i % 2 else "happy"), rot=math.sin(t * 4 + i) * 14 * e,
                arms=arms, dance=e, ph=i, hat=["#5BC0EB", "#F7C948", "#E8597A", "#7FD3B5", "#B9A2E8"][i])
    return o


def s6(t):
    """الفرقة تعزف والرقص المبالغ."""
    tt = t - 38
    cam = kf(tt, [(0, (420, 600, 1.6)), (2.2, (420, 600, 1.6)), (3.0, (1200, 620, 1.25)), (6.0, (1100, 600, 1.1)), (9, (960, 580, 1.0))], eio)
    o = ground(t, 100) + Wd.bunting(-40, 240, 1960, 260, 18, t, 70)
    o += band_and_dancers(t, 1.0 + 0.3 * rng(tt, 4, 9))
    o += confetti(t, 38, 30, 5)
    o += fg_strands(t, 100)
    return cam_g(o, cam, shake=4 * abs(math.sin(t * 7)), t=t)


def s7(t):
    """البدينة ترقص، تدور، تسقط على المائدة."""
    tt = t - 47
    cam = kf(tt, [(0, (1150, 680, 1.4)), (3.0, (1100, 660, 1.3)), (3.5, (960, 600, 1.05)), (7, (960, 620, 1.1))], eio)
    mess = rng(tt, 3.5, 3.55)
    o = feast_table_scene(t, cam, mess)
    # البدينة
    if tt < 3.5:
        x = kf(tt, [(0, 1500.0), (2.6, 1400.0), (3.5, 1000.0)])
        y = 960 - hop(tt, 2.6, 3.5, 300) - abs(math.sin(tt * 6)) * 40 * (tt < 2.6)
        spin = 360 * rng(tt, 1.2, 2.2) + (math.sin(tt * 8) * 10)
        sxx = math.cos(math.radians(spin))
        ex = "laugh" if tt < 2.4 else "shock"
        g = louse("fat", t, ex, arms=(0.9, 0.9) if tt > 2.4 else (0.3 + 0.6 * abs(math.sin(tt * 5)), 0.6), dance=1 if tt < 2.4 else 0, hat="#5BC0EB")
        o += f'<g transform="translate({x:.0f},{y:.0f}) rotate({-25 * rng(tt, 2.6, 3.4):.1f}) scale({1.25 * (0.6 + 0.4 * abs(sxx)):.3f},1.25)">{g}</g>'
    else:
        sq = 0.5 * (1 - rng(tt, 3.5, 4.2, eout))
        o += ch(980, 770, 1.25, "fat", t, "dizzy" if tt < 5 else "laugh", arms=(1, 1), squash=sq, hat="#5BC0EB")
        o += burst(960, 740, t, 47 + 3.5, 18, dist=330)
        o += stars(980, 700, t, 47 + 3.5, 0.5)
    # الحضور يضحكون
    for i, (x, kd) in enumerate([(240, "chef"), (480, "kid"), (1700, "guest")]):
        ex = "happy" if tt < 3.5 else ("shock" if tt < 4.2 else "laugh")
        o += ch(x, 975, 1.0, kd, t, ex, arms=(0.9, 0.9) if ex == "shock" else ((1, 0.2) if ex == "laugh" else (0.3, 0.3)),
                dance=0.6 if ex == "laugh" else 0.2, ph=i, hat=["#F7C948", "#E8597A", "#7FD3B5"][i])
    o += fg_strands(t, 300)
    return cam_g(o, cam, shake=14 * (1 - rng(tt, 3.5, 4.1)) * (tt > 3.5), t=t)


def s8(t):
    """المتكبر يمشي على شعرة، ينزلق، يدور، يهبط في طبق الحلوى."""
    tt = t - 54
    cam = kf(tt, [(0, (700, 560, 1.25)), (3.0, (900, 540, 1.25)), (5.5, (1150, 560, 1.15)), (8, (1250, 640, 1.35))], eio)
    o = ground(t, 500) + Wd.bunting(-40, 160, 1960, 180, 18, t, 50)
    o += lying_strand(200, 760, 1150, 700, 52)
    o += bowl(1450, 930)
    for i, (x, kd) in enumerate([(1700, "guest"), (1880, "kid"), (480, "chef")]):
        ex = "happy" if tt < 3 else ("shock" if tt < 5.6 else "laugh")
        o += ch(x, 975, 0.95, kd, t, ex, arms=(1, 0.3) if ex == "laugh" else (0.4, 0.4), dance=0.5 if ex == "laugh" else 0, ph=i)
    if tt < 3.0:
        x = kf(tt, [(0, 340.0), (3.0, 880.0)], lambda u: u)
        y = 740 - (x - 200) / 950 * 60 - 20 * math.sin(math.pi * (x - 200) / 950) - 22
        step = abs(math.sin(tt * 7)) * 10
        o += ch(x, y - step, 1.0, "snob", t, "smug", arms=(0.15, 0.6), rot=-4)
    elif tt < 5.6:
        u = clamp((tt - 3.0) / 2.6)
        x = lerp(880, 1450, eio(u))
        y = 690 - 420 * 4 * u * (1 - u) + 120 * u * u
        rot = -720 * eio(u)
        o += ch(x, y, 1.0, "snob", t, "shock", arms=(1, 1), rot=rot)
        if tt < 3.4:
            o += stars(890, 690, t, 54 + 3.0, 0.4)
    else:
        sink = rng(tt, 5.6, 6.0, eout)
        o += (f'<g clip-path="url(#bowlclip)">' + ch(1450, 900 + 40 * sink, 1.0, "snob", t, "dizzy" if tt < 7 else "smug", arms=(1, 1)) + "</g>")
        if "bowlclip" not in DEFS:
            DEFS["bowlclip"] = '<clipPath id="bowlclip"><rect x="1200" y="0" width="500" height="860"/></clipPath>'
        o += f'<path d="M1340,858 Q1360,820 1400,840 Q1450,800 1500,840 Q1540,820 1560,858 Z" fill="{grad("#FFF4E8")}"/>'
        o += burst(1450, 840, t, 54 + 5.6, 14, ("#FFF4E8", "#F27A9A", "#E8435A"), 260)
    o += fg_strands(t, 500)
    return cam_g(o, cam)


def s9(t):
    """الحكّة: زلزال، فوضى، اختباء."""
    tt = t - 62
    q = rng(tt, 0.3, 0.6) * (1 - rng(tt, 4.6, 5.4))
    cam = kf(tt, [(0, (960, 600, 1.05)), (7, (960, 600, 1.1))], eio)
    o = ground(t, 100, q) + Wd.bunting(-40, 240, 1960, 260, 18, t * (1 + 3 * q), 70 + 60 * q * math.sin(t * 30))
    o += Wd.hut(330, 900, 1.0, "#5BC0EB") + Wd.hut(1600, 905, 0.9, "#F7C948", "#F6D8C0")
    runners = [(820, 1.0, "guest", -1), (1060, 0.85, "kid", 1), (1300, 1.0, "chef", 1), (1560, 1.1, "leader", 1), (600, 1.0, "fat", -1), (1180, 1.0, "snob", -1)]
    for i, (x0, s, kd, d) in enumerate(runners):
        run = rng(tt, 0.9 + i * 0.1, 3.0 + i * 0.1, eio)
        x = x0 + d * run * 900
        jit = abs(math.sin(t * 20 + i)) * 30 * (0 < run < 1)
        peek = rng(tt, 5.8 + i * 0.12, 6.4 + i * 0.12, back)
        if run >= 1:
            # يطلّون من خلف الشعر/الكوخ
            px = 230 if d < 0 else 1700
            o += ch(px + i * 18 * d, 1060 - 160 * peek, s * 0.9, kd, t, "scared" if tt < 6.6 else "happy", arms=(0.2, 0.2), ph=i)
        else:
            o += ch(x, 960 - jit, s, kd, t, "scared" if tt > 0.4 else "happy", rot=8 * d * (run > 0), arms=(1, 1) if tt > 0.4 else (0.3, 0.3), ph=i,
                    hat=["#5BC0EB", "#F7C948", "#E8597A", "#7FD3B5", "#B9A2E8", None][i], flip=d < 0)
    o += Wd.hut(180, 1060, 1.1, "#E8597A") + Wd.hut(1760, 1070, 1.1, "#7FD3B5")
    o += fg_strands(t, 100, q)
    return cam_g(o, cam, shake=26 * q, t=t)


def s10(t):
    """يظنّونها جزءًا من العرض: رقص أقوى."""
    tt = t - 69
    cam = kf(tt, [(0, (1560, 700, 1.7)), (1.6, (1560, 700, 1.7)), (2.4, (1000, 600, 1.05)), (6, (960, 600, 1.0))], eio)
    o = ground(t, 100) + Wd.bunting(-40, 240, 1960, 260, 18, t, 70)
    if tt < 1.8:
        o += band_and_dancers(t, 0.0)
        o += f'<g transform="translate(1660,700)">{"".join(f"<circle cx=\"{i * 26}\" cy=\"{-i * 30}\" r=\"{6 + i * 4}\" fill=\"#FFF\" stroke=\"#5A2340\" stroke-width=\"3\"/>" for i in range(3))}</g>'
        o += (f'<g transform="translate(1760,560)"><ellipse cx="0" cy="0" rx="90" ry="62" fill="#FFF" stroke="#5A2340" stroke-width="4"/>'
              + notes(-40, 40, t, 2) + '</g>')
    else:
        o += band_and_dancers(t, 1.7)
        o += confetti(t, 69 + 1.8, 70, 9)
    o += fg_strands(t, 100)
    return cam_g(o, cam, shake=6 * abs(math.sin(t * 9)) * (tt > 1.8), t=t)


def s11(t):
    """المشط العملاق: هروب، والزعيم يصرخ."""
    tt = t - 75
    cam = kf(tt, [(0, (960, 560, 1.0)), (3, (960, 560, 1.0)), (5.6, (960, 620, 1.35)), (6.4, (960, 560, 1.0)), (10, (960, 560, 0.95))], eio)
    o = ground(t, 100) + Wd.bunting(-40, 240, 1960, 260, 18, t, 70)
    o += Wd.platform(960, 680, 400)
    flee = rng(tt, 3.4, 3.6)
    for i, (x0, kd, s, d, jp) in enumerate([(300, "guest", 1.0, -1, 0), (560, "kid", 0.85, -1, 1), (760, "drum", 0.95, -1, 0), (1180, "chef", 1.0, 1, 1),
                                            (1420, "fat", 1.1, 1, 0), (1660, "snob", 1.0, 1, 1), (1850, "horn", 0.95, 1, 0)]):
        run = rng(tt, 3.5 + i * 0.06, 6.0 + i * 0.06, lambda u: u)
        x = x0 + d * run * 1300
        j = abs(math.sin(t * 16 + i)) * (60 if jp else 25) * (0 < run < 1)
        ex = "happy" if tt < 2.6 else "scared"
        o += ch(x, 960 - j, s, kd, t, ex, arms=(1, 1) if tt > 2.6 else (0.3, 0.3), dance=0.8 if tt < 2.6 else 0, flip=d < 0, ph=i)
    # المشط ينزل
    cy = kf(tt, [(0, -900.0), (2.6, -500.0), (3.2, 40.0), (7.5, 70.0), (9.5, 380.0)], eio)
    cx = kf(tt, [(0, 600.0), (7.5, 900.0), (10, 1200.0)], eio)
    o += comb(cx, cy, -6 + 4 * math.sin(t * 2), 0.9)
    # الزعيم على المنصة
    o += ch(960, 680, 1.25, "leader", t, "shock" if tt < 5.4 else "shout", arms=(1, 1), squash=-0.2 * rng(tt, 5.4, 5.6) * (1 - rng(tt, 5.6, 6.0)))
    o += fg_strands(t, 100, 0.3 * rng(tt, 2.6, 3.4))
    body = cam_g(o, cam, shake=10 * rng(tt, 2.6, 3.0) * (1 - rng(tt, 3.6, 4.4)) + 6 * rng(tt, 8.5, 10), t=t)
    body += title("انتهت الوليمة… إلى الحمّام!", "The feast is over… to the bath!", 190, rng(tt, 5.6, 6.2, eout) * (1 - rng(tt, 9.4, 9.9)), 92)
    return body


def s12(t):
    """الرسالة الختامية: فقاعات صابون وقملة في إجازة."""
    tt = t - 85
    o = f'<rect width="1920" height="1080" fill="{lgrad("#BFEFFF", "#E9DCFF", "bath")}"/>'
    rnd = random.Random(21)
    for i in range(26):
        x = rnd.uniform(0, 1920) + math.sin(t + i) * 30
        y = 1150 - ((t - 85) * rnd.uniform(60, 140) + rnd.uniform(0, 1300)) % 1300
        r = rnd.uniform(20, 80)
        o += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="#FFFFFF" fill-opacity="0.25" stroke="#FFFFFF" stroke-width="3" stroke-opacity="0.8"/>'
              f'<ellipse cx="{x - r * 0.35:.0f}" cy="{y - r * 0.4:.0f}" rx="{r * 0.25:.0f}" ry="{r * 0.12:.0f}" fill="#FFF" opacity="0.8"/>')
    # قملة الإجازة: عوّامة ونظارة شمس وحقيبة، تطفو بعيدًا مع الزعيم
    fx = kf(tt, [(0, 1500.0), (10, 1300.0)], eio)
    fy = 840 + math.sin(t * 2) * 14
    ring = (f'<ellipse cx="0" cy="-30" rx="90" ry="30" fill="none" stroke="#E8597A" stroke-width="26"/>'
            f'<path d="M-70,-12 a90,30 0 0 0 140,0" fill="none" stroke="#FFF" stroke-width="10" stroke-dasharray="26 26"/>')
    shades = ('<g transform="translate(0,-108)"><rect x="-40" y="-12" width="34" height="22" rx="8" fill="#2E2440"/>'
              '<rect x="6" y="-12" width="34" height="22" rx="8" fill="#2E2440"/><path d="M-6,-4 h12" stroke="#2E2440" stroke-width="5"/></g>')
    o += f'<g transform="translate({fx:.0f},{fy:.0f}) scale(1.2)">{louse("guest", t, "happy", arms=(1, 0.3))}{shades}{ring}</g>'
    o += (f'<g transform="translate({fx - 300:.0f},{fy + 20 + math.sin(t * 2 + 1) * 12:.0f}) scale(1.0)">'
          f'{louse("leader", t, "laugh", arms=(0.4, 1))}<rect x="60" y="-60" width="70" height="56" rx="10" fill="{grad("#F7C948")}"/>'
          f'<path d="M80,-60 q15,-20 30,0" fill="none" stroke="#8E6440" stroke-width="6"/></g>')
    if VERT:
        o += title("النظافة الشخصية", "Personal hygiene", 300, rng(tt, 0.4, 1.2, eout), 92)
        o += title("تحوّل الحفلة إلى إجازة للقمل!", "turns the party into a vacation for lice!", 470, rng(tt, 1.0, 1.8, eout), 80)
    else:
        o += title("النظافة الشخصية تحوّل الحفلة", "Personal hygiene turns the party", 250, rng(tt, 0.4, 1.2, eout), 92)
        o += title("إلى إجازة للقمل!", "into a vacation for lice!", 440, rng(tt, 1.0, 1.8, eout), 92)
    return o


SCENES = [(0, 9, s1), (9, 15, s2), (15, 21, s3), (21, 30, s4), (30, 38, s5), (38, 47, s6), (47, 54, s7), (54, 62, s8),
          (62, 69, s9), (69, 75, s10), (75, 85, s11), (85, 95.1, s12)]
CUTS = [15, 21, 30, 38, 47, 54, 62, 69, 75, 85]


def frame(t, focus=960.0, overlay=""):
    TQ.clear()
    for a, b, fn in SCENES:
        if a <= t < b:
            body = fn(t)
            break
    blink = max([1 - abs(t - c) / 0.1 for c in CUTS if abs(t - c) < 0.1] + [0])
    fade = max(blink * 0.85, 1 - rng(t, 0, 1.0), rng(t, 93.6, 95))
    inner = body + Wd.finish()
    if fade > 0:
        inner += f'<rect width="1920" height="1080" fill="#1A0A20" opacity="{clamp(fade):.2f}"/>'
    if VERT:
        # نسخة الشورتس: نفس العالم مكبّرًا ليملأ الارتفاع، مركزه وسط الكادر
        k = 1920 / 1080
        g = f'<g transform="translate(540,960) scale({k:.4f}) translate({-focus:.1f},-540)">{inner}</g>' + vtitles() + overlay
    else:
        g = inner
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{L.defs()}{g}</svg>'


LEAD = 0.07
EVENTS = sorted([(round(x - LEAD, 3), k) for x, k in [
    (0.0, "room"), (1.0, "title"), (6.5, "zoom"), (8.4, "swoosh"), (9.0, "snore"), (10.3, "horn"), (11.0, "pop"), (11.2, "pop"), (11.35, "pop"),
    (11.5, "pop"), (11.7, "pop"), (15.2, "shout"), (16.5, "banner"), (17.3, "cheer"), (21.0, "kitchen"), (24.6, "flip"), (25.8, "plop"),
    (26.5, "sparkle"), (28.0, "ta_da"), (30.6, "pour"), (32.6, "gulp"), (33.0, "hats"), (33.6, "hiccup"), (35.0, "hiccup"), (36.4, "hiccup"),
    (38.0, "band"), (48.2, "spin"), (49.6, "boing"), (50.5, "crash"), (51.2, "laugh"), (54.0, "strut"), (57.0, "slip"), (57.3, "spin"),
    (59.6, "splat"), (60.3, "laugh"), (62.3, "quake"), (63.0, "scream"), (67.2, "peek"), (70.8, "band2"), (77.6, "comb"), (78.3, "scream"),
    (80.4, "shout2"), (84.0, "comb2"), (85.0, "bubbles"), (86.0, "ta_da")]])


if __name__ == "__main__":
    mode = sys.argv[1]
    sub = "vframes" if VERT else "frames"
    out = f"{S}/{sub}"
    os.makedirs(out, exist_ok=True)
    if mode == "--still":
        man = []
        for t in [float(x) for x in sys.argv[2].split(",")]:
            pre = "v" if VERT else "st"
            open(f"{S}/{pre}_{t}.svg", "w").write(frame(t))
            man.append({"svg": f"{S}/{pre}_{t}.svg", "png": f"{S}/{pre}_{t}.png", "w": W, "h": H})
        json.dump(man, open(f"{S}/st.json", "w"))
        subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/st.json"], check=True, stdout=subprocess.DEVNULL)
    elif mode == "--frames":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i in range(a, b):
            open(f"{out}/{i:05d}.svg", "w").write(frame(i / FPS))
    elif mode == "--events":
        json.dump(EVENTS, open(f"{S}/events.json", "w"))
        print(len(EVENTS))
