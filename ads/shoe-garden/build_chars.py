"""شخصيات «الحذاء قبل الحديقة»: وجوه العائلة الثابتة (ads/characters/2d) بملابس صيفية خاصة بهذا العمل، على طريقة «وحش البرد».

سند: قميص فيروزي بنجمة، سروال قصير أزرق، حذاء أزرق — بوضعيات: واقف حافٍ / واقف بالحذاء / جالس على العشب يرفع قدمه /
جالس على المقعد (حافٍ، بضمادة، بالحذاء). ميراي: قميص وردي وحذاء وردي — واقفة / جالسة تلبس حذاءها.
ماما: ملابسها المعتمدة (حجاب كريمي وفستان بنفسجي) — واقفة / منخفضة على ركبتيها.

    python3 build_chars.py            # يكتب chars/<id>/character.json + PNG
"""
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "characters", "2d"))
import build_2d as B  # noqa: E402

OUT = os.path.join(HERE, "chars")
os.makedirs(OUT, exist_ok=True)
shutil.copy(os.path.join(HERE, "..", "characters", "2d", "render_svgs.js"), os.path.join(OUT, "render_svgs.js"))
INK = B.INK

B.DEFS += """
<filter id="ol" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="5.5" result="d"/><feFlood flood-color="#3a2416"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="tealT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3fc1b0"/><stop offset="1" stop-color="#24928a"/></linearGradient>
<linearGradient id="shortsB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f74c9"/><stop offset="1" stop-color="#2b569e"/></linearGradient>
<linearGradient id="shoeB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d8bff"/><stop offset="1" stop-color="#1f5fd1"/></linearGradient>
<linearGradient id="pinkT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff9cc2"/><stop offset="1" stop-color="#f06fa0"/></linearGradient>
<linearGradient id="shoeP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff7fb5"/><stop offset="1" stop-color="#e0478c"/></linearGradient>
"""


# ------------------------------------------------------------------ قطع مشتركة
def leg(a, b, color, w=50):
    """ساق: خط سميك بحدّ بني."""
    d = f"M{a[0]} {a[1]} L{b[0]} {b[1]}"
    return f'<path d="{d}" stroke="{INK}" stroke-width="{w + 12}" fill="none"/><path d="{d}" stroke="{color}" stroke-width="{w}" fill="none"/>'


def leg2(a, k, b, color, w=50):
    """ساق مثنيّة بركبة."""
    d = f"M{a[0]} {a[1]} Q {k[0]} {k[1]} {b[0]} {b[1]}"
    return f'<path d="{d}" stroke="{INK}" stroke-width="{w + 12}" fill="none"/><path d="{d}" stroke="{color}" stroke-width="{w}" fill="none"/>'


def leg_bent(a, k, b, color, w=50):
    """ساق مثنيّة بركبة حقيقية: فخذ مستقيم ثم ساق مستقيمة، والتقاؤهما مستدير (لا منحنى مطّاطي)."""
    d = f"M{a[0]} {a[1]} L{k[0]} {k[1]} L{b[0]} {b[1]}"
    j = 'fill="none" stroke-linejoin="round" stroke-linecap="round"'
    return f'<path d="{d}" stroke="{INK}" stroke-width="{w + 12}" {j}/><path d="{d}" stroke="{color}" stroke-width="{w}" {j}/>'


def sleeve(sh, ctrl, color, w=66, ln=64, hem="#1f7268"):
    """كمّ قصير متّصل بجسم القميص: يبدأ من داخل الكتف بلا خطّ فاصل، ويُرسم حدّه الخارجي فقط."""
    dx, dy = ctrl[0] - sh[0], ctrl[1] - sh[1]
    n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    bx, by = sh[0] - ux * 26, sh[1] - uy * 26
    ex, ey = sh[0] + ux * ln, sh[1] + uy * ln
    h0, h1 = w / 2 + 10, w / 2 + 3
    a0 = (bx + px * h0, by + py * h0); b0 = (bx - px * h0, by - py * h0)
    a1 = (ex + px * h1, ey + py * h1); b1 = (ex - px * h1, ey - py * h1)
    f = lambda q: f"{q[0]:.1f} {q[1]:.1f}"
    return (f'<path d="M{f(a0)} L{f(a1)} L{f(b1)} L{f(b0)} Z" fill="{color}" stroke="none"/>'
            f'<path d="M{f((sh[0] + px * h0 * .9, sh[1] + py * h0 * .9))} L{f(a1)} L{f(b1)} L{f((sh[0] - px * h0 * .9, sh[1] - py * h0 * .9))}" fill="none"/>'
            f'<path d="M{f((ex + px * h1 - ux * 12, ey + py * h1 - uy * 12))} L{f((ex - px * h1 - ux * 12, ey - py * h1 - uy * 12))}" stroke="{hem}" stroke-width="5" opacity=".45"/>')


def foot(x, y, kind, sk, side=1, shoe="url(#shoeB)", rot=0):
    """قدم من الأمام. kind: bare / shoe / band. side=-1 يسار، 1 يمين."""
    t = f'transform="rotate({rot} {x} {y})"' if rot else ""
    if kind == "shoe":
        return (f'<g {t}><path d="M{x - 38} {y + 10} Q {x - 40} {y - 22} {x - 6} {y - 26} L{x + 10} {y - 26} Q {x + 42} {y - 22} {x + 40} {y + 10} '
                f'Q {x + 40} {y + 30} {x + 24} {y + 32} L{x - 24} {y + 32} Q {x - 40} {y + 30} {x - 38} {y + 10} Z" fill="{shoe}"/>'
                f'<path d="M{x - 36} {y + 22} H{x + 38}" stroke="#fff" stroke-width="7" opacity=".9"/>'
                f'<path d="M{x - 14} {y - 14} L{x + 14} {y - 4} M{x - 14} {y - 4} L{x + 14} {y - 14}" stroke="#fff" stroke-width="4"/></g>')
    s = (f'<g {t}><ellipse cx="{x}" cy="{y + 4}" rx="36" ry="27" fill="{sk}"/>'
         + "".join(f'<circle cx="{x + side * 4 + i * 14 - 28}" cy="{y + 24}" r="7.5" fill="{sk}" stroke-width="4"/>' for i in range(5)))
    if kind == "band":
        s += (f'<path d="M{x - 30} {y - 4} Q {x} {y - 14} {x + 30} {y - 4} L{x + 32} {y + 14} Q {x} {y + 4} {x - 32} {y + 14} Z" fill="#fff6e6" stroke-width="5"/>'
              f'<path d="M{x - 20} {y - 2} V{y + 10} M{x - 6} {y - 6} V{y + 6} M{x + 8} {y - 6} V{y + 6} M{x + 22} {y - 2} V{y + 10}" stroke="#e8b4a0" stroke-width="3"/>')
    return s + "</g>"


def sole(x, y, sk, rot=0, k=1.25, flip=False):
    """باطن قدم حافية متّجهة للمشاهد: كعب ضيّق، مقدّمة عريضة، وخمس أصابع متدرّجة (الإبهام أكبرها)."""
    toes = ((-16, -57, 10.5), (0, -61, 8.5), (13, -59, 7.5), (23, -53, 6.5), (30, -45, 5.5))
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({-k if flip else k} {k})">'
            f'<path d="M0 48 C -22 48 -27 22 -25 0 C -23 -24 -30 -40 -18 -46 C -4 -52 26 -48 29 -30 C 31 -10 22 18 22 34 C 22 46 12 48 0 48 Z" fill="{sk}" stroke-width="5"/>'
            + "".join(f'<circle cx="{a}" cy="{b}" r="{r}" fill="{sk}" stroke-width="4"/>' for a, b, r in toes)
            + '<ellipse cx="2" cy="-26" rx="18" ry="12" fill="#f4b49a" stroke="none" opacity=".75"/><ellipse cx="0" cy="32" rx="12" ry="10" fill="#f4b49a" stroke="none" opacity=".75"/>'
            + '</g>')


# ------------------------------------------------------------------ سند
def sanad_top(g, sk):
    (lc, le), (rc, re_) = g
    return f"""
<path d="M150 488 Q 260 458 370 488 L376 716 Q 260 736 144 716 Z" fill="url(#tealT)"/>
<path d="M156 702 Q 260 722 364 702" fill="none" stroke="#1f7268" stroke-width="10"/>
<path d="M206 474 Q 260 506 314 474" fill="none" stroke="#1f7268" stroke-width="12"/>
<path d="M300 560 l8 -16 l8 16 l17 2 l-13 11 l4 17 l-16 -9 l-16 9 l4 -17 l-13 -11 Z" fill="#ffd25a" stroke-width="3"/>
{B.arm((172, 520), lc, le, sk, sk)}
{sleeve((172, 520), lc, "url(#tealT)")}
{B.arm((348, 520), rc, re_, sk, sk)}
{sleeve((348, 520), rc, "url(#tealT)")}
<rect x="230" y="428" width="60" height="62" rx="20" fill="{sk}"/>
"""


def sanad_stand(feet):
    def body(g):
        sk = "url(#skinS)"
        return (leg((212, 860), (210, 982), sk, 58) + leg((308, 860), (310, 982), sk, 58)
                + foot(204, 1008, feet, sk, -1) + foot(316, 1008, feet, sk, 1)
                + '<path d="M170 700 H350 L358 878 H272 L262 830 L248 878 H162 Z" fill="url(#shortsB)"/>'
                + '<path d="M166 862 H248 M272 862 H356" stroke="#24467f" stroke-width="6"/>'
                + sanad_top(g, sk))
    return body


DY_SIT, DY_BENCH = 250, 90


def sanad_grass(g):
    """جالس على العشب، الساق اليسرى ممدودة، واليمنى مثنيّة مرفوعة القدم (الوخزة)."""
    sk = "url(#skinS)"
    (lc, le), (rc, re_) = g
    held = g[1][1][1] < 690          # وضعية الإمساك: اليدان على الساق المرفوعة
    # الساق اليسرى ممدودة إلى اليسار، والإبهام في الجهة الداخلية (نحو الجسم)
    s = (leg((215, 1000), (118, 1028), sk, 58) + sole(96, 1010, sk, rot=-28, k=0.95, flip=True)
         + f'<g transform="translate(0 {DY_SIT})"><path d="M170 700 H350 L372 790 Q 260 812 148 790 Z" fill="url(#shortsB)"/>'
         + sanad_top(g, sk) + "</g>")
    if held:
        # ثلاث طبقات لكلٍّ حدّها: الجسم، ثم الساق المصابة مرفوعة بقدمها، ثم الذراعان واليدان على الساق تحت الركبة
        # الساق المصابة تخرج من خلف السروال مرفوعة الركبة، واليدان (مع القميص كاملاً بحدّ واحد متصل) فوقها
        leg_up = leg2((305, 1000), (388, 962), (428, 892), sk, 58) + sole(446, 852, sk, rot=26, k=1.18)
        # الذراع اليسرى تعبر فوق الجذع إلى الركبة: يبقى حدّها كي لا تذوب في القميص
        return [leg_up, s.replace(f'<path d="M{SL_S[0]} {SL_S[1]} Q', f'<path data-x="1" d="M{SL_S[0]} {SL_S[1]} Q')]
    # راحة: الساقان ممدودتان على شكل حرف V، والقدمان قائمتان على الكعب
    return [leg((305, 1000), (402, 1028), sk, 58) + sole(424, 1010, sk, rot=28, k=0.95), s]


def sanad_bench(feet_l, feet_r):
    def body(g):
        sk = "url(#skinS)"
        # جلسة أمامية: الفخذان متّجهان نحو المشاهد (حِجر قصير عريض) والركبتان على حافة المقعد، والساقان تتدلّيان أمامها
        return (leg((214, 884), (210, 1006), sk, 56) + leg((306, 884), (310, 1006), sk, 56)
                + foot(200, 1022, feet_l, sk, -1) + foot(324, 1022, feet_r, sk, 1)
                + f'<g transform="translate(0 {DY_BENCH})"><path d="M166 700 H354 L376 790 Q 380 812 350 812 Q 300 816 262 800 Q 220 816 170 812 Q 140 812 144 790 Z" fill="url(#shortsB)"/>'
                + '<path d="M262 752 V 800" stroke-width="5" fill="none"/>'
                + sanad_top(g, sk) + "</g>")
    return body


# ------------------------------------------------------------------ ميراي
def mirai_top(g, sk):
    (lc, le), (rc, re_) = g
    return f"""
{B.arm((182, 520), lc, le, sk, sk, w=46, hand_r=26)}
<path d="M178 488 Q 260 466 342 488 L372 800 Q 260 826 148 800 Z" fill="url(#pinkT)"/>

<path d="M178 488 Q 260 466 342 488 L372 800 Q 260 826 148 800 Z" fill="url(#dots)" stroke="none"/>
<path d="M154 782 Q 260 806 366 782" fill="none" stroke="#fff" stroke-width="9" stroke-dasharray="14 10"/>
<path d="M214 470 Q 222 506 260 508 Q 298 506 306 470 Q 284 488 260 488 Q 236 488 214 470 Z" fill="#fff" stroke-width="6"/>
<path d="M260 650 C 240 628 220 650 240 668 L260 688 L280 668 C 300 650 280 628 260 650 Z" fill="#fff" stroke-width="5"/>
{B.arm((182, 520), lc, le, sk, sk, w=46, hand_r=26)}
{sleeve((182, 520), lc, "url(#pinkT)", 60, 56, "#c94f80")}
{B.arm((338, 520), rc, re_, sk, sk, w=46, hand_r=26)}
{sleeve((338, 520), rc, "url(#pinkT)", 60, 56, "#c94f80")}
<rect x="234" y="428" width="52" height="60" rx="18" fill="{sk}"/>
"""


def mirai_stand(g):
    sk = "url(#skinM)"
    return (leg((222, 830), (218, 982), sk, 52) + leg((298, 830), (302, 982), sk, 52)
            + foot(210, 1008, "shoe", sk, -1, "url(#shoeP)") + foot(312, 1008, "shoe", sk, 1, "url(#shoeP)") + mirai_top(g, sk))


def mirai_grass(g):
    """جالسة على العشب: الساق اليمنى ممدودة بحذائها، واليسرى مثنيّة تلبس حذاءها."""
    sk = "url(#skinM)"
    return [leg((300, 1000), (402, 1026), sk, 52) + foot(428, 1022, "shoe", sk, 1, "url(#shoeP)", rot=80)
            + leg2((215, 995), (90, 880), (96, 966), sk, 52) + foot(94, 984, "shoe", sk, -1, "url(#shoeP)", rot=-20),
            f'<g transform="translate(0 {DY_SIT})">' + mirai_top(g, sk) + "</g>"]


# ------------------------------------------------------------------ ماما: الذراعان طبقة مستقلة بحدّها (الكمّ البنفسجي على الفستان البنفسجي)
ARM_RE = re.compile(r'<path d="M\d+ \d+ Q [^"]*" fill="none" stroke="#3a2416"[^>]*/><path d="M\d+ \d+ Q [^"]*" fill="none" stroke="url\(#purple\)"[^>]*/>(?:<circle [^>]*/>){1,2}')


def mom_stand(g):
    s = B.mom_body(g)
    arms = ARM_RE.findall(s)
    assert len(arms) == 2, len(arms)
    for a in arms:
        s = s.replace(a, "")
    return [s, "".join(arms)]


# ------------------------------------------------------------------ ماما منخفضة على ركبتيها
DY_KNEEL = 430


def mom_kneel(g):
    (lc, le), (rc, re_) = g
    sk = "url(#skinS)"
    body = f"""
<g transform="translate(0 {DY_KNEEL})">
<!-- جاثية: الثوب ينبسط على الأرض حولها، والركبتان بارزتان تحت القماش في الأمام -->
<path d="M196 590 Q 300 556 404 590 L444 880 Q 548 950 556 1000 Q 480 1022 412 1008 Q 372 1034 300 1012 Q 228 1034 188 1008 Q 120 1022 44 1000 Q 52 950 156 880 Z" fill="url(#purple)"/>
<path d="M252 880 Q 236 950 238 1018 M348 880 Q 364 950 362 1018 M156 900 Q 120 950 110 1006 M444 900 Q 480 950 490 1006" fill="none" stroke="#6b4d93" stroke-width="5" opacity=".7"/>
<path d="M214 820 Q 300 836 386 820 L390 862 Q 300 878 210 862 Z" fill="#e9c46a"/>
<circle cx="300" cy="846" r="14" fill="#e9c46a"/>
</g>
"""
    arms = (f'<g transform="translate(0 {DY_KNEEL})">' + B.arm((206, 600), lc, le, "url(#purple)", sk, w=58, cuff="#e9c46a", hand_r=30)
            + B.arm((394, 600), rc, re_, "url(#purple)", sk, w=58, cuff="#e9c46a", hand_r=30) + "</g>")
    return [body, arms]


# ------------------------------------------------------------------ الإيماءات
def walk_g(sl, sr, cx, k=1.0):
    g = B.gestures(sl, sr, (sl[0] - 22, 705), (sr[0] + 22, 705))
    g.update({
        "walk_a": (((sl[0] - 50 * k, sl[1] + 80), (sl[0] - 80 * k, sl[1] + 160)), ((sr[0] + 20 * k, sr[1] + 100), (sr[0] + 50 * k, sr[1] + 175))),
        "walk_b": (((sl[0] - 20 * k, sl[1] + 100), (sl[0] - 50 * k, sl[1] + 175)), ((sr[0] + 50 * k, sr[1] + 80), (sr[0] + 80 * k, sr[1] + 160))),
        "hold": (((sl[0] + 10, sl[1] + 120), (cx - 40, sl[1] + 150)), ((sr[0] - 10, sr[1] + 120), (cx + 40, sr[1] + 150))),
        "offer": (((sl[0] + 10, sl[1] + 60), (cx - 50, sl[1] + 80)), ((sr[0] + 60, sr[1] + 40), (sr[0] + 120, sr[1] + 60))),
    })
    return g


def shift(g, dy):
    return {k: tuple(((c[0], c[1] + dy), (e[0], e[1] + dy)) for c, e in v) for k, v in g.items()}


SL_S, SR_S, SL_M, SR_M = (172, 520), (348, 520), (182, 520), (338, 520)
GS = walk_g(SL_S, SR_S, 260)
GM = walk_g(SL_M, SR_M, 260)

# جالس على العشب: اليدان على القدم المرفوعة / على العشب / على الركبة
SIT_S = shift({
    "hold_foot": (((SL_S[0] + 40, SL_S[1] + 160), (344, 700)), ((SR_S[0] + 26, SR_S[1] + 90), (398, 670))),
    "rest": (((SL_S[0] - 50, SL_S[1] + 100), (100, 700)), ((SR_S[0] + 50, SR_S[1] + 100), (420, 700))),
    "standing": (((SL_S[0] - 50, SL_S[1] + 100), (100, 700)), ((SR_S[0] + 60, SR_S[1] + 60), (400, 560))),
}, 0)
BENCH_S = shift({
    "rest": (((SL_S[0] - 60, SL_S[1] + 90), (96, 720)), ((SR_S[0] + 60, SR_S[1] + 90), (424, 720))),
    "happy": (((SL_S[0] - 90, SL_S[1] - 20), (SL_S[0] - 125, SL_S[1] - 140)), ((SR_S[0] + 90, SR_S[1] - 20), (SR_S[0] + 125, SR_S[1] - 140))),
    "reach": (((SL_S[0] - 40, SL_S[1] + 150), (150, 760)), ((SR_S[0] + 40, SR_S[1] + 150), (370, 760))),
}, 0)
BENCH_S["standing"] = BENCH_S["rest"]
SIT_M = shift({
    "shoe": (((SL_M[0] - 70, SL_M[1] + 100), (86, 690)), ((SR_M[0] - 40, SR_M[1] + 170), (120, 700))),
    "standing": (((SL_M[0] - 40, SL_M[1] + 110), (120, 720)), ((SR_M[0] + 40, SR_M[1] + 110), (400, 720))),
}, 0)
GMOM = B.gestures((206, 600), (394, 600), (176, 880), (424, 880), up=230)
GMOM.update({"point_down": (((150, 720), (120, 840)), ((470, 700), (520, 860)))})
KNEEL = shift({
    "pat": (((150, 760), (110, 900)), ((520, 700), (700, 760))),
    "care": (((180, 800), (210, 950)), ((420, 800), (390, 950))),
    "standing": (((176, 760), (176, 880)), ((424, 760), (424, 880))),
    "reach_r": (((300, 700), (500, 690)), ((500, 600), (690, 640))),
}, 0)


UNDER = re.compile(r'<path [^>]*stroke="#3a2416"[^>]*/>')


def silhouette(s):
    """طبقة واحدة بحدّ خارجي متّصل: تُحذف خطوط الحدّ الداخلية (تحت الأذرع والسيقان)، ويُرسم الحدّ حول الشكل كلّه دفعة واحدة."""
    # تُحذف حدود الأطراف الداخلية فيبقى حدّ خارجي واحد متصل، إلا ذراعاً تعبر فوق الجذع فيُرسم لها حدّها (عبر ARM_X)
    return f'<g filter="url(#ol)" stroke="none">{UNDER.sub(lambda m: m.group(0) if "data-x" in m.group(0) else "", s)}</g>'


def variant(base, body, g, head_dy=0):
    """body تعيد نصاً (طبقة واحدة) أو قائمة طبقات، لكل طبقة حدّها الخارجي (مثل الساق واليدين أمام الجسم)."""
    c = dict(base)

    def wrapped(arms, body=body):
        out = body(arms)
        return "".join(silhouette(x) for x in (out if isinstance(out, list) else [out]))
    c["body"], c["g"], c["head_dy"] = wrapped, g, head_dy
    return c


CH = {
    "sanad_bare": variant(B.CHARS["sanad"], sanad_stand("bare"), GS),
    "sanad_shoe": variant(B.CHARS["sanad"], sanad_stand("shoe"), GS),
    "sanad_grass": variant(B.CHARS["sanad"], sanad_grass, SIT_S, DY_SIT),
    "sanad_bench_bare": variant(B.CHARS["sanad"], sanad_bench("bare", "bare"), BENCH_S, DY_BENCH),
    "sanad_bench_band": variant(B.CHARS["sanad"], sanad_bench("band", "bare"), BENCH_S, DY_BENCH),
    "sanad_bench_shoe": variant(B.CHARS["sanad"], sanad_bench("shoe", "shoe"), BENCH_S, DY_BENCH),
    "mirai": variant(B.CHARS["mirai"], mirai_stand, GM),
    "mirai_grass": variant(B.CHARS["mirai"], mirai_grass, SIT_M, DY_SIT),
    "mama": variant(B.CHARS["mama"], mom_stand, GMOM),
    "mama_kneel": dict(variant(B.CHARS["mama"], mom_kneel, KNEEL, DY_KNEEL), W=760),
}

if __name__ == "__main__":
    B.HERE = OUT
    B.CHARS.clear()
    B.CHARS.update(CH)
    B.build(sys.argv[1:] or None)
