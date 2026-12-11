"""خلفيات وأدوات «الحذاء قبل الحديقة» (SVG ← PNG عبر Chromium). حديقة صيفية بسيطة، جديدة لهذا العمل وحده.

    python3 build_bg.py      # يكتب bg/*.png
"""
import json
import os
import random
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "bg")
TMP = os.path.join(OUT, "_svg")
os.makedirs(TMP, exist_ok=True)
INK = "#3a2416"
W, H, GROUND = 1920, 1080, 1000
rnd = random.Random(29)

DEFS = """
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fd3f4"/><stop offset="1" stop-color="#e6f7fd"/></linearGradient>
<linearGradient id="grass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9bd46a"/><stop offset="1" stop-color="#6fb548"/></linearGradient>
<linearGradient id="grassF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9e28c"/><stop offset="1" stop-color="#93cc66"/></linearGradient>
<linearGradient id="wallG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff1d6"/><stop offset="1" stop-color="#f3dcb2"/></linearGradient>
<linearGradient id="doorG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e98a5b"/><stop offset="1" stop-color="#c8653a"/></linearGradient>
<linearGradient id="pathG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1d9b0"/><stop offset="1" stop-color="#ddbd8a"/></linearGradient>
<linearGradient id="woodG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c98b55"/><stop offset="1" stop-color="#a86b3a"/></linearGradient>
<linearGradient id="hedge" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fae5a"/><stop offset="1" stop-color="#3f8a45"/></linearGradient>
<radialGradient id="ballG" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ffc06b"/><stop offset="1" stop-color="#f07b12"/></radialGradient>
<linearGradient id="shoeB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d8bff"/><stop offset="1" stop-color="#1f5fd1"/></linearGradient>
"""


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{DEFS}</defs>'
            f'<g stroke="{INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def clouds(n, y0, y1):
    s = ""
    for _ in range(n):
        x, y, k = rnd.randint(80, W - 80), rnd.randint(y0, y1), rnd.uniform(.7, 1.2)
        s += (f'<g transform="translate({x} {y}) scale({k:.2f})" fill="#fff" stroke="none" opacity=".92">'
              '<ellipse cx="0" cy="0" rx="90" ry="34"/><ellipse cx="-50" cy="-14" rx="46" ry="34"/><ellipse cx="34" cy="-24" rx="54" ry="42"/></g>')
    return s


def flowers(n, x0, x1, y0, y1, cols=("#ff6f91", "#ffd23f", "#ffffff", "#b388eb")):
    s = ""
    for _ in range(n):
        x, y, c = rnd.randint(x0, x1), rnd.randint(y0, y1), rnd.choice(cols)
        s += (f'<path d="M{x} {y} V{y + 26}" stroke="#4f8f3a" stroke-width="4"/>'
              + "".join(f'<circle cx="{x + dx}" cy="{y + dy}" r="7" fill="{c}" stroke-width="3"/>' for dx, dy in ((0, -9), (9, 0), (0, 9), (-9, 0)))
              + f'<circle cx="{x}" cy="{y}" r="6" fill="#ffb627" stroke-width="3"/>')
    return s


def blades(n, x0, x1, y0, y1):
    return "".join(f'<path d="M{x} {y} q 4 -18 10 -24 M{x + 6} {y} q 2 -14 -6 -22" fill="none" stroke="#4f9a3a" stroke-width="4"/>'
                   for x, y in ((rnd.randint(x0, x1), rnd.randint(y0, y1)) for _ in range(n)))


def hedge(x, y, w, h):
    bumps = "".join(f'<circle cx="{x + i * 60 + 30}" cy="{y}" r="44" fill="url(#hedge)"/>' for i in range(int(w // 60)))
    return bumps + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#hedge)" stroke="none"/>'


def tree(x, y, k=1.0):
    return (f'<g transform="translate({x} {y}) scale({k})"><path d="M-22 0 L-16 -230 Q 0 -250 16 -230 L22 0 Z" fill="#9a6a3c"/>'
            '<circle cx="0" cy="-300" r="120" fill="#6dbb5c"/><circle cx="-90" cy="-250" r="80" fill="#5fae52"/><circle cx="92" cy="-250" r="84" fill="#5fae52"/>'
            '<circle cx="-40" cy="-330" r="20" fill="#ff7b6b"/><circle cx="50" cy="-280" r="18" fill="#ff7b6b"/><circle cx="-80" cy="-240" r="16" fill="#ff7b6b"/></g>')


items = {}

# ------------------------------------------------ 1) باب الحديقة (اللقطة الأولى والأخيرة): جدار البيت يساراً وباب برتقالي وعتبة، ثم الممر إلى اليمين
gate = (f'<rect width="{W}" height="{H}" fill="url(#sky)" stroke="none"/>' + clouds(5, 90, 260)
        + tree(1640, 760, 1.0) + hedge(560, 700, 1360, 120)
        + f'<path d="M0 760 H{W} V{H} H0 Z" fill="url(#grass)"/>'
        + '<rect x="-10" y="120" width="560" height="660" fill="url(#wallG)"/>'
        + '<path d="M-20 130 L280 40 L580 130 Z" fill="#d9734a"/>'
        + '<rect x="170" y="330" width="230" height="440" rx="18" fill="url(#doorG)"/>'
        + '<rect x="200" y="370" width="170" height="160" rx="10" fill="none" stroke="#a84f2a" stroke-width="6"/>'
        + '<rect x="200" y="570" width="170" height="160" rx="10" fill="none" stroke="#a84f2a" stroke-width="6"/>'
        + '<circle cx="372" cy="560" r="12" fill="#ffd23f"/>'
        + '<rect x="40" y="220" width="100" height="110" rx="8" fill="#bfe6f7"/><path d="M90 220 V330 M40 275 H140" stroke-width="5"/>'
        + '<path d="M130 770 H440 L470 812 H100 Z" fill="#c9a47a"/>'
        + '<path d="M440 812 C 760 790 1100 860 1920 850 L1920 960 C 1100 980 760 900 470 812 Z" fill="url(#pathG)"/>'
        + flowers(14, 600, 1900, 800, 830) + flowers(10, 40, 1900, 1000, 1060) + blades(40, 0, 1920, 880, 1070))
items["gate"] = (W, H, gate)

# ------------------------------------------------ 2) الممر (الوخزة): ممر يعبر الكادر وعشب على جانبيه، وشجرة بعيدة
path = (f'<rect width="{W}" height="{H}" fill="url(#sky)" stroke="none"/>' + clouds(4, 80, 240)
        + tree(260, 740, 0.9) + hedge(0, 690, 1920, 110)
        + f'<path d="M0 740 H{W} V{H} H0 Z" fill="url(#grass)"/>'
        + '<path d="M0 860 C 500 830 1300 900 1920 870 L1920 990 C 1300 1010 500 960 0 980 Z" fill="url(#pathG)"/>'
        + '<g fill="#e7cc9f" stroke="none" opacity=".8"><ellipse cx="420" cy="915" rx="30" ry="9"/><ellipse cx="980" cy="935" rx="26" ry="8"/><ellipse cx="1500" cy="925" rx="32" ry="9"/></g>'
        + flowers(12, 40, 1880, 780, 820) + blades(46, 0, 1920, 1010, 1070) + flowers(6, 60, 1860, 1020, 1060))
items["path"] = (W, H, path)

# ------------------------------------------------ 3) مقعد الحديقة (رعاية الأم): مقعد خشبي في الوسط وشجيرة ورد خلفه
bench_back = (f'<rect width="{W}" height="{H}" fill="url(#sky)" stroke="none"/>' + clouds(3, 90, 220)
              + tree(1650, 720, 1.05) + hedge(0, 660, 1920, 120)
              + '<g>' + "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="#ff6f91" stroke-width="3"/>' for x, y in ((140, 640), (300, 610), (520, 650), (1180, 630), (1380, 600), (1500, 650))) + '</g>'
              + f'<path d="M0 720 H{W} V{H} H0 Z" fill="url(#grassF)"/>'
              + flowers(10, 40, 1880, 760, 800) + blades(40, 0, 1920, 960, 1070))
# المقعد: ظهر وأرجل خلف الشخصيات؛ المقعد نفسه طبقة مستقلة ليجلس سند عليه
bench_back += ('<rect x="560" y="560" width="800" height="40" rx="12" fill="url(#woodG)"/><rect x="560" y="620" width="800" height="40" rx="12" fill="url(#woodG)"/>'
               '<rect x="600" y="560" width="26" height="180" fill="#8a5a30"/><rect x="1294" y="560" width="26" height="180" fill="#8a5a30"/>'
               '<rect x="600" y="760" width="26" height="200" fill="#8a5a30"/><rect x="1294" y="760" width="26" height="200" fill="#8a5a30"/>')
items["bench"] = (W, H, bench_back)
# سطح المقعد خلف سند، وحافته الأمامية الرفيعة أمامه (تغطي الفخذين، والساقان تتدلّيان تحتها)
bench_back += '<path d="M548 712 H1372 L1384 740 H536 Z" fill="#d9a06a"/>'
items["bench"] = (W, H, bench_back)
items["bench_seat"] = (W, H, '<rect x="532" y="736" width="856" height="28" rx="10" fill="url(#woodG)"/><path d="M552 750 H1368" stroke="#8a5a30" stroke-width="3" opacity=".5"/>')

# ------------------------------------------------ الأدوات (مميّزة عن الخلفية بحدّ سميك وألوان مشبعة)
SPR = {
    "ball": (130, 130, '<circle cx="65" cy="65" r="56" fill="url(#ballG)" stroke-width="7"/><path d="M14 58 Q 65 86 116 58 M65 10 Q 44 65 65 120" fill="none" stroke="#fff" stroke-width="6" opacity=".85"/>'),
    "shoe": (120, 80, '<path d="M8 50 Q 6 16 40 12 L60 12 Q 106 18 112 46 Q 114 66 98 70 L22 70 Q 6 68 8 50 Z" fill="url(#shoeB)"/><path d="M10 60 H110" stroke="#fff" stroke-width="7"/><path d="M38 24 L62 38 M38 38 L62 24" stroke="#fff" stroke-width="4"/>'),
    "twig": (220, 90, '<path d="M10 70 Q 80 60 140 66 Q 180 70 210 60" fill="none" stroke="#7a4a24" stroke-width="12"/><path d="M90 64 L104 30 L114 63 Z M150 67 L170 40 L174 66 Z" fill="#5d3a1c" stroke-width="4"/><path d="M60 66 q 6 -24 26 -30" fill="none" stroke="#5f9a3a" stroke-width="6"/><ellipse cx="88" cy="34" rx="16" ry="8" fill="#7cc35a" stroke-width="3" transform="rotate(-30 88 34)"/>'),
    "tear": (40, 56, '<path d="M20 4 Q 36 30 34 38 Q 32 52 20 52 Q 8 52 6 38 Q 4 30 20 4 Z" fill="#8fd3ff" stroke="#3a7bbf" stroke-width="4"/><ellipse cx="15" cy="34" rx="4" ry="7" fill="#fff" stroke="none" opacity=".8"/>'),
    "shadow": (200, 40, '<ellipse cx="100" cy="20" rx="96" ry="16" fill="#2f5a2a" stroke="none" opacity=".28"/>'),
}
items.update({"spr_" + k: v for k, v in SPR.items()})

if __name__ == "__main__":
    jobs = []
    for name, (w, h, body) in items.items():
        p = os.path.join(TMP, name + ".svg")
        open(p, "w", encoding="utf-8").write(svg(w, h, body))
        jobs.append({"svg": p, "png": os.path.join(OUT, name + ".png"), "w": w, "h": h})
    man = os.path.join(TMP, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(HERE, "chars", "render_svgs.js"), man], check=True)
