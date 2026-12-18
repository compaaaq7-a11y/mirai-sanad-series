"""أماكن الفيلم: البيت عند الغروب (نافذة تطلّ على الشارع)، شارع السوق القديم، الباب المفتوح على الضوء."""
import math, random
from chars import lg, rg, mixc
import look as L

W, H = 1080, 1920


def sky(top="#2C4C63", mid="#E8A25E", bot="#F6D3A0", name="sky2"):
    return f'<rect x="-900" y="-900" width="{W + 1800}" height="{H + 1800}" fill="{lg(name, [(0, top), (0.55, mid), (1, bot)])}"/>'


def buildings(t, base=1500, seed=3, tint=0.0, lit=0.6, x0=-600, x1=1700, scale=1.0):
    """صفّ بيوت قديمة بشرفات ونوافذ مضيئة."""
    rnd = random.Random(seed)
    o = ""
    x = x0
    while x < x1:
        w = rnd.uniform(220, 360) * scale
        h = rnd.uniform(520, 900) * scale
        c = mixc(rnd.choice(["#C9A27E", "#B98C6A", "#D8B48E", "#A87C5E"]), "#1D2B3A", tint)
        o += f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h + 600:.0f}" fill="{c}"/>'
        o += f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="16" fill="{mixc(c, "#000000", 0.25)}"/>'
        rows = int(h / (170 * scale))
        for r in range(rows):
            for k in range(2):
                wx = x + w * (0.2 + 0.42 * k)
                wy = base - h + 70 * scale + r * 170 * scale
                on = rnd.random() < lit
                wc = "#FFC874" if on else mixc("#3A4D5E", "#000000", tint * 0.5)
                o += f'<rect x="{wx:.0f}" y="{wy:.0f}" width="{w * 0.2:.0f}" height="{92 * scale:.0f}" rx="{30 * scale:.0f}" fill="{wc}"/>'
                if on:
                    o += f'<rect x="{wx - 20:.0f}" y="{wy - 20:.0f}" width="{w * 0.2 + 40:.0f}" height="{132 * scale:.0f}" fill="#FFC874" opacity="0.25" filter="url(#b12)"/>'
                if r % 2 == 1:
                    o += f'<rect x="{wx - 14:.0f}" y="{wy + 86 * scale:.0f}" width="{w * 0.2 + 28:.0f}" height="10" fill="{mixc(c, "#000000", 0.4)}"/>'
                    for b in range(5):
                        o += f'<rect x="{wx - 10 + b * (w * 0.2 + 20) / 4:.0f}" y="{wy + 60 * scale:.0f}" width="4" height="{30 * scale:.0f}" fill="{mixc(c, "#000000", 0.4)}"/>'
        x += w + rnd.uniform(0, 20)
    return o


def awning(x, y, w, c1="#C8453A", c2="#F2E6D0"):
    o = ""
    n = 8
    for i in range(n):
        o += f'<path d="M{x + w * i / n:.0f},{y} L{x + w * (i + 1) / n:.0f},{y} L{x + w * (i + 1) / n:.0f},{y + 70} Q{x + w * (i + 0.5) / n:.0f},{y + 96} {x + w * i / n:.0f},{y + 70} Z" fill="{c1 if i % 2 else c2}"/>'
    return o


def stall(x, y, kind=0):
    """بسطة سوق بخضار وفاكهة."""
    o = awning(x - 160, y - 330, 320, ["#C8453A", "#2E7D6B", "#D9A441"][kind % 3])
    o += f'<rect x="{x - 150}" y="{y - 260}" width="10" height="260" fill="#5A3B26"/><rect x="{x + 140}" y="{y - 260}" width="10" height="260" fill="#5A3B26"/>'
    o += f'<rect x="{x - 170}" y="{y - 110}" width="340" height="110" fill="#7A4E2E"/>'
    cols = [["#E94F37", "#F28C28", "#F6D046"], ["#6BA34A", "#3F7A3A", "#9BC25A"], ["#8E3B6B", "#E94F37", "#F6D046"]][kind % 3]
    rnd = random.Random(kind + 7)
    for i in range(18):
        o += f'<circle cx="{x - 150 + rnd.uniform(0, 300):.0f}" cy="{y - 116 - rnd.uniform(0, 30):.0f}" r="{rnd.uniform(14, 20):.0f}" fill="{rnd.choice(cols)}"/>'
    return o


def lantern(x, y, t, on=1.0):
    o = f'<path d="M{x},{y - 80} L{x},{y - 30}" stroke="#2A1C18" stroke-width="4"/>'
    o += f'<path d="M{x - 22},{y - 30} L{x + 22},{y - 30} L{x + 16},{y + 30} L{x - 16},{y + 30} Z" fill="#FFD27A" opacity="{0.4 + 0.6 * on:.2f}" stroke="#2A1C18" stroke-width="4"/>'
    if on > 0:
        o += f'<circle cx="{x}" cy="{y}" r="{140 + 6 * math.sin(t * 5 + x):.0f}" fill="{rg("lant", "#FFC874", 0.55)}" opacity="{on:.2f}"/>'
    return o


def ground(y=1500, c1="#8C6A4E", c2="#4A3326", name="grd"):
    return f'<rect x="-900" y="{y}" width="{W + 1800}" height="{H - y + 900}" fill="{lg(name, [(0, c1), (1, c2)])}"/>'


def room(t, lamp=1.0, dusk=0.5, win=(540, 760, 520, 620), street_fn=None):
    """غرفة البيت: حائط دافئ، نافذة كبيرة بإطار خشبي يطلّ على الشارع، مصباح، أرضية، سجادة."""
    wx, wy, ww, wh = win
    o = f'<rect x="-900" y="-900" width="{W + 1800}" height="{H + 1800}" fill="{lg("wall", [(0, "#5E4636"), (1, "#3A2A20")])}"/>'
    # ما وراء النافذة
    o += f'<clipPath id="winc"><rect x="{wx - ww / 2}" y="{wy - wh / 2}" width="{ww}" height="{wh}"/></clipPath>'
    inner = sky(mixc("#2C4C63", "#0E1B2A", dusk), mixc("#E8A25E", "#3B4A63", dusk), mixc("#F6D3A0", "#5A5A70", dusk), "wsky") + buildings(t, wy + wh / 2 + 40, 11, tint=0.35 + 0.4 * dusk, lit=0.3 + 0.5 * dusk, scale=0.6)
    if street_fn:
        inner += street_fn(t)
    o += f'<g clip-path="url(#winc)">{inner}</g>'
    o += f'<rect x="{wx - ww / 2 - 30}" y="{wy - wh / 2 - 30}" width="{ww + 60}" height="{wh + 60}" fill="none" stroke="#6B4423" stroke-width="40"/>'
    o += f'<rect x="{wx - 8}" y="{wy - wh / 2}" width="16" height="{wh}" fill="#6B4423"/><rect x="{wx - ww / 2}" y="{wy - 8}" width="{ww}" height="16" fill="#6B4423"/>'
    o += f'<rect x="{wx - ww / 2 - 60}" y="{wy + wh / 2 + 20}" width="{ww + 120}" height="34" fill="#7A5232"/>'
    # ستائر
    for s in (-1, 1):
        cx = wx + s * (ww / 2 + 70)
        o += f'<path d="M{cx - 70},{wy - wh / 2 - 80} L{cx + 70},{wy - wh / 2 - 80} Q{cx + 40 + 8 * math.sin(t)},{wy + 100} {cx + 60},{wy + wh / 2 + 120} L{cx - 60},{wy + wh / 2 + 120} Q{cx - 40},{wy + 100} {cx - 70},{wy - wh / 2 - 80} Z" fill="{lg("curt", [(0, "#C7A04E"), (1, "#8C6A2E")])}"/>'
    # الأرضية والسجادة
    o += f'<rect x="-900" y="1480" width="{W + 1800}" height="1400" fill="{lg("flr", [(0, "#6E4A32"), (1, "#3A2618")])}"/>'
    o += f'<ellipse cx="540" cy="1700" rx="520" ry="120" fill="#8E3B3B" opacity="0.9"/><ellipse cx="540" cy="1700" rx="440" ry="90" fill="none" stroke="#E2B860" stroke-width="8"/>'
    # ضوء المصباح الدافئ
    if lamp > 0:
        o += f'<circle cx="180" cy="1000" r="700" fill="{rg("lampg", "#FFC874", 0.35)}" opacity="{lamp:.2f}"/>'
        o += f'<path d="M120,820 L240,820 L210,900 L150,900 Z" fill="#F2D49A"/><rect x="176" y="900" width="8" height="580" fill="#3A2A20"/><ellipse cx="180" cy="1480" rx="60" ry="14" fill="#3A2A20"/>'
    return o


def door(t, open_=1.0, x=540, y=1480, w=360, h=760):
    """باب خشبي ينفتح على ضوء ذهبي."""
    o = f'<rect x="{x - w / 2 - 30}" y="{y - h - 30}" width="{w + 60}" height="{h + 30}" fill="#4A3020"/>'
    o += f'<rect x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" fill="#FFE7B0"/>'
    o += f'<rect x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" fill="#FFF6DC" opacity="{open_:.2f}" filter="url(#b12)"/>'
    dw = w * (1 - 0.85 * open_)
    o += f'<rect x="{x - w / 2}" y="{y - h}" width="{dw:.0f}" height="{h}" fill="#8A5A34"/><circle cx="{x - w / 2 + dw - 24:.0f}" cy="{y - h / 2}" r="12" fill="#E2B860"/>'
    if open_ > 0:
        o += f'<polygon points="{x - w / 2},{y} {x + w / 2},{y} {x + w * 1.6},{y + 600} {x - w * 1.6},{y + 600}" fill="#FFE7B0" opacity="{0.35 * open_:.2f}" filter="url(#b40)"/>'
    return o


def stool(x, y):
    """كرسي خشبي صغير قرب النافذة."""
    return (f'<rect x="{x - 110}" y="{y - 20}" width="220" height="34" rx="8" fill="#8A5A34"/>'
            f'<rect x="{x - 96}" y="{y + 14}" width="18" height="{1480 - y - 14}" fill="#6B4423"/><rect x="{x + 78}" y="{y + 14}" width="18" height="{1480 - y - 14}" fill="#6B4423"/>')
