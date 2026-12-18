"""«ماما زمانها جاية» — نسخة الرسوم المسطّحة (Flat 2D Vector) بأسلوب كتب قصص الأطفال.
0 → 80.6 ث (من «ماما زمانها» الأولى حتى الثانية). كل مشهد يطابق سطره في الأغنية وتوقيته.
frame(t) ← SVG كامل 1080×1920. الشخصيات مبنية على هيكل عظمي (rig2d) مع IK للأقدام."""
import math, random, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cast as K
from cast import SKIN, SKIN_D, INK
from look import defs, DEFS, lg, rg, mixc, _smooth, _limb, W, H
from rig2d import ease, smooth

DUR = 80.6
FONT = "Baloo Bhaijaan 2, DejaVu Sans, sans-serif"
WORDS = [(s - 30.9, e - 30.9, w) for s, e, w in json.load(open(os.path.join(HERE, "..", "mv2", "words-asr.json")))]
WORDS = [x for x in WORDS if -1 < x[0] < 82]


def voice(t):
    """فتحة الفم أثناء الغناء (من توقيت الكلمات)."""
    for s, e, _ in WORDS:
        if s <= t < e:
            return 0.25 + 0.55 * abs(math.sin((t - s) / max(0.2, e - s) * math.pi * max(1, round((e - s) / 0.35))))
    return 0.0


def lerp(a, b, u):
    return a + (b - a) * u


def pop(u):
    """ظهور مع ارتداد (overshoot) ناعم."""
    u = max(0.0, min(1.0, u))
    return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2 if u < 1 else 1.0


def win(t, a, b, fi=0.25, fo=0.25):
    if t < a or t > b:
        return 0.0
    return min(1.0, (t - a) / fi if fi else 1, (b - t) / fo if fo else 1)


def cam(body, z=1.0, cx=540, cy=960, rot=0.0):
    return f'<g transform="translate(540 960) rotate({rot:.2f}) scale({z:.4f}) translate({-cx:.1f} {-cy:.1f})">{body}</g>'


def pose(r, **a):
    for k, v in a.items():
        r[k].a = v


def draw(r, x, y, sc=1.0, facing=1, expr="smile", look=(0, 0), blink=0.0, sing=0.0, sway=0.0):
    K.finish_head(r, expr, look, blink, sing)
    if r.kind == "mother":
        r.part("skirt", 5, K.skirt_svg(r, sway))
    return K.place(r, x, y, sc, facing)


def blink_at(t, seed=0):
    p = (t + seed * 1.7) % 3.3
    return max(0.0, 1 - abs(p - 0.1) / 0.08) if p < 0.2 else 0.0


def hand_pos(r, nm, x, y, sc, facing):
    """موضع اليد على الشاشة بعد وضع الشخصية."""
    r["root"].x, r["root"].y, r["root"].sx, r["root"].sy = x, y, sc * facing, sc
    return r.world("hand" + nm, 0, 6)


# ───────────────────────── العالم (ألوان كتب القصص المشرقة) ─────────────────────────
PASTEL = ["#FFB4A2", "#FFD6A5", "#A0E7E5", "#B9FBC0", "#CDB4DB", "#FDFFB6", "#9BF6FF", "#FFC6FF"]


def sky(t, top="#7CC8F2", bot="#DFF4FF", sun=True):
    o = f'<rect x="-1500" y="-1500" width="4080" height="4920" fill="{lg("sky4", [(0, top), (1, bot)])}"/>'
    if sun:
        o += f'<circle cx="860" cy="300" r="{230 + 8 * math.sin(t * 2):.0f}" fill="{rg("sunh", "#FFF3B0", 0.8)}"/>'
        o += '<circle cx="860" cy="300" r="96" fill="#FFE066"/>'
        for k in range(12):
            a = k * 30 + t * 12
            o += (f'<path d="M{860 + 120 * math.cos(math.radians(a)):.0f},{300 + 120 * math.sin(math.radians(a)):.0f} '
                  f'L{860 + 160 * math.cos(math.radians(a)):.0f},{300 + 160 * math.sin(math.radians(a)):.0f}" stroke="#FFE066" stroke-width="14" stroke-linecap="round"/>')
    for i, (x0, y0, s) in enumerate(((100, 260, 1.0), (560, 160, 0.8), (980, 520, 0.9), (-200, 600, 0.7))):
        x = (x0 + t * 22 * s + 300) % 1700 - 300
        o += cloud(x, y0, s)
    return o


def cloud(x, y, s):
    return (f'<g transform="translate({x:.0f},{y}) scale({s})"><ellipse cx="0" cy="0" rx="110" ry="54" fill="#FFFFFF"/>'
            '<circle cx="-50" cy="-30" r="56" fill="#FFFFFF"/><circle cx="30" cy="-50" r="66" fill="#FFFFFF"/>'
            '<ellipse cx="0" cy="22" rx="110" ry="20" fill="#E3F2FB"/></g>')


def houses(off, base, seed=5, sc=1.0, x0=-700, x1=1900):
    """صفّ بيوت ملوّنة بسيطة (يُزاح بـ off للمنظور المتحرّك)."""
    rnd = random.Random(seed)
    o = ""
    x = x0 - (off % 2400)
    while x < x1 + 2400:
        w, h = rnd.uniform(240, 340) * sc, rnd.uniform(420, 700) * sc
        if x + w > x0 - 400 and x < x1 + 400:
            c = rnd.choice(PASTEL)
            o += f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{c}"/>'
            o += f'<path d="M{x - 16:.0f},{base - h:.0f} L{x + w / 2:.0f},{base - h - 110 * sc:.0f} L{x + w + 16:.0f},{base - h:.0f} Z" fill="{mixc(c, "#C0504D", 0.55)}"/>'
            for r_ in range(int(h / (190 * sc))):
                for k in range(2):
                    wx, wy = x + w * (0.18 + 0.42 * k), base - h + 60 * sc + r_ * 190 * sc
                    o += f'<rect x="{wx:.0f}" y="{wy:.0f}" width="{w * 0.24:.0f}" height="{100 * sc:.0f}" rx="{14 * sc:.0f}" fill="#FFFFFF"/>'
                    o += f'<rect x="{wx + 6:.0f}" y="{wy + 6:.0f}" width="{w * 0.24 - 12:.0f}" height="{100 * sc - 12:.0f}" rx="{10 * sc:.0f}" fill="#8FD3F4"/>'
                    o += f'<rect x="{wx - 8:.0f}" y="{wy + 96 * sc:.0f}" width="{w * 0.24 + 16:.0f}" height="{14 * sc:.0f}" rx="6" fill="{mixc(c, "#000000", 0.2)}"/>'
            o += f'<rect x="{x + w * 0.4:.0f}" y="{base - 150 * sc:.0f}" width="{w * 0.2:.0f}" height="{150 * sc:.0f}" rx="{30 * sc:.0f}" fill="{mixc(c, "#6B4423", 0.6)}"/>'
        x += w + rnd.uniform(20, 70) * sc
    return o


def trees(off, base, seed=9, sc=1.0):
    rnd = random.Random(seed)
    o = ""
    x = -600 - (off % 1800)
    while x < 3000:
        if -300 < x < 1400:
            s = rnd.uniform(0.8, 1.2) * sc
            o += f'<rect x="{x - 12 * s:.0f}" y="{base - 170 * s:.0f}" width="{24 * s:.0f}" height="{170 * s:.0f}" fill="#8A5A34"/>'
            o += f'<circle cx="{x:.0f}" cy="{base - 230 * s:.0f}" r="{90 * s:.0f}" fill="#5DBB63"/><circle cx="{x - 50 * s:.0f}" cy="{base - 190 * s:.0f}" r="{60 * s:.0f}" fill="#4CAF50"/>'
            o += f'<circle cx="{x + 40 * s:.0f}" cy="{base - 260 * s:.0f}" r="{30 * s:.0f}" fill="#7ED486"/>'
        x += rnd.uniform(420, 700) * sc
    return o


def street(t, off, gy=1640):
    o = sky(t)
    o += f'<path d="M-800,{gy - 380} Q100,{gy - 560} 700,{gy - 400} T2000,{gy - 420} L2000,{gy} L-800,{gy} Z" fill="#A8DF8E"/>'
    o += houses(off * 0.5, gy - 60, 5, 0.9)
    o += trees(off * 0.75, gy - 40, 9)
    o += f'<rect x="-1200" y="{gy - 60}" width="3600" height="70" fill="#F4E3C3"/>'
    o += f'<rect x="-1200" y="{gy}" width="3600" height="900" fill="{lg("road4", [(0, "#E9C99A"), (1, "#D9AE78")])}"/>'
    for k in range(-2, 9):
        x = k * 220 - (off % 220)
        o += f'<rect x="{x:.0f}" y="{gy + 6}" width="200" height="14" rx="7" fill="#F7DDB0"/>'
    for k in range(-1, 6):
        x = k * 420 - (off * 1.25 % 420)
        o += f'<ellipse cx="{x + 60:.0f}" cy="{gy + 200}" rx="30" ry="10" fill="#C99A62"/>'
    return o


def bunting(t, y, off=0, x0=-200, x1=1300):
    o = f'<path d="M{x0},{y} Q{(x0 + x1) / 2},{y + 80} {x1},{y}" fill="none" stroke="#6B4423" stroke-width="4"/>'
    n = 14
    for i in range(n):
        u = i / (n - 1)
        x = x0 + (x1 - x0) * u - off % 1
        yy = y + 80 * 4 * u * (1 - u) * 0.5 * 2 / 2 + 4
        c = PASTEL[i % len(PASTEL)] if i % 2 else "#FF6B6B"
        sw = 6 * math.sin(t * 3 + i)
        o += f'<path d="M{x - 26:.0f},{yy:.0f} L{x + 26:.0f},{yy:.0f} L{x + sw:.0f},{yy + 58:.0f} Z" fill="{c}"/>'
    return o


def room(t, clock_hm=None, knock=0.0, door_x=None):
    """غرفة البيت المشرقة: حائط كريمي منقّط، نافذة كبيرة على الشارع، ساعة حائط، أرضية خشبية، سجادة."""
    o = f'<rect x="-1500" y="-1500" width="4080" height="4920" fill="{lg("wall4", [(0, "#FFF1D6"), (1, "#FCE0B8")])}"/>'
    rnd = random.Random(2)
    for i in range(60):
        o += f'<circle cx="{rnd.uniform(-300, 1400):.0f}" cy="{rnd.uniform(-200, 1500):.0f}" r="7" fill="#F6CF9A" opacity="0.7"/>'
    # النافذة
    wx, wy, ww, wh = 600, 640, 560, 640
    o += f'<clipPath id="win4"><rect x="{wx - ww / 2}" y="{wy - wh / 2}" width="{ww}" height="{wh}" rx="20"/></clipPath>'
    inner = sky(t) + houses(t * 10, wy + wh / 2 + 10, 21, 0.55) + trees(t * 14, wy + wh / 2 + 20, 4, 0.6)
    o += f'<g clip-path="url(#win4)">{inner}</g>'
    o += f'<rect x="{wx - ww / 2}" y="{wy - wh / 2}" width="{ww}" height="{wh}" rx="20" fill="none" stroke="#FFFFFF" stroke-width="30"/>'
    o += f'<rect x="{wx - 8}" y="{wy - wh / 2}" width="16" height="{wh}" fill="#FFFFFF"/><rect x="{wx - ww / 2}" y="{wy - 8}" width="{ww}" height="16" fill="#FFFFFF"/>'
    o += f'<rect x="{wx - ww / 2 - 50}" y="{wy + wh / 2 + 6}" width="{ww + 100}" height="34" rx="10" fill="#E9A86A"/>'
    for s in (-1, 1):
        cx = wx + s * (ww / 2 + 60)
        o += f'<path d="M{cx - 70},{wy - wh / 2 - 70} L{cx + 70},{wy - wh / 2 - 70} Q{cx + 40 + 8 * math.sin(t)},{wy + 80} {cx + 54},{wy + wh / 2 + 110} L{cx - 54},{wy + wh / 2 + 110} Q{cx - 40},{wy + 80} {cx - 70},{wy - wh / 2 - 70} Z" fill="#FF8FA3"/>'
        for k in range(4):
            o += f'<circle cx="{cx - 30 + k * 20}" cy="{wy - 120 + k * 90}" r="10" fill="#FFFFFF" opacity="0.6"/>'
    o += f'<rect x="{wx - ww / 2 - 140}" y="{wy - wh / 2 - 90}" width="{ww + 280}" height="20" rx="10" fill="#C07A4A"/>'
    # الساعة
    if clock_hm is not None:
        o += clock(170, 520, 120, *clock_hm)
    # إطار صورة ونبتة
    o += '<rect x="940" y="420" width="150" height="190" rx="10" fill="#C07A4A"/><rect x="956" y="436" width="118" height="158" rx="6" fill="#B9FBC0"/>'
    o += '<path d="M970,580 L1000,520 L1030,560 L1050,530 L1070,580 Z" fill="#5DBB63"/><circle cx="1050" cy="480" r="16" fill="#FFE066"/>'
    # الأرضية
    o += f'<rect x="-1500" y="1500" width="4080" height="1500" fill="{lg("flr4", [(0, "#E2A66A"), (1, "#C98A52")])}"/>'
    for k in range(-6, 12):
        o += f'<rect x="{k * 180}" y="1500" width="6" height="1500" fill="#C98A52" opacity="0.6"/>'
    o += '<rect x="-1500" y="1488" width="4080" height="24" fill="#B8743E"/>'
    o += '<ellipse cx="560" cy="1720" rx="520" ry="120" fill="#7FC8F8"/><ellipse cx="560" cy="1720" rx="440" ry="90" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-dasharray="26 18"/>'
    o += '<g transform="translate(70,1500)"><path d="M-50,0 L-38,-110 L38,-110 L50,0 Z" fill="#FF8FA3"/>'
    for a in (-40, -15, 10, 35):
        o += f'<path d="M0,-110 Q{a * 2},-220 {a * 3},-300" fill="none" stroke="#4CAF50" stroke-width="14" stroke-linecap="round"/><ellipse cx="{a * 3}" cy="-300" rx="26" ry="14" fill="#5DBB63" transform="rotate({a} {a * 3} -300)"/>'
    o += '</g>'
    return o


def clock(x, y, r, hh, mm):
    o = f'<g transform="translate({x},{y})"><circle r="{r + 22}" fill="#FF8FA3"/><circle r="{r}" fill="#FFFFFF"/>'
    for k in range(12):
        a = math.radians(k * 30)
        rr = r * (0.8 if k % 3 else 0.74)
        w = 10 if k % 3 == 0 else 6
        o += f'<line x1="{rr * math.sin(a):.1f}" y1="{-rr * math.cos(a):.1f}" x2="{r * 0.9 * math.sin(a):.1f}" y2="{-r * 0.9 * math.cos(a):.1f}" stroke="#4A3B5C" stroke-width="{w}" stroke-linecap="round"/>'
    ah = math.radians((hh % 12) * 30 + mm * 0.5)
    am = math.radians(mm * 6)
    o += f'<line x1="0" y1="0" x2="{r * 0.5 * math.sin(ah):.1f}" y2="{-r * 0.5 * math.cos(ah):.1f}" stroke="#4A3B5C" stroke-width="16" stroke-linecap="round"/>'
    o += f'<line x1="0" y1="0" x2="{r * 0.78 * math.sin(am):.1f}" y2="{-r * 0.78 * math.cos(am):.1f}" stroke="#E94F6A" stroke-width="10" stroke-linecap="round"/>'
    o += '<circle r="14" fill="#4A3B5C"/></g>'
    return o


def shadow(x, y, w, op=0.18):
    return f'<ellipse cx="{x:.0f}" cy="{y + 4:.0f}" rx="{w:.0f}" ry="{w * 0.16:.0f}" fill="#5A3A22" opacity="{op}"/>'


# ───────────────────────── اللعب والطيور والفقاعات ─────────────────────────
def ball(x, y, r=40, rot=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})"><circle r="{r}" fill="#FF6B6B"/>'
            f'<path d="M{-r},0 Q0,{-r * 0.5} {r},0" fill="none" stroke="#FFFFFF" stroke-width="{r * 0.22:.0f}"/>'
            f'<path d="M0,{-r} Q{r * 0.5},0 0,{r}" fill="none" stroke="#FFE066" stroke-width="{r * 0.22:.0f}"/>'
            f'<circle cx="{-r * 0.35:.0f}" cy="{-r * 0.4:.0f}" r="{r * 0.18:.0f}" fill="#FFFFFF" opacity="0.6"/></g>')


def drum(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s})"><rect x="-44" y="-30" width="88" height="64" fill="#4D96FF"/>'
            '<path d="M-44,-20 L-22,30 L0,-20 L22,30 L44,-20" fill="none" stroke="#FFE066" stroke-width="7"/>'
            '<ellipse cx="0" cy="-30" rx="44" ry="14" fill="#FFF4DE" stroke="#E9A86A" stroke-width="5"/><ellipse cx="0" cy="34" rx="44" ry="12" fill="#3A78D4"/></g>')


def doll(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s})"><path d="M-30,40 L30,40 L16,-6 L-16,-6 Z" fill="#FF8FA3"/>'
            f'<circle cx="0" cy="-26" r="24" fill="{SKIN}"/><path d="M-26,-30 Q0,-60 26,-30 Q20,-44 0,-46 Q-20,-44 -26,-30 Z" fill="#E9A23B"/>'
            '<circle cx="-8" cy="-26" r="3.5" fill="#2A1C18"/><circle cx="8" cy="-26" r="3.5" fill="#2A1C18"/><path d="M-6,-16 Q0,-11 6,-16" fill="none" stroke="#2A1C18" stroke-width="2.5"/></g>')


def car(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s})"><path d="M-56,10 L-56,-14 L-30,-16 L-16,-40 L24,-40 L38,-16 L56,-12 L56,10 Z" fill="#FFD23F"/>'
            '<path d="M-10,-34 L20,-34 L30,-18 L-20,-18 Z" fill="#9BF6FF"/><circle cx="-30" cy="12" r="14" fill="#3A3F4A"/><circle cx="30" cy="12" r="14" fill="#3A3F4A"/>'
            '<circle cx="-30" cy="12" r="5" fill="#DDD"/><circle cx="30" cy="12" r="5" fill="#DDD"/></g>')


def bag(x, y, sc, t, g=0.0, d=0.0, gh=0.0, dh=0.0, rot=0.0, toys=0):
    """الشنطة المنسوجة؛ نقطة الإمساك أعلى المقبض (0,0). g/d ظهور الوزّة/البطّة، gh/dh فتح المنقار."""
    o = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({sc:.3f})">'
    o += '<path d="M-48,70 Q-50,-10 0,-6 Q50,-10 48,70" fill="none" stroke="#8A5A28" stroke-width="12" stroke-linecap="round"/>'
    if toys:
        o += ball(40, 66, 30) + doll(-46, 64, 0.8, -12)
    if g > 0:
        bob = 4 * math.sin(t * 6)
        o += f'<g transform="translate(-34,{80 + 220 * (1 - g) + bob:.1f}) scale(0.62)">{K.goose(t, gh)}</g>'
    if d > 0:
        bob = 4 * math.sin(t * 6 + 1.3)
        o += f'<g transform="translate(46,{66 + 184 * (1 - d) + bob:.1f}) scale(-0.55,0.55)">{K.duck(t, dh)}</g>'
    o += f'<path d="M-92,70 L92,70 L76,236 Q0,252 -76,236 Z" fill="{lg("bag4", [(0, "#F2B766"), (1, "#C98A3A")])}"/>'
    for k in range(5):
        o += f'<path d="M-86,{98 + k * 30} L86,{98 + k * 30}" stroke="#B07A30" stroke-width="4" opacity="0.6"/>'
    for k in range(-3, 4):
        o += f'<path d="M{k * 24},74 L{k * 21},240" stroke="#B07A30" stroke-width="3" opacity="0.35"/>'
    o += '<path d="M-92,70 L92,70 L90,90 L-90,90 Z" fill="#E94F6A"/>'
    o += '</g>'
    return o


TEXT = False   # طلب المستخدم: بدون عبارات مكتوبة داخل المشاهد


def bubble(x, y, text, s=1.0, col="#FFFFFF", ink="#E94F6A", tail=(-1, 1), size=96):
    if s <= 0.01 or not TEXT:
        return ""
    w = max(160, len(text) * size * 0.5 + 80)
    h = size * 1.5
    tx, ty = tail
    o = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">'
    o += f'<path d="M{tx * w * 0.18:.0f},{h * 0.3:.0f} L{tx * w * 0.42:.0f},{h * 0.9:.0f} L{tx * w * 0.02:.0f},{h * 0.34:.0f} Z" fill="{col}" stroke="#4A3B5C" stroke-width="6" stroke-linejoin="round"/>'
    o += f'<rect x="{-w / 2:.0f}" y="{-h / 2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{h / 2:.0f}" fill="{col}" stroke="#4A3B5C" stroke-width="6"/>'
    o += f'<rect x="{-w / 2 + 14:.0f}" y="{h * 0.14:.0f}" width="{w - 28:.0f}" height="{h * 0.26:.0f}" rx="{h * 0.13:.0f}" fill="{col}"/>'
    o += f'<text x="0" y="{size * 0.36:.0f}" font-family="{FONT}" font-weight="800" font-size="{size}" fill="{ink}" text-anchor="middle" direction="rtl">{text}</text>'
    o += '</g>'
    return o


def sparkle(x, y, s, col="#FFE066", rot=0):
    if s <= 0:
        return ""
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.3f})">'
            f'<path d="M0,-40 Q6,-6 40,0 Q6,6 0,40 Q-6,6 -40,0 Q-6,-6 0,-40 Z" fill="{col}"/></g>')


def sparkles(t, cx, cy, rad, n=8, seed=1, col="#FFE066", amp=1.0):
    rnd = random.Random(seed)
    o = ""
    for i in range(n):
        a = rnd.uniform(0, 6.28) + t * 0.6
        rr = rad * rnd.uniform(0.6, 1.1)
        ph = (t * rnd.uniform(0.8, 1.4) + rnd.random()) % 1
        o += sparkle(cx + rr * math.cos(a), cy + rr * math.sin(a), amp * 0.6 * math.sin(ph * math.pi), col, t * 90 + i * 20)
    return o


def heart(x, y, s, col="#FF6B8A"):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})"><path d="M0,30 C-60,-10 -40,-60 0,-30 C40,-60 60,-10 0,30 Z" fill="{col}"/>'
            '<circle cx="-18" cy="-26" r="7" fill="#FFFFFF" opacity="0.6"/></g>')


def page_frame(t):
    """إطار صفحة كتاب القصص (للقصة داخل القصة)."""
    o = ('<path fill-rule="evenodd" fill="#FFF8EC" d="M-200,-200 H1280 V2120 H-200 Z '
         'M60,90 Q540,70 1020,90 Q1036,960 1020,1830 Q540,1850 60,1830 Q44,960 60,90 Z"/>')
    o += '<path d="M60,90 Q540,70 1020,90 Q1036,960 1020,1830 Q540,1850 60,1830 Q44,960 60,90 Z" fill="none" stroke="#E9C99A" stroke-width="10"/>'
    o += '<path d="M1020,1700 Q960,1760 900,1830 L1020,1830 Z" fill="#F4E3C3"/>'
    for k in range(6):
        o += f'<path d="M{16 + k * 4},{100 + k * 6} V{1820 - k * 6}" stroke="#E9DCC6" stroke-width="2"/>'
    return o


# ───────────────────────── الشخصيات الجاهزة ─────────────────────────
MAIN = dict(shirt="#4D96FF")                    # الطفل البطل (ينتظر ماما)
MILK = dict(shirt="#FF9F1C", hair="#5A3A22")   # الولد الذي لا يشرب اللبن
FR_G = dict(shirt="#FF8FA3", girl=True, dress="#FF8FA3")
FR_B = dict(shirt="#5DBB63", hair="#3A2A20")


def kid(view, cfg, legw=1.0):
    c = dict(cfg)
    c.setdefault("legw", legw)
    if "legw" in cfg:
        c["legw"] = cfg["legw"]
    else:
        c["legw"] = legw
    return K.child(view, **c)


def cup_at(hx, hy, sc, tilt=0.0, fill=1.0, mirror=1):
    """كوب يُمسك من مقبضه: المقبض عند (hx,hy)، والكوب عموديّ (أو مائل للشرب)."""
    o = f'<g transform="translate({hx:.1f},{hy:.1f}) scale({sc * mirror:.3f},{sc:.3f}) rotate({tilt:.1f}) translate(-46,40)">{K.cup(fill)}</g>'
    o += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{14 * sc:.1f}" fill="{SKIN}"/>'
    return o


# ───────────────────────── المشاهد ─────────────────────────
def sc_window(t, u):
    """«ماما زمانها جاية»: الطفل يغنّي عند النافذة ويشير إلى الشارع."""
    o = room(t)
    r = kid("front", MAIN)
    K.stand(r, t)
    r["neck"].a = 6 * math.sin(t * 2.4)
    wave = 0.5 + 0.5 * math.sin(t * 5)
    pose(r, uarmR=-112 - 8 * wave, farmR=-40 + 30 * wave)
    r["uarmL"].a = 18
    r["farmL"].a = -60
    o += shadow(540, 1600, 190)
    o += draw(r, 540, 1600, 1.75, 1, "happy" if voice(t) else "smile", (0.3, -0.2), blink_at(t), voice(t))
    o += bubble(250, 330, "ماما!", pop((t - 0.2) / 0.5) * win(t, 0.2, 3.7, 0.01, 0.3), size=88)
    return cam(o, 1.0 + 0.06 * ease(u), 540, 1000)


def sc_clock(t, u):
    """«جاية بعد شوية»: الطفل يشير إلى الساعة وعقاربها تدور (الوقت يمرّ)."""
    spin = ease(u) * 120
    o = room(t, clock_hm=(4 + spin / 60, spin % 60))
    r = kid("side", MAIN)
    K.stand(r, t)
    pose(r, uarmR=-118, farmR=-22)
    r["neck"].a = -10
    r["hip"].y += -abs(math.sin(t * 4.2)) * 10
    o += shadow(640, 1600, 150)
    o += draw(r, 640, 1600, 1.75, -1, "smile", (0.6, -0.6), blink_at(t, 1), voice(t))
    o += sparkles(t, 170, 520, 190, 6, 3, amp=0.8)
    return cam(o, 1.04 + 0.05 * ease(u), 470, 1000)


def toy_stall(t, x, y):
    o = f'<rect x="{x - 260}" y="{y - 420}" width="16" height="420" fill="#8A5A34"/><rect x="{x + 244}" y="{y - 420}" width="16" height="420" fill="#8A5A34"/>'
    for i in range(8):
        c1 = "#FF6B6B" if i % 2 else "#FFFFFF"
        xx = x - 280 + i * 70
        o += f'<path d="M{xx},{y - 480} L{xx + 70},{y - 480} L{xx + 70},{y - 400} Q{xx + 35},{y - 370} {xx},{y - 400} Z" fill="{c1}"/>'
    o += f'<rect x="{x - 290}" y="{y - 160}" width="580" height="160" rx="12" fill="#C98A52"/><rect x="{x - 290}" y="{y - 170}" width="580" height="24" rx="10" fill="#E9A86A"/>'
    o += f'<rect x="{x - 220}" y="{y - 330}" width="440" height="14" rx="6" fill="#E9A86A"/>'
    o += car(x - 140, y - 350, 0.9) + doll(x + 10, y - 360, 1.1) + drum(x + 150, y - 360, 0.8)
    o += ball(x - 150, y - 210, 36) + drum(x - 20, y - 210, 0.75) + ball(x + 110, y - 210, 30, 40)
    o += f'<g transform="translate({x + 230},{y - 440}) rotate({10 * math.sin(t * 2)})"><path d="M0,0 L0,-120" stroke="#6B4423" stroke-width="3"/><ellipse cx="0" cy="-170" rx="44" ry="54" fill="#FFD23F"/><path d="M0,-116 l-8,10 h16 z" fill="#FFD23F"/></g>'
    o += f'<g transform="translate({x + 190},{y - 440}) rotate({8 * math.sin(t * 2 + 1)})"><path d="M0,0 L0,-90" stroke="#6B4423" stroke-width="3"/><ellipse cx="0" cy="-134" rx="38" ry="46" fill="#4D96FF"/></g>'
    return o


def sc_stall(t, u):
    """«جايبة لعب وحاجات»: ماما عند بسطة اللعب، واللعب تقفز إلى الشنطة على إيقاع الكلمات."""
    o = street(t, 0)
    o += bunting(t, 240)
    o += toy_stall(t, 760, 1640)
    r = K.mother("front")
    K.stand(r, t)
    pose(r, uarmR=-70, farmR=-30, uarmL=10, farmL=-20)
    o += shadow(330, 1640, 170)
    bx, by = 500, 1400
    body = draw(r, 330, 1640, 1.05, 1, "happy", (0.6, 0), blink_at(t, 2), 0.0)
    o += body
    o += bag(bx, by, 1.0, t)
    toys = [(7.86, ball, (0, 36)), (8.52, drum, (0.9, 0)), (9.35, doll, (1.0, 0)), (10.05, car, (0.9, 0))]
    for i, (ts, fn, arg) in enumerate(toys):
        k = (t - ts) / 0.55
        sx, sy = 760 - 140 + i * 90, 1290
        if k < 0:
            continue
        if k > 1:
            continue
        x = lerp(sx, bx, ease(k))
        y = lerp(sy, by + 60, k) - 260 * 4 * k * (1 - k)
        if fn is ball:
            o += ball(x, y, 34, k * 540)
        else:
            o += fn(x, y, arg[0], k * 360)
        o += sparkle(x, y - 50, 0.5 * (1 - k), "#FFE066", k * 200)
    for ts, *_ in toys:
        if 0 < t - ts < 0.5:
            o += sparkles(t, bx, by + 100, 120, 6, int(ts * 10), amp=1 - (t - ts) / 0.5)
    o += bubble(330, 520, "لِعَب!", pop((t - 7.86) / 0.45) * win(t, 7.86, 10.6, 0.01, 0.3), ink="#4D96FF", size=84)
    return cam(o, 1.0 + 0.04 * math.sin(u * 3.14), 540, 1150)


def sc_walk(t, u, speed=230, gy=1660, sc=1.08, carry=True, x=430, birds=0.0, zoom=1.0, offset=0.0):
    """ماما تمشي (منظر جانبي) والشنطة في يدها، والشارع يتحرّك خلفها."""
    dist = (t * speed) + offset
    o = street(t, dist / sc * 0.9, gy)
    r = K.mother("side")
    ph = K.walk(r, dist / sc, armamp=22)
    pose(r, uarmR=-8 + 4 * math.sin(ph), farmR=-14)
    o += shadow(x, gy, 160)
    hx, hy = hand_pos(r, "R", x, gy, sc, 1)
    body = draw(r, x, gy, sc, 1, "happy", (0.6, 0), blink_at(t, 3), 0.0, sway=-10 * math.sin(ph * 2))
    o += body
    swing = 7 * math.sin(ph + 0.6)
    gh = 0.0
    o += bag(hx, hy - 6, 0.82, t, birds, birds, 0, 0, swing)
    o += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{17 * sc:.1f}" fill="{SKIN}"/>'
    return cam(o, zoom, 540, 1150)


def sc_bag(t, u):
    """«فيها وزة وبطة» ثم «بتقول واك واك واك»: لقطة قريبة للشنطة، تطلّ الوزّة ثم البطّة وتصيحان."""
    o = street(t, 400 + t * 30, 1900)
    o += f'<rect x="-500" y="-500" width="2080" height="2920" fill="#FFFFFF" opacity="0.25"/>'
    g = ease((t - 15.9) / 0.6)
    d = ease((t - 17.0) / 0.6)
    honks = [18.86, 19.42, 19.9]
    gh = dh = 0.0
    for i, h in enumerate(honks):
        k = max(0.0, 1 - abs(t - h - 0.08) / 0.22)
        if i in (0, 2):
            gh = max(gh, k)
        if i in (1, 2):
            dh = max(dh, k)
    o += sparkles(t, 540, 1050, 420, 10, 5, amp=g)
    o += bag(540, 820, 2.6, t, g, d, gh, dh, 3 * math.sin(t * 2))
    o += bubble(250, 560, "وَزّة", pop((t - 16.04) / 0.45) * win(t, 16.04, 18.4, 0.01, 0.25), ink="#4D96FF", size=86, tail=(1, 1))
    o += bubble(830, 700, "بَطّة", pop((t - 17.12) / 0.45) * win(t, 17.12, 18.4, 0.01, 0.25), ink="#FF9F1C", size=86, tail=(-1, 1))
    pos = [(250, 470, (1, 1)), (840, 560, (-1, 1)), (540, 300, (0, 1))]
    for (h, (x, y, tl)) in zip(honks, pos):
        s = pop((t - h) / 0.3) * win(t, h, 20.4, 0.01, 0.2)
        o += bubble(x, y, "واك!", s * 1.15, "#FFE066", "#E94F6A", tl, 110)
    shake = sum(max(0.0, 1 - abs(t - h) / 0.15) for h in honks)
    z = 1.0 + 0.12 * ease((t - 14.54) / 3.5) + 0.05 * shake
    return cam(o, z, 540 + 6 * math.sin(t * 40) * shake, 900)


def sc_market(t, u):
    """فاصل موسيقي: ماما تعبر السوق المزيّن، والوزّة والبطّة تطلّان من الشنطة."""
    o = sc_walk(t, u, speed=200, gy=1700, sc=0.9, x=lerp(260, 640, ease(u)), birds=1.0, zoom=1.0, offset=800)
    o += bunting(t, 140) + bunting(t + 1, 320, x0=-300, x1=1400)
    o += sparkles(t, 540, 500, 500, 8, 11, "#FFFFFF", 0.7)
    return o


def book_open(t, u):
    """كتاب القصص يُفتح على الطاولة: الغلاف يدور من اليمين إلى اليسار فتظهر صفحة مرسومة."""
    o = f'<rect x="-500" y="-500" width="2080" height="2920" fill="{lg("tbl", [(0, "#F6C28B"), (1, "#E09A5A")])}"/>'
    for k in range(-3, 10):
        o += f'<path d="M-200,{k * 220} L1300,{k * 220 + 60}" stroke="#D88E4E" stroke-width="5" opacity="0.5"/>'
    op = ease(u / 0.5)
    o += '<g transform="translate(300,980)">'
    o += '<rect x="-10" y="-620" width="490" height="1240" rx="24" fill="#B5525C"/>'
    # الصفحة اليمنى المرسومة (تحت الغلاف)
    o += '<clipPath id="pgR"><rect x="10" y="-600" width="440" height="1200" rx="12"/></clipPath><g clip-path="url(#pgR)">'
    o += '<rect x="10" y="-600" width="440" height="1200" fill="#DFF4FF"/><circle cx="360" cy="-470" r="60" fill="#FFE066"/>' + cloud(150, -420, 0.6)
    o += '<path d="M10,260 Q230,140 450,260 L450,600 L10,600 Z" fill="#B9FBC0"/>'
    o += '<g transform="translate(230,300) scale(2)">' + K.cup(1) + '</g>' + sparkle(350, 60, 0.8) + sparkle(110, 120, 0.6, "#FF8FA3") + '</g>'
    # الغلاف الدوّار (محوره عند ظهر الكتاب x=0)
    o += f'<g transform="scale({1 - 2 * op:.3f},1)">'
    if op < 0.5:
        o += '<rect x="0" y="-620" width="480" height="1240" rx="24" fill="#E06A78"/><rect x="30" y="-590" width="420" height="1180" rx="16" fill="none" stroke="#FFE066" stroke-width="8"/>'
        o += '<g transform="translate(240,140) scale(2.2)">' + K.cup(1) + '</g>'
        o += "".join(sparkle(240 + math.cos(k * 1.26) * 140, -220 + math.sin(k * 1.26) * 90, 0.6) for k in range(5))
    else:
        o += '<rect x="0" y="-620" width="480" height="1240" rx="24" fill="#B5525C"/><rect x="10" y="-600" width="450" height="1200" rx="12" fill="#FFF8EC"/>'
    o += '</g><rect x="-8" y="-620" width="16" height="1240" fill="#8E3A44"/></g>'
    return o


def sc_story_intro(t, u):
    """«...اسمه إيه؟»: ولد يقفز من صفحة الكتاب، رجلاه نحيلتان، وعلامة سؤال."""
    if t < 26.6:
        return book_open(t, (t - 25.2) / 1.4)
    k = ease((t - 26.6) / 0.8)
    o = street(t, 2600, 1640)
    r = kid("front", MILK, 0.32)
    K.stand(r, t)
    wob = math.sin(t * 7)
    r["thighL"].a += 3 * wob
    r["thighR"].a -= 3 * wob
    r["spine"].a = 3 * wob
    pose(r, uarmR=-30 + 10 * math.sin(t * 2), farmR=-40, uarmL=30, farmL=40)
    o += shadow(540, 1640, 150)
    jump = 240 * (1 - k) - 60 * math.sin(k * 3.14)
    o += draw(r, 540, 1640 - max(0, jump), 1.55 * (0.6 + 0.4 * k), 1, "smile", (0, 0), blink_at(t, 4), voice(t) * 0.0)
    q = pop((t - 31.94) / 0.4)
    o += bubble(800, 520, "؟", q * win(t, 31.6, 34.6, 0.01, 0.3), ink="#4D96FF", size=140, tail=(-1, 1))
    qq = pop((t - 31.94) / 0.4) * win(t, 31.6, 34.6, 0.01, 0.3)
    o += f'<text x="790" y="{620 + 10 * math.sin(t * 3):.0f}" font-family="{FONT}" font-weight="800" font-size="{240 * qq:.0f}" fill="#4D96FF" stroke="#FFFFFF" stroke-width="10" paint-order="stroke" text-anchor="middle">؟</text>'
    o = cam(o, 1.0 + 0.05 * ease(u), 540, 1100)
    return o + page_frame(t)


def thread_spool(x, y, s, t, unwind=0.0):
    o = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">'
    o += '<rect x="-60" y="-150" width="120" height="24" rx="8" fill="#C98A52"/><rect x="-60" y="-6" width="120" height="24" rx="8" fill="#C98A52"/>'
    o += '<rect x="-46" y="-130" width="92" height="126" fill="#E94F6A"/>'
    for k in range(8):
        o += f'<path d="M-46,{-122 + k * 15} L46,{-118 + k * 15}" stroke="#C93A55" stroke-width="3"/>'
    o += '</g>'
    return o


def sc_legs(t, u):
    """«رجليه كانوا زي الفتلة»: لقطة للرجلين النحيلتين بجانب بكرة خيط، ثم ينظر إليهما."""
    o = street(t, 2700, 1640)
    r = kid("front", MILK, 0.32)
    K.stand(r, t)
    wob = math.sin(t * 9)
    r["thighL"].a += 4 * wob
    r["thighR"].a -= 4 * wob
    look_dn = ease((t - 38.3) / 0.6)
    r["neck"].a = 0
    pose(r, uarmR=-20, farmR=-30 - 30 * look_dn, uarmL=20, farmL=30 + 30 * look_dn)
    o += shadow(540, 1640, 150)
    o += draw(r, 540, 1640, 1.55, 1, "o" if look_dn > 0.5 else "smile", (0, 0.9 * look_dn), blink_at(t, 5), 0)
    o += thread_spool(730, 1640, 0.9, t)
    # الخيط ينساب من البكرة ويقف بجانب الساق للمقارنة
    pts = []
    for i in range(30):
        a = i / 29
        if a < 0.5:
            pts.append((690 - a * 2 * 60, 1560 + 40 * a + 4 * math.sin(a * 20 + t * 4)))
        else:
            b = (a - 0.5) * 2
            pts.append((630 + 3 * math.sin(b * 14 + t * 5), 1600 - b * 230))
    rev = ease((t - 36.6) / 0.8)
    if rev > 0:
        n = max(2, int(30 * rev))
        o += f'<path d="{_smooth(pts[:n])}" fill="none" stroke="#E94F6A" stroke-width="6" stroke-linecap="round"/>'
    z = lerp(1.0, 1.7, ease((t - 34.6) / 1.4)) - 0.6 * ease((t - 39.8) / 1.2)
    cy = lerp(1100, 1420, ease((t - 34.6) / 1.4)) - 300 * ease((t - 39.8) / 1.2)
    o = cam(o, z, 580, cy)
    o += bubble(540, 330, "زي الفَتْلة!", pop((t - 37.2) / 0.4) * win(t, 37.2, 41.6, 0.01, 0.3), ink="#E94F6A", size=96, tail=(0, 1))
    return o + page_frame(t)


def sc_weak(t, u):
    """الولد الضعيف يحاول ركل الكرة فتتحرّك قليلاً ويتمايل ويقع جالساً."""
    o = street(t, 3200, 1640)
    r = kid("side", MILK, 0.32)
    K.stand(r, t)
    kick = smooth((t - 43.6) / 0.5) * (1 - smooth((t - 44.3) / 0.4))
    r["thighR"].a = -40 * kick
    r["shinR"].a = 20 * kick
    fall = ease((t - 45.6) / 0.7)
    wob = math.sin(t * 8) * (1 - fall) * smooth((t - 44.4) / 0.3)
    r["spine"].a = 8 * wob
    pose(r, uarmL=40 * wob, uarmR=-40 * wob + 20, farmR=-30)
    if fall > 0:
        K.sit(r, 0)
        r["hip"].y = lerp(r["hip"].y, -40, 1) if fall >= 1 else lerp(-172, -40, fall)
        for nm in ("L", "R"):
            r["thigh" + nm].a = -88 * fall
            r["shin" + nm].a = 30 * fall
        pose(r, uarmL=40, farmL=-20, uarmR=30, farmR=-20)
    bx = 560 + 70 * ease((t - 44.0) / 1.0)
    o += shadow(380, 1640, 120)
    o += draw(r, 380, 1640, 1.45, 1, "sad" if t > 44.6 else "smile", (0.8, 0.3), blink_at(t, 6), 0)
    o += ball(bx, 1600, 40, (bx - 560) * 3)
    if t > 46.3:
        for i in range(3):
            a = t * 3 + i * 2.1
            o += sparkle(380 + 110 * math.cos(a), 1250 + 30 * math.sin(a), 0.5, "#FFE066", t * 100)
    return cam(o, 1.08, 480, 1300) + page_frame(t)


def sc_why(t, u):
    """«عارفين ده كان ليه؟»: الولد يرفع كتفيه، وعلامات استفهام تملأ الصفحة، ثم يظهر كوب اللبن."""
    o = street(t, 3400, 1640)
    r = kid("front", MILK, 0.32)
    K.stand(r, t)
    sh = smooth((t - 50.2) / 0.4)
    pose(r, uarmL=40 + 60 * sh, farmL=-60 * sh - 20, uarmR=-40 - 60 * sh, farmR=60 * sh + 20)
    r["spine"].y -= 8 * sh
    r["neck"].a = 8 * math.sin(t * 2)
    o += shadow(540, 1640, 150)
    o += draw(r, 540, 1640, 1.5, 1, "o" if sh > 0.5 else "smile", (0, -0.4), blink_at(t, 7), 0)
    qs = [(48.5, 250, 600), (49.3, 830, 520), (50.3, 300, 1000), (51.3, 800, 900)]
    for ts, x, y in qs:
        s = pop((t - ts) / 0.4) * win(t, ts, 53.6, 0.01, 0.3)
        o += f'<text x="{x}" y="{y + 12 * math.sin(t * 3 + x):.0f}" font-family="{FONT}" font-weight="800" font-size="{220 * s:.0f}" fill="#4D96FF" stroke="#FFFFFF" stroke-width="10" paint-order="stroke" text-anchor="middle">؟</text>'
    c = pop((t - 53.0) / 0.6)
    if c > 0:
        o += f'<circle cx="540" cy="600" r="{260 * c:.0f}" fill="{rg("milkg", "#FFF3B0", 0.9)}"/>'
        o += f'<g transform="translate(540,720) scale({2.4 * c:.3f})">{K.cup(1)}</g>'
        o += sparkles(t, 540, 600, 260, 8, 13, amp=c)
    return cam(o, 1.0 + 0.04 * ease(u), 540, 1050) + page_frame(t)


def table(x, y, w=620):
    return (f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="30" rx="12" fill="#E9A86A"/>'
            f'<rect x="{x - w / 2 + 30}" y="{y + 30}" width="24" height="{1640 - y - 30}" fill="#C98A52"/><rect x="{x + w / 2 - 54}" y="{y + 30}" width="24" height="{1640 - y - 30}" fill="#C98A52"/>'
            f'<rect x="{x - w / 2 - 10}" y="{y - 8}" width="{w + 20}" height="14" rx="7" fill="#FFF8EC"/>')


def breakfast_bg(t):
    o = room(t)
    o += '<rect x="-500" y="-500" width="2080" height="2920" fill="#FFF8EC" opacity="0.15"/>'
    return o


def sc_refuse(t, u):
    """«ما بيشربش اللبن الصبح، وكل أصحابه بيضحكوا عليه»."""
    o = breakfast_bg(t)
    laugh = smooth((t - 58.2) / 0.5)
    # الأصحاب يظهرون ويضحكون ويشيرون
    if laugh > 0:
        for (cfg, x, f, sd) in ((FR_G, 170, 1, 8), (FR_B, 930, -1, 9)):
            fr = kid("side", cfg)
            K.stand(fr, t)
            bounce = abs(math.sin(t * 9)) * 12
            fr["hip"].y -= bounce
            fr["spine"].a = -6 + 4 * math.sin(t * 9)
            pose(fr, uarmR=-95, farmR=-10, uarmL=30, farmL=-110)
            xx = x - f * 260 * (1 - ease((t - 58.2) / 0.6))
            o += shadow(xx, 1640, 110)
            o += draw(fr, xx, 1640, 1.15, f, "happy", (0.8, 0), 0, 0.5 + 0.4 * abs(math.sin(t * 9)))
            o += bubble(xx - f * 10, 880 + 10 * math.sin(t * 6), "هههه", pop((t - 58.6 - (sd - 8) * 0.3) / 0.4) * 0.75, "#FFFFFF", "#5DBB63" if sd == 9 else "#FF6B8A", (f * -1, 1), 70)
    r = kid("front", MILK, 0.32)
    K.stand(r, t)
    no = smooth((t - 55.3) / 0.3) * (1 - smooth((t - 58.0) / 0.3))
    r["neck"].a = 14 * math.sin(t * 9) * no
    pose(r, uarmR=-80 * no - 10, farmR=-10, uarmL=10, farmL=20)
    sad = t > 59.2
    o2 = draw(r, 540, 1640, 1.45, 1, "sad" if sad else ("o" if no > 0.3 else "smile"), (0, 0.3 if sad else 0), blink_at(t, 8), 0)
    o += shadow(540, 1640, 140) + o2
    o += table(540, 1240, 520)
    o += f'<g transform="translate(430,1232) scale(1.3)">{K.cup(1)}</g>'
    o += '<ellipse cx="650" cy="1226" rx="70" ry="16" fill="#FFFFFF"/><circle cx="635" cy="1210" r="20" fill="#F2B766"/><circle cx="665" cy="1212" r="18" fill="#F2B766"/>'
    if no > 0.2:
        o += bubble(760, 760, "لا لا!", pop((t - 55.4) / 0.35) * win(t, 55.4, 58.1, 0.01, 0.25), ink="#E94F6A", size=80)
    return cam(o, 1.02, 540, 1120) + page_frame(t)


def sc_decide(t, u):
    """فاصل: الولد ينظر إلى كوب اللبن اللامع، ويقرّر، ويمسكه من المقبض."""
    o = breakfast_bg(t)
    o += table(540, 1240, 520)
    r = kid("side", MILK, 0.32)
    K.stand(r, t)
    reach = ease((t - 64.6) / 0.9)
    pose(r, uarmR=lerp(10, -70, reach), farmR=lerp(-10, -40, reach))
    x, y, sc = 330, 1640, 1.45
    hx, hy = hand_pos(r, "R", x, y, sc, 1)
    o += shadow(x, y, 130)
    o += draw(r, x, y, sc, 1, "o" if t < 64.3 else "happy", (0.7, 0.1), blink_at(t, 9), 0)
    cx, cy = 560, 1232
    if reach < 0.98:
        cx2, cy2 = lerp(cx, hx + 46 * 1.3, reach), lerp(cy, hy - 40 * 1.3 + 40 * 1.3, reach)
        o += f'<circle cx="{cx2:.0f}" cy="{cy2 - 50:.0f}" r="{180 + 10 * math.sin(t * 4):.0f}" fill="{rg("milkg", "#FFF3B0", 0.9)}"/>'
        o += f'<g transform="translate({cx2:.0f},{cy2:.0f}) scale(1.3)">{K.cup(1)}</g>'
    else:
        o += cup_at(hx, hy, 1.3)
    o += sparkles(t, 560, 1170, 160, 8, 17, amp=1 - reach * 0.5)
    o += bubble(720, 700, "!", pop((t - 63.9) / 0.4) * win(t, 63.9, 66.2, 0.01, 0.3), "#FFE066", "#FF9F1C", (-1, 1), 120)
    return cam(o, 1.0 + 0.1 * ease(u), 470, 1200) + page_frame(t)


def sc_strong(t, u):
    """«ومن يوم ما شرب...»: يشرب اللبن ممسكاً الكوب من مقبضه، فتقوى رجلاه، فيجري ويقفز وأصحابه يصفّقون."""
    o = breakfast_bg(t) if t < 69.4 else street(t, 3600 + (t - 69.4) * 380, 1640)
    grow = ease((t - 68.4) / 1.0)
    legw = lerp(0.32, 1.15, grow)
    if t < 69.4:
        o += table(540, 1240, 520)
        r = kid("side", MILK, legw)
        K.stand(r, t)
        drink = ease((t - 66.45) / 0.5) * (1 - ease((t - 68.2) / 0.35))
        r["neck"].a = -10 * drink
        x, y, sc = 330, 1640, 1.45
        hand_pos(r, "R", x, y, sc, 1)
        csc = 1.3
        # من الوضع العادي (الكوب أمامه) إلى الشرب (حافة الكوب عند الفم والكوب مائل نحو الوجه)
        mx, my = r.world("head", 70, -26)
        th = math.radians(lerp(0, -38, drink))
        lip = (-26, -70)
        rx_ = lip[0] * math.cos(th) - lip[1] * math.sin(th)
        ry_ = lip[0] * math.sin(th) + lip[1] * math.cos(th)
        px_d, py_d = mx - csc * rx_, my - csc * ry_
        px0, py0 = x + 190, y - 330
        px_, py_ = lerp(px0, px_d, drink), lerp(py0, py_d, drink)
        gx, gy = 46, -40
        hx = px_ + csc * (gx * math.cos(th) - gy * math.sin(th))
        hy = py_ + csc * (gx * math.sin(th) + gy * math.cos(th))
        K.arm_ik(r, "R", hx, hy)
        o += shadow(x, y, 130)
        flex = smooth((t - 68.6) / 0.4)
        if flex > 0:
            pose(r, uarmL=lerp(0, -80, flex), farmL=lerp(0, -120, flex))
        o += draw(r, x, y, sc, 1, "happy" if t > 68.3 else "smile", (0.6, -0.2), 0, 0)
        if t < 68.6:
            fl = 1 - ease((t - 66.7) / 1.3)
            o += f'<g transform="translate({px_:.1f},{py_:.1f}) rotate({math.degrees(th):.1f}) scale({csc})">{K.cup(fl)}</g>'
            o += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{14 * sc:.1f}" fill="{SKIN}"/>'
        else:
            o += f'<g transform="translate({x + 230},1232) scale(1.3)">{K.cup(0)}</g>'
        o += sparkles(t, x, y - 160, 180, 10, 21, amp=grow * (1 - smooth((t - 69.2) / 0.2)))
        for i in range(2):
            o += sparkle(x - 30 + i * 60, y - 90, 0.8 * math.sin(math.pi * grow), "#FFFFFF", t * 200)
        o += bubble(700, 700, "يَمّ!", pop((t - 67.0) / 0.4) * win(t, 67.0, 68.5, 0.01, 0.25), ink="#FF9F1C", size=90)
        return cam(o, 1.06, 470, 1200) + page_frame(t)
    # يجري ويقفز
    for (cfg, x, f, ph) in ((FR_G, 150, 1, 0), (FR_B, 930, -1, 1)):
        fr = kid("front", cfg)
        K.stand(fr, t)
        fr["hip"].y -= abs(math.sin(t * 8 + ph)) * 26
        pose(fr, uarmR=-150 + 15 * math.sin(t * 8), farmR=-10, uarmL=150 - 15 * math.sin(t * 8), farmL=10)
        o += shadow(x, 1640, 100) + draw(fr, x, 1640, 1.0, 1, "happy", (0, 0), 0, 0.6)
    r = kid("side", MILK, 1.15)
    jumpk = (t - 71.3) / 0.8
    jy = -320 * 4 * jumpk * (1 - jumpk) if 0 < jumpk < 1 else 0
    K.run(r, (t - 69.4) * 600)
    if 0 < jumpk < 1:
        pose(r, thighL=-60, shinL=80, thighR=30, shinR=30, uarmL=-150, uarmR=-150)
    x = 540
    o += shadow(x, 1640, 130 * (1 + jy / 900))
    o += draw(r, x, 1640 + jy, 1.35, 1, "happy", (1, 0), 0, 0.4)
    o += sparkles(t, x, 1400 + jy, 200, 8, 23, amp=1)
    o += bubble(540, 520, "بَطَل!", pop((t - 71.0) / 0.4) * win(t, 71.0, 72.7, 0.01, 0.2), "#FFE066", "#E94F6A", (0, 1), 110)
    return cam(o, 1.0, 540, 1120) + page_frame(t)


def sc_knock(t, u):
    """فاصل: يُغلق الكتاب، ويُسمع طرق على الباب، فيجري الطفل نحوه."""
    if t < 73.6:
        k = ease((t - 72.7) / 0.9)
        o = book_open(t, 1 - k)
        return o
    o = room(t)
    o += '<g transform="translate(1180,0)">' + door_frame(t, 0) + '</g>'
    r = kid("side", MAIN)
    run = ease((t - 75.0) / 2.0)
    x = lerp(360, 900, run)
    if 74.9 < t:
        K.run(r, (t - 75) * 520)
    else:
        K.stand(r, t)
        r["neck"].a = -8
    o += shadow(x, 1600, 140)
    o += draw(r, x, 1600, 1.6, 1, "o" if t < 74.9 else "happy", (1, -0.2), 0, 0.3 if t > 75 else 0)
    for i, ts in enumerate((73.9, 74.4)):
        s = pop((t - ts) / 0.3) * win(t, ts, 77.0, 0.01, 0.3)
        o += bubble(860, 520 + i * 200, "طَق طَق", s, "#FFFFFF", "#8A5A34", (1, 1), 80)
    return cam(o, 1.0 + 0.05 * ease(u), 540 + 200 * run, 1050)


def door_frame(t, open_):
    o = '<rect x="-330" y="560" width="400" height="950" rx="16" fill="#C07A4A"/>'
    o += f'<rect x="-310" y="580" width="360" height="920" fill="#FFE9A8"/>'
    dw = 360 * (1 - 0.9 * open_)
    o += f'<rect x="-310" y="580" width="{dw:.0f}" height="920" fill="#E06A78"/>'
    if dw > 60:
        o += f'<rect x="-280" y="620" width="{max(0, dw - 60):.0f}" height="360" rx="10" fill="#EA8A95"/><rect x="-280" y="1040" width="{max(0, dw - 60):.0f}" height="400" rx="10" fill="#EA8A95"/>'
        o += f'<circle cx="{-310 + dw - 34:.0f}" cy="1060" r="16" fill="#FFE066"/>'
    return o


def sc_mama(t, u):
    """«ماما زمانها جاية»: الباب يُفتح على ضوء ذهبي، ماما بالشنطة والوزّة والبطّة، وعناق."""
    o = f'<rect x="-500" y="-500" width="2080" height="2920" fill="{lg("wall4", [(0, "#FFF1D6"), (1, "#FCE0B8")])}"/>'
    op = ease((t - 77.04) / 0.8)
    # فتحة الباب الذهبية
    o += f'<rect x="180" y="420" width="720" height="1100" rx="24" fill="#C07A4A"/>'
    o += f'<rect x="210" y="450" width="660" height="1070" fill="{lg("gold4", [(0, "#FFF6C8"), (1, "#FFD873")])}"/>'
    o += f'<circle cx="540" cy="900" r="{500 + 30 * math.sin(t * 3):.0f}" fill="{rg("glow4", "#FFFFFF", 0.9)}" opacity="{op:.2f}"/>'
    m = K.mother("front")
    K.stand(m, t)
    hug = ease((t - 79.4) / 0.7)
    pose(m, uarmL=lerp(12, -25, hug), farmL=lerp(-20, -40, hug), uarmR=lerp(-12, 25, hug), farmR=lerp(20, 40, hug))
    mx, my = 540, 1520
    hx, hy = hand_pos(m, "R", mx, my, 1.0, 1)
    o += f'<rect x="-500" y="1520" width="2080" height="900" fill="{lg("flr4", [(0, "#E2A66A"), (1, "#C98A52")])}"/>'
    o += shadow(mx, my, 190, 0.25)
    o += draw(m, mx, my, 1.0, 1, "happy", (0, 0.3), blink_at(t, 10), voice(t) * 0.4)
    if hug < 0.5:
        gh = max(0.0, 1 - abs(t - 78.0) / 0.2)
        o += bag(hx, hy - 4, 0.9, t, 1.0, 1.0, gh, max(0.0, 1 - abs(t - 78.5) / 0.2))
        o += f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="18" fill="{SKIN}"/>'
    else:
        o += bag(780, 1420, 0.9, t, 1.0, 1.0, 0, 0)
    # الباب يتحرّك جانباً
    dw = 660 * (1 - op)
    o += f'<rect x="210" y="450" width="{dw:.0f}" height="1070" fill="#E06A78"/>'
    if dw > 80:
        o += f'<circle cx="{210 + dw - 40:.0f}" cy="980" r="18" fill="#FFE066"/>'
    o += '<rect x="-500" y="1510" width="2080" height="20" fill="#B8743E"/>'
    # الطفل يجري ويعانق
    c = kid("side", MAIN)
    run = ease((t - 78.2) / 1.2)
    cx = lerp(-150, 470, run)
    if run < 1:
        K.run(c, t * 520)
    else:
        K.stand(c, t)
    if hug > 0:
        pose(c, uarmR=lerp(-40, -100, hug), farmR=lerp(-30, -40, hug), uarmL=lerp(0, -95, hug), farmL=-40 * hug)
    o += shadow(cx, 1700, 130)
    o += draw(c, cx, 1700, 1.4, 1, "happy", (1, -0.6), 0, voice(t) * 0.6)
    if hug > 0:
        for nm in ("L", "R"):
            hx2, hy2 = m.world("hand" + nm, 0, 6)
            o += f'<circle cx="{hx2:.1f}" cy="{hy2:.1f}" r="{18 * hug:.1f}" fill="{SKIN}"/>'
    for i in range(5):
        hk = (t - 79.6 - i * 0.18)
        if hk > 0:
            o += heart(400 + 60 * math.sin(i * 2.2) + i * 30, 900 - hk * 260, 0.9 * min(1, hk * 3) * max(0, 1 - hk / 1.4), ["#FF6B8A", "#FF8FA3", "#E94F6A"][i % 3])
    o += sparkles(t, 540, 800, 480, 12, 31, "#FFFFFF", op)
    z = lerp(1.15, 1.0, ease((t - 77.04) / 1.2)) + 0.06 * hug
    return cam(o, z, 540, lerp(900, 1080, ease((t - 77.04) / 1.2)))


# ───────────────────────── الخطّ الزمني ─────────────────────────
TIMELINE = [
    (0.0, 3.82, sc_window, "«ماما زمانها جاية» — الطفل يغنّي عند النافذة"),
    (3.82, 7.16, sc_clock, "«جاية بعد شوية» — يشير إلى الساعة وعقاربها تدور"),
    (7.16, 10.74, sc_stall, "«جايبة لعب وحاجات» — اللعب تقفز إلى شنطة ماما"),
    (10.74, 14.54, lambda t, u: sc_walk(t, u), "«جايبة معاها شنطة» — ماما تمشي والشنطة في يدها"),
    (14.54, 20.3, sc_bag, "«فيها وزة وبطة… واك واك واك»"),
    (20.3, 25.2, sc_market, "فاصل — ماما تعبر السوق المزيّن"),
    (25.2, 34.58, sc_story_intro, "كتاب الحكاية يُفتح: ولد… «اسمه إيه؟»"),
    (34.58, 41.8, sc_legs, "«رجليه كانوا زي الفتلة»"),
    (41.8, 48.5, sc_weak, "يحاول ركل الكرة فيتمايل ويقع"),
    (48.5, 55.02, sc_why, "«عارفين ده كان ليه؟» — والجواب: كوب اللبن"),
    (55.02, 62.6, sc_refuse, "«ما بيشربش اللبن الصبح… وأصحابه بيضحكوا عليه»"),
    (62.6, 66.38, sc_decide, "فاصل — ينظر إلى الكوب ويمسكه من مقبضه"),
    (66.38, 72.7, sc_strong, "«ومن يوم ما شرب…» — تقوى رجلاه فيجري ويقفز"),
    (72.7, 77.04, sc_knock, "يُغلق الكتاب… طَق طَق على الباب"),
    (77.04, DUR + 0.1, sc_mama, "«ماما زمانها جاية» — الباب يُفتح والعناق"),
]


def finish4(t):
    seed = int(t * 24) % 50
    DEFS["gr4"] = (f'<filter id="gr4"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="{seed}"/>'
                   '<feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.45  0 0 0 0 0.4  0 0 0 0.07 0"/></filter>')
    DEFS["vg4"] = ('<radialGradient id="vg4" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#5A3A22" stop-opacity="0"/>'
                   '<stop offset="1" stop-color="#5A3A22" stop-opacity="0.32"/></radialGradient>')
    o = f'<rect width="{W}" height="{H}" fill="#FFE2B0" opacity="0.08" style="mix-blend-mode:soft-light"/>'
    o += f'<rect width="{W}" height="{H}" filter="url(#gr4)"/><rect width="{W}" height="{H}" fill="url(#vg4)"/>'
    return o


def frame(t):
    DEFS.clear() if False else None
    body = ""
    for a, b, fn, _ in TIMELINE:
        if a <= t < b:
            u = (t - a) / (b - a)
            body = fn(t, u)
            # دخول ناعم لكل مشهد (ومضة ورقية قصيرة)
            fin = 1 - smooth((t - a) / 0.22)
            if fin > 0 and a > 0:
                body += f'<rect width="{W}" height="{H}" fill="#FFF8EC" opacity="{fin:.2f}"/>'
            break
    if t < 0.4:
        body += f'<rect width="{W}" height="{H}" fill="#FFF8EC" opacity="{1 - smooth(t / 0.4):.2f}"/>'
    fin = finish4(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'{defs()}<clipPath id="full"><rect width="{W}" height="{H}"/></clipPath><g clip-path="url(#full)">{body}</g>{fin}</svg>')


if __name__ == "__main__":
    # python3 film.py OUTDIR FPS A B
    out, fps, a, b = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    os.makedirs(out, exist_ok=True)
    for i in range(a, b):
        open(os.path.join(out, f"{i:05d}.svg"), "w").write(frame(i / fps))
