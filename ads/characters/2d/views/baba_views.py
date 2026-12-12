"""الأب من الجانب ومن الخلف (بالوجه والأسلوب والملابس الثابتة: شعر شبابي قصير داكن وشارب بلا لحية، قميص أزرق فاتح بياقة بيضاء،
صدرية كحلية بأزرار ذهبية، بنطال كاكي، حذاء بني) مع دورة مشي بالهيكل.
القاعدة نفسها: يُرسم من الجهة التي يمشي نحوها (يمين، يسار بالمرآة، خلف عند الابتعاد).

    python3 views/baba_views.py OUTDIR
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
HEAD_DY = 34            # مثل منصّة الأب: الرأس ينزل 34 عن إحداثياته
HIP_Y = 1062
STEP, LIFT = 90, 54
DEFS_EXTRA = """
<linearGradient id="skyD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9cbbdb"/><stop offset="1" stop-color="#7f9fc2"/></linearGradient>
<linearGradient id="khakiD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a68b5c"/><stop offset="1" stop-color="#8a7248"/></linearGradient>
<linearGradient id="skinSD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9a77d"/><stop offset="1" stop-color="#c78f63"/></linearGradient>
<filter id="ol" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="5.5" result="d"/><feFlood flood-color="#3a2416"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{B.DEFS}{DEFS_EXTRA}</defs>'
            f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def foot_path(p):
    p %= 1.0
    if p < 0.5:
        u = p / 0.5
        ang = 12 * (1 - u / 0.15) if u < 0.15 else (-20 * (u - 0.7) / 0.3 if u > 0.7 else 0.0)
        return STEP - 2 * STEP * u, 0.0, ang
    u = (p - 0.5) / 0.5
    return -STEP + 2 * STEP * (0.5 - 0.5 * math.cos(math.pi * u)), LIFT * math.sin(math.pi * u), -16 * (1 - u) + 8 * u


# ------------------------------------------------------------------ الرأس
def head_side(dy, blink=False):
    """رأس جانبي ينظر يميناً: شعر قصير بسالف أمام الأذن، حاجب كثيف، شارب، بلا لحية."""
    eye = ('<path d="M370 314 Q 388 322 406 314" fill="none" stroke-width="6"/>' if blink else
           '<ellipse cx="390" cy="312" rx="20" ry="28" fill="#fff" stroke-width="5"/>'
           '<ellipse cx="397" cy="315" rx="13" ry="19" fill="#3a2410" stroke="none"/>'
           '<ellipse cx="399" cy="317" rx="7" ry="10" fill="#1a0f08" stroke="none"/>'
           '<circle cx="403" cy="307" r="5" fill="#fff" stroke="none"/>')
    return f"""<g transform="translate(0 {dy + HEAD_DY:.1f})">
<path d="M290 160 C 390 158 440 220 444 300 Q 446 324 442 340 Q 462 352 462 370 Q 458 384 442 386 Q 442 440 414 466 Q 380 490 320 490 Q 230 488 190 440 Q 160 400 166 320 Q 176 176 290 160 Z" fill="url(#skinS)"/>
<ellipse cx="392" cy="390" rx="24" ry="14" fill="url(#cheek)" stroke="none" opacity=".7"/>
<path d="M398 398 Q 426 386 446 396 Q 438 412 408 412 Z" fill="url(#hairD)" stroke-width="4"/>
<path d="M410 434 Q 422 440 434 430" fill="none" stroke="#7a2a2a" stroke-width="6"/>
{eye}
<path d="M362 272 Q 390 258 420 268" fill="none" stroke="#2e1d12" stroke-width="11"/>
<path d="M442 262 Q 450 212 420 178 Q 390 132 318 124 Q 236 116 190 170 Q 158 206 162 282 Q 164 342 180 386 Q 196 352 206 322 Q 214 298 230 292 L 238 326 L 254 300 Q 272 272 302 264 Q 350 252 400 254 Q 424 256 442 262 Z" fill="url(#hairD)"/>
<path d="M214 186 Q 270 140 352 140 Q 406 144 432 190 M230 230 Q 290 186 370 190" fill="none" stroke="#6b4a30" stroke-width="5" opacity=".85"/>
<circle cx="256" cy="336" r="34" fill="url(#skinS)"/><path d="M246 320 Q 264 330 254 352" fill="none" stroke-width="5"/>
</g>"""


def head_back(dy):
    return f"""<g transform="translate(0 {dy + HEAD_DY:.1f})">
<path d="M168 300 Q 168 172 300 162 Q 432 172 432 300 L 432 360 Q 432 470 300 478 Q 168 470 168 360 Z" fill="url(#skinS)"/>
<path d="M178 300 Q 150 302 148 334 Q 148 366 176 376 Z" fill="url(#skinSD)"/><path d="M422 300 Q 450 302 452 334 Q 452 366 424 376 Z" fill="url(#skinSD)"/>
<path d="M164 300 Q 160 168 300 148 Q 440 168 436 300 Q 432 326 414 336 Q 410 400 382 424 Q 300 442 218 424 Q 190 400 186 336 Q 168 326 164 300 Z" fill="url(#hairD)"/>
<path d="M210 200 Q 300 160 390 200 M190 270 Q 300 230 410 270 M200 340 Q 300 310 400 340" fill="none" stroke="#6b4a30" stroke-width="5" opacity=".8"/>
</g>"""


# ------------------------------------------------------------------ الحذاء
def shoe_side(ax, ay, ang, near=True):
    fill = "#5a3a22" if near else "#46301c"
    return (f'<g transform="rotate({-ang:.1f} {ax:.1f} {ay:.1f})">'
            f'<path d="M{ax - 34} {ay - 4} Q {ax - 36} {ay - 22} {ax - 10} {ay - 22} L{ax + 24} {ay - 18} Q {ax + 80} {ay - 8} {ax + 90} {ay + 18} '
            f'Q {ax + 92} {ay + 38} {ax + 70} {ay + 40} L{ax - 24} {ay + 40} Q {ax - 38} {ay + 36} {ax - 36} {ay + 14} Z" fill="{fill}"/>'
            f'<path d="M{ax - 34} {ay + 30} H{ax + 88}" stroke="#2e1d12" stroke-width="5" opacity=".6"/></g>')


def shoe_back(x, y):
    return (f'<path d="M{x - 36} {y - 16} Q {x - 36} {y - 32} {x - 20} {y - 34} L{x + 20} {y - 34} Q {x + 36} {y - 32} {x + 36} {y - 16} '
            f'L{x + 34} {y + 26} Q {x + 32} {y + 38} {x + 20} {y + 38} L{x - 20} {y + 38} Q {x - 32} {y + 38} {x - 34} {y + 26} Z" fill="#5a3a22"/>')


# ------------------------------------------------------------------ المشي الجانبي
def side_walk(p, facing="R", blink=False):
    """p=None: وقوف جانبي (القدمان على الأرض متقاربتان، والذراعان مسدلتان). HOLD يثبّت يداً ممسكة بيد أخرى."""
    P = 0.0 if p is None else p
    L1, L2 = SK.SPECS["baba"]["leg"]
    reach = sum(SK.SPECS["baba"]["arm"])
    hx = 300
    near, far = (STAND_N if p is None else foot_path(p)), (STAND_F if p is None else foot_path(p + 0.5))
    stance = [f for f in (near, far) if f[1] == 0.0] or [near]
    hip_y = min(GROUND_ANKLE - math.sqrt(max(1.0, (0.985 * (L1 + L2)) ** 2 - f[0] ** 2)) for f in stance)
    dy = hip_y - HIP_Y
    hip = (hx, hip_y)
    sh = (hx + 6, 580 + dy)
    arms = []
    for which, ph, col, sk in (("far", P, "url(#skyD)", "url(#skinSD)"), ("near", P + 0.5, "url(#sky)", "url(#skinS)")):
        th = math.radians(24 * math.cos(2 * math.pi * ph))
        if p is None:
            th = 0.0
        tgt = (sh[0] + 0.96 * reach * math.sin(th), sh[1] + 0.96 * reach * math.cos(th))
        if which in HOLD:
            tgt = (HOLD[which][0], HOLD[which][1] + dy)
        el, wr = SK.solve(sh, tgt, *SK.SPECS["baba"]["arm"], hint=(sh[0] - 100, sh[1] + 140), label=f"ذراع جانبية {which}")
        n = math.hypot(wr[0] - el[0], wr[1] - el[1]) or 1
        ux, uy = (wr[0] - el[0]) / n, (wr[1] - el[1]) / n
        arms.append(limb(sh, el, wr, col, 60)
                    + f'<circle cx="{wr[0] + ux * 16:.1f}" cy="{wr[1] + uy * 16:.1f}" r="30" fill="{sk}" stroke-width="5"/>'
                    + f'<circle cx="{wr[0] - ux * 8:.1f}" cy="{wr[1] - uy * 8:.1f}" r="30" fill="#94b8dc" stroke-width="5"/>')
    legs = []
    for which, f, col, nr in (("far", far, "url(#khakiD)", False), ("near", near, "url(#khaki)", True)):
        ank = (hx + f[0], GROUND_ANKLE - f[1])
        kn, end = SK.solve(hip, ank, L1, L2, hint=(hx + 160, hip_y + 150), min_angle=SK.KNEE_MIN, label=f"ساق جانبية {which}")
        legs.append(limb(hip, kn, end, col, 78) + shoe_side(end[0], end[1], f[2], nr))
    torso = f"""<g transform="translate(0 {dy:.1f})">
<path d="M236 990 Q 300 978 370 990 Q 386 1050 364 1104 Q 300 1124 242 1104 Q 220 1050 236 990 Z" fill="url(#khaki)"/>
<path d="M244 556 Q 300 538 352 556 Q 374 600 378 700 L382 1010 Q 300 1026 224 1010 L226 700 Q 226 600 244 556 Z" fill="url(#navy)"/>
<path d="M346 556 Q 370 600 380 690 L368 694 Q 358 612 334 562 Z" fill="url(#sky)" stroke-width="5"/>
<g fill="#e9c46a" stroke-width="3"><circle cx="370" cy="760" r="9"/><circle cx="374" cy="840" r="9"/><circle cx="376" cy="920" r="9"/></g>
<path d="M300 820 H352" stroke="#5a6c9c" stroke-width="6"/>
<rect x="274" y="470" width="56" height="84" rx="20" fill="url(#skinS)"/>
<path d="M324 532 L358 552 L344 594 L326 560 Z" fill="#fff" stroke-width="5"/>
</g>"""
    body = arms[0] + legs[0] + legs[1] + torso + arms[1] + head_side(dy, blink)
    if facing == "L":
        body = f'<g transform="translate({W} 0) scale(-1 1)">{body}</g>'
    return body


def back_walk(p):
    sl, sr = (190, 580), (410, 580)
    (lc, le), (rc, re_) = SK.walk_arms("baba", sl, sr, p, 0.7)
    lc, le = HOLD_BACK.get("L", (lc, le))
    rc, re_ = HOLD_BACK.get("R", (rc, re_))
    bob = -abs(math.sin(2 * math.pi * p)) * 10
    L = sum(SK.SPECS["baba"]["leg"]) - 6
    l, hl = SK.walk_leg("baba", (238, GROUND_ANKLE - L), (234, GROUND_ANKLE), p, "url(#khaki)", 86, -1, lift=48)
    r, hr = SK.walk_leg("baba", (362, GROUND_ANKLE - L), (366, GROUND_ANKLE), p + 0.5, "url(#khaki)", 86, 1, lift=48)
    return l + r + shoe_back(234, 1458 - hl) + shoe_back(366, 1458 - hr) + f"""<g transform="translate(0 {bob:.1f})">
<path d="M190 1000 H410 L412 1120 Q 300 1132 188 1120 Z" fill="url(#khaki)"/>
<path d="M216 1036 H280 V1090 Q 248 1100 216 1090 Z M320 1036 H384 V1090 Q 352 1100 320 1090 Z" fill="url(#khaki)" stroke-width="5"/>
<path d="M300 1004 V1124" stroke="#8f7650" stroke-width="4"/>
{SK.arm(sl, lc, le, "url(#sky)", "url(#skinS)", w=60, cuff="#94b8dc", hand_r=31)}
{SK.arm(sr, rc, re_, "url(#sky)", "url(#skinS)", w=60, cuff="#94b8dc", hand_r=31)}
<path d="M180 560 Q 300 526 420 560 L428 1010 Q 300 1030 172 1010 Z" fill="url(#navy)"/>
<path d="M200 900 Q 300 914 400 900 L400 930 Q 300 944 200 930 Z" fill="#3a4a76" stroke-width="5"/>
<circle cx="300" cy="916" r="9" fill="#e9c46a" stroke-width="3"/>
<path d="M300 560 V1010" stroke="#33426a" stroke-width="4"/>
<path d="M258 540 Q 300 556 342 540 L340 560 Q 300 574 260 560 Z" fill="#fff" stroke-width="5"/>
<rect x="266" y="470" width="68" height="78" rx="22" fill="url(#skinS)"/>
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

    SK.CONTEXT["who"] = "بابا/جانبي"
    for i in range(8):
        add(f"side_R_{i}", side_walk(i / 8, "R"))
        add(f"side_L_{i}", side_walk(i / 8, "L"))
    add("side_R_blink", side_walk(0.25, "R", blink=True))
    SK.CONTEXT["who"] = "بابا/خلفي"
    for i in range(8):
        add(f"back_{i}", back_walk(i / 8))
    c = B.CHARS["baba"]
    hb = c["head"].format(**c["head_args"](0))
    face = B.eyes_svg(c["eyes"], "happy", "M") + B.mouth_svg(c["mouth"], "X", "happy")
    add("front", c["body"](c["g"]["standing"]) + f'<g transform="translate(0 {HEAD_DY})">{hb}{face}</g>')
    man = os.path.join(out, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(os.path.dirname(HERE), "render_svgs.js"), man], check=True)
    return SK.report("(بابا جانبي وخلفي)")


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out_baba")) else 1)
