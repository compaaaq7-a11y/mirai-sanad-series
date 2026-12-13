"""خلفيات «القطة وهدايا الميلاد»: غرفة الجلوس وباب البيت، بألوان زاهية لأجواء الميلاد والثلج.

العالم 3200×1800 (اللقطة الواسعة تُصغَّر إلى 1920×1080، والمتوسطة قصّ بنسبة 1:1 تقريباً).
أماكن ثابتة في كل الزوايا: المدخل يساراً، فراش القطة في الزاوية الخلفية اليسرى، النافذة والقنفة في الوسط،
طاولة التحضير المنخفضة أمام القنفة يساراً، الشجرة يميناً، والسلّة قرب المدخل.

    python3 build_bg.py   ← out/bg/*.png
"""
import json
import math
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(os.path.dirname(HERE), "characters", "2d")
OUT = os.path.join(HERE, "out", "bg2x" if os.environ.get("BG_SCALE", "1") == "2" else "bg")
WW, WH = 3200, 1800
INK = "#3a2416"
FLOOR_Y = 1180          # التقاء الجدار بالأرض

# ------------------------------------------------------------------ مواضع ثابتة (إحداثيات العالم)
POS = {
    "entrance": (120, 520),          # x من–إلى لقوس المدخل
    "bed": (770, 1330),              # مركز فراش القطة (الزاوية الخلفية اليسرى)
    "sofa": (1650, 1360),            # مركز قاعدة القنفة
    "seat_y": 1150,                  # سطح مقعد القنفة (حيث تجلس القطة)
    "tree": (2760, 1470),            # مركز قاعدة الشجرة
    "table": (1250, 1585),           # مركز الحافة الأمامية لطاولة التحضير
    "table_top": 1415,               # سطح الطاولة
    "basket": (430, 1730),           # السلّة قرب المدخل (في المقدّمة: لا يمرّ الطفلان أمام سرير القطة)
}

DEFS = f"""
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4dc"/><stop offset="1" stop-color="#ffe6bf"/></linearGradient>
<pattern id="flakes" width="160" height="160" patternUnits="userSpaceOnUse">
  <g stroke="#f4c98a" stroke-width="5" stroke-linecap="round" opacity=".55"><path d="M40 20 V60 M22 30 L58 50 M22 50 L58 30"/><path d="M120 100 V136 M104 109 L136 127 M104 127 L136 109"/></g></pattern>
<linearGradient id="wain" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#23a26a"/><stop offset="1" stop-color="#16804f"/></linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9935a"/><stop offset="1" stop-color="#c47a40"/></linearGradient>
<linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b4fa8"/><stop offset="1" stop-color="#5f8be0"/></linearGradient>
<linearGradient id="snowG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#dcecff"/></linearGradient>
<linearGradient id="sofaR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#43c7cc"/><stop offset="1" stop-color="#1f9aa8"/></linearGradient>
<linearGradient id="sofaD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1f9aa8"/><stop offset="1" stop-color="#157784"/></linearGradient>
<linearGradient id="treeG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2fbf6e"/><stop offset="1" stop-color="#14864a"/></linearGradient>
<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8743f"/><stop offset="1" stop-color="#8f552a"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe17a"/><stop offset="1" stop-color="#f6b41e"/></linearGradient>
<linearGradient id="rug" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e63946"/><stop offset="1" stop-color="#c22a38"/></linearGradient>
<linearGradient id="bedC" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff7aa2"/><stop offset="1" stop-color="#e55488"/></linearGradient>
<linearGradient id="basketG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2a45a"/><stop offset="1" stop-color="#b87a34"/></linearGradient>
<linearGradient id="door" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e63946"/><stop offset="1" stop-color="#b92532"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff3a8" stop-opacity=".95"/><stop offset="1" stop-color="#fff3a8" stop-opacity="0"/></radialGradient>
<filter id="ol" x="-5%" y="-5%" width="110%" height="110%"><feMorphology in="SourceAlpha" operator="erode" radius="2" result="e"/><feMorphology in="e" operator="dilate" radius="7" result="d"/><feFlood flood-color="{INK}"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""


SCALE = float(os.environ.get("BG_SCALE", "1"))      # 2 ← خلفيات بضعف الدقة للقطات القريبة (out/bg2x)


def svg(body, w=WW, h=WH):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * SCALE:.0f}" height="{h * SCALE:.0f}"><defs>{DEFS}</defs>'
            f'<g stroke="none" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def ol(s):
    return f'<g filter="url(#ol)">{s}</g>'


def line(d, w=6, c=INK):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"/>'


# ------------------------------------------------------------------ عناصر
LIGHT_COLS = ["#ff4d5a", "#ffd23f", "#3fd0ff", "#7dff6a", "#ff8cf0"]


def garland(x0, x1, y, sag=60, n=14, seed=1):
    """سلك أضواء متدلٍّ بين نقطتين؛ يعيد (الرسم، مواقع المصابيح للوهج المتحرّك)."""
    s = line(f"M{x0} {y} Q{(x0 + x1) / 2} {y + 2 * sag} {x1} {y}", 5, "#1e6b44")
    pts = []
    for i in range(1, n):
        t = i / n
        x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1
        yy = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y + 2 * sag) + t * t * y
        c = LIGHT_COLS[(i + seed) % len(LIGHT_COLS)]
        s += f'<ellipse cx="{x:.0f}" cy="{yy + 14:.0f}" rx="10" ry="15" fill="{c}" stroke="{INK}" stroke-width="4"/>'
        pts.append((x, yy + 14, c))
    return s, pts


def window(x0, y0, x1, y1):
    """نافذة حقيقية الملامح: إطار خشبي أبيض بعتبة، أربعة ألواح زجاج بقوائم، لمعة على الزجاج، ثلج في زوايا الألواح،
    ستارتان حمراوان مربوطتان بشريط ذهبي، وقضيب ستارة بطرفين كرويين."""
    w, h = x1 - x0, y1 - y0
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - 30
    # الإطار الخارجي (خشب أبيض) والمشهد الليلي خلف الزجاج
    s = ol(f'<rect x="{x0 - 44}" y="{y0 - 44}" width="{w + 88}" height="{h + 88}" rx="18" fill="#ffffff"/>')
    s += f'<rect x="{x0 - 44}" y="{y0 - 44}" width="{w + 88}" height="{h + 88}" rx="18" fill="none" stroke="#e7dccb" stroke-width="8" transform="translate(6 6) scale(1)"/>'
    s += f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="url(#night)"/>'
    s += (f'<path d="M{x0} {y1 - 120} Q{x0 + w * .3} {y1 - 210} {x0 + w * .55} {y1 - 140} Q{x0 + w * .8} {y1 - 80} {x1} {y1 - 170} '
          f'V{y1} H{x0} Z" fill="url(#snowG)"/>')
    for k, (fx, sc) in enumerate(((0.18, 1.0), (0.34, .7), (0.72, .9), (0.86, .6))):
        px, py = x0 + w * fx, y1 - 150 - 30 * math.sin(k * 2)
        s += (f'<path d="M{px} {py - 120 * sc} L{px + 46 * sc} {py} H{px - 46 * sc} Z" fill="#1b7a4a"/>'
              f'<path d="M{px} {py - 120 * sc} L{px + 22 * sc} {py - 62 * sc} Q{px} {py - 54 * sc} {px - 22 * sc} {py - 62 * sc} Z" fill="#fff"/>')
    s += f'<circle cx="{x0 + w * .8}" cy="{y0 + 110}" r="56" fill="#fff6c8"/>'
    # لمعة الزجاج: خطّان مائلان شفّافان في كل لوح
    for gx, gy in ((x0, y0), (mx, y0), (x0, my), (mx, my)):
        s += (f'<path d="M{gx + 40} {gy + 120} L{gx + 130} {gy + 30} M{gx + 60} {gy + 170} L{gx + 190} {gy + 40}" '
              f'stroke="#ffffff" stroke-width="14" opacity=".28" fill="none"/>')
    # ثلج متراكم في زوايا الألواح السفلية
    for gx in (x0, mx):
        s += f'<path d="M{gx} {y1} Q{gx + 40} {y1 - 34} {gx + 90} {y1} Z M{gx + w / 2 - 80} {y1} Q{gx + w / 2 - 36} {y1 - 26} {gx + w / 2} {y1} Z" fill="#ffffff"/>'
        s += f'<path d="M{gx} {my} Q{gx + 36} {my - 26} {gx + 80} {my} Z" fill="#ffffff"/>'
    # القوائم والإطار الداخلي (حدود الألواح الأربعة)
    s += f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="#ffffff" stroke-width="26"/>'
    s += line(f"M{mx} {y0} V{y1} M{x0} {my} H{x1}", 30, "#ffffff")
    s += line(f"M{mx - 15} {y0 + 13} V{y1 - 13} M{mx + 15} {y0 + 13} V{y1 - 13}", 4, "#d8cdbd")
    s += f'<rect x="{x0 - 44}" y="{y0 - 44}" width="{w + 88}" height="{h + 88}" rx="18" fill="none" stroke="{INK}" stroke-width="7"/>'
    s += f'<rect x="{x0 + 13}" y="{y0 + 13}" width="{w - 26}" height="{h - 26}" fill="none" stroke="{INK}" stroke-width="5"/>'
    # مقبض النافذة
    s += f'<rect x="{mx + 22}" y="{my - 60}" width="14" height="44" rx="7" fill="url(#gold)" stroke="{INK}" stroke-width="4"/>'
    # العتبة البارزة وعليها ثلج وشمعة صغيرة
    s += ol(f'<path d="M{x0 - 80} {y1 + 44} H{x1 + 80} L{x1 + 60} {y1 + 90} H{x0 - 60} Z" fill="#ffffff"/>')
    s += line(f"M{x0 - 60} {y1 + 90} H{x1 + 60}", 8, "#e7dccb")
    s += ol(f'<rect x="{mx - 18}" y="{y1 - 6}" width="36" height="52" rx="6" fill="#ff3b47"/>')
    s += f'<path d="M{mx} {y1 - 40} q14 16 0 30 q-14 -14 0 -30 Z" fill="#ffd23f" stroke="{INK}" stroke-width="4"/>'
    # الستارتان المربوطتان والقضيب
    for side in (-1, 1):
        ex = x0 - 70 if side < 0 else x1 + 70
        ix = x0 + 40 if side < 0 else x1 - 40
        tie_y = y0 + h * .62
        d = (f"M{ex} {y0 - 70} L{ix} {y0 - 70} Q{(ex + ix) / 2 + side * 10} {tie_y - 120} {ex + side * 20} {tie_y} "
             f"Q{ex - side * 30} {tie_y + 140} {ex - side * 10} {y1 + 160} L{ex - side * 110} {y1 + 160} "
             f"Q{ex - side * 120} {tie_y + 60} {ex - side * 60} {tie_y} Q{ex - side * 110} {y0 + 120} {ex - side * 110} {y0 - 70} Z")
        s += ol(f'<path d="{d}" fill="url(#door)"/>')
        s += line(f"M{ex - side * 40} {y0 - 50} Q{ex - side * 30} {tie_y - 40} {ex} {tie_y} M{ex - side * 80} {y0 - 40} Q{ex - side * 80} {tie_y + 40} {ex - side * 70} {y1 + 150}", 5, "#8f1c26")
        s += ol(f'<ellipse cx="{ex + side * 6}" cy="{tie_y}" rx="34" ry="18" fill="url(#gold)"/>')
    s += ol(f'<rect x="{x0 - 200}" y="{y0 - 88}" width="{w + 400}" height="24" rx="12" fill="url(#gold)"/>'
            f'<circle cx="{x0 - 200}" cy="{y0 - 76}" r="26" fill="url(#gold)"/><circle cx="{x1 + 200}" cy="{y0 - 76}" r="26" fill="url(#gold)"/>')
    return s


def wreath(cx, cy, r=90):
    s = ""
    for i in range(18):
        a = i / 18 * 2 * math.pi
        s += f'<circle cx="{cx + r * math.cos(a):.0f}" cy="{cy + r * math.sin(a):.0f}" r="{r * .38:.0f}" fill="#1f9a5a"/>'
    s = ol(s + f'<circle cx="{cx}" cy="{cy}" r="{r * .55:.0f}" fill="url(#wall)"/>')
    for i in range(6):
        a = i / 6 * 2 * math.pi + .3
        s += f'<circle cx="{cx + r * math.cos(a):.0f}" cy="{cy + r * math.sin(a):.0f}" r="13" fill="#ff3b47" stroke="{INK}" stroke-width="4"/>'
    s += ol(f'<path d="M{cx} {cy + r + 10} l-60 -34 v68 Z M{cx} {cy + r + 10} l60 -34 v68 Z" fill="#ff3b47"/>'
            f'<circle cx="{cx}" cy="{cy + r + 10}" r="18" fill="#ff3b47"/>')
    return s


def sofa():
    cx, by = POS["sofa"]
    sy = POS["seat_y"]
    x0, x1 = cx - 520, cx + 520
    s = (f'<rect x="{x0 + 40}" y="{sy - 260}" width="{x1 - x0 - 80}" height="280" rx="80" fill="url(#sofaR)"/>'     # الظهر
         f'<rect x="{x0 + 70}" y="{sy - 20}" width="{x1 - x0 - 140}" height="{by - sy - 30}" rx="30" fill="url(#sofaD)"/>'  # القاعدة
         f'<rect x="{x0 + 60}" y="{sy - 40}" width="{(x1 - x0) / 2 - 64}" height="70" rx="30" fill="url(#sofaR)"/>'        # وسادتا المقعد
         f'<rect x="{cx + 4}" y="{sy - 40}" width="{(x1 - x0) / 2 - 64}" height="70" rx="30" fill="url(#sofaR)"/>'
         f'<rect x="{x0}" y="{sy - 150}" width="120" height="{by - sy + 120}" rx="56" fill="url(#sofaR)"/>'               # المسندان
         f'<rect x="{x1 - 120}" y="{sy - 150}" width="120" height="{by - sy + 120}" rx="56" fill="url(#sofaR)"/>')
    s = ol(s)
    s += line(f"M{cx} {sy - 34} V{sy + 26}", 5, "#157784")
    for lx in (x0 + 110, x1 - 110):
        s += ol(f'<rect x="{lx - 18}" y="{by - 10}" width="36" height="40" rx="8" fill="#6b3d1e"/>')
    # وسادتان مزخرفتان: خضراء بندفة ثلج، وبيضاء بقلب أحمر
    s += ol(f'<rect x="{x0 + 130}" y="{sy - 200}" width="170" height="160" rx="40" fill="#23a26a" transform="rotate(-8 {x0 + 215} {sy - 120})"/>')
    s += line(f"M{x0 + 215} {sy - 160} V{sy - 80} M{x0 + 180} {sy - 140} L{x0 + 250} {sy - 100} M{x0 + 180} {sy - 100} L{x0 + 250} {sy - 140}", 6, "#ffffff")
    s += ol(f'<rect x="{x1 - 300}" y="{sy - 200}" width="170" height="160" rx="40" fill="#ffffff" transform="rotate(8 {x1 - 215} {sy - 120})"/>')
    s += f'<path d="M{x1 - 215} {sy - 92} c-40 -30 -30 -62 0 -50 c30 -12 40 20 0 50 Z" fill="#ff3b47" stroke="{INK}" stroke-width="4"/>'
    return s


def tree():
    cx, by = POS["tree"]
    s = ol(f'<rect x="{cx - 150}" y="{by - 40}" width="300" height="110" rx="22" fill="#e63946"/>'    # أصيص أحمر
           f'<rect x="{cx - 34}" y="{by - 120}" width="68" height="100" fill="#7a4a24"/>')
    s += line(f"M{cx - 150} {by + 10} H{cx + 150}", 10, "#ffd23f")
    tiers = [(by - 110, 360, 330), (by - 350, 300, 300), (by - 570, 230, 260), (by - 760, 150, 220)]
    body = ""
    for base, half, hgt in tiers:
        body += (f'<path d="M{cx} {base - hgt} Q{cx + half * .5} {base - hgt * .45} {cx + half} {base} '
                 f'Q{cx + half * .5} {base + 40} {cx} {base + 20} Q{cx - half * .5} {base + 40} {cx - half} {base} '
                 f'Q{cx - half * .5} {base - hgt * .45} {cx} {base - hgt} Z" fill="url(#treeG)"/>')
    s += ol(body)
    # ثلج على أطراف الطبقات
    for base, half, hgt in tiers:
        s += f'<path d="M{cx - half + 20} {base - 6} Q{cx - half * .5} {base + 24} {cx} {base + 6} Q{cx + half * .5} {base + 24} {cx + half - 20} {base - 6}" fill="none" stroke="#ffffff" stroke-width="16"/>'
    # زينة: كرات وسلسلة ذهبية
    rnd = random.Random(7)
    balls = []
    for base, half, hgt in tiers:
        for k in range(int(half / 70)):
            t = (k + .5) / int(half / 70)
            x = cx - half * .8 + t * half * 1.6
            y = base - 40 - rnd.random() * hgt * .45
            if abs(x - cx) < half * (1 - (base - y) / hgt) * .9:
                balls.append((x, y))
    for i, (x, y) in enumerate(balls):
        c = ["#ff3b47", "#ffd23f", "#3fa8ff", "#ff8cf0", "#ffffff"][i % 5]
        s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="24" fill="{c}" stroke="{INK}" stroke-width="5"/><circle cx="{x - 8:.0f}" cy="{y - 8:.0f}" r="7" fill="#fff" opacity=".8"/>'
    for base, half, hgt in tiers[:3]:
        s += line(f"M{cx - half * .75} {base - hgt * .2} Q{cx} {base - hgt * .05} {cx + half * .7} {base - hgt * .38}", 9, "#ffd23f")
    # النجمة
    ty = tiers[-1][0] - tiers[-1][2] - 20
    pts = " ".join(f"{cx + (70 if i % 2 == 0 else 30) * math.sin(i * math.pi / 5):.0f},{ty - (70 if i % 2 == 0 else 30) * math.cos(i * math.pi / 5):.0f}" for i in range(10))
    s += ol(f'<polygon points="{pts}" fill="url(#gold)"/>')
    # مصابيح الشجرة (مواقع للوهج)
    lights = []
    for j, (base, half, hgt) in enumerate(tiers):
        for k in range(5):
            t = (k + .5) / 5
            x = cx - half * .85 + t * half * 1.7
            y = base - 10 - (abs(x - cx) < half * .4) * 20
            lights.append((x, y, LIGHT_COLS[(j + k) % 5]))
    for x, y, c in lights:
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="10" ry="14" fill="{c}" stroke="{INK}" stroke-width="4"/>'
    return s, lights + [(cx, ty, "#fff3a8")]


def cat_bed_back():
    cx, cy = POS["bed"]
    return ol(f'<ellipse cx="{cx}" cy="{cy}" rx="200" ry="70" fill="url(#basketG)"/>'
              f'<ellipse cx="{cx}" cy="{cy - 6}" rx="166" ry="48" fill="url(#bedC)"/>')


def cat_bed_front():
    cx, cy = POS["bed"]
    s = ol(f'<path d="M{cx - 200} {cy} Q{cx - 200} {cy + 70} {cx} {cy + 74} Q{cx + 200} {cy + 70} {cx + 200} {cy} '
           f'Q{cx + 150} {cy + 30} {cx} {cy + 34} Q{cx - 150} {cy + 30} {cx - 200} {cy} Z" fill="url(#basketG)"/>')
    for k in range(-3, 4):
        s += line(f"M{cx + k * 50} {cy + 34} q4 18 0 36", 4, "#9a6228")
    return s


def table():
    cx, fy = POS["table"]
    ty = POS["table_top"]
    x0, x1 = cx - 330, cx + 330
    s = ol(f'<rect x="{x0 + 40}" y="{ty + 40}" width="34" height="{fy - ty + 10}" rx="10" fill="url(#wood)"/>'
           f'<rect x="{x1 - 74}" y="{ty + 40}" width="34" height="{fy - ty + 10}" rx="10" fill="url(#wood)"/>'
           f'<path d="M{x0 + 30} {ty} H{x1 - 30} L{x1} {ty + 50} H{x0} Z" fill="#e7b277"/>'
           f'<rect x="{x0}" y="{ty + 46}" width="{x1 - x0}" height="30" rx="8" fill="url(#wood)"/>')
    # لفافة ورق تغليف وبكرة شريط على الطاولة
    s += ol(f'<rect x="{x1 - 230}" y="{ty + 2}" width="170" height="34" rx="16" fill="#23a26a"/>'
            f'<circle cx="{x0 + 110}" cy="{ty + 22}" r="22" fill="#ff3b47"/>')
    s += line(f"M{x1 - 200} {ty + 10} l20 18 M{x1 - 160} {ty + 10} l20 18 M{x1 - 120} {ty + 10} l20 18", 5, "#ffffff")
    return s


def basket_back():
    x, y = POS["basket"]
    return ol(f'<ellipse cx="{x}" cy="{y - 110}" rx="140" ry="34" fill="#8a5424"/>')


def basket_front():
    x, y = POS["basket"]
    s = ol(f'<path d="M{x - 140} {y - 110} L{x - 112} {y} H{x + 112} L{x + 140} {y - 110} Q{x} {y - 80} {x - 140} {y - 110} Z" fill="url(#basketG)"/>'
           f'<path d="M{x - 120} {y - 120} Q{x} {y - 300} {x + 120} {y - 120}" fill="none" stroke="#b87a34" stroke-width="22"/>')
    for k in range(-2, 3):
        s += line(f"M{x + k * 46} {y - 96} L{x + k * 40} {y - 6}", 4, "#8a5424")
    s += f'<path d="M{x - 40} {y - 60} l-40 -24 v48 Z M{x - 40} {y - 60} l40 -24 v48 Z" fill="#ff3b47" stroke="{INK}" stroke-width="4"/>'
    return s


def room():
    s = f'<rect width="{WW}" height="{FLOOR_Y}" fill="url(#wall)"/><rect width="{WW}" height="{FLOOR_Y}" fill="url(#flakes)"/>'
    s += f'<rect y="{FLOOR_Y - 230}" width="{WW}" height="230" fill="url(#wain)"/>'
    s += line(f"M0 {FLOOR_Y - 230} H{WW}", 14, "#ffd23f")
    for x in range(80, WW, 260):
        s += f'<rect x="{x}" y="{FLOOR_Y - 196}" width="200" height="160" rx="16" fill="none" stroke="#118048" stroke-width="7"/>'
    # الأرضية الخشبية وسجادة زرقاء بنقوش ثلج
    s += f'<rect y="{FLOOR_Y}" width="{WW}" height="{WH - FLOOR_Y}" fill="url(#floor)"/>'
    for y in range(FLOOR_Y + 60, WH, 90):
        s += line(f"M0 {y} H{WW}", 4, "#b06a33")
    s += ol(f'<ellipse cx="1700" cy="1560" rx="900" ry="190" fill="url(#rug)"/>')
    s += f'<ellipse cx="1700" cy="1560" rx="820" ry="160" fill="none" stroke="#ffffff" stroke-width="10" stroke-dasharray="30 22"/>'
    for k in range(-3, 4):
        fx = 1700 + k * 220
        s += line(f"M{fx} 1530 v60 M{fx - 26} 1545 l52 30 M{fx - 26} 1575 l52 -30", 6, "#ffd0d4")
    # مدخل الغرفة: باب حقيقي — إطار خشبي أبيض بزخرفة، جناح أبيض بألواح مفتوح نحو الداخل، وممرّ مضيء خلفه
    e0, e1 = POS["entrance"]
    dt = 300                                     # أعلى فتحة الباب
    s += f'<rect x="{e0}" y="{dt}" width="{e1 - e0}" height="{FLOOR_Y + 40 - dt}" fill="#ffd99a"/>'          # جدار الممرّ
    s += f'<path d="M{e0} {FLOOR_Y + 40} L{e1} {FLOOR_Y + 40} L{e1 - 90} {FLOOR_Y - 120} L{e0 + 90} {FLOOR_Y - 120} Z" fill="#e2a868"/>'  # أرضية الممرّ
    s += line(f"M{e0 + 60} {FLOOR_Y - 60} H{e1 - 60} M{e0 + 30} {FLOOR_Y - 10} H{e1 - 30}", 4, "#c48a4c")
    s += ol(f'<rect x="{(e0 + e1) / 2 - 70}" y="{dt + 200}" width="140" height="110" rx="8" fill="#9fd0ff"/>')     # لوحة في الممرّ
    s += f'<path d="M{(e0 + e1) / 2 - 50} {dt + 290} l40 -50 l30 30 l20 -20 l30 40 Z" fill="#23a26a"/>'
    s += ol(f'<circle cx="{(e0 + e1) / 2}" cy="{dt + 60}" r="34" fill="#fff3a8"/>')                              # مصباح السقف
    # جناح الباب المفتوح (منظور: شبه منحرف على الحافة اليسرى) بألواح ومقبض ذهبي
    s += ol(f'<path d="M{e0 + 6} {dt + 6} L{e0 + 120} {dt + 60} L{e0 + 120} {FLOOR_Y + 10} L{e0 + 6} {FLOOR_Y + 40} Z" fill="#ffffff"/>')
    s += (f'<path d="M{e0 + 30} {dt + 60} L{e0 + 96} {dt + 92} V{dt + 430} L{e0 + 30} {dt + 420} Z M{e0 + 30} {dt + 480} L{e0 + 96} {dt + 490} V{FLOOR_Y - 40} L{e0 + 30} {FLOOR_Y - 20} Z" '
          f'fill="none" stroke="#d8cdbd" stroke-width="6"/>')
    s += f'<circle cx="{e0 + 100}" cy="{(dt + FLOOR_Y) / 2 + 40}" r="12" fill="url(#gold)" stroke="{INK}" stroke-width="4"/>'
    # الإطار: قائمان وعتبة علوية بتاج
    s += ol(f'<path d="M{e0 - 40} {FLOOR_Y + 50} V{dt - 40} H{e1 + 40} V{FLOOR_Y + 50} H{e1} V{dt} H{e0} V{FLOOR_Y + 50} Z" fill="#ffffff"/>'
            f'<rect x="{e0 - 70}" y="{dt - 90}" width="{e1 - e0 + 140}" height="56" rx="10" fill="#ffffff"/>')
    s += line(f"M{e0 - 20} {FLOOR_Y + 40} V{dt - 20} H{e1 + 20} V{FLOOR_Y + 40}", 4, "#d8cdbd")
    s += ol(f'<rect x="{e0 - 10}" y="{FLOOR_Y + 30}" width="{e1 - e0 + 20}" height="24" rx="6" fill="#b8743f"/>')   # العتبة
    s += wreath((e0 + e1) / 2, dt - 160, 60)
    # النافذة والإكليل الأخضر والأضواء
    s += window(1330, 230, 1970, 780)
    gl, glights = garland(560, 3150, 60, 40, 26, 0)
    s += gl
    # إطاران دائريان: كرة ثلج ورجل ثلج
    s += ol(f'<circle cx="980" cy="470" r="110" fill="#ffffff"/>')
    s += f'<circle cx="980" cy="470" r="84" fill="#bfe0ff" stroke="{INK}" stroke-width="5"/>'
    s += ol(f'<circle cx="980" cy="500" r="40" fill="#fff"/><circle cx="980" cy="440" r="28" fill="#fff"/>')
    s += f'<path d="M980 444 l22 6 l-22 6 Z" fill="#ff8a3c"/><circle cx="970" cy="432" r="4" fill="{INK}"/><circle cx="990" cy="432" r="4" fill="{INK}"/>'
    s += ol(f'<circle cx="2300" cy="470" r="110" fill="#ffffff"/>')
    s += f'<circle cx="2300" cy="470" r="84" fill="#ffd9de" stroke="{INK}" stroke-width="5"/>'
    s += ol(f'<path d="M2300 400 L2350 520 H2250 Z" fill="#23a26a"/>') + f'<circle cx="2300" cy="398" r="10" fill="#ffd23f"/>'
    s += cat_bed_back() + basket_back()
    s += sofa()
    t, tlights = tree()
    s += t
    return s, glights + tlights


# ------------------------------------------------------------------ باب البيت (ممرّ داخلي بباب مفتوح على الثلج)
def door_scene():
    s = f'<rect width="{WW}" height="{WH}" fill="url(#wall)"/><rect width="{WW}" height="{FLOOR_Y}" fill="url(#flakes)"/>'
    s += f'<rect y="{FLOOR_Y - 230}" width="{WW}" height="230" fill="url(#wain)"/>' + line(f"M0 {FLOOR_Y - 230} H{WW}", 14, "#ffd23f")
    s += f'<rect y="{FLOOR_Y}" width="{WW}" height="{WH - FLOOR_Y}" fill="url(#floor)"/>'
    for y in range(FLOOR_Y + 60, WH, 90):
        s += line(f"M0 {y} H{WW}", 4, "#b06a33")
    # فتحة الباب العريضة: الخارج ثلجي نهاري ساطع، والعتبة منخفضة ليقف الضيوف على مستوى نظر الطفلين
    x0, x1, top, sill = 900, 1950, 420, 1560
    s += f'<clipPath id="doorOpen"><rect x="{x0}" y="{top}" width="{x1 - x0}" height="{sill - top}"/></clipPath><g clip-path="url(#doorOpen)">'
    s += f'<rect x="{x0}" y="{top}" width="{x1 - x0}" height="{sill - top}" fill="#9fd0ff"/>'
    # بيوت بعيدة بنوافذ مضيئة وسطوح ثلجية
    for hx, hw in ((960, 250), (1560, 280)):
        hy = 820
        s += ol(f'<rect x="{hx}" y="{hy}" width="{hw}" height="200" fill="#ffb4a2"/>'
                f'<path d="M{hx - 30} {hy} L{hx + hw / 2} {hy - 120} L{hx + hw + 30} {hy} Z" fill="#ffffff"/>')
        s += f'<rect x="{hx + hw / 2 - 40}" y="{hy + 60}" width="80" height="70" rx="8" fill="#ffe17a" stroke="{INK}" stroke-width="5"/>'
    s += f'<path d="M{x0} 1040 Q{x0 + 260} 950 {x0 + 520} 1010 T{x1} 980 V{sill} H{x0} Z" fill="url(#snowG)"/>'
    s += line(f"M{x0} 1040 Q{x0 + 260} 950 {x0 + 520} 1010 T{x1} 980", 6)
    for fx, sc in ((1470, .85), (1880, .7)):
        py = 1060
        s += (f'<path d="M{fx} {py - 260 * sc} L{fx + 110 * sc} {py} H{fx - 110 * sc} Z" fill="#1b7a4a" stroke="{INK}" stroke-width="6"/>'
              f'<path d="M{fx} {py - 260 * sc} L{fx + 50 * sc} {py - 140 * sc} Q{fx} {py - 120 * sc} {fx - 50 * sc} {py - 140 * sc} Z" fill="#fff"/>')
    # رجل ثلج صغير في الحديقة
    s += ol(f'<circle cx="1020" cy="1180" r="80" fill="#fff"/><circle cx="1020" cy="1070" r="56" fill="#fff"/>')
    s += (f'<path d="M1020 1072 l34 8 l-34 8 Z" fill="#ff8a3c"/><circle cx="1006" cy="1058" r="6" fill="{INK}"/><circle cx="1032" cy="1058" r="6" fill="{INK}"/>'
          + ol(f'<rect x="970" y="1110" width="100" height="22" rx="10" fill="#e63946"/>'))
    s += '</g>'
    # عتبة مغطّاة بالثلج تحت أقدام الضيوف
    s += ol(f'<rect x="{x0 - 20}" y="{sill - 50}" width="{x1 - x0 + 40}" height="70" fill="#d9e6f5"/>')
    # الإطار الخشبي الأبيض بتاج، ونافذة نصف دائرية فوق الباب، وجناحان أحمران مفتوحان نحو الداخل بألواح ومقبضين
    mx = (x0 + x1) / 2
    s += ol(f'<path d="M{x0} {top} A{(x1 - x0) / 2} 200 0 0 1 {x1} {top} Z" fill="#cfe8ff"/>')
    s += line(f"M{mx} {top} V{top - 200} M{mx} {top} L{x0 + 120} {top - 120} M{mx} {top} L{x1 - 120} {top - 120}", 10, "#ffffff")
    s += ol(f'<path d="M{x0 - 60} {sill + 20} V{top} A{(x1 - x0) / 2 + 60} 260 0 0 1 {x1 + 60} {top} V{sill + 20} H{x1} V{top} '
            f'A{(x1 - x0) / 2} 200 0 0 0 {x0} {top} V{sill + 20} Z" fill="#ffffff"/>')
    s += ol(f'<rect x="{x0 - 100}" y="{top - 290}" width="{x1 - x0 + 200}" height="50" rx="12" fill="#ffffff"/>')
    for side in (-1, 1):
        hx = x0 if side < 0 else x1
        ox = hx + side * 260
        s += ol(f'<path d="M{hx + side * 6} {top} L{ox} {top + 60} V{sill + 110} L{hx + side * 6} {sill + 20} Z" fill="url(#door)"/>')
        s += (f'<path d="M{hx + side * 40} {top + 60} L{ox - side * 40} {top + 110} V{(top + sill) / 2} L{hx + side * 40} {(top + sill) / 2 - 20} Z '
              f'M{hx + side * 40} {(top + sill) / 2 + 30} L{ox - side * 40} {(top + sill) / 2 + 50} V{sill + 50} L{hx + side * 40} {sill - 20} Z" '
              f'fill="none" stroke="#8f1c26" stroke-width="7"/>')
        s += f'<circle cx="{ox - side * 30}" cy="{(top + sill) / 2 + 10}" r="16" fill="url(#gold)" stroke="{INK}" stroke-width="5"/>'
    s += wreath(x0 - 140, top + 300, 60)
    # مصباحا الشرفة على الجانبين
    for lx in (x0 - 330, x1 + 330):
        s += ol(f'<rect x="{lx - 40}" y="{top + 40}" width="80" height="120" rx="14" fill="#2b2b33"/>')
        s += f'<rect x="{lx - 26}" y="{top + 56}" width="52" height="84" rx="8" fill="#fff3a8"/><circle cx="{lx}" cy="{top + 98}" r="70" fill="url(#glow)"/>'
    gl, gpts = garland(x0 - 100, x1 + 100, top - 330, 40, 18, 2)
    s += gl
    # ممسحة الباب
    s += ol(f'<rect x="{(x0 + x1) / 2 - 300}" y="{sill + 60}" width="600" height="70" rx="16" fill="#23a26a"/>')
    return s, gpts


def render(items):
    os.makedirs(OUT, exist_ok=True)
    man = []
    for name, body, w, h in items:
        p = os.path.join(OUT, name)
        open(p + ".svg", "w").write(svg(body, w, h))
        man.append({"svg": p + ".svg", "png": p + ".png", "w": round(w * SCALE), "h": round(h * SCALE)})
    mf = os.path.join(OUT, "manifest.json")
    json.dump(man, open(mf, "w"))
    subprocess.run(["node", os.path.join(CH, "render_svgs.js"), mf], check=True, cwd=CH)
    for m in man:
        os.remove(m["svg"])
    os.remove(mf)


def main():
    rm, lights = room()
    dr, dlights = door_scene()
    render([("room", rm, WW, WH), ("door", dr, WW, WH),
            ("table_fg", table(), WW, WH), ("bed_front", cat_bed_front(), WW, WH), ("basket_front", basket_front(), WW, WH)])
    json.dump({"room": lights, "door": dlights, "pos": POS}, open(os.path.join(OUT, "lights.json"), "w"))
    print("خلفيات:", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
