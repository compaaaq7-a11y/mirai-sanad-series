"""عالم «وليمة القمل»: الغرفة الفوضوية + القرية داخل الشعر. مظهر مجسّم بالتدرّجات والظلال."""
import math, random
from lice import grad, lgrad, mixc, DEFS

W, H = 1920, 1080


def soft_shadow(cx, cy, rx, ry, op=0.25):
    return f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="#000" opacity="{op}" filter="url(#bl6)"/>'


def filters():
    if "bl6" not in DEFS:
        DEFS["bl6"] = '<filter id="bl6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>'
        DEFS["bl20"] = '<filter id="bl20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter>'
        DEFS["gr"] = ('<filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3"/>'
                      '<feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0.07 0"/></filter>')
        DEFS["vg"] = ('<radialGradient id="vg" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#000" stop-opacity="0"/>'
                      '<stop offset="1" stop-color="#1A0A20" stop-opacity="0.45"/></radialGradient>')


# ───────────────────────── الغرفة ─────────────────────────
def room(t):
    """غرفة فوضوية بمنظور: جدار خلفي، أرضية، نافذة، ملابس مبعثرة، علب، وشخص من الخلف بشعر منفوش."""
    filters()
    o = f'<rect width="{W}" height="{H}" fill="{lgrad("#8FB7D9", "#B7CCE0", "wall")}"/>'
    # الأرضية بمنظور
    o += f'<path d="M0,760 L1920,760 L1920,1080 L0,1080 Z" fill="{lgrad("#C79A6B", "#8E6440", "floor")}"/>'
    for i in range(-6, 14):
        o += f'<path d="M{960 + i * 60},760 L{960 + i * 230},1080" stroke="#7A5434" stroke-width="2" opacity="0.35"/>'
    o += '<rect y="748" width="1920" height="16" fill="#E9E2D6"/>'
    # نافذة بضوء الصباح
    o += (f'<rect x="1260" y="150" width="420" height="380" rx="10" fill="{lgrad("#FFF3C8", "#FFD68A", "win")}" stroke="#F4EEE2" stroke-width="18"/>'
          '<path d="M1470,150 V530 M1260,340 H1680" stroke="#F4EEE2" stroke-width="12"/>'
          '<path d="M1240,130 Q1300,360 1230,560 L1200,560 L1200,130 Z" fill="#E8597A"/><path d="M1700,130 Q1640,360 1710,560 L1740,560 L1740,130 Z" fill="#E8597A"/>')
    o += f'<path d="M1260,530 L1000,1080 L1900,1080 L1680,530 Z" fill="#FFE9A8" opacity="0.18"/>'
    # ملصق مائل وساعة
    o += ('<g transform="rotate(-6 330 260)"><rect x="230" y="170" width="200" height="260" rx="6" fill="#F7C948"/>'
          '<circle cx="330" cy="270" r="60" fill="#E8597A"/><rect x="260" y="360" width="140" height="18" rx="9" fill="#3B2238" opacity="0.6"/></g>')
    # سرير غير مرتّب يساراً
    o += (f'<path d="M-40,640 L560,640 Q600,640 600,680 L600,860 L-40,860 Z" fill="{lgrad("#6C8FD6", "#4A64A8", "bed")}"/>'
          f'<path d="M-40,610 Q120,560 260,630 Q380,560 520,640 Q560,700 480,720 Q300,690 120,730 Q20,720 -40,700 Z" fill="{grad("#9DB8F0")}"/>'
          f'<ellipse cx="90" cy="600" rx="110" ry="50" fill="{grad("#F4F1EA")}"/>')
    # كومة ملابس وعلب وجورب وعلبة بيتزا
    o += soft_shadow(780, 1000, 220, 30)
    o += (f'<path d="M600,1000 Q640,900 740,920 Q800,860 880,930 Q980,920 960,1000 Z" fill="{grad("#E8597A")}"/>'
          f'<path d="M660,990 Q700,930 780,960 Q840,920 900,990 Z" fill="{grad("#5BC0A0")}"/>'
          f'<path d="M720,1000 Q760,960 820,980" fill="none" stroke="#F7C948" stroke-width="22" stroke-linecap="round"/>')
    o += (f'<g transform="translate(1180,960) rotate(-8)">{soft_shadow(0, 40, 170, 22)}'
          f'<path d="M-160,0 L160,0 L180,40 L-140,40 Z" fill="{lgrad("#E9D3A8", "#C9A877", "box")}"/>'
          f'<path d="M-160,0 L-150,-120 L170,-120 L160,0 Z" fill="#DCC193"/>'
          f'<circle cx="0" cy="-60" r="34" fill="#E8597A" opacity="0.8"/></g>')
    for i, (x, y, r) in enumerate([(1500, 1010, 10), (1580, 990, -70), (420, 980, 80)]):
        o += (f'<g transform="translate({x},{y}) rotate({r})">{soft_shadow(0, 30, 40, 10, 0.2)}<rect x="-28" y="-50" width="56" height="90" rx="10" fill="{grad(["#5BC0EB", "#E8597A", "#F7C948"][i])}"/>'
              f'<rect x="-28" y="-30" width="56" height="14" fill="#FFF" opacity="0.6"/></g>')
    o += f'<path d="M1720,1040 q30,-80 60,-80 q40,0 40,30 q0,30 -50,30 l-20,40 Z" fill="{grad("#F4F1EA")}"/>'
    # مكتب وشاشة
    o += (f'<rect x="760" y="560" width="520" height="24" rx="6" fill="{lgrad("#A8774B", "#7A5434", "desk")}"/>'
          '<rect x="790" y="584" width="20" height="200" fill="#6A4628"/><rect x="1230" y="584" width="20" height="200" fill="#6A4628"/>'
          f'<rect x="880" y="360" width="300" height="190" rx="12" fill="#2E2440"/><rect x="896" y="376" width="268" height="158" rx="6" fill="{lgrad("#6FE3C8", "#3A8FD6", "scr")}"/>'
          '<rect x="1010" y="550" width="40" height="14" fill="#2E2440"/>')
    return o


def person(t, scratch=0.0):
    """الشخص من الخلف على كرسي: جسم بقميص، ورأس بشعر كثيف منفوش (بلا وجه)."""
    shake = math.sin(t * 40) * 10 * scratch
    o = soft_shadow(1010, 950, 230, 30, 0.3)
    o += (f'<path d="M900,940 L920,760 L1100,760 L1120,940" fill="none" stroke="#2E2440" stroke-width="18"/>'
          f'<path d="M860,780 Q850,560 1010,540 Q1170,560 1160,780 Z" fill="{grad("#E8597A", "shirt", 0.3, 0.35)}"/>'
          f'<rect x="850" y="600" width="320" height="230" rx="40" fill="{grad("#3B2E58", "chair", 0.25, 0.3)}" opacity="0.92"/>')
    # الرأس والشعر
    o += f'<g transform="translate({shake:.1f},0) rotate({shake * 0.4:.1f} 1010 470)">'
    o += f'<rect x="985" y="470" width="50" height="70" fill="{grad("#F2C29A")}"/>'
    rnd = random.Random(7)
    hair, hl = "#5A3A28", "#8C5E42"
    blobs = ""
    for i in range(30):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(30, 110)
        blobs += f'<circle cx="{1010 + math.cos(a) * r * 1.1:.0f}" cy="{410 + math.sin(a) * r * 0.85:.0f}" r="{rnd.uniform(50, 70):.0f}" fill="{hair}"/>'
    blobs += f'<ellipse cx="960" cy="350" rx="120" ry="90" fill="#FFFFFF" opacity="0.10"/>'
    blobs += f'<ellipse cx="1010" cy="470" rx="170" ry="80" fill="#000" opacity="0.15"/>'
    for i in range(26):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(20, 120)
        x, y = 1010 + math.cos(a) * r, 400 + math.sin(a) * r * 0.8
        q = rnd.uniform(18, 30) * rnd.choice((-1, 1))
        blobs += f'<path d="M{x:.0f},{y:.0f} q{q:.0f},-22 {q * 1.6:.0f},4 q-{abs(q) * 0.3:.0f},20 -{abs(q) * 0.2:.0f},26" fill="none" stroke="{hl}" stroke-width="5" stroke-linecap="round" opacity="0.8"/>'
    for i in range(12):
        a = rnd.uniform(-math.pi * 0.95, -0.05)
        x0, y0 = 1010 + math.cos(a) * 150, 405 + math.sin(a) * 125
        blobs += (f'<path d="M{1010 + math.cos(a) * 120:.0f},{405 + math.sin(a) * 100:.0f} q{rnd.uniform(-30, 30):.0f},-40 '
                  f'{math.cos(a) * 70 + rnd.uniform(-20, 20):.0f},{math.sin(a) * 60 - 10:.0f}" fill="none" stroke="{hair}" stroke-width="7" stroke-linecap="round"/>')
    o += blobs + "</g>"
    return o


# ───────────────────────── داخل الشعر ─────────────────────────
HAIR = "#6B4330"


def strand(x, base, h, w, bend, depth, t=0.0, sway=1.0, ph=0.0):
    """شعرة عملاقة كجذع: منحنية، بلمعة طولية. depth 0 قريب ← 1 بعيد (يبهت نحو الضباب)."""
    col = mixc(HAIR, "#E6C3D6", depth * 0.65)
    hl = mixc(col, "#FFFFFF", 0.35)
    s = math.sin(t * 1.3 + ph) * 12 * sway
    x2 = x + bend + s
    gid = f"st{int(depth * 10)}"
    if gid not in DEFS:
        DEFS[gid] = (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{mixc(col, "#1A0A10", 0.35)}"/>'
                     f'<stop offset="0.35" stop-color="{col}"/><stop offset="0.6" stop-color="{hl}"/><stop offset="1" stop-color="{mixc(col, "#1A0A10", 0.45)}"/></linearGradient>')
    top = base - h
    d = (f"M{x - w / 2:.0f},{base + 10} C{x - w / 2:.0f},{base - h * 0.4:.0f} {x2 - w * 0.45:.0f},{top + h * 0.3:.0f} {x2 - w * 0.4:.0f},{top:.0f} "
         f"L{x2 + w * 0.4:.0f},{top:.0f} C{x2 + w * 0.45:.0f},{top + h * 0.3:.0f} {x + w / 2:.0f},{base - h * 0.4:.0f} {x + w / 2:.0f},{base + 10} Z")
    o = f'<path d="{d}" fill="url(#{gid})"/>'
    # حلقات خفيفة (قشيرات الشعرة) بلطف
    for k in range(1, int(h / 140)):
        yy = base - k * 140
        u = (base - yy) / h
        xx = x + (x2 - x) * u * u
        o += f'<path d="M{xx - w * 0.42:.0f},{yy} q{w * 0.42:.0f},-10 {w * 0.84:.0f},0" fill="none" stroke="#000" stroke-width="2" opacity="{0.12 * (1 - depth):.2f}"/>'
    return o


def scalp(y=860, depth=0.0):
    return (f'<path d="M-100,{y} Q960,{y - 70} 2020,{y} L2020,1200 L-100,1200 Z" fill="{lgrad("#F6C9B8", "#E29C8E", "scalp")}"/>'
            f'<path d="M-100,{y} Q960,{y - 70} 2020,{y}" fill="none" stroke="#FFF" stroke-width="6" opacity="0.35"/>')


def hut(x, y, s=1.0, roof="#E8597A", body="#F7E2B0"):
    """كوخ من قشرة فول سوداني بسقف من قصاصة قماش."""
    return (f'<g transform="translate({x},{y}) scale({s})">{soft_shadow(0, 6, 120, 16, 0.25)}'
            f'<path d="M-100,0 Q-110,-120 0,-130 Q110,-120 100,0 Z" fill="{grad(body)}"/>'
            f'<path d="M-60,-40 q20,-8 40,0 M10,-80 q20,-8 40,0 M-40,-95 q15,-6 30,0" stroke="#C9A877" stroke-width="5" fill="none" stroke-linecap="round"/>'
            f'<path d="M-30,0 Q-30,-60 0,-62 Q30,-60 30,0 Z" fill="#5A3A28"/>'
            f'<path d="M-125,-100 Q0,-230 125,-100 Q0,-150 -125,-100 Z" fill="{grad(roof)}"/>'
            f'<circle cx="0" cy="-185" r="10" fill="#F7C948"/></g>')


def bunting(x1, y1, x2, y2, n=9, t=0.0, sag=60):
    cols = ["#E8597A", "#F7C948", "#5BC0EB", "#7FD3B5", "#B9A2E8"]
    o = f'<path d="M{x1},{y1} Q{(x1 + x2) / 2},{(y1 + y2) / 2 + sag} {x2},{y2}" fill="none" stroke="#3B2238" stroke-width="3"/>'
    for i in range(n):
        u = (i + 0.5) / n
        x = (1 - u) ** 2 * x1 + 2 * u * (1 - u) * (x1 + x2) / 2 + u * u * x2
        y = (1 - u) ** 2 * y1 + 2 * u * (1 - u) * ((y1 + y2) / 2 + sag) + u * u * y2
        fl = math.sin(t * 5 + i) * 6
        o += f'<path d="M{x - 18:.0f},{y:.0f} L{x + 18:.0f},{y:.0f} L{x + fl:.0f},{y + 44:.0f} Z" fill="{cols[i % 5]}"/>'
    return o


def platform(x, y, w):
    return (f'{soft_shadow(x, y + 40, w * 0.5, 14, 0.2)}<rect x="{x - w / 2}" y="{y}" width="{w}" height="22" rx="6" fill="{lgrad("#D9A86A", "#A8774B", "plank")}"/>'
            f'<path d="M{x - w / 2 + 20},{y + 22} L{x - w / 2 + 40},{y + 120} M{x + w / 2 - 20},{y + 22} L{x + w / 2 - 40},{y + 120}" stroke="#8E6440" stroke-width="10"/>')


def table(x, y, w=520, t=0.0, mess=0.0):
    """مائدة الوليمة: غطاء طاولة من طابع بريدي، أطباق من فتات وكعكة وشراب."""
    o = soft_shadow(x, y + 120, w * 0.55, 18, 0.25)
    o += (f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="30" rx="8" fill="{lgrad("#FFF7E6", "#F0DDB8", "cloth")}"/>'
          f'<path d="M{x - w / 2},{y + 30} L{x - w / 2 + 10},{y + 70} L{x + w / 2 - 10},{y + 70} L{x + w / 2},{y + 30} Z" fill="#E8597A"/>'
          f'<path d="M{x - w / 2 + 30},{y + 70} V{y + 120} M{x + w / 2 - 30},{y + 70} V{y + 120}" stroke="#8E6440" stroke-width="12"/>')
    if mess < 0.5:
        # فتات خبز مكوّم، كعكة من فتات بسكويت، شراب في كشتبان
        o += (f'<ellipse cx="{x - 160}" cy="{y + 2}" rx="70" ry="14" fill="#F4F1EA"/>'
              f'<path d="M{x - 210},{y} Q{x - 200},{y - 60} {x - 160},{y - 58} Q{x - 110},{y - 60} {x - 110},{y} Z" fill="{grad("#E3A857")}"/>'
              f'<path d="M{x - 190},{y - 40} l10,-8 M{x - 150},{y - 46} l12,-6" stroke="#B5762E" stroke-width="5" stroke-linecap="round"/>'
              f'<rect x="{x - 40}" y="{y - 80}" width="90" height="80" rx="10" fill="{grad("#F27A9A")}"/>'
              f'<path d="M{x - 40},{y - 70} q22,22 45,0 q22,22 45,0 L{x + 50},{y - 80} L{x - 40},{y - 80} Z" fill="#FFF7F0"/>'
              f'<circle cx="{x + 5}" cy="{y - 92}" r="12" fill="#E8435A"/>'
              f'<path d="M{x + 120},{y} L{x + 110},{y - 70} L{x + 190},{y - 70} L{x + 180},{y} Z" fill="{grad("#C9CED6")}"/>'
              f'<ellipse cx="{x + 150}" cy="{y - 70}" rx="40" ry="9" fill="#7FD3B5"/>'
              + "".join(f'<circle cx="{x + 140 + 12 * math.sin(t * 3 + i)}" cy="{y - 80 - (t * 40 + i * 20) % 60:.0f}" r="5" fill="#BFF5E4" opacity="0.8"/>' for i in range(3)))
    else:
        rnd = random.Random(2)
        for i in range(14):
            o += f'<circle cx="{x + rnd.uniform(-w / 2, w / 2):.0f}" cy="{y - rnd.uniform(0, 14):.0f}" r="{rnd.uniform(8, 18):.0f}" fill="{rnd.choice(["#E3A857", "#F27A9A", "#7FD3B5", "#FFF7F0"])}"/>'
    return o


def village_bg(t, cam_x=0.0):
    """خلفية القرية: سماء وردية دافئة (ضوء الغرفة يتسرّب)، صفوف شعر بعيدة ثم قريبة."""
    filters()
    o = f'<rect width="{W}" height="{H}" fill="{lgrad("#FFD9A8", "#F7B3C2", "vsky")}"/>'
    o += '<circle cx="1500" cy="160" r="240" fill="#FFF1C8" opacity="0.55" filter="url(#bl20)"/>'
    rnd = random.Random(11)
    for depth, n, hmin, wv in ((0.9, 26, 700, 26), (0.65, 16, 800, 44), (0.35, 9, 950, 70)):
        par = (1 - depth) * 0.6
        g = ""
        for i in range(n):
            x = (i + rnd.uniform(-0.3, 0.3)) * (2200 / n) - 140 - cam_x * par
            g += strand(x, 880, hmin + rnd.uniform(0, 300), wv * rnd.uniform(0.8, 1.2), rnd.uniform(-120, 120), depth, t, 1 - depth * 0.5, i)
        o += g
        if depth == 0.65:
            o += f'<rect width="{W}" height="{H}" fill="#FFE3D0" opacity="0.18"/>'
    return o


def finish():
    filters()
    return '<rect width="1920" height="1080" filter="url(#gr)"/><rect width="1920" height="1080" fill="url(#vg)"/>'
