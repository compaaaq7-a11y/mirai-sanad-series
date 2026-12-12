"""ماما من الجانب ومن الخلف (بالوجه والأسلوب والملابس الثابتة: حجاب كريمي يغطي الرأس والعنق والكتفين، فستان بنفسجي طويل
بحزام أصفر معقود من الأمام وشريط أصفر عند الذيل، أكمام بنفسجية بأساور صفراء، جوارب رمادية بنية، حذاء بني) مع دورة مشي بالهيكل.
القاعدة نفسها: تُرسم من الجهة التي تمشي نحوها (يمين، يسار بالمرآة، خلف عند الابتعاد).

    python3 views/mama_views.py OUTDIR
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
from sanad_views import limb  # noqa: E402

INK = B.INK
HOLD, HOLD_BACK = {}, {}        # يد ممسكة: جانبي {"near"/"far": هدف اليد}، خلفي {"L"/"R": (تحكّم، نهاية)}
STAND_N, STAND_F = (14.0, 0.0, 0.0), (-14.0, 0.0, 0.0)
W, H = 600, 1500
GROUND_ANKLE = 1440
STEP, LIFT = 84, 52
LEGC, LEGC_D = "#8a7464", "#6f5d50"
DEFS_EXTRA = """
<linearGradient id="purpleD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7f62a6"/><stop offset="1" stop-color="#5f4488"/></linearGradient>
<linearGradient id="skinSD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9a77d"/><stop offset="1" stop-color="#c78f63"/></linearGradient>
<filter id="ol" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="5.5" result="d"/><feFlood flood-color="#3a2416"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{B.DEFS}{DEFS_EXTRA}</defs>'
            f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def foot_path(p):
    """مثل سند لكن بخطوة أطول تناسب طول ساقيها."""
    p %= 1.0
    if p < 0.5:
        u = p / 0.5
        ang = 12 * (1 - u / 0.15) if u < 0.15 else (-20 * (u - 0.7) / 0.3 if u > 0.7 else 0.0)
        return STEP - 2 * STEP * u, 0.0, ang
    u = (p - 0.5) / 0.5
    return -STEP + 2 * STEP * (0.5 - 0.5 * math.cos(math.pi * u)), LIFT * math.sin(math.pi * u), -16 * (1 - u) + 8 * u


# ------------------------------------------------------------------ الرأس
def head_side(dy, blink=False):
    """رأس جانبي ينظر يميناً: الحجاب يلفّ الرأس ويؤطّر الوجه وينسدل على العنق والكتفين، ويظهر الوجه من الجانب."""
    eye = ('<path d="M372 336 Q 390 344 408 336" fill="none" stroke-width="6"/>' if blink else
           '<ellipse cx="390" cy="334" rx="21" ry="33" fill="#fff" stroke-width="5"/>'
           '<ellipse cx="397" cy="337" rx="14" ry="22" fill="#4a2c14" stroke="none"/>'
           '<ellipse cx="399" cy="339" rx="7" ry="11" fill="#1d120b" stroke="none"/>'
           '<circle cx="403" cy="328" r="5" fill="#fff" stroke="none"/>')
    return f"""<g transform="translate(0 {dy:.1f})">
<path d="M282 132 C 380 130 440 190 448 262 L 430 300 L 420 500 Q 440 560 424 646 Q 290 686 160 646 Q 116 560 140 440 Q 112 360 118 300 Q 130 140 282 132 Z" fill="url(#hijab)"/>
<path d="M330 206 Q 420 212 440 300 Q 446 330 444 352 Q 460 364 458 378 Q 454 390 440 392 Q 440 440 414 470 Q 384 496 342 494 Q 300 490 290 470 L 290 240 Z" fill="url(#skinS)"/>
<path d="M330 184 Q 414 188 446 262 Q 426 236 400 228 Q 350 216 318 250 Q 296 300 300 380 Q 306 452 342 496 Q 388 506 422 488 Q 416 520 378 530 Q 300 528 276 472 Q 260 380 268 290 Q 282 206 330 184 Z" fill="url(#hijab)"/>
<path d="M180 250 Q 220 200 280 190 M160 360 Q 200 460 250 520 M330 560 Q 370 590 410 580 M190 600 Q 260 640 330 636" fill="none" stroke="#c9a888" stroke-width="5" opacity=".8"/>
<ellipse cx="384" cy="406" rx="26" ry="16" fill="url(#cheek)" stroke="none"/>
<path d="M410 438 Q 422 446 434 434" fill="none" stroke="#a8404f" stroke-width="6"/>
{eye}
<path d="M372 310 L360 302 M376 302 L368 290" fill="none" stroke-width="4"/>
<path d="M370 286 Q 392 276 414 284" fill="none" stroke="#4e3220" stroke-width="6"/>
</g>"""


def head_back(dy):
    return f"""<g transform="translate(0 {dy:.1f})">
<path d="M160 420 Q 150 560 176 630 Q 300 668 424 630 Q 450 560 440 420 Z" fill="url(#hijab)"/>
<path d="M200 560 Q 300 600 400 560" fill="none" stroke="#c9a888" stroke-width="5" opacity=".8"/>
<ellipse cx="300" cy="318" rx="168" ry="186" fill="url(#hijab)"/>
<path d="M210 220 Q 300 160 390 220 M160 300 Q 190 420 300 520 M440 300 Q 410 420 300 520 M300 140 Q 290 300 300 500" fill="none" stroke="#c9a888" stroke-width="5" opacity=".8"/>
</g>"""


# ------------------------------------------------------------------ الحذاء
def shoe_side(ax, ay, ang, near=True):
    fill = "#7a3b2e" if near else "#5e2c22"
    return (f'<g transform="rotate({-ang:.1f} {ax:.1f} {ay:.1f})">'
            f'<path d="M{ax - 26} {ay - 4} Q {ax - 28} {ay - 18} {ax - 8} {ay - 18} L{ax + 20} {ay - 14} Q {ax + 62} {ay - 6} {ax + 70} {ay + 16} '
            f'Q {ax + 72} {ay + 32} {ax + 54} {ay + 34} L{ax - 18} {ay + 34} Q {ax - 30} {ay + 30} {ax - 28} {ay + 12} Z" fill="{fill}"/></g>')


def shoe_back(x, y):
    return (f'<path d="M{x - 28} {y - 14} Q {x - 28} {y - 28} {x - 14} {y - 30} L{x + 14} {y - 30} Q {x + 28} {y - 28} {x + 28} {y - 14} '
            f'L{x + 26} {y + 22} Q {x + 24} {y + 32} {x + 14} {y + 32} L{x - 14} {y + 32} Q {x - 24} {y + 32} {x - 26} {y + 22} Z" fill="#7a3b2e"/>')


# ------------------------------------------------------------------ المشي الجانبي
def side_walk(p, facing="R", blink=False):
    """p=None: وقوف جانبي (القدمان على الأرض متقاربتان، والذراعان مسدلتان). HOLD يثبّت يداً ممسكة بيد أخرى."""
    P = 0.0 if p is None else p
    L1, L2 = SK.SPECS["mama"]["leg"]
    reach = sum(SK.SPECS["mama"]["arm"])
    hx = 300
    near, far = (STAND_N if p is None else foot_path(p)), (STAND_F if p is None else foot_path(p + 0.5))
    stance = [f for f in (near, far) if f[1] == 0.0] or [near]
    hip_y = min(GROUND_ANKLE - math.sqrt(max(1.0, (0.985 * (L1 + L2)) ** 2 - f[0] ** 2)) for f in stance)
    dy = hip_y - 1078
    hip = (hx, hip_y)
    sh = (hx + 6, 600 + dy)
    arms = []
    for which, ph, col in (("far", P, "url(#purpleD)"), ("near", P + 0.5, "url(#purple)")):
        th = math.radians(20 * math.cos(2 * math.pi * ph))
        if p is None:
            th = 0.0
        tgt = (sh[0] + 0.96 * reach * math.sin(th), sh[1] + 0.96 * reach * math.cos(th))
        if which in HOLD:
            tgt = (HOLD[which][0], HOLD[which][1] + dy)
        el, wr = SK.solve(sh, tgt, *SK.SPECS["mama"]["arm"], hint=(sh[0] - 100, sh[1] + 140), label=f"ذراع جانبية {which}")
        n = math.hypot(wr[0] - el[0], wr[1] - el[1]) or 1
        ux, uy = (wr[0] - el[0]) / n, (wr[1] - el[1]) / n
        sk = "url(#skinSD)" if which == "far" else "url(#skinS)"
        arms.append(limb(sh, el, wr, col, 58)
                    + f'<circle cx="{wr[0] + ux * 16:.1f}" cy="{wr[1] + uy * 16:.1f}" r="29" fill="{sk}" stroke-width="5"/>'
                    + f'<circle cx="{wr[0] - ux * 8:.1f}" cy="{wr[1] - uy * 8:.1f}" r="29" fill="#e9c46a" stroke-width="5"/>')
    legs = []
    for which, f, col, nr in (("far", far, LEGC_D, False), ("near", near, LEGC, True)):
        ank = (hx + f[0], GROUND_ANKLE - f[1])
        kn, end = SK.solve(hip, ank, L1, L2, hint=(hx + 160, hip_y + 150), min_angle=SK.KNEE_MIN, label=f"ساق جانبية {which}")
        legs.append(limb(hip, kn, end, col, 36) + shoe_side(end[0], end[1], f[2], nr))
    # الذيل يتأرجح قليلاً مع الخطوة
    sw = 10 * math.sin(2 * math.pi * P)
    dress = f"""<g transform="translate(0 {dy:.1f})">
<path d="M258 582 Q 300 568 346 582 Q 362 640 368 700 L{412 + sw:.1f} 1310 Q {300 + sw:.1f} 1336 {188 + sw:.1f} 1310 L234 700 Q 238 624 258 582 Z" fill="url(#purple)"/>
<path d="M276 720 Q 290 1000 {270 + sw:.1f} 1310 M332 720 Q 340 1000 {356 + sw:.1f} 1310" fill="none" stroke="#6b4d93" stroke-width="5" opacity=".7"/>
<path d="M{192 + sw:.1f} 1288 Q {300 + sw:.1f} 1312 {408 + sw:.1f} 1288" fill="none" stroke="#e9c46a" stroke-width="12"/>
<path d="M238 820 Q 300 832 366 820 L370 862 Q 300 874 234 862 Z" fill="#e9c46a" stroke-width="6"/>
<path d="M368 846 l14 72 M368 846 l34 62" stroke="#e9c46a" stroke-width="16"/><circle cx="370" cy="846" r="14" fill="#e9c46a" stroke-width="5"/>
</g>"""
    # الساقان لا تظهران إلا تحت ذيل الفستان الطويل
    clip = f'<clipPath id="belowHem"><rect x="0" y="{1300 + dy:.1f}" width="{W}" height="400"/></clipPath>'
    body = arms[0] + clip + f'<g clip-path="url(#belowHem)">{legs[0]}{legs[1]}</g>' + dress + arms[1] + head_side(dy, blink)
    if facing == "L":
        body = f'<g transform="translate({W} 0) scale(-1 1)">{body}</g>'
    return body


def back_walk(p):
    sl, sr = (206, 600), (394, 600)
    (lc, le), (rc, re_) = SK.walk_arms("mama", sl, sr, p, 0.55)
    lc, le = HOLD_BACK.get("L", (lc, le))
    rc, re_ = HOLD_BACK.get("R", (rc, re_))
    bob = -abs(math.sin(2 * math.pi * p)) * 10
    L = sum(SK.SPECS["mama"]["leg"]) - 16
    l, hl = SK.walk_leg("mama", (258, GROUND_ANKLE - L), (258, GROUND_ANKLE), p, LEGC, 36, -1, lift=46)
    r, hr = SK.walk_leg("mama", (342, GROUND_ANKLE - L), (342, GROUND_ANKLE), p + 0.5, LEGC, 36, 1, lift=46)
    return l + r + shoe_back(258, 1456 - hl) + shoe_back(342, 1456 - hr) + f"""<g transform="translate(0 {bob:.1f})">
{SK.arm(sl, lc, le, "url(#purple)", "url(#skinS)", w=58, cuff="#e9c46a", hand_r=30)}
{SK.arm(sr, rc, re_, "url(#purple)", "url(#skinS)", w=58, cuff="#e9c46a", hand_r=30)}
<path d="M196 590 Q 300 556 404 590 L470 1320 Q 300 1350 130 1320 Z" fill="url(#purple)"/>
<path d="M240 700 Q 252 1000 236 1320 M360 700 Q 348 1000 364 1320" fill="none" stroke="#6b4d93" stroke-width="5" opacity=".7"/>
<path d="M134 1296 Q 300 1326 466 1296" fill="none" stroke="#e9c46a" stroke-width="12"/>
<path d="M176 820 Q 300 836 424 820 L428 862 Q 300 878 172 862 Z" fill="#e9c46a" stroke-width="6"/>
{head_back(0)}
</g>"""


def main(out):
    os.makedirs(out, exist_ok=True)
    jobs = []

    def add(name, body):
        sp = os.path.join(out, name + ".svg")
        with open(sp, "w", encoding="utf-8") as f:
            f.write(svg(f'<g filter="url(#ol)">{body}</g>'))
        jobs.append({"svg": sp, "png": os.path.join(out, name + ".png"), "w": W, "h": H})

    SK.CONTEXT["who"] = "ماما/جانبي"
    for i in range(8):
        add(f"side_R_{i}", side_walk(i / 8, "R"))
        add(f"side_L_{i}", side_walk(i / 8, "L"))
    add("side_R_blink", side_walk(0.25, "R", blink=True))
    SK.CONTEXT["who"] = "ماما/خلفي"
    for i in range(8):
        add(f"back_{i}", back_walk(i / 8))
    c = B.CHARS["mama"]
    hb = c["head"].format(**c["head_args"](0))
    face = B.eyes_svg(c["eyes"], "happy", "M") + B.mouth_svg(c["mouth"], "X", "happy")
    add("front", c["body"](c["g"]["standing"]) + hb + face)
    man = os.path.join(out, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(os.path.dirname(HERE), "render_svgs.js"), man], check=True)
    return SK.report("(ماما جانبي وخلفي)")


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out_mama")) else 1)
