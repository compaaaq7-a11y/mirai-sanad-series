"""«ماما زمانها جاية» بالأسلوب السينمائي: ظلال (silhouettes) بحواف ضوء، ظلام فيروزي → ذهب.
البطلة: الأم بثوب طويل وغطاء رأس وشال كهرماني يتطاير (الموتيف الثابت)، تحمل سلّة فيها الوزّة والبطّة.
الطفل: ظلّ صغير ينتظر عند النافذة. حكايات الأغنية تظهر كمسرح ظلّ داخل دوائر الضوء."""
import math
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mv"))
import look as L
from look import _limb, _smooth, INK, AMBER, TEAL

SHAWL = AMBER


def _rim(o, col, rim, rimcol, extra=()):
    if rim <= 0:
        return o
    g = o.replace(col, rimcol)
    for c in extra:
        g = g.replace(c, rimcol)
    return f'<g transform="translate(-7,-5)" opacity="{rim:.2f}" filter="url(#b4)">{g}</g>' + o


def basket(t, honk_g=0.0, honk_d=0.0, col=INK):
    """سلّة السوق مع رأسَي الوزّة والبطّة (ظلّ)."""
    ng, nd = 16 * honk_g, 10 * honk_d
    o = f'<path d="M-46,0 Q0,-70 46,0" fill="none" stroke="{col}" stroke-width="9"/>'
    o += f'<path d="{_limb(-30, 20, -38, -40 - ng, -26, -80 - ng, 13, 10, 9)}" fill="{col}"/><circle cx="-26" cy="{-84 - ng:.0f}" r="17" fill="{col}"/>'
    o += f'<path d="M-40,{-88 - ng:.0f} L{-70 - 6 * honk_g:.0f},{-86 - ng - 6 * honk_g:.0f} L-40,{-78 - ng:.0f} Z" fill="{col}"/>'
    if honk_g > 0.3:
        o += f'<path d="M-40,{-80 - ng:.0f} L-66,{-74 - ng + 6 * honk_g:.0f} L-40,{-76 - ng:.0f} Z" fill="{col}"/>'
    o += f'<circle cx="30" cy="{-34 - nd:.0f}" r="22" fill="{col}"/><path d="M48,{-38 - nd:.0f} L{72 + 4 * honk_d:.0f},{-36 - nd - 5 * honk_d:.0f} L48,{-28 - nd:.0f} Z" fill="{col}"/>'
    o += f'<path d="M-88,8 L88,8 L72,150 Q0,166 -72,150 Z" fill="{col}"/>'
    return o


def mother(t, walk=0.0, wind=1.0, col=INK, rim=0.0, rimcol=TEAL, shawl=SHAWL, arms=0.0, carry=True, honk_g=0.0, honk_d=0.0,
           phase=0.0, shawl_len=1.0, kneel=0.0):
    """الأم (~700). walk دورة مشي، arms 1 = ذراعان مفتوحتان، kneel 1 = جاثية لاحتضان الطفل."""
    ph = t * 2 * math.pi * 0.85 * walk + phase
    bob = abs(math.sin(ph)) * 8 * walk
    o = ""
    k = kneel
    base = -kneel * 150
    # القدمان تحت الثوب
    for s in (-1, 1):
        q = math.sin(ph + (0 if s > 0 else math.pi))
        fx = s * 22 + q * 64 * walk
        fy = -max(0.0, -q) * 24 * walk
        o += f'<ellipse cx="{fx + 16:.0f}" cy="{fy - 9:.0f}" rx="34" ry="13" fill="{col}"/>'
    fl = math.sin(t * 3.1) * 16 * wind
    sw = math.sin(ph) * 18 * walk
    sh = -560 - bob + 150 * k
    hem = 0 if k < 0.5 else -10
    dress = [(-54, sh + 14), (-66, sh + 160), (-90 + sw - fl * 0.3, sh + 360), (-120 + sw * 1.3 - fl, hem - 6), (0 + sw, hem + 2),
             (116 + sw * 1.3 - fl * 0.6, hem - 6), (92 + sw, sh + 360), (66, sh + 160), (54, sh + 14), (0, sh - 8)]
    o += f'<path d="{_smooth(dress + [dress[0]])} Z" fill="{col}"/>'
    # الذراعان
    for s in (-1, 1):
        sw2 = -math.sin(ph + (0 if s > 0 else math.pi)) * 16 * walk
        if carry and s > 0:
            a1, a2 = math.radians(30), math.radians(4)
        else:
            a1 = math.radians(s * (8 + 100 * arms) + sw2)
            a2 = a1 + math.radians(s * (10 + 25 * arms))
        ex, ey = s * 52 + math.sin(a1) * 145, sh + 30 + math.cos(a1) * 145
        hx, hy = ex + math.sin(a2) * 135, ey + math.cos(a2) * 135
        o += f'<path d="{_limb(s * 52, sh + 30, ex, ey, hx, hy, 22, 17, 12)}" fill="{col}"/><circle cx="{hx:.0f}" cy="{hy:.0f}" r="15" fill="{col}"/>'
        if carry and s > 0:
            o += f'<g transform="translate({hx:.0f},{hy - 4:.0f}) scale(0.9)">{basket(t, honk_g, honk_d, col)}</g>'
    # العنق والرأس بغطاء
    cy = sh - 92
    o += f'<path d="M-18,{sh + 6} L-14,{cy + 50} L14,{cy + 50} L18,{sh + 6} Z" fill="{col}"/>'
    o += (f'<path d="M-62,{cy + 6} Q-66,{cy - 76} 4,{cy - 80} Q70,{cy - 76} 64,{cy + 4} Q66,{cy + 66} 30,{cy + 86} '
          f'L-34,{cy + 86} Q-68,{cy + 64} -62,{cy + 6} Z" fill="{col}"/>')
    o += f'<path d="M58,{cy - 6} Q74,{cy + 10} 62,{cy + 26} Q56,{cy + 12} 58,{cy - 6} Z" fill="{col}"/>'  # الأنف/الجانب
    # الشال الكهرماني: على الكتفين ثم ينساب خلفها مع الريح
    o += f'<path d="M-58,{sh + 8} Q0,{sh + 40} 58,{sh + 8} L54,{sh - 18} Q0,{sh + 6} -54,{sh - 18} Z" fill="{shawl}"/>'
    Ls = 420 * shawl_len
    pts = []
    for i in range(10):
        u = i / 9
        x = -40 - u * Ls * (0.75 + 0.25 * wind)
        y = sh - 4 + u * 90 + math.sin(t * 5.5 * (0.6 + wind) - u * 4.5) * 46 * u * wind - u * u * 70 * wind
        pts.append((x, y))
    up = [(x, y - 22 * (1 - 0.75 * i / 9)) for i, (x, y) in enumerate(pts)]
    dn = [(x, y + 22 * (1 - 0.75 * i / 9)) for i, (x, y) in enumerate(pts)][::-1]
    o += f'<path d="{_smooth(up)} L{_smooth(dn)[1:]} Z" fill="{shawl}"/>'
    return _rim(o, col, rim, rimcol, (shawl,))


def child(t, pose="stand", walk=0.0, col=INK, rim=0.0, rimcol=TEAL, arms=0.0, look_up=0.0, legw=1.0, girl=False, arm_l=None):
    """الطفل (~380). pose: stand / sit (على حافة النافذة) / run. arms 1 = مرفوعتان للعناق."""
    ph = t * 2 * math.pi * 1.5 * walk
    bob = abs(math.sin(ph)) * 10 * walk
    o = ""
    hip = -150 - bob
    if pose == "sit":
        for s in (-1, 1):
            o += f'<path d="{_limb(s * 16, -150, s * 16 + 84, -150, s * 18 + 86, -40, 18, 15, 12)}" fill="{col}"/>'
            o += f'<ellipse cx="{s * 18 + 98}" cy="-34" rx="22" ry="11" fill="{col}"/>'
        hip = -150
    else:
        for s in (-1, 1):
            q = math.sin(ph + (0 if s > 0 else math.pi))
            th = math.radians(32 * q * walk)
            kx, ky = s * 16 + math.sin(th) * 72, hip + math.cos(th) * 72
            bend = math.radians(max(0.0, -q) * 65 * walk + 3)
            fx, fy = kx + math.sin(th - bend) * 72, min(0, ky + math.cos(th - bend) * 72)
            o += f'<path d="{_limb(s * 16, hip, kx, ky, fx, fy, 18 * legw, 14 * legw, 11 * legw)}" fill="{col}"/>'
            o += f'<ellipse cx="{fx + 10:.0f}" cy="{fy - 8:.0f}" rx="22" ry="11" fill="{col}"/>'
    sh = hip - 150
    o += f'<path d="M-44,{sh + 20} Q-52,{sh + 100} -46,{hip + 20} L46,{hip + 20} Q52,{sh + 100} 44,{sh + 20} Q0,{sh - 4} -44,{sh + 20} Z" fill="{col}"/>'
    for s in (-1, 1):
        sw = -math.sin(ph + (0 if s > 0 else math.pi)) * 32 * walk
        a1 = math.radians(s * (10 + 150 * (arm_l if (arm_l is not None and s < 0) else arms)) + sw)
        ex, ey = s * 42 + math.sin(a1) * 60, sh + 28 + math.cos(a1) * 60
        a2 = a1 + math.radians(s * 14)
        hx, hy = ex + math.sin(a2) * 56, ey + math.cos(a2) * 56
        o += f'<path d="{_limb(s * 42, sh + 28, ex, ey, hx, hy, 14, 12, 10)}" fill="{col}"/><circle cx="{hx:.0f}" cy="{hy:.0f}" r="12" fill="{col}"/>'
    cy = sh - 70 - 6 * look_up
    if girl:
        o += f'<path d="M-46,{sh + 70} L46,{sh + 70} L70,{hip + 50} L-70,{hip + 50} Z" fill="{col}"/>'
        o += f'<path d="M-50,{cy - 30} Q-120,{cy - 10} -100,{cy + 70} Q-84,{cy + 20} -54,{cy + 10} Z" fill="{col}"/>'
    o += f'<rect x="-12" y="{cy + 56}" width="24" height="30" fill="{col}"/>'
    o += f'<ellipse cx="0" cy="{cy}" rx="64" ry="64" fill="{col}" transform="rotate({-8 * look_up:.1f} 0 {cy})"/>'
    o += f'<path d="M-4,{cy - 72} q12,-26 30,-10" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round"/>'
    o += f'<path d="M58,{cy - 4 - 10 * look_up} Q74,{cy + 8 - 10 * look_up} 60,{cy + 22 - 10 * look_up} Z" fill="{col}"/>'
    return _rim(o, col, rim, rimcol)


def shadow_stage(x, y, r, body, glow="#FFC874", op=1.0):
    """مسرح ظلّ: دائرة ضوء على الجدار، والحكاية ظلال داخلها."""
    return (f'<g opacity="{op:.2f}"><circle cx="{x}" cy="{y}" r="{r * 1.5:.0f}" fill="{L.rg("stg", glow, 0.35)}"/>'
            f'<clipPath id="stc{int(x)}{int(y)}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{L.rg("stg2", "#FFE6B0", 0.95)}"/>'
            f'<g clip-path="url(#stc{int(x)}{int(y)})">{body}</g></g>')


def window(t, x, y, w, h, outside, frame="#05080B"):
    """نافذة بإطار مظلم، ما خلفها منظر (outside)."""
    o = f'<clipPath id="wcl"><rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#wcl)">{outside}</g>'
    o += f'<rect x="{x - w / 2 - 26}" y="{y - h / 2 - 26}" width="{w + 52}" height="{h + 52}" fill="none" stroke="{frame}" stroke-width="52"/>'
    o += f'<rect x="{x - 9}" y="{y - h / 2}" width="18" height="{h}" fill="{frame}"/><rect x="{x - w / 2}" y="{y - 9}" width="{w}" height="18" fill="{frame}"/>'
    o += f'<rect x="{x - w / 2 - 80}" y="{y + h / 2 + 20}" width="{w + 160}" height="40" fill="{frame}"/>'
    return o


def city_night(t, base=1500, seed=3, warm=0.0, lit=0.35):
    """مدينة ظلّية بنوافذ مضاءة نادرة (منظر خلف النافذة أو لقطة واسعة)."""
    import random
    rnd = random.Random(seed)
    o = ""
    x = -900
    while x < 1980:
        w = rnd.uniform(160, 300); h = rnd.uniform(380, 900)
        o += f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h + 900:.0f}" fill="#04080C"/>'
        if rnd.random() < 0.3:
            o += f'<path d="M{x + w * 0.3:.0f},{base - h:.0f} Q{x + w * 0.5:.0f},{base - h - 120:.0f} {x + w * 0.7:.0f},{base - h:.0f} Z" fill="#04080C"/>'
        for r in range(int(h / 130)):
            for k in range(2):
                if rnd.random() < lit:
                    wx = x + w * (0.22 + 0.4 * k); wy = base - h + 60 + r * 130
                    c = L.mixc("#FFC874", "#9FE3E6", 0.4 * (1 - warm))
                    o += f'<rect x="{wx:.0f}" y="{wy:.0f}" width="{w * 0.18:.0f}" height="60" rx="20" fill="{c}" opacity="0.85"/>'
                    o += f'<rect x="{wx - 10:.0f}" y="{wy - 10:.0f}" width="{w * 0.18 + 20:.0f}" height="80" fill="{c}" opacity="0.3" filter="url(#b12)"/>'
        x += w + rnd.uniform(0, 30)
    return o
