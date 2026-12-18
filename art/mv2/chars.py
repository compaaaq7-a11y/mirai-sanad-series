"""شخصيات «ماما زمانها جاية»: الأم، الطفل، الوزّة والبطّة، اللعب.
أسلوب متّجه ناعم بتظليل خفيف، وجوه بسيطة بلا تشويه. كل شخصية حول قدميها (0,0)."""
import math
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mv"))
import look as L
from look import _limb, _smooth, lg, rg, mixc

SKIN = "#E8B48C"
SKIN_D = "#C98E68"
HAIR = "#2B1A12"
INKL = "#2A1C18"


def eye(x, y, r, look=(0, 0), blink=0.0, happy=False):
    if happy:
        return f'<path d="M{x - r},{y + 2} Q{x},{y - r * 1.3} {x + r},{y + 2}" fill="none" stroke="{INKL}" stroke-width="{r * 0.45:.1f}" stroke-linecap="round"/>'
    ry = r * 1.15 * (1 - 0.92 * blink)
    lx, ly = look
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{ry:.1f}" fill="#FFFFFF"/>'
            f'<ellipse cx="{x + lx * r * 0.35:.1f}" cy="{y + ly * r * 0.3:.1f}" rx="{r * 0.66:.1f}" ry="{min(ry, r * 0.8):.1f}" fill="{INKL}"/>'
            f'<circle cx="{x + lx * r * 0.35 + r * 0.25:.1f}" cy="{y + ly * r * 0.3 - r * 0.3:.1f}" r="{r * 0.22:.1f}" fill="#FFFFFF"/>')


def mouth(x, y, w, kind="smile", open_=0.0):
    if kind == "sad":
        return f'<path d="M{x - w},{y + 4} Q{x},{y - 6} {x + w},{y + 4}" fill="none" stroke="{INKL}" stroke-width="4" stroke-linecap="round"/>'
    if kind == "o" or open_ > 0.2:
        h = 6 + 16 * max(open_, 0.5 if kind == "o" else 0)
        return f'<ellipse cx="{x}" cy="{y + h / 3:.1f}" rx="{w * 0.55:.1f}" ry="{h:.1f}" fill="#7A2E2A"/><ellipse cx="{x}" cy="{y + h * 0.8:.1f}" rx="{w * 0.35:.1f}" ry="{h * 0.35:.1f}" fill="#E07A72"/>'
    if kind == "big":
        return f'<path d="M{x - w},{y - 2} Q{x},{y + w * 1.2} {x + w},{y - 2} Z" fill="#7A2E2A"/><path d="M{x - w * 0.6},{y + w * 0.5} Q{x},{y + w * 0.9} {x + w * 0.6},{y + w * 0.5}" fill="#E07A72"/>'
    return f'<path d="M{x - w},{y} Q{x},{y + w * 0.8} {x + w},{y}" fill="none" stroke="{INKL}" stroke-width="4" stroke-linecap="round"/>'


def child(t, pose="stand", expr="smile", look=(0, 0), walk=0.0, arms=0.0, blink=0.0, shirt="#3E7CB1", sing=0.0):
    """الطفل (~4 سنوات، ارتفاعه ~400). pose: stand/sit/run/hug. arms 0 أسفل → 1 مرفوعتان للعناق."""
    lg("cshirt", [(0, mixc(shirt, "#FFFFFF", 0.15)), (1, mixc(shirt, "#000000", 0.25))])
    rg("cheek", "#F08A7A", 0.55)
    o = ""
    ph = t * 2 * math.pi * 1.6 * walk
    bob = abs(math.sin(ph)) * 10 * walk
    hip = -150 - bob
    # الساقان (شورت + جوارب + حذاء)
    if pose == "sit":
        for s in (-1, 1):
            o += f'<path d="{_limb(s * 18, -150, s * 22 + 90, -150, s * 22 + 92, -40, 20, 17, 14)}" fill="{SKIN}"/>'
            o += f'<ellipse cx="{s * 22 + 104}" cy="-34" rx="26" ry="13" fill="#5A3826"/>'
    else:
        for s in (-1, 1):
            q = math.sin(ph + (0 if s > 0 else math.pi))
            th = math.radians(30 * q * walk)
            kx, ky = s * 18 + math.sin(th) * 72, hip + math.cos(th) * 72
            bend = math.radians(max(0.0, -q) * 60 * walk + 3)
            fx, fy = kx + math.sin(th - bend) * 72, min(0, ky + math.cos(th - bend) * 72)
            o += f'<path d="{_limb(s * 18, hip, kx, ky, fx, fy, 19, 16, 13)}" fill="{SKIN}"/>'
            o += f'<path d="{_limb(kx, ky + 20, fx, fy - 30, fx, fy - 6, 14, 14, 14)}" fill="#F4EFE6"/>'
            o += f'<ellipse cx="{fx + 10:.0f}" cy="{fy - 8:.0f}" rx="26" ry="13" fill="#5A3826"/>'
    hy = -150 if pose == "sit" else hip
    # الشورت
    o += f'<path d="M-42,{hy - 40} L42,{hy - 40} L48,{hy + 18} L6,{hy + 22} L0,{hy + 6} L-6,{hy + 22} L-48,{hy + 18} Z" fill="#3A3F4A"/>'
    # القميص
    sh = hy - 150
    o += f'<path d="M-50,{sh + 20} Q-58,{sh + 90} -50,{sh + 120} Q0,{sh + 134} 50,{sh + 120} Q58,{sh + 90} 50,{sh + 20} Q0,{sh - 4} -50,{sh + 20} Z" fill="url(#cshirt)"/>'
    o += f'<path d="M-20,{sh + 6} L0,{sh + 26} L20,{sh + 6}" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linejoin="round"/>'
    # الذراعان
    for s in (-1, 1):
        sw = -math.sin(ph + (0 if s > 0 else math.pi)) * 30 * walk
        a1 = math.radians(s * (10 + 150 * arms) + sw)
        ex, ey = s * 46 + math.sin(a1) * 62, sh + 30 + math.cos(a1) * 62
        a2 = a1 + math.radians(s * (12 + 10 * arms))
        hx, hy2 = ex + math.sin(a2) * 58, ey + math.cos(a2) * 58
        o += f'<path d="{_limb(s * 46, sh + 30, ex, ey, hx, hy2, 15, 13, 11)}" fill="url(#cshirt)"/>' if arms < 0.5 else ""
        o += f'<path d="{_limb(ex, ey, ex, ey, hx, hy2, 12, 11, 10)}" fill="{SKIN}"/><circle cx="{hx:.0f}" cy="{hy2:.0f}" r="13" fill="{SKIN}"/>'
        if arms >= 0.5:
            o += f'<path d="{_limb(s * 46, sh + 30, ex, ey, ex + (hx - ex) * 0.3, ey + (hy2 - ey) * 0.3, 15, 13, 12)}" fill="url(#cshirt)"/>'
    # الرأس
    cy = sh - 72
    o += f'<rect x="-12" y="{cy + 60}" width="24" height="26" fill="{SKIN_D}"/>'
    o += f'<ellipse cx="-80" cy="{cy + 6}" rx="16" ry="20" fill="{SKIN_D}"/><ellipse cx="80" cy="{cy + 6}" rx="16" ry="20" fill="{SKIN_D}"/>'
    o += f'<ellipse cx="0" cy="{cy}" rx="82" ry="80" fill="{SKIN}"/>'
    o += f'<ellipse cx="10" cy="{cy + 30}" rx="70" ry="46" fill="{SKIN_D}" opacity="0.18"/>'
    # الشعر (خصلات قصيرة)
    o += (f'<path d="M-84,{cy - 4} Q-90,{cy - 86} -10,{cy - 92} Q70,{cy - 96} 86,{cy - 10} Q60,{cy - 48} 20,{cy - 50} '
          f'Q30,{cy - 30} 6,{cy - 30} Q-8,{cy - 52} -30,{cy - 44} Q-60,{cy - 40} -84,{cy - 4} Z" fill="{HAIR}"/>')
    o += f'<path d="M-6,{cy - 92} q14,-26 30,-10" fill="none" stroke="{HAIR}" stroke-width="9" stroke-linecap="round"/>'
    # الوجه
    lx, ly = look
    o += eye(-30 + lx * 6, cy + 6 + ly * 4, 15, look, blink, happy=(expr == "happy"))
    o += eye(30 + lx * 6, cy + 6 + ly * 4, 15, look, blink, happy=(expr == "happy"))
    if expr == "sad":
        o += f'<path d="M-46,{cy - 16} Q-32,{cy - 20} -16,{cy - 30}" fill="none" stroke="{HAIR}" stroke-width="5" stroke-linecap="round"/><path d="M46,{cy - 16} Q32,{cy - 20} 16,{cy - 30}" fill="none" stroke="{HAIR}" stroke-width="5" stroke-linecap="round"/>'
    else:
        o += f'<path d="M-44,{cy - 22} Q-30,{cy - 30} -16,{cy - 22}" fill="none" stroke="{HAIR}" stroke-width="5" stroke-linecap="round"/><path d="M44,{cy - 22} Q30,{cy - 30} 16,{cy - 22}" fill="none" stroke="{HAIR}" stroke-width="5" stroke-linecap="round"/>'
    o += f'<ellipse cx="-50" cy="{cy + 32}" rx="18" ry="11" fill="url(#cheek)"/><ellipse cx="50" cy="{cy + 32}" rx="18" ry="11" fill="url(#cheek)"/>'
    o += f'<ellipse cx="{lx * 5:.0f}" cy="{cy + 28}" rx="7" ry="5" fill="{SKIN_D}"/>'
    o += mouth(lx * 5, cy + 46, 16, {"smile": "smile", "happy": "big", "sad": "sad", "o": "o"}.get(expr, "smile"), sing)
    return o


def mother(t, walk=0.0, expr="smile", look=(0, 0), blink=0.0, carry=True, arms=0.0, dress="#B5525C", scarf="#F2E6D0"):
    """الأم (ارتفاعها ~760)، فستان طويل وغطاء رأس فاتح، تحمل شنطة السوق. arms 1 = ذراعان مفتوحتان للعناق."""
    lg("mdress", [(0, mixc(dress, "#FFFFFF", 0.12)), (1, mixc(dress, "#000000", 0.3))])
    lg("mscarf", [(0, scarf), (1, mixc(scarf, "#8A6A50", 0.35))])
    rg("cheekm", "#E07A6A", 0.45)
    o = ""
    ph = t * 2 * math.pi * 1.0 * walk
    bob = abs(math.sin(ph)) * 8 * walk
    # القدمان تحت الفستان
    for s in (-1, 1):
        q = math.sin(ph + (0 if s > 0 else math.pi))
        fx = s * 22 + q * 70 * walk
        fy = -max(0.0, -q) * 22 * walk
        o += f'<ellipse cx="{fx + 16:.0f}" cy="{fy - 10:.0f}" rx="34" ry="14" fill="#3B2620"/>'
        o += f'<rect x="{fx - 10:.0f}" y="{fy - 60:.0f}" width="22" height="52" fill="{SKIN_D}"/>'
    # الفستان الطويل يتأرجح
    sw = math.sin(ph) * 18 * walk
    sh = -560 - bob
    dress_pts = [(-62, sh + 20), (-74, sh + 160), (-96 + sw, sh + 380), (-118 + sw * 1.3, sh + 512), (0 + sw, sh + 524),
                 (118 + sw * 1.3, sh + 508), (96 + sw, sh + 380), (74, sh + 160), (62, sh + 20), (0, sh - 6)]
    o += f'<path d="{_smooth(dress_pts + [dress_pts[0]])} Z" fill="url(#mdress)"/>'
    o += f'<path d="M-70,{sh + 190} Q0,{sh + 206} 70,{sh + 190}" fill="none" stroke="{mixc(dress, "#000000", 0.35)}" stroke-width="10"/>'
    # الذراعان
    for s in (-1, 1):
        sw2 = -math.sin(ph + (0 if s > 0 else math.pi)) * 16 * walk
        if carry and s > 0:
            a1, a2 = math.radians(14), math.radians(-30)
        else:
            a1 = math.radians(s * (8 + 110 * arms) + sw2)
            a2 = a1 + math.radians(s * (10 + 20 * arms))
        ex, ey = s * 58 + math.sin(a1) * 150, sh + 30 + math.cos(a1) * 150
        hx, hy = ex + math.sin(a2) * 140, ey + math.cos(a2) * 140
        o += f'<path d="{_limb(s * 58, sh + 30, ex, ey, hx, hy, 24, 19, 14)}" fill="url(#mdress)"/>'
        o += f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="17" fill="{SKIN}"/>'
        if carry and s > 0:
            o += bag(hx, hy, t)
    # الرأس بغطاء فاتح
    cy = sh - 96
    o += f'<rect x="-16" y="{cy + 60}" width="32" height="44" fill="{SKIN_D}"/>'
    o += f'<path d="M-96,{cy + 10} Q-100,{cy - 112} 0,{cy - 116} Q100,{cy - 112} 96,{cy + 10} Q100,{cy + 110} 50,{cy + 128} L-50,{cy + 128} Q-100,{cy + 110} -96,{cy + 10} Z" fill="url(#mscarf)"/>'
    o += f'<ellipse cx="0" cy="{cy + 4}" rx="70" ry="82" fill="{SKIN}"/>'
    o += f'<path d="M-72,{cy - 10} Q-60,{cy - 80} 0,{cy - 84} Q60,{cy - 80} 72,{cy - 10} Q50,{cy - 54} 0,{cy - 56} Q-50,{cy - 54} -72,{cy - 10} Z" fill="{HAIR}"/>'
    o += f'<path d="M-82,{cy - 30} Q0,{cy - 110} 82,{cy - 30}" fill="none" stroke="{mixc(scarf, "#8A6A50", 0.5)}" stroke-width="6"/>'
    lx, ly = look
    o += eye(-26 + lx * 6, cy + 4 + ly * 4, 12, look, blink, happy=(expr == "happy"))
    o += eye(26 + lx * 6, cy + 4 + ly * 4, 12, look, blink, happy=(expr == "happy"))
    o += f'<path d="M-40,{cy - 18} Q-26,{cy - 26} -12,{cy - 18}" fill="none" stroke="{HAIR}" stroke-width="4" stroke-linecap="round"/><path d="M40,{cy - 18} Q26,{cy - 26} 12,{cy - 18}" fill="none" stroke="{HAIR}" stroke-width="4" stroke-linecap="round"/>'
    o += f'<ellipse cx="-42" cy="{cy + 30}" rx="15" ry="9" fill="url(#cheekm)"/><ellipse cx="42" cy="{cy + 30}" rx="15" ry="9" fill="url(#cheekm)"/>'
    o += f'<path d="M{lx * 4 - 4:.0f},{cy + 16} q4,14 10,10" fill="none" stroke="{SKIN_D}" stroke-width="4" stroke-linecap="round"/>'
    o += mouth(lx * 4, cy + 44, 18, "big" if expr == "happy" else "smile")
    return o


def bag(x, y, t, open_=0.0, peek=1.0):
    """شنطة السوق المنسوجة: تطلّ منها الوزّة والبطّة ولعبة."""
    o = f'<g transform="translate({x:.0f},{y:.0f})">'
    o += f'<path d="M-40,0 Q0,-60 40,0" fill="none" stroke="#6B4423" stroke-width="9"/>'
    if peek > 0:
        o += f'<g transform="translate(-36,{40 - 40 * peek:.0f}) scale(0.55)">{goose(t, honk=0)}</g>'
        o += f'<g transform="translate(34,{46 - 36 * peek:.0f}) scale(0.5)">{duck(t, honk=0)}</g>'
        o += '<circle cx="4" cy="22" r="18" fill="#E94F37"/><path d="M-14,22 Q4,10 22,22" fill="none" stroke="#FFFFFF" stroke-width="4"/>'
    o += (f'<path d="M-78,10 L78,10 L64,150 Q0,166 -64,150 Z" fill="{lg("bagg", [(0, "#D9A45C"), (1, "#9C6A30")])}"/>')
    for k in range(5):
        o += f'<path d="M-74,{36 + k * 26} L74,{36 + k * 26}" stroke="#8A5A28" stroke-width="3" opacity="0.6"/>'
    o += '</g>'
    return o


def goose(t, honk=0.0, col="#F7F4EE"):
    """الوزّة: رقبة طويلة، منقار برتقالي. honk 0..1 يفتح المنقار ويمدّ الرقبة."""
    n = 14 * honk
    o = f'<ellipse cx="0" cy="-60" rx="70" ry="48" fill="{col}"/><path d="M50,-80 Q90,-90 84,-50 Q70,-60 50,-60 Z" fill="#E6E0D4"/>'
    o += f'<path d="{_limb(-40, -86, -50, -150 - n, -36, -190 - n, 20, 16, 14)}" fill="{col}"/>'
    o += f'<circle cx="-36" cy="{-196 - n:.0f}" r="26" fill="{col}"/>'
    ob = 10 * honk
    o += f'<path d="M-60,{-200 - n:.0f} L-100,{-194 - n - ob:.0f} L-60,{-186 - n:.0f} Z" fill="#F28C28"/><path d="M-60,{-188 - n:.0f} L-96,{-182 - n + ob:.0f} L-60,{-180 - n:.0f} Z" fill="#D9701C"/>'
    o += eye(-40, -204 - n, 6)
    o += '<path d="M-20,-14 L-26,0 M20,-14 L26,0" stroke="#F28C28" stroke-width="7" stroke-linecap="round"/>'
    return o


def duck(t, honk=0.0, col="#F6D046"):
    """البطّة الصفراء الصغيرة."""
    o = f'<ellipse cx="0" cy="-46" rx="56" ry="38" fill="{col}"/><path d="M40,-60 Q74,-74 66,-36 Q56,-46 40,-44 Z" fill="#E8B92C"/>'
    o += f'<circle cx="-34" cy="-98" r="32" fill="{col}"/>'
    ob = 9 * honk
    o += f'<path d="M-60,{-102:.0f} L-96,{-98 - ob:.0f} L-62,{-90:.0f} Z" fill="#F28C28"/><path d="M-62,-90 L-92,{-86 + ob:.0f} L-60,-84 Z" fill="#D9701C"/>'
    o += eye(-38, -106, 7)
    o += '<path d="M-16,-10 L-20,0 M14,-10 L18,0" stroke="#F28C28" stroke-width="6" stroke-linecap="round"/>'
    return o
