"""المدينة السوداء بخطوط بيضاء: إضاءة عالية التباين، ظلال سوداء، انعكاسات بيضاء على الأرض المبتلّة."""
import math
W, H = 1920, 1080
FLOOR = 900
BG = "#0A0A0C"
LN = "#F3F2EE"


def L(d, w=2.2, op=1.0, col=LN):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op:.2f}"/>'


def R(x, y, w, h, op=1.0, sw=2.2, fill="none", rx=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{LN}" stroke-width="{sw}" opacity="{op:.2f}"/>'


def glow(x, y, rx, ry, op=0.35, blur="g30"):
    return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#FFFFFF" opacity="{op:.2f}" filter="url(#{blur})"/>'


def defs():
    return ('<defs>' + "".join(f'<filter id="g{b}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{b}"/></filter>' for b in (3, 8, 30, 60)) +
            '<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.9"/></linearGradient>'
            '<radialGradient id="vig" cx="0.5" cy="0.5" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.85"/></radialGradient>'
            '</defs>')


def windows(x, y, w, h, cols, rows, t=0.0, seed=0, lit=0.12):
    out = ""
    cw, ch = w / cols, h / rows
    for i in range(cols):
        for j in range(rows):
            r = math.sin(seed * 7.1 + i * 3.3 + j * 5.7) * 0.5 + 0.5
            wx, wy = x + i * cw + cw * 0.22, y + j * ch + ch * 0.2
            if r < lit:
                out += R(wx, wy, cw * 0.56, ch * 0.55, 0.9, 1.2, "#E8E6E0")
            else:
                out += R(wx, wy, cw * 0.56, ch * 0.55, 0.35, 1.0)
    return out


def skyline(t=0.0, base=FLOOR - 40, depth=1.0, seed=1, op=1.0):
    out = ""
    x = -40
    i = 0
    while x < W + 40:
        w = 120 + 90 * (0.5 + 0.5 * math.sin(seed * 9 + i * 2.3))
        h = (260 + 420 * (0.5 + 0.5 * math.sin(seed * 3 + i * 1.7))) * depth
        out += f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h + 400:.0f}" fill="{BG}" stroke="{LN}" stroke-width="{2 * depth:.1f}" opacity="{op:.2f}"/>'
        out += windows(x + 8, base - h + 20, w - 16, h - 40, max(2, int(w / 36)), max(3, int(h / 46)), t, seed * 10 + i, 0.14)
        if i % 3 == 0:
            out += L(f"M{x + w * 0.5:.0f},{base - h:.0f} L{x + w * 0.5:.0f},{base - h - 50:.0f}", 1.6, op)
        x += w + 14
        i += 1
    return out


def street(t=0.0, rain=0.0):
    """شارع رئيسي: مبانٍ، إشارة مرور، رصيف مبتلّ بانعكاسات، وخطوط عبور."""
    b = defs() + f'<rect width="{W}" height="{H}" fill="{BG}"/>'
    b += skyline(t, FLOOR - 120, 0.55, 7, 0.45)
    b += skyline(t, FLOOR - 40, 1.0, 2, 1.0)
    # إشارة مرور
    b += L(f"M1500,{FLOOR - 10} L1500,{FLOOR - 420}", 4) + R(1476, FLOOR - 520, 48, 110, 1, 3, BG, 8)
    on = int(t / 4) % 3
    for k in range(3):
        b += f'<circle cx="1500" cy="{FLOOR - 498 + k * 34}" r="11" fill="{LN if k == on else BG}" stroke="{LN}" stroke-width="2"/>'
    b += glow(1500, FLOOR - 498 + on * 34, 40, 40, 0.4)
    # الرصيف والطريق المبتلّ
    b += f'<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="#050506"/>' + L(f"M0,{FLOOR} L{W},{FLOOR}", 3)
    b += L(f"M0,{FLOOR + 40} L{W},{FLOOR + 40}", 1.4, 0.6)
    for i in range(12):
        x = i * 170 - (t * 30) % 170
        b += R(x, FLOOR + 90, 90, 18, 0.5, 1.6)
    # انعكاسات النوافذ المضيئة على الأرض
    for i in range(16):
        x = (i * 131) % W
        b += f'<rect x="{x}" y="{FLOOR + 6}" width="6" height="{60 + 40 * (i % 3)}" fill="#FFFFFF" opacity="0.12" filter="url(#g3)"/>'
    return b


def apartment(t=0.0, dawn=0.3):
    """شقة صغيرة: سرير ضيّق، نافذة على المدينة، باب، مصباح، طاولة صغيرة."""
    b = defs() + f'<rect width="{W}" height="{H}" fill="{BG}"/>'
    # نافذة على المدينة
    b += f'<clipPath id="win"><rect x="1180" y="150" width="520" height="420"/></clipPath><g clip-path="url(#win)">{skyline(t, 620, 0.6, 4, 0.8)}</g>'
    b += R(1180, 150, 520, 420, 1, 4) + L("M1440,150 L1440,570 M1180,360 L1700,360", 3)
    b += glow(1440, 360, 300, 220, 0.12 + 0.12 * dawn, "g60")
    # ضوء النافذة على الأرض
    b += f'<path d="M1180,570 L1700,570 L1820,{FLOOR + 160} L980,{FLOOR + 160}Z" fill="#FFFFFF" opacity="{0.05 + 0.05 * dawn:.2f}"/>'
    # الجدران والأرض
    b += L(f"M0,{FLOOR - 20} L{W},{FLOOR - 20}", 3) + L(f"M120,0 L120,{FLOOR - 20}", 1.4, 0.4)
    for i in range(8):
        b += L(f"M{i * 260},{FLOOR - 20} L{i * 260 - 200},{H}", 1.2, 0.35)
    # الباب
    b += R(150, 280, 250, FLOOR - 300, 1, 3) + f'<circle cx="370" cy="{FLOOR - 300}" r="8" fill="none" stroke="{LN}" stroke-width="2"/>'
    b += R(180, 320, 190, 220, 0.4, 1.4) + R(180, 580, 190, 260, 0.4, 1.4)
    # السرير
    b += R(560, FLOOR - 200, 560, 120, 1, 3, BG) + R(560, FLOOR - 250, 30, 230, 1, 3, BG) + R(1090, FLOOR - 230, 30, 210, 1, 3, BG)
    b += f'<path d="M600,{FLOOR - 200} C700,{FLOOR - 236} 900,{FLOOR - 220} 1080,{FLOOR - 206}" fill="none" stroke="{LN}" stroke-width="2.2"/>'
    b += R(600, FLOOR - 236, 120, 40, 1, 2.2, BG, 18)
    b += L(f"M760,{FLOOR - 196} q60,30 140,6 M820,{FLOOR - 170} q50,14 120,0", 1.2, 0.5)
    # طاولة ومصباح
    b += R(1250, FLOOR - 170, 160, 18, 1, 2.6, BG) + L(f"M1270,{FLOOR - 152} L1270,{FLOOR - 20} M1390,{FLOOR - 152} L1390,{FLOOR - 20}", 2.6)
    b += L(f"M1330,{FLOOR - 170} L1330,{FLOOR - 260}", 2.4) + f'<path d="M1296,{FLOOR - 260} L1364,{FLOOR - 260} L1350,{FLOOR - 300} L1310,{FLOOR - 300}Z" fill="{BG}" stroke="{LN}" stroke-width="2.4"/>'
    b += glow(1330, FLOOR - 240, 90, 50, 0.18)
    return b


def bus(t=0.0):
    """داخل حافلة عامة مزدحمة: نوافذ تمرّ منها المدينة، أعمدة، مقاعد، مقابض معلّقة، ولوحة إعلانية."""
    b = defs() + f'<rect width="{W}" height="{H}" fill="{BG}"/>'
    sh = (t * 220) % 1400
    b += f'<clipPath id="bw"><rect x="0" y="170" width="{W}" height="300"/></clipPath><g clip-path="url(#bw)"><g transform="translate({-sh:.0f},0)">{skyline(t, 560, 0.5, 9, 0.7)}<g transform="translate(1400,0)">{skyline(t, 560, 0.5, 9, 0.7)}</g></g></g>'
    for i in range(5):
        x = 60 + i * 390
        b += R(x, 170, 330, 300, 1, 4, "none", 18)
    b += L("M0,120 L1920,120", 4) + L("M0,140 L1920,140", 1.6, 0.6)
    for i in range(9):            # مقابض معلّقة تتأرجح
        x = 120 + i * 210
        sw = 6 * math.sin(t * 2.2 + i)
        b += L(f"M{x},140 L{x + sw:.1f},230", 2) + f'<ellipse cx="{x + sw * 1.1:.1f}" cy="246" rx="14" ry="18" fill="none" stroke="{LN}" stroke-width="3"/>'
    for x in (420, 1080, 1700):
        b += L(f"M{x},140 L{x},{FLOOR}", 5)
    # مقاعد
    for i in range(4):
        x = 140 + i * 460
        b += f'<path d="M{x},{FLOOR - 220} L{x + 20},{FLOOR - 120} L{x + 220},{FLOOR - 120} L{x + 240},{FLOOR - 100} L{x + 20},{FLOOR - 100}" fill="none" stroke="{LN}" stroke-width="3"/>'
    b += L(f"M0,{FLOOR} L{W},{FLOOR}", 3) + f'<rect x="0" y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="#050506"/>'
    for i in range(10):
        b += L(f"M{i * 220 - 40},{FLOOR} L{i * 220 - 140},{H}", 1.2, 0.3)
    return b


def ad_board(x, y, text_lines, op=1.0):
    """لوحة إعلانية مضيئة (موعد المقابلة)."""
    out = R(x - 230, y - 70, 460, 140, op, 3, "#151518", 6) + glow(x, y, 260, 90, 0.18 * op)
    for i, tl in enumerate(text_lines):
        out += (f'<text x="{x}" y="{y - 14 + i * 46}" font-family="DejaVu Sans" font-weight="bold" font-size="{34 if i == 0 else 30}" fill="{LN}" '
                f'text-anchor="middle" direction="rtl" opacity="{op:.2f}">{tl}</text>')
    return out


def finish(t=0.0):
    """تظليل الأطراف وحبيبات خفيفة للإحساس السينمائي."""
    return f'<rect width="{W}" height="{H}" fill="url(#vig)"/>'
