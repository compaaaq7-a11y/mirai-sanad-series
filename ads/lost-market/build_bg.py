"""خلفيات «سند يضيع في السوق» (SVG ← PNG عبر Chromium): سوق شعبي عصراً — جديدة لهذا العمل وحده.

    wide   — شارع السوق عريضاً: بسطة فاكهة، بسطة دوّارات الهواء في الوسط، بسطة توابل، فوانيس معلّقة
    stall  — بسطة الدوّارات أقرب (حامل الدوّارات يساراً والشارع يميناً)
    street — زقاق السوق يمتدّ بعيداً نحو نقطة واحدة (للمشهد الأخير: الابتعاد من الخلف)
    spr_*  — دوّارات بألوان مختلفة، ظلّ القدمين، ظلّ مارّ

    python3 build_bg.py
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
JS = os.path.join(HERE, "..", "characters", "2d", "render_svgs.js")
INK = "#3a2416"
W, H = 1920, 1080
rnd = random.Random(61)

DEFS = """
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd9a0"/><stop offset="1" stop-color="#fff3dc"/></linearGradient>
<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1cf9a"/><stop offset="1" stop-color="#ddb175"/></linearGradient>
<linearGradient id="wallD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9ad72"/><stop offset="1" stop-color="#c49359"/></linearGradient>
<linearGradient id="arch" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a4a2c"/><stop offset="1" stop-color="#5a3420"/></linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6cfa6"/><stop offset="1" stop-color="#d2b585"/></linearGradient>
<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9824f"/><stop offset="1" stop-color="#93602f"/></linearGradient>
<linearGradient id="cloth" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d8f86"/><stop offset="1" stop-color="#2c6f68"/></linearGradient>
<linearGradient id="sack" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9d4ae"/><stop offset="1" stop-color="#cfb486"/></linearGradient>
<radialGradient id="orange" cx=".35" cy=".3" r=".7"><stop offset="0" stop-color="#ffc35a"/><stop offset="1" stop-color="#f08a1c"/></radialGradient>
<radialGradient id="apple" cx=".35" cy=".3" r=".7"><stop offset="0" stop-color="#ff7a6a"/><stop offset="1" stop-color="#d23a33"/></radialGradient>
<radialGradient id="lime" cx=".35" cy=".3" r=".7"><stop offset="0" stop-color="#c8ee6a"/><stop offset="1" stop-color="#7cb82f"/></radialGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff2b0" stop-opacity=".9"/><stop offset="1" stop-color="#fff2b0" stop-opacity="0"/></radialGradient>
"""
AWN = [("#e0533f", "#fff4e4"), ("#3f8fd0", "#fff4e4"), ("#5aa95a", "#ffe08a"), ("#9a64c4", "#fff4e4"), ("#f0a030", "#fff4e4")]
PW_COLS = [("#ff5a5a", "#ffd23f", "#3fa9f5", "#6fd16f"), ("#ff8ac2", "#8ad8ff", "#ffe066", "#b18cff"),
           ("#ffa53f", "#4fd1c5", "#ff6f91", "#ffd23f"), ("#7ee081", "#ff7a59", "#5ab0ff", "#ffde59")]


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{DEFS}</defs>'
            f'<g stroke="{INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


# ------------------------------------------------------------------ قطع
def awning(x, y, w, h, cols, n=None):
    n = n or max(4, int(w / 70))
    sw = w / n
    s = ""
    for i in range(n):
        c = cols[i % 2]
        x0 = x + i * sw
        s += f'<path d="M{x0:.1f} {y} H{x0 + sw:.1f} L{x0 + sw:.1f} {y + h} Q {x0 + sw / 2:.1f} {y + h + 26} {x0:.1f} {y + h} Z" fill="{c}" stroke-width="5"/>'
    s += f'<path d="M{x - 6} {y} H{x + w + 6}" stroke-width="10"/>'
    return s


def lanterns(x0, x1, y, sag, n, scale=1.0):
    s = f'<path d="M{x0} {y} Q {(x0 + x1) / 2} {y + sag * 2} {x1} {y}" fill="none" stroke-width="4"/>'
    for i in range(1, n):
        u = i / n
        lx = x0 + (x1 - x0) * u
        ly = y + 4 * sag * u * (1 - u)
        c = ["#ffcf3f", "#ff7a59", "#5ab0ff", "#7ee081", "#ff8ac2"][i % 5]
        k = scale
        s += (f'<circle cx="{lx:.1f}" cy="{ly + 30 * k:.1f}" r="{40 * k:.1f}" fill="url(#glow)" stroke="none"/>'
              f'<path d="M{lx:.1f} {ly:.1f} V{ly + 10 * k:.1f}" stroke-width="3"/>'
              f'<ellipse cx="{lx:.1f}" cy="{ly + 30 * k:.1f}" rx="{14 * k:.1f}" ry="{20 * k:.1f}" fill="{c}" stroke-width="{4 * k:.1f}"/>'
              f'<path d="M{lx - 8 * k:.1f} {ly + 12 * k:.1f} H{lx + 8 * k:.1f} M{lx - 8 * k:.1f} {ly + 48 * k:.1f} H{lx + 8 * k:.1f}" stroke-width="{4 * k:.1f}"/>')
    return s


def fruit_pile(x, y, w, grad, r=15, rows=3):
    s = ""
    for row in range(rows):
        n = int((w - row * r) / (2 * r))
        for i in range(n):
            cx = x + r + row * r + i * 2 * r + rnd.uniform(-2, 2)
            cy = y - r - row * r * 1.6
            s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="url(#{grad})" stroke-width="3.5"/>'
    return s


def crate(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#wood)" stroke-width="5"/>'
            f'<path d="M{x} {y + h / 2} H{x + w}" stroke-width="3" opacity=".6"/>')


def sack(x, y, w, h, spice):
    return (f'<path d="M{x} {y} Q {x - 8} {y + h * .6} {x + 6} {y + h} H{x + w - 6} Q {x + w + 8} {y + h * .6} {x + w} {y} Z" fill="url(#sack)" stroke-width="5"/>'
            f'<path d="M{x + 4} {y + 2} Q {x + w / 2} {y - h * .45} {x + w - 4} {y + 2} Z" fill="{spice}" stroke-width="4"/>')


def table(x, y, w, h, cloth=True):
    s = f'<rect x="{x + 14}" y="{y}" width="14" height="{h}" fill="url(#wood)"/><rect x="{x + w - 28}" y="{y}" width="14" height="{h}" fill="url(#wood)"/>'
    if cloth:
        s += f'<path d="M{x} {y - 6} H{x + w} L{x + w + 6} {y + h * .55} Q {x + w / 2} {y + h * .62} {x - 6} {y + h * .55} Z" fill="url(#cloth)" stroke-width="5"/>'
        s += f'<path d="M{x + 10} {y + h * .45} H{x + w - 10}" stroke="#f2d27a" stroke-width="6" stroke-dasharray="10 10"/>'
    else:
        s += f'<rect x="{x}" y="{y - 14}" width="{w}" height="20" fill="url(#wood)" stroke-width="5"/>'
    return s


def pinwheel(cx, cy, r, cols):
    s = ""
    for i in range(4):
        a = math.radians(90 * i)
        b = math.radians(90 * i + 90)
        p1 = (cx + r * math.cos(a), cy + r * math.sin(a))
        p2 = (cx + r * 0.95 * math.cos(b - 0.35), cy + r * 0.95 * math.sin(b - 0.35))
        s += (f'<path d="M{cx:.1f} {cy:.1f} L{p1[0]:.1f} {p1[1]:.1f} Q {cx + r * 1.15 * math.cos(a + 0.75):.1f} {cy + r * 1.15 * math.sin(a + 0.75):.1f} '
              f'{p2[0]:.1f} {p2[1]:.1f} Z" fill="{cols[i]}" stroke-width="{max(2.5, r / 14):.1f}"/>')
    s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * .14:.1f}" fill="#fff" stroke-width="{max(2.5, r / 16):.1f}"/>'
    return s


def floor(y0, tiles=True):
    s = f'<rect x="0" y="{y0}" width="{W}" height="{H - y0}" fill="url(#floor)" stroke="none"/>'
    if tiles:
        for k, yy in enumerate((y0 + 40, y0 + 95, y0 + 165)):
            s += f'<path d="M0 {yy} H{W}" stroke="#c09a68" stroke-width="3" opacity=".5"/>'
        for x in range(-400, W + 400, 140):
            s += f'<path d="M{W / 2 + (x - W / 2) * 0.55:.1f} {y0} L{x:.1f} {H}" stroke="#c09a68" stroke-width="3" opacity=".35"/>'
    return s


def shopfront(x, y, w, h, awn_cols):
    """واجهة دكّان بقوس وباب داكن ومظلّة مخطّطة."""
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#wall)" stroke-width="5"/>'
    aw = w * 0.7
    ax = x + (w - aw) / 2
    s += f'<path d="M{ax} {y + h} V{y + h * .42} Q {ax + aw / 2} {y + h * .08} {ax + aw} {y + h * .42} V{y + h} Z" fill="url(#arch)" stroke-width="5"/>'
    s += awning(x - 10, y + h * .3, w + 20, 46, awn_cols)
    return s


# ------------------------------------------------------------------ الخلفيات
def bg_wide():
    s = f'<rect width="{W}" height="{H}" fill="url(#sky)" stroke="none"/>'
    # دكاكين الخلف
    x = -40
    i = 0
    while x < W + 40:
        w = rnd.choice([300, 340, 380])
        s += shopfront(x, 210, w, 560, AWN[i % len(AWN)])
        x += w
        i += 1
    s += f'<rect x="0" y="150" width="{W}" height="62" fill="url(#wallD)" stroke-width="5"/>'
    s += lanterns(-20, W * .52, 120, 60, 9) + lanterns(W * .48, W + 20, 128, 54, 9)
    s += floor(770)
    fg = ''
    # بسطة فاكهة (يسار)
    fg += table(140, 700, 420, 120, cloth=False)
    fg += crate(150, 620, 130, 80) + crate(290, 620, 130, 80) + crate(430, 620, 120, 80)
    fg += fruit_pile(150, 622, 130, "orange") + fruit_pile(290, 622, 130, "apple") + fruit_pile(430, 622, 120, "lime", r=13)
    # بسطة الدوّارات (الوسط): طاولة وحامل خشبي بثقوب تُغرس فيه العصيّ — الرؤوس الدوّارة تُرسم فوق الخلفية
    pins = []
    fg += table(780, 720, 400, 110)
    fg += f'<rect x="830" y="640" width="300" height="80" rx="8" fill="url(#wood)" stroke-width="5"/>'
    for k in range(7):
        px = 850 + k * 43
        top = 430 + (k % 2) * 60
        fg += f'<path d="M{px} 650 L{px + (k - 3) * 14} {top}" stroke="#7a5233" stroke-width="7"/>'
        pins.append([px + (k - 3) * 14, top, 46 if k % 2 == 0 else 40, k % 4])
    s += awning(760, 300, 440, 58, ("#ff8ac2", "#fff4e4"))
    s += f'<path d="M772 300 V700 M1188 300 V700" stroke="#7a5233" stroke-width="12"/>'
    # بسطة توابل (يمين)
    fg += table(1380, 720, 420, 110, cloth=False)
    for k, sp in enumerate(["#e0533f", "#f0b429", "#8a5a2b", "#6aa84f", "#d9822b"]):
        fg += sack(1395 + k * 80, 630, 68, 86, sp)
    s += fg
    return s, pins, fg


def bg_stall():
    s = f'<rect width="{W}" height="{H}" fill="url(#sky)" stroke="none"/>'
    # الشارع على اليمين أبعد وأفتح
    x = 860
    i = 2
    while x < W + 40:
        w = 260
        s += shopfront(x, 300, w, 470, AWN[i % len(AWN)])
        x += w
        i += 1
    s += f'<rect x="860" y="300" width="{W - 860}" height="470" fill="#fff3dc" opacity=".35" stroke="none"/>'
    s += lanterns(820, W + 20, 200, 50, 7, 0.8)
    s += floor(770)
    # البسطة يساراً قريبة: عمودان ومظلّة كبيرة وطاولة وحامل كبير للدوّارات
    s += f'<rect x="-20" y="120" width="880" height="700" fill="url(#wallD)" stroke-width="6"/>'
    s += awning(-30, 120, 900, 80, ("#ff8ac2", "#fff4e4"))
    s += f'<path d="M40 200 V820 M820 200 V820" stroke="#7a5233" stroke-width="18"/>'
    fg = ''
    fg += table(80, 770, 720, 150)
    fg += f'<rect x="150" y="660" width="560" height="110" rx="10" fill="url(#wood)" stroke-width="6"/>'
    pins = []
    for k in range(9):
        px = 190 + k * 60
        top = 300 + (k % 3) * 70
        fg += f'<path d="M{px} 670 L{px + (k - 4) * 12} {top}" stroke="#7a5233" stroke-width="9"/>'
        pins.append([px + (k - 4) * 12, top, 70 if k % 3 == 0 else 60, k % 4])
    # ألعاب صغيرة على الطاولة: كرات وطبلة
    fg += '<circle cx="230" cy="742" r="26" fill="#ff6f61" stroke-width="5"/><circle cx="300" cy="746" r="22" fill="#5ab0ff" stroke-width="5"/>'
    fg += '<rect x="560" y="712" width="90" height="56" rx="10" fill="#ffd23f" stroke-width="5"/><ellipse cx="605" cy="712" rx="45" ry="12" fill="#fff4e4" stroke-width="5"/>'
    s += fg
    return s, pins, fg


def bg_street():
    """زقاق يمتدّ بعيداً: دكاكين على الجانبين تصغر نحو نقطة التلاشي، وفوانيس."""
    vx, vy = 960, 520
    s = f'<rect width="{W}" height="{H}" fill="url(#sky)" stroke="none"/>'
    s += f'<rect x="0" y="{vy + 40}" width="{W}" height="{H - vy - 40}" fill="url(#floor)" stroke="none"/>'
    for x in range(-600, W + 700, 160):
        s += f'<path d="M{vx + (x - vx) * 0.07:.1f} {vy + 40} L{x} {H}" stroke="#c09a68" stroke-width="3" opacity=".35"/>'
    for side in (-1, 1):
        for k in range(9, -1, -1):
            d0, d1 = 0.08 + k * 0.1, 0.08 + (k + 1) * 0.1      # عمق (0 قرب نقطة التلاشي)
            sc0, sc1 = 1 / (1 + 9 * (1 - d0)), 1 / (1 + 9 * (1 - d1))
            x0 = vx + side * (90 + 1500 * sc0)
            x1 = vx + side * (90 + 1500 * sc1)
            top0, top1 = vy - 600 * sc0, vy - 600 * sc1
            bot0, bot1 = vy + 40 + 600 * sc0, vy + 40 + 600 * sc1
            col = AWN[(k + (side > 0)) % len(AWN)]
            s += f'<path d="M{x0:.1f} {top0:.1f} L{x1:.1f} {top1:.1f} L{x1:.1f} {bot1:.1f} L{x0:.1f} {bot0:.1f} Z" fill="url(#wall)" stroke-width="{2 + 4 * sc1:.1f}"/>'
            ah = 90 * sc1
            s += (f'<path d="M{x0:.1f} {vy - 200 * sc0:.1f} L{x1:.1f} {vy - 200 * sc1:.1f} L{x1 - side * 60 * sc1:.1f} {vy - 200 * sc1 + ah:.1f} '
                  f'L{x0 - side * 60 * sc0:.1f} {vy - 200 * sc0 + ah * sc0 / sc1:.1f} Z" fill="{col[0]}" stroke-width="{2 + 3 * sc1:.1f}"/>')
            dx0 = x0 + (x1 - x0) * 0.3
            dx1 = x0 + (x1 - x0) * 0.75
            s += (f'<path d="M{dx0:.1f} {vy + 40 + 600 * (sc0 + (sc1 - sc0) * 0.3):.1f} L{dx0:.1f} {vy - 60 * sc0:.1f} '
                  f'L{dx1:.1f} {vy - 60 * sc1:.1f} L{dx1:.1f} {vy + 40 + 600 * (sc0 + (sc1 - sc0) * 0.75):.1f} Z" fill="url(#arch)" stroke-width="{2 + 3 * sc1:.1f}"/>')
    for k in range(6):
        sc = 1 / (1 + 9 * (1 - (0.25 + k * 0.15)))
        y = vy - 380 * sc
        s += lanterns(vx - 1590 * sc, vx + 1590 * sc, y, 70 * sc, 7, max(0.3, 1.6 * sc))
    return s


def main():
    jobs, meta = [], {}

    def add(name, body, w=W, h=H):
        sp = os.path.join(TMP, name + ".svg")
        open(sp, "w", encoding="utf-8").write(svg(w, h, body))
        jobs.append({"svg": sp, "png": os.path.join(OUT, name + ".png"), "w": w, "h": h})

    s, meta["wide_pins"], fg = bg_wide()
    add("wide", s)
    add("wide_fg", fg)
    s, meta["stall_pins"], fg = bg_stall()
    add("stall", s)
    add("stall_fg", fg)
    add("street", bg_street())
    for i, cols in enumerate(PW_COLS):
        add(f"spr_pin{i}", pinwheel(100, 100, 88, cols), 200, 200)
    add("spr_sweat", '<path d="M30 6 Q 52 42 46 58 Q 30 74 14 58 Q 8 42 30 6 Z" fill="#8fd3ff" stroke-width="4"/>'
        '<ellipse cx="22" cy="50" rx="5" ry="8" fill="#fff" stroke="none" opacity=".8"/>', 60, 80)
    add("spr_shadow", '<ellipse cx="100" cy="25" rx="96" ry="20" fill="#3a2416" opacity=".28" stroke="none"/>', 200, 50)
    add("spr_passer", '<ellipse cx="300" cy="60" rx="280" ry="46" fill="#3a2416" opacity=".22" stroke="none"/>'
        '<ellipse cx="300" cy="44" rx="120" ry="30" fill="#3a2416" opacity=".18" stroke="none"/>', 600, 110)
    man = os.path.join(TMP, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", JS, man], check=True)
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"))


if __name__ == "__main__":
    main()
