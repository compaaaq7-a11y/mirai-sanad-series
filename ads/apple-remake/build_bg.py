"""خلفية «يا تفاحة يا حمرا» (النسخة الجديدة): حوش بيت بغدادي قديم عند العصر.

العالم 3200×1800. الجدار الخلفي طابوق أصفر بأقواس في الطابق الأرضي وشناشيل خشبية في الأعلى،
أرضية كاشي ملوّن، نافورة مثمّنة في الوسط، نخلة في الزاوية اليسرى، باب خشبي مقوّس يساراً،
وشجرة تفاح في أصيص فخّاري كبير يميناً بغصن منخفض فيه ثلاثة مواضع للتفاحات.

طبقات منفصلة: bg (كل شيء)، fountain_front (النافورة كاملة: يختبئ القنفذ خلفها)،
pot_front (مقدّمة الأصيص)، وسماء الغروب sky_sunset لمقطع الختام.

    python3 build_bg.py          ← out/bg/*.png  و out/bg/pos.json
"""
import json
import math
import os
import random
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(os.path.dirname(HERE), "characters", "2d")
SCALE = float(os.environ.get("BG_SCALE", "1"))
OUT = os.path.join(HERE, "out", "bg2x" if SCALE == 2 else "bg")
WW, WH = 3200, 1800
INK = "#3a2416"
FLOOR_Y = 1120

POS = {
    "door": (640, 1120),            # مركز قاعدة الباب
    "palm": (230, 1160),
    "fountain": (1480, 1390),       # مركز الحوض
    "pot": (2420, 1360),            # مركز قاعدة الأصيص (حافته العليا y≈1180)
    "slots": [(2230, 975), (2420, 1010), (2610, 975)],   # مواضع التفاحات على الغصن (أحمر في الوسط)
    "rail": (2050, 560),            # درابزين الشناشيل حيث يقف الهدهد
}

DEFS = f"""
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7cc6f2"/><stop offset="1" stop-color="#c9ecff"/></linearGradient>
<linearGradient id="skyS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff9a5a"/><stop offset=".6" stop-color="#ffc979"/><stop offset="1" stop-color="#ffe8b0"/></linearGradient>
<linearGradient id="brick" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3cf8e"/><stop offset="1" stop-color="#e5b56d"/></linearGradient>
<pattern id="bricks" width="120" height="60" patternUnits="userSpaceOnUse">
  <path d="M0 30 H120 M0 60 H120 M60 0 V30 M0 30 V60 M120 30 V60" stroke="#c9944f" stroke-width="3" opacity=".5" fill="none"/></pattern>
<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9a5b2e"/><stop offset="1" stop-color="#6f3d1c"/></linearGradient>
<linearGradient id="woodL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8743f"/><stop offset="1" stop-color="#8f552a"/></linearGradient>
<pattern id="lattice" width="36" height="36" patternUnits="userSpaceOnUse">
  <rect width="36" height="36" fill="#4a2a14"/><path d="M0 0 L36 36 M36 0 L0 36" stroke="#c98a4b" stroke-width="7"/><circle cx="18" cy="18" r="5" fill="#e9b26a"/></pattern>
<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5ec2d6"/><stop offset="1" stop-color="#2f8fa8"/></linearGradient>
<pattern id="tiles" width="160" height="160" patternUnits="userSpaceOnUse">
  <rect width="160" height="160" fill="#f6e6c8"/>
  <path d="M80 6 L154 80 L80 154 L6 80 Z" fill="#2aa6a0"/><path d="M80 34 L126 80 L80 126 L34 80 Z" fill="#f6e6c8"/>
  <circle cx="80" cy="80" r="20" fill="#e8553f"/><circle cx="80" cy="80" r="8" fill="#ffd24a"/>
  <g fill="#1f6fa8"><path d="M0 0 H30 L0 30 Z"/><path d="M160 0 V30 L130 0 Z"/><path d="M0 160 V130 L30 160 Z"/><path d="M160 160 H130 L160 130 Z"/></g>
  <rect width="160" height="160" fill="none" stroke="#d8c19a" stroke-width="3"/></pattern>
<linearGradient id="floorShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a2416" stop-opacity=".22"/><stop offset=".35" stop-color="#3a2416" stop-opacity="0"/></linearGradient>
<linearGradient id="turq" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3cc2c0"/><stop offset="1" stop-color="#1d8d95"/></linearGradient>
<linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fe3f0"/><stop offset="1" stop-color="#46b5d6"/></linearGradient>
<linearGradient id="clay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0844f"/><stop offset="1" stop-color="#b85a2e"/></linearGradient>
<linearGradient id="leafG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#57c25c"/><stop offset="1" stop-color="#2f8f3e"/></linearGradient>
<linearGradient id="palmG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3fae5a"/><stop offset="1" stop-color="#23803c"/></linearGradient>
<linearGradient id="trunk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a3693a"/><stop offset="1" stop-color="#7a4a24"/></linearGradient>
<radialGradient id="sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff6c8" stop-opacity=".9"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/></radialGradient>
<filter id="ol" x="-5%" y="-5%" width="110%" height="110%"><feMorphology in="SourceAlpha" operator="erode" radius="2" result="e"/><feMorphology in="e" operator="dilate" radius="7" result="d"/><feFlood flood-color="{INK}"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""


def svg(body, w=WW, h=WH):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * SCALE:.0f}" height="{h * SCALE:.0f}"><defs>{DEFS}</defs>'
            f'<g stroke="none" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def ol(s):
    return f'<g filter="url(#ol)">{s}</g>'


def line(d, w=6, c=INK):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"/>'


# ------------------------------------------------------------------ عناصر
def sky(sunset=False):
    s = f'<rect width="{WW}" height="300" fill="url(#{"skyS" if sunset else "sky"})"/>'
    if not sunset:
        for x, y, k in ((520, 120, 1), (1700, 80, .8), (2700, 150, 1.1)):
            s += (f'<g transform="translate({x} {y}) scale({k})" fill="#fff" opacity=".95">'
                  '<ellipse cx="0" cy="0" rx="90" ry="36"/><ellipse cx="-60" cy="12" rx="60" ry="28"/><ellipse cx="62" cy="10" rx="64" ry="30"/></g>')
    else:
        s += '<circle cx="2900" cy="260" r="200" fill="url(#sun)"/><circle cx="2900" cy="270" r="70" fill="#ffd36b"/>'
    return s


def back_wall():
    s = f'<rect y="230" width="{WW}" height="{FLOOR_Y - 230}" fill="url(#brick)"/><rect y="230" width="{WW}" height="{FLOOR_Y - 230}" fill="url(#bricks)"/>'
    # الحافة العليا للسطح (ستارة السطح)
    s += ol(f'<rect y="210" width="{WW}" height="44" fill="#d9a35c"/>')
    s += ''.join(f'<rect x="{x}" y="196" width="40" height="22" fill="#e9b870" stroke="{INK}" stroke-width="5"/>' for x in range(30, WW, 120))
    # شريط فاصل بين الطابقين
    s += ol(f'<rect y="640" width="{WW}" height="34" fill="#c98a4b"/>')
    # أقواس الطابق الأرضي (رواق): بين الباب والأصيص
    for cx in (1080, 1480, 1880):
        s += ol(f'<path d="M{cx - 150} {FLOOR_Y} V860 Q {cx - 150} 720 {cx} 700 Q {cx + 150} 720 {cx + 150} 860 V{FLOOR_Y} Z" fill="#7a4a2a"/>')
        s += f'<path d="M{cx - 120} {FLOOR_Y} V870 Q {cx - 120} 750 {cx} 734 Q {cx + 120} 750 {cx + 120} 870 V{FLOOR_Y} Z" fill="#5a3418"/>'
        s += f'<path d="M{cx - 120} {FLOOR_Y} V870 Q {cx - 120} 750 {cx} 734 Q {cx + 120} 750 {cx + 120} 870 V{FLOOR_Y} Z" fill="#000" opacity=".18"/>'
        s += ol(f'<circle cx="{cx}" cy="690" r="16" fill="#2aa6a0"/>')
    # فانوس معلّق في القوس الأوسط
    s += line("M1480 734 V800", 4) + ol('<path d="M1452 800 H1508 L1500 870 H1460 Z" fill="#ffcf5a"/>') + '<circle cx="1480" cy="835" r="40" fill="#fff3a8" opacity=".35"/>'
    # شناشيل الطابق العلوي: ثلاث كتل بارزة بشبابيك خشبية مشبّكة
    for x0, w in ((880, 560), (1640, 640), (2560, 520)):
        s += ol(f'<path d="M{x0} 600 H{x0 + w} L{x0 + w - 30} 640 H{x0 + 30} Z" fill="url(#wood)"/>')         # قاعدة بارزة
        s += ol(f'<rect x="{x0}" y="300" width="{w}" height="300" fill="url(#wood)"/>')
        s += ol(f'<rect x="{x0 - 16}" y="282" width="{w + 32}" height="26" fill="#8a4f24"/>')
        n = max(3, round(w / 170))
        pw = (w - 40) / n
        for i in range(n):
            px = x0 + 20 + i * pw
            s += f'<rect x="{px + 12:.0f}" y="330" width="{pw - 24:.0f}" height="120" rx="10" fill="url(#glass)" stroke="{INK}" stroke-width="5"/>'
            s += f'<path d="M{px + pw / 2:.0f} 330 V450 M{px + 12:.0f} 390 H{px + pw - 12:.0f}" stroke="#4a2a14" stroke-width="6"/>'
            s += f'<rect x="{px + 12:.0f}" y="468" width="{pw - 24:.0f}" height="112" fill="url(#lattice)" stroke="{INK}" stroke-width="5"/>'
    return s


def door():
    x, y = POS["door"]
    s = ol(f'<path d="M{x - 190} {y} V760 Q {x - 190} 560 {x} 540 Q {x + 190} 560 {x + 190} 760 V{y} Z" fill="#c98a4b"/>')
    s += f'<path d="M{x - 150} {y} V770 Q {x - 150} 600 {x} 584 Q {x + 150} 600 {x + 150} 770 V{y} Z" fill="url(#woodL)" stroke="{INK}" stroke-width="6"/>'
    s += line(f"M{x} 586 V{y}", 6)
    for dx in (-75, 75):
        for yy in (700, 860, 1000):
            s += f'<rect x="{x + dx - 50}" y="{yy}" width="100" height="110" rx="8" fill="none" stroke="#6f3d1c" stroke-width="6"/>'
        for yy in (740, 900, 1040):
            s += ''.join(f'<circle cx="{x + dx + k}" cy="{yy}" r="7" fill="#ffd24a" stroke="{INK}" stroke-width="3"/>' for k in (-30, 30))
    s += f'<circle cx="{x - 22}" cy="900" r="12" fill="#ffd24a" stroke="{INK}" stroke-width="4"/><circle cx="{x + 22}" cy="900" r="12" fill="#ffd24a" stroke="{INK}" stroke-width="4"/>'
    # عتبة
    s += ol(f'<rect x="{x - 210}" y="{y - 8}" width="420" height="28" fill="#d9c3a0"/>')
    return s


def floor():
    s = f'<rect y="{FLOOR_Y}" width="{WW}" height="{WH - FLOOR_Y}" fill="url(#tiles)"/>'
    s += f'<rect y="{FLOOR_Y}" width="{WW}" height="{WH - FLOOR_Y}" fill="#fff8ea" opacity=".38"/><rect y="{FLOOR_Y}" width="{WW}" height="{WH - FLOOR_Y}" fill="url(#floorShade)"/>'
    s += line(f"M0 {FLOOR_Y} H{WW}", 8)
    # إطار قاعدة الجدار (إزارة)
    s += ol(f'<rect y="{FLOOR_Y - 60}" width="{WW}" height="60" fill="#2aa6a0"/>')
    s += ''.join(f'<path d="M{x} {FLOOR_Y - 30} l20 -20 l20 20 l-20 20 Z" fill="#ffd24a" stroke="{INK}" stroke-width="4"/>' for x in range(20, WW, 90))
    return s


def palm():
    x, y = POS["palm"]
    s = ""
    # جذع مقوّس بحلقات
    s += ol(f'<path d="M{x - 40} {y} Q {x - 30} {y - 400} {x + 40} {y - 800} L{x + 100} {y - 790} Q {x + 30} {y - 400} {x + 40} {y} Z" fill="url(#trunk)"/>')
    for i in range(1, 16):
        t = i / 16
        yy = y - 800 * t
        xx = x + 70 * t ** 2 - 4
        s += line(f"M{xx - 38:.0f} {yy:.0f} Q {xx:.0f} {yy + 18:.0f} {xx + 42:.0f} {yy - 4:.0f}", 5, "#5e3517")
    cx, cy = x + 70, y - 800
    fr = ""
    for a in (-170, -140, -110, -70, -40, -10, 20, 200):
        r = math.radians(a)
        ex, ey = cx + 330 * math.cos(r), cy + 330 * math.sin(r) * .7 + 120
        mx, my = cx + 180 * math.cos(r), cy + 180 * math.sin(r) * .7 - 60
        fr += f'<path d="M{cx} {cy} Q {mx:.0f} {my:.0f} {ex:.0f} {ey:.0f} Q {mx + 20:.0f} {my + 60:.0f} {cx} {cy + 20} Z" fill="url(#palmG)"/>'
    s += ol(fr)
    s += ol(''.join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="22" fill="#d9822b"/>' for dx, dy in ((-30, 40), (0, 56), (30, 42), (-12, 76), (18, 80))))
    # حوض النخلة
    s += ol(f'<path d="M{x - 150} {y} H{x + 150} L{x + 130} {y + 70} H{x - 130} Z" fill="#2aa6a0"/>')
    return s


def fountain(front_only=False):
    x, y = POS["fountain"]
    back = ""
    if not front_only:
        back += ol(f'<ellipse cx="{x}" cy="{y - 60}" rx="330" ry="90" fill="url(#turq)"/>')
        back += f'<ellipse cx="{x}" cy="{y - 60}" rx="290" ry="68" fill="url(#water)"/>'
        back += ''.join(f'<path d="M{x + dx} {y - 70} q 30 -10 60 0" stroke="#e8fbff" stroke-width="6" fill="none"/>' for dx in (-180, 40, 140))
        back += ol(f'<rect x="{x - 26}" y="{y - 260}" width="52" height="200" fill="url(#turq)"/>')
        back += ol(f'<ellipse cx="{x}" cy="{y - 260}" rx="110" ry="30" fill="url(#turq)"/>')
        back += f'<ellipse cx="{x}" cy="{y - 262}" rx="90" ry="20" fill="url(#water)"/>'
    # الجدار الأمامي للحوض (يغطّي ما خلفه)
    fr = ol(f'<path d="M{x - 330} {y - 60} V{y + 40} Q {x} {y + 130} {x + 330} {y + 40} V{y - 60} Q {x} {y + 30} {x - 330} {y - 60} Z" fill="url(#turq)"/>')
    fr += ''.join(f'<path d="M{x + dx} {y + 20 + 40 * (1 - (dx / 330) ** 2):.0f} l22 -22 l22 22 l-22 22 Z" fill="#ffd24a" stroke="{INK}" stroke-width="4"/>'
                  for dx in range(-280, 300, 80))
    return back + fr


def apple_tree(front_only=False):
    x, y = POS["pot"]
    s = ""
    if not front_only:
        # جذع وغصون
        s += ol(f'<path d="M{x - 40} {y - 160} Q {x - 30} {y - 400} {x - 10} {y - 560} L{x + 30} {y - 560} Q {x + 30} {y - 400} {x + 40} {y - 160} Z" fill="url(#trunk)"/>')
        # الغصن المنخفض الأفقي الذي تتدلّى منه التفاحات
        s += ol(f'<path d="M{x - 10} {y - 470} Q {x - 120} {y - 520} {x - 250} {y - 520} L{x - 252} {y - 496} Q {x - 120} {y - 490} {x} {y - 440} Z" fill="url(#trunk)"/>')
        s += ol(f'<path d="M{x + 10} {y - 470} Q {x + 120} {y - 520} {x + 250} {y - 520} L{x + 252} {y - 496} Q {x + 120} {y - 490} {x} {y - 440} Z" fill="url(#trunk)"/>')
        for bx in (-250, 250):
            for k, lx in enumerate((0.95, 0.6, 0.3)):
                px, py = x + bx * lx, y - 512 + (1 - lx) * 40
                s += ol(f'<ellipse cx="{px - 26:.0f}" cy="{py - 26:.0f}" rx="34" ry="18" transform="rotate(-30 {px - 26:.0f} {py - 26:.0f})" fill="url(#leafG)"/>'
                        f'<ellipse cx="{px + 26:.0f}" cy="{py - 22:.0f}" rx="34" ry="18" transform="rotate(25 {px + 26:.0f} {py - 22:.0f})" fill="url(#leafG)"/>')
        # تاج الشجرة (فوق الغصن)
        crown = ""
        for dx, dy, r in ((-260, -800, 150), (-120, -900, 190), (60, -930, 200), (230, -820, 170), (0, -760, 170), (-170, -700, 110), (170, -700, 110)):
            crown += f'<circle cx="{x + dx}" cy="{y + dy}" r="{r}"/>'
        s += f'<g filter="url(#ol)"><g fill="url(#leafG)">{crown}</g></g>'
        rnd = random.Random(5)
        for _ in range(40):
            a, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, 300)
            lx, ly = x + rr * math.cos(a) * 1.1, y - 830 + rr * math.sin(a) * .5
            s += f'<path d="M{lx:.0f} {ly:.0f} q 14 -16 30 0 q -14 16 -30 0 Z" fill="#7ad86a" opacity=".8"/>'
        # أزهار صغيرة بيضاء
        for _ in range(14):
            a, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(40, 280)
            fx, fy = x + rr * math.cos(a) * 1.1, y - 840 + rr * math.sin(a) * .5
            s += f'<circle cx="{fx:.0f}" cy="{fy:.0f}" r="10" fill="#fff" stroke="{INK}" stroke-width="3"/><circle cx="{fx:.0f}" cy="{fy:.0f}" r="4" fill="#ffd24a"/>'
        # سيقان التعليق الثلاث (التفاحات تُرسم فوقها في المحرّك)
        for sx, sy in POS["slots"]:
            s += line(f"M{sx} {y - 512 + (60 if sx == x else 0)} V{sy - 70}", 6, "#6b3f1c")
    # الأصيص الفخّاري
    s += ol(f'<path d="M{x - 220} {y - 180} H{x + 220} L{x + 170} {y + 20} Q {x} {y + 50} {x - 170} {y + 20} Z" fill="url(#clay)"/>')
    s += ol(f'<rect x="{x - 240}" y="{y - 200}" width="480" height="50" rx="14" fill="#c96a38"/>')
    s += ''.join(f'<path d="M{x + dx} {y - 100} q 20 -26 40 0 q -20 26 -40 0 Z" fill="#ffd24a" stroke="{INK}" stroke-width="4"/>' for dx in (-150, -70, 10, 90))
    return s


def plants():
    s = ""
    for x, y, k in ((2880, 1200, 1.0), (1000, 1190, .8), (3080, 1260, .9)):
        s += f'<g transform="translate({x} {y}) scale({k})">'
        s += ol('<path d="M-70 0 H70 L52 90 H-52 Z" fill="url(#clay)"/>')
        leaves = ''.join(f'<path d="M0 0 Q {dx * .5} -90 {dx} -150 Q {dx * .3} -80 0 0 Z"/>' for dx in (-90, -40, 0, 50, 95))
        s += f'<g filter="url(#ol)"><g fill="url(#palmG)">{leaves}</g></g></g>'
    # تخت خشبي بحصيرة يسار النافورة
    s += ol('<rect x="900" y="1270" width="300" height="30" fill="url(#woodL)"/>')
    s += ol('<rect x="900" y="1240" width="300" height="34" fill="#e8553f"/>')
    s += ''.join(f'<path d="M{x} 1244 V1270" stroke="#ffd24a" stroke-width="8"/>' for x in range(920, 1200, 40))
    s += ol('<rect x="912" y="1300" width="22" height="60" fill="url(#wood)"/><rect x="1166" y="1300" width="22" height="60" fill="url(#wood)"/>')
    # قدر ماء فخاري (حِبّ) قرب الباب
    s += ol('<ellipse cx="880" cy="1150" rx="60" ry="80" fill="url(#clay)"/>') + ol('<rect x="848" y="1060" width="64" height="20" rx="8" fill="#c96a38"/>')
    return s


def scene(sunset=False):
    return sky(sunset) + back_wall() + door() + floor() + palm() + plants() + fountain() + apple_tree()


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    layers = {
        "bg": scene(False),
        "bg_sunset": scene(True),
        "fountain_front": fountain(),
        "pot_front": apple_tree(front_only=True),
    }
    for name, body in layers.items():
        sp = os.path.join(OUT, name + ".svg")
        open(sp, "w", encoding="utf-8").write(svg(body))
        jobs.append({"svg": sp, "png": os.path.join(OUT, name + ".png"), "w": int(WW * SCALE), "h": int(WH * SCALE)})
    man = os.path.join(OUT, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(CH, "render_svgs.js"), man], check=True)
    for j in jobs:
        os.remove(j["svg"])
    json.dump(POS, open(os.path.join(OUT, "pos.json"), "w"))


if __name__ == "__main__":
    main()
