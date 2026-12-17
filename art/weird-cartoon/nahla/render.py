"""«النحلة التي عادت» — حلقة صامتة مستقلة (~125 ث، 16:9) بقواعد مهارة vs-haidrrrry-claude-remotion-skill:
تسهيل ونوابض بلا حركة خطّية، دخول متعدّد الخصائص ومتتابع، خمس طبقات (خلفية متحرّكة ← عالم ← مقدّمة ← تلوين ← حبيبات وإطار معتم)،
تنفّس الساكن، ولحظات سكون مقصودة.
python3 render.py --still 1,9,30 | --frames A B | --events"""
import math, os, sys, json, subprocess, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bees import *

FPS, DUR = 30, 125.0
W, H = 1920, 1080
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/nahla"
GY = 960


# ------------------------------------------------------------------ الزمن والتسهيل (لا خطّي أبداً)
def clamp(u):
    return max(0.0, min(1.0, u))


def sm(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def eout(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def spring(u):
    """نابض بارتداد خفيف: 0 → 1 مع تجاوز صغير."""
    if u <= 0:
        return 0.0
    if u >= 1.6:
        return 1.0
    return 1 - math.exp(-5.5 * u) * math.cos(9 * u)


def lerp(a, b, u):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


def kf(t, keys, ease=sm):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, ease((t - t0) / (t1 - t0)) if t1 > t0 else 1)
    return keys[-1][1]


def rng(t, a, b, ease=sm):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)


def mix(c1, c2, u):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    u = clamp(u)
    return "#" + "".join(f"{int(x + (y - x) * u):02X}" for x, y in zip(a, b))


def place(s, x, y, k=1.0, flip=False, rot=0.0):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-k if flip else k},{k})">{s}</g>'


# ------------------------------------------------------------------ ألوان أوقات اليوم
TOD = {  # sky top, sky bottom, hill1, hill2, ground, grade
    "morning": ("#8FD3F0", "#FFF1C9", "#A8D67E", "#86C060", "#78B654", "#FFC56B"),
    "noon": ("#6EC3F0", "#E6F6FF", "#9ED070", "#7CBA55", "#6FAF4C", "#FFE08A"),
    "sunset": ("#4C3A78", "#FF9E5E", "#7A7A52", "#5F6A42", "#56643C", "#FF7A45"),
    "night": ("#0E1433", "#2B2E5E", "#26304E", "#1D2641", "#1A2238", "#3A4AA0"),
    "rain": ("#56627A", "#9AA6B8", "#6E8A62", "#5A7652", "#4F6B47", "#7A8CA8"),
}


def tod_mix(a, b, u):
    return tuple(mix(x, y, u) for x, y in zip(TOD[a], TOD[b]))


def palette(t):
    if t < 30:
        return TOD["morning"] if t < 12 else tod_mix("morning", "noon", rng(t, 12, 20))
    if t < 46:
        return tod_mix("noon", "sunset", rng(t, 40, 46))
    if t < 64:
        return tod_mix("sunset", "night", rng(t, 52, 56))
    if t < 78:
        return TOD["rain"]
    if t < 90:                                   # مونتاج الأيام: دورتان شمس/قمر
        ph = ((t - 78) / 6.0) % 1
        u = 0.5 - 0.5 * math.cos(ph * 2 * math.pi)
        return tod_mix("noon", "night", u)
    if t < 110:
        return tod_mix("noon", "morning", rng(t, 90, 96))
    return TOD["morning"]


# ------------------------------------------------------------------ الطبقة 1: خلفية متحرّكة (لا لون مسطّح)
def bg(t):
    top, bot = palette(t)[:2]
    d1, d2 = 60 * math.sin(t / 1.8), 50 * math.cos(t / 2.3)
    b = (f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>'
         f'<radialGradient id="m1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.35"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="m2"><stop offset="0" stop-color="{palette(t)[5]}" stop-opacity="0.35"/><stop offset="1" stop-color="{palette(t)[5]}" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="vg" cx="0.5" cy="0.5" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient>'
         f'<filter id="gr" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="{int(t * 30) % 9}"/>'
         f'<feColorMatrix type="saturate" values="0"/></filter></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#sk)"/>'
         f'<ellipse cx="{420 + d1:.0f}" cy="{180 + d2 * 0.4:.0f}" rx="700" ry="420" fill="url(#m1)"/>'
         f'<ellipse cx="{1500 - d2:.0f}" cy="{420 + d1 * 0.3:.0f}" rx="800" ry="460" fill="url(#m2)"/>')
    night = 0.0
    p = palette(t)
    night = 1 - (int(p[0][1:3], 16) / 0x8F)
    if night > 0.25:
        r = random.Random(4)
        for _ in range(50):
            x, y = r.uniform(0, W), r.uniform(0, 500)
            b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(1, 2.4):.1f}" fill="#FFF6D8" opacity="{clamp(night - 0.25) * (0.5 + 0.5 * math.sin(t * 2 + x)):.2f}"/>'
    return b


def crescent(x, y, r=58):
    """هلال كشكل مستقل (لا يعتمد على لون السماء)."""
    return (f'<path d="M{x + r * 0.35:.0f},{y - r * 0.94:.0f} A{r},{r} 0 1 0 {x + r * 0.35:.0f},{y + r * 0.94:.0f} '
            f'A{r * 0.8:.0f},{r * 0.8:.0f} 0 1 1 {x + r * 0.35:.0f},{y - r * 0.94:.0f}Z" fill="#FFF1C4"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 1.6:.0f}" fill="#FFF1C4" opacity="0.08"/>')


def sun_moon(t):
    """شمس/قمر في سماء الشاشة؛ في مونتاج الأيام يدوران قوساً."""
    if 78 <= t < 90:
        ph = ((t - 78) / 6.0) % 1
        a = math.pi * (1 - ph * 2) if ph < 0.5 else math.pi * (1 - (ph - 0.5) * 2)
        x, y = 960 + 760 * math.cos(a), 620 - 460 * math.sin(a)
        if ph < 0.5:
            return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="70" fill="#FFE27A"/><circle cx="{x:.0f}" cy="{y:.0f}" r="105" fill="#FFE27A" opacity="0.25"/>'
        return crescent(x, y)
    p = palette(t)
    if p[0] in (TOD["night"][0],) or 56 <= t < 64:
        return crescent(1560, 170)
    if 64 <= t < 78:
        return ""
    y = 190 + (300 if 40 <= t < 56 else 0) * rng(t, 40, 54)
    return f'<circle cx="300" cy="{y:.0f}" r="80" fill="#FFE27A"/><circle cx="300" cy="{y:.0f}" r="120" fill="#FFE27A" opacity="0.22"/>'


# ------------------------------------------------------------------ عناصر العالم
def hills(t, x0=-2000, x1=8000):
    p = palette(t)
    return (f'<path d="M{x0},760 Q{x0 + 900},560 {x0 + 1800},700 T{x0 + 3600},660 T{x0 + 5400},700 T{x0 + 7200},680 T{x1 + 2000},700 L{x1 + 2000},{GY} L{x0},{GY}Z" fill="{p[2]}"/>'
            f'<path d="M{x0},840 Q{x0 + 1200},720 {x0 + 2400},820 T{x0 + 4800},800 T{x1 + 2000},820 L{x1 + 2000},{GY} L{x0},{GY}Z" fill="{p[3]}"/>')


def ground(t, x0=-2000, x1=10000):
    p = palette(t)
    b = f'<rect x="{x0}" y="{GY}" width="{x1 - x0}" height="900" fill="{p[4]}"/>' + line(f"M{x0},{GY} L{x1},{GY}", 3.4)
    return b


def grass_front(t, x0=-600, x1=8000, wind=0.0):
    """الطبقة 3: عشب مقدّمة يتمايل."""
    p = palette(t)
    c = mix(p[4], "#1A1A1A", 0.25)
    r = random.Random(9)
    b = ""
    x = x0
    while x < x1:
        h = r.uniform(30, 70)
        sw = (6 + 40 * wind) * math.sin(t * 2 + x * 0.01)
        b += line(f"M{x:.0f},{GY + 40} q{sw * 0.4:.0f},{-h / 2:.0f} {sw:.0f},{-h:.0f}", 5, c)
        x += r.uniform(18, 46)
    return b


FLOWER_COLS = ["#FF8FB8", "#FFD23F", "#B08CF0", "#FF7A5C", "#FFFFFF"]


def flower(x, y, h, col, t, wind=0.0, seed=0):
    sw = (5 + 60 * wind) * math.sin(t * 1.3 + seed)
    hx, hy = x + sw, y - h
    b = line(f"M{x},{y} Q{x - 10},{y - h / 2} {hx:.1f},{hy:.1f}", 6 + 6, INK) + line(f"M{x},{y} Q{x - 10},{y - h / 2} {hx:.1f},{hy:.1f}", 6, LEAF_D)
    b += shape(blob(x - 18, y - h * 0.4, 24, 9, seed=seed, amp=0.05, rot=-0.5), LEAF, 2.4)
    for i in range(5):
        a = math.radians(i * 72 + seed * 13)
        b += shape(blob(hx + 26 * math.cos(a), hy + 18 * math.sin(a), 22, 14, seed=seed + i, amp=0.08, rot=a), col, 2.6)
    b += shape(blob(hx, hy, 15, 12, seed=seed + 9, amp=0.06), "#FFB627", 2.6)
    return b


FIELD = [(x, random.Random(x).uniform(160, 360), FLOWER_COLS[i % 5]) for i, x in enumerate(range(-300, 7200, 210))]


def field(t, wind=0.0):
    return "".join(flower(x, GY, h, c, t, wind, seed=i) for i, (x, h, c) in enumerate(FIELD))


def thorn_branch(x, y, t, shake=0.0):
    s = 6 * shake * math.sin(t * 50)
    b = line(f"M{x - 420},{y + 260} Q{x - 160},{y + 60 + s} {x + 140},{y - 20 + s}", 22 + 6, INK) + line(f"M{x - 420},{y + 260} Q{x - 160},{y + 60 + s} {x + 140},{y - 20 + s}", 22, "#5A3E2A")
    for i in range(7):
        u = 0.15 + i * 0.12
        px, py = x - 420 + 560 * u, y + 260 - 280 * u + s
        d = -1 if i % 2 else 1
        b += shape(f"M{px - 8:.0f},{py:.0f} L{px + 4 * d:.0f},{py - 34 * d:.0f} L{px + 8:.0f},{py:.0f}Z", "#3E2A1C", 2.4)
    return b


def mushroom(x, y, t):
    return (shape(f"M{x - 40},{y} Q{x - 50},{y - 120} {x - 30},{y - 170} L{x + 30},{y - 170} Q{x + 50},{y - 120} {x + 40},{y}Z", "#F4E6CC", 3.6)
            + shape(blob(x, y - 200, 220, 80, seed=4, amp=0.03), "#D94A3A", 4)
            + "".join(f'<circle cx="{x + dx}" cy="{y - 220 + dy}" r="{r}" fill="#FFF3E0" stroke="{INK}" stroke-width="2"/>' for dx, dy, r in ((-120, 0, 18), (-30, -40, 22), (80, -10, 16), (150, 20, 12))))


def rain(t, op=1.0):
    r = random.Random(2)
    b = f'<g opacity="{op:.2f}">'
    for i in range(140):
        x0, sp = r.uniform(-200, 2100), r.uniform(900, 1300)
        y = (r.uniform(0, 1200) + t * sp) % 1200 - 100
        x = x0 - 0.25 * y
        b += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x - 10:.0f}" y2="{y + 38:.0f}" stroke="#DDE8F5" stroke-width="2.4" opacity="0.6"/>'
    return b + "</g>"


def wind_lines(t, a, b_):
    if not (a <= t < b_):
        return ""
    u = (t - a) / (b_ - a)
    r = random.Random(5)
    out = ""
    for i in range(10):
        y = r.uniform(150, 800)
        x = 2300 - ((u * 3 + i * 0.17) % 1.2) * 3000
        out += line(f"M{x:.0f},{y:.0f} q160,-30 320,0 t320,0", 4, "#FFFFFF") .replace('stroke="#FFFFFF"', 'stroke="#FFFFFF" opacity="0.55"')
    return out


def firefly(x, y, t, op=1.0):
    g = 0.6 + 0.4 * math.sin(t * 5)
    return (f'<g opacity="{op:.2f}"><circle cx="{x:.0f}" cy="{y:.0f}" r="{90 * g:.0f}" fill="#FFE66B" opacity="0.18"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{34 * g:.0f}" fill="#FFE66B" opacity="0.35"/>'
            + shape(blob(x - 10, y, 14, 9, seed=1, amp=0.05), "#FFF59A", 2) + shape(blob(x + 8, y - 2, 9, 8, seed=2, amp=0.05), "#3A3A3A", 2)
            + f'<circle cx="{x + 11:.0f}" cy="{y - 4:.0f}" r="3" fill="#FFF"/></g>')


def honey_drop(x, y, t, op):
    if op <= 0:
        return ""
    sh = 0.5 + 0.5 * math.sin(t * 6)
    return (f'<g opacity="{op:.2f}"><path d="M{x},{y - 30} Q{x + 22},{y} {x},{y + 18} Q{x - 22},{y} {x},{y - 30}Z" fill="#FFB627" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="{x - 6}" cy="{y + 2}" r="5" fill="#FFF" opacity="{0.5 + 0.5 * sh:.2f}"/>'
            f'<circle cx="{x}" cy="{y}" r="{50 + 10 * sh:.0f}" fill="#FFD66B" opacity="0.2"/></g>')


def sparkle(x, y, t, t0, n=8):
    if not (t0 <= t < t0 + 1.2):
        return ""
    u = eout((t - t0) / 1.2)
    b = ""
    for i in range(n):
        a = i * 2 * math.pi / n
        r = 30 + 110 * u
        b += f'<circle cx="{x + r * math.cos(a):.1f}" cy="{y + r * math.sin(a):.1f}" r="{7 * (1 - u) + 1:.1f}" fill="#FFF3B0" stroke="{INK}" stroke-width="1.5" opacity="{1 - u:.2f}"/>'
    return b


# ------------------------------------------------------------------ نحلة في العالم
def bee(kind, x, y, t, k=1.0, flip=False, **kw):
    bob = 6 * math.sin(t * 4 + x * 0.01) if kw.pop("bob", True) else 0
    return place(draw_bee(kind, t=t, **kw), x, y + bob, k, flip=flip)


def flight(t, keys):
    """مسار طيران بتسهيل بين النقاط + اتجاه الوجه."""
    p = kf(t, keys)
    p2 = kf(t + 0.05, keys)
    return p, (p2[0] < p[0] - 0.5)


# ================================================================== المشاهد
HIVE = (960, 600)
ENT = (HIVE[0], HIVE[1] - 22)            # فتحة الخلية (k=1.1)


def hive_world(t, glow=0.0):
    return hills(t) + ground(t) + hive(HIVE[0], HIVE[1], 1.1, t, glow)


def s1(t):
    """الخروج: شَهدة تنطلق من الفتحة بنابض، تلوّح، ثم ترحل يميناً."""
    w = hive_world(t)
    # الصديقان: دخول متتابع (ظهور + ارتفاع + تكبير)
    for i, (kind, x, fl) in enumerate((("dabdoub", 720, False), ("ibra", 1210, True))):
        e = spring((t - 1.6 - i * 0.17) / 0.7)
        if e <= 0:
            continue
        wave = 2.6 < t < 6.5
        arm = (24 + 10 * math.sin(t * 10), -48) if wave and kind == "dabdoub" else None
        w += f'<g opacity="{clamp(e):.2f}">' + bee(kind, x, 560 + 40 * (1 - e), t, 0.8 * (0.9 + 0.1 * e), flip=fl, mood="smile", armR=arm,
                                                  look=(-0.6 if fl else 0.6, 0.1)) + "</g>"
    e = spring((t - 0.9) / 0.6)
    (x, y), fl = flight(t, [(0.0, ENT), (0.9, ENT), (1.6, (960, 380)), (6.6, (980, 360)), (7.6, (1180, 300)), (10.5, (2600, 240))])
    wave = 3.0 < t < 6.4
    w += bee("shahda", x, y, t, 1.0 * (0.35 + 0.65 * e), flip=fl, mood="joy" if t < 7 else "smile",
             armR=(26 + 12 * math.sin(t * 12), -52) if wave else None, look=(0.3, 0.6) if wave else (0.8, -0.2), tilt=-12 * rng(t, 7.4, 8.0))
    return w, kf(t, [(0, (960, 560, 1.9)), (1.2, (960, 480, 1.15)), (6.6, (960, 470, 1.05)), (8.2, (1300, 420, 1.0)), (12, (1900, 380, 1.0))], eout)


def s2(t):
    """الحقل: تطير بين الزهور وتجمع اللقاح، ودورة فرِحة."""
    tt = t - 12
    w = hills(t, -2000, 9000) + ground(t) + field(t)
    stops = [(0.0, (-200, 400))]
    for i, fx in enumerate((900, 1700, 2600, 3500)):
        fh = [h for (x, h, c) in FIELD if x == min((x for x, _, _ in FIELD), key=lambda q: abs(q - fx))][0]
        top = (min((x for x, _, _ in FIELD), key=lambda q: abs(q - fx)), GY - fh - 60)
        stops += [(1.5 + i * 4.0, (top[0] - 30, top[1] - 120)), (2.5 + i * 4.0, top), (3.6 + i * 4.0, top)]
    stops += [(18.0, (4400, 300))]
    (x, y), fl = flight(tt, stops)
    spin = 360 * rng(tt, 10.2, 11.3, eout) if 10 < tt < 11.5 else 0
    pol = min(1.0, sum(rng(tt, 2.5 + i * 4, 3.6 + i * 4) for i in range(4)) / 4 * 1.0 + 0.0)
    w += bee("shahda", x, y, t, 1.0, flip=fl, mood="joy" if 10 < tt < 12 else "smile", pollen=pol, tilt=spin,
             look=(0.7, 0.8) if any(2.4 + i * 4 < tt < 3.7 + i * 4 for i in range(4)) else (0.8, -0.1))
    w += grass_front(t, -600, 6000)
    return w, (x + 160, 520, 1.0 if not (2.4 < tt % 4 < 3.7) else 1.0)


THORN = (1060, 470)


def s3(t):
    """الإصابة: ريح ← اصطدام بالشوك ← سقوط ← سكون ← محاولة فاشلة."""
    tt = t - 30
    wind = rng(tt, 1.2, 1.8) * (1 - rng(tt, 3.4, 4.2))
    w = hills(t) + ground(t)
    for i, x in enumerate((300, 520, 1500, 1720)):
        w += flower(x, GY, 240 + 40 * (i % 2), FLOWER_COLS[i], t, wind, seed=i)
    w += thorn_branch(*THORN, t, shake=rng(tt, 2.8, 2.9) * (1 - rng(tt, 3.1, 3.6)))
    if tt < 2.85:
        (x, y), fl = flight(tt, [(0.0, (1600, 380)), (1.2, (1450, 400)), (2.85, (THORN[0] + 70, THORN[1] - 30))])
        fl = True
        rot = -40 * wind
        hurt = 0.0
        mood = "worried" if tt > 1.4 else "smile"
    else:
        u = rng(tt, 3.0, 4.6, lambda q: q * q)            # سقوط متسارع
        x = lerp(THORN[0] + 70, 980, eout((tt - 3.0) / 1.6))
        y = lerp(THORN[1] - 30, GY - 30, u) if tt < 4.6 else GY - 30 - 24 * spring((tt - 4.6) / 0.4) * (1 - rng(tt, 4.7, 5.0))
        rot = -200 * rng(tt, 2.9, 4.6, eout) if tt < 7.0 else 0
        hurt = rng(tt, 2.85, 3.0)
        fl = True
        mood = "cry" if tt > 7.2 else "worried"
        if 7.0 <= tt < 11.0:                                 # محاولة الطيران: ترتفع قليلاً، تدور، تقع
            lift = math.sin(math.pi * clamp((tt - 7.8) / 2.0)) * 70
            y = GY - 30 - lift
            rot = 25 * math.sin((tt - 7.8) * 9) * (1 if 7.8 < tt < 9.8 else 0)
    flap = 0 if 4.6 < tt < 7.8 else None                      # سكون تام بعد السقوط
    still = 4.6 < tt < 7.0
    w += bee("shahda", x, y, t, 1.0, flip=fl, mood=mood, hurt=hurt, flap=flap, tilt=rot, bob=not (tt > 3),
             lid=0.6 if still else 0.35, look=(0.2, 0.8) if tt > 9.8 else (0.6, -0.2), tear=1 if tt > 11 else 0)
    w += sparkle(THORN[0] + 60, THORN[1] - 20, t, 32.85, 6)
    # بتلات/أوراق متطايرة مع الريح
    for i in range(8):
        if 31.2 < t < 34.4:
            u = (t - 31.2 - i * 0.12) / 2.6
            if 0 < u < 1:
                w += shape(blob(2000 - 2400 * eout(u), 300 + i * 70 + 40 * math.sin(u * 9), 10, 6, seed=i, amp=0.1), FLOWER_COLS[i % 5], 1.8)
    w += grass_front(t, -600, 2600, wind)
    cam = kf(tt, [(0, (1300, 480, 1.0)), (2.4, (1150, 480, 1.25)), (3.0, (1100, 600, 1.15)), (4.6, (1000, 820, 1.7)), (7.0, (1000, 820, 1.75)),
                  (11.0, (1000, 800, 1.6)), (16.0, (1000, 700, 1.05))])
    return w + wind_lines(t, 31.0, 34.2), cam


def s4(t):
    """القلق: دبدوب يذرع الباب ويفرك يديه، إبرة تحدّق في الأفق، يراع يضيء الليل."""
    tt = t - 46
    w = hive_world(t, glow=rng(tt, 10, 12) * 0.6)
    pace = math.sin(tt * 1.6)
    dx = 720 + 120 * pace
    fl = math.cos(tt * 1.6) < 0
    sleepy = rng(tt, 14, 16)
    w += bee("dabdoub", dx, 560, t, 0.9, flip=fl, mood="worried", armL=(26, -18), armR=(30 + 4 * math.sin(t * 14), -14), lid=0.35 + 0.35 * sleepy,
             look=(0.4, 0.5))
    lean = rng(tt, 1, 2)
    w += bee("ibra", 1260, 520, t, 0.95, flip=False, mood="worried" if tt > 6 else "flat", look=(1, -0.1), tilt=-6 * lean,
             armR=(26, -40) if 4 < tt < 8 else None)
    if tt > 9.5:                                               # اليراع يدخل بنابض
        e = spring((tt - 9.5) / 0.9)
        fx, fy = lerp((1900, 300), (1000, 380), e), 0
        w += firefly(fx[0] if isinstance(fx, tuple) else fx, (fx[1] if isinstance(fx, tuple) else 380) + 10 * math.sin(t * 3), t, clamp(e))
    if tt > 15.5:                                              # إبرة تربّت على دبدوب
        w += line(f"M{1200},{520} Q{1000},{470} {dx + 40:.0f},{520}", 0.01, INK)
    shots = [(0, (960, 520, 1.0)), (3.5, (960, 520, 1.0)), (4.0, (760, 540, 1.7)), (7.5, (760, 540, 1.75)), (8.0, (1260, 500, 1.8)),
             (9.4, (1270, 500, 1.85)), (9.9, (980, 500, 1.05)), (18, (980, 500, 1.12))]
    cam = kf(tt, shots, eout)
    return w, cam


MUSH = (900, GY)
SNAIL_X = 1150


def s5(t):
    """العلاج: مطر وفطر، بُطء يصل ببطء ويضمّد، ثم مونتاج الأيام والتدريب، ثم فكّ الضماد."""
    tt = t - 64
    w = hills(t) + ground(t) + mushroom(*MUSH, t)
    sx = kf(tt, [(1.5, 2100), (8.0, SNAIL_X)], lambda q: q)  if False else kf(tt, [(1.5, 2100), (8.0, SNAIL_X)])
    w += place(draw_snail(t, look=(-0.8, 0.3), mood="smile" if tt > 8 else "flat", stretch=0.3 * math.sin(tt * 2) if tt < 8 else 0,
                          hold_leaf=1.0 - rng(tt, 9.0, 9.6) if tt < 12 else (rng(tt, 26.0, 26.6) * (1 - rng(tt, 27.5, 28.0)))), sx, GY, 1.0)
    wrap = rng(tt, 9.2, 12.5)
    if tt > 26.4:
        wrap = 1 - rng(tt, 26.6, 27.6)
    hurt = 1.0 - rng(tt, 27.4, 28.4)
    # التدريب في مونتاج الأيام: قفزات تزداد
    y = GY - 70
    mood = "cry" if tt < 9 else ("worried" if tt < 12 else "smile")
    flap = 0 if tt < 13.8 else None
    tilt = 0
    if 14 <= tt < 26:
        for i, (a, h) in enumerate(((14.4, 30), (17.4, 70), (20.4, 130), (23.0, 200))):
            if a <= tt < a + 2.6:
                y -= h * math.sin(math.pi * clamp((tt - a) / 2.6)) if i < 3 else h * rng(tt, a, a + 0.9, eout)
                tilt = 15 * math.sin((tt - a) * 10) * (1 if i < 2 else 0.3)
        if tt >= 25.6:
            y -= 200
        mood = "worried" if tt < 20 else "joy"
    if tt >= 26:
        y = GY - 270 + 200 * 0 + 6 * math.sin(t * 3)
    w += bee("shahda", MUSH[0] + 10, y, t, 1.0, flip=False, mood=mood, hurt=hurt, wrap=wrap, flap=flap, tilt=tilt, bob=tt > 13.8,
             look=(0.9, 0.2) if tt > 6 else (0.2, 0.8), tear=1 if tt < 8 else 0)
    w += sparkle(MUSH[0] + 30, GY - 330, t, 64 + 28.2, 10)
    w += grass_front(t, -600, 2600)
    if tt < 14:
        w += rain(t, 1 - rng(tt, 12.5, 14))
    shots = [(0, (900, 820, 1.7)), (1.4, (900, 820, 1.75)), (1.5, (1900, 860, 1.8)), (3.4, (1880, 860, 1.8)), (3.5, (1000, 760, 1.05)),
             (8.0, (1020, 780, 1.15)), (9.0, (980, 800, 1.6)), (12.6, (990, 800, 1.65)), (13.5, (1000, 620, 0.95)), (26.0, (1000, 620, 0.95)),
             (26.4, (960, 720, 1.6)), (30, (960, 700, 1.5))]
    return w, kf(tt, shots, eout)


def s6(t):
    """العودة: شكر بُطء، انطلاق بنابض، طيران فوق الحقل نحو الخلية."""
    tt = t - 94
    if tt < 5.5:
        w = hills(t) + ground(t) + mushroom(*MUSH, t)
        w += place(draw_snail(t, look=(-0.8, -0.4), mood="smile", stretch=0.2 * math.sin(t * 3)), SNAIL_X, GY, 1.0)
        bow = math.sin(math.pi * clamp((tt - 0.6) / 1.4))
        up = spring((tt - 3.0) / 0.8)
        x = lerp(MUSH[0] + 10, SNAIL_X - 200, rng(tt, 0, 0.8))
        y = GY - 270 + 120 * rng(tt, 0, 0.8) - 600 * eout((tt - 3.4) / 1.6) * (tt > 3.4)
        w += bee("shahda", x, y, t, 1.0, mood="smile" if tt < 3 else "joy", tilt=20 * bow - 20 * up * (tt < 3.6), armR=(24, -20) if 0.8 < tt < 2.4 else None,
                 look=(0.8, 0.4))
        w += grass_front(t, -600, 2600)
        return w, kf(tt, [(0, (1000, 740, 1.35)), (3.0, (1020, 720, 1.4)), (5.5, (1050, 420, 1.0))], eout)
    u = (tt - 5.5) / 10.5
    w = hills(t, -2000, 9000) + ground(t) + field(t)
    x = lerp(200, 5200, sm(u))
    y = 320 + 60 * math.sin(u * 9)
    w += bee("shahda", x, y, t, 1.0, mood="joy", tilt=6 * math.sin(t * 3), look=(1, 0))
    hx = 6200
    w += hive(hx, 620, 1.1, t) if x > 3800 else ""
    w += grass_front(t, -600, 6500)
    return w, (x + 260 * rng(tt, 13, 16), 520, 1.0 - 0.15 * rng(tt, 13, 16))


CROWD = [("dabdoub", 0.55, -1), ("ibra", 0.55, 1), ("shahda", 0.55, -1), ("dabdoub", 0.5, 1), ("ibra", 0.5, -1), ("shahda", 0.5, 1)]


def s7(t):
    """الفرح: دبدوب يراها فيتجمّد (سكون)، ثم انفجار الفرح، خروج متتابع، عناق، رقصة الاهتزاز."""
    tt = t - 110
    w = hive_world(t, glow=0.4 + 0.3 * math.sin(t * 2))
    # شَهدة تقترب من اليمين
    if tt < 4.0:
        sx, sy = lerp((2500, 330), (1260, 470), eout(tt / 3.6))
    else:
        sx, sy = 1180, 470
    hug = rng(tt, 4.0, 4.6, spring) if tt < 9 else 1 - rng(tt, 9, 9.4)
    # دبدوب
    if tt < 1.6:
        dx, dfl, dmood, dlook = 720 + 80 * math.sin(tt * 1.6), math.cos(tt * 1.6) < 0, "worried", (0.4, 0.5)
    elif tt < 3.6:                                             # تجمّد — سكون
        dx, dfl, dmood, dlook = 720 + 80 * math.sin(1.6 * 1.6), False, "flat", (1, -0.1)
    else:
        dx, dfl, dmood, dlook = lerp(720 + 80 * math.sin(2.56), sx - 150, rng(tt, 3.6, 4.4, eout)), False, "joy", (1, 0)
    frozen = 1.6 <= tt < 3.6
    dance = 9.4 <= tt < 13.0
    if dance:                                                  # رقصة الاهتزاز: مسار ∞ واهتزاز البطن
        ph = (tt - 9.4) / 3.6 * 2 * math.pi
        sx, sy = 960 + 200 * math.sin(ph), 300 + 70 * math.sin(2 * ph)
    w += bee("dabdoub", dx, 500, t, 0.95, flip=dfl, mood=dmood, look=dlook, lid=0.0 if frozen else 0.3, flap=0 if frozen else None,
             bob=not frozen, armR=(30, -30) if tt > 4 else (26, -18), squash=0.6 * math.sin(t * 20) if 4 < tt < 9 else 0)
    # الحشد: خروج متتابع (فارق 5 إطارات) بنابض: ظهور + تكبير + ارتفاع
    for i, (kind, k, side) in enumerate(CROWD):
        st = 4.6 + i * 5 / 30
        e = spring((tt - st) / 0.6)
        if e <= 0:
            continue
        ang = (tt - st) * 1.4 + i
        tx = 960 + side * (240 + 50 * i) + 30 * math.sin(ang)
        ty = 260 + 40 * i % 120 + 20 * math.cos(ang)
        px, py = lerp(ENT, (tx, ty), clamp(e))
        if dance:
            a = i * 2 * math.pi / 6 + (tt - 9.4) * 0.8
            px, py = 960 + 380 * math.cos(a), 330 + 160 * math.sin(a)
        w += f'<g opacity="{clamp(e * 1.4):.2f}">' + bee(kind, px, py, t, k * (0.4 + 0.6 * clamp(e)), flip=side < 0, mood="joy", scarf=False) + "</g>"
    # إبرة تصل بعد الحشد
    ie = spring((tt - 6.0) / 0.8)
    ix = lerp(1500, sx + 150, clamp(ie)) if not dance else 960 - 200 * math.sin((tt - 9.4) / 3.6 * 2 * math.pi)
    iy = 470 if not dance else 300 - 70 * math.sin(2 * (tt - 9.4) / 3.6 * 2 * math.pi)
    if tt > 5.4:
        w += bee("ibra", ix, iy, t, 0.95, flip=not dance, mood="joy", look=(-1, 0), armR=(26, -30) if 6 < tt < 9 else None)
    wig = 25 * math.sin(t * 22) if dance else 0
    w += bee("shahda", sx, sy, t, 1.0, flip=True, mood="joy" if tt > 3.6 else "smile", tilt=wig, armR=(26, -30) if 4 < tt < 9 else None,
             look=(1, 0), blush=hug)
    # الختام: الثلاثة عند الباب، قطرة عسل، سكون
    if tt >= 13.0:
        w = hive_world(t, glow=0.6)
        for kind, x, fl, k in (("dabdoub", 760, False, 0.9), ("shahda", 960, False, 1.0), ("ibra", 1160, True, 0.9)):
            w += bee(kind, x, 470, t, k, flip=fl, mood="joy", look=(0.0, 0.4), bob=False, flap=0)
        w += honey_drop(960, 300, t, rng(tt, 13.3, 13.9, spring))
    shots = [(0, (900, 500, 1.15)), (1.5, (760, 500, 1.6)), (3.6, (760, 500, 1.62)), (3.7, (960, 470, 1.05)), (9.3, (960, 450, 1.0)),
             (9.4, (960, 380, 0.95)), (13.0, (960, 380, 0.95)), (13.05, (960, 430, 1.35)), (15, (960, 430, 1.42))]
    return w, kf(tt, shots, eout)


SCENES = [(0, 12, s1), (12, 30, s2), (30, 46, s3), (46, 64, s4), (64, 94, s5), (94, 110, s6), (110, 125.1, s7)]
GRADE_OP = 0.16


def frame(t):
    for a, b, fn in SCENES:
        if a <= t < b:
            world, (cx, cy, z) = fn(t)
            break
    p = palette(t)
    fade = max(1 - rng(t, 0, 0.35), rng(t, 124.0, 125.0))
    # قطع بين المشاهد: وميض أسود قصير يسبق الانتقال
    for a, b, fn in SCENES[1:]:
        if a - 0.12 <= t < a + 0.12:
            fade = max(fade, 1 - abs(t - a) / 0.12)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{bg(t)}{sun_moon(t)}'
            f'<g transform="translate(960,540) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>'
            f'<rect width="{W}" height="{H}" fill="{p[5]}" style="mix-blend-mode:soft-light" opacity="{GRADE_OP}"/>'
            f'<rect width="{W}" height="{H}" filter="url(#gr)" opacity="0.07"/>'
            f'<rect width="{W}" height="{H}" fill="url(#vg)"/>'
            f'<rect width="{W}" height="{H}" fill="#000" opacity="{clamp(fade):.3f}"/></svg>')


# المؤثرات تسبق الحدث بإطارين-ثلاثة (قاعدة المهارة)
LEAD = 0.08
EVENTS = sorted([(round(x - LEAD, 3), k) for x, k in [
    (0.0, "birds"), (0.05, "whoosh"), (1.6, "pop"), (1.77, "pop"), (3.0, "giggle"), (7.6, "whoosh"), (12.0, "field"),
    (14.5, "collect"), (18.5, "collect"), (22.5, "collect"), (26.5, "collect"), (22.2, "whee"), (31.0, "wind"),
    (32.85, "rip"), (34.6, "thud"), (34.6, "silence"), (37.8, "flap_try"), (39.8, "thud"), (41.0, "sob"), (46.0, "evening"),
    (50.0, "worry"), (55.5, "night"), (56.0, "firefly"), (64.0, "rain"), (65.5, "slime"), (73.2, "wrap"), (78.0, "days"),
    (78.4, "flap_try"), (81.4, "flap_try"), (84.4, "flap_try"), (87.0, "flap_ok"), (90.6, "unwrap"), (92.2, "shine"),
    (94.6, "thanks"), (97.0, "liftoff"), (99.5, "field"), (110.0, "birds"), (111.6, "gasp"), (113.6, "zoom"), (114.0, "hug"),
    (114.6, "crowd"), (119.4, "dance"), (123.3, "honey"), (124.0, "end")]])


if __name__ == "__main__":
    mode = sys.argv[1]
    out = f"{S}/frames"
    os.makedirs(out, exist_ok=True)
    if mode == "--still":
        ts = [float(x) for x in sys.argv[2].split(",")]
        man = []
        for t in ts:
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
