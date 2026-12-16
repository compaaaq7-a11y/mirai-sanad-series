"""خلفيات «السلّة»: غابة مشرقة بعد المطر بإضاءة سينمائية (تدرّجات، أشعة، طبقات عمق، قطرات)،
و sunset من 0 (صباح) إلى 1 (غروب ذهبي)."""
import math
from chars2 import shape, line, blob, INK, leaf

W, H = 1920, 1080
GROUND = 900


def mix(c1, c2, u):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(a[i] + (b[i] - a[i]) * u):02x}" for i in range(3))


def defs(sunset=0.0):
    top = mix("#8FD3F0", "#F2A766", sunset)
    mid = mix("#DDF2E6", "#F9D18A", sunset)
    low = mix("#FFF4CF", "#FFB36B", sunset)
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="0.6" stop-color="{mid}"/><stop offset="1" stop-color="{low}"/></linearGradient>'
            f'<radialGradient id="sun" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#FFF8D8" stop-opacity="0.95"/>'
            f'<stop offset="0.25" stop-color="#FFE9A0" stop-opacity="0.6"/><stop offset="1" stop-color="#FFE9A0" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF6C8" stop-opacity="0.45"/>'
            f'<stop offset="1" stop-color="#FFF6C8" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="grass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix("#7CC46A", "#B8A54E", sunset)}"/>'
            f'<stop offset="1" stop-color="{mix("#4E9A4E", "#7A6A34", sunset)}"/></linearGradient>'
            f'<radialGradient id="vig" cx="0.5" cy="0.5" r="0.75"><stop offset="0.65" stop-color="#000" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="#1A1625" stop-opacity="0.35"/></radialGradient></defs>')


def tree(x, y, s, col, dark, trunk="#6B4A30", seed=0, sway=0.0):
    out = shape(f"M{x - 14 * s:.1f},{y} C{x - 10 * s:.1f},{y - 120 * s:.1f} {x - 8 * s:.1f},{y - 200 * s:.1f} {x - 6 * s:.1f},{y - 260 * s:.1f} "
                f"L{x + 8 * s:.1f},{y - 260 * s:.1f} C{x + 10 * s:.1f},{y - 200 * s:.1f} {x + 12 * s:.1f},{y - 120 * s:.1f} {x + 16 * s:.1f},{y}Z", trunk, 3 * s)
    for i, (dx, dy, r) in enumerate(((-60, -270, 80), (50, -280, 85), (0, -340, 95), (-90, -320, 60), (90, -330, 62))):
        out += shape(blob(x + (dx + sway * (1 + i % 2)) * s, y + dy * s, r * s, r * 0.85 * s, seed=seed + i, amp=0.08, n=11), col, 3 * s)
    for i in range(4):
        a = seed * 1.7 + i * 2.1
        out += f'<path d="M{x + 60 * s * math.cos(a) - 18 * s:.1f},{y - 300 * s + 40 * s * math.sin(a):.1f} q{18 * s:.1f},{-10 * s:.1f} {36 * s:.1f},0" fill="none" stroke="{dark}" stroke-width="{3 * s:.1f}" stroke-linecap="round"/>'
    return out


def forest(t=0.0, sunset=0.0, cam_x=960, stream=False, valley=False, mountain=False):
    """غابة مشرقة. stream جدول ماء، valley وادٍ مفتوح، mountain جبل بعيد."""
    b = defs(sunset)
    b += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    sx, sy = 1500 - 300 * sunset, 220 + 330 * sunset
    b += f'<circle cx="{sx}" cy="{sy}" r="360" fill="url(#sun)"/>'
    b += f'<circle cx="{sx}" cy="{sy}" r="70" fill="{mix("#FFF8DC", "#FFC070", sunset)}" opacity="0.95"/>'
    if mountain:
        b += f'<path d="M1100,{GROUND - 160} L1420,420 L1520,470 L1600,380 L1920,{GROUND - 200} L1920,{GROUND} L1100,{GROUND}Z" fill="{mix("#9FB8C8", "#C89A8A", sunset)}" opacity="0.85"/>'
        b += f'<path d="M1420,420 L1470,450 L1520,470 L1560,420 L1600,380 L1640,430 L1600,440 L1540,480 L1470,470Z" fill="#F4F2EA" opacity="0.8"/>'
    # تلال بعيدة
    b += f'<path d="M0,{GROUND - 190} C300,{GROUND - 270} 600,{GROUND - 200} 900,{GROUND - 250} C1200,{GROUND - 300} 1600,{GROUND - 210} 1920,{GROUND - 260} L1920,{GROUND} L0,{GROUND}Z" fill="{mix("#A9D6B4", "#D9B07A", sunset)}"/>'
    # أشجار بعيدة باهتة
    for i, x in enumerate(range(-60, 2000, 220)):
        if valley and 500 < x < 1500:
            continue
        b += f'<g opacity="0.55">{tree(x + 40 * math.sin(i), GROUND - 60, 0.75, mix("#7FBF8A", "#C2A05A", sunset), mix("#5FA06C", "#9C7E42", sunset), "#7A6A58", seed=i)}</g>'
    # أشعة الشمس
    for i in range(5):
        a = -0.5 + i * 0.22 + 0.02 * math.sin(t * 0.5 + i)
        x2, y2 = sx + 1400 * math.sin(a), sy + 1400 * math.cos(a)
        b += f'<path d="M{sx},{sy} L{x2 - 60:.0f},{y2:.0f} L{x2 + 60:.0f},{y2:.0f}Z" fill="url(#ray)" opacity="{0.5 + 0.2 * math.sin(t + i):.2f}"/>'
    # الأرض
    b += f'<path d="M0,{GROUND - 30} C400,{GROUND - 50} 900,{GROUND - 20} 1300,{GROUND - 40} C1600,{GROUND - 50} 1800,{GROUND - 30} 1920,{GROUND - 36} L1920,{H} L0,{H}Z" fill="url(#grass)" stroke="{INK}" stroke-width="3"/>'
    if stream:
        b += f'<path d="M-20,{GROUND + 90} C400,{GROUND + 60} 800,{GROUND + 130} 1200,{GROUND + 90} C1500,{GROUND + 60} 1700,{GROUND + 110} 1940,{GROUND + 80} L1940,{GROUND + 150} C1600,{GROUND + 180} 1200,{GROUND + 140} 800,{GROUND + 190} C400,{GROUND + 150} 100,{GROUND + 170} -20,{GROUND + 160}Z" fill="{mix("#7CCBE8", "#F2B27A", sunset)}" stroke="{INK}" stroke-width="3"/>'
        for i in range(6):
            x = (i * 340 + t * 60) % 2000 - 40
            b += line(f"M{x:.0f},{GROUND + 120 + 10 * (i % 2)} q20,-6 40,0", 3, "#E8F8FF")
    # أعشاب وزهور أمامية
    for i in range(26):
        x = i * 77 + 20 * math.sin(i * 3)
        yy = GROUND - 30 + 12 * math.sin(i)
        sw = 4 * math.sin(t * 2 + i)
        b += line(f"M{x:.0f},{yy + 8:.0f} q{sw - 6:.1f},-24 {sw - 2:.1f},-40 M{x + 8:.0f},{yy + 8:.0f} q{sw + 6:.1f},-20 {sw + 10:.1f},-30", 4, mix("#3E8A44", "#6A6A2E", sunset))
        if i % 4 == 0:
            b += f'<circle cx="{x + sw:.0f}" cy="{yy - 34:.0f}" r="7" fill="{["#FF8FA8", "#FFFFFF", "#FFD45A"][i % 3]}" stroke="{INK}" stroke-width="2"/>'
    # قطرات بعد المطر تلمع على الأعشاب
    for i in range(14):
        x = (i * 151) % 1900 + 10
        yy = GROUND - 60 + 20 * math.sin(i * 1.3)
        a = 0.5 + 0.5 * math.sin(t * 3 + i * 1.7)
        b += f'<circle cx="{x}" cy="{yy:.0f}" r="4" fill="#EAF8FF" opacity="{0.4 + 0.5 * a:.2f}"/>'
    return b


def front_trees(t=0.0, sunset=0.0):
    """إطار أمامي داكن (عمق سينمائي)."""
    c, d = mix("#3E7A44", "#5A4A28", sunset), mix("#2C5A32", "#3E321A", sunset)
    return tree(-80, GROUND + 60, 1.5, c, d, "#4A3220", seed=40, sway=3 * math.sin(t)) + tree(2010, GROUND + 80, 1.6, c, d, "#4A3220", seed=50, sway=3 * math.sin(t + 1))


def vignette():
    return f'<rect width="{W}" height="{H}" fill="url(#vig)"/>'
