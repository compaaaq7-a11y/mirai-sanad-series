"""خلفيات سينمائية مرسومة (بلا خطوط حدود): ضباب جوّي للعمق، أشعة شمس ناعمة، بِرك ماء تعكس السماء،
ضوء خلفي على الأوراق، عمق ميدان (طبقات أمامية وخلفية مموّهة)، وجسيمات ضوء. sunset 0 صباح ← 1 غروب."""
import math
from chars2 import blob

W, H = 1920, 1080
GROUND = 900


def mix(c1, c2, u):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    u = max(0.0, min(1.0, u))
    return "#" + "".join(f"{int(a[i] + (b[i] - a[i]) * u):02x}" for i in range(3))


def P(d, fill, op=1.0, flt=None):
    fa = f' filter="url(#{flt})"' if flt else ""
    return f'<path d="{d}" fill="{fill}" opacity="{op:.3f}"{fa}/>'


def E(cx, cy, rx, ry, fill, op=1.0, flt=None):
    fa = f' filter="url(#{flt})"' if flt else ""
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" opacity="{op:.3f}"{fa}/>'


def defs(su):
    sky0, sky1, sky2 = mix("#6FB7E0", "#E07A4A", su), mix("#BFE3EE", "#F6B26B", su), mix("#FFF2CC", "#FFD9A0", su)
    return ("<defs>"
            + "".join(f'<filter id="b{n}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{n}"/></filter>' for n in (2, 4, 8, 14, 30, 60))
            + f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky0}"/><stop offset="0.55" stop-color="{sky1}"/><stop offset="1" stop-color="{sky2}"/></linearGradient>'
            + f'<radialGradient id="sunG"><stop offset="0" stop-color="#FFFBE8" stop-opacity="1"/><stop offset="0.2" stop-color="{mix("#FFF1B0", "#FFC27A", su)}" stop-opacity="0.75"/><stop offset="1" stop-color="#FFE7A0" stop-opacity="0"/></radialGradient>'
            + f'<linearGradient id="shaft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix("#FFF8D6", "#FFD08A", su)}" stop-opacity="0.55"/><stop offset="1" stop-color="#FFF8D6" stop-opacity="0"/></linearGradient>'
            + f'<linearGradient id="gnd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix("#8CC46E", "#C9A85A", su)}"/><stop offset="0.35" stop-color="{mix("#5E9E4E", "#8C7A3A", su)}"/><stop offset="1" stop-color="{mix("#3C6E36", "#4E3E22", su)}"/></linearGradient>'
            + f'<linearGradient id="pud" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky2}"/><stop offset="1" stop-color="{sky0}"/></linearGradient>'
            + f'<linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{mix("#9FDCF0", "#FFD39A", su * su)}"/><stop offset="1" stop-color="{mix("#2E7FB0", "#B86A44", su * su)}"/></linearGradient>'
            + '<radialGradient id="vig" cx="0.5" cy="0.48" r="0.72"><stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#0E1420" stop-opacity="0.45"/></radialGradient>'
            + "</defs>")


def canopy(x, y, s, base, light, shade, seed, sway=0.0, op=1.0, flt=None):
    """تاج شجرة مرسوم: كتل ظلّ ثم ضوء من جهة الشمس (يمين أعلى)."""
    out = ""
    for i in range(7):
        a = seed * 2.3 + i * 0.9
        cx, cy = x + (math.cos(a) * 70 + sway) * s, y + (math.sin(a) * 40 - 10 * (i % 3)) * s
        out += f'<path d="{blob(cx, cy, 80 * s, 66 * s, seed=seed + i, amp=0.14, n=12)}" fill="{shade if i % 2 else base}"/>'
    for i in range(5):
        a = seed * 1.3 + i * 1.1
        cx, cy = x + (30 + math.cos(a) * 40 + sway) * s, y - (30 + abs(math.sin(a)) * 30) * s
        out += f'<path d="{blob(cx, cy, 46 * s, 36 * s, seed=seed + 20 + i, amp=0.16, n=11)}" fill="{light}" opacity="0.85"/>'
    fa = f' filter="url(#{flt})"' if flt else ""
    return f'<g opacity="{op:.2f}"{fa}>{out}</g>'


def trunk(x, y, h, w, col, hl, flt=None):
    d = f"M{x - w:.0f},{y} C{x - w * 0.8:.0f},{y - h * 0.5:.0f} {x - w * 0.5:.0f},{y - h * 0.8:.0f} {x - w * 0.4:.0f},{y - h:.0f} L{x + w * 0.4:.0f},{y - h:.0f} C{x + w * 0.5:.0f},{y - h * 0.8:.0f} {x + w * 0.8:.0f},{y - h * 0.5:.0f} {x + w:.0f},{y}Z"
    hd = f"M{x + w * 0.2:.0f},{y} C{x + w * 0.3:.0f},{y - h * 0.5:.0f} {x + w * 0.2:.0f},{y - h * 0.8:.0f} {x + w * 0.1:.0f},{y - h:.0f} L{x + w * 0.4:.0f},{y - h:.0f} C{x + w * 0.5:.0f},{y - h * 0.8:.0f} {x + w * 0.8:.0f},{y - h * 0.5:.0f} {x + w:.0f},{y}Z"
    return P(d, col, 1, flt) + P(hd, hl, 0.6, flt)


def scene(t=0.0, su=0.0, kind="clearing"):
    """kind: clearing (فسحة بعد المطر وصخرة منخفضة)، valley (وادٍ واسع وجبل بعيد)، stream (جدول ماء)."""
    b = defs(su)
    b += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    sx, sy = 1380 - 200 * su, 260 + 360 * su
    # غيوم ناعمة
    for i, (cx, cy, rx) in enumerate(((300, 200, 260), (760, 140, 200), (1700, 170, 240), (1150, 90, 160))):
        b += E(cx + 8 * math.sin(t * 0.1 + i), cy, rx, rx * 0.28, mix("#FFFFFF", "#FFC89A", su), 0.55, "b30")
    b += f'<circle cx="{sx}" cy="{sy}" r="520" fill="url(#sunG)"/>'
    b += E(sx, sy, 60, 60, mix("#FFFDF0", "#FFD8A0", su), 0.95, "b4")
    haze = mix("#CFE8DE", "#F2C08A", su)
    if kind == "valley":
        b += P(f"M900,{GROUND - 250} L1250,430 L1330,470 L1440,360 L1920,{GROUND - 290} L1920,{GROUND} L900,{GROUND}Z", mix("#9DB6C6", "#C69886", su), 0.9, "b4")
        b += P("M1250,430 L1300,455 L1330,470 L1380,420 L1440,360 L1490,410 L1450,420 L1390,470 L1320,480Z", "#F6F4EE", 0.8, "b2")
    # تلال بعيدة في الضباب
    b += P(f"M0,{GROUND - 210} C320,{GROUND - 300} 640,{GROUND - 220} 960,{GROUND - 270} C1280,{GROUND - 320} 1600,{GROUND - 230} 1920,{GROUND - 280} L1920,{GROUND} L0,{GROUND}Z", mix("#9CC9A8", "#D6A874", su), 1, "b8")
    # صفّ أشجار بعيد (منظور جوّي)
    far = mix("#86B994", "#C49A64", su)
    for i, x in enumerate(range(-100, 2100, 170)):
        if kind == "valley" and 450 < x < 1500:
            continue
        b += trunk(x, GROUND - 120, 220, 10, mix("#7E9C88", "#9C8060", su), far, "b4")
        b += canopy(x, GROUND - 360 + 30 * math.sin(i * 1.7), 0.8, far, mix("#B4D8B8", "#E8C48A", su), mix("#79AC88", "#B08A58", su), i, 0, 0.9, "b4")
    b += E(960, GROUND - 120, 1200, 160, haze, 0.55, "b30")
    # أشجار متوسطة واضحة بضوء خلفي
    mid = mix("#4E8E52", "#8A7036", su)
    for i, x in enumerate((140, 520, 1460, 1800) if kind != "valley" else (60, 1860)):
        b += trunk(x, GROUND - 20, 520, 34, mix("#5A4634", "#4E3624", su), mix("#9C7C5C", "#C8905A", su), "b2")
        b += canopy(x, GROUND - 560, 1.5, mid, mix("#A6D68A", "#F2C46A", su), mix("#3C7442", "#6A5428", su), 30 + i, 4 * math.sin(t * 0.8 + i), 1, "b2")
    # أشعة الشمس
    for i in range(6):
        a = -0.62 + i * 0.2 + 0.015 * math.sin(t * 0.4 + i)
        x2, y2 = sx + 1500 * math.sin(a), sy + 1500 * math.cos(a)
        wdt = 50 + 30 * (i % 3)
        b += P(f"M{sx},{sy} L{x2 - wdt:.0f},{y2:.0f} L{x2 + wdt:.0f},{y2:.0f}Z", "url(#shaft)", 0.55 + 0.2 * math.sin(t * 0.6 + i * 1.3), "b14")
    # الأرض
    b += P(f"M0,{GROUND - 34} C420,{GROUND - 54} 900,{GROUND - 24} 1320,{GROUND - 44} C1600,{GROUND - 54} 1800,{GROUND - 34} 1920,{GROUND - 40} L1920,{H} L0,{H}Z", "url(#gnd)")
    b += E(960, GROUND - 30, 1100, 40, mix("#D8F0C0", "#FFD8A0", su), 0.45, "b14")
    # ممرّ ترابي رطب وبِرك تعكس السماء
    if kind != "stream":
        b += P(f"M-20,{GROUND + 40} C500,{GROUND + 10} 1100,{GROUND + 60} 1940,{GROUND + 20} L1940,{GROUND + 110} C1200,{GROUND + 150} 600,{GROUND + 100} -20,{GROUND + 140}Z", mix("#8A7458", "#7A5A3A", su), 0.85, "b2")
    if kind == "stream":
        Y0 = GROUND + 46
        b += P(f"M-20,{Y0 - 10} C500,{Y0 - 26} 1100,{Y0 + 4} 1940,{Y0 - 16} L1940,{Y0 + 8} C1100,{Y0 + 26} 500,{Y0 - 4} -20,{Y0 + 14}Z", mix("#6E5A40", "#5A4028", su), 0.9, "b2")
        b += P(f"M-20,{Y0} C500,{Y0 - 16} 1100,{Y0 + 14} 1940,{Y0 - 6} L1940,{H + 20} L-20,{H + 20}Z", "url(#water)", 0.97, "b2")
        for i in range(16):
            x = (i * 137 + t * (60 + 20 * (i % 3))) % 2100 - 90
            yy = Y0 + 30 + 26 * (i % 5)
            b += E(x, yy, 46 + 14 * (i % 3), 3.2, "#FFFFFF", 0.55, "b2")
        for i in range(6):
            x = 160 + i * 330
            b += E(x, Y0 + 2, 70, 5, "#FFFFFF", 0.35 + 0.2 * math.sin(t * 2 + i), "b2")
    for i, (px, py, rx) in enumerate(((380, GROUND + 70, 120), (1000, GROUND + 92, 160), (1560, GROUND + 60, 110))):
        if kind == "stream":
            break
        b += E(px, py, rx, rx * 0.16, "url(#pud)", 0.95, "b2")
        b += E(px - rx * 0.3, py - 2, rx * 0.35, 2.5, "#FFFFFF", 0.7 + 0.2 * math.sin(t * 2 + i), "b2")
        r_ = (t * 0.6 + i * 0.37) % 1.0
        b += f'<ellipse cx="{px + 20}" cy="{py}" rx="{10 + 60 * r_:.0f}" ry="{2 + 9 * r_:.1f}" fill="none" stroke="#FFFFFF" stroke-width="2" opacity="{0.5 * (1 - r_):.2f}"/>'
    # عشب أمامي بلمعة قطرات
    gr = mix("#3E7A3A", "#6A5A28", su)
    for i in range(40):
        x = i * 49 + 14 * math.sin(i * 2.7)
        yy = GROUND - 26 + 10 * math.sin(i * 1.3)
        sw = 3 * math.sin(t * 1.6 + i)
        b += f'<path d="M{x:.0f},{yy + 10:.0f} q{sw - 4:.1f},-22 {sw - 1:.1f},-36 q2,18 4,36Z M{x + 8:.0f},{yy + 10:.0f} q{sw + 6:.1f},-18 {sw + 10:.1f},-28 q-4,14 -6,28Z" fill="{gr}"/>'
        if i % 3 == 0:
            a = 0.5 + 0.5 * math.sin(t * 2.4 + i * 1.9)
            b += E(x + sw, yy - 24, 3.2, 3.6, "#F4FCFF", 0.5 + 0.5 * a)
            b += E(x + sw, yy - 24, 9, 9, "#FFFFFF", 0.25 * a, "b4")
    return b


def foreground(t=0.0, su=0.0):
    """أوراق أمامية مموّهة (عمق ميدان) وجسيمات ضوء طافية، ثم تدرّج لوني وتظليل الأطراف."""
    c = mix("#24502A", "#3A2C14", su)
    b = canopy(-60, 120, 1.6, c, mix("#3E7A3A", "#6A4E22", su), mix("#183C1E", "#2A2010", su), 70, 6 * math.sin(t * 0.7), 0.95, "b14")
    b += canopy(1990, 80, 1.5, c, mix("#3E7A3A", "#6A4E22", su), mix("#183C1E", "#2A2010", su), 80, 6 * math.sin(t * 0.7 + 1), 0.95, "b14")
    b += P(f"M-40,{H} C200,{H - 120} 420,{H - 70} 560,{H + 20}Z", c, 0.9, "b8")
    for i in range(18):
        x = (i * 137 + 20 * math.sin(t * 0.3 + i)) % W
        y = (i * 251 + 600 - t * 12 * (1 + i % 3)) % (H - 200) + 100
        r = 3 + (i % 4) * 2
        b += E(x, y, r, r, mix("#FFF8D8", "#FFD08A", su), 0.35 + 0.25 * math.sin(t * 1.5 + i), "b2")
    b += f'<rect width="{W}" height="{H}" fill="{mix("#FFF2C8", "#FF9A4A", su)}" opacity="{0.06 + 0.1 * su:.2f}" style="mix-blend-mode:soft-light"/>'
    b += f'<rect width="{W}" height="{H}" fill="url(#vig)"/>'
    return b
