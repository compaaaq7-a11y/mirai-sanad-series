"""سند من الجانب ومن الخلف (بنفس الوجه والأسلوب والملابس الثابتة: هودي فيروزي وجينز وحذاء أبيض)، مع دورة مشي بالهيكل.

قاعدة المستخدم (12 ديسمبر 2026): الشخصية الماشية تُرسم من الجهة التي تمشي نحوها.
- جانبي يمين: نرى جهته اليسرى (النجمة على صدره ظاهرة). جانبي يسار: مرآة الرسم بلا نجمة (النجمة على الجهة البعيدة).
- خلفي: مؤخرة الرأس بالشعر، الأذنان، القبعة على الظهر، جيبا الجينز الخلفيان، وكعبا الحذاء.
المشي الجانبي: القدم على الأرض ترجع للخلف ثم تتأرجح للأمام مرفوعة والركبة تنثني للأمام، والذراعان عكس الساقين،
وارتفاع الورك محسوب من الساق الواقفة (ينخفض عند التقاء القدمين بالأرض ويرتفع حين تمرّ الساق).

    python3 views/sanad_views.py OUTDIR
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import build_2d as B  # noqa: E402
import skeleton2d as SK  # noqa: E402
import hair_modern as HM  # noqa: E402
MODERN = True   # الشعر الشبابي الحديث

W, H = 520, 1060
INK = B.INK
HOLD, HOLD_BACK = {}, {}        # يد ممسكة: جانبي {"near"/"far": هدف اليد}، خلفي {"L"/"R": (تحكّم، نهاية)}
STAND_N, STAND_F = (14.0, 0.0, 0.0), (-14.0, 0.0, 0.0)
GROUND_ANKLE = 985
DEFS_EXTRA = """
<linearGradient id="tealD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f9284"/><stop offset="1" stop-color="#1c6e64"/></linearGradient>
<linearGradient id="jeansD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b5779"/><stop offset="1" stop-color="#2a405a"/></linearGradient>
<linearGradient id="skinSD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9a77d"/><stop offset="1" stop-color="#c78f63"/></linearGradient>
<filter id="ol" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="5.5" result="d"/><feFlood flood-color="#3a2416"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{B.DEFS}{DEFS_EXTRA}</defs>'
            f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def limb(p0, p1, p2, color, w):
    d = f"M{p0[0]:.1f} {p0[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}"
    return SK.stroke(d, color, w)


# ------------------------------------------------------------------ الرأس
OLD_SIDE = """<path d="M392 214 Q 384 168 340 146 Q 300 106 238 116 Q 186 112 150 152 Q 102 186 98 262 Q 92 330 132 380 Q 150 340 156 304 Q 170 284 186 276 Q 210 262 236 272 Q 252 246 282 244 Q 296 222 324 222 Q 340 206 360 214 Q 378 200 392 214 Z" fill="url(#hairS)"/>
<path d="M180 160 q 22 -22 46 -8 M252 132 q 26 -16 50 0 M318 160 q 24 -10 40 12 M140 230 q 14 -20 38 -14 M206 214 q 20 -14 40 0 M276 196 q 20 -12 38 2 M132 300 q 10 -18 30 -16" fill="none" stroke="#a8784e" stroke-width="5" opacity=".8"/>
"""


def head_side(dy, blink=False):
    """رأس جانبي ينظر يميناً: الجمجمة، الأنف الصغير، أذن واحدة، عين واحدة كبيرة بنفس عيني الرسم الأمامي، والشعر المجعّد."""
    eye = ('<path d="M316 300 Q 340 310 364 300" fill="none" stroke-width="7"/>' if blink else
           '<ellipse cx="342" cy="300" rx="27" ry="45" fill="#fff" stroke-width="6"/>'
           '<ellipse cx="352" cy="304" rx="19" ry="29" fill="#5a3418" stroke="none"/>'
           '<ellipse cx="355" cy="306" rx="10" ry="15" fill="#1d120b" stroke="none"/>'
           '<circle cx="360" cy="292" r="7" fill="#fff" stroke="none"/><circle cx="348" cy="318" r="3.5" fill="#fff" stroke="none"/>')
    ear = '<circle cx="214" cy="312" r="38" fill="url(#skinS)"/><path d="M204 296 Q 222 306 212 330" fill="none" stroke-width="5"/>'
    hair = (HM.SIDE + ear) if MODERN else OLD_SIDE
    return f"""<g transform="translate(0 {dy:.1f})">
<path d="M248 122 C 340 118 404 180 408 268 Q 410 300 404 318 Q 420 332 418 346 Q 414 360 398 362 Q 396 404 372 432 Q 340 462 278 462 Q 190 462 130 404 Q 92 350 100 270 Q 116 140 248 122 Z" fill="url(#skinS)"/>
<ellipse cx="330" cy="376" rx="34" ry="20" fill="url(#cheek)" stroke="none"/>
<path d="M356 402 Q 372 410 388 398" fill="none" stroke-width="6"/>
<circle cx="214" cy="312" r="38" fill="url(#skinS)"/><path d="M204 296 Q 222 306 212 330" fill="none" stroke-width="5"/>
{eye}
<path d="M318 244 Q 344 230 372 242" fill="none" stroke-width="9"/>
{hair}</g>"""


OLD_BACK = """<path d="M104 300 Q 96 160 170 122 Q 210 96 260 100 Q 312 96 352 122 Q 426 160 416 300 Q 410 370 382 402 Q 360 380 330 388 Q 296 372 260 386 Q 224 372 190 388 Q 160 380 138 402 Q 110 370 104 300 Z" fill="url(#hairS)"/>
<path d="M150 170 q 22 -22 46 -8 M224 130 q 26 -18 52 -2 M290 140 q 28 -16 54 4 M330 190 q 24 -6 38 18 M130 250 q 20 -14 40 0 M200 220 q 22 -16 44 0 M270 230 q 20 -14 40 2 M340 260 q 20 -10 36 6 M170 320 q 20 -12 40 0 M250 310 q 20 -14 40 0 M320 330 q 18 -10 34 4" fill="none" stroke="#a8784e" stroke-width="5" opacity=".8"/>
"""


def head_back(dy):
    hair = HM.BACK if MODERN else OLD_BACK
    """مؤخرة الرأس: شعر يغطي الرأس كله إلا القفا، والأذنان على الجانبين."""
    return f"""<g transform="translate(0 {dy:.1f})">
<path d="M118 262 Q 84 264 82 300 Q 82 336 116 346 Z" fill="url(#skinSD)"/><path d="M402 262 Q 436 264 438 300 Q 438 336 404 346 Z" fill="url(#skinSD)"/>
<ellipse cx="260" cy="291" rx="160" ry="172" fill="url(#skinS)"/>
{hair}</g>"""


# ------------------------------------------------------------------ الحذاء
def shoe_side(ax, ay, ang, near=True):
    """حذاء أبيض جانبي مقدّمته نحو اليمين، يدور حول الكاحل (ang بالدرجات، موجب = مقدّمة لأعلى)."""
    st = "#f08a3c" if near else "#c9733a"
    fill = "#fff" if near else "#e2ddd6"
    return (f'<g transform="rotate({-ang:.1f} {ax:.1f} {ay:.1f})">'
            f'<path d="M{ax - 34} {ay - 14} Q {ax - 34} {ay - 30} {ax - 10} {ay - 30} L{ax + 20} {ay - 28} Q {ax + 74} {ay - 18} {ax + 82} {ay + 14} '
            f'Q {ax + 84} {ay + 36} {ax + 64} {ay + 38} L{ax - 26} {ay + 38} Q {ax - 40} {ay + 34} {ax - 38} {ay + 10} Z" fill="{fill}"/>'
            f'<path d="M{ax - 36} {ay + 26} H{ax + 80}" stroke="{st}" stroke-width="7"/></g>')


def shoe_back(x, y):
    return (f'<path d="M{x - 34} {y - 22} Q {x - 34} {y - 36} {x - 18} {y - 38} L{x + 18} {y - 38} Q {x + 34} {y - 36} {x + 34} {y - 22} '
            f'L{x + 32} {y + 30} Q {x + 30} {y + 40} {x + 18} {y + 40} L{x - 18} {y + 40} Q {x - 30} {y + 40} {x - 32} {y + 30} Z" fill="#fff"/>'
            f'<path d="M{x - 33} {y + 22} H{x + 33}" stroke="#f08a3c" stroke-width="7"/>')


# ------------------------------------------------------------------ دورة المشي الجانبية
STEP = 58           # نصف طول الخطوة أمام الورك وخلفه
LIFT = 46


def foot_path(p):
    """موضع الكاحل نسبةً للورك وزاوية القدم في طور p: [0،0.5) على الأرض ترجع للخلف، [0.5،1) تتأرجح للأمام مرفوعة."""
    p %= 1.0
    if p < 0.5:
        u = p / 0.5
        x = STEP - 2 * STEP * u
        ang = 14 * (1 - u / 0.15) if u < 0.15 else (-24 * (u - 0.7) / 0.3 if u > 0.7 else 0.0)   # كعب ثم استواء ثم رفع الكعب
        return x, 0.0, ang
    u = (p - 0.5) / 0.5
    x = -STEP + 2 * STEP * (0.5 - 0.5 * math.cos(math.pi * u))
    return x, LIFT * math.sin(math.pi * u), -18 * (1 - u) + 10 * u


def side_walk(p, facing="R", blink=False):
    """p=None: وقوف جانبي (القدمان على الأرض متقاربتان، والذراعان مسدلتان). HOLD يثبّت يداً ممسكة بيد أخرى."""
    P = 0.0 if p is None else p
    L1, L2 = SK.SPECS["sanad"]["leg"]
    reach = sum(SK.SPECS["sanad"]["arm"])
    hx = 262
    near = (STAND_N if p is None else foot_path(p))
    far = (STAND_F if p is None else foot_path(p + 0.5))
    # ارتفاع الورك: أعلى موضع تسمح به الساق الواقفة (الأقرب إلى الأرض) بطولها الحقيقي
    stance = [f for f in (near, far) if f[1] == 0.0] or [near]
    hip_y = min(GROUND_ANKLE - math.sqrt(max(1.0, (0.985 * (L1 + L2)) ** 2 - f[0] ** 2)) for f in stance)
    dy = hip_y - 795
    hip = (hx, hip_y)
    sh = (hx + 6, 520 + dy)
    out = []
    # الذراع البعيدة (خلف الجسم، أغمق) — تتأرجح مع الساق القريبة
    for which, ph, col, sk in (("far", P, "url(#tealD)", "url(#skinSD)"), ("near", P + 0.5, "url(#teal)", "url(#skinS)")):
        fwd = math.cos(2 * math.pi * ph)                    # +1 أمام
        th = math.radians(26 * fwd)
        if p is None:
            th = 0.0
        tgt = (sh[0] + 0.96 * reach * math.sin(th), sh[1] + 0.96 * reach * math.cos(th))
        if which in HOLD:
            tgt = (HOLD[which][0], HOLD[which][1] + dy)
        el, wr = SK.solve(sh, tgt, *SK.SPECS["sanad"]["arm"], hint=(sh[0] - 80, sh[1] + 90), label=f"ذراع جانبية {which}")
        n = math.hypot(wr[0] - el[0], wr[1] - el[1]) or 1
        hand = (wr[0] + (wr[0] - el[0]) / n * 15, wr[1] + (wr[1] - el[1]) / n * 15)
        arm = limb(sh, el, wr, col, 52) + f'<circle cx="{hand[0]:.1f}" cy="{hand[1]:.1f}" r="27" fill="{sk}" stroke-width="5"/>'
        cuff = f'<circle cx="{wr[0] - (wr[0] - el[0]) / n * 8:.1f}" cy="{wr[1] - (wr[1] - el[1]) / n * 8:.1f}" r="27" fill="#1f7268" stroke-width="5"/>'
        out.append(arm + cuff)
    arm_far, arm_near = out
    legs = []
    for which, f, col in (("far", far, "url(#jeansD)"), ("near", near, "url(#jeans)")):
        ank = (hx + f[0], GROUND_ANKLE - f[1])
        kn, end = SK.solve(hip, ank, L1, L2, hint=(hx + 120, hip_y + 100), min_angle=SK.KNEE_MIN, label=f"ساق جانبية {which}")
        legs.append(limb(hip, kn, end, col, 66) + shoe_side(end[0], end[1], f[2], which == "near"))
    torso = f"""<g transform="translate(0 {dy:.1f})">
<path d="M232 700 Q 228 640 236 600 L300 600 Q 314 650 312 720 Q 300 800 262 806 Q 218 800 214 740 Z" fill="url(#jeans)"/>
<path d="M196 476 Q 172 488 176 530 Q 182 560 208 566 L214 500 Z" fill="#1f7268"/>
<path d="M206 478 Q 262 458 318 476 Q 338 560 342 640 L346 716 Q 270 734 194 716 L196 610 Q 194 520 206 478 Z" fill="url(#teal)"/>
<path d="M206 478 Q 262 458 318 476 Q 338 560 342 640 L346 716 Q 270 734 194 716 L196 610 Q 194 520 206 478 Z" fill="url(#knitT)" stroke="none"/>
<path d="M196 700 Q 270 718 346 700" fill="none" stroke="#1f7268" stroke-width="12"/>
<path d="M286 612 Q 320 606 340 612 L344 690 Q 314 698 282 690 Z" fill="#2c9a8c" stroke-width="5"/>
{'<path d="M300 545 l8 -16 l8 16 l17 2 l-13 11 l4 17 l-16 -9 l-16 9 l4 -17 l-13 -11 Z" fill="#ffd25a" stroke-width="3"/>' if facing == "R" else ''}
<rect x="232" y="428" width="56" height="62" rx="20" fill="url(#skinS)"/>
</g>"""
    body = arm_far + legs[0] + torso + legs[1] + arm_near + head_side(dy, blink)
    if facing == "L":
        body = f'<g transform="translate({W} 0) scale(-1 1)">{body}</g>'
    return body


def back_walk(p):
    """من الخلف: دورة المشي الأمامية نفسها (رفع القدم وثني الركبة) مع كعبَي الحذاء، والذراعان عكس الساقين."""
    sl, sr = (172, 520), (348, 520)
    arms = SK.walk_arms("sanad", sl, sr, p)
    bob = -abs(math.sin(2 * math.pi * p)) * 9
    s = ""
    hl = hr = 0
    if p is not None:
        l, hl = SK.walk_leg("sanad", (214, 786), (212, 985), p, "url(#jeans)", 66, -1)
        r, hr = SK.walk_leg("sanad", (306, 786), (308, 985), p + 0.5, "url(#jeans)", 66, 1)
        s += l + r
    s += shoe_back(212, 1010 - hl) + shoe_back(308, 1010 - hr)
    (lc, le), (rc, re_) = arms
    lc, le = HOLD_BACK.get("L", (lc, le))
    rc, re_ = HOLD_BACK.get("R", (rc, re_))
    s += f"""<g transform="translate(0 {bob:.1f})">
<path d="M175 700 H345 L348 800 H172 Z" fill="url(#jeans)"/>
<path d="M196 728 H244 V778 Q 220 788 196 778 Z M276 728 H324 V778 Q 300 788 276 778 Z" fill="url(#jeans)" stroke-width="5"/>
<path d="M260 712 V800" stroke="#2a4260" stroke-width="4"/>
{SK.arm(sl, lc, le, "url(#teal)", "url(#skinS)", cuff="#1f7268")}
{SK.arm(sr, rc, re_, "url(#teal)", "url(#skinS)", cuff="#1f7268")}
<path d="M150 488 Q 260 458 370 488 L378 718 Q 260 738 142 718 Z" fill="url(#teal)"/>
<path d="M150 488 Q 260 458 370 488 L378 718 Q 260 738 142 718 Z" fill="url(#knitT)" stroke="none"/>
<path d="M146 698 Q 260 718 374 698" fill="none" stroke="#1f7268" stroke-width="12"/>
<path d="M196 476 Q 260 452 324 476 Q 334 540 300 580 Q 260 600 220 580 Q 186 540 196 476 Z" fill="#1f7268"/>
<path d="M214 492 Q 260 476 306 492 Q 310 540 286 562 Q 260 574 234 562 Q 210 540 214 492 Z" fill="#2c9a8c" stroke-width="5"/>
<rect x="230" y="428" width="60" height="62" rx="20" fill="url(#skinS)"/>
{head_back(0)}
</g>"""
    return s


def main(out):
    os.makedirs(out, exist_ok=True)
    jobs = []

    def add(name, body):
        sp = os.path.join(out, name + ".svg")
        with open(sp, "w", encoding="utf-8") as f:
            f.write(svg(f'<g filter="url(#ol)">{body}</g>'))
        jobs.append({"svg": sp, "png": os.path.join(out, name + ".png"), "w": W, "h": H})

    SK.CONTEXT["who"] = "سند/جانبي"
    for i in range(8):
        add(f"side_R_{i}", side_walk(i / 8, "R"))
        add(f"side_L_{i}", side_walk(i / 8, "L"))
    add("side_R_blink", side_walk(0.25, "R", blink=True))
    # أمامي: الرسم الرسمي نفسه مع الشعر الجديد (للمقارنة بالقديم)
    c = B.CHARS["sanad"]
    for tag, modern in (("front_old", False), ("front_new", True)):
        hb = c["head"].format(**c["head_args"](0))
        if modern:
            a = hb.index('<g transform="translate('); b = hb.index("</g>", a) + 4
            hb = hb[:a] + HM.FRONT.format(hx=0) + hb[b:]
        face = B.eyes_svg(c["eyes"], "happy", "M") + B.mouth_svg(c["mouth"], "X", "happy")
        add(tag, c["body"](c["g"]["standing"]) + f'<g transform="{c["T"]}">{hb}{face}</g>')
    SK.CONTEXT["who"] = "سند/خلفي"
    for i in range(8):
        add(f"back_{i}", back_walk(i / 8))
    man = os.path.join(out, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(os.path.dirname(HERE), "render_svgs.js"), man], check=True)
    return SK.report("(سند جانبي وخلفي)")


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")) else 1)
