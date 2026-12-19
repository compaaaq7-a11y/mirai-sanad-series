"""«سباق الطيور» — مقدّمة 15 ثانية، رسوم مسطّحة بأسلوب كتب القصص، بلا أي كتابة داخل المشاهد.
عصفور صغير نحيل يسخر منه الأقوياء، فيتشتّتون في السباق ويفوز هو بالمثابرة.
frame(t) ← SVG كامل 1080×1920. كل الطيور تقف بأقدامها على الأرض أو الغصن حين لا تطير."""
import math, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mv4"))
import film as F
from film import cam, sky, cloud, trees, sparkle, sparkles, heart, pop, win, lerp, finish4, shadow
from look import defs, DEFS, lg, rg, W, H
from rig2d import ease, smooth

DUR = 20.0
GY = 1560          # مستوى الأرض
INK = "#3B2A3F"


def cl(u):
    return max(0.0, min(1.0, u))


def eio(u):
    u = cl(u)
    return u * u * (3 - 2 * u)


# ───────────────────────── الطيور ─────────────────────────
KINDS = {
    #            الجسم      البطن      الجناح     المنقار    الحجم  ملاحظات
    "proud":   dict(body="#5B5BD6", belly="#8FD3F4", wing="#3F3FB0", beak="#FFB347", size=1.30),
    "pigeon":  dict(body="#A7A3C2", belly="#D9D6EA", wing="#8A86AA", beak="#E8A0A0", size=1.12),
    "swallow": dict(body="#24346B", belly="#FFFFFF", wing="#1A2552", beak="#3B2A3F", size=1.00),
    "sparrow": dict(body="#B07A4E", belly="#F2D9B8", wing="#8E5E3A", beak="#F4B23E", size=0.66),
}


def eyes(x, y, r, expr, blink, look):
    lx, ly = look
    if expr in ("happy", "laugh") or blink > 0.85:
        return (f'<path d="M{x - r * .8:.1f},{y + r * .1:.1f} Q{x:.1f},{y - r * .9:.1f} {x + r * .8:.1f},{y + r * .1:.1f}" '
                f'fill="none" stroke="{INK}" stroke-width="{r * .32:.1f}" stroke-linecap="round"/>')
    o = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFFFFF"/>'
    o += f'<circle cx="{x + lx * r * .3:.1f}" cy="{y + ly * r * .3:.1f}" r="{r * .58:.1f}" fill="{INK}"/>'
    o += f'<circle cx="{x + lx * r * .3 + r * .2:.1f}" cy="{y + ly * r * .3 - r * .22:.1f}" r="{r * .2:.1f}" fill="#FFFFFF"/>'
    if blink > 0:
        o += f'<rect x="{x - r - 1:.1f}" y="{y - r - 1:.1f}" width="{2 * r + 2:.1f}" height="{(2 * r + 2) * blink:.1f}" fill="var(--lid)"/>'
    if expr == "sad":
        o += f'<path d="M{x - r:.1f},{y - r * 1.25:.1f} L{x + r * .9:.1f},{y - r * 1.65:.1f}" stroke="{INK}" stroke-width="{r * .28:.1f}" stroke-linecap="round"/>'
    if expr == "determined":
        o += f'<path d="M{x - r:.1f},{y - r * 1.7:.1f} L{x + r * .9:.1f},{y - r * 1.2:.1f}" stroke="{INK}" stroke-width="{r * .3:.1f}" stroke-linecap="round"/>'
    if expr == "smug":
        o += f'<rect x="{x - r - 1:.1f}" y="{y - r - 1:.1f}" width="{2 * r + 2:.1f}" height="{r * .95:.1f}" fill="var(--lid)"/>'
        o += f'<path d="M{x - r:.1f},{y - r * .05:.1f} L{x + r:.1f},{y - r * .05:.1f}" stroke="{INK}" stroke-width="{r * .2:.1f}"/>'
    if expr == "dizzy":
        o = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFFFFF"/>'
             f'<path d="M{x:.1f},{y:.1f} m-{r * .5:.1f},0 a{r * .5:.1f},{r * .5:.1f} 0 1,1 {r * .5:.1f},{r * .5:.1f} a{r * .3:.1f},{r * .3:.1f} 0 1,1 -{r * .25:.1f},-{r * .3:.1f}" '
             f'fill="none" stroke="{INK}" stroke-width="{r * .18:.1f}"/>')
    return o


def wing_svg(c, flap, kind, patch=False):
    """جناح مثبّت عند الكتف (0,0)، يدور بزاوية flap (سالب = إلى أعلى)."""
    if kind == "swallow":
        d = "M0,0 C-40,-30 -150,-10 -230,40 C-150,40 -60,40 0,30 Z"
    elif kind == "sparrow":
        d = "M0,0 C-30,-26 -110,-10 -150,40 C-118,48 -96,42 -84,52 C-60,44 -20,42 0,32 Z"
    else:
        d = "M0,0 C-40,-34 -150,-20 -190,50 C-120,56 -50,50 0,34 Z"
    o = f'<g transform="rotate({-flap:.1f})"><path d="{d}" fill="{c["wing"]}"/>'
    o += f'<path d="M-30,18 C-70,10 -110,22 -140,40" fill="none" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="7" stroke-linecap="round"/>'
    if patch:   # رقعة مخيطة على جناح العصفور
        o += ('<g transform="translate(-70,14) rotate(-12)"><rect x="-22" y="-16" width="44" height="32" rx="6" fill="#E9C46A"/>'
              '<path d="M-22,-8 h-6 M-22,8 h-6 M22,-8 h6 M22,8 h6 M-10,-16 v-6 M10,-16 v-6 M-10,16 v6 M10,16 v6" '
              'stroke="#7A4E2C" stroke-width="4" stroke-linecap="round"/></g>')
    return o + "</g>"


def legs_svg(c, mode, t, phase=0.0):
    """الأقدام عند y=0 (الأرض)؛ الورك عند y=-70."""
    w = 7 if c is KINDS["sparrow"] else 9
    col = "#E0913A"
    o = ""
    for i, dx in enumerate((-16, 14)):
        if mode == "tuck":
            o += f'<path d="M{dx},-70 L{dx - 34},-46 l-14,4 M{dx - 34},-46 l-10,-8" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
            continue
        fx = dx
        lift = 0.0
        if mode == "run":
            s = math.sin(t * 22 + i * math.pi + phase)
            fx = dx + 26 * s
            lift = max(0.0, -s) * 22
        kx = (dx + fx) / 2 + 10
        o += (f'<path d="M{dx},-70 Q{kx},-34 {fx},{-lift:.1f}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
              f'<path d="M{fx - 14},{-lift:.1f} L{fx + 22},{-lift:.1f} M{fx},{-lift:.1f} L{fx + 16},{-lift - 10:.1f} M{fx},{-lift:.1f} L{fx - 12},{-lift - 8:.1f}" '
              f'stroke="{col}" stroke-width="{w - 1}" stroke-linecap="round"/>')
    return o


def bird(kind, t, x, y, sc=1.0, facing=1, flap=0.0, legs="stand", expr="smile", look=(1, 0), blink=0.0,
         puff=0.0, beak_open=0.0, tilt=0.0, head_dip=0.0, wing_point=0.0, phase=0.0, medal=0.0, glow=0.0):
    """طائر من الجانب، القدمان عند (x,y). flap زاوية الجناح، puff نفخ الصدر، head_dip خفض الرأس، wing_point إشارة بالجناح الأمامي."""
    c = KINDS[kind]
    s = sc * c["size"]
    lid = c["body"]
    o = f'<g transform="translate({x:.1f},{y:.1f}) scale({s * facing:.3f},{s:.3f}) rotate({tilt:.1f})" style="--lid:{lid}">'
    if glow > 0:
        o += f'<circle cx="0" cy="-160" r="260" fill="{rg("gold_glow", "#FFE680", 0.9)}" opacity="{glow:.2f}"/>'
    o += legs_svg(c, legs, t, phase)
    bx, by = 0, -160
    # الذيل
    if kind == "proud":
        for k in range(7):
            a = -60 + k * 17 + 4 * math.sin(t * 3 + k) + puff * (k - 3) * 6
            ax, ay = bx - 70 + 200 * math.cos(math.radians(180 + a)), by + 200 * math.sin(math.radians(180 + a)) * 0.9 - 40
            o += (f'<path d="M{bx - 70},{by} Q{(bx - 70 + ax) / 2:.0f},{(by + ay) / 2 - 20:.0f} {ax:.0f},{ay:.0f}" stroke="#2EC4B6" stroke-width="22" stroke-linecap="round" fill="none"/>'
                  f'<ellipse cx="{ax:.0f}" cy="{ay:.0f}" rx="26" ry="20" fill="#2EC4B6"/><circle cx="{ax:.0f}" cy="{ay:.0f}" r="12" fill="#F7B801"/><circle cx="{ax:.0f}" cy="{ay:.0f}" r="6" fill="#5B5BD6"/>')
    elif kind == "swallow":
        o += f'<path d="M{bx - 60},{by + 10} L{bx - 220},{by - 30} L{bx - 120},{by + 18} L{bx - 230},{by + 50} Z" fill="{c["wing"]}"/>'
    elif kind == "pigeon":
        o += f'<path d="M{bx - 70},{by - 10} L{bx - 170},{by + 10} L{bx - 165},{by + 50} L{bx - 70},{by + 30} Z" fill="{c["wing"]}"/>'
    else:
        o += f'<path d="M{bx - 60},{by - 6} L{bx - 140},{by - 40} L{bx - 128},{by + 4} L{bx - 60},{by + 20} Z" fill="{c["wing"]}"/>'
    # الجسم
    rx, ry = (100, 86) if kind != "sparrow" else (84, 74)
    if kind == "swallow":
        rx, ry = 110, 66
    if kind == "pigeon":
        rx, ry = 108, 92
    pr = 1 + 0.16 * puff
    o += f'<ellipse cx="{bx}" cy="{by}" rx="{rx}" ry="{ry}" fill="{c["body"]}"/>'
    o += f'<ellipse cx="{bx + rx * .35:.0f}" cy="{by + ry * .25:.0f}" rx="{rx * .62 * pr:.0f}" ry="{ry * .62 * pr:.0f}" fill="{c["belly"]}"/>'
    if kind == "swallow":
        o += f'<ellipse cx="{bx + 78}" cy="{by - 18}" rx="34" ry="26" fill="#E4572E"/>'
    if kind == "pigeon":
        o += f'<path d="M{bx + 40},{by - 70} Q{bx + 95},{by - 40} {bx + 85},{by + 5} Q{bx + 60},{by - 30} {bx + 30},{by - 40} Z" fill="#6FCF97" opacity="0.85"/>'
    if kind == "sparrow":   # ريش منفوش
        for k, (fx, fy, a) in enumerate(((-50, -60, -30), (-10, -78, -10), (30, -70, 20), (60, 40, 70), (-70, 30, 200))):
            o += f'<path d="M{bx + fx},{by + fy} q{10 * math.cos(math.radians(a)):.0f},{-16} {18 * math.cos(math.radians(a)):.0f},{-4}" stroke="{c["body"]}" stroke-width="8" fill="none" stroke-linecap="round"/>'
    # الرأس
    hx, hy = bx + rx * .72, by - ry * .9 + head_dip * 40
    hr = 54 if kind != "sparrow" else 60
    if kind == "proud":
        for k in range(3):
            a = -110 + k * 22
            ex, ey = hx + 70 * math.cos(math.radians(a)), hy - hr + 70 * math.sin(math.radians(a)) + 30
            o += f'<path d="M{hx - 6 + k * 8},{hy - hr + 6} L{ex:.0f},{ey:.0f}" stroke="{c["wing"]}" stroke-width="6"/><circle cx="{ex:.0f}" cy="{ey:.0f}" r="11" fill="#F7B801"/>'
    if kind == "sparrow":
        o += (f'<path d="M{hx - 14},{hy - hr + 6} q-6,-34 10,-40 M{hx + 4},{hy - hr + 4} q10,-30 26,-26 M{hx - 26},{hy - hr + 14} q-24,-14 -26,-30" '
              f'stroke="{c["body"]}" stroke-width="9" fill="none" stroke-linecap="round"/>')
    o += f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="{hr}" fill="{c["body"]}"/>'
    o += f'<circle cx="{hx + hr * .55:.0f}" cy="{hy + hr * .35:.0f}" r="{hr * .25:.0f}" fill="#FF9AA2" opacity="0.55"/>'
    # المنقار
    bkx, bky = hx + hr * .86, hy + hr * .08
    bl = 46 if kind != "sparrow" else 38
    op_ = 14 * beak_open
    o += f'<path d="M{bkx - 6:.0f},{bky - 16:.0f} L{bkx + bl:.0f},{bky - 2 - op_ * .2:.0f} L{bkx - 4:.0f},{bky + 4:.0f} Z" fill="{c["beak"]}"/>'
    o += f'<path d="M{bkx - 4:.0f},{bky + 4:.0f} L{bkx + bl * .8:.0f},{bky + 4 + op_:.0f} L{bkx - 6:.0f},{bky + 16 + op_ * .4:.0f} Z" fill="{c["beak"]}" opacity="0.85"/>'
    if beak_open > 0.2:
        o += f'<path d="M{bkx:.0f},{bky + 3:.0f} L{bkx + bl * .7:.0f},{bky + 2 + op_ * .5:.0f} L{bkx:.0f},{bky + 10 + op_ * .3:.0f} Z" fill="#B23A48"/>'
    er = 20 if kind != "sparrow" else 25
    o += eyes(hx + hr * .32, hy - hr * .18, er, expr, blink, look)
    # الوسام
    if medal > 0:
        mx, my = hx - 4, hy + hr + 22
        o += (f'<path d="M{hx - 40:.0f},{hy + hr * .6:.0f} Q{mx:.0f},{my + 10:.0f} {hx + 36:.0f},{hy + hr * .6:.0f}" stroke="#E63946" stroke-width="8" fill="none" opacity="{medal:.2f}"/>'
              f'<g transform="translate({mx:.0f},{my:.0f}) scale({pop(medal):.3f})"><path d="M0,-34 C30,-20 30,20 0,36 C-30,20 -30,-20 0,-34 Z" fill="#FFC300"/>'
              '<path d="M0,-28 L0,30 M0,-4 L14,-14 M0,10 L-14,0" stroke="#E09B00" stroke-width="4" stroke-linecap="round"/></g>')
    # الجناح (فوق الجسم)
    sx_, sy_ = bx + 20, by - 30
    wf = flap - 75 * wing_point
    o += f'<g transform="translate({sx_},{sy_})">{wing_svg(c, wf, kind, patch=(kind == "sparrow"))}</g>'
    return o + "</g>"


def turtle(t, x, y, sc=1.0, flag=0.0, wave=0.0, medal=0.0, walk=0.0):
    """السلحفاة الحَكَم، تقف على الأرض. flag: ارتفاع الراية 0→1. medal: الوسام معلّق على رأس العصا بدل الراية. walk: مشي."""
    bob = 5 * abs(math.sin(t * 10)) * walk
    o = f'<g transform="translate({x:.0f},{y:.0f}) scale({sc:.3f})">'
    for k, dx in enumerate((-60, 50)):
        o += f'<ellipse cx="{dx + 12 * math.sin(t * 10 + k * math.pi) * walk:.0f}" cy="-12" rx="28" ry="16" fill="#7BC67E"/>'
    o += f'<g transform="translate(0,{-bob:.1f})">'
    o += '<path d="M-110,-40 Q0,-210 110,-40 Z" fill="#4C9A52"/><path d="M-110,-40 L110,-40 L100,-22 L-100,-22 Z" fill="#E9D8A6"/>'
    for (cx, cy) in ((-50, -70), (10, -100), (55, -60), (-5, -55)):
        o += f'<path d="M{cx},{cy - 24} l24,12 v24 l-24,12 l-24,-12 v-24 Z" fill="#6DB66F" opacity="0.8"/>'
    o += '<circle cx="132" cy="-78" r="40" fill="#7BC67E"/><circle cx="146" cy="-88" r="11" fill="#FFFFFF"/><circle cx="149" cy="-88" r="6" fill="#3B2A3F"/>'
    o += '<path d="M138,-60 Q152,-52 164,-62" stroke="#3B2A3F" stroke-width="4" fill="none" stroke-linecap="round"/>'
    # الذراع والراية
    a = lerp(40, -40, eio(flag))
    o += f'<g transform="translate(90,-70) rotate({a:.1f})"><path d="M0,0 L60,0" stroke="#7BC67E" stroke-width="22" stroke-linecap="round"/>'
    o += '<path d="M60,0 L60,-170" stroke="#8A5A34" stroke-width="8" stroke-linecap="round"/>'
    wv = 10 * math.sin(t * 9) * (0.4 + wave)
    if medal > 0:
        sw = 8 * math.sin(t * 5)
        o += (f'<g transform="translate(60,-170) rotate({-a + sw:.1f})" opacity="{medal:.2f}"><path d="M0,0 L0,40" stroke="#E63946" stroke-width="6"/>'
              '<g transform="translate(0,74)"><path d="M0,-34 C30,-20 30,20 0,36 C-30,20 -30,-20 0,-34 Z" fill="#FFC300"/>'
              '<path d="M0,-28 L0,30 M0,-4 L14,-14 M0,10 L-14,0" stroke="#E09B00" stroke-width="4" stroke-linecap="round"/></g></g></g>')
    else:
        o += f'<path d="M62,-168 Q100,{-176 + wv:.0f} 140,-160 L140,-110 Q100,{-120 - wv:.0f} 62,-112 Z" fill="#43AA8B"/></g>'
    return o + "</g></g>"


# ───────────────────────── العالم ─────────────────────────
def meadow(t, off=0.0, gy=GY):
    o = sky(t)
    o += f'<path d="M-200,{gy - 260} Q{200 - off * .2 % 400},{gy - 420} 600,{gy - 280} T1400,{gy - 300} V2200 H-200 Z" fill="#9ED89B"/>'
    o += trees(off * 0.5, gy - 140, seed=3, sc=0.8)
    o += f'<rect x="-200" y="{gy - 160}" width="1500" height="900" fill="{lg("grass6", [(0, "#7CCB6E"), (1, "#5DAE57")])}"/>'
    rnd = random.Random(11)
    for i in range(46):
        x = (rnd.uniform(-100, 2300) - off) % 2400 - 200
        y = rnd.uniform(gy - 130, gy + 340)
        col = rnd.choice(["#FFFFFF", "#FFD166", "#FF8FAB", "#CDB4DB"])
        r = rnd.uniform(7, 12)
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="{col}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{r * .4:.0f}" fill="#F4A261"/>'
    return o


def start_log(x0=60, x1=1020, y=GY):
    o = f'<rect x="{x0}" y="{y - 6}" width="{x1 - x0}" height="30" rx="15" fill="#A06A3E"/><rect x="{x0}" y="{y - 6}" width="{x1 - x0}" height="10" rx="5" fill="#C58B57"/>'
    for k in range(9):
        xx = x0 + 40 + k * (x1 - x0 - 80) / 8
        o += f'<circle cx="{xx:.0f}" cy="{y + 30}" r="12" fill="{["#FF8FAB", "#FFD166", "#FFFFFF"][k % 3]}"/>'
    return o


def finish_arch(x, y, sc=1.0, burst=0.0):
    o = f'<g transform="translate({x:.0f},{y:.0f}) scale({sc:.3f})">'
    o += '<path d="M-260,0 L-260,-470 Q0,-640 260,-470 L260,0" fill="none" stroke="#8A5A34" stroke-width="22" stroke-linecap="round"/>'
    rnd = random.Random(4)
    for k in range(26):
        u = k / 25
        if u < 0.3:
            px, py = -260, -u / 0.3 * 470
        elif u > 0.7:
            px, py = 260, -(1 - u) / 0.3 * 470
        else:
            v = (u - 0.3) / 0.4
            px = -260 + 520 * v
            py = -470 - 170 * 4 * v * (1 - v) * 0.85
        col = ["#FF8FAB", "#FFD166", "#FFFFFF", "#CDB4DB", "#FF6B6B"][k % 5]
        o += f'<circle cx="{px + rnd.uniform(-8, 8):.0f}" cy="{py:.0f}" r="{rnd.uniform(20, 28):.0f}" fill="{col}"/><circle cx="{px:.0f}" cy="{py:.0f}" r="7" fill="#F4A261"/>'
    # شريط النهاية
    if burst < 0.05:
        o += '<path d="M-250,-200 Q0,-180 250,-200" stroke="#E63946" stroke-width="12" fill="none"/>'
    else:
        b = eio(burst)
        o += f'<path d="M-250,-200 Q{-220:.0f},{-170 + 40 * b:.0f} {-240 + 10 * b:.0f},{-150 + 60 * b:.0f}" stroke="#E63946" stroke-width="12" fill="none" stroke-linecap="round"/>'
        o += f'<path d="M250,-200 Q{220:.0f},{-170 + 40 * b:.0f} {240 - 10 * b:.0f},{-150 + 60 * b:.0f}" stroke="#E63946" stroke-width="12" fill="none" stroke-linecap="round"/>'
    return o + "</g>"


def speed_lines(t, x, y, n=5, length=220, op=0.7, seed=2):
    rnd = random.Random(seed)
    o = ""
    for i in range(n):
        yy = y + rnd.uniform(-90, 90)
        ph = (t * 3 + rnd.random()) % 1
        xx = x - 60 - ph * 160
        o += f'<path d="M{xx:.0f},{yy:.0f} h{-length * (1 - ph):.0f}" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" opacity="{op * (1 - ph):.2f}"/>'
    return o


def dust_puff(x, y, u, n=7, seed=5, col="#E8D6B5"):
    if u <= 0 or u >= 1:
        return ""
    rnd = random.Random(seed)
    o = ""
    for i in range(n):
        a = math.radians(rnd.uniform(150, 250))
        d = 40 + 160 * eio(u) * rnd.uniform(.6, 1.1)
        r = (26 + 30 * u) * rnd.uniform(.7, 1.2)
        o += f'<circle cx="{x + d * math.cos(a):.0f}" cy="{y + d * math.sin(a) * .35 - 20 * u:.0f}" r="{r:.0f}" fill="{col}" opacity="{0.85 * (1 - u):.2f}"/>'
    return o


def leaves(t, n=10, seed=8, u=1.0):
    rnd = random.Random(seed)
    o = ""
    for i in range(n):
        x = (rnd.uniform(0, 1400) + t * rnd.uniform(200, 420)) % 1400 - 160
        y = rnd.uniform(300, 1500) + 40 * math.sin(t * 2 + i)
        a = t * 200 * rnd.choice((-1, 1)) + i * 40
        o += (f'<g transform="translate({x:.0f},{y:.0f}) rotate({a:.0f})" opacity="{u:.2f}"><path d="M0,-18 Q14,0 0,18 Q-14,0 0,-18 Z" fill="{rnd.choice(["#7CCB6E", "#F4A261", "#FFD166"])}"/></g>')
    return o


def butterfly(t, x, y, s=1.0):
    f = abs(math.sin(t * 14))
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><ellipse cx="-18" cy="-10" rx="{22 * f + 4:.0f}" ry="24" fill="#FF8FAB"/>'
            f'<ellipse cx="18" cy="-10" rx="{22 * f + 4:.0f}" ry="24" fill="#FF8FAB"/><ellipse cx="-14" cy="16" rx="{14 * f + 3:.0f}" ry="14" fill="#FFD166"/>'
            f'<ellipse cx="14" cy="16" rx="{14 * f + 3:.0f}" ry="14" fill="#FFD166"/><rect x="-4" y="-24" width="8" height="48" rx="4" fill="#3B2A3F"/></g>')


def bush(x, y, s=1.0, berries=True):
    o = (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><circle cx="-70" cy="-60" r="80" fill="#4CAF50"/><circle cx="40" cy="-80" r="95" fill="#5DBB63"/>'
         '<circle cx="120" cy="-50" r="70" fill="#4CAF50"/><rect x="-150" y="-50" width="340" height="50" fill="#4CAF50"/>')
    if berries:
        for (bx, by) in ((-60, -90), (-20, -40), (30, -120), (70, -70), (120, -90), (-100, -40), (150, -40)):
            o += f'<circle cx="{bx}" cy="{by}" r="14" fill="#E63946"/><circle cx="{bx - 4}" cy="{by - 4}" r="4" fill="#FFFFFF" opacity="0.7"/>'
    return o + "</g>"


def flap_of(t, speed=13.0, amp=55, phase=0.0):
    return -20 - amp * (0.5 + 0.5 * math.sin(t * speed + phase))


def bb(t, seed):
    return F.blink_at(t, seed)


# ───────────────────────── المشاهد ─────────────────────────
LINE = [("proud", 300), ("pigeon", 520), ("swallow", 720), ("sparrow", 910)]


def s_lineup(t, u):
    """الطيور الأربعة على خط البداية، والسلحفاة جانباً."""
    z = lerp(1.28, 1.36, eio(u))
    o = meadow(t)
    o += start_log()
    o += turtle(t, 430, GY + 250, 0.9)
    for i, (k, x) in enumerate(LINE):
        bob = 4 * math.sin(t * 3 + i)
        o += shadow(x, GY + 6, 70 * KINDS[k]["size"])
        o += bird(k, t, x, GY, 1.0, 1, flap=0, expr="smug" if k != "sparrow" else "smile", blink=bb(t, i),
                  puff=0.4 + 0.2 * math.sin(t * 2 + i) if k != "sparrow" else 0, tilt=bob * .3)
    return cam(o, z, 610, 1380)


def s_mock(t, u):
    """الأقوياء ينفشون صدورهم ويضحكون، العصفور يخفض رأسه ثم يرفعه بعزم."""
    o = meadow(t)
    o += start_log()
    for i, (k, x) in enumerate(LINE):
        o += shadow(x, GY + 6, 70 * KINDS[k]["size"])
        if k == "sparrow":
            dip = eio(u / 0.35) * (1 - eio((u - 0.55) / 0.25))
            exp = "sad" if u < 0.55 else "determined"
            o += bird(k, t, x, GY, 1.0, -1 if u < 0.55 else 1, flap=-10 * (u > 0.6) * math.sin(t * 6), expr=exp,
                      look=(1, 0.6 * dip), head_dip=dip, blink=bb(t, 7), puff=0.25 * eio((u - .6) / .3))
        else:
            laugh = 0.5 + 0.5 * math.sin(t * 16 + i)
            o += bird(k, t, x, GY - 6 * laugh, 1.0, 1, flap=-8, expr="laugh", beak_open=laugh, puff=0.9,
                      wing_point=0.9 if k == "swallow" else 0.0, tilt=-6 * laugh)
    if u > 0.62:   # لمعة العزم حول العصفور
        o += sparkles(t, 910, GY - 140, 120, n=6, seed=3, amp=eio((u - .62) / .2))
    return cam(o, 1.75, 800, 1420)


def s_go(t, u):
    """السلحفاة ترفع الراية فينطلق الجميع."""
    o = meadow(t)
    o += start_log()
    o += turtle(t, 430, GY + 250, 0.9, flag=eio(u / 0.3), wave=1.0)
    for i, (k, x) in enumerate(LINE):
        up = eio((u - 0.35 - 0.04 * i) / 0.5)
        crouch = math.sin(cl((u - 0.25) / 0.12) * math.pi) * 0.12
        yy = GY - 520 * up * (1 if k != "sparrow" else 0.55)
        xx = x + 240 * up
        o += shadow(x + 120 * up, GY + 6, 70 * KINDS[k]["size"] * (1 - .6 * up))
        o += dust_puff(x - 20, GY, cl((u - 0.38) / 0.55), seed=i + 2)
        o += bird(k, t, xx, yy + 20 * crouch, 1.0, 1, flap=flap_of(t, 16, phase=i) if up > 0.02 else -10,
                  legs="tuck" if up > 0.15 else "stand", expr="determined" if k == "sparrow" else "smug", tilt=-14 * up)
    o += leaves(t, 8, u=eio((u - .4) / .3))
    return cam(o, 1.2, 640, 1250)


def sky_scroll(t, off):
    o = sky(t, top="#6EC1F0", bot="#E6F7FF")
    for k, (x0, y0, s) in enumerate(((200, 700, 1.3), (900, 1100, 1.0), (500, 1500, 1.4), (1300, 900, 1.1))):
        x = (x0 - off * (0.6 + .1 * k)) % 1800 - 300
        o += cloud(x, y0, s)
    o += f'<path d="M-200,1850 Q300,1700 700,1800 T1400,1780 V2100 H-200 Z" fill="#9ED89B"/>'
    return o


def s_ahead(t, u):
    """الأقوياء يطيرون بعيداً في المقدّمة، والعصفور خلفهم يرفرف بقوة."""
    off = t * 900
    o = sky_scroll(t, off)
    pos = {"proud": (700, 560), "pigeon": (520, 900), "swallow": (800, 1180), "sparrow": (250 + 80 * u, 1500)}
    for i, k in enumerate(("proud", "pigeon", "swallow", "sparrow")):
        x, y = pos[k]
        y += 18 * math.sin(t * 4 + i)
        o += speed_lines(t, x - 140, y - 120, seed=i)
        o += bird(k, t, x, y, 1.3, 1, flap=flap_of(t, 14 if k != "sparrow" else 20, phase=i), legs="tuck",
                  expr="smug" if k != "sparrow" else "determined", tilt=-8)
    if u > 0.3:   # قطرات تعب صغيرة من العصفور
        for j in range(2):
            ph = (t * 2 + j * .5) % 1
            o += f'<path d="M{190 + 80 * u - 30 * ph:.0f},{1250 - 40 * ph + j * 30:.0f} q-10,14 0,22 q10,-8 0,-22 Z" fill="#8ED1FC" opacity="{1 - ph:.2f}"/>'
    o += leaves(t, 6, seed=12)
    return o


def s_distract(t, u):
    """كل قويّ ينشغل بشيء: الكبير يستعرض بدورات، السنونو يطارد فراشة، الحمامة تنزل لتأكل التوت."""
    off = t * 520
    o = sky_scroll(t, off)
    o += bush(780, 1790, 1.1)
    # الحمامة تهبط على الأرض قرب الشجيرة وتأكل
    lu = eio(u / 0.5)
    px, py = lerp(560, 640, lu), lerp(860, 1800, lu)
    peck = max(0, math.sin(t * 10)) if u > 0.5 else 0
    o += bird("pigeon", t, px, py, 1.2, 1, flap=flap_of(t, 12) * (1 - lu), legs="tuck" if lu < 0.9 else "stand",
              expr="happy" if u > 0.5 else "smile", head_dip=0.7 * peck, beak_open=peck * .6)
    # الكبير يدور في الهواء استعراضاً
    a = u * 2 * math.pi * 1.5
    cx, cy = 560, 640
    o += bird("proud", t, cx + 220 * math.cos(a - math.pi / 2), cy + 200 * math.sin(a - math.pi / 2), 1.1, 1,
              flap=flap_of(t, 12), legs="tuck", expr="smug", tilt=math.degrees(a))
    o += f'<path d="M340,640 A220,200 0 1,0 780,640" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-dasharray="4 26" stroke-linecap="round" opacity="0.8"/>'
    # السنونو يطارد فراشة
    bx, by = 300 + 300 * math.sin(t * 2.2), 1180 + 120 * math.sin(t * 3.4)
    o += butterfly(t, bx + 60, by, 1.4)
    o += bird("swallow", t, bx - 190, by + 70 + 20 * math.sin(t * 5), 1.15, 1, flap=flap_of(t, 15), legs="tuck",
              expr="happy", tilt=-10 + 12 * math.sin(t * 2.2))
    return o


def s_pass(t, u):
    """العصفور يرفرف بثبات ويتجاوزهم واحداً واحداً."""
    off = t * 700
    o = sky_scroll(t, off)
    o += bush(lerp(900, -300, u), 1790, 1.1)
    # المتشتّتون ينزاحون إلى الخلف
    o += bird("pigeon", t, lerp(860, -200, u), 1800, 1.2, 1, legs="stand", expr="happy",
              head_dip=0.7 * max(0, math.sin(t * 10)), beak_open=.4)
    o += bird("proud", t, lerp(980, -120, eio(u * 1.2)), 640 + 30 * math.sin(t * 2), 1.1, 1, flap=flap_of(t, 7, 35),
              legs="tuck", expr="dizzy", tilt=18 * math.sin(t * 5))
    for j in range(3):   # نجوم الدوخة
        a = t * 4 + j * 2.1
        o += sparkle(lerp(980, -120, eio(u * 1.2)) + 80 + 80 * math.cos(a), 300 + 26 * math.sin(a), 0.55, "#FFE066", t * 200)
    sx = lerp(1050, -220, eio(cl((u - .15) * 1.3)))
    o += butterfly(t, sx + 160, 1240 + 60 * math.sin(t * 3), 1.1)
    o += bird("swallow", t, sx, 1380, 1.15, 1, flap=flap_of(t, 15), legs="tuck", expr="happy", tilt=-6)
    # العصفور ثابت في وسط الكادر تقريباً
    x, y = lerp(300, 620, eio(u)), 1060 + 14 * math.sin(t * 6)
    o += speed_lines(t, x - 100, y - 100, n=6, seed=9)
    o += bird("sparrow", t, x, y, 1.7, 1, flap=flap_of(t, 18, 60), legs="tuck", expr="determined", tilt=-10)
    return o


def s_win(t, u):
    """العصفور يعبر قوس الأزهار ويهبط، السلحفاة تعلّق الوسام، والآخرون يصفّقون."""
    o = meadow(t, gy=GY)
    burst = cl((u - 0.16) / 0.25)
    o += finish_arch(620, GY, 0.85, burst)
    # العصفور يهبط ثم يقف
    land = eio(u / 0.3)
    x, y = lerp(160, 620, land), lerp(1000, GY, land)
    stand = land > 0.95
    o += shadow(x, GY + 6, 50 * land)
    o += turtle(t, 250, GY + 10, 0.8, flag=1.0 if u > 0.35 else 0, wave=0.6)
    medal = eio((u - 0.42) / 0.2)
    glow = eio((u - 0.55) / 0.3)
    if u > 0.3:
        o += sparkles(t, x, GY - 170, 220, n=10, seed=6, amp=0.5 + glow)
    o += bird("sparrow", t, x, y, 1.45, 1, flap=-20 if stand else flap_of(t, 16), legs="stand" if stand else "tuck",
              expr="happy" if u > 0.4 else "determined", medal=medal, glow=glow * 0.9, puff=0.3 * medal, tilt=0 if stand else -10)
    # الآخرون يصلون ويصفّقون بأجنحتهم وهم واقفون
    arr = eio((u - 0.45) / 0.3)
    for i, (k, x0) in enumerate((("proud", 90), ("pigeon", 960), ("swallow", 1090))):
        if arr <= 0:
            continue
        clap = 0.5 + 0.5 * math.sin(t * 14 + i)
        o += shadow(x0, GY + 6, 60 * KINDS[k]["size"] * arr)
        o += bird(k, t, x0 + (1 - arr) * (-300 if x0 < 540 else 300), GY, 0.85, 1 if x0 < 540 else -1,
                  flap=-30 - 50 * clap, expr="happy", beak_open=.5 * clap, blink=0, legs="run" if arr < 0.97 else "stand", phase=i)
    if u > 0.55:
        for j in range(5):
            o += heart(300 + j * 130 + 20 * math.sin(t * 3 + j), 960 - 80 * ((t * .8 + j * .3) % 1), 0.8, "#FF6B8A")
    g = eio((u - 0.75) / 0.25)
    o += f'<rect width="{W}" height="{H}" fill="{rg("endglow", "#FFE680", 1)}" opacity="{0.55 * g:.2f}"/>'
    return cam(o, lerp(1.22, 1.3, eio(u)), 590, 1330)


def confetti(t, t0, cx, cy, n=40, seed=21, spread=520, rain=False):
    """قصاصات ملوّنة: انفجار من نقطة عند t0، أو مطر من أعلى (rain)."""
    if t < t0:
        return ""
    rnd = random.Random(seed)
    o = ""
    d = t - t0
    for i in range(n):
        col = rnd.choice(["#FF6B6B", "#FFD166", "#06D6A0", "#4D96FF", "#FF8FAB", "#CDB4DB"])
        if rain:
            x = rnd.uniform(-60, 1140) + 30 * math.sin(d * 2 + i)
            y = (rnd.uniform(-1900, 0) + d * rnd.uniform(260, 420)) % 2100 - 100
            op = 1.0
        else:
            a = rnd.uniform(-math.pi * .95, -math.pi * .05)
            v = rnd.uniform(.5, 1.0) * spread
            x = cx + math.cos(a) * v * (1 - math.exp(-d * 4)) + 20 * math.sin(d * 5 + i)
            y = cy + math.sin(a) * v * (1 - math.exp(-d * 4)) + 260 * d * d * 0.5
            op = max(0.0, 1 - d / 3.2)
        r = d * rnd.uniform(300, 700) + i * 30
        w, h = rnd.uniform(14, 22), rnd.uniform(8, 12)
        o += f'<rect x="{-w / 2:.0f}" y="{-h / 2:.0f}" width="{w:.0f}" height="{h * abs(math.cos(math.radians(r * .7))) + 2:.0f}" fill="{col}" opacity="{op:.2f}" transform="translate({x:.0f},{y:.0f}) rotate({r:.0f})"/>'
    return o


def podium(x, y, h=(170, 260, 120), shine=0.0):
    """منصّة الفوز (فضّي، ذهبي، برونزي) بلا أرقام: نجمة كبيرة على الذهبي."""
    o = ""
    cols = (("#C9D6DF", "#AFC0CC"), ("#FFC94A", "#F2B21C"), ("#E6A56E", "#C98850"))
    for k, (hh, (c1, c2)) in enumerate(zip(h, cols)):
        x0 = x - 330 + k * 220
        o += f'<rect x="{x0}" y="{y - hh}" width="220" height="{hh}" fill="{c1}"/><rect x="{x0}" y="{y - hh}" width="220" height="18" fill="{c2}"/>'
        stars = (2, 1, 3)[k] if False else 0
    o += f'<path transform="translate({x},{y - 140}) scale({1 + .08 * math.sin(shine * 8):.3f})" d="M0,-60 L17,-20 L60,-18 L27,10 L38,52 L0,28 L-38,52 L-27,10 L-60,-18 L-17,-20 Z" fill="#FFFFFF" opacity="0.9"/>'
    return o


def s_burst(t, u):
    """العصفور يقطع الشريط فتنفجر القصاصات، ويهبط واقفاً على قدميه."""
    o = meadow(t, gy=GY)
    burst = cl((u - 0.25) / 0.2)
    o += finish_arch(620, GY, 0.85, burst)
    land = eio(u / 0.55)
    x, y = lerp(160, 620, land), lerp(1000, GY, land)
    stand = land > 0.97
    o += shadow(x, GY + 6, 50 * land)
    o += turtle(t, 250, GY + 10, 0.8, flag=1.0, wave=1.0)
    o += bird("sparrow", t, x, y, 1.45, 1, flap=-20 if stand else flap_of(t, 16), legs="stand" if stand else "tuck",
              expr="determined" if not stand else "smile", look=(1, 0), tilt=0 if stand else -10)
    o += confetti(t, 12.0 + 1.3 * 0.3, 620, GY - 420, n=60, seed=3)
    o += sparkles(t, 620, GY - 380, 260, n=10, seed=5, amp=burst * (1 - burst * .3))
    return cam(o, lerp(1.22, 1.3, eio(u)), 590, 1330)


def s_joy(t, u):
    """لقطة قريبة: العصفور يدرك أنه فاز، فيقفز فرحاً مرّتين وجناحاه إلى أعلى، والقصاصات تمطر."""
    o = meadow(t, gy=GY)
    o += finish_arch(620, GY, 0.85, 1.0)
    # إدراك: عينان تتلفّتان ثم فرح
    realize = u < 0.22
    hop = 0.0
    for c in (0.28, 0.62):           # قفزتان، كل واحدة 0.3 من المشهد
        v = (u - c) / 0.3
        if 0 <= v <= 1:
            hop = math.sin(v * math.pi)
    air = hop > 0.08
    y = GY - 170 * hop
    look = (math.sin(t * 9), 0) if realize else (1, -0.3)
    o += shadow(620, GY + 6, 60 * (1 - .5 * hop))
    o += bird("sparrow", t, 620, y, 1.45, 1, flap=-95 if air else -70 + 20 * math.sin(t * 12) if not realize else -10,
              legs="tuck" if air else "stand", expr="smile" if realize else "laugh", beak_open=0 if realize else .7,
              look=look, puff=0 if realize else .35, tilt=-6 * hop)
    if realize:
        o += f'<g opacity="{eio(u / .1):.2f}">' + sparkle(700, GY - 420, 0.8, "#FFFFFF", t * 90) + '</g>'
    o += confetti(t, 13.0, 0, 0, n=70, seed=9, rain=True)
    for j in range(4):
        o += heart(470 + j * 100 + 18 * math.sin(t * 3 + j), GY - 380 - 220 * ((t * .7 + j * .27) % 1), 0.7, "#FF6B8A")
    return cam(o, 1.75, 620, 1390)


def s_medal(t, u):
    """السلحفاة تمشي إلى العصفور وترفع الوسام على عصاها، فينحني العصفور ليلبسه ويلمع على صدره."""
    o = meadow(t, gy=GY)
    o += finish_arch(620, GY, 0.85, 1.0)
    walk_u = eio(u / 0.35)
    tx = lerp(250, 400, walk_u)
    give = cl((u - 0.38) / 0.22)          # رفع العصا نحو العصفور
    on = u > 0.6                           # لحظة انتقال الوسام
    bow = math.sin(cl((u - 0.42) / 0.3) * math.pi)
    o += turtle(t, tx, GY + 10, 0.8, flag=1.0 - 0.55 * eio(give) if not on else lerp(.45, 1, eio((u - .6) / .2)),
                medal=0.0 if on else 1.0, walk=1.0 if walk_u < 0.98 else 0.0)
    shine = eio((u - 0.6) / 0.15)
    o += shadow(620, GY + 6, 60)
    o += bird("sparrow", t, 620, GY, 1.45, 1, flap=-20, legs="stand", expr="happy", head_dip=0.8 * bow,
              medal=1.0 if on else 0.0, puff=.45 * shine, glow=.5 * shine * (1 - .4 * math.sin(t * 6)))
    if on:
        o += sparkles(t, 600, GY - 230, 170, n=12, seed=11, amp=0.6 + 0.6 * shine)
    o += confetti(t, 13.0, 0, 0, n=40, seed=19, rain=True)
    return cam(o, 1.6, 560, 1380)


def s_podium(t, u):
    """منصّة الفوز: العصفور يقفز إلى القمّة الذهبية، الحمامة والسنونو يصفّقان على الدرجتين، والكبير ينحني مهنّئاً."""
    o = meadow(t, gy=GY)
    px = 560
    o += podium(px, GY, shine=t)
    top = GY - 260
    # العصفور يقفز من الأرض إلى القمّة
    v = eio(cl(u / 0.22))
    x = lerp(860, px, v)
    y = lerp(GY, top, v) - 220 * math.sin(v * math.pi)
    air = 0.02 < v < 0.98
    o += bird("sparrow", t, x, y, 1.3, -1 if v < 0.5 else 1, flap=-90 if air else -60 - 30 * abs(math.sin(t * 7)),
              legs="tuck" if air else "stand", expr="laugh" if not air else "happy", beak_open=.5 if not air else 0,
              medal=1.0, puff=.4, glow=0.55 + .25 * math.sin(t * 4))
    # الحمامة على الفضّي، والسنونو على البرونزي، يصفّقان
    arr = eio(cl((u - 0.1) / 0.25))
    for i, (k, xx, hh, f) in enumerate((("pigeon", px - 220, 170, 1), ("swallow", px + 220, 120, -1))):
        clap = 0.5 + 0.5 * math.sin(t * 14 + i)
        sx = xx + (1 - arr) * 500 * (-1 if f > 0 else 1)
        yy = GY - hh if arr > 0.97 else GY
        o += bird(k, t, sx, yy, 0.72, f, flap=-40 - 50 * clap, expr="happy", beak_open=.5 * clap,
                  legs="run" if arr < 0.97 else "stand", phase=i)
    # الطائر الكبير يقف على الأرض وينحني مهنّئاً
    bw = eio(cl((u - 0.3) / 0.25))
    o += shadow(200, GY + 6, 80)
    o += bird("proud", t, lerp(-200, 200, bw), GY, 0.8, 1, flap=-10, expr="happy", head_dip=0.9 * math.sin(cl((u - .45) / .3) * math.pi),
              legs="run" if bw < 0.97 else "stand", puff=0)
    o += sparkles(t, px, top - 170, 230, n=12, seed=13, amp=1.0)
    for j in range(6):
        o += heart(260 + j * 110 + 20 * math.sin(t * 3 + j), top - 330 - 200 * ((t * .6 + j * .23) % 1), 0.8, "#FF6B8A")
    o += confetti(t, 13.0, 0, 0, n=60, seed=27, rain=True)
    g = eio((u - 0.72) / 0.28)
    o += f'<rect width="{W}" height="{H}" fill="{rg("endglow", "#FFE680", 1)}" opacity="{0.5 * g:.2f}"/>'
    z = lerp(1.15, 1.55, eio((u - 0.55) / 0.45))
    return cam(o, z, px, lerp(1400, top - 20, eio((u - 0.55) / 0.45)))


TIMELINE = [
    (0.0, 2.2, s_lineup, "خط البداية"),
    (2.2, 4.4, s_mock, "الأقوياء يضحكون من العصفور"),
    (4.4, 5.6, s_go, "الراية والانطلاق"),
    (5.6, 7.4, s_ahead, "الأقوياء في المقدّمة"),
    (7.4, 9.4, s_distract, "كلٌّ ينشغل بشيء"),
    (9.4, 12.0, s_pass, "العصفور يتجاوزهم"),
    (12.0, 13.3, s_burst, "قطع الشريط والقصاصات"),
    (13.3, 15.1, s_joy, "يدرك أنه فاز ويقفز فرحاً"),
    (15.1, 16.9, s_medal, "السلحفاة تقلّده الوسام"),
    (16.9, 20.0, s_podium, "منصّة الفوز والتهنئة"),
]


def frame(t):
    body = ""
    for a, b, fn, _ in TIMELINE:
        if a <= t < b or (b == DUR and t >= a):
            u = cl((t - a) / (b - a))
            body = fn(t, u)
            fin = 1 - smooth((t - a) / 0.18)
            if fin > 0 and a > 0:
                body += f'<rect width="{W}" height="{H}" fill="#FFF8EC" opacity="{fin:.2f}"/>'
            break
    if t < 0.35:
        body += f'<rect width="{W}" height="{H}" fill="#FFF8EC" opacity="{1 - smooth(t / 0.35):.2f}"/>'
    fin = finish4(t)   # يسجّل تعريفاته قبل defs()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'{defs()}<clipPath id="full"><rect width="{W}" height="{H}"/></clipPath><g clip-path="url(#full)">{body}</g>{fin}</svg>')


if __name__ == "__main__":
    out, fps, a, b = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    os.makedirs(out, exist_ok=True)
    for i in range(a, b):
        open(os.path.join(out, f"{i:05d}.svg"), "w").write(frame(i / fps))
