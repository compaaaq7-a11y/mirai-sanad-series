"""«ماما زمانها جاية» — فيديو موسيقي سينمائي 4:35 عمودي، مبني على كلمات الأغنية وإيقاعها.
python3 render.py --still 1.0,3.0   |   python3 render.py --frames A B  (إلى $S/frames)"""
import sys, os, json, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mv"))
import look as L
import cine as C
from look import W, H, dust, smoke, beam, orb, flare, dark_bg, floor, reflection, sunrise_bg, finish, _limb, INK, AMBER, TEAL

S = os.environ.get("S", "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/mv2")
FPS = 30
DUR = 275.6
N = int(DUR * FPS)

# ── التوقيتات من الأغنية ──
_beats = []
try:
    import numpy as np
    _beats = [float(b) for b in np.load(os.path.join(HERE, "beats.npy"))]
except Exception:
    _beats = [0.54 + i * 0.4477 for i in range(620)]
BEATS = _beats
WAKS = json.load(open(os.path.join(HERE, "waks.json"))) if os.path.exists(os.path.join(HERE, "waks.json")) else []
CLIMAX = float(json.load(open(os.path.join(HERE, "marks.json"))).get("climax", 264.2)) if os.path.exists(os.path.join(HERE, "marks.json")) else 264.2

L.DEFS["mbx"] = '<filter id="mbx" x="-30%" y="-10%" width="160%" height="120%"><feGaussianBlur stdDeviation="38 0"/></filter>'
L.DEFS["glow"] = '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'


def cl(x):
    return max(0.0, min(1.0, x))


def ease(u):
    u = cl(u)
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def eout(u):
    return 1 - (1 - cl(u)) ** 3


def ein(u):
    return cl(u) ** 3


def lerp(a, b, u):
    return a + (b - a) * u


def cam(body, sc=1.0, cx=540, cy=960, rot=0.0, dx=0.0, dy=0.0):
    return f'<g transform="translate({540 + dx:.1f},{960 + dy:.1f}) rotate({rot:.2f}) scale({sc:.4f}) translate({-cx:.1f},{-cy:.1f})">{body}</g>'


def put(svg, x, y, sc, flip=False, rot=0.0):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-sc if flip else sc:.3f},{sc:.3f})">{svg}</g>'


def honk(t):
    """قوّة «واك» عند زمن t (0..1)، تُستخدم لفتح منقارَي الوزّة والبطّة."""
    h = 0.0
    for w in WAKS:
        d = t - w
        if -0.03 < d < 0.35:
            h = max(h, eout(d / 0.08) * (1 - cl((d - 0.12) / 0.23)))
    return h


def beat_pulse(t, width=0.18):
    for b in BEATS:
        if 0 <= t - b < width:
            return 1 - (t - b) / width
        if b > t:
            break
    return 0.0


def bg_black():
    return f'<rect x="-900" y="-900" width="{W + 1800}" height="{H + 1800}" fill="#020406"/>'


# ───────────────────────── عناصر المشاهد ─────────────────────────
def outside(t, glow=0.2, light_x=None):
    o = dark_bg(t, glow) + C.city_night(t, 1350, 4)
    if light_x is not None:
        o += orb(light_x, 520 + math.sin(t * 0.7) * 30, 16, "#FFE6B0")
    return o + dust(t, 30, 9, col="#FFE6B0", speed=0.4)


def room(t, child_svg, light_x=820, stage=None, glow=0.2):
    """غرفة الطفل المظلمة: نافذة على المدينة، ضوء يتحرّك خلفها، ومسرح ظلّ اختياري على الجدار."""
    o = bg_black()
    if stage:
        o += stage
    o += C.window(t, 540, 820, 640, 780, outside(t, glow, light_x))
    o += beam(light_x, 520, 10, 600, 1500, 28 + (light_x - 820) * 0.03, "beamA", 0.32)
    o += f'<rect x="-900" y="1480" width="{W + 1800}" height="1400" fill="#04070A"/>'
    o += child_svg + dust(t, 60, 1)
    return o


def alley(t, body, glow=0.6, beams=((300, 12, 0.8), (800, -10, 0.5)), lit=0.15, seed=8):
    o = dark_bg(t, glow) + C.city_night(t, 1300, seed, lit=lit)
    for x, a, op in beams:
        o += beam(x, -50, 60, 520, 1700, a, op=op)
    return o + floor() + smoke(t, op=0.45) + body + dust(t, 80, 3)


def mom(t, walk=1.0, **kw):
    kw.setdefault("rim", 0.9)
    return C.mother(t, walk=walk, honk_g=honk(t), honk_d=honk(t - 0.05), **kw)


def stage_wall(t, tale, op=1.0, r=380, y=760):
    return C.shadow_stage(540, y, r, tale, op=op)


# ── حكايات مسرح الظلّ (إحداثيات داخل دائرة مركزها 540,760) ──
def cup(x, y, tilt=0.0, sc=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({tilt:.1f}) scale({sc})"><path d="M-22,-40 L22,-40 L17,20 L-17,20 Z" fill="{INK}"/>'
            f'<path d="M22,-28 Q42,-20 22,4" fill="none" stroke="{INK}" stroke-width="7"/></g>')


def tale_milk(t, u, phase):
    """ولد اللبن: phase 0 رجلان كالخيط يتمايل، 1 يرفض الكوب، 2 الأم تقدّم الكوب صباحاً، 3 يشرب، 4 يقوى ويجري."""
    o = ""
    if phase == 0:
        wob = math.sin(t * 3.2) * 7
        o += put(C.child(t, "stand", legw=0.32), 540, 1080, 1.25, rot=wob)
    elif phase == 1:
        o += put(C.child(t, "stand", legw=0.32, arm_l=0.5 * (0.5 + 0.5 * math.sin(t * 6))), 500, 1080, 1.25, rot=math.sin(t * 9) * 4)
        o += cup(lerp(640, 720, ease(u)), 830, lerp(0, 25, ease(u)))
    elif phase == 2:
        o += f'<circle cx="{lerp(300, 420, ease(u)):.0f}" cy="{lerp(600, 520, ease(u)):.0f}" r="60" fill="#FFF1CF"/>'
        o += put(C.mother(t, carry=False, arms=0.35, col=INK, shawl=INK), 700, 1100, 0.62, flip=True)
        o += put(C.child(t, "stand", legw=0.32), 470, 1100, 1.05) + cup(600, 900)
    elif phase == 3:
        o += put(C.child(t, "stand", legw=lerp(0.32, 0.7, ease(u)), look_up=0.6), 520, 1080, 1.25)
        o += cup(590, lerp(760, 700, ease(u)), lerp(0, -70, ease(u * 2)))
    else:
        x = lerp(260, 820, ease(u))
        o += put(C.child(t, "run", walk=1.3, legw=1.15), x, 1090 - abs(math.sin(t * 9)) * 30, 1.2)
    return o


def tale_match(t, u, phase):
    """أحمد والكبريت: 0 يلعب بالعلبة والأخت تراقب، 1 الشعلة تكبر، 2 اللسعة ويسقط العود، 3 يعطي العلبة للأم."""
    o = ""
    if phase in (0, 1, 2):
        sis = C.child(t, "stand", girl=True, arms=0.35 if phase < 2 else 0.8)
        o += put(sis, 330, 1090, 0.95)
        jerk = ease(u * 3) if phase == 2 else 0.0
        o += put(C.child(t, "stand", arm_l=None, arms=0.12 + 0.6 * jerk), 640, 1090, 1.1, flip=True)
        hx, hy = 572, 918 - 160 * jerk
        fx, fy = (lerp(590, 610, u), lerp(880, 1060, ein(u))) if phase == 2 else (592, 868)
        o += f'<path d="M{hx},{hy} L{fx},{fy}" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>' if phase < 2 or u < 0.15 else \
            f'<path d="M{fx - 6},{fy + 30} L{fx},{fy}" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
        fl = (0.8 + 0.2 * math.sin(t * 23)) * (1.0 + (1.5 * ease(u) if phase == 1 else 0)) * (1 - ein(u) if phase == 2 else 1)
        if fl > 0.02:
            o += (f'<ellipse cx="{fx}" cy="{fy - 18 * fl:.0f}" rx="{12 * fl:.1f}" ry="{26 * fl:.1f}" fill="#FF9A2E" filter="url(#glow)"/>'
                  f'<ellipse cx="{fx}" cy="{fy - 12 * fl:.0f}" rx="{5 * fl:.1f}" ry="{12 * fl:.1f}" fill="#FFF1B0"/>')
    else:
        o += put(C.mother(t, carry=False, arms=0.15, col=INK, shawl=INK), 650, 1100, 0.66, flip=True)
        o += put(C.child(t, "stand", arms=lerp(0.3, 0.75, ease(u))), 440, 1100, 1.05)
        o += f'<rect x="{lerp(500, 560, ease(u)):.0f}" y="{lerp(760, 640, ease(u)):.0f}" width="44" height="28" fill="{INK}"/>'
    return o


def steps_svg(n=6, x0=260, y0=1100, w=90, h=60):
    return "".join(f'<rect x="{x0 + i * w}" y="{y0 - (i + 1) * h}" width="{w + 2}" height="{(i + 1) * h + 200}" fill="{INK}"/>' for i in range(n))


def tale_suad(t, u, phase):
    """سعاد: 0 شاردة والكتب تطير، 1 أسفل درجات الضوء، 2 تذاكر تحت المصباح، 3 تصعد، 4 في القمّة ونجمة."""
    o = ""
    if phase == 0:
        o += f'<rect x="420" y="900" width="260" height="20" fill="{INK}"/><rect x="430" y="920" width="14" height="180" fill="{INK}"/><rect x="656" y="920" width="14" height="180" fill="{INK}"/>'
        o += put(C.child(t, "sit", girl=True, look_up=-0.3), 520, 1110, 0.95, flip=True)
        for k in range(2):
            bx = lerp(560, 860 + 80 * k, ease(u)); by = lerp(880, 480 - 90 * k, ease(u))
            o += f'<g transform="translate({bx:.0f},{by:.0f}) rotate({lerp(0, 240 + 90 * k, u):.0f})"><path d="M-30,-20 L0,-10 L30,-20 L30,18 L0,26 L-30,18 Z" fill="{INK}"/></g>'
    elif phase in (1, 3, 4):
        o += steps_svg()
        rnd = random.Random(4)
        for i in range(6):
            if phase == 1 or i < 5:
                o += put(C.child(t + i, "stand", girl=rnd.random() < 0.5), 305 + i * 90, 1100 - (i + 1) * 60, 0.42)
        step = 0 if phase == 1 else (lerp(0, 5, ease(u)) if phase == 3 else 5)
        sx = 305 + step * 90 - 70
        sy = 1100 - (step + 1) * 60 - abs(math.sin(u * math.pi * 5)) * 20 * (phase == 3)
        o += put(C.child(t, "stand", girl=True, arms=0.8 if phase == 4 else 0.1), sx, sy, 0.5)
        if phase == 4:
            r = 30 + 10 * ease(u)
            pts = " ".join(f"{sx + math.cos(math.radians(-90 + 36 * i)) * (r if i % 2 == 0 else r * 0.45):.0f},{sy - 280 + math.sin(math.radians(-90 + 36 * i)) * (r if i % 2 == 0 else r * 0.45):.0f}" for i in range(10))
            o += f'<polygon points="{pts}" fill="#FFB347" filter="url(#glow)"/>'
    else:  # phase 2: تذاكر تحت المصباح
        o += f'<path d="M500,640 L580,640 L560,700 L520,700 Z" fill="{INK}"/><rect x="536" y="560" width="8" height="80" fill="{INK}"/>'
        o += f'<polygon points="520,700 560,700 640,960 440,960" fill="#FFB347" opacity="0.25"/>'
        o += f'<rect x="420" y="960" width="260" height="20" fill="{INK}"/>'
        o += put(C.child(t, "sit", girl=True, look_up=-0.5), 520, 1170, 0.95, flip=True)
        o += f'<g transform="translate(560,{946 - 4 * math.sin(t * 2):.0f})"><path d="M-40,-10 L0,0 L40,-10 L40,6 L0,16 L-40,6 Z" fill="{INK}"/></g>'
    return o


# ───────────────────────── اللقطات ─────────────────────────
def sh_open(t, lt, u):
    ox, oy = lerp(220, 620, ease(u)), lerp(560, 820, ease(u)) + math.sin(t * 0.9) * 20
    body = dark_bg(t, 0.08 * u) + smoke(t, op=0.25) + beam(ox, oy, 8, 420, 1100, lerp(14, -6, ease(u)), op=0.35 * ease(u * 1.5)) + orb(ox, oy, 20, op=eout(u * 2)) + dust(t, 90, 1, speed=0.5)
    return cam(body, lerp(1.0, 1.22, ease(u)), ox, oy), 0.0


def sh_room_wide(t, lt, u):
    ch = put(C.child(t, "sit", rim=0.9, rimcol="#9FE3E6", look_up=0.5), 470, 1270, 1.1)
    return cam(room(t, ch, lerp(980, 700, ease(u))), lerp(1.0, 1.12, ease(u)), 540, 1000), 0.02


def sh_child_close(t, lt, u):
    ch = put(C.child(t, "sit", rim=1.0, rimcol="#9FE3E6", look_up=0.6 + 0.1 * math.sin(t)), 380, 1700, 2.6)
    body = bg_black() + C.window(t, 700, 760, 900, 1100, outside(t, 0.25, lerp(1000, 560, ease(u)))) + ch + dust(t, 50, 2, speed=0.3)
    return cam(body, lerp(1.05, 1.15, ease(u)), 420, 900), 0.03


def sh_glass(t, lt, u, mom_tiny=False):
    """زجاج النافذة: يد الطفل على الزجاج وانعكاسه، والمدينة خلفه."""
    out = outside(t, 0.25, 760)
    if mom_tiny:
        out += put(mom(t, 1.0, rim=0.6, carry=True), lerp(300, 520, u), 1340, 0.22)
    body = bg_black() + f'<g>{out}</g>'
    body += f'<g opacity="0.10" filter="url(#b4)">{put(C.child(t, "sit", col="#9FE3E6", look_up=0.5), 620, 1700, 1.4, flip=True)}</g>'
    body += C.glass_hand(t, 480, 980, 1.4) if hasattr(C, "glass_hand") else ""
    body += f'<rect x="-900" y="-900" width="2880" height="3720" fill="#9FD9E0" opacity="0.05"/>'
    body += f'<polygon points="{100 + (t * 40) % 600},-100 {170 + (t * 40) % 600},-100 {-200 + (t * 40) % 600},2100 {-270 + (t * 40) % 600},2100" fill="#E8FBFF" opacity="0.08" filter="url(#b12)"/>'
    return cam(body, lerp(1.08, 1.0, ease(u)), 540, 960, dx=lerp(20, -20, ease(u))), 0.05


def sh_alley_wide(t, lt, u):
    sub = mom(t, 1.0)
    y = lerp(1420, 1500, u)
    sc = lerp(0.55, 0.95, ease(u))
    body = alley(t, reflection(sub, 540, y, sc) + put(sub, 540, y, sc), glow=lerp(0.2, 0.6, u))
    return cam(body, lerp(1.0, 1.08, ease(u)), 540, 1150), 0.05


def sh_feet(t, lt, u):
    sub = mom(t, 1.0, wind=1.0)
    x = lerp(300, 760, u)
    body = dark_bg(t, 0.6) + beam(700, -400, 80, 700, 2200, -14, op=0.7) + floor(1500) + smoke(t, op=0.55, y=1500) + reflection(sub, x, 1500, 2.3) + put(sub, x, 1500, 2.3) + dust(t, 70, 5)
    return cam(body, 1.0, 540, 960, dy=-200), 0.08


def sh_mother_med(t, lt, u, track=1.0):
    sub = mom(t, 1.0, wind=1.1, rim=1.0)
    par = -lt * 60 * track
    body = (dark_bg(t, 0.6) + f'<g transform="translate({par:.0f},0)">{C.city_night(t, 1300, 8, lit=0.2)}</g>' + beam(540 + par * 0.5, -60, 60, 560, 1900, 6, op=0.6)
            + floor() + smoke(t, op=0.4) + reflection(sub, 540, 1500, 1.45) + put(sub, 540, 1500, 1.45) + dust(t, 70, 6))
    return cam(body, lerp(1.0, 1.08, ease(u)), 540, 1050), 0.1


def sh_basket(t, lt, u):
    h = honk(t)
    b = C.basket(t, h, honk(t - 0.05))
    body = (dark_bg(t, 0.7) + beam(540, -200, 80, 700, 2200, 0, "beamA", 0.45) + smoke(t, op=0.3)
            + f'<g transform="translate(552,{994 - 10 * h:.0f}) scale(3.4)" opacity="0.9" filter="url(#b4)">{C.basket(t, h, honk(t - 0.05), col=AMBER)}</g>'
            + f'<g transform="translate(560,{1000 - 10 * h:.0f}) scale(3.4)">{b}</g>'
            + dust(t, 60, 8, col="#FFE6B0") + (orb(380, 640, 20 * h, "#FFE6B0", h) if h > 0.05 else ""))
    return cam(body, lerp(1.0, 1.06, ease(u)) + 0.03 * h, 540, 900), 0.25


def sh_shawl(t, lt, u):
    sub = mom(t, 0.6, wind=1.8, rim=1.0, rimcol=AMBER, shawl_len=1.3)
    body = dark_bg(t, 0.5) + beam(900, -100, 60, 500, 2200, -20, "beamA", 0.5) + put(sub, 1250, 2600, 3.2) + dust(t, 70, 11, col="#FFE6B0")
    return cam(body, 1.0, 540, 960, dx=lerp(60, -60, ease(u))), 0.3


def sh_head(t, lt, u, warm=0.3):
    body = (dark_bg(t, 0.4) + smoke(t, op=0.3) + put(mom(t, 0.0, wind=0.9, rim=1.0, rimcol=AMBER), 470, 2500, 3.0)
            + flare(380, 420, 1500, "#FFC27A", 0.5) + dust(t, 60, 7, col="#FFE6B0"))
    return cam(body, lerp(1.0, 1.1, eout(u)), 540, 560, lerp(-3, 2, ease(u))), warm


def sh_child_run_room(t, lt, u):
    """الطفل يتنقّل في الغرفة بقلق ويقف على أطراف أصابعه عند النافذة."""
    x = lerp(300, 620, ease(u))
    ch = put(C.child(t, "run", walk=0.9, rim=0.9, rimcol="#9FE3E6"), x, 1480, 1.15)
    return cam(room(t, ch, 760, glow=0.3), 1.05, 540, 1100), 0.05


def sh_stage(t, lt, u, tale, phase, watch=True):
    tl = {"milk": tale_milk, "match": tale_match, "suad": tale_suad}[tale](t, u, phase)
    st = stage_wall(t, tl, op=eout(lt / 0.6))
    body = bg_black() + st + dust(t, 60, 7, col="#FFE6B0", speed=0.3)
    if watch:
        body += put(C.child(t, "stand", rim=1.0, rimcol=AMBER, look_up=0.4), 900, 2080, 2.2, flip=True)
    return cam(body, lerp(1.0, 1.06, ease(u)), 540, 860), 0.3


def sh_match_close(t, lt, u):
    """حركة بطيئة: عود كبريت يشتعل، شرر معلّق في الهواء."""
    tt = 134 + lt * 0.3
    ign = eout((u - 0.15) / 0.3)
    hand = f'<path d="{_limb(300, 2000, 380, 1500, 480, 1180, 80, 66, 52)}" fill="{INK}"/><ellipse cx="500" cy="1150" rx="70" ry="60" fill="{INK}"/>'
    hand += f'<path d="M520,1120 L700,900" stroke="#3A2618" stroke-width="16" stroke-linecap="round"/>'
    fl = ign * (0.9 + 0.1 * math.sin(t * 17))
    body = bg_black() + f'<circle cx="704" cy="880" r="{900 * fl:.0f}" fill="{L.rg("mglow", "#FF9A2E", 0.35)}"/>' + hand
    if fl > 0.02:
        body += (f'<ellipse cx="708" cy="{860 - 40 * fl:.0f}" rx="{36 * fl:.1f}" ry="{80 * fl:.1f}" fill="#FF8A1E" filter="url(#glow)"/>'
                 f'<ellipse cx="708" cy="{866 - 26 * fl:.0f}" rx="{14 * fl:.1f}" ry="{38 * fl:.1f}" fill="#FFF1B0"/>')
    body += dust(tt, 80, 31, area=(500, 600, 900, 1100), col="#FFC27A", frozen=True) if ign > 0.1 else ""
    body = body.replace("<circle", f'<circle opacity="{0.3 + 0.7 * ign:.2f}"', 0)
    return cam(body, lerp(1.0, 1.08, ease(u)), 640, 960), 0.5


def sh_eyes(t, lt, u):
    """عينا الطفل في الظلّ يلمع فيهما ضوء الشعلة."""
    ch = C.child(t, "sit", rim=1.0, rimcol=AMBER, look_up=0.1)
    sc = 3.2
    x0, y0 = 470, 800 + 370 * sc
    body = bg_black() + f'<circle cx="900" cy="760" r="800" fill="{L.rg("eg", "#FF9A2E", 0.22)}"/>' + put(ch, x0, y0, sc)
    body += f'<circle cx="{x0 + 34 * sc:.0f}" cy="{y0 - 376 * sc:.0f}" r="9" fill="#FFE6B0" filter="url(#b4)" opacity="{0.6 + 0.4 * math.sin(t * 2.3):.2f}"/>'
    body += f'<circle cx="{x0 + 34 * sc:.0f}" cy="{y0 - 376 * sc:.0f}" r="4" fill="#FFFFFF"/>'
    body += dust(t, 40, 33, col="#FFC27A", frozen=True)
    return cam(body, lerp(1.0, 1.06, ease(u)), 540, 860), 0.4


def sh_city_wide(t, lt, u, warm=0.0):
    sub = mom(t, 1.0, rim=0.8)
    x = lerp(380, 700, u)
    body = (dark_bg(t, 0.3) + C.city_night(t, 1500, 12, lit=0.25, warm=warm) + "".join(beam(bx, 400, 10, 160, 1100, 0, "beamA", 0.35) for bx in (180, 540, 900))
            + floor(1560) + reflection(sub, x, 1560, 0.33) + put(sub, x, 1560, 0.33) + dust(t, 60, 23, speed=0.3))
    return cam(body, lerp(1.0, 1.06, ease(u)), 540, 1250), 0.15 + 0.3 * warm


def shapes(t, cx, cy, u, col="#FFD27A"):
    o = ""
    for k, (n, r, sp) in enumerate([(8, 330, 18), (6, 470, -12), (4, 610, 8)]):
        rr = r * (0.6 + 0.4 * eout(u))
        a0 = t * sp + k * 20
        pts = " ".join(f"{cx + math.cos(math.radians(a0 + 360 / n * i)) * rr:.0f},{cy + math.sin(math.radians(a0 + 360 / n * i)) * rr * 0.9:.0f}" for i in range(n))
        o += f'<polygon points="{pts}" fill="none" stroke="{col}" stroke-width="{5 - k}" opacity="{max(0, 0.5 * eout(u) - k * 0.1):.2f}" filter="url(#glow)"/>'
    return o


def passers(t, lt, y=1500, sc=0.9):
    """ظلال مارّة تعبر الإطار أمام الكاميرا."""
    o = ""
    for k in range(2):
        x = (lt * (900 + 300 * k) + k * 700) % 2600 - 700
        o += put(C.mother(t + k, walk=1.0, carry=False, shawl=INK), x, y + 200, sc * 1.9, flip=k == 1)
    return o


def sh_orbit(t, lt, u, bursts=()):
    sub = mom(t, 0.0, wind=1.3, rim=1.0, rimcol=AMBER)
    ang = lerp(-1, 1, ease(u))
    px = 540 + math.sin(ang * 1.2) * 60
    shift = -ang * 420
    beams = "".join(beam(540 + shift + dx, -80, 40, 420, 1900, a, op=0.5) for dx, a in ((-500, 10), (-150, 4), (200, -4), (550, -10)))
    bs = ""
    for i, b in enumerate(bursts):
        if 0 <= t - b < 1.2:
            bs += dust(0, 45, 40 + i, area=(px - 30, 1000, px + 30, 1060), col="#FFE6B0", frozen=True, burst=(px, 1030, cl((t - b) / 0.9)))
    body = (dark_bg(t, 0.9) + beams + floor() + smoke(t, op=0.4) + shapes(t, px, 1080, cl(lt / 1.5))
            + reflection(sub, px, 1500, 1.0) + put(sub, px, 1500, 1.0) + bs + dust(t, 70, 24) + passers(t, lt))
    return cam(body, lerp(1.0, 1.25, ein(u)), px, 1150, lerp(-3, 3, ease(u))), 0.5


def sh_door_out(t, lt, u):
    """الأم تصل إلى باب البيت في الظلام، شريط ضوء تحته."""
    sub = mom(t, lerp(1.0, 0.0, ease(u * 1.4)), rim=0.9)
    x = lerp(240, 470, ease(u))
    door = (f'<rect x="560" y="700" width="380" height="800" fill="#070B0F"/><rect x="590" y="730" width="320" height="770" fill="#0C1318"/>'
            f'<rect x="590" y="1490" width="320" height="10" fill="#FFC874" filter="url(#b4)"/><circle cx="620" cy="1120" r="12" fill="#2A3A40"/>')
    body = dark_bg(t, 0.3) + C.city_night(t, 1300, 15, lit=0.1) + door + floor() + smoke(t, op=0.35) + put(sub, x, 1500, 1.15) + dust(t, 60, 25)
    return cam(body, lerp(1.0, 1.1, ease(u)), 600, 1150), 0.3


def sh_pause(t, lt, u):
    """صمت قصير قبل الذروة: الظلام كامل، وخيط ذهبي يتّسع من شقّ الباب."""
    cw = lerp(2, 70, ein(u))
    body = bg_black() + f'<rect x="{540 - cw / 2:.0f}" y="300" width="{cw:.0f}" height="1200" fill="#FFE2A8" filter="url(#b12)" opacity="{0.3 + 0.7 * u:.2f}"/><rect x="{540 - cw / 6:.0f}" y="300" width="{cw / 3:.0f}" height="1200" fill="#FFF8E8"/>'
    body += put(C.child(t, "stand", rim=eout(u), rimcol=AMBER, look_up=0.3), 420, 1720, 1.4, flip=True) + dust(t, 40, 26, frozen=True, col="#FFE6B0")
    return cam(body, lerp(1.0, 1.06, ease(u)), 540, 1100), 0.6


def sh_break(t, lt, u):
    """الذروة: الباب ينفجر على شروق ذهبي واسع، الطفل يركض نحو أمّه، حركة بطيئة."""
    tt = CLIMAX + lt * 0.4
    r = lerp(40, 1600, eout(u * 1.4))
    L.DEFS["rv"] = f'<clipPath id="rv"><circle cx="540" cy="1100" r="{r:.0f}"/></clipPath>'
    golden = sunrise_bg(tt, 0.3) + beam(540, 1180, 80, 1400, 1300, 180, "beamA", 0.4)
    m = C.mother(tt, 0.0, 1.8, col="#1A0E0A", arms=lerp(0.2, 0.85, ease(u)), carry=False, kneel=ease(u), shawl_len=1.4)
    k = C.child(tt, "run", walk=0.8, col="#1A0E0A", arms=lerp(0.2, 0.85, ease(u)))
    body = (bg_black() + f'<g clip-path="url(#rv)">{golden}{put(m, 640, 1560, 0.8)}</g>'
            + put(k, lerp(260, 520, ease(u)), 1560 + lerp(260, 0, ease(u)), lerp(1.5, 0.8, ease(u)))
            + dust(0, 110, 27, area=(500, 1060, 580, 1140), col="#FFE6B0", frozen=True, burst=(540, 1100, cl(u * 0.9)))
            + flare(540, 1150, 2000, "#FFC27A", 0.7))
    return cam(body, lerp(1.25, 1.0, eout(u)), 560, 1300), lerp(0.7, 1.0, u)


def sh_embrace(t, lt, u):
    """العناق بحركة بطيئة، الشال يلتفّ حولهما مع الريح، الوزّة والبطّة تطلّان من السلّة."""
    tt = CLIMAX + 2.6 + lt * 0.5
    m = C.mother(tt, 0.0, 1.6, col="#1A0E0A", arms=0.28, carry=False, kneel=1.0, shawl_len=1.5)
    k = C.child(tt, "stand", col="#1A0E0A", arms=0.95, look_up=0.5)
    b = f'<g transform="translate(330,1560) scale(0.7)">{C.basket(tt, honk(t), honk(t - 0.05), col="#1A0E0A")}</g>'
    body = sunrise_bg(tt, 0.4 + 0.2 * u) + beam(540, 1180, 80, 1400, 1300, 180, "beamA", 0.4) + put(k, 560, 1560, 1.0) + put(m, 640, 1560, 1.0, flip=True) + b + dust(tt, 80, 28, col="#FFE6B0", speed=0.3) + flare(540, 1150, 1800, "#FFC27A", 0.55)
    return cam(body, lerp(1.25, 1.15, ease(u)), 560, 1250), 1.0


def sh_end(t, lt, u):
    m = C.mother(t, 0.0, lerp(1.2, 0.5, u), col="#1A0E0A", arms=0.0, carry=True, shawl_len=1.3, honk_g=honk(t), honk_d=honk(t - 0.05))
    k = C.child(t, "stand", col="#1A0E0A", arms=0.0, arm_l=0.55)
    fade = 1 - ease((u - 0.2) / 0.8)
    body = (sunrise_bg(t, 0.6 + 0.4 * ease(u)) + beam(540, 1180, 80, 1400, 1200, 180, "beamA", 0.28)
            + put(m, 580, 1530, 0.5) + put(k, 500, 1530, 0.5)
            + f'<g opacity="{fade:.2f}">{dust(t, 80, 29, col="#FFE6B0", speed=0.3)}</g>' + flare(540, 1150, 1800, "#FFC27A", 0.5))
    out = cam(body, lerp(1.1, 1.0, eout(u)), 540, 1300)
    if u > 0.8:
        out += f'<rect x="-900" y="-900" width="2880" height="3720" fill="#000" opacity="{ein((u - 0.8) / 0.2):.2f}"/>'
    return out, 1.0


# ───────────────────────── الجدول الزمني ─────────────────────────
def beat_cuts(a, b, every=2):
    bs = [x for x in BEATS if a + 0.2 < x < b - 0.2]
    return [a] + bs[every - 1::every] + [b]


SHOTS = []


def add(a, b, fn, *args, **kw):
    SHOTS.append((a, b, (lambda f, ar, k: (lambda t, lt, u: f(t, lt, u, *ar, **k)))(fn, args, kw)))


# 0:00–0:30 ظلام وغموض
add(0.0, 8.0, sh_open)
add(8.0, 16.0, sh_room_wide)
add(16.0, 23.0, sh_child_close)
add(23.0, 30.2, sh_glass)
# 0:30–0:51 اللازمة 1: ظهور الأم
add(30.2, 37.0, sh_alley_wide)
add(37.0, 41.0, sh_feet)
add(41.0, 46.6, sh_mother_med)
add(46.6, 51.3, sh_basket)
# 0:51–1:44 المقطع 1: ولد اللبن (تصاعد)
add(51.3, 58.0, sh_stage, "milk", 0)
add(58.0, 65.0, sh_stage, "milk", 1)
add(65.0, 71.0, sh_mother_med, 1.6)
add(71.0, 78.5, sh_stage, "milk", 2)
add(78.5, 85.5, sh_feet)
add(85.5, 93.0, sh_stage, "milk", 3)
add(93.0, 99.0, sh_stage, "milk", 4)
add(99.0, 102.0, sh_child_run_room)
add(102.0, 104.8, sh_head, 0.25)
# 1:45–2:07 اللازمة 2: الذروة الأولى — قطع على الضربات
PEAK1 = [sh_alley_wide, sh_feet, sh_child_run_room, sh_basket, sh_shawl, sh_child_close, sh_mother_med, sh_head, sh_glass, sh_basket]
cuts = beat_cuts(104.8, 127.0, 4)
for i in range(len(cuts) - 1):
    f = PEAK1[i % len(PEAK1)]
    if f in (sh_basket,) and not any(cuts[i] <= w < cuts[i + 1] for w in WAKS):
        f = sh_shawl
    add(cuts[i], cuts[i + 1], f)
# 2:07–2:14 فاصل: تنفّس
add(127.0, 134.0, sh_room_wide)
# 2:14–3:05 المقطع 2: أحمد والكبريت (منتصف بطيء)
add(134.0, 142.0, sh_match_close)
add(142.0, 150.0, sh_stage, "match", 0)
add(150.0, 158.0, sh_eyes)
add(158.0, 162.0, sh_stage, "match", 1)
add(162.0, 166.0, sh_stage, "match", 2)
add(166.0, 174.0, sh_glass, True)
add(174.0, 180.0, sh_stage, "match", 3)
add(180.0, 185.6, sh_city_wide)
# 3:06–3:28 اللازمة 3: التصاعد الثاني
cuts = beat_cuts(185.6, 208.0, 8)
B3 = [b for b in BEATS if 185.6 < b < 208][3::4]
for i in range(len(cuts) - 1):
    add(cuts[i], cuts[i + 1], [sh_orbit, sh_basket, sh_orbit, sh_feet, sh_orbit, sh_shawl][i % 6], *(() if i % 2 else ()), **({"bursts": B3} if i % 2 == 0 else {}))
# 3:28–4:21 المقطع 3: سعاد + اقتراب الأم
add(208.0, 216.0, sh_stage, "suad", 0)
add(216.0, 223.0, sh_city_wide, 0.4)
add(223.0, 231.0, sh_stage, "suad", 1)
add(231.0, 238.0, sh_mother_med, 1.2)
add(238.0, 244.0, sh_stage, "suad", 2)
add(244.0, 251.0, sh_stage, "suad", 3)
add(251.0, 256.5, sh_stage, "suad", 4)
add(256.5, 261.6, sh_door_out)
add(261.6, CLIMAX, sh_pause)
# 4:24 الذروة والختام
add(CLIMAX, CLIMAX + 2.6, sh_break)
add(CLIMAX + 2.6, CLIMAX + 6.6, sh_embrace)
add(CLIMAX + 6.6, DUR + 0.1, sh_end)


def flashes(t):
    f = 0.0
    if 104.8 <= t < 127 or 185.6 <= t < 208:
        f = 0.1 * beat_pulse(t, 0.12)
    if 0 <= t - CLIMAX < 0.6:
        f = max(f, 0.45 * (1 - eout((t - CLIMAX) / 0.6)))
    return f


def frame(t):
    body, warm = bg_black(), 0.0
    for a, b, fn in SHOTS:
        if a <= t < b:
            body, warm = fn(t, t - a, (t - a) / (b - a))
            break
    fin = finish(t, warm, flashes(t))
    # تلاشٍ قصير بين المشاهد خارج مقاطع القطع على الإيقاع
    for a, b, fn in SHOTS:
        if a <= t < b and not (104.8 <= a < 127 or 185.6 <= a < 208):
            d = min(t - a, b - t)
            if d < 0.25 and a > 0:
                fin += f'<rect x="-900" y="-900" width="2880" height="3720" fill="#000" opacity="{0.6 * (1 - d / 0.25):.2f}"/>'
            break
    if t < 1.0:
        fin += f'<rect x="-900" y="-900" width="2880" height="3720" fill="#000" opacity="{1 - eout(t):.2f}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{L.defs()}<rect width="{W}" height="{H}" fill="#000"/>{body}{fin}</svg>'


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "--still":
        man = []
        for t in [float(x) for x in sys.argv[2].split(",")]:
            open(f"{S}/st_{t}.svg", "w").write(frame(t))
            man.append({"svg": f"{S}/st_{t}.svg", "png": f"{S}/st_{t}.png", "w": W, "h": H})
        json.dump(man, open(f"{S}/st.json", "w"))
        subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/st.json"], check=True, stdout=subprocess.DEVNULL)
    elif mode == "--frames":
        os.makedirs(f"{S}/frames", exist_ok=True)
        for i in range(int(sys.argv[2]), int(sys.argv[3])):
            open(f"{S}/frames/{i:05d}.svg", "w").write(frame(i / FPS))
    elif mode == "--shots":
        for a, b, fn in SHOTS:
            print(f"{a:7.2f} {b:7.2f}")
