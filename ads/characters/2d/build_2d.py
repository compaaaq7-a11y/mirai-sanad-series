"""شخصيات «سند وميراي» ثنائية الأبعاد لمهارة «ناطق»: سند، ميراي، ماما، بابا.

الوجوه والشعر لسند وميراي منقولة حرفياً من الرسم الرسمي v2 (ads/characters/sanad-mirai-v2.svg على فرع القواعد)،
والملابس جديدة بطلب المستخدم (11 ديسمبر 2026). الأم والأب تصميم جديد بنفس الأسلوب (خط بني 7، تدرّجات ناعمة، عيون كبيرة).

كل جزء يُرسم على لوحة الشخصية كاملة (نفس المقاس)، فكل نقاط التعليق [0,0] والمواضع كما رُسمت تماماً.
    python3 build_2d.py            # يكتب SVG ثم PNG ثم character.json لكل شخصية + لوحات معاينة
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#3a2416"
STAGE_SCALE = 0.62          # كل الشخصيات بمقياس عالمي واحد: الكبار أطول فعلاً من الأطفال
GROUND = 1062               # خط الأرض في إطار 1920x1080

DEFS = """
<linearGradient id="skinS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eebc92"/><stop offset="1" stop-color="#dfa679"/></linearGradient>
<linearGradient id="skinM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbdcc6"/><stop offset="1" stop-color="#f2c6ab"/></linearGradient>
<linearGradient id="skinP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e9b48a"/><stop offset="1" stop-color="#d69a6c"/></linearGradient>
<linearGradient id="hairF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a4529"/><stop offset="1" stop-color="#8f6646"/></linearGradient>
<linearGradient id="hairT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5c38"/><stop offset="1" stop-color="#55361f"/></linearGradient>
<linearGradient id="hairS" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a5233"/><stop offset="1" stop-color="#4e3220"/></linearGradient>
<linearGradient id="hairM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a6040"/><stop offset="1" stop-color="#5a3a22"/></linearGradient>
<linearGradient id="hairD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a3020"/><stop offset="1" stop-color="#2e1d12"/></linearGradient>
<radialGradient id="cheek" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff8f9a" stop-opacity=".7"/><stop offset="1" stop-color="#ff8f9a" stop-opacity="0"/></radialGradient>
<linearGradient id="teal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3fb3a3"/><stop offset="1" stop-color="#23877b"/></linearGradient>
<linearGradient id="jeans" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a6c96"/><stop offset="1" stop-color="#34506f"/></linearGradient>
<linearGradient id="coral" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7968f"/><stop offset="1" stop-color="#e46f6b"/></linearGradient>
<linearGradient id="white" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#ece6dc"/></linearGradient>
<linearGradient id="purple" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9b7cc2"/><stop offset="1" stop-color="#7a5aa6"/></linearGradient>
<linearGradient id="hijab" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4e4cf"/><stop offset="1" stop-color="#e3cbb0"/></linearGradient>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bcd8f0"/><stop offset="1" stop-color="#94b8dc"/></linearGradient>
<linearGradient id="navy" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#47598a"/><stop offset="1" stop-color="#33426a"/></linearGradient>
<linearGradient id="khaki" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c2a676"/><stop offset="1" stop-color="#a68b5c"/></linearGradient>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="6" cy="6" r="2.6" fill="#ffffff" opacity=".55"/><circle cx="17" cy="17" r="2.6" fill="#ffffff" opacity=".55"/></pattern>
<pattern id="knitT" width="14" height="20" patternUnits="userSpaceOnUse"><path d="M7 0 V20" stroke="#1f7268" stroke-width="3" opacity=".35"/></pattern>
"""


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{DEFS}</defs>'
            f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def arm(sh, ctrl, end, sleeve, skin, w=52, cuff=None, hand_r=28):
    x0, y0 = sh
    cx, cy = ctrl
    x1, y1 = end
    d = f"M{x0} {y0} Q {cx} {cy} {x1} {y1}"
    # اليد امتداد قليل بعد نهاية الكمّ على اتجاه الذراع
    dx, dy = x1 - cx, y1 - cy
    n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    hx, hy = x1 + dx / n * hand_r * 0.55, y1 + dy / n * hand_r * 0.55
    s = f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w + 12}"/><path d="{d}" fill="none" stroke="{sleeve}" stroke-width="{w}"/>'
    if cuff:
        cxx, cyy = x1 - dx / n * 10, y1 - dy / n * 10
        s += f'<circle cx="{cxx:.1f}" cy="{cyy:.1f}" r="{w / 2 + 1:.1f}" fill="{cuff}" stroke-width="5"/>'
    s += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{hand_r}" fill="{skin}"/>'
    return s


# ------------------------------------------------------------------ الإيماءات (نهايات الذراعين لكل شخصية)
def gestures(sl, sr, down_l, down_r, up=170, out=70):
    """sl/sr كتفان، down_l/down_r نهاية الذراع المسدلة. تعيد {إيماءة: ((تحكم يسار، نهاية يسار)، (تحكم يمين، نهاية يمين))}."""
    def mid(a, b, bend):
        return ((a[0] + b[0]) / 2 + bend, (a[1] + b[1]) / 2)
    L_down = (mid(sl, down_l, -30), down_l)
    R_down = (mid(sr, down_r, 30), down_r)
    return {
        "standing": (L_down, R_down),
        "explain": (L_down, ((sr[0] + 70, sr[1] + 50), (sr[0] + 110, sr[1] + 100))),
        "hello": (L_down, ((sr[0] + 80, sr[1] - 20), (sr[0] + 95, sr[1] - up))),
        "happy": (((sl[0] - 90, sl[1] - 20), (sl[0] - 125, sl[1] - up + 30)), ((sr[0] + 90, sr[1] - 20), (sr[0] + 125, sr[1] - up + 30))),
        "pointing": (((sl[0] - 60, sl[1] + 10), (sl[0] - 120, sl[1] + 25)), R_down),
        "worried": (((sl[0] + 10, sl[1] + 90), (sl[0] + 70, sl[1] + 130)), ((sr[0] - 10, sr[1] + 90), (sr[0] - 70, sr[1] + 130))),
    }


# ------------------------------------------------------------------ الشخصيات
CHARS = {}

# ---- سند: رأس v2 حرفياً مع شعر شبابي حديث (اعتُمد 12 ديسمبر 2026: جانبان متدرّجان وقمّة مرفوعة نحو اليمين)
# ---- سابقاً: رأس v2 حرفياً (إحداثيات الملف الأصلي مع إزاحة 78 للأسفل)، وملابس جديدة: هودي فيروزي وجينز
S_T = "translate(-110 -682)"
SANAD_HEAD = """
<circle cx="232" cy="983" r="40" fill="url(#skinS)"/><circle cx="508" cy="983" r="40" fill="url(#skinS)"/>
<ellipse cx="370" cy="973" rx="160" ry="172" fill="url(#skinS)"/>
<g transform="translate({hx} 78)">
<path d="M223 872 A 148 160 0 0 1 517 872 Q 512 846 508 822 Q 496 790 470 770 Q 370 740 270 770 Q 244 790 232 822 Q 228 846 223 872 Z" fill="url(#hairF)" fill-opacity=".62" stroke="none"/>
<path d="M230 864 L234 828 M510 864 L506 828" stroke="#5a3b24" stroke-width="3" opacity=".5"/>
<path d="M240 810 Q 228 740 270 700 Q 300 664 346 652 Q 340 672 350 676 Q 384 628 440 624 Q 424 646 432 654 Q 482 640 512 668 Q 494 676 500 686 Q 536 716 522 790 Q 506 760 478 752 Q 448 774 410 764 Q 372 784 334 774 Q 300 792 270 794 Q 252 798 240 810 Z" fill="url(#hairT)"/>
<path d="M268 760 Q 300 700 360 682 M318 770 Q 350 708 420 680 M384 762 Q 420 708 482 696 M440 752 Q 470 724 504 722" fill="none" stroke="#b07f52" stroke-width="5" opacity=".85"/>
</g>
<path d="M{nx} 1030 Q {nx2} 1048 {nx3} 1054" fill="none" stroke-width="6"/>
<ellipse cx="{c1}" cy="1068" rx="36" ry="22" fill="url(#cheek)" stroke="none"/><ellipse cx="{c2}" cy="1068" rx="36" ry="22" fill="url(#cheek)" stroke="none"/>
"""


def sanad_body(g):
    (lc, le), (rc, re_) = g
    sk = "url(#skinS)"
    return f"""
<path d="M262 1690 Q 260 1655 300 1652 L340 1652 Q 352 1690 340 1712 L275 1712 Q 258 1708 262 1690 Z" fill="#fff" transform="translate(-110 -682)"/>
<path d="M402 1652 L446 1652 Q 488 1656 486 1690 Q 488 1710 470 1712 L410 1712 Q 396 1690 402 1652 Z" fill="#fff" transform="translate(-110 -682)"/>
<path d="M158 1020 H230 M298 1020 H370" stroke="#f08a3c" stroke-width="7"/>
<path d="M175 700 H345 L348 975 H282 L262 790 L240 975 H172 Z" fill="url(#jeans)"/>
<path d="M207 720 V960 M314 720 V960" stroke="#2a4260" stroke-width="3" opacity=".6"/>
<path d="M176 958 H240 M282 958 H347" stroke="#2a4260" stroke-width="6"/>
{arm((172, 520), lc, le, "url(#teal)", sk, cuff="#1f7268")}
<path d="M196 470 Q 260 438 324 470 Q 320 500 260 505 Q 200 500 196 470 Z" fill="#1f7268"/>
<path d="M150 488 Q 260 458 370 488 L378 718 Q 260 738 142 718 Z" fill="url(#teal)"/>
<path d="M150 488 Q 260 458 370 488 L378 718 Q 260 738 142 718 Z" fill="url(#knitT)" stroke="none"/>
<path d="M146 698 Q 260 718 374 698" fill="none" stroke="#1f7268" stroke-width="12"/>
<path d="M260 490 V722" stroke-width="5"/><path d="M260 500 V715" stroke="#d9e8e5" stroke-width="2" stroke-dasharray="6 6"/>
<path d="M196 612 Q 260 600 324 612 L334 690 Q 260 702 186 690 Z" fill="#2c9a8c" stroke-width="5"/>
<path d="M238 496 Q 236 540 232 560 M282 496 Q 284 540 288 560" stroke="#fff" stroke-width="5"/><circle cx="232" cy="565" r="6" fill="#fff" stroke-width="3"/><circle cx="288" cy="565" r="6" fill="#fff" stroke-width="3"/>
<path d="M300 545 l8 -16 l8 16 l17 2 l-13 11 l4 17 l-16 -9 l-16 9 l4 -17 l-13 -11 Z" fill="#ffd25a" stroke-width="3"/>
{arm((348, 520), rc, re_, "url(#teal)", sk, cuff="#1f7268")}
<rect x="230" y="428" width="60" height="62" rx="20" fill="{sk}"/>
"""


CHARS["sanad"] = {
    "name": "سند", "W": 520, "H": 1060, "T": S_T, "skin": "url(#skinS)",
    "head": SANAD_HEAD, "head_args": lambda d: {"hx": 0 + d * 0.4, "nx": 366 + d, "nx2": 376 + d, "nx3": 360 + d, "c1": 280 + d, "c2": 460 + d},
    "body": sanad_body, "g": gestures((172, 520), (348, 520), (150, 705), (370, 705)),
    "eyes": {"c": [(315, 983), (425, 983)], "rx": 40, "ry": 46, "ir": 28, "pr": 15, "iris": "#5a3418", "brow": INK, "bw": 9, "lash": False, "skin": "url(#skinS)"},
    "mouth": {"c": (371, 1086), "w": 54, "lip": "#8a2a2a"},
}

# ---- ميراي: رأس v2 حرفياً، وملابس جديدة: فستان مرجاني بجيب قلب وقميص أبيض وجوارب خردلية
M_T = "translate(-460 -682)"
MIRAI_HEAD = """
<g transform="translate({hx} 78)">
<g fill="url(#hairM)">
<path d="M600 800 Q 540 770 500 812 Q 470 850 488 900 Q 462 940 486 985 Q 470 1030 506 1058 Q 520 1020 540 1012 Q 532 1050 562 1070 Q 570 1030 586 1012 Q 600 960 590 900 Q 610 850 600 800 Z"/>
<path d="M840 800 Q 900 770 940 812 Q 970 850 952 900 Q 978 940 954 985 Q 970 1030 934 1058 Q 920 1020 900 1012 Q 908 1050 878 1070 Q 870 1030 854 1012 Q 840 960 850 900 Q 830 850 840 800 Z"/>
</g>
<path d="M500 900 q -18 16 -4 36 M490 980 q -16 20 2 38 M940 900 q 18 16 4 36 M950 980 q 16 20 -2 38 M530 840 q -12 14 0 30 M910 840 q 12 14 0 30" fill="none" stroke="#5a3820" stroke-width="6"/>
</g>
<circle cx="590" cy="993" r="38" fill="url(#skinM)"/><circle cx="850" cy="993" r="38" fill="url(#skinM)"/>
<circle cx="584" cy="1026" r="8" fill="#f2c24a" stroke-width="3"/><circle cx="856" cy="1026" r="8" fill="#f2c24a" stroke-width="3"/>
<ellipse cx="720" cy="990" rx="156" ry="160" fill="url(#skinM)"/>
<g transform="translate({hx} 78)">
<path d="M568 880 Q 562 742 720 728 Q 878 742 872 880 Q 850 810 790 798 Q 750 790 722 772 Q 692 790 650 798 Q 590 810 568 880 Z" fill="url(#hairM)"/>
<path d="M722 772 Q 720 745 724 728" fill="none" stroke="#5a3820" stroke-width="5"/>
<g fill="#e8d83a" stroke-width="4"><circle cx="590" cy="806" r="12"/><circle cx="604" cy="822" r="12"/><circle cx="850" cy="806" r="12"/><circle cx="836" cy="822" r="12"/></g><g fill="#fff8b0" stroke="none"><circle cx="586" cy="802" r="4"/><circle cx="600" cy="818" r="4"/><circle cx="846" cy="802" r="4"/><circle cx="832" cy="818" r="4"/></g>
<path d="M600 840 q -14 14 -4 30 M840 840 q 14 14 4 30 M650 800 q -10 10 -4 22" fill="none" stroke="#6e4628" stroke-width="6"/>
</g>
<path d="M{nx} 1046 Q {nx2} 1058 {nx3} 1062" fill="none" stroke-width="6"/>
<ellipse cx="{c1}" cy="1078" rx="40" ry="26" fill="url(#cheek)" stroke="none"/><ellipse cx="{c2}" cy="1078" rx="40" ry="26" fill="url(#cheek)" stroke="none"/>
"""


def mirai_body(g):
    (lc, le), (rc, re_) = g
    sk = "url(#skinM)"
    return f"""
<path d="M220 818 L216 985 M300 818 L306 985" stroke="{INK}" stroke-width="52" fill="none"/>
<path d="M220 818 L216 985 M300 818 L306 985" stroke="#e9c46a" stroke-width="40" fill="none"/>
<path d="M168 1008 Q 168 978 200 976 L240 978 Q 246 1008 238 1030 L180 1030 Q 166 1026 168 1008 Z" fill="#d64545"/>
<path d="M284 978 L324 976 Q 358 980 356 1008 Q 356 1028 342 1030 L290 1030 Q 280 1008 284 978 Z" fill="#d64545"/>
<path d="M184 1000 H232 M290 1000 H338" stroke="#fff" stroke-width="5" opacity=".8"/>
{arm((182, 520), lc, le, "url(#white)", sk, w=46, cuff="#f7968f", hand_r=26)}
<path d="M178 488 Q 260 466 342 488 L378 820 Q 260 848 142 820 Z" fill="url(#coral)"/>
<path d="M178 488 Q 260 466 342 488 L378 820 Q 260 848 142 820 Z" fill="url(#dots)" stroke="none"/>
<path d="M150 800 Q 260 826 370 800" fill="none" stroke="#fff" stroke-width="10" stroke-dasharray="14 10"/>
<path d="M206 488 Q 214 530 222 600 M314 488 Q 306 530 298 600" fill="none" stroke="#c95a57" stroke-width="5"/>
<path d="M260 690 C 236 664 214 690 236 712 L260 736 L284 712 C 306 690 284 664 260 690 Z" fill="#fff" stroke-width="5"/>
<path d="M260 700 C 248 688 238 700 248 710 L260 722 L272 710 C 282 700 272 688 260 700 Z" fill="#f7968f" stroke="none"/>
<path d="M214 470 Q 222 506 260 508 Q 298 506 306 470 Q 284 488 260 488 Q 236 488 214 470 Z" fill="#fff" stroke-width="6"/>
{arm((338, 520), rc, re_, "url(#white)", sk, w=46, cuff="#f7968f", hand_r=26)}
<rect x="234" y="428" width="52" height="60" rx="18" fill="{sk}"/>
"""


CHARS["mirai"] = {
    "name": "ميراي", "W": 520, "H": 1060, "T": M_T, "skin": "url(#skinM)",
    "head": MIRAI_HEAD, "head_args": lambda d: {"hx": d * 0.4, "nx": 716 + d, "nx2": 724 + d, "nx3": 712 + d, "c1": 625 + d, "c2": 815 + d},
    "body": mirai_body, "g": gestures((182, 520), (338, 520), (154, 690), (366, 690)),
    "eyes": {"c": [(664, 996), (776, 996)], "rx": 42, "ry": 48, "ir": 29, "pr": 16, "iris": "#5a3418", "brow": "#6e4628", "bw": 7, "lash": True, "skin": "url(#skinM)"},
    "mouth": {"c": (720, 1094), "w": 40, "lip": "#9a2a3a"},
}

# ---- ماما: حجاب كريمي وفستان بنفسجي طويل بحزام أصفر (لونا كمّ الأم في حلقة القدر)، بشرة سند
MOM_HEAD = """
<path d="M{h0} 420 Q 150 560 176 630 Q 300 668 424 630 Q 450 560 {h1} 420 Z" fill="url(#hijab)"/><path d="M200 560 Q 300 600 400 560" fill="none" stroke="#c9a888" stroke-width="5" opacity=".8"/>
<ellipse cx="{hx}" cy="318" rx="168" ry="186" fill="url(#hijab)"/>
<path d="M{a} 220 Q {hx} 160 {b} 220 M{a2} 300 Q {a3} 420 {hx} 520 M{b2} 300 Q {b3} 420 {hx} 520" fill="none" stroke="#c9a888" stroke-width="5" opacity=".8"/>
<ellipse cx="300" cy="350" rx="126" ry="142" fill="url(#skinS)"/>
<path d="M{hx2} 212 Q 300 186 {hx3} 212 Q 300 236 {hx2} 212 Z" fill="url(#hijab)" stroke-width="5"/>
<path d="M{nx} 382 Q {nx2} 394 {nx3} 398" fill="none" stroke-width="5"/>
<ellipse cx="{c1}" cy="410" rx="30" ry="18" fill="url(#cheek)" stroke="none"/><ellipse cx="{c2}" cy="410" rx="30" ry="18" fill="url(#cheek)" stroke="none"/>
"""


def mom_body(g):
    (lc, le), (rc, re_) = g
    sk = "url(#skinS)"
    return f"""
<path d="M262 1300 L258 1440 M338 1300 L342 1440" stroke="{INK}" stroke-width="48" fill="none"/>
<path d="M262 1300 L258 1440 M338 1300 L342 1440" stroke="#8a7464" stroke-width="36" fill="none"/>
<path d="M214 1458 Q 214 1430 246 1428 L278 1430 Q 284 1460 276 1480 L226 1480 Q 212 1476 214 1458 Z" fill="#7a3b2e"/>
<path d="M322 1430 L354 1428 Q 386 1432 384 1458 Q 384 1478 370 1480 L326 1480 Q 316 1460 322 1430 Z" fill="#7a3b2e"/>
{arm((206, 600), lc, le, "url(#purple)", sk, w=58, cuff="#e9c46a", hand_r=30)}
<path d="M196 590 Q 300 556 404 590 L470 1320 Q 300 1350 130 1320 Z" fill="url(#purple)"/>
<path d="M240 700 Q 252 1000 236 1320 M360 700 Q 348 1000 364 1320" fill="none" stroke="#6b4d93" stroke-width="5" opacity=".7"/>
<path d="M134 1296 Q 300 1326 466 1296" fill="none" stroke="#e9c46a" stroke-width="12"/>
<path d="M214 820 Q 300 836 386 820 L390 862 Q 300 878 210 862 Z" fill="#e9c46a" stroke-width="6"/>
<path d="M300 846 l-30 70 M300 846 l26 74" stroke="#e9c46a" stroke-width="16"/><circle cx="300" cy="846" r="14" fill="#e9c46a" stroke-width="5"/>
{arm((394, 600), rc, re_, "url(#purple)", sk, w=58, cuff="#e9c46a", hand_r=30)}
"""


CHARS["mama"] = {
    "name": "ماما", "W": 600, "H": 1500, "T": "", "skin": "url(#skinS)",
    "head": MOM_HEAD,
    "head_args": lambda d: {"h0": 160 + d * 0.3, "h1": 440 + d * 0.3, "hx": 300 + d * 0.3, "a": 210 + d * 0.3, "b": 390 + d * 0.3, "a2": 160 + d * 0.3, "a3": 190 + d * 0.3, "b2": 440 + d * 0.3, "b3": 410 + d * 0.3,
                            "hx2": 236 + d * 0.5, "hx3": 364 + d * 0.5, "nx": 298 + d, "nx2": 306 + d, "nx3": 294 + d, "c1": 236 + d, "c2": 364 + d},
    "body": mom_body, "g": gestures((206, 600), (394, 600), (176, 880), (424, 880), up=230),
    "eyes": {"c": [(252, 345), (348, 345)], "rx": 31, "ry": 35, "ir": 21, "pr": 11, "iris": "#4a2c14", "brow": "#4e3220", "bw": 6, "lash": True, "skin": "url(#skinS)"},
    "mouth": {"c": (300, 436), "w": 34, "lip": "#a8404f"},
}

# ---- بابا: شعر قصير داكن ولحية مشذّبة، قميص أزرق فاتح وصدرية كحلية وبنطال كاكي
DAD_HEAD = """
<circle cx="164" cy="320" r="36" fill="url(#skinS)"/><circle cx="436" cy="320" r="36" fill="url(#skinS)"/>
<path d="M168 300 Q 168 172 300 162 Q 432 172 432 300 L 432 360 Q 432 470 300 478 Q 168 470 168 360 Z" fill="url(#skinS)"/>
<g transform="translate({hx} 0)">
<path d="M168 300 Q 158 236 186 200 Q 196 150 250 128 Q 300 92 368 108 Q 430 120 446 170 Q 458 214 434 250 L 432 300 Q 426 262 410 246 Q 392 236 368 240 Q 326 228 296 214 Q 266 230 230 232 Q 196 244 180 276 Z" fill="url(#hairD)"/>
<path d="M214 186 Q 270 132 352 128 Q 410 128 438 168" fill="none" stroke="#6b4a30" stroke-width="5" opacity=".85"/>
<path d="M240 214 Q 290 166 360 160 M300 120 Q 352 112 400 136" fill="none" stroke="#6b4a30" stroke-width="4" opacity=".7"/>
<path d="M172 292 Q 170 262 182 246 M430 296 Q 434 268 428 252" fill="none" stroke="#2e1d12" stroke-width="10" opacity=".5"/>
</g>
<path d="M{m0} 408 Q {m1} 386 {mx} 398 Q {m2} 386 {m3} 408 Q {m2} 404 {mx} 410 Q {m1} 404 {m0} 408 Z" fill="url(#hairD)" stroke-width="4"/>
<path d="M{nx} 352 Q {nx2} 370 {nx3} 376" fill="none" stroke-width="6"/>
<ellipse cx="{c1}" cy="382" rx="26" ry="15" fill="url(#cheek)" stroke="none" opacity=".7"/><ellipse cx="{c2}" cy="382" rx="26" ry="15" fill="url(#cheek)" stroke="none" opacity=".7"/>
"""


def dad_body(g):
    (lc, le), (rc, re_) = g
    sk = "url(#skinS)"
    return f"""
<path d="M196 1440 Q 196 1414 230 1412 L272 1414 Q 280 1446 270 1480 L208 1480 Q 194 1474 196 1440 Z" fill="#5a3a22"/>
<path d="M328 1414 L370 1412 Q 404 1416 404 1440 Q 406 1474 392 1480 L330 1480 Q 320 1446 328 1414 Z" fill="#5a3a22"/>
<path d="M190 1000 H410 L414 1420 H322 L300 1110 L278 1420 H186 Z" fill="url(#khaki)"/>
<path d="M234 1030 V1400 M366 1030 V1400" stroke="#8f7650" stroke-width="3" opacity=".7"/>
{arm((190, 580), lc, le, "url(#sky)", sk, w=60, cuff="#94b8dc", hand_r=31)}
<path d="M180 560 Q 300 526 420 560 L428 1010 Q 300 1030 172 1010 Z" fill="url(#sky)"/>
<path d="M196 570 L300 690 L404 570 L420 1012 Q 300 1032 180 1012 Z" fill="url(#navy)"/>
<path d="M300 690 V1020" stroke-width="5"/>
<g fill="#e9c46a" stroke-width="3"><circle cx="318" cy="760" r="9"/><circle cx="318" cy="840" r="9"/><circle cx="318" cy="920" r="9"/></g>
<path d="M226 820 H270 M330 820 H374" stroke="#5a6c9c" stroke-width="6"/>
<path d="M258 540 L300 600 L342 540 L322 530 L300 562 L278 530 Z" fill="#fff" stroke-width="5"/>
{arm((410, 580), rc, re_, "url(#sky)", sk, w=60, cuff="#94b8dc", hand_r=31)}
<rect x="266" y="470" width="68" height="78" rx="22" fill="{sk}"/>
"""


CHARS["baba"] = {
    "name": "بابا", "W": 600, "H": 1500, "T": "", "skin": "url(#skinS)",
    "head": DAD_HEAD,
    "head_args": lambda d: {"hx": d * 0.4, "m0": 246 + d, "m1": 272 + d, "mx": 300 + d, "m2": 328 + d, "m3": 354 + d, "nx": 298 + d, "nx2": 308 + d, "nx3": 292 + d, "c1": 226 + d, "c2": 374 + d},
    "body": dad_body, "g": gestures((190, 580), (410, 580), (166, 880), (434, 880), up=240),
    "eyes": {"c": [(250, 312), (350, 312)], "rx": 29, "ry": 31, "ir": 20, "pr": 11, "iris": "#3a2410", "brow": "#2e1d12", "bw": 11, "lash": False, "skin": "url(#skinS)"},
    "mouth": {"c": (300, 432), "w": 36, "lip": "#7a2a2a"},
    "head_dy": 34,
}

# ------------------------------------------------------------------ العيون والحواجب
EMO = {  # (ارتفاع الطرف الخارجي، ارتفاع الطرف الداخلي، تقوّس) للحاجب، جفن علوي (0 لا شيء)، ميل الجفن، مقياس الحدقة، مقياس العين
    "happy": (0, 0, -12, 0.0, 0, 1.0, 1.0),
    "sad": (10, -16, -2, 0.28, -1, 1.0, 1.0),
    "worried": (6, -22, -4, 0.0, 0, 0.85, 1.05),
    "angry": (-8, 18, 2, 0.30, 1, 1.0, 1.0),
    "surprised": (-20, -20, -16, 0.0, 0, 0.72, 1.12),
}


def eyes_svg(e, emotion, gaze, blink=0):
    oy, iy, arch, lid, tilt, isc, esc = EMO[emotion]
    out = []
    gx = {"L": -1, "M": 0, "R": 1}[gaze] * e["rx"] * 0.3
    for k, (cx, cy) in enumerate(e["c"]):
        side = -1 if k == 0 else 1                     # 0 = العين اليسرى على الشاشة
        rx, ry = e["rx"], e["ry"] * esc
        # الحاجب: من الطرف الخارجي إلى الداخلي
        bx_out, bx_in = cx + side * rx * 0.85, cx - side * rx * 0.75
        by = cy - ry - e["ry"] * 0.42
        out.append(f'<path d="M{bx_out:.1f} {by + oy:.1f} Q {cx:.1f} {by + arch + (oy + iy) / 2:.1f} {bx_in:.1f} {by + iy:.1f}" fill="none" stroke="{e["brow"]}" stroke-width="{e["bw"]}"/>')
        cid = f"eye{k}"
        out.append(f'<clipPath id="{cid}"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry:.1f}"/></clipPath>')
        if blink == 2:
            out.append(f'<path d="M{cx - rx:.1f} {cy:.1f} Q {cx} {cy + ry * 0.35:.1f} {cx + rx:.1f} {cy:.1f}" fill="none" stroke-width="7"/>')
            if e["lash"]:
                out.append(f'<path d="M{cx + side * rx * 0.9:.1f} {cy + 2:.1f} l{side * 14} -8" stroke-width="5"/>')
            continue
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry:.1f}" fill="#fff" stroke-width="6"/>')
        ir, pr = e["ir"] * isc, e["pr"] * isc
        g = f'<g clip-path="url(#{cid})" stroke="none"><circle cx="{cx + 5 * (1 if k == 0 else 1) + gx:.1f}" cy="{cy + 7:.1f}" r="{ir:.1f}" fill="{e["iris"]}"/>'
        g += f'<circle cx="{cx + 7 + gx:.1f}" cy="{cy + 9:.1f}" r="{pr:.1f}" fill="#140a04"/>'
        g += f'<circle cx="{cx + 17 + gx:.1f}" cy="{cy - 7:.1f}" r="{max(4, e["ir"] * 0.32):.1f}" fill="#fff"/><circle cx="{cx - 1 + gx:.1f}" cy="{cy + 21:.1f}" r="4" fill="#fff"/>'
        lid_h = 0.55 if blink in (1, 3) else lid
        if lid_h:
            top = cy - ry - 4
            yl = cy - ry + 2 * ry * lid_h
            t = tilt * side * ry * 0.25 if not blink else 0
            g += (f'<path d="M{cx - rx - 4:.1f} {top:.1f} H{cx + rx + 4:.1f} V{yl + t * (1 if side > 0 else -1):.1f} '
                  f'L{cx - rx - 4:.1f} {yl - t * (1 if side > 0 else -1):.1f} Z" fill="{e["skin"]}"/>')
        g += "</g>"
        out.append(g)
        if lid_h:
            yl = cy - ry + 2 * ry * lid_h
            t = tilt * side * ry * 0.25 if not blink else 0
            out.append(f'<path d="M{cx - rx * 0.98:.1f} {yl - t * (1 if side > 0 else -1):.1f} L{cx + rx * 0.98:.1f} {yl + t * (1 if side > 0 else -1):.1f}" stroke-width="6"/>')
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry:.1f}" fill="none" stroke-width="6"/>')
        if e["lash"]:
            out.append(f'<path d="M{cx + side * rx * 0.95:.1f} {cy - ry * 0.35:.1f} l{side * 16} -12 M{cx + side * rx * 0.75:.1f} {cy - ry * 0.7:.1f} l{side * 12} -16" stroke-width="6"/>')
    return "".join(out)


# ------------------------------------------------------------------ الأفواه (Rhubarb A–H + X) بشعور فرح/حزن
def mouth_svg(m, vis, emotion):
    cx, cy = m["c"]
    w = m["w"]
    lip = m["lip"]
    sad = emotion == "sad"
    cy_c = cy + (0.22 * w if sad else -0.06 * w)          # ارتفاع الزاويتين
    L, R = cx - w, cx + w

    def open_mouth(top, bot, hw=1.0, teeth=True, tongue=True, tongue_up=False):
        l, r = cx - w * hw, cx + w * hw
        d = f"M{l:.1f} {cy_c:.1f} Q {cx:.1f} {cy + top * w:.1f} {r:.1f} {cy_c:.1f} Q {cx:.1f} {cy + bot * w:.1f} {l:.1f} {cy_c:.1f} Z"
        s = f'<clipPath id="mc"><path d="{d}"/></clipPath><path d="{d}" fill="{lip}"/>'
        s += '<g clip-path="url(#mc)" stroke="none">'
        if teeth:
            s += f'<rect x="{l:.1f}" y="{cy + top * w - 40:.1f}" width="{2 * w * hw:.1f}" height="{40 + 0.2 * w:.1f}" fill="#fff"/>'
        if tongue:
            ty = cy + (top + 0.25 if tongue_up else bot - 0.12) * w
            s += f'<ellipse cx="{cx:.1f}" cy="{ty:.1f}" rx="{w * hw * 0.55:.1f}" ry="{w * 0.3:.1f}" fill="#e8737f"/>'
        s += "</g>"
        s += f'<path d="{d}" fill="none" stroke-width="6"/>'
        return s

    if vis == "X":
        k = -0.18 if sad else 0.42
        return f'<path d="M{L + 0.15 * w:.1f} {cy_c:.1f} Q {cx:.1f} {cy + k * w:.1f} {R - 0.15 * w:.1f} {cy_c:.1f}" fill="none" stroke-width="7"/>'
    if vis == "A":
        k = -0.05 if sad else 0.16
        return (f'<path d="M{cx - 0.7 * w:.1f} {cy_c + 2:.1f} Q {cx:.1f} {cy + k * w:.1f} {cx + 0.7 * w:.1f} {cy_c + 2:.1f}" fill="none" stroke-width="9"/>'
                f'<path d="M{cx - 0.3 * w:.1f} {cy + 0.3 * w:.1f} Q {cx:.1f} {cy + 0.4 * w:.1f} {cx + 0.3 * w:.1f} {cy + 0.3 * w:.1f}" fill="none" stroke-width="4" opacity=".6"/>')
    if vis == "B":
        return open_mouth(0.02, 0.42 if not sad else 0.3, 0.85, teeth=True, tongue=False)
    if vis == "C":
        return open_mouth(-0.04, 0.85, 0.9)
    if vis == "D":
        return open_mouth(-0.12, 1.25, 1.0)
    if vis == "E":
        return open_mouth(0.0, 0.95, 0.62)
    if vis == "F":
        rx, ry = 0.28 * w, 0.34 * w
        return (f'<ellipse cx="{cx:.1f}" cy="{cy + 0.25 * w:.1f}" rx="{rx + 6:.1f}" ry="{ry + 6:.1f}" fill="#d9807e"/>'
                f'<ellipse cx="{cx:.1f}" cy="{cy + 0.25 * w:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{lip}"/>')
    if vis == "G":
        s = open_mouth(0.02, 0.5, 0.8, teeth=True, tongue=False)
        return s + f'<path d="M{cx - 0.62 * w:.1f} {cy + 0.32 * w:.1f} Q {cx:.1f} {cy + 0.18 * w:.1f} {cx + 0.62 * w:.1f} {cy + 0.32 * w:.1f}" fill="none" stroke="#d9807e" stroke-width="9"/>'
    if vis == "H":
        return open_mouth(-0.04, 0.8, 0.85, teeth=True, tongue=True, tongue_up=True)
    raise ValueError(vis)


# ------------------------------------------------------------------ البناء
def build(only=None):
    jobs, rigs = [], {}
    tmp = os.path.join(HERE, "_svg")
    os.makedirs(tmp, exist_ok=True)
    for cid, c in CHARS.items():
        if only and cid not in only:
            continue
        W, H, T = c["W"], c["H"], c["T"]
        d = os.path.join(HERE, cid)
        for sub in ("body", "head", "eyes", "mouth"):
            os.makedirs(os.path.join(d, sub), exist_ok=True)
        parts = {"body": {}, "head": {}, "eyes": {}, "mouth": {}}

        def add(part, aid, file, body, tags, extra=None):
            sp = os.path.join(tmp, f"{cid}_{part}_{aid.replace('/', '_')}.svg")
            open(sp, "w", encoding="utf-8").write(svg(W, H, body))
            jobs.append({"svg": sp, "png": os.path.join(d, file), "w": W, "h": H})
            parts[part][aid] = {"file": file, "tags": tags, **(extra or {})}

        for g, arms in c["g"].items():
            add("body", f"{g}/1", f"body/{g}.png", c["body"](arms), {"gesture": g}, {"anchors": {"head": [0, c.get("head_dy", 0)]}})
        for ang, dx in (("M", 0), ("L", -14), ("R", 14)):
            hb = c["head"].format(**c["head_args"](dx))
            if T:
                hb = f'<g transform="{T}">{hb}</g>'
            add("head", ang, f"head/{ang}.png", hb, {"angle": ang}, {"anchors": {"eyes": [dx, 0], "mouth": [dx, 0]}})
        wrap = (lambda s: f'<g transform="{T}">{s}</g>') if T else (lambda s: s)
        for emo in EMO:
            for gz in "LMR":
                add("eyes", f"{emo}_{gz}", f"eyes/{emo}_{gz}.png", wrap(eyes_svg(c["eyes"], emo, gz)), {"emotion": emo, "gaze": gz})
            for k in (1, 2, 3):
                add("eyes", f"{emo}_blink_{k}", f"eyes/{emo}_blink_{k}.png", wrap(eyes_svg(c["eyes"], emo, "M", blink=k)), {"emotion": emo, "blink": k})
        for vis in "ABCDEFGHX":
            for emo in ("happy", "sad"):
                add("mouth", f"{vis}_{emo}", f"mouth/{vis}_{emo}.png", wrap(mouth_svg(c["mouth"], vis, emo)), {"viseme": vis, "emotion": emo})
        sw, sh = round(W * STAGE_SCALE), round(H * STAGE_SCALE)
        rigs[cid] = {
            "schema": "naatiq-rig/1", "id": cid, "display_name": c["name"],
            "source": "سند وميراي 2D — الوجوه من v2 الرسمي، الملابس جديدة (11 ديسمبر 2026)",
            "root": "body", "z_order": ["body", "head", "eyes", "mouth"],
            "stage": {"flip": False, "box": [sw, sh], "at": [960 - sw // 2, GROUND - sh]},
            "parts": {"body": {"assets": parts["body"]},
                      "head": {"parent": "body", "attach": "head", "assets": parts["head"]},
                      "eyes": {"parent": "head", "attach": "eyes", "assets": parts["eyes"]},
                      "mouth": {"parent": "head", "attach": "mouth", "assets": parts["mouth"]}},
            "defaults": {"body": "standing/1", "head": "M", "emotion": "happy", "gaze": "M", "mouth_emotion": "happy"},
            "emotion_sets": {"happy": ["happy", "surprised"], "sad": ["sad", "worried", "angry"]},
            "blink": {"every_frames": 84, "jitter": 24},
            "size": [W, H],
        }
    man = os.path.join(tmp, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(HERE, "render_svgs.js"), man], check=True)
    for cid, rig in rigs.items():
        json.dump(rig, open(os.path.join(HERE, cid, "character.json"), "w"), ensure_ascii=False, indent=1)
    print("شخصيات:", ", ".join(rigs))


if __name__ == "__main__":
    build(sys.argv[1:] or None)
