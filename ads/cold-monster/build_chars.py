"""شخصيات أغنية «وحش البرد»: سند وميراي بملابس الشتاء، ماما وبابا (المعتمدان + إيماءات إضافية)،
وحش البرد، وأربعة أطفال للرقص الجماعي. كلها بأسلوب الشخصيات المعتمدة (ads/characters/2d/build_2d.py).

    python3 build_chars.py            # يكتب chars/<id>/character.json + PNG
"""
import copy
import math
import os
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
<linearGradient id="puffer" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4845f"/><stop offset="1" stop-color="#d95d39"/></linearGradient>
<linearGradient id="coatM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c77dff"/><stop offset="1" stop-color="#9d4edd"/></linearGradient>
<linearGradient id="fur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e8f6ff"/><stop offset="1" stop-color="#a9d6f5"/></linearGradient>
<linearGradient id="furD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfe3fa"/><stop offset="1" stop-color="#7fbbe6"/></linearGradient>
<radialGradient id="belly" cx=".5" cy=".4" r=".6"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#d4ecfb"/></radialGradient>
<linearGradient id="skinK1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c98f63"/><stop offset="1" stop-color="#b27548"/></linearGradient>
<linearGradient id="skinK2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6d2b4"/><stop offset="1" stop-color="#ebbd98"/></linearGradient>
<linearGradient id="hairK1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a2a22"/><stop offset="1" stop-color="#1e1410"/></linearGradient>
<linearGradient id="hairK2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0a85a"/><stop offset="1" stop-color="#b97c34"/></linearGradient>
<linearGradient id="hairK3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c8643a"/><stop offset="1" stop-color="#93431f"/></linearGradient>
<pattern id="quilt" width="40" height="44" patternUnits="userSpaceOnUse"><path d="M0 43 H40" stroke="#a8432a" stroke-width="4" opacity=".55"/></pattern>
<pattern id="stripes" width="36" height="36" patternUnits="userSpaceOnUse" patternTransform="rotate(90)"><rect width="12" height="36" fill="#2ec4b6"/><rect x="12" width="12" height="36" fill="#ffd166"/><rect x="24" width="12" height="36" fill="#ef476f"/></pattern>
<pattern id="knit" width="16" height="14" patternUnits="userSpaceOnUse"><path d="M0 0 L8 10 L16 0" fill="none" stroke="#000" stroke-width="2.5" opacity=".15"/></pattern>
<pattern id="snowdots" width="60" height="60" patternUnits="userSpaceOnUse"><circle cx="12" cy="14" r="5" fill="#fff" opacity=".8"/><circle cx="42" cy="40" r="3.5" fill="#fff" opacity=".7"/><circle cx="38" cy="10" r="2.5" fill="#fff" opacity=".6"/></pattern>
"""


# ------------------------------------------------------------------ إيماءات إضافية مشتركة
def extra_gestures(sl, sr, cx, up=170, scale=1.0):
    k = scale
    chest = sl[1] + 140 * k
    return {
        "clap": (((sl[0] + 30 * k, chest + 10 * k), (cx - 20 * k, chest - 10 * k)), ((sr[0] - 30 * k, chest + 10 * k), (cx + 20 * k, chest - 10 * k))),
        "clap_open": (((sl[0] - 40 * k, sl[1] + 90 * k), (sl[0] - 70 * k, chest - 30 * k)), ((sr[0] + 40 * k, sr[1] + 90 * k), (sr[0] + 70 * k, chest - 30 * k))),
        "run_a": (((sl[0] - 70 * k, sl[1] + 40 * k), (sl[0] - 110 * k, sl[1] - 20 * k)), ((sr[0] + 30 * k, sr[1] + 110 * k), (sr[0] + 60 * k, sr[1] + 170 * k))),
        "run_b": (((sl[0] - 30 * k, sl[1] + 110 * k), (sl[0] - 60 * k, sl[1] + 170 * k)), ((sr[0] + 70 * k, sr[1] + 40 * k), (sr[0] + 110 * k, sr[1] - 20 * k))),
        "hold": (((sl[0] + 10 * k, chest + 30 * k), (cx - 26 * k, chest + 10 * k)), ((sr[0] - 10 * k, chest + 30 * k), (cx + 26 * k, chest + 10 * k))),
        "hug": (((sl[0] - 70 * k, sl[1] + 20 * k), (sl[0] - 125 * k, sl[1] + 100 * k)), ((sr[0] + 70 * k, sr[1] + 20 * k), (sr[0] + 125 * k, sr[1] + 100 * k))),
        "wave_b": (((sl[0] - 80 * k, sl[1] - 20 * k), (sl[0] - 120 * k, sl[1] - up * k)), ((sr[0] + 30 * k, sr[1] + 110 * k), (sr[0] + 20 * k, sr[1] + 185 * k))),
        "jump": (((sl[0] - 100 * k, sl[1] - 40 * k), (sl[0] - 90 * k, sl[1] - up * k - 20 * k)), ((sr[0] + 100 * k, sr[1] - 40 * k), (sr[0] + 90 * k, sr[1] - up * k - 20 * k))),
    }


def with_extra(c, sl, sr, cx, up=170, scale=1.0):
    c = dict(c)
    g = dict(c["g"])
    g.update(extra_gestures(sl, sr, cx, up, scale))
    c["g"] = g
    return c


# ------------------------------------------------------------------ سند بملابس الشتاء
SANAD_HAT = """
<g transform="translate({hx} 0)">
<path d="M196 874 Q 192 726 370 712 Q 548 726 544 874 Z" fill="#e63946"/>
<path d="M196 874 Q 192 726 370 712 Q 548 726 544 874 Z" fill="url(#knit)" stroke="none"/>
<path d="M240 772 Q 370 728 500 772" fill="none" stroke="#fff" stroke-width="12" opacity=".9"/>
<rect x="186" y="824" width="368" height="56" rx="26" fill="#f1faee"/>
<path d="M214 830 V874 M246 830 V874 M278 830 V874 M310 830 V874 M342 830 V874 M374 830 V874 M406 830 V874 M438 830 V874 M470 830 V874 M502 830 V874 M530 830 V874" stroke="#cfd8d3" stroke-width="4"/>
<circle cx="370" cy="712" r="27" fill="#f1faee"/><path d="M356 704 q 14 -8 28 0 M352 720 q 18 8 36 0" fill="none" stroke="#cfd8d3" stroke-width="4"/>
</g>
"""


def sanad_w_body(g):
    (lc, le), (rc, re_) = g
    glove = "#ffd166"
    return f"""
<path d="M166 1032 Q 160 960 204 950 L246 950 Q 254 996 246 1032 Z" fill="#7a4b2a"/>
<path d="M352 1032 Q 360 960 316 950 L274 950 Q 266 996 274 1032 Z" fill="#7a4b2a"/>
<path d="M166 1032 H246 M274 1032 H352" stroke-width="8"/>
<path d="M196 950 Q 222 936 250 950 L250 966 Q 222 978 196 966 Z M270 950 Q 298 936 324 950 L324 966 Q 298 978 270 966 Z" fill="#f1faee" stroke-width="5"/>
<path d="M175 700 H345 L340 952 H282 L262 790 L240 952 H178 Z" fill="url(#jeans)"/>
{B.arm((172, 520), lc, le, "url(#puffer)", glove, w=60, cuff="#a8432a")}
<path d="M140 484 Q 260 450 380 484 L392 748 Q 260 772 128 748 Z" fill="url(#puffer)"/>
<path d="M140 484 Q 260 450 380 484 L392 748 Q 260 772 128 748 Z" fill="url(#quilt)" stroke="none"/>
<path d="M260 482 V762" stroke-width="6"/><circle cx="260" cy="530" r="9" fill="#ddd" stroke-width="4"/>
<path d="M190 600 L214 680 M330 600 L306 680" stroke="#a8432a" stroke-width="6"/>
<path d="M196 470 Q 260 446 324 470 Q 326 506 260 512 Q 194 506 196 470 Z" fill="#a8432a"/>
<path d="M300 610 l8 -16 l8 16 l17 2 l-13 11 l4 17 l-16 -9 l-16 9 l4 -17 l-13 -11 Z" fill="#ffd25a" stroke-width="3"/>
{B.arm((348, 520), rc, re_, "url(#puffer)", glove, w=60, cuff="#a8432a")}
<rect x="230" y="428" width="60" height="62" rx="20" fill="url(#skinS)"/>
"""


# ------------------------------------------------------------------ ميراي بملابس الشتاء
MIRAI_HAT = """
<g transform="translate({hx} 0)">
<path d="M556 888 Q 552 762 720 734 Q 888 762 884 888 Z" fill="#ffafcc"/>
<path d="M556 888 Q 552 762 720 734 Q 888 762 884 888 Z" fill="url(#knit)" stroke="none"/>
<path d="M600 808 Q 720 768 840 808" fill="none" stroke="#fff" stroke-width="12"/><path d="M590 840 Q 720 794 850 840" fill="none" stroke="#cdb4db" stroke-width="12"/>
<rect x="546" y="846" width="348" height="50" rx="24" fill="#fff"/>
<circle cx="720" cy="720" r="30" fill="#fff"/>
<g fill="#e8d83a" stroke-width="4"><circle cx="836" cy="874" r="12"/><circle cx="604" cy="874" r="12"/></g>
</g>
"""


def mirai_w_body(g):
    (lc, le), (rc, re_) = g
    mitt = "#2ec4b6"
    return f"""
<path d="M220 818 L216 960 M300 818 L306 960" stroke="{INK}" stroke-width="52" fill="none"/>
<path d="M220 818 L216 960 M300 818 L306 960" stroke="#e9c46a" stroke-width="40" fill="none"/>
<path d="M172 1030 Q 166 960 200 950 L244 950 Q 250 996 242 1030 Z" fill="#fff"/>
<path d="M348 1030 Q 354 960 320 950 L276 950 Q 270 996 278 1030 Z" fill="#fff"/>
<path d="M172 1030 H242 M278 1030 H348" stroke-width="8"/><path d="M190 962 H236 M284 962 H330" stroke="#cdb4db" stroke-width="8"/>
{B.arm((182, 520), lc, le, "url(#coatM)", mitt, w=54, cuff="#fff", hand_r=27)}
<path d="M170 486 Q 260 462 350 486 L392 832 Q 260 860 128 832 Z" fill="url(#coatM)"/>
<path d="M134 812 Q 260 840 386 812 L390 836 Q 260 864 130 836 Z" fill="#fff" stroke-width="5"/>
<path d="M260 500 V840" stroke-width="5"/>
<g fill="#ffd166" stroke-width="4"><rect x="238" y="600" width="44" height="12" rx="6"/><rect x="238" y="660" width="44" height="12" rx="6"/><rect x="238" y="720" width="44" height="12" rx="6"/></g>
<path d="M182 690 Q 200 700 214 690 M306 690 Q 320 700 338 690" fill="none" stroke="#7b2cbf" stroke-width="6"/>
<path d="M190 466 Q 260 440 330 466 L 336 506 Q 260 530 184 506 Z" fill="url(#stripes)" stroke-width="6"/>
<path d="M300 500 L312 640 L276 640 L270 506 Z" fill="url(#stripes)" stroke-width="6"/>
<path d="M276 640 l-4 18 M288 640 l0 18 M300 640 l2 18 M312 640 l6 18" stroke="#ef476f" stroke-width="5"/>
{B.arm((338, 520), rc, re_, "url(#coatM)", mitt, w=54, cuff="#fff", hand_r=27)}
<rect x="234" y="428" width="52" height="56" rx="18" fill="url(#skinM)"/>
"""


def winter_variant(base, hat, body):
    c = dict(base)
    c["head"] = base["head"] + hat
    c["body"] = body
    return c


sl_s, sr_s = (172, 520), (348, 520)
sl_m, sr_m = (182, 520), (338, 520)
CH = {}
CH["sanad"] = with_extra(B.CHARS["sanad"], sl_s, sr_s, 260)
CH["mirai"] = with_extra(B.CHARS["mirai"], sl_m, sr_m, 260)
CH["sanad_w"] = with_extra(winter_variant(B.CHARS["sanad"], SANAD_HAT, sanad_w_body), sl_s, sr_s, 260)
CH["mirai_w"] = with_extra(winter_variant(B.CHARS["mirai"], MIRAI_HAT, mirai_w_body), sl_m, sr_m, 260)
CH["mama"] = with_extra(B.CHARS["mama"], (206, 600), (394, 600), 300, up=230, scale=1.15)
CH["baba"] = with_extra(B.CHARS["baba"], (190, 580), (410, 580), 300, up=240, scale=1.15)


# ------------------------------------------------------------------ أطفال الرقص الجماعي (ألوان مختلفة)
def recolor(c, name, skin, hair, swaps):
    k = dict(c)
    k["name"] = name
    head = c["head"].replace(c["skin"], skin)
    for a, b in (("url(#hairS)", hair), ("url(#hairM)", hair)):
        head = head.replace(a, b)
    for a, b in swaps:
        head = head.replace(a, b)
    k["head"] = head
    base_body = c["body"]

    def body(g, base_body=base_body, src=c["skin"]):
        s = base_body(g).replace(src, skin)
        for a, b in swaps:
            s = s.replace(a, b)
        return s
    k["body"] = body
    k["skin"] = skin
    e = dict(c["eyes"])
    e["skin"] = skin
    k["eyes"] = e
    return k


CH["kid1"] = recolor(CH["sanad_w"], "طفل ١", "url(#skinK1)", "url(#hairK1)", [("#e63946", "#2a9d8f"), ("url(#puffer)", "url(#teal)"), ("#a8432a", "#1f7268"), ("#ffd166", "#f4a261")])
CH["kid2"] = recolor(CH["mirai_w"], "طفلة ٢", "url(#skinK2)", "url(#hairK2)", [("#ffafcc", "#ffd166"), ("url(#coatM)", "url(#teal)"), ("#2ec4b6", "#ef476f")])
CH["kid3"] = recolor(CH["sanad_w"], "طفل ٣", "url(#skinK2)", "url(#hairK3)", [("#e63946", "#3a86ff"), ("url(#puffer)", "url(#purple)"), ("#a8432a", "#5a3d8a"), ("#ffd166", "#06d6a0")])
CH["kid4"] = recolor(CH["mirai_w"], "طفلة ٤", "url(#skinK1)", "url(#hairK1)", [("#ffafcc", "#06d6a0"), ("url(#coatM)", "url(#puffer)"), ("#2ec4b6", "#3a86ff")])


# ------------------------------------------------------------------ وحش البرد
def fluffy(cx, cy, rx, ry, n=22, bump=0.09, rot=0.0):
    """شكل منفوش مثل الثلج: قوس صغير بين كل نقطتين على محيط قطع ناقص."""
    pts = []
    for i in range(n):
        a = rot + 2 * math.pi * i / n
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ox, oy = mx - cx, my - cy
        L = math.hypot(ox, oy) or 1
        b = bump * (rx + ry) / 2
        d += f" Q {mx + ox / L * b:.1f} {my + oy / L * b:.1f} {x1:.1f} {y1:.1f}"
    return d + " Z"


MW, MH = 900, 1150
MON_HEAD = """
<g transform="translate({hx} 0)">
<path d="M330 214 Q 300 150 318 96 Q 332 140 370 176 Z" fill="#c8813a"/>
<path d="M570 214 Q 600 150 582 96 Q 568 140 530 176 Z" fill="#c8813a"/>
<path d="M318 96 Q 326 118 338 132 M582 96 Q 574 118 562 132" stroke="#f2d0a4" stroke-width="5" fill="none"/>
</g>
<path d="{headfur}" fill="url(#fur)"/>
<path d="{headfur}" fill="url(#snowdots)" stroke="none"/>
<g transform="translate({hx} 0)"><path d="M400 168 Q 420 120 446 150 Q 460 110 486 150 Q 510 126 512 176" fill="url(#fur)" stroke-width="6"/></g>
<path d="M{nx} 380 Q {nx2} 366 {nx3} 402 Q {nx2} 420 {nx} 406 Z" fill="#f4845f" stroke-width="6"/>
<ellipse cx="{c1}" cy="420" rx="40" ry="22" fill="url(#cheek)" stroke="none"/><ellipse cx="{c2}" cy="420" rx="40" ry="22" fill="url(#cheek)" stroke="none"/>
"""


def monster_body(g):
    (lc, le), (rc, re_) = g
    return f"""
<path d="{fluffy(330, 1080, 96, 56, 12, 0.12)}" fill="url(#furD)"/><path d="{fluffy(570, 1080, 96, 56, 12, 0.12)}" fill="url(#furD)"/>
<path d="M270 1100 q 14 -24 30 0 M318 1104 q 14 -24 30 0 M552 1104 q 14 -24 30 0 M600 1100 q 14 -24 30 0" fill="none" stroke-width="5"/>
{B.arm((260, 560), lc, le, "url(#furD)", "url(#fur)", w=96, hand_r=50)}
<path d="{fluffy(450, 760, 260, 330, 30, 0.07)}" fill="url(#fur)"/>
<path d="{fluffy(450, 800, 170, 220, 24, 0.05)}" fill="url(#belly)" stroke-width="5"/>
<path d="{fluffy(450, 760, 260, 330, 30, 0.07)}" fill="url(#snowdots)" stroke="none"/>
{B.arm((640, 560), rc, re_, "url(#furD)", "url(#fur)", w=96, hand_r=50)}
"""


def mon_gestures():
    sl, sr = (260, 560), (640, 560)
    return {
        "standing": (((200, 700), (200, 840)), ((700, 700), (700, 840))),
        "roar": (((130, 480), (150, 300)), ((770, 480), (750, 300))),
        "blow": (((150, 600), (110, 720)), ((750, 600), (790, 720))),
        "grab": (((160, 520), (120, 420)), ((740, 520), (800, 430))),
        "shiver": (((330, 700), (420, 760)), ((570, 700), (480, 760))),
        "hello": (((200, 700), (200, 840)), ((780, 480), (790, 300))),
        "surprised": (((250, 420), (330, 360)), ((650, 420), (570, 360))),
        "happy": (((140, 480), (130, 330)), ((760, 480), (770, 330))),
        "run_a": (((150, 560), (100, 480)), ((700, 720), (740, 820))),
        "run_b": (((200, 720), (160, 820)), ((750, 560), (800, 480))),
    }


hf = fluffy(450, 330, 210, 190, 26, 0.07)
CH["monster"] = {
    "name": "وحش البرد", "W": MW, "H": MH, "T": "", "skin": "url(#fur)",
    "head": MON_HEAD,
    "head_args": lambda d: {"hx": d * 0.4, "headfur": hf, "nx": 450 + d, "nx2": 478 + d, "nx3": 500 + d, "c1": 330 + d, "c2": 570 + d},
    "body": monster_body, "g": mon_gestures(),
    "eyes": {"c": [(390, 318), (510, 318)], "rx": 52, "ry": 60, "ir": 32, "pr": 18, "iris": "#2b4a8a", "brow": "#2b4a8a", "bw": 10, "lash": False, "skin": "url(#fur)"},
    "mouth": {"c": (450, 446), "w": 72, "lip": "#7a1f3d"},
}

if __name__ == "__main__":
    B.HERE = OUT
    B.CHARS.clear()
    B.CHARS.update(CH)
    B.build(sys.argv[1:] or None)
