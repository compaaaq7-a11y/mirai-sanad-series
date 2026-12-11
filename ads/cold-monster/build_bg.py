"""خلفيات أغنية «وحش البرد» (SVG → PNG عبر Chromium). من الأزرق البارد إلى البرتقالي الدافئ.

    python3 build_bg.py      # يكتب bg/*.png
"""
import json
import math
import os
import random
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "bg")
TMP = os.path.join(OUT, "_svg")
os.makedirs(TMP, exist_ok=True)
INK = "#3a2416"
rnd = random.Random(13)

DEFS = """
<linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fb3e6"/><stop offset=".55" stop-color="#c9dcf2"/><stop offset=".8" stop-color="#f7d6c4"/><stop offset="1" stop-color="#fbe3c8"/></linearGradient>
<linearGradient id="day" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8ec5f0"/><stop offset="1" stop-color="#e3f1fb"/></linearGradient>
<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d4f8f"/><stop offset=".5" stop-color="#8a78c2"/><stop offset=".85" stop-color="#f2a88a"/><stop offset="1" stop-color="#ffd3a1"/></linearGradient>
<linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2550"/><stop offset=".7" stop-color="#34407a"/><stop offset="1" stop-color="#55609a"/></linearGradient>
<linearGradient id="aurora" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7cf5d0" stop-opacity="0"/><stop offset=".3" stop-color="#7cf5d0" stop-opacity=".55"/><stop offset=".6" stop-color="#b48cff" stop-opacity=".5"/><stop offset="1" stop-color="#b48cff" stop-opacity="0"/></linearGradient>
<linearGradient id="snow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#d6e8f7"/></linearGradient>
<linearGradient id="snowN" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9c8ec"/><stop offset="1" stop-color="#8797c9"/></linearGradient>
<linearGradient id="mtn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#bcd6ee"/></linearGradient>
<linearGradient id="far" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9c4e4"/><stop offset="1" stop-color="#d7e5f4"/></linearGradient>
<linearGradient id="pine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f7d6d"/><stop offset="1" stop-color="#1f5c50"/></linearGradient>
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6c98f"/><stop offset="1" stop-color="#e9a868"/></linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b8784a"/><stop offset="1" stop-color="#94592f"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd27a" stop-opacity=".9"/><stop offset="1" stop-color="#ff9a3c" stop-opacity="0"/></radialGradient>
<radialGradient id="win" cx=".5" cy=".55" r=".7"><stop offset="0" stop-color="#ffe7a8"/><stop offset="1" stop-color="#f6a54c"/></radialGradient>
<radialGradient id="fire" cx=".5" cy=".8" r=".7"><stop offset="0" stop-color="#fff2a8"/><stop offset=".5" stop-color="#ffb13b"/><stop offset="1" stop-color="#e8551f"/></radialGradient>
<linearGradient id="sofa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e76f51"/><stop offset="1" stop-color="#c4512f"/></linearGradient>
<pattern id="brick" width="80" height="40" patternUnits="userSpaceOnUse"><rect width="80" height="40" fill="#b5654a"/><path d="M0 0 H80 M0 20 H80 M40 0 V20 M0 20 V40" stroke="#8f4a33" stroke-width="3"/></pattern>
<pattern id="wallp" width="90" height="90" patternUnits="userSpaceOnUse"><circle cx="45" cy="45" r="6" fill="#fff" opacity=".22"/><circle cx="0" cy="0" r="6" fill="#fff" opacity=".22"/><circle cx="90" cy="90" r="6" fill="#fff" opacity=".22"/></pattern>
<pattern id="rugp" width="60" height="60" patternUnits="userSpaceOnUse"><rect width="60" height="60" fill="#2a9d8f"/><path d="M0 30 L30 0 L60 30 L30 60 Z" fill="#e9c46a" opacity=".8"/></pattern>
"""


SCALE = 1.0


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * SCALE:.0f}" height="{h * SCALE:.0f}"><defs>{DEFS}</defs>'
            f'<g stroke="{INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def pine(x, y, h, fill="url(#pine)", snowc="#fff"):
    w = h * 0.55
    s = f'<rect x="{x - h * 0.05:.0f}" y="{y - h * 0.12:.0f}" width="{h * 0.1:.0f}" height="{h * 0.14:.0f}" fill="#6b4a30"/>'
    for i, (fy, fw) in enumerate(((0.0, 1.0), (0.28, 0.8), (0.52, 0.6))):
        top = y - h * (0.42 + fy * 0.9)
        base = y - h * (0.1 + fy * 0.8)
        hw = w / 2 * fw
        s += f'<path d="M{x - hw:.0f} {base:.0f} L{x:.0f} {top - h * 0.18:.0f} L{x + hw:.0f} {base:.0f} Z" fill="{fill}"/>'
        s += (f'<path d="M{x - hw * 0.55:.0f} {top + h * 0.02:.0f} L{x:.0f} {top - h * 0.18:.0f} L{x + hw * 0.55:.0f} {top + h * 0.02:.0f} '
              f'Q {x + hw * 0.2:.0f} {top + h * 0.07:.0f} {x:.0f} {top:.0f} Q {x - hw * 0.2:.0f} {top + h * 0.07:.0f} {x - hw * 0.55:.0f} {top + h * 0.02:.0f} Z" fill="{snowc}" stroke-width="4"/>')
    return s


def clouds(n, w, y0, y1, op=".9"):
    s = ""
    for _ in range(n):
        x, y, r = rnd.uniform(0, w), rnd.uniform(y0, y1), rnd.uniform(40, 70)
        s += (f'<g fill="#fff" opacity="{op}" stroke="none"><ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r * 2:.0f}" ry="{r * 0.6:.0f}"/>'
              f'<circle cx="{x - r * 0.6:.0f}" cy="{y - r * 0.3:.0f}" r="{r * 0.6:.0f}"/><circle cx="{x + r * 0.4:.0f}" cy="{y - r * 0.45:.0f}" r="{r * 0.75:.0f}"/></g>')
    return s


def stars(n, w, h):
    return "".join(f'<circle cx="{rnd.uniform(0, w):.0f}" cy="{rnd.uniform(0, h):.0f}" r="{rnd.uniform(1.5, 3.5):.1f}" fill="#fff" opacity="{rnd.uniform(.5, 1):.2f}" stroke="none"/>' for _ in range(n))


def mounds(w, y, n, fill="url(#snow)"):
    s = ""
    for i in range(n):
        x = (i + 0.5) * w / n + rnd.uniform(-60, 60)
        rw = rnd.uniform(120, 200)
        s += f'<path d="M{x - rw:.0f} {y + 40:.0f} Q {x - rw * 0.5:.0f} {y - 50:.0f} {x:.0f} {y - 56:.0f} Q {x + rw * 0.5:.0f} {y - 50:.0f} {x + rw:.0f} {y + 40:.0f} Z" fill="{fill}" stroke-width="5"/>'
    return s


W, H = 1920, 1080
GROUND = 1062
items = {}

# 1) التلال الثلجية: السماء + الجبل الأمامي منفصلان (الوحش يظهر بينهما)
items["hills_sky"] = (W, H, f"""
<rect width="{W}" height="{H}" fill="url(#dawn)" stroke="none"/>
<circle cx="1500" cy="300" r="70" fill="#fff4d6" stroke="none"/><circle cx="1500" cy="300" r="120" fill="#fff4d6" opacity=".35" stroke="none"/>
{clouds(6, W, 80, 300)}
<path d="M0 700 L220 420 L380 560 L560 360 L760 600 L1100 380 L1380 620 L1600 400 L1920 640 V1080 H0 Z" fill="url(#far)" stroke="#8aa9cf" stroke-width="5"/>
<path d="M500 410 L560 360 L620 420 Q 590 410 560 430 Q 530 410 500 410 Z M1040 430 L1100 380 L1160 440 Q 1130 430 1100 450 Q 1070 430 1040 430 Z M1540 450 L1600 400 L1660 460 Q 1630 450 1600 470 Q 1570 450 1540 450 Z" fill="#fff" stroke="none"/>
""")
mt = "M380 1080 Q 520 860 700 700 Q 820 590 960 560 Q 1100 590 1220 700 Q 1400 860 1540 1080 Z"
items["hills_front"] = (W, H, f"""
<path d="{mt}" fill="url(#mtn)" stroke-width="7"/>
<path d="M820 640 Q 900 700 980 640 M1060 660 Q 1120 720 1180 680 M700 760 Q 780 800 840 760" fill="none" stroke="#a7c6e6" stroke-width="6"/>
<path d="M0 900 Q 300 840 600 900 Q 960 960 1320 900 Q 1620 850 1920 900 V1080 H0 Z" fill="url(#snow)" stroke-width="7"/>
{pine(120, 930, 360)}{pine(300, 950, 260)}{pine(1640, 950, 300)}{pine(1820, 930, 380)}
{mounds(W, 1000, 4)}
""")
items["field"] = (W, H, f"""
<rect width="{W}" height="{H}" fill="url(#day)" stroke="none"/>
{clouds(5, W, 80, 260)}
<path d="M0 760 L300 520 L520 680 L760 470 L1000 700 L1280 500 L1560 690 L1920 560 V1080 H0 Z" fill="url(#far)" stroke="#8aa9cf" stroke-width="5"/>
{''.join(pine(x, 830, rnd.uniform(160, 230)) for x in range(60, 1920, 150))}
<path d="M0 860 Q 480 800 960 860 Q 1440 920 1920 850 V1080 H0 Z" fill="url(#snow)" stroke-width="7"/>
{mounds(W, 1010, 3)}
""")
# 2) الغابة الطويلة للمطاردة (عرض مضاعف للتحريك الأفقي)
FW = 3840
items["forest"] = (FW, H, f"""
<rect width="{FW}" height="{H}" fill="url(#day)" stroke="none"/>
{clouds(10, FW, 60, 280)}
<path d="M0 700 {' '.join(f'L{x} {rnd.choice([480, 560, 620, 520])}' for x in range(200, FW, 260))} L{FW} 640 V1080 H0 Z" fill="url(#far)" stroke="#8aa9cf" stroke-width="5"/>
{''.join(pine(x + rnd.uniform(-30, 30), 800, rnd.uniform(200, 280), fill="#4f9a8a") for x in range(40, FW, 140))}
<path d="M0 840 Q 960 790 1920 850 Q 2880 900 3840 830 V1080 H0 Z" fill="url(#snow)" stroke-width="7"/>
{''.join(pine(x + rnd.uniform(-40, 40), 900, rnd.uniform(330, 420)) for x in range(160, FW, 420))}
{mounds(FW, 1000, 9)}
""")
# 3) ساحة سحرية للبس الملابس: شفق ملوّن
items["magic"] = (W, H, f"""
<rect width="{W}" height="{H}" fill="url(#dusk)" stroke="none"/>{stars(90, W, 500)}
<path d="M-100 300 C 300 120 700 420 1100 220 S 1800 160 2050 260 L2050 380 C 1700 300 1400 420 1000 360 S 300 300 -100 420 Z" fill="url(#aurora)" stroke="none"/>
<path d="M0 760 L320 560 L600 700 L900 520 L1200 700 L1500 560 L1920 720 V1080 H0 Z" fill="#9fb2de" stroke="#6f80b8" stroke-width="5"/>
{''.join(pine(x, 840, rnd.uniform(170, 240), fill="#3e6f8a") for x in range(80, 1920, 170))}
<path d="M0 860 Q 960 800 1920 860 V1080 H0 Z" fill="url(#snow)" stroke-width="7"/>
<ellipse cx="960" cy="990" rx="620" ry="70" fill="#fff6d0" opacity=".55" stroke="none"/>
""")


# 4) القرية الملوّنة للرقص الجماعي
def house(x, y, w, h, color, roof="#fff"):
    s = f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{color}"/>'
    s += f'<path d="M{x - 30} {y - h + 6} L{x + w / 2} {y - h - w * 0.45} L{x + w + 30} {y - h + 6} Z" fill="#8a4b3a"/>'
    s += f'<path d="M{x - 34} {y - h + 8} L{x + w / 2} {y - h - w * 0.47} L{x + w + 34} {y - h + 8} Q {x + w + 10} {y - h + 30} {x + w - 20} {y - h + 14} Q {x + w / 2} {y - h + 34} {x + 20} {y - h + 14} Q {x - 10} {y - h + 30} {x - 34} {y - h + 8} Z" fill="{roof}" stroke-width="5"/>'
    for i in range(2):
        wx = x + w * (0.18 + i * 0.46)
        s += f'<rect x="{wx:.0f}" y="{y - h * 0.72:.0f}" width="{w * 0.24:.0f}" height="{h * 0.3:.0f}" rx="8" fill="url(#win)"/>'
        s += f'<path d="M{wx + w * 0.12:.0f} {y - h * 0.72:.0f} V{y - h * 0.42:.0f}" stroke-width="4"/>'
    s += f'<rect x="{x + w * 0.4:.0f}" y="{y - h * 0.32:.0f}" width="{w * 0.2:.0f}" height="{h * 0.32:.0f}" rx="10" fill="#6b3f2a"/>'
    return s


hs = ""
cols = ["#e76f51", "#f4a261", "#2a9d8f", "#e9c46a", "#8e6bb5", "#ef476f", "#3a86ff"]
for i, x in enumerate(range(-40, 1960, 300)):
    hs += house(x, 760, 240, rnd.uniform(230, 300), cols[i % len(cols)])
lights = "".join(f'<circle cx="{x}" cy="{300 + 40 * math.sin(x / 140):.0f}" r="9" fill="{cols[(x // 60) % len(cols)]}" stroke-width="3"/>' for x in range(0, 1920, 60))
items["village"] = (W, H, f"""
<rect width="{W}" height="{H}" fill="url(#dusk)" stroke="none"/>{stars(60, W, 300)}
{hs}
<path d="M0 {300} {' '.join(f'L{x} {300 + 40 * math.sin(x / 140):.0f}' for x in range(0, 1921, 20))}" fill="none" stroke="#3a2416" stroke-width="3"/>{lights}
<path d="M0 780 Q 960 740 1920 780 V1080 H0 Z" fill="url(#snow)" stroke-width="7"/>
<ellipse cx="960" cy="960" rx="760" ry="90" fill="#fff" opacity=".5" stroke="none"/>
""")

# 5) البيت من الخارج ليلاً بنافذة دافئة كبيرة
items["house_ext"] = (W, H, f"""
<rect width="{W}" height="{H}" fill="url(#night)" stroke="none"/>{stars(140, W, 600)}
<circle cx="1640" cy="180" r="60" fill="#fdf3c7" stroke="none"/><circle cx="1666" cy="166" r="52" fill="#1f2a58" stroke="none"/>
{''.join(pine(x, 820, rnd.uniform(200, 260), fill="#24465e", snowc="#c9d6f2") for x in (80, 230, 1700, 1850))}
<rect x="420" y="250" width="1080" height="640" fill="#c98b5a"/>
<path d="M420 250 V890 M1500 250 V890" stroke-width="8"/>
{''.join(f'<path d="M420 {y} H1500" stroke="#a46d43" stroke-width="4"/>' for y in range(300, 890, 50))}
<path d="M360 262 L960 40 L1560 262 Z" fill="#7a3b2e" stroke-width="8"/>
<path d="M350 266 L960 30 L1570 266 Q 1500 300 1420 276 Q 1300 312 1180 280 Q 1060 316 960 284 Q 840 316 740 280 Q 620 312 500 276 Q 420 300 350 266 Z" fill="#eef4ff" stroke-width="6"/>
<rect x="1240" y="70" width="90" height="150" fill="url(#brick)"/><path d="M1230 70 H1340" stroke-width="8"/>
<rect x="640" y="380" width="640" height="380" rx="14" fill="url(#win)" stroke-width="10"/>
<path d="M960 380 V760 M640 570 H1280" stroke="#7a4b2a" stroke-width="12"/>
<rect x="620" y="760" width="680" height="30" rx="8" fill="#eef4ff" stroke-width="6"/>
<ellipse cx="960" cy="570" rx="520" ry="320" fill="url(#glow)" opacity=".45" stroke="none"/>
<path d="M0 880 Q 960 840 1920 880 V1080 H0 Z" fill="url(#snowN)" stroke-width="7"/>
<path d="M640 900 Q 960 960 1280 900" fill="none" stroke="#ffd27a" stroke-width="40" opacity=".35"/>
""")

# 6) غرفة المعيشة الدافئة: «خارج» يُرى عبر النافذة، ثم الجدار بنافذة مفرّغة، ثم المدفأة خلف حاجز أمان
items["room_out"] = (W, H, f"""
<rect width="{W}" height="{H}" fill="url(#night)" stroke="none"/>{stars(80, W, 500)}
{''.join(pine(x, 760, rnd.uniform(180, 240), fill="#24465e", snowc="#c9d6f2") for x in range(900, 1900, 160))}
<path d="M0 740 Q 960 700 1920 740 V1080 H0 Z" fill="url(#snowN)" stroke-width="6"/>
""")
WX0, WY0, WX1, WY1 = 1160, 170, 1640, 640      # فتحة النافذة
items["room"] = (W, H, f"""
<path d="M0 0 H{W} V{H} H0 Z M{WX0} {WY0} V{WY1} H{WX1} V{WY0} Z" fill="url(#wall)" fill-rule="evenodd" stroke="none"/>
<path d="M0 0 H{W} V{H} H0 Z M{WX0} {WY0} V{WY1} H{WX1} V{WY0} Z" fill="url(#wallp)" fill-rule="evenodd" stroke="none"/>
<rect x="{WX0}" y="{WY0}" width="{WX1 - WX0}" height="{WY1 - WY0}" fill="none" stroke="#7a4b2a" stroke-width="22"/>
<path d="M{(WX0 + WX1) // 2} {WY0} V{WY1} M{WX0} {(WY0 + WY1) // 2} H{WX1}" stroke="#7a4b2a" stroke-width="12"/>
<rect x="{WX0 - 30}" y="{WY1}" width="{WX1 - WX0 + 60}" height="28" rx="8" fill="#a8693c"/>
<path d="M{WX0 - 60} {WY0 - 40} Q {WX0 - 20} {(WY0 + WY1) // 2} {WX0 - 50} {WY1 + 60} L{WX0 - 110} {WY1 + 60} L{WX0 - 110} {WY0 - 40} Z" fill="#e63946"/>
<path d="M{WX1 + 60} {WY0 - 40} Q {WX1 + 20} {(WY0 + WY1) // 2} {WX1 + 50} {WY1 + 60} L{WX1 + 110} {WY1 + 60} L{WX1 + 110} {WY0 - 40} Z" fill="#e63946"/>
<rect x="{WX0 - 130}" y="{WY0 - 56}" width="{WX1 - WX0 + 260}" height="18" rx="9" fill="#7a4b2a"/>
<rect x="0" y="820" width="{W}" height="260" fill="url(#floor)" stroke="none"/><path d="M0 820 H{W}" stroke-width="8"/>
{''.join(f'<path d="M{x} 820 L{x - 120} 1080" stroke="#7d4a26" stroke-width="4"/>' for x in range(120, 2100, 200))}
<rect x="0" y="790" width="{W}" height="34" fill="#f1e3cc"/>
<!-- المدفأة خلف حاجز الأمان -->
<rect x="170" y="380" width="520" height="440" fill="url(#brick)" stroke-width="8"/>
<rect x="140" y="350" width="580" height="44" rx="10" fill="#7a4b2a"/>
<path d="M270 820 V560 Q 430 450 590 560 V820 Z" fill="#2b1a12"/>
<g id="flames"><path d="M330 800 Q 320 700 380 640 Q 380 700 420 720 Q 430 620 470 590 Q 470 680 520 700 Q 540 650 560 640 Q 580 740 540 800 Z" fill="url(#fire)" stroke="#c4401a" stroke-width="4"/></g>
<rect x="320" y="790" width="220" height="24" rx="10" fill="#6b3f2a"/>
<ellipse cx="430" cy="680" rx="300" ry="240" fill="url(#glow)" opacity=".6" stroke="none"/>
<!-- إطارات وأغراض -->
<rect x="210" y="170" width="160" height="130" rx="8" fill="#fff3d6" stroke-width="7"/><path d="M230 280 L280 220 L320 260 L350 230 L350 280 Z" fill="#2a9d8f" stroke-width="4"/><circle cx="320" cy="205" r="14" fill="#e9c46a" stroke-width="4"/>
<rect x="470" y="190" width="130" height="110" rx="8" fill="#fff3d6" stroke-width="7"/><path d="M500 280 Q 535 220 570 280 Z" fill="#e76f51" stroke-width="4"/>
<rect x="800" y="180" width="200" height="12" rx="6" fill="#7a4b2a"/>
<g transform="translate(1780 360)"><rect x="-10" y="0" width="20" height="440" fill="#7a4b2a"/><path d="M-80 0 L80 0 L50 -110 L-50 -110 Z" fill="#ffd27a"/><ellipse cx="0" cy="60" rx="200" ry="150" fill="url(#glow)" opacity=".5" stroke="none"/><ellipse cx="0" cy="440" rx="70" ry="16" fill="#7a4b2a"/></g>
<ellipse cx="1060" cy="980" rx="560" ry="80" fill="url(#rugp)" stroke-width="7"/>
""")
items["gate"] = (W, H, f"""
<!-- حاجز الأمان المعدني -->
<rect x="130" y="620" width="600" height="230" rx="18" fill="none" stroke="#3a2416" stroke-width="14"/>
<rect x="130" y="620" width="600" height="230" rx="18" fill="none" stroke="#d9d9d9" stroke-width="7"/>
{''.join(f'<path d="M{x} 626 V846" stroke="#3a2416" stroke-width="9"/><path d="M{x} 626 V846" stroke="#d9d9d9" stroke-width="4"/>' for x in range(170, 730, 40))}
""")
# الأريكة (طبقة أمامية خلف العائلة مباشرة)
items["sofa"] = (W, H, """
<path d="M780 600 Q 780 520 860 520 L1420 520 Q 1500 520 1500 600 L1500 720 L780 720 Z" fill="url(#sofa)" stroke-width="8"/>
<rect x="740" y="660" width="800" height="150" rx="40" fill="url(#sofa)" stroke-width="8"/>
<rect x="700" y="620" width="110" height="200" rx="44" fill="#c4512f" stroke-width="8"/><rect x="1470" y="620" width="110" height="200" rx="44" fill="#c4512f" stroke-width="8"/>
<rect x="860" y="580" width="150" height="110" rx="30" fill="#e9c46a" stroke-width="6"/><rect x="1280" y="580" width="150" height="110" rx="30" fill="#2a9d8f" stroke-width="6"/>
<path d="M760 810 V850 M1520 810 V850" stroke-width="14"/>
""")


# ------------------------------------------------------------------ ملصقات المؤثرات
SPR = {}
SPR["mug"] = (130, 150, """
<path d="M22 50 H98 L92 140 Q 60 148 28 140 Z" fill="#e63946"/><path d="M98 66 Q 126 70 122 96 Q 118 118 94 116" fill="none" stroke-width="10"/><path d="M98 66 Q 126 70 122 96 Q 118 118 94 116" fill="none" stroke="#e63946" stroke-width="4"/>
<ellipse cx="60" cy="52" rx="38" ry="10" fill="#7a4b2a"/><circle cx="48" cy="50" r="6" fill="#fff" stroke-width="3"/><circle cx="66" cy="52" r="5" fill="#fff" stroke-width="3"/>
<path d="M44 96 c 6 -10 18 -10 16 4 c -2 10 -16 16 -16 16 c 0 0 -14 -6 -16 -16 c -2 -14 10 -14 16 -4" fill="#fff" stroke="none" transform="translate(16 0)"/>
<path d="M44 36 q -10 -14 0 -26 M64 34 q -10 -14 0 -26 M84 36 q -10 -14 0 -26" fill="none" stroke="#fff" stroke-width="5" opacity=".8"/>
""")
SPR["puff"] = (220, 220, """<circle cx="110" cy="110" r="100" fill="url(#puffg)" stroke="none"/>""")
SPR["glow"] = (400, 400, """<circle cx="200" cy="200" r="200" fill="url(#goldg)" stroke="none"/>""")
SPR["star"] = (90, 90, """<path d="M45 4 L56 34 L88 36 L62 56 L72 86 L45 68 L18 86 L28 56 L2 36 L34 34 Z" fill="#ffd166" stroke-width="4"/><circle cx="40" cy="38" r="6" fill="#fff" stroke="none"/>""")
SPR["spark"] = (60, 60, """<path d="M30 0 Q 34 26 60 30 Q 34 34 30 60 Q 26 34 0 30 Q 26 26 30 0 Z" fill="#fffbe0" stroke="none"/>""")
SPR["heart"] = (90, 84, """<path d="M45 80 C 10 56 2 36 8 22 C 16 4 38 4 45 22 C 52 4 74 4 82 22 C 88 36 80 56 45 80 Z" fill="#ef476f" stroke-width="5"/><ellipse cx="26" cy="24" rx="8" ry="5" fill="#fff" opacity=".7" stroke="none"/>""")
SPR["flake"] = (40, 40, """<g stroke="#fff" stroke-width="4"><path d="M20 2 V38 M4 11 L36 29 M4 29 L36 11"/></g>""")
for i in range(3):
    pts = [(330, 800), (320 + i * 6, 700 - i * 10), (380, 640 - i * 14), (380 + i * 4, 700), (420, 720), (430 - i * 6, 620 + i * 12), (470 + i * 5, 590 - i * 10), (470, 680), (520, 700), (540 - i * 8, 650 + i * 6), (560, 640 - i * 8), (580, 740), (540, 800)]
    d = "M" + " Q ".join(f"{pts[j][0]} {pts[j][1]} {pts[j + 1][0]} {pts[j + 1][1]}" for j in range(0, len(pts) - 1, 2)) + " Z"
    SPR[f"flame{i}"] = (W, H, f'<path d="{d}" fill="url(#fire)" stroke="#c4401a" stroke-width="4"/><path d="M400 790 Q 410 720 440 700 Q 450 750 470 760 Q 480 720 500 712 Q 510 770 490 792 Z" fill="#fff2a8" stroke="none" opacity=".9"/>')
DEFS += """<radialGradient id="puffg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffffff" stop-opacity=".95"/><stop offset=".6" stop-color="#e6f4ff" stop-opacity=".6"/><stop offset="1" stop-color="#e6f4ff" stop-opacity="0"/></radialGradient>
<radialGradient id="goldg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff6c8" stop-opacity=".95"/><stop offset=".5" stop-color="#ffd166" stop-opacity=".45"/><stop offset="1" stop-color="#ffd166" stop-opacity="0"/></radialGradient>"""
items.update({"spr_" + k: v for k, v in SPR.items()})

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:                       # python3 build_bg.py 1.8  → bg_18/ (للنسخة العمودية فائقة الدقة)
        SCALE = float(sys.argv[1])
        OUT = os.path.join(HERE, "bg_" + sys.argv[1].replace(".", ""))
        TMP = os.path.join(OUT, "_svg")
        os.makedirs(TMP, exist_ok=True)
    jobs = []
    for name, (w, h, body) in items.items():
        p = os.path.join(TMP, name + ".svg")
        open(p, "w", encoding="utf-8").write(svg(w, h, body))
        jobs.append({"svg": p, "png": os.path.join(OUT, name + ".png"), "w": round(w * SCALE), "h": round(h * SCALE)})
    man = os.path.join(TMP, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(HERE, "chars", "render_svgs.js"), man], check=True)
    json.dump({"window": [WX0, WY0, WX1, WY1], "ground": GROUND}, open(os.path.join(OUT, "meta.json"), "w"))
