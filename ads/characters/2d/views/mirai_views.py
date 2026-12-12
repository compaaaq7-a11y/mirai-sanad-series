"""ميراي من الجانب ومن الخلف (بالوجه والأسلوب والملابس الثابتة: فستان مرجاني منقّط بياقة بيضاء، أكمام بيضاء بأساور مرجانية،
جوارب خردلية، حذاء أحمر بشريط أبيض، شعر مجعّد بخصلتين جانبيتين وربطتين من حبّتين صفراوين، وقرطان ذهبيان) مع دورة مشي بالهيكل.
القاعدة نفسها: تُرسم من الجهة التي تمشي نحوها (يمين، يسار بالمرآة، خلف عند الابتعاد).

    python3 views/mirai_views.py OUTDIR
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
from sanad_views import W, H, GROUND_ANKLE, limb, foot_path  # noqa: E402

INK = B.INK
HOLD, HOLD_BACK = {}, {}        # يد ممسكة: جانبي {"near"/"far": هدف اليد}، خلفي {"L"/"R": (تحكّم، نهاية)}
STAND_N, STAND_F = (14.0, 0.0, 0.0), (-14.0, 0.0, 0.0)
TIGHTS, TIGHTS_D = "#e9c46a", "#c9a449"
DEFS_EXTRA = """
<linearGradient id="whiteD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2dcd2"/><stop offset="1" stop-color="#cfc7bb"/></linearGradient>
<linearGradient id="skinMD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ecc6ad"/><stop offset="1" stop-color="#ddb093"/></linearGradient>
<filter id="ol" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="5.5" result="d"/><feFlood flood-color="#3a2416"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{B.DEFS}{DEFS_EXTRA}</defs>'
            f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


BOBBLES = ('<g fill="#e8d83a" stroke-width="4"><circle cx="{a}" cy="{b}" r="12"/><circle cx="{c}" cy="{d}" r="12"/></g>'
           '<g fill="#fff8b0" stroke="none"><circle cx="{a2}" cy="{b2}" r="4"/><circle cx="{c2}" cy="{d2}" r="4"/></g>')


def bobbles(a, b, c, d):
    return BOBBLES.format(a=a, b=b, c=c, d=d, a2=a - 4, b2=b - 4, c2=c - 4, d2=d - 4)


# ------------------------------------------------------------------ الرأس
def head_side(dy, blink=False):
    """رأس جانبي ينظر يميناً: الخصلة المجعّدة القريبة تتدلّى خلف الأذن من الربطة، والغرّة فوق الجبين، وقرط ذهبي."""
    eye = ('<path d="M318 318 Q 342 328 366 318" fill="none" stroke-width="7"/>' if blink else
           '<ellipse cx="344" cy="318" rx="28" ry="46" fill="#fff" stroke-width="6"/>'
           '<ellipse cx="354" cy="322" rx="20" ry="30" fill="#5a3418" stroke="none"/>'
           '<ellipse cx="357" cy="324" rx="10" ry="15" fill="#1d120b" stroke="none"/>'
           '<circle cx="362" cy="310" r="7" fill="#fff" stroke="none"/><circle cx="350" cy="336" r="3.5" fill="#fff" stroke="none"/>')
    return f"""<g transform="translate(0 {dy:.1f})">
<path d="M252 146 C 342 142 404 200 408 286 Q 410 316 406 332 Q 420 344 418 358 Q 414 372 400 374 Q 398 414 374 442 Q 342 470 280 470 Q 198 470 142 416 Q 104 364 110 286 Q 124 152 252 146 Z" fill="url(#skinM)"/>
<ellipse cx="334" cy="390" rx="36" ry="22" fill="url(#cheek)" stroke="none"/>
<path d="M364 414 Q 378 422 392 410" fill="none" stroke="#9a2a3a" stroke-width="6"/>
{eye}
<path d="M318 290 L302 282 M322 280 L312 266" fill="none" stroke-width="5"/>
<path d="M324 258 Q 348 246 374 256" fill="none" stroke="#6e4628" stroke-width="7"/>
<path d="M398 238 Q 394 168 332 140 Q 282 118 228 124 Q 160 132 126 180 Q 100 222 106 290 Q 110 318 122 340 Q 136 300 158 284 Q 182 266 206 260 Q 244 250 274 246 Q 300 236 326 226 Q 346 240 368 236 Q 386 234 398 238 Z" fill="url(#hairM)"/>
<path d="M170 162 q 20 -16 44 -6 M240 142 q 24 -12 46 2 M304 158 q 22 -8 38 10 M340 222 q -6 -14 6 -24" fill="none" stroke="#6e4628" stroke-width="6"/>
<path d="M148 214 Q 106 222 98 272 Q 78 312 102 352 Q 86 402 116 434 Q 130 402 148 394 Q 142 432 168 456 Q 178 422 190 402 Q 206 352 196 302 Q 214 252 188 222 Z" fill="url(#hairM)"/>
<path d="M110 290 q -14 16 -2 34 M104 372 q -12 18 4 34 M176 330 q 14 16 4 34 M150 410 q -8 14 2 26" fill="none" stroke="#5a3820" stroke-width="6"/>
<circle cx="208" cy="324" r="36" fill="url(#skinM)"/><path d="M198 308 Q 216 318 206 342" fill="none" stroke-width="5"/>
<circle cx="204" cy="364" r="8" fill="#f2c24a" stroke-width="3"/>
{bobbles(156, 208, 170, 226)}
</g>"""


def head_back(dy):
    """مؤخرة الرأس: الشعر المجعّد يغطيها، والخصلتان الجانبيتان بربطتيهما، والأذنان والقرطان."""
    return f"""<g transform="translate(0 {dy:.1f})">
<g fill="url(#hairM)">
<path d="M140 196 Q 80 166 40 208 Q 10 246 28 296 Q 2 336 26 381 Q 10 426 46 454 Q 60 416 80 408 Q 72 446 102 466 Q 110 426 126 408 Q 140 356 130 296 Q 150 246 140 196 Z"/>
<path d="M380 196 Q 440 166 480 208 Q 510 246 492 296 Q 518 336 494 381 Q 510 426 474 454 Q 460 416 440 408 Q 448 446 418 466 Q 410 426 394 408 Q 380 356 390 296 Q 370 246 380 196 Z"/>
</g>
<path d="M40 296 q -18 16 -4 36 M30 376 q -16 20 2 38 M480 296 q 18 16 4 36 M490 376 q 16 20 -2 38 M70 236 q -12 14 0 30 M450 236 q 12 14 0 30" fill="none" stroke="#5a3820" stroke-width="6"/>
<path d="M120 280 Q 88 282 86 316 Q 86 348 118 356 Z" fill="url(#skinMD)"/><path d="M400 280 Q 432 282 434 316 Q 434 348 402 356 Z" fill="url(#skinMD)"/>
<ellipse cx="260" cy="308" rx="156" ry="160" fill="url(#skinM)"/>
<path d="M106 300 Q 100 176 180 134 Q 220 120 260 120 Q 300 120 340 134 Q 420 176 414 300 Q 412 382 388 424 Q 340 456 260 458 Q 180 456 132 424 Q 108 382 106 300 Z" fill="url(#hairM)"/>
<path d="M170 190 q 20 -16 44 -6 M240 160 q 24 -12 46 2 M300 186 q 22 -8 38 10 M150 290 q 16 -14 36 -4 M230 260 q 22 -12 44 0 M310 286 q 20 -10 38 6 M190 380 q 18 -10 36 0 M270 370 q 20 -12 40 2 M330 400 q 12 -8 24 4" fill="none" stroke="#6e4628" stroke-width="6"/>
<circle cx="104" cy="362" r="8" fill="#f2c24a" stroke-width="3"/><circle cx="416" cy="362" r="8" fill="#f2c24a" stroke-width="3"/>
{bobbles(130, 202, 144, 218)}{bobbles(390, 202, 376, 218)}
</g>"""


# ------------------------------------------------------------------ الحذاء
def shoe_side(ax, ay, ang, near=True):
    fill = "#d64545" if near else "#a93838"
    return (f'<g transform="rotate({-ang:.1f} {ax:.1f} {ay:.1f})">'
            f'<path d="M{ax - 28} {ay - 4} Q {ax - 30} {ay - 22} {ax - 8} {ay - 22} L{ax + 20} {ay - 18} Q {ax + 64} {ay - 10} {ax + 70} {ay + 16} '
            f'Q {ax + 72} {ay + 34} {ax + 54} {ay + 36} L{ax - 20} {ay + 36} Q {ax - 32} {ay + 32} {ax - 30} {ay + 12} Z" fill="{fill}"/>'
            f'<path d="M{ax - 2} {ay - 18} Q {ax + 14} {ay - 6} {ax + 30} {ay - 12}" stroke="#fff" stroke-width="6" fill="none"/>'
            f'<path d="M{ax - 26} {ay + 26} H{ax + 66}" stroke="#fff" stroke-width="5" opacity=".8"/></g>')


def shoe_back(x, y):
    return (f'<path d="M{x - 30} {y - 16} Q {x - 30} {y - 30} {x - 16} {y - 32} L{x + 16} {y - 32} Q {x + 30} {y - 30} {x + 30} {y - 16} '
            f'L{x + 28} {y + 26} Q {x + 26} {y + 36} {x + 16} {y + 36} L{x - 16} {y + 36} Q {x - 26} {y + 36} {x - 28} {y + 26} Z" fill="#d64545"/>'
            f'<path d="M{x - 29} {y + 18} H{x + 29}" stroke="#fff" stroke-width="5" opacity=".8"/>')


# ------------------------------------------------------------------ المشي الجانبي
def side_walk(p, facing="R", blink=False):
    """p=None: وقوف جانبي (القدمان على الأرض متقاربتان، والذراعان مسدلتان). HOLD يثبّت يداً ممسكة بيد أخرى."""
    P = 0.0 if p is None else p
    L1, L2 = SK.SPECS["mirai"]["leg"]
    reach = sum(SK.SPECS["mirai"]["arm"])
    hx = 262
    near, far = (STAND_N if p is None else foot_path(p)), (STAND_F if p is None else foot_path(p + 0.5))
    stance = [f for f in (near, far) if f[1] == 0.0] or [near]
    hip_y = min(GROUND_ANKLE - math.sqrt(max(1.0, (0.985 * (L1 + L2)) ** 2 - f[0] ** 2)) for f in stance)
    dy = hip_y - 795
    hip = (hx, hip_y)
    sh = (hx + 6, 520 + dy)
    arms = []
    for which, ph, col, sk in (("far", P, "url(#whiteD)", "url(#skinMD)"), ("near", P + 0.5, "url(#white)", "url(#skinM)")):
        th = math.radians(24 * math.cos(2 * math.pi * ph))
        if p is None:
            th = 0.0
        tgt = (sh[0] + 0.96 * reach * math.sin(th), sh[1] + 0.96 * reach * math.cos(th))
        if which in HOLD:
            tgt = (HOLD[which][0], HOLD[which][1] + dy)
        el, wr = SK.solve(sh, tgt, *SK.SPECS["mirai"]["arm"], hint=(sh[0] - 80, sh[1] + 90), label=f"ذراع جانبية {which}")
        n = math.hypot(wr[0] - el[0], wr[1] - el[1]) or 1
        ux, uy = (wr[0] - el[0]) / n, (wr[1] - el[1]) / n
        arms.append(limb(sh, el, wr, col, 46)
                    + f'<circle cx="{wr[0] + ux * 14:.1f}" cy="{wr[1] + uy * 14:.1f}" r="25" fill="{sk}" stroke-width="5"/>'
                    + f'<circle cx="{wr[0] - ux * 8:.1f}" cy="{wr[1] - uy * 8:.1f}" r="24" fill="#f7968f" stroke-width="5"/>')
    legs = []
    for which, f, col, nr in (("far", far, TIGHTS_D, False), ("near", near, TIGHTS, True)):
        ank = (hx + f[0], GROUND_ANKLE - f[1])
        kn, end = SK.solve(hip, ank, L1, L2, hint=(hx + 120, hip_y + 100), min_angle=SK.KNEE_MIN, label=f"ساق جانبية {which}")
        legs.append(limb(hip, kn, end, col, 40) + shoe_side(end[0], end[1], f[2], nr))
    dress = f"""<g transform="translate(0 {dy:.1f})">
<path d="M228 488 Q 262 474 302 488 Q 316 524 320 566 L356 812 Q 262 836 166 812 L204 566 Q 208 516 228 488 Z" fill="url(#coral)"/>
<path d="M228 488 Q 262 474 302 488 Q 316 524 320 566 L356 812 Q 262 836 166 812 L204 566 Q 208 516 228 488 Z" fill="url(#dots)" stroke="none"/>
<path d="M174 798 Q 262 820 350 798" fill="none" stroke="#fff" stroke-width="10" stroke-dasharray="14 10"/>
<path d="M314 530 Q 322 600 326 640" fill="none" stroke="#c95a57" stroke-width="5"/>
<path d="M276 474 Q 304 480 314 506 Q 292 508 276 494 Z" fill="#fff" stroke-width="6"/>
<rect x="236" y="428" width="50" height="62" rx="18" fill="url(#skinM)"/>
</g>"""
    body = arms[0] + legs[0] + legs[1] + dress + arms[1] + head_side(dy, blink)
    if facing == "L":
        body = f'<g transform="translate({W} 0) scale(-1 1)">{body}</g>'
    return body


def back_walk(p):
    sl, sr = (182, 520), (338, 520)
    (lc, le), (rc, re_) = SK.walk_arms("mirai", sl, sr, p)
    lc, le = HOLD_BACK.get("L", (lc, le))
    rc, re_ = HOLD_BACK.get("R", (rc, re_))
    bob = -abs(math.sin(2 * math.pi * p)) * 9
    l, hl = SK.walk_leg("mirai", (216, 789), (216, 985), p, TIGHTS, 40, -1)
    r, hr = SK.walk_leg("mirai", (306, 789), (306, 985), p + 0.5, TIGHTS, 40, 1)
    return l + r + shoe_back(216, 1004 - hl) + shoe_back(306, 1004 - hr) + f"""<g transform="translate(0 {bob:.1f})">
{SK.arm(sl, lc, le, "url(#white)", "url(#skinM)", w=46, cuff="#f7968f", hand_r=26)}
{SK.arm(sr, rc, re_, "url(#white)", "url(#skinM)", w=46, cuff="#f7968f", hand_r=26)}
<path d="M178 488 Q 260 466 342 488 L378 820 Q 260 848 142 820 Z" fill="url(#coral)"/>
<path d="M178 488 Q 260 466 342 488 L378 820 Q 260 848 142 820 Z" fill="url(#dots)" stroke="none"/>
<path d="M150 800 Q 260 826 370 800" fill="none" stroke="#fff" stroke-width="10" stroke-dasharray="14 10"/>
<path d="M214 476 Q 260 494 306 476 Q 300 498 260 502 Q 220 498 214 476 Z" fill="#fff" stroke-width="6"/>
<rect x="234" y="428" width="52" height="60" rx="18" fill="url(#skinM)"/>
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

    SK.CONTEXT["who"] = "ميراي/جانبي"
    for i in range(8):
        add(f"side_R_{i}", side_walk(i / 8, "R"))
        add(f"side_L_{i}", side_walk(i / 8, "L"))
    add("side_R_blink", side_walk(0.25, "R", blink=True))
    SK.CONTEXT["who"] = "ميراي/خلفي"
    for i in range(8):
        add(f"back_{i}", back_walk(i / 8))
    c = B.CHARS["mirai"]
    hb = c["head"].format(**c["head_args"](0))
    face = B.eyes_svg(c["eyes"], "happy", "M") + B.mouth_svg(c["mouth"], "X", "happy")
    add("front", c["body"](c["g"]["standing"]) + f'<g transform="{c["T"]}">{hb}{face}</g>')
    man = os.path.join(out, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(os.path.dirname(HERE), "render_svgs.js"), man], check=True)
    return SK.report("(ميراي جانبي وخلفي)")


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out_mirai")) else 1)
