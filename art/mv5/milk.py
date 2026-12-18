"""«أغنية الحليب» — رسوم مسطّحة بأسلوب كتب القصص (1:46)، بلا أي كتابة داخل المشاهد.
يعيد استعمال الشخصيات والهيكل العظمي والعالم من art/mv4. كل مشهد يطابق سطره في الأغنية وتوقيته (words.json)."""
import math, json, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mv4"))
import film as F
import cast as K
from film import (cam, pose, draw, blink_at, hand_pos, kid, MAIN, MILK, FR_G, FR_B, table, cup_at, shadow,
                  room, street, sky, cloud, houses, trees, ball, sparkle, sparkles, heart, pop, win, lerp, finish4)
from look import defs, DEFS, lg, rg, mixc, _smooth, W, H
from rig2d import ease, smooth
from cast import SKIN

DUR = 106.03
WORDS = json.load(open(os.path.join(HERE, "words.json")))
STARTS = [s for s, e, w in WORDS]


def voice(t):
    for s, e, _ in WORDS:
        if s <= t < e:
            n = max(1, round((e - s) / 0.35))
            return 0.25 + 0.55 * abs(math.sin((t - s) / max(0.2, e - s) * math.pi * n))
    return 0.0


def beat(t, w=0.28):
    """نبضة على بداية كل كلمة (للرقص والقفز على الإيقاع)."""
    b = 0.0
    for s in STARTS:
        d = t - s
        if 0 <= d < w:
            b = max(b, 1 - d / w)
    return b


def bounce(t, period=0.92):
    return abs(math.sin(t * math.pi / period))


def hold_cup(r, nm, x, y, sc, facing, csc=1.2, fill=1.0):
    hx, hy = r.world("hand" + nm, 0, 6)
    return cup_at(hx, hy, csc, 0, fill, 1 if (nm == "R") == (facing > 0) else -1)


def place_root(r, x, y, sc, facing=1):
    r["root"].x, r["root"].y, r["root"].sx, r["root"].sy = x, y, sc * facing, sc


# ───────────────────────── عناصر جديدة ─────────────────────────
def sunrise_sky(u):
    top = mixc("#2E4A7A", "#7CC8F2", u)
    mid = mixc("#F28C6B", "#BDE6FA", u)
    bot = mixc("#FFD39A", "#DFF4FF", u)
    return f'<rect x="-1500" y="-1500" width="4080" height="4920" fill="{lg("sr" + str(int(u * 20)), [(0, top), (0.6, mid), (1, bot)])}"/>'


def birds(t, n=5, y=500, seed=3):
    rnd = random.Random(seed)
    o = ""
    for i in range(n):
        x = (rnd.uniform(-200, 1200) + t * rnd.uniform(60, 110)) % 1500 - 200
        yy = y + rnd.uniform(-150, 150) + 10 * math.sin(t * 2 + i)
        f = 14 * math.sin(t * 9 + i)
        o += f'<path d="M{x - 26:.0f},{yy + f:.0f} Q{x - 12:.0f},{yy - 10:.0f} {x:.0f},{yy:.0f} Q{x + 12:.0f},{yy - 10:.0f} {x + 26:.0f},{yy + f:.0f}" fill="none" stroke="#4A3B5C" stroke-width="6" stroke-linecap="round"/>'
    return o


def flower(x, y, s, col="#FF8FA3"):
    if s <= 0.01:
        return ""
    o = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})"><path d="M0,0 L0,-70" stroke="#4CAF50" stroke-width="8"/>'
    o += '<ellipse cx="14" cy="-30" rx="16" ry="8" fill="#5DBB63" transform="rotate(-30 14 -30)"/>'
    for k in range(6):
        a = k * 60
        o += f'<ellipse cx="0" cy="-96" rx="13" ry="24" fill="{col}" transform="rotate({a} 0 -70)"/>'
    o += '<circle cx="0" cy="-70" r="14" fill="#FFE066"/></g>'
    return o


def bed(x, y, cover_col="#FFB4A2"):
    """سرير: الجزء الخلفي (لوح الرأس والوسادة)."""
    o = f'<rect x="{x - 340}" y="{y - 420}" width="40" height="420" rx="14" fill="#C07A4A"/>'
    o += f'<rect x="{x - 300}" y="{y - 380}" width="620" height="30" rx="14" fill="#C07A4A"/>'
    o += f'<ellipse cx="{x - 140}" cy="{y - 250}" rx="130" ry="60" fill="#FFFFFF"/>'
    return o


def bed_front(x, y, cover_col="#FFB4A2", lift=0.0):
    o = f'<path d="M{x - 300},{y - 210 + lift} Q{x},{y - 250 + lift} {x + 330},{y - 200} L{x + 330},{y - 40} L{x - 300},{y - 40} Z" fill="{cover_col}"/>'
    for k in range(5):
        o += f'<circle cx="{x - 220 + k * 120}" cy="{y - 130}" r="18" fill="#FFFFFF" opacity="0.6"/>'
    o += f'<rect x="{x - 320}" y="{y - 50}" width="660" height="50" rx="12" fill="#C07A4A"/>'
    o += f'<rect x="{x + 320}" y="{y - 300}" width="36" height="300" rx="14" fill="#C07A4A"/>'
    return o


def jug(x, y, s, tilt):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({tilt:.1f}) scale({s})">'
            '<path d="M-40,-110 L40,-110 L48,0 Q0,12 -48,0 Z" fill="#FFFFFF" stroke="#D9E6EE" stroke-width="5"/>'
            '<path d="M40,-110 L64,-128 L52,-100 Z" fill="#FFFFFF"/>'
            '<path d="M-42,-90 q-40,10 -36,44 q4,26 34,20" fill="none" stroke="#FFFFFF" stroke-width="12"/>'
            '<rect x="-44" y="-70" width="92" height="22" fill="#7FC8F8"/></g>')


def calendar(x, y, t, flips):
    """تقويم حائط بلا أرقام: كل صفحة عليها شمس وكوب صغير؛ الصفحات تتقلّب إلى الأعلى."""
    o = f'<g transform="translate({x},{y})"><rect x="-170" y="-40" width="340" height="330" rx="18" fill="#FFFFFF" stroke="#E9C99A" stroke-width="6"/>'
    o += '<rect x="-170" y="-40" width="340" height="70" rx="18" fill="#FF6B6B"/>'
    for k in (-90, 90):
        o += f'<circle cx="{k}" cy="-40" r="12" fill="#4A3B5C"/>'
    o += '<circle cx="-70" cy="110" r="40" fill="#FFE066"/>' + f'<g transform="translate(60,200) scale(1.3)">{K.cup(1)}</g>'
    for ts in flips:
        k = (t - ts) / 0.35
        if 0 < k < 1:
            sy = 1 - 2 * k
            o += f'<g transform="translate(0,30) scale(1,{sy:.3f})"><rect x="-170" y="0" width="340" height="260" rx="12" fill="{"#FFFFFF" if sy > 0 else "#F1E6D6"}" stroke="#E9C99A" stroke-width="4"/></g>'
    o += '</g>'
    return o


def snowflake(x, y, s, rot):
    o = f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s:.2f})">'
    for k in range(3):
        o += f'<path d="M-20,0 L20,0" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" transform="rotate({k * 60})"/>'
    return o + '</g>'


def steam(x, y, t, s=1.0):
    o = ""
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1
        yy = y - ph * 160 * s
        o += (f'<path d="M{x + (i - 1) * 26 * s:.0f},{yy:.0f} q{14 * s:.0f},{-20 * s:.0f} 0,{-40 * s:.0f} q{-14 * s:.0f},{-20 * s:.0f} 0,{-40 * s:.0f}" '
              f'fill="none" stroke="#FFFFFF" stroke-width="{8 * s:.0f}" stroke-linecap="round" opacity="{math.sin(ph * math.pi):.2f}"/>')
    return o


def ice_cup(x, y, s, t):
    o = f'<g transform="translate({x},{y}) scale({s})">{K.cup(1)}'
    for k, (ix, iy) in enumerate(((-12, -78), (10, -84))):
        o += f'<rect x="{ix - 9}" y="{iy - 9}" width="18" height="18" rx="4" fill="#E3F6FF" stroke="#9BD7F5" stroke-width="2" transform="rotate({15 * math.sin(t * 2 + k)} {ix} {iy})"/>'
    return o + '</g>'


def hurdle(x, y):
    return (f'<rect x="{x - 70}" y="{y - 110}" width="140" height="22" rx="8" fill="#FF6B6B"/>'
            f'<rect x="{x - 64}" y="{y - 110}" width="14" height="110" fill="#FFFFFF"/><rect x="{x + 50}" y="{y - 110}" width="14" height="110" fill="#FFFFFF"/>')


def bones(r, glow):
    """عظام بيضاء لامعة داخل جسم الطفل (من مواضع المفاصل الحقيقية للهيكل)."""
    if glow <= 0:
        return ""
    P = lambda n, px=0, py=0: r.world(n, px, py)
    segs = []
    hip = P("hip"); neck = P("neck"); head = P("head", 0, -74)
    segs.append((hip, neck, 16))
    for nm in ("L", "R"):
        segs += [(P("uarm" + nm), P("farm" + nm), 12), (P("farm" + nm), P("hand" + nm), 10),
                 (P("thigh" + nm), P("shin" + nm), 14), (P("shin" + nm), P("foot" + nm), 12)]
        segs.append((neck if False else P("uarm" + nm), (neck[0], neck[1] + 20), 8))
    o = f'<g opacity="{glow:.2f}">'
    for (a, b, w) in segs:
        o += f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}" stroke="#BFF3FF" stroke-width="{w + 14}" stroke-linecap="round" opacity="0.35"/>'
        o += f'<line x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}" stroke="#FFFFFF" stroke-width="{w}" stroke-linecap="round"/>'
        for p in (a, b):
            o += f'<circle cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="{w * 0.85:.0f}" fill="#FFFFFF"/>'
    for k in range(4):
        yy = hip[1] + (neck[1] - hip[1]) * (0.35 + k * 0.17)
        o += f'<path d="M{hip[0] - 50:.0f},{yy + 14:.0f} Q{hip[0]:.0f},{yy - 14:.0f} {hip[0] + 50:.0f},{yy + 14:.0f}" fill="none" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round"/>'
    sc = abs(r["root"].sx)
    o += f'<circle cx="{head[0]:.0f}" cy="{head[1]:.0f}" r="{62 * sc:.0f}" fill="#FFFFFF"/>'
    o += f'<circle cx="{head[0] - 22 * sc:.0f}" cy="{head[1] + 4 * sc:.0f}" r="{14 * sc:.0f}" fill="#1E3A5F"/><circle cx="{head[0] + 22 * sc:.0f}" cy="{head[1] + 4 * sc:.0f}" r="{14 * sc:.0f}" fill="#1E3A5F"/>'
    o += f'<path d="M{head[0] - 22 * sc:.0f},{head[1] + 34 * sc:.0f} Q{head[0]:.0f},{head[1] + 50 * sc:.0f} {head[0] + 22 * sc:.0f},{head[1] + 34 * sc:.0f}" fill="none" stroke="#1E3A5F" stroke-width="6" stroke-linecap="round"/>'
    return o + '</g>'


def cup_friend(x, y, s, t, blink=0.0, hug=0.0):
    """كوب الحليب الصديق: كوب كبير بوجه مبتسم (للخاتمة «أنت الصديق القريب»)."""
    o = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})">{K.cup(1)}'
    o += K.eye(-10, -40, 5, (0, 0), blink, hug > 0.5) + K.eye(10, -40, 5, (0, 0), blink, hug > 0.5)
    o += '<path d="M-8,-28 Q0,-20 8,-28" fill="none" stroke="#2A1C18" stroke-width="2.5" stroke-linecap="round"/>'
    o += '<ellipse cx="-18" cy="-30" rx="5" ry="3" fill="#FF8FA3"/><ellipse cx="18" cy="-30" rx="5" ry="3" fill="#FF8FA3"/>'
    return o + '</g>'


def sunset_sky():
    return f'<rect x="-1500" y="-1500" width="4080" height="4920" fill="{lg("sunset5", [(0, "#6A5ACD"), (0.45, "#FF8C69"), (1, "#FFD39A")])}"/>'


def park(t, off=0.0, gy=1640):
    o = sky(t)
    o += f'<path d="M-800,{gy - 420} Q200,{gy - 620} 800,{gy - 430} T2200,{gy - 460} L2200,{gy} L-800,{gy} Z" fill="#8FD67A"/>'
    o += trees(off * 0.6, gy - 120, 13, 1.1)
    o += f'<rect x="-1200" y="{gy - 130}" width="3600" height="1100" fill="{lg("grass5", [(0, "#A8DF8E"), (1, "#7CC46A")])}"/>'
    rnd = random.Random(4)
    for i in range(30):
        x = (rnd.uniform(-200, 1300) - off) % 1500 - 200
        o += flower(x, gy + rnd.uniform(-90, 260), 0.45, rnd.choice(["#FF8FA3", "#FFFFFF", "#FFE066", "#CDB4DB"]))
    return o


# ───────────────────────── المشاهد ─────────────────────────
def s_sunrise(t, u):
    o = sunrise_sky(ease(u))
    sy = lerp(1500, 520, ease(u))
    o += f'<circle cx="540" cy="{sy:.0f}" r="300" fill="{rg("sunh5", "#FFF3B0", 0.8)}"/><circle cx="540" cy="{sy:.0f}" r="120" fill="#FFE066"/>'
    o += houses(0, 1500, 7, 1.0) + trees(0, 1520, 5)
    o += f'<rect x="-500" y="1500" width="2080" height="900" fill="#A8DF8E"/>'
    o += birds(t, 6, 600)
    return cam(o, 1.08 - 0.08 * ease(u), 540, 1000)


def s_wake(t, u):
    o = room(t)
    o += f'<rect x="-500" y="-500" width="2080" height="2920" fill="#1E2A4A" opacity="{0.25 * (1 - ease(u * 2)):.2f}"/>'
    o += bed(540, 1560)
    r = kid("front", MAIN)
    K.stand(r, t)
    st = smooth((t - 4.9) / 0.8) * (1 - smooth((t - 7.6) / 0.6))
    rise = ease((t - 3.5) / 1.2)
    pose(r, uarmL=lerp(20, 165, st), farmL=lerp(10, 10, st), uarmR=lerp(-20, -165, st), farmR=-10 * st)
    r["neck"].a = 8 * math.sin(t * 2) * (1 - st)
    yy = lerp(1560 + 300, 1560 + 140, rise)
    blink = 1.0 if t < 4.6 else blink_at(t)
    o += '<clipPath id="bedc"><rect x="-500" y="-500" width="2080" height="1980"/></clipPath>'
    o += '<g clip-path="url(#bedc)">' + draw(r, 520, yy, 1.4, 1, "happy" if t > 6.0 else ("o" if st > 0.4 else "smile"), (0, 0), blink, voice(t) * 0.6) + '</g>'
    o += bed_front(540, 1560)
    o += sparkles(t, 520, 1100, 260, 6, 3, amp=smooth((t - 6.9) / 0.5))
    return cam(o, 1.12, 540, 1250)


def s_curtains(t, u):
    o = room(t)
    op = ease((t - 8.6) / 1.4)
    wx, wy, ww, wh = 600, 640, 560, 640
    for s in (-1, 1):
        w = ww / 2 * (1 - op) + 40
        x0 = wx - ww / 2 - 20 if s < 0 else wx + ww / 2 + 20 - w
        o += f'<rect x="{x0:.0f}" y="{wy - wh / 2 - 40}" width="{w:.0f}" height="{wh + 90}" fill="#FF8FA3"/>'
    o += f'<polygon points="{wx - 280},{wy - 300} {wx + 280},{wy - 300} {wx + 700},2000 {wx - 900},2000" fill="#FFF6C8" opacity="{0.35 * op:.2f}"/>'
    for i, fx in enumerate((380, 470, 560, 650, 740, 830)):
        o += flower(fx, 1010, pop((t - 9.6 - i * 0.25) / 0.5) * 0.8, ["#FF8FA3", "#FFE066", "#CDB4DB"][i % 3])
    r = kid("side", MAIN)
    K.stand(r, t)
    pull = smooth((t - 8.4) / 0.4) * (1 - smooth((t - 10.4) / 0.4))
    pose(r, uarmR=lerp(10, -150, pull), farmR=-10, uarmL=lerp(-10, 150, pull * 0) + 20 * pull)
    x = 300
    o += shadow(x, 1600, 140)
    o += draw(r, x, 1600, 1.55, 1, "happy" if t > 10.2 else "smile", (0.6, -0.5), blink_at(t, 2), voice(t) * 0.5)
    o += sparkles(t, 600, 700, 320, 10, 9, "#FFFFFF", op)
    return cam(o, 1.0 + 0.05 * ease(u), 520, 1050)


def s_pour(t, u):
    o = room(t)
    r = kid("front", MAIN)
    K.stand(r, t)
    x, y, sc = 720, 1640, 1.45
    place_root(r, x, y, sc)
    grab = ease((t - 15.2) / 0.6)
    cx, cy = 600, 1232
    if grab > 0:
        K.arm_ik(r, "R", lerp(cx + 46 * 1.3, x + 160, grab), lerp(cy - 52, 1180, grab))
    o += shadow(x, y, 140)
    o += draw(r, x, y, sc, 1, "happy" if t > 14.6 else "smile", (-0.4, 0.4), blink_at(t, 3), voice(t) * 0.6)
    o += table(600, 1240, 600)
    fill = ease((t - 13.6) / 1.4)
    if grab <= 0:
        o += f'<g transform="translate({cx},{cy}) scale(1.3)">{K.cup(fill)}</g>'
    else:
        hx, hy = r.world("handR", 0, 6)
        o += cup_at(hx, hy, 1.3, 0, 1.0)
    m = K.mother("side")
    K.stand(m, t)
    pose(m, uarmR=-70, farmR=-40)
    mx = 190
    place_root(m, mx, 1640, 1.0)
    hx, hy = m.world("handR", 0, 6)
    o += draw(m, mx, 1640, 1.0, 1, "happy", (0.7, 0.4), blink_at(t, 4), 0)
    tilt = 70 * smooth((t - 13.2) / 0.4) * (1 - smooth((t - 15.0) / 0.4))
    o += jug(hx + 20, hy + 40, 1.1, tilt)
    if tilt > 40:
        o += f'<path d="M{hx + 80:.0f},{hy - 30:.0f} Q{cx - 10:.0f},{hy - 40:.0f} {cx:.0f},{cy - 80:.0f}" fill="none" stroke="#FFFFFF" stroke-width="14" stroke-linecap="round"/>'
    o += f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="18" fill="{SKIN}"/>'
    return cam(o, 1.05, 470, 1150)


def s_raise(t, u):
    o = room(t)
    o += f'<circle cx="540" cy="760" r="{420 + 20 * math.sin(t * 3):.0f}" fill="{rg("glow5", "#FFF3B0", 0.9)}" opacity="{ease(u * 2):.2f}"/>'
    r = kid("front", MAIN)
    K.stand(r, t)
    x, y, sc = 540, 1640, 1.6
    place_root(r, x, y, sc)
    up = ease((t - 17.1) / 0.8)
    K.arm_ik(r, "R", lerp(x + 170, x + 250, up), lerp(1180, 930, up))
    pose(r, uarmL=lerp(10, 150, up), farmL=lerp(10, -20, up))
    o += shadow(x, y, 150)
    o += draw(r, x, y, sc, 1, "happy", (0.2, -0.8), blink_at(t, 5), voice(t))
    hx, hy = r.world("handR", 0, 6)
    o += cup_at(hx, hy, 1.4)
    o += sparkles(t, hx - 60, hy - 80, 200, 10, 7, amp=up)
    for i, ts in enumerate((19.8, 20.2, 20.6)):
        o += sparkle(hx - 160 + i * 100, hy - 220 - 40 * math.sin(i), 1.4 * pop((t - ts) / 0.3) * win(t, ts, 21.3, 0.01, 0.3), "#FFE066", t * 90)
    return cam(o, 1.0 + 0.06 * up, 540, 1050)


def dance_trio(t, outdoors=False, heart_t=None):
    o = park(t) if outdoors else room(t)
    if outdoors:
        o += birds(t, 4, 420)
    for i, (cfg, x) in enumerate(((FR_G, 220), (MAIN, 540), (FR_B, 860))):
        r = kid("front", cfg)
        K.stand(r, t)
        b = bounce(t + i * 0.15)
        K.plant(r, 26 * b)
        side = 1 if math.sin(t * math.pi / 0.92 + i) > 0 else -1
        r["spine"].a = 6 * side
        r["neck"].a = 10 * side
        pose(r, uarmR=-92 - 18 * b, farmR=-45, uarmL=40 + 30 * side, farmL=60)
        sc = 1.15 if i != 1 else 1.3
        place_root(r, x, 1640, sc)
        o += shadow(x, 1640, 110 * (1 - 0.2 * b))
        o += draw(r, x, 1640, sc, 1, "happy", (0, 0), blink_at(t, i), voice(t))
        hx, hy = r.world("handR", 0, 6)
        o += cup_at(hx, hy, 1.0)
        o += sparkle(hx - 30, hy - 110, 0.6 * beat(t), "#FFFFFF", t * 200)
    if heart_t is not None:
        hs = pop((t - heart_t) / 0.4) * win(t, heart_t, heart_t + 1.6, 0.01, 0.4)
        o += heart(540, 640, 4.2 * hs) + sparkles(t, 540, 640, 260, 10, 5, "#FFFFFF", hs)
    return o


def s_chorus1(t, u):
    o = dance_trio(t, False, 27.38)
    return cam(o, 1.0 + 0.03 * beat(t), 540, 1150)


def s_everyday(t, u):
    o = room(t)
    flips = [29.76, 30.92, 31.76, 32.32]
    o += calendar(330, 470, t, flips)
    up = ease((t - 33.9) / 0.5)
    for i, (cfg, x) in enumerate(((FR_G, 420), (MAIN, 680), (FR_B, 920))):
        r = kid("front", cfg)
        K.stand(r, t)
        jk = (t - 35.3 - i * 0.12) / 0.7
        jy = -260 * 4 * jk * (1 - jk) if 0 < jk < 1 else 0
        if up > 0:
            pose(r, uarmL=lerp(10, 100, up), farmL=lerp(10, -110, up), uarmR=lerp(-10, -100, up), farmR=lerp(-10, 110, up))
        o += shadow(x, 1640, 100)
        o += draw(r, x, 1640 + jy, 1.05, 1, "happy" if up > 0 else "smile", (-0.4, -0.6) if up <= 0 else (0, 0), blink_at(t, i), voice(t) * 0.7)
        if up > 0:
            for s in (-1, 1):
                ex, ey = r.world("farm" + ("L" if s < 0 else "R"))
                o += f'<circle cx="{ex:.0f}" cy="{ey - 14:.0f}" r="{22 * up:.0f}" fill="{cfg["shirt"]}"/>'
    o += sparkles(t, 680, 1200, 400, 10, 17, amp=up)
    return cam(o, 1.0, 560, 1050)


def s_play(t, u):
    off = (t - 38.0) * 420
    o = park(t, off)
    for i, (cfg, x) in enumerate(((MAIN, 620), (FR_B, 330))):
        r = kid("side", cfg)
        K.run(r, (t - 38) * 560 + i * 90)
        o += shadow(x, 1640, 110)
        o += draw(r, x, 1640, 1.25, 1, "happy", (1, 0), 0, 0.3)
    bx = 840 + 30 * math.sin(t * 3)
    by = 1600 - 240 * abs(math.sin(t * 3.2))
    o += ball(bx, by, 46, t * 400)
    return cam(o, 1.0, 540, 1150)


def s_drinkstrong(t, u):
    o = park(t, 1700)
    flex = ease((t - 45.0) / 0.5)
    for i, (cfg, x) in enumerate(((FR_G, 240), (MAIN, 540), (FR_B, 840))):
        r = kid("side" if flex <= 0 else "front", cfg)
        K.stand(r, t)
        sc = 1.15
        place_root(r, x, 1640, sc)
        o += shadow(x, 1640, 110)
        if flex <= 0:
            d = ease((t - 42.4 - i * 0.15) / 0.5)
            mx, my = r.world("head", 70, -26)
            th = math.radians(-38 * d)
            csc = 1.0
            lipx, lipy = -26, -70
            px = lerp(x + 120, mx - csc * (lipx * math.cos(th) - lipy * math.sin(th)), d)
            py = lerp(1360, my - csc * (lipx * math.sin(th) + lipy * math.cos(th)), d)
            gx, gy = 46, -40
            hx = px + csc * (gx * math.cos(th) - gy * math.sin(th))
            hy = py + csc * (gx * math.sin(th) + gy * math.cos(th))
            K.arm_ik(r, "R", hx, hy)
            r["neck"].a = -10 * d
            o += draw(r, x, 1640, sc, 1, "smile", (0.6, -0.2), 0, 0)
            o += f'<g transform="translate({px:.1f},{py:.1f}) rotate({math.degrees(th):.1f}) scale({csc})">{K.cup(1 - 0.8 * d)}</g>'
            o += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{14 * sc:.1f}" fill="{SKIN}"/>'
        else:
            pose(r, uarmL=lerp(10, 100, flex), farmL=lerp(10, -110, flex), uarmR=lerp(-10, -100, flex), farmR=lerp(-10, 110, flex))
            K.plant(r, 18 * beat(t))
            o += draw(r, x, 1640, sc, 1, "happy", (0, 0), 0, voice(t))
            for s in ("L", "R"):
                ex, ey = r.world("farm" + s)
                o += f'<circle cx="{ex:.0f}" cy="{ey - 14:.0f}" r="{22 * flex:.0f}" fill="{cfg["shirt"]}"/>'
    o += sparkles(t, 540, 1200, 420, 12, 19, amp=flex)
    return cam(o, 1.02, 540, 1150)


def s_coldwarm(t, u):
    split = ease((t - 46.8) / 0.4)
    o = f'<rect x="-500" y="-500" width="1080" height="2920" fill="{lg("cold5", [(0, "#9BD7F5"), (1, "#DFF4FF")])}"/>'
    o += f'<rect x="540" y="-500" width="1080" height="2920" fill="{lg("warm5", [(0, "#FFB26B"), (1, "#FFE3B8")])}"/>'
    o += '<rect x="534" y="-500" width="12" height="2920" fill="#FFFFFF"/>'
    rnd = random.Random(2)
    for i in range(16):
        x = rnd.uniform(20, 520)
        y = (rnd.uniform(0, 1920) + t * 90) % 1920
        o += snowflake(x, y, rnd.uniform(0.6, 1.2), t * 60 + i * 20)
    a = pop((t - 46.84) / 0.4)
    b = pop((t - 48.18) / 0.4)
    o += f'<g transform="translate(270,1100)">' + (f'<g transform="scale({a:.3f})">' + ice_cup(0, 0, 4.2, t) + '</g>') + '</g>'
    o += f'<g transform="translate(810,1100) scale({b:.3f})">{K.cup(1)}</g>'.replace(f'scale({b:.3f})', f'scale({4.2 * b:.3f})')
    if b > 0.5:
        o += steam(810, 790, t, 2.0)
    # الطفل في المنتصف يبتسم «يا سلام»
    r = kid("front", MAIN)
    K.stand(r, t)
    yum = smooth((t - 49.1) / 0.4)
    pose(r, uarmL=lerp(10, 60, yum), farmL=lerp(10, -120, yum), uarmR=lerp(-10, -60, yum), farmR=lerp(-10, 120, yum))
    o += shadow(540, 1840, 120)
    o += draw(r, 540, 1840, 1.0, 1, "happy" if yum > 0.3 else "smile", (0, 0), blink_at(t, 6), voice(t))
    return cam(o, 1.0, 540, 960)


def s_smiles(t, u):
    o = park(t, 2400)
    for i, (cfg, x) in enumerate(((FR_G, 230), (MAIN, 540), (FR_B, 850))):
        r = kid("front", cfg)
        K.stand(r, t)
        pose(r, uarmL=150 - 10 * bounce(t + i), farmL=0, uarmR=-150 + 10 * bounce(t + i), farmR=0)
        K.plant(r, 14 * bounce(t + i * 0.3))
        o += shadow(x, 1640, 110)
        o += draw(r, x, 1640, 1.15 if i != 1 else 1.3, 1, "happy", (0, 0), 0, voice(t))
    for i in range(7):
        hk = (t - 51.2 - i * 0.4) % 2.8
        o += heart(120 + i * 140, 1200 - hk * 400, 0.9 * min(1, hk * 3) * max(0, 1 - hk / 2.8), ["#FF6B8A", "#FF8FA3", "#E94F6A"][i % 3])
    o += sparkles(t, 540, 700, 450, 12, 23, "#FFFFFF")
    return cam(o, 1.0 + 0.04 * ease(u), 540, 1100)


def s_chorus2(t, u):
    return cam(dance_trio(t, True, 61.34), 1.05 - 0.05 * ease(u) + 0.03 * beat(t), 540, 1150)


def s_race(t, u):
    off = (t - 63.5) * 500
    o = park(t, off)
    hx_ = 1500 - ((t - 63.5) * 500) % 1400
    o += hurdle(hx_, 1680)
    for i, (cfg, x, ph) in enumerate(((FR_B, 330, 60), (MAIN, 640, 0))):
        r = kid("side", cfg)
        K.run(r, (t - 63.5) * 600 + ph)
        dx = hx_ - x
        jy = 0
        if -120 < dx < 200:
            k = (200 - dx) / 320
            jy = -300 * 4 * k * (1 - k)
            pose(r, thighL=-70, shinL=80, thighR=40, shinR=20, uarmL=-140, uarmR=-140)
        o += shadow(x, 1680, 110 * (1 + jy / 800))
        o += draw(r, x, 1680 + jy, 1.2, 1, "happy", (1, 0), 0, voice(t) * 0.5)
    up = ease((t - 69.1) / 0.5)
    o += sparkles(t, 640, 1300, 300, 8, 29, amp=up)
    return cam(o, 1.0, 540, 1150)


def s_bones(t, u):
    o = f'<rect x="-500" y="-500" width="2080" height="2920" fill="{lg("xr", [(0, "#1E3A5F"), (1, "#2E5A8A")])}"/>'
    for k in range(0, 1920, 60):
        o += f'<rect x="-500" y="{k}" width="2080" height="2" fill="#3E6A9A" opacity="0.4"/>'
    r = kid("side", MAIN)
    K.stand(r, t)
    x, y, sc = 470, 1660, 1.7
    place_root(r, x, y, sc)
    d = ease((t - 72.0) / 0.5)
    mx, my = r.world("head", 70, -26)
    th = math.radians(-38 * d)
    lipx, lipy = -26, -70
    csc = 1.4
    px = lerp(x + 200, mx - csc * (lipx * math.cos(th) - lipy * math.sin(th)), d)
    py = lerp(1250, my - csc * (lipx * math.sin(th) + lipy * math.cos(th)), d)
    gx, gy = 46, -40
    hx = px + csc * (gx * math.cos(th) - gy * math.sin(th))
    hy = py + csc * (gx * math.sin(th) + gy * math.cos(th))
    K.arm_ik(r, "R", hx, hy)
    r["neck"].a = -10 * d
    body = draw(r, x, y, sc, 1, "smile", (0.6, -0.2), 0, 0)
    o += f'<g opacity="0.35">{body}</g>'
    glow = ease((t - 72.8) / 1.0)
    o += bones(r, glow)
    o += f'<g transform="translate({px:.1f},{py:.1f}) rotate({math.degrees(th):.1f}) scale({csc})">{K.cup(1 - 0.7 * d)}</g>'
    o += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{14 * sc:.1f}" fill="{SKIN}" opacity="0.6"/>'
    o += sparkles(t, x, 1250, 360, 12, 31, "#BFF3FF", glow)
    return cam(o, 1.0, 540, 1150)


def s_healthy(t, u):
    o = room(t)
    r = kid("front", MAIN)
    K.stand(r, t)
    st = smooth((t - 75.9) / 0.6)
    pose(r, uarmL=lerp(10, 165, st), farmL=0, uarmR=lerp(-10, -165, st), farmR=0)
    r["spine"].a = 6 * math.sin(t * 2) * st
    o += shadow(620, 1640, 140)
    o += draw(r, 620, 1640, 1.45, 1, "happy", (0, -0.3), blink_at(t, 7), voice(t))
    m = K.mother("front")
    K.stand(m, t)
    clap = abs(math.sin(t * math.pi / 0.46))
    # تصفيق: الكوعان إلى الجانبين والساعدان نحو الأمام (تقصير منظوري للساعد) واليدان تلتقيان أمام الصدر
    op_ = 22 * clap
    pose(m, uarmL=5, farmL=-125 + op_, uarmR=-5, farmR=125 - op_)
    m["farmL"].sy = m["farmR"].sy = 0.55
    o += draw(m, 240, 1640, 0.95, 1, "happy", (0.6, 0), blink_at(t, 8), 0)
    o += sparkles(t, 620, 1100, 300, 10, 37, amp=st)
    return cam(o, 1.0, 520, 1100)


def s_cheers(t, u):
    o = room(t)
    clink = max(0.0, 1 - abs(t - 82.1) / 0.3)
    up = ease((t - 81.0) / 0.7)
    people = [(K.mother("front"), 220, 0.95), (kid("front", FR_G), 440, 1.15), (kid("front", MAIN), 650, 1.2), (kid("front", FR_B), 870, 1.15)]
    cupsxy = []
    for i, (r, x, sc) in enumerate(people):
        K.stand(r, t)
        place_root(r, x, 1640, sc)
        shx, shy = r.world("uarmR")
        tx = lerp(x + 120 * sc, shx + 105 * sc, up)
        ty = lerp(1180 if r.kind != "mother" else 1120, shy - 120 * sc, up)
        K.arm_ik(r, "R", tx, ty)
        o += shadow(x, 1640, 110)
        o += draw(r, x, 1640, sc, 1, "happy", (0, -0.4 * up), blink_at(t, i), voice(t) * (0.3 if r.kind == "mother" else 1))
        hx, hy = r.world("handR", 0, 6)
        cupsxy.append((hx, hy))
    o += table(560, 1300, 820)
    for hx, hy in cupsxy:
        o += cup_at(hx, hy, 1.0)
    if clink > 0:
        for k, (hx, hy) in enumerate(cupsxy):
            o += sparkles(t, hx - 30, hy - 90, 90, 5, 41 + k, amp=clink * 1.5)
    return cam(o, 1.0 + 0.06 * up, 560, 1120)


def s_school(t, u):
    off = (t - 84.9) * 260
    o = street(t, off)
    for i, (cfg, x) in enumerate(((FR_G, 250), (MAIN, 520), (FR_B, 790))):
        r = kid("side", cfg)
        K.walk(r, (t - 84.9) * 260 + i * 60)
        wave = 0.5 + 0.5 * math.sin(t * 7 + i)
        pose(r, uarmL=-150 + 20 * wave, farmL=-20)
        place_root(r, x, 1640, 1.1)
        bx, by = r.world("spine", -40, -70)
        o += shadow(x, 1640, 100)
        o += f'<rect x="{bx - 60:.0f}" y="{by - 10:.0f}" width="62" height="96" rx="16" fill="{["#FFD23F", "#FF6B6B", "#4D96FF"][i]}"/>'
        o += draw(r, x, 1640, 1.1, 1, "happy", (0.6, -0.2), 0, voice(t) * 0.6)
    o += birds(t, 4, 450, 7)
    return cam(o, 1.0, 540, 1150)


def s_wave(t, u):
    o = park(t, 3000)
    for i, (cfg, x) in enumerate(((FR_G, 230), (MAIN, 540), (FR_B, 850))):
        r = kid("front", cfg)
        K.stand(r, t)
        pose(r, uarmL=150, uarmR=-150)
        pop_ = ease((t - 91.0 - i * 0.2) / 0.6)
        yy = lerp(2300, 1640, pop_) - 20 * bounce(t + i)
        o += draw(r, x, yy, 1.15, 1, "happy", (0, 0), 0, voice(t))
    k = ease((t - 89.0) / 1.2)
    down = ease((t - 91.6) / 1.0)
    level = lerp(2100, 900, k) + 900 * down
    pts = [(x, level + 40 * math.sin(x / 120 + t * 4)) for x in range(-200, 1300, 60)]
    o += f'<path d="{_smooth(pts)} L1300,2400 L-200,2400 Z" fill="#FFFFFF"/>'
    o += f'<path d="{_smooth([(x, y + 50) for x, y in pts])} L1300,2400 L-200,2400 Z" fill="#F4F9FF"/>'
    for i in range(8):
        a = i * 0.8 + t
        o += f'<circle cx="{(i * 160 + t * 60) % 1200:.0f}" cy="{level - 40 - 30 * abs(math.sin(a)):.0f}" r="{14 + 6 * math.sin(a):.0f}" fill="#FFFFFF"/>'
    o += sparkles(t, 540, 800, 400, 10, 43, amp=down)
    return cam(o, 1.0, 540, 1100)


def s_friend(t, u):
    o = sunset_sky() if t > 101 else sky(t)
    if t > 99:
        o += f'<rect x="-1500" y="-1500" width="4080" height="4920" fill="{lg("sunset5", [(0, "#6A5ACD"), (0.45, "#FF8C69"), (1, "#FFD39A")])}" opacity="{ease((t - 99) / 2):.2f}"/>'
    o += f'<circle cx="540" cy="{lerp(500, 1150, ease((t - 99) / 6)):.0f}" r="140" fill="#FFD166" opacity="0.9"/>'
    o += houses(0, 1560, 9, 0.9)
    o += '<rect x="-500" y="1540" width="2080" height="900" fill="#8FD67A"/>'
    hug = ease((t - 102.0) / 0.8)
    o += cup_friend(700, 1640, 5.0, t, blink_at(t, 9), hug)
    r = kid("side", MAIN)
    K.stand(r, t)
    x = lerp(150, 460, ease((t - 97.4) / 1.6))
    if t < 99:
        K.walk(r, (t - 97.4) * 300)
    pose(r, uarmR=lerp(-20, -95, hug), farmR=-40 * hug, uarmL=lerp(20, -90, hug), farmL=-40 * hug)
    o += shadow(x, 1640, 120)
    o += draw(r, x, 1640, 1.4, 1, "happy", (1, -0.4), 0, voice(t))
    for i in range(6):
        hk = t - 102.4 - i * 0.3
        if hk > 0:
            o += heart(560 + 80 * math.sin(i * 2.1), 900 - hk * 240, 1.0 * min(1, hk * 3) * max(0, 1 - hk / 2.4), ["#FF6B8A", "#FF8FA3", "#E94F6A"][i % 3])
    end = smooth((t - 105.2) / 0.8)
    if end > 0:
        o += f'<rect x="-500" y="-500" width="2080" height="2920" fill="#FFF8EC" opacity="{end:.2f}"/>'
    return cam(o, 1.0 + 0.08 * ease(u), 560, 1150)


TIMELINE = [
    (0.0, 3.46, s_sunrise, "مقدّمة — الشمس تشرق فوق البيت"),
    (3.46, 8.46, s_wake, "«في الصبح نصحى بالفرح»"),
    (8.46, 13.04, s_curtains, "«والخير يملأ كل مطرح»"),
    (13.04, 17.10, s_pour, "«نمسك كأسنا ونقول»"),
    (17.10, 21.30, s_raise, "«أحلى شراب هو الحليب»"),
    (21.30, 29.5, s_chorus1, "«حليب حليب يا حليب… وقلبه طيب»"),
    (29.5, 38.04, s_everyday, "«حليب حليب كل يوم يعطينا قوة ونقوم»"),
    (38.04, 42.28, s_play, "«بعد اللعب وبعد الجري»"),
    (42.28, 46.84, s_drinkstrong, "«نشربه ونقوى بدري»"),
    (46.84, 50.92, s_coldwarm, "«بارد أو دافئ يا سلام»"),
    (50.92, 55.16, s_smiles, "«يملأ حياتنا بالابتسام»"),
    (55.16, 63.3, s_chorus2, "اللازمة — رقص في الحديقة"),
    (63.3, 72.0, s_race, "«حليب حليب كل يوم…» — سباق وقفز"),
    (72.0, 75.78, s_bones, "«للعظم يعطيه قوة»"),
    (75.78, 80.6, s_healthy, "«وللجسم يمنحه عافية»"),
    (80.6, 84.92, s_cheers, "«نشرب كأساً بانسجام»"),
    (84.92, 89.04, s_school, "«ونبدأ يوماً بالسلام»"),
    (89.04, 97.2, s_wave, "«حليبنا أبيض ولذيذ… سعيد»"),
    (97.2, DUR + 0.1, s_friend, "«حليب حليب يا حليب، أنت الصديق القريب»"),
]


def frame(t):
    body = ""
    for a, b, fn, _ in TIMELINE:
        if a <= t < b:
            body = fn(t, (t - a) / (b - a))
            fin = 1 - smooth((t - a) / 0.22)
            if fin > 0 and a > 0:
                body += f'<rect width="{W}" height="{H}" fill="#FFF8EC" opacity="{fin:.2f}"/>'
            break
    if t < 0.4:
        body += f'<rect width="{W}" height="{H}" fill="#FFF8EC" opacity="{1 - smooth(t / 0.4):.2f}"/>'
    fin = finish4(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'{defs()}<clipPath id="full"><rect width="{W}" height="{H}"/></clipPath><g clip-path="url(#full)">{body}</g>{fin}</svg>')


if __name__ == "__main__":
    out, fps, a, b = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    os.makedirs(out, exist_ok=True)
    for i in range(a, b):
        open(os.path.join(out, f"{i:05d}.svg"), "w").write(frame(i / fps))
