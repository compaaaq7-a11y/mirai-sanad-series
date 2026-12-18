"""شخصيات «ماما زمانها جاية» بالأسلوب المسطّح (كتب قصص الأطفال) مبنية على هيكل عظمي.
عظام الطفل: root ← hip ← (thighL/R ← shinL/R ← footL/R) و spine ← neck ← head و spine ← (uarmL/R ← farmL/R ← handL/R).
عظام الأم مثلها، والساقان مخفيّتان تحت الفستان (تظهر الأحذية فقط عند الحافة).
view: front (مواجهة) أو side (جانبية تنظر نحو +x)، والاتجاه المعاكس بقلب root.sx."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mv"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mv2"))
from look import _limb, _smooth, lg, rg, mixc
from rig2d import Rig, ik2, gait, ease, smooth
import chars as C2

SKIN, SKIN_D, HAIR, INK = "#E8B48C", "#C98E68", "#2B1A12", "#2A1C18"


def cap(x0, y0, x1, y1, w0, w1, fill, extra=""):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return (f'<path d="{_limb(x0, y0, mx, my, x1, y1, w0, (w0 + w1) / 2, w1)}" fill="{fill}" {extra}/>'
            f'<circle cx="{x0}" cy="{y0}" r="{w0}" fill="{fill}"/><circle cx="{x1}" cy="{y1}" r="{w1}" fill="{fill}"/>')


# ───────── الوجوه ─────────
def eye(x, y, r, look=(0, 0), blink=0.0, happy=False):
    return C2.eye(x, y, r, look, blink, happy)


def mouth(x, y, w, kind="smile", open_=0.0):
    return C2.mouth(x, y, w, kind, open_)


def brows(cx, cy, dx, kind, col, w=5, side=False):
    t = {"sad": (8, -6), "o": (-6, -6), "happy": (-4, -2)}.get(kind, (0, 0))
    if side:
        return f'<path d="M{cx - 14},{cy + t[0] * 0.5} Q{cx},{cy - 8} {cx + 14},{cy - t[0] * 0.3}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
    o = ""
    for s in (-1, 1):
        x0, x1 = cx + s * (dx + 14), cx + s * (dx - 14)
        o += f'<path d="M{x0},{cy + t[0] * 0.6} Q{cx + s * dx},{cy - 8 + t[1]} {x1},{cy - t[0] * 0.4}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
    return o


MOUTH = {"smile": "smile", "happy": "big", "sad": "sad", "o": "o", "big": "big"}


def head_child(view, expr, look, blink, sing, girl=False, hair=HAIR, bow="#E94F6A"):
    rg("cheek", "#F08A7A", 0.55)
    cy, o = -74, ""
    lx, ly = look
    if view == "front":
        if girl:
            for s in (-1, 1):
                o += f'<ellipse cx="{s * 92}" cy="{cy + 4}" rx="30" ry="44" fill="{hair}"/>'
        else:
            o += f'<ellipse cx="-80" cy="{cy + 6}" rx="16" ry="20" fill="{SKIN_D}"/><ellipse cx="80" cy="{cy + 6}" rx="16" ry="20" fill="{SKIN_D}"/>'
        o += f'<ellipse cx="0" cy="{cy}" rx="82" ry="80" fill="{SKIN}"/>'
        o += f'<ellipse cx="10" cy="{cy + 32}" rx="68" ry="42" fill="{SKIN_D}" opacity="0.16"/>'
        o += (f'<path d="M-84,{cy - 4} Q-90,{cy - 86} -10,{cy - 92} Q70,{cy - 96} 86,{cy - 10} Q60,{cy - 48} 20,{cy - 50} '
              f'Q30,{cy - 30} 6,{cy - 30} Q-8,{cy - 52} -30,{cy - 44} Q-60,{cy - 40} -84,{cy - 4} Z" fill="{hair}"/>')
        if girl:
            o += f'<path d="M60,{cy - 70} l26,-16 l-4,30 z M60,{cy - 70} l-10,-26 l28,8 z" fill="{bow}"/><circle cx="62" cy="{cy - 70}" r="8" fill="{bow}"/>'
        else:
            o += f'<path d="M-6,{cy - 92} q14,-26 30,-10" fill="none" stroke="{hair}" stroke-width="9" stroke-linecap="round"/>'
        hp = expr == "happy"
        o += eye(-30 + lx * 6, cy + 6 + ly * 4, 15, look, blink, hp) + eye(30 + lx * 6, cy + 6 + ly * 4, 15, look, blink, hp)
        o += brows(lx * 4, cy - 24, 30, expr, hair)
        o += f'<ellipse cx="-50" cy="{cy + 32}" rx="18" ry="11" fill="url(#cheek)"/><ellipse cx="50" cy="{cy + 32}" rx="18" ry="11" fill="url(#cheek)"/>'
        o += f'<ellipse cx="{lx * 5:.0f}" cy="{cy + 28}" rx="7" ry="5" fill="{SKIN_D}"/>'
        o += mouth(lx * 5, cy + 46, 16, MOUTH.get(expr, "smile"), sing)
    else:  # جانبي ينظر نحو +x
        if girl:
            o += f'<ellipse cx="-70" cy="{cy + 10}" rx="30" ry="46" fill="{hair}"/>'
        o += f'<ellipse cx="4" cy="{cy}" rx="80" ry="80" fill="{SKIN}"/>'
        o += f'<path d="M78,{cy - 6} q16,10 2,22 z" fill="{SKIN}"/>'
        o += f'<ellipse cx="-14" cy="{cy + 8}" rx="15" ry="20" fill="{SKIN_D}"/>' if not girl else ""
        o += (f'<path d="M-76,{cy + 20} Q-96,{cy - 70} -10,{cy - 90} Q64,{cy - 100} 84,{cy - 24} Q56,{cy - 52} 34,{cy - 44} '
              f'Q20,{cy - 60} -6,{cy - 50} Q-20,{cy - 30} -40,{cy - 24} Q-54,{cy - 6} -76,{cy + 20} Z" fill="{hair}"/>')
        if girl:
            o += f'<path d="M-40,{cy - 80} l-24,-20 l2,30 z M-40,{cy - 80} l14,-26 l-28,4 z" fill="{bow}"/>'
        else:
            o += f'<path d="M-2,{cy - 90} q14,-26 30,-10" fill="none" stroke="{hair}" stroke-width="9" stroke-linecap="round"/>'
        o += eye(46, cy + 4, 14, (max(0.4, lx), ly), blink, expr == "happy")
        o += brows(46, cy - 24, 0, expr, hair, side=True)
        o += f'<ellipse cx="34" cy="{cy + 32}" rx="16" ry="10" fill="url(#cheek)"/>'
        o += mouth(62, cy + 44, 12, MOUTH.get(expr, "smile"), sing)
    return o


def head_mother(view, expr, look, blink, sing, scarf="#F2E6D0"):
    lg("mscarf", [(0, scarf), (1, mixc(scarf, "#8A6A50", 0.35))])
    rg("cheekm", "#E07A6A", 0.45)
    cy, o = -86, ""
    lx, ly = look
    edge = mixc(scarf, "#8A6A50", 0.5)
    if view == "front":
        o += f'<path d="M-96,{cy + 10} Q-100,{cy - 112} 0,{cy - 116} Q100,{cy - 112} 96,{cy + 10} Q104,{cy + 112} 54,{cy + 134} L-54,{cy + 134} Q-104,{cy + 112} -96,{cy + 10} Z" fill="url(#mscarf)"/>'
        o += f'<ellipse cx="0" cy="{cy + 4}" rx="70" ry="82" fill="{SKIN}"/>'
        o += f'<path d="M-72,{cy - 10} Q-60,{cy - 80} 0,{cy - 84} Q60,{cy - 80} 72,{cy - 10} Q50,{cy - 54} 0,{cy - 56} Q-50,{cy - 54} -72,{cy - 10} Z" fill="{HAIR}"/>'
        o += f'<path d="M-82,{cy - 30} Q0,{cy - 112} 82,{cy - 30}" fill="none" stroke="{edge}" stroke-width="6"/>'
        hp = expr == "happy"
        o += eye(-26 + lx * 6, cy + 4 + ly * 4, 12, look, blink, hp) + eye(26 + lx * 6, cy + 4 + ly * 4, 12, look, blink, hp)
        o += brows(lx * 4, cy - 20, 26, expr, HAIR, 4)
        o += f'<ellipse cx="-42" cy="{cy + 30}" rx="15" ry="9" fill="url(#cheekm)"/><ellipse cx="42" cy="{cy + 30}" rx="15" ry="9" fill="url(#cheekm)"/>'
        o += f'<path d="M{lx * 4 - 4:.0f},{cy + 16} q4,14 10,10" fill="none" stroke="{SKIN_D}" stroke-width="4" stroke-linecap="round"/>'
        o += mouth(lx * 4, cy + 46, 18, MOUTH.get(expr, "smile"), sing)
    else:
        o += f'<path d="M-92,{cy + 20} Q-110,{cy - 110} 0,{cy - 118} Q88,{cy - 116} 92,{cy - 20} L70,{cy + 60} Q60,{cy + 120} 30,{cy + 136} L-70,{cy + 140} Q-110,{cy + 100} -92,{cy + 20} Z" fill="url(#mscarf)"/>'
        o += f'<path d="M-10,{cy - 76} Q66,{cy - 80} 74,{cy - 4} L80,{cy + 6} Q90,{cy + 16} 76,{cy + 22} Q74,{cy + 60} 40,{cy + 84} Q0,{cy + 90} -10,{cy + 60} Z" fill="{SKIN}"/>'
        o += f'<path d="M-30,{cy - 70} Q40,{cy - 92} 76,{cy - 30}" fill="none" stroke="{edge}" stroke-width="6"/>'
        o += f'<path d="M-16,{cy - 74} Q30,{cy - 84} 66,{cy - 44} Q30,{cy - 58} -16,{cy - 50} Z" fill="{HAIR}"/>'
        o += eye(40, cy + 2, 11, (max(0.4, lx), ly), blink, expr == "happy")
        o += brows(40, cy - 20, 0, expr, HAIR, 4, side=True)
        o += f'<ellipse cx="30" cy="{cy + 32}" rx="13" ry="8" fill="url(#cheekm)"/>'
        o += mouth(58, cy + 50, 12, MOUTH.get(expr, "smile"), sing)
    return o


# ───────── الطفل ─────────
def child(view="front", shirt="#3E7CB1", shorts="#3A3F4A", girl=False, legw=1.0, hair=HAIR, dress=None):
    r = Rig()
    lg("sh_" + shirt[1:], [(0, mixc(shirt, "#FFFFFF", 0.15)), (1, mixc(shirt, "#000000", 0.22))])
    shF = f"url(#sh_{shirt[1:]})"
    side = view == "side"
    hip = r.add("hip", "root", 0, -172)
    L1, L2 = 82, 80
    for s, nm in ((-1, "L"), (1, "R")):
        hx = (s * 6) if side else s * 18
        r.add("thigh" + nm, "hip", hx, 0)
        r.add("shin" + nm, "thigh" + nm, 0, L1)
        r.add("foot" + nm, "shin" + nm, 0, L2)
        near = (s == 1)
        zl = (4 if near else 2) if side else 4
        w = 17 * legw
        r.part("thigh" + nm, zl, cap(0, 0, 0, L1, max(w, 4.5), max(w * 0.92, 4.5), SKIN))
        if not girl:
            r.part("thigh" + nm, zl + 0.1, cap(0, 0, 0, 40, 21, 19, shorts))
        sk = 14 * max(legw, 0.5)
        r.part("shin" + nm, zl, cap(0, 0, 0, L2 - 6, max(w * 0.92, 4.5), max(w * 0.8, 4.5), SKIN) + cap(0, L2 - 30, 0, L2 - 8, sk, sk, "#F4EFE6"))
        shoe = (f'<ellipse cx="{14 if side else 6}" cy="-4" rx="{30 if side else 24}" ry="13" fill="#5A3826"/>'
                f'<ellipse cx="{6 if side else 0}" cy="-10" rx="12" ry="4" fill="#7A5236" opacity="0.7"/>')
        r.part("foot" + nm, zl + 0.2, shoe)
    r.ll = (L1, L2)
    # الحوض/الشورت
    if not girl:
        r.part("hip", 5, f'<path d="M-42,-40 L42,-40 L48,16 L6,20 L0,6 L-6,20 L-48,16 Z" fill="{shorts}"/>' if not side else
               f'<path d="M-34,-40 L36,-40 L44,18 L-36,20 Z" fill="{shorts}"/>')
    sp = r.add("spine", "hip", 0, -30)
    torso = (f'<path d="M-50,-110 Q-58,-40 -50,-10 Q0,4 50,-10 Q58,-40 50,-110 Q0,-134 -50,-110 Z" fill="{shF}"/>'
             if not side else f'<path d="M-36,-110 Q-46,-40 -40,-8 Q0,4 40,-8 Q50,-50 40,-110 Q0,-130 -36,-110 Z" fill="{shF}"/>')
    if girl:
        dc = dress or shirt
        lg("dr_" + dc[1:], [(0, mixc(dc, "#FFFFFF", 0.15)), (1, mixc(dc, "#000000", 0.25))])
        torso += f'<path d="M-46,-30 L46,-30 L{80 if not side else 66},62 Q0,76 {-80 if not side else -60},62 Z" fill="url(#dr_{dc[1:]})"/>'
    torso += (f'<path d="M-20,-124 L0,-104 L20,-124" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linejoin="round"/>' if not side else
              f'<path d="M-4,-124 L16,-108 L30,-122" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linejoin="round"/>')
    r.part("spine", 6, torso)
    nk = r.add("neck", "spine", 0 if not side else 6, -124)
    r.part("neck", 6.5, f'<rect x="-12" y="-20" width="24" height="26" fill="{SKIN_D}"/>')
    r.add("head", "neck", 0, -8)
    r.headf = lambda expr="smile", look=(0, 0), blink=0.0, sing=0.0: head_child(view, expr, look, blink, sing, girl, hair)
    U1, U2 = 62, 56
    for s, nm in ((-1, "L"), (1, "R")):
        ax = (s * 4) if side else s * 46
        r.add("uarm" + nm, "spine", ax, -108)
        r.add("farm" + nm, "uarm" + nm, 0, U1)
        r.add("hand" + nm, "farm" + nm, 0, U2)
        near = s == 1
        za = (10 if near else 3) if side else 7
        r.part("uarm" + nm, za, cap(0, 0, 0, U1, 16, 14, shF))
        r.part("farm" + nm, za, cap(0, 0, 0, U2, 12, 10, SKIN))
        r.part("hand" + nm, za + 0.1, f'<circle cx="0" cy="4" r="14" fill="{SKIN}"/>')
    r.ul = (U1, U2)
    r.kind, r.view = "child", view
    return r


# ───────── الأم ─────────
def mother(view="front", dress="#B5525C", scarf="#F2E6D0"):
    r = Rig()
    lg("md_" + dress[1:], [(0, mixc(dress, "#FFFFFF", 0.12)), (1, mixc(dress, "#000000", 0.28))])
    dF = f"url(#md_{dress[1:]})"
    side = view == "side"
    r.add("hip", "root", 0, -400)
    L1, L2 = 200, 192
    for s, nm in ((-1, "L"), (1, "R")):
        r.add("thigh" + nm, "hip", (s * 8) if side else s * 26, 0)
        r.add("shin" + nm, "thigh" + nm, 0, L1)
        r.add("foot" + nm, "shin" + nm, 0, L2)
        z = 2 if (side and s == -1) else 3
        r.part("shin" + nm, z, cap(0, L2 - 46, 0, L2 - 10, 12, 12, SKIN_D))
        r.part("foot" + nm, z + 0.1, f'<ellipse cx="{18 if side else 4}" cy="-6" rx="{34 if side else 26}" ry="13" fill="#3B2620"/>')
    r.ll = (L1, L2)
    sk = r.add("skirt", "hip", 0, 0)
    r.part("skirt", 5, "")       # يُملأ عند الرسم (يتأرجح)
    sp = r.add("spine", "hip", 0, 0)
    w = 66 if not side else 52
    r.part("spine", 6, f'<path d="M{-w},-200 Q{-w - 8},-100 {-w + 6},0 L{w - 6},0 Q{w + 8},-100 {w},-200 Q0,-222 {-w},-200 Z" fill="{dF}"/>'
           f'<path d="M{-w + 4},-4 Q0,8 {w - 4},-4" fill="none" stroke="{mixc(dress, "#000000", 0.35)}" stroke-width="10"/>')
    r.add("neck", "spine", 0 if not side else 8, -214)
    r.part("neck", 6.5, f'<rect x="-16" y="-30" width="32" height="40" fill="{SKIN_D}"/>')
    r.add("head", "neck", 0, -6)
    r.headf = lambda expr="smile", look=(0, 0), blink=0.0, sing=0.0: head_mother(view, expr, look, blink, sing, scarf)
    U1, U2 = 150, 138
    for s, nm in ((-1, "L"), (1, "R")):
        r.add("uarm" + nm, "spine", (s * 6) if side else s * 60, -186)
        r.add("farm" + nm, "uarm" + nm, 0, U1)
        r.add("hand" + nm, "farm" + nm, 0, U2)
        za = (10 if s == 1 else 3) if side else 7
        r.part("uarm" + nm, za, cap(0, 0, 0, U1, 24, 20, dF))
        r.part("farm" + nm, za, cap(0, 0, 0, U2, 19, 15, dF))
        r.part("hand" + nm, za + 0.1, f'<circle cx="0" cy="6" r="18" fill="{SKIN}"/>')
    r.ul = (U1, U2)
    r.kind, r.view, r.dF, r.dress = "mother", view, dF, dress
    return r


def skirt_svg(r, sway=0.0, kneel=0.0):
    """الفستان من الخصر إلى ما فوق الأرض بقليل؛ sway تأرجح الحافة مع المشي."""
    side = r.view == "side"
    hw = 124 if not side else 104
    L = 388 - kneel * 190
    pts = [(-62 if not side else -52, 0), (-90 + sway * 0.3, L * 0.45), (-hw + sway, L), (0 + sway, L + 8), (hw + sway, L), (90 + sway * 0.3, L * 0.45), (62 if not side else 52, 0)]
    o = f'<path d="{_smooth(pts)} Z" fill="{r.dF}"/>'
    o += f'<path d="M{-hw + sway + 6},{L - 18} Q{sway},{L - 6} {hw + sway - 6},{L - 18}" fill="none" stroke="{mixc(r.dress, "#FFFFFF", 0.25)}" stroke-width="8" opacity="0.6"/>'
    return o


# ───────── الوضعيات ─────────
def finish_head(r, expr="smile", look=(0, 0), blink=0.0, sing=0.0):
    r.part("head", 9, r.headf(expr, look, blink, sing))


def set_leg_ik(r, nm, fx, fy, bend=1):
    """يضع القدم عند (fx,fy) في إحداثيات root (الأرض y=0)."""
    hx, hy = r["hip"].x + r["thigh" + nm].x, r["hip"].y + r["thigh" + nm].y
    a1, a2 = ik2(fx - hx, fy - hy, *r.ll, bend=bend)
    r["thigh" + nm].a, r["shin" + nm].a = a1, a2
    r["foot" + nm].a = -(a1 + a2)          # القدم موازية للأرض


def arm_ik(r, nm, wx, wy, bend=-1):
    """يضع يد الذراع nm عند نقطة الشاشة (wx,wy) — بعد ضبط root."""
    sx_, sy_ = r.world("uarm" + nm)
    rt = r["root"]
    dx, dy = (wx - sx_) / rt.sx, (wy - sy_) / rt.sy
    a = math.radians(r["spine"].a + r["hip"].a)
    ldx, ldy = math.cos(a) * dx + math.sin(a) * dy, -math.sin(a) * dx + math.cos(a) * dy
    a1, a2 = ik2(ldx, ldy - 6, *r.ul, bend=bend)
    r["uarm" + nm].a, r["farm" + nm].a = a1, a2


def plant(r, squat=0.0):
    """يعيد القدمين إلى الأرض بعد أي تحريك للورك؛ squat يخفض الورك بثني الركبتين (لا يرفع القدمين أبداً)."""
    r["hip"].y += squat
    for nm, s in (("L", -1), ("R", 1)):
        fx = (r["thigh" + nm].x * (1 if r.view == "front" else 0)) + (s * 4 if r.view == "front" else s * 10)
        set_leg_ik(r, nm, fx, 0, bend=(s if r.view == "front" else 1))
        r["foot" + nm].a = -(r["thigh" + nm].a + r["shin" + nm].a)


def stand(r, t=0.0, breathe=1.0):
    r["hip"].y += math.sin(t * 1.7) * 1.5 * breathe
    for nm, s in (("L", -1), ("R", 1)):
        fx = (r["thigh" + nm].x * (1 if r.view == "front" else 0)) + (s * 4 if r.view == "front" else s * 10)
        set_leg_ik(r, nm, fx, 0)
        r["uarm" + nm].a = -s * 8 if r.view == "front" else 4 * s
        r["farm" + nm].a = s * 6 if r.view == "front" else -10


def walk(r, dist, stride=None, lift=None, armamp=26, speedlean=4):
    """مشي جانبي بقدمين ثابتتين على الأرض (IK)، وذراعان تتأرجحان عكس الساقين، واهتزاز الجسم."""
    big = r.kind == "mother"
    stride = stride or (260 if big else 170)
    lift = lift if lift is not None else (30 if big else 34)
    ph = dist / stride * 2 * math.pi
    r["hip"].y += -abs(math.cos(ph)) * (6 if big else 7) + 3
    r["spine"].a = speedlean
    for nm, off, s in (("L", 0.5, -1), ("R", 0.0, 1)):
        fx, fy, _ = gait(dist, stride, off, lift)
        set_leg_ik(r, nm, fx, fy, bend=1)
        sw = math.sin(ph + (math.pi if nm == "R" else 0))
        r["uarm" + nm].a = sw * armamp
        r["farm" + nm].a = -12 - max(0, sw) * 18
    return ph


def run(r, dist, stride=None):
    big = r.kind == "mother"
    stride = stride or (300 if big else 230)
    ph = dist / stride * 2 * math.pi
    r["hip"].y += -abs(math.sin(ph)) * 22 + 6
    r["spine"].a = 10
    for nm, off in (("L", 0.5), ("R", 0.0)):
        fx, fy, _ = gait(dist, stride, off, 60, stance=0.45)
        set_leg_ik(r, nm, fx, fy - 6, bend=1)
        sw = math.sin(ph + (math.pi if nm == "R" else 0))
        r["uarm" + nm].a = sw * 55
        r["farm" + nm].a = -70
    return ph


def sit(r, seat_h=150):
    """جلوس على كرسي ارتفاعه seat_h (جانبي/أمامي)."""
    r["hip"].y = -seat_h - 18
    for nm, s in (("L", -1), ("R", 1)):
        if r.view == "side":
            r["thigh" + nm].a, r["shin" + nm].a, r["foot" + nm].a = -88, 88, 0
        else:
            r["thigh" + nm].a, r["shin" + nm].a = -s * 6, 0
            r["thigh" + nm].sy = 0.25
            r["shin" + nm].a = 0


def place(r, x, y, sc=1.0, facing=1):
    r["root"].x, r["root"].y, r["root"].sx, r["root"].sy = x, y, sc * facing, sc
    return r.render()


# ───────── الحيوانات والأدوات ─────────
goose, duck, bag = C2.goose, C2.duck, C2.bag


def cup(fill_=1.0):
    """كوب لبن واضح بمقبض (يُمسك من المقبض)."""
    o = f'<path d="M-26,-70 L26,-70 L22,0 Q0,6 -22,0 Z" fill="#3FA9F5"/>'
    o += f'<path d="M24,-56 q30,4 24,26 q-6,16 -26,12" fill="none" stroke="#3FA9F5" stroke-width="9"/>'
    o += f'<ellipse cx="0" cy="-70" rx="26" ry="7" fill="#FFFFFF"/>'
    if fill_ > 0:
        o += f'<ellipse cx="0" cy="{-70 + 60 * (1 - fill_):.0f}" rx="{24 - 3 * (1 - fill_):.0f}" ry="6" fill="#FFFDF5" stroke="#E6E0D4" stroke-width="2"/>'
    o += '<circle cx="-10" cy="-40" r="6" fill="#FFFFFF" opacity="0.7"/>'
    return o
