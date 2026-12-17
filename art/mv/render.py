"""الفيديو الموسيقي «من الظلام إلى الشروق» — 15 ث عمودي، القطع على إيقاع الأغنية.
python3 render.py --still 1.0,3.0   |   python3 render.py --frames A B  (إلى $S/frames)"""
import sys, os, json, math, random, subprocess
import look as L
from look import W, H, subject, dust, smoke, beam, orb, flare, dark_bg, floor, reflection, sunrise_bg, finish, _limb, _smooth

S = os.environ.get("S", "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/mv")
FPS = 30
DUR = 15.0
N = int(DUR * FPS)
BEATS = [5.36, 5.8, 6.22, 6.64, 7.06, 7.5, 7.94, 8.38]
BURSTS = [10.54, 10.97, 11.46, 11.9]

L.DEFS["mbx"] = '<filter id="mbx" x="-30%" y="-10%" width="160%" height="120%"><feGaussianBlur stdDeviation="38 0"/></filter>'
L.DEFS["mby"] = '<filter id="mby" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="0 30"/></filter>'
L.DEFS["glow"] = '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'


def cl(x):
    return max(0.0, min(1.0, x))


def ease(u):  # ease-in-out cubic
    u = cl(u)
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def eout(u):
    return 1 - (1 - cl(u)) ** 3


def ein(u):
    return cl(u) ** 3


def lerp(a, b, u):
    return a + (b - a) * u


def cam(body, sc=1.0, cx=540, cy=960, rot=0.0, dx=0.0, dy=0.0):
    """كاميرا: تكبير/دوران حول نقطة التركيز ثم إزاحة."""
    return (f'<g transform="translate({540 + dx:.1f},{960 + dy:.1f}) rotate({rot:.2f}) scale({sc:.4f}) translate({-cx:.1f},{-cy:.1f})">{body}</g>')


def put(svg, x, y, sc, flip=False):
    fx = -sc if flip else sc
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({fx:.3f},{sc:.3f})">{svg}</g>'


def hand(x, y, sc, ang, spread=0.5, col=L.INK, rim=0.0):
    """يد تمتدّ من أسفل الإطار: ساعد + كفّ + أصابع بمفاصل ناعمة."""
    o = f'<path d="{_limb(0, 700, 0, 320, 0, 40, 70, 62, 52)}" fill="{col}"/>'
    o += f'<ellipse cx="0" cy="-10" rx="66" ry="80" fill="{col}"/>'
    for k, (fx, ln) in enumerate([(-44, 120), (-15, 140), (15, 135), (42, 110)]):
        a = math.radians((k - 1.5) * 9 * spread)
        b = math.radians((k - 1.5) * 4 * spread + 12 * (1 - spread))
        x1, y1 = fx + math.sin(a) * ln * 0.55, -70 - math.cos(a) * ln * 0.55
        x2, y2 = x1 + math.sin(a + b) * ln * 0.5, y1 - math.cos(a + b) * ln * 0.5
        o += f'<path d="{_limb(fx, -60, x1, y1, x2, y2, 15, 12, 9)}" fill="{col}"/>'
    o += f'<path d="{_limb(-60, 10, -110, -40, -130 - 20 * spread, -100, 18, 14, 10)}" fill="{col}"/>'
    if rim > 0:
        o = f'<g transform="translate(-6,-6)" opacity="{rim:.2f}" filter="url(#b4)">{o.replace(col, L.AMBER)}</g>' + o
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.1f}) scale({sc:.3f})">{o}</g>'


def shapes(t, cx, cy, u, col="#FFD27A"):
    """أشكال ضوء هندسية تدور حول البطل."""
    o = ""
    for k, (n, r, sp) in enumerate([(3, 330, 22), (6, 470, -14), (4, 610, 9)]):
        rr = r * (0.6 + 0.4 * eout(u))
        a0 = t * sp + k * 20
        pts = " ".join(f"{cx + math.cos(math.radians(a0 + 360 / n * i)) * rr:.0f},{cy + math.sin(math.radians(a0 + 360 / n * i)) * rr * 0.9:.0f}" for i in range(n))
        o += f'<polygon points="{pts}" fill="none" stroke="{col}" stroke-width="{5 - k}" opacity="{0.55 * eout(u) - k * 0.1:.2f}" filter="url(#glow)"/>'
    return o


def glass(t, x, w, op=0.5):
    """لوح زجاجي بلمعات مائلة."""
    o = f'<rect x="{x}" y="-100" width="{w}" height="2200" fill="#9FD9E0" opacity="{0.06 * op / 0.5:.2f}"/>'
    sx = x + (t * 60) % w
    o += f'<polygon points="{sx},-100 {sx + 70},-100 {sx - 300},2100 {sx - 370},2100" fill="#E8FBFF" opacity="{0.10 * op / 0.5:.2f}" filter="url(#b12)"/>'
    o += f'<rect x="{x}" y="-100" width="4" height="2200" fill="#CFF6FA" opacity="{0.35 * op / 0.5:.2f}"/>'
    return o


def beat_flash(t):
    """ومضة خفيفة جداً عند القطع (لا وميض مفرط)."""
    f = 0.0
    for b in BEATS:
        if 0 <= t - b < 0.12:
            f = max(f, 0.12 * (1 - (t - b) / 0.12))
    for b in BURSTS:
        if 0 <= t - b < 0.15:
            f = max(f, 0.14 * (1 - (t - b) / 0.15))
    if 0 <= t - 12.6 < 0.5:
        f = max(f, 0.45 * (1 - eout((t - 12.6) / 0.5)))
    return f


# ───────────────────────── اللقطات ─────────────────────────
def sh_open(t, lt, u):
    """0–2.3: ظلام، ضوء واحد ينجرف، غبار، دفع بطيء."""
    ox, oy = lerp(260, 600, ease(u)), lerp(640, 820, ease(u)) + math.sin(t * 2) * 12
    pulse = 1 + 0.25 * math.exp(-((t - 1.44) / 0.15) ** 2) + 0.15 * math.exp(-((t - 1.0) / 0.12) ** 2)
    body = (dark_bg(t, 0.1 * u) + smoke(t, op=0.3) + beam(ox, oy, 10, 520, 1200, lerp(10, -8, ease(u)), op=0.45 * ease(u * 1.5))
            + orb(ox, oy, 24 * pulse, op=eout(u * 3)) + dust(t, 90, 1))
    return cam(body, lerp(1.0, 1.18, ease(u)), ox, oy, dx=lerp(0, -40, u)), 0.0


def sh_walk_wide(t, lt, u):
    """2.3–3.6: ظلّ وحيد يمشي في الأشعّة على أرض مبلّلة."""
    sub = subject(t, walk=1.0, wind=0.8, rim=0.8)
    x = lerp(300, 560, u)
    body = (dark_bg(t, 0.5) + beam(300, -50, 60, 520, 1700, 12, op=0.8) + beam(800, -50, 40, 420, 1700, -10, op=0.55 * ease(u * 2)) + floor()
            + smoke(t, op=0.45) + reflection(sub, x, 1500, 0.95) + put(sub, x, 1500, 0.95) + dust(t, 80, 3) + flare(300, 110, 1300, op=0.45))
    return cam(body, lerp(1.0, 1.1, ease(u)), x, 1200, dx=0, dy=lerp(0, 60, u)), 0.05


def sh_feet(t, lt, u):
    """3.6–4.4: لقطة منخفضة للقدمين ورذاذ الانعكاس، الكاميرا تتسارع."""
    sub = subject(t, walk=1.2, wind=1.0, rim=0.9)
    x = lerp(380, 760, ein(u) * 0.6 + u * 0.4)
    body = (dark_bg(t, 0.6) + beam(700, -400, 80, 700, 2200, -14, op=0.7) + floor(1500)
            + smoke(t, op=0.55, y=1500) + reflection(sub, x, 1500, 2.0) + put(sub, x, 1500, 2.0) + dust(t * 1.4, 70, 5))
    return cam(body, 1.0, 540, 960, dy=lerp(-40, 0, u)), 0.08


def sh_scarf_push(t, lt, u):
    """4.4–5.0: دفع سريع نحو الوشاح والأشعة تدور، ينتهي بانعطافة سريعة."""
    sub = subject(t, walk=1.0, wind=1.4, rim=1.0, rimcol=L.AMBER)
    rot = lerp(0, 6, ein(u))
    body = (dark_bg(t, 0.7) + beam(540, -300, 50, 640, 2300, lerp(-20, 20, ease(u)), op=0.7) + floor()
            + smoke(t, op=0.4) + put(sub, 560, 1500, 1.5) + dust(t * 1.6, 80, 6))
    blur = ' filter="url(#mbx)"' if u > 0.78 else ""
    return f'<g{blur}>' + cam(body, lerp(1.2, 2.2, ein(u)), 520, 700, rot, dx=lerp(0, -500, ein((u - 0.75) * 4))) + '</g>', 0.12


def sh_peak(t, lt, u, k):
    """5.0–8.4: الذروة الأولى — لقطة لكل ضربة."""
    w = 1.3
    if k == 0:  # وصول من الانعطافة: لقطة واسعة، أشعة تتفتّح
        sub = subject(t, 0.0, w, rim=1.0, rimcol=L.AMBER)
        body = (dark_bg(t, 0.9) + "".join(beam(540, -80, 30, 380, 1800, a, op=0.6 * eout(u * 2)) for a in (-28, -12, 12, 28)) + floor()
                + smoke(t, op=0.4) + reflection(sub, 540, 1500, 1.0) + put(sub, 540, 1500, 1.0) + dust(t, 90, 8))
        blur = ' filter="url(#mbx)"' if u < 0.25 else ""
        return f'<g{blur}>' + cam(body, 1.05, 540, 1150, dx=lerp(500, 0, eout(u * 3))) + '</g>', 0.25
    if k == 1:  # رأس جانبي بحافة كهرمانية + دوران
        body = (dark_bg(t, 0.4) + smoke(t, op=0.3) + put(subject(t, 0, w, rim=1.0, rimcol=L.AMBER), 560, 2300, 3.2)
                + flare(360, 380, 1500, "#FFC27A", 0.6) + dust(t, 60, 7, col="#FFE6B0"))
        return cam(body, lerp(1.0, 1.12, eout(u)), 540, 500, lerp(-4, 2, ease(u))), 0.35
    if k == 2:  # الوشاح يملأ الإطار
        sub = subject(t, 0, 1.8, rim=1.0, rimcol=L.AMBER, scarf_len=1.3)
        body = dark_bg(t, 0.5) + beam(900, -100, 60, 500, 2200, -20, "beamA", 0.5) + put(sub, 1350, 2700, 3.6) + dust(t, 70, 11, col="#FFE6B0")
        return cam(body, 1.0, 540, 960, dx=lerp(60, -60, ease(u))), 0.4
    if k == 3:  # واسعة مع دوران الكاميرا
        sub = subject(t, 0, w, rim=0.9)
        body = (dark_bg(t, 0.8) + "".join(beam(x, -80, 40, 420, 1900, a, op=0.6) for x, a in ((240, 14), (840, -14))) + floor()
                + smoke(t, op=0.45) + reflection(sub, 540, 1500, 0.8) + put(sub, 540, 1500, 0.8) + dust(t, 90, 12))
        return cam(body, lerp(1.25, 1.1, eout(u)), 540, 1200, lerp(-10, 4, ease(u))), 0.3
    if k == 4:  # قطع مطابق: الضوء يستقرّ فوق اليد
        body = (dark_bg(t, 0.5) + smoke(t, op=0.35) + hand(560, 1450, 1.6, -6, ease(u), rim=0.9)
                + orb(560, 980 - 40 * ease(u), 34, "#FFE6B0", 1.0) + beam(560, 980, 20, 700, 1100, 180, "beamA", 0.35) + dust(t, 70, 13, col="#FFE6B0"))
        return cam(body, lerp(1.15, 1.0, eout(u)), 560, 1000), 0.4
    if k == 5:  # زاوية منخفضة عملاقة والأشعة خلفه
        sub = subject(t, 0, w, rim=1.0, rimcol=L.AMBER)
        body = (dark_bg(t, 0.9) + "".join(beam(540, 200, 30, 500, 1800, a, "beamA", 0.5) for a in (-160, -180, 160)) + floor(1700)
                + put(sub, 540, 1900, 2.3) + dust(t, 80, 14, col="#FFE6B0"))
        return cam(body, lerp(1.0, 1.08, eout(u)), 540, 960, lerp(3, -3, ease(u))), 0.45
    if k == 6:  # منحدر سرعة: مشي سريع مع خطوط ضوء
        sub = subject(t * 1.8, 1.4, 1.6, rim=1.0, rimcol=L.AMBER)
        x = lerp(200, 880, ease(u))
        streak = "".join(f'<rect x="{(i * 137 - t * 2600) % 1400 - 200:.0f}" y="{300 + i * 97 % 1300}" width="260" height="3" fill="#BFF3F0" opacity="0.35"/>' for i in range(18))
        body = dark_bg(t, 0.8) + beam(540, -100, 60, 600, 2000, 0, op=0.6) + floor() + streak + smoke(t * 2, op=0.4) + reflection(sub, x, 1500, 1.1) + put(sub, x, 1500, 1.1)
        return cam(body, 1.1, x, 1200), 0.4
    # k == 7: دفع نحو الوجه مع وهج
    body = (dark_bg(t, 0.6) + smoke(t, op=0.3) + put(subject(t, 0, 1.0, rim=1.0, rimcol=L.AMBER), 520, 2350, 3.4)
            + flare(540, 420, 1800, "#FFC27A", 0.8) + orb(700, 380, 12, "#FFE6B0") + dust(t, 60, 15, col="#FFE6B0"))
    return cam(body, lerp(1.0, 1.25, ein(u)), 540, 480), 0.5


def sh_hand_slow(t, lt, u):
    """8.4–9.23: حركة بطيئة، يد تقترب من جسيمات معلّقة."""
    tt = 8.4 + lt * 0.25
    body = (dark_bg(tt, 0.5) + smoke(tt, op=0.3) + dust(tt, 120, 21, col="#FFE6B0", frozen=True)
            + "".join(orb(x, y, 7, "#FFE6B0", 0.9) for x, y in ((420, 700), (610, 820), (520, 600), (700, 660)))
            + hand(600, lerp(1650, 1400, ease(u)), 1.5, -14, 0.9, rim=1.0))
    return cam(body, lerp(1.0, 1.08, ease(u)), 560, 900), 0.45


def sh_glass(t, lt, u):
    """9.23–9.94: الانعكاس في الزجاج — البطل ونسخته الشبحية."""
    tt = 9.23 + lt * 0.3
    sub = subject(tt, 0.3, 0.8, rim=0.9)
    ghost = subject(tt, 0.3, 0.8, col="#2A6B74", scarf="#7A5A30")
    body = (dark_bg(tt, 0.6) + beam(540, -100, 50, 600, 2200, 4, op=0.5) + floor()
            + f'<g opacity="0.45" filter="url(#b4)">{put(ghost, 790, 1500, 1.25, flip=True)}</g>'
            + glass(tt, 640, 330) + put(sub, 380, 1500, 1.25) + glass(tt + 2, 60, 200, 0.3) + dust(tt, 60, 22, frozen=True))
    return cam(body, lerp(1.06, 1.0, ease(u)), 560, 1100, dx=lerp(30, -30, ease(u))), 0.4


def sh_vast(t, lt, u):
    """9.94–10.5: لقطة واسعة جداً، البطل صغير في فراغ مظلم تحت شعاع واحد."""
    tt = 9.94 + lt * 0.4
    sub = subject(tt, 0, 0.6, rim=0.8)
    body = (dark_bg(tt, 0.3) + beam(540, -100, 30, 300, 1700, 0, op=0.75) + floor(1560) + smoke(tt, op=0.35, y=1500)
            + reflection(sub, 540, 1560, 0.35) + put(sub, 540, 1560, 0.35) + dust(tt, 70, 23, frozen=True))
    return cam(body, lerp(1.0, 1.06, ease(u)), 540, 1300), 0.35


def sh_orbit(t, lt, u):
    """10.5–12.0: مدار حول البطل، أشكال ضوء هندسية، انفجارات جسيمات على الباص."""
    sub = subject(t, 0, 1.2, rim=1.0, rimcol=L.AMBER)
    ang = lerp(-1, 1, ease(u))
    px = 540 + math.sin(ang * 1.2) * 60
    bg_shift = -ang * 420
    beams = "".join(beam(540 + bg_shift + dx, -80, 40, 420, 1900, a, op=0.55) for dx, a in ((-500, 10), (-150, 4), (200, -4), (550, -10)))
    bursts = ""
    for i, b in enumerate(BURSTS):
        if t >= b:
            bursts += dust(0, 45, 40 + i, area=(px - 30, 1000, px + 30, 1060), col="#FFE6B0", frozen=True, burst=(px, 1030, cl((t - b) / 0.8)))
    body = (dark_bg(t, 0.9) + beams + floor() + smoke(t, op=0.4) + shapes(t, px, 1080, u)
            + reflection(sub, px, 1500, 1.0) + put(sub, px, 1500, 1.0) + bursts + dust(t, 70, 24))
    return cam(body, lerp(1.0, 1.35, ein(u)), px, 1150, lerp(-3, 3, ease(u))), lerp(0.4, 0.7, u)


def sh_pause(t, lt, u):
    """12.0–12.6: لحظة صمت بصري، شقّ ضوء ذهبي يتّسع أمام البطل."""
    sub = subject(t, 0, 0.4, rim=eout(u))
    cw = lerp(2, 120, ein(u))
    crack = (f'<rect x="{540 - cw / 2:.0f}" y="0" width="{cw:.0f}" height="1500" fill="#FFE2A8" filter="url(#b12)" opacity="{0.4 + 0.6 * u:.2f}"/>'
             f'<rect x="{540 - cw / 6:.0f}" y="0" width="{cw / 3:.0f}" height="1500" fill="#FFF8E8"/>')
    body = f'<rect x="-900" y="-900" width="{W + 1800}" height="{H + 1800}" fill="#020405"/>' + crack + floor() + put(sub, 540, 1640, 1.3, flip=True) + dust(t, 40, 25, frozen=True, col="#FFE6B0")
    return cam(body, lerp(1.0, 1.05, ease(u)), 540, 1200), 0.6


def sh_break(t, lt, u):
    """12.6–13.2: الاختراق — الضوء الذهبي يغمر كل شيء، حركة بطيئة وانفجار جسيمات."""
    tt = 12.6 + lt * 0.35
    r = lerp(60, 1500, eout(u * 1.3))
    L.DEFS["rv"] = f'<clipPath id="rv"><circle cx="540" cy="1180" r="{r:.0f}"/></clipPath>'
    sub = subject(tt, 0.4, 1.8, col="#1A0E0A", arms=lerp(0.1, 0.6, ease(u)), scarf_len=1.3)
    golden = sunrise_bg(tt, 0.3) + beam(540, 1180, 80, 1400, 1300, 180, "beamA", 0.4)
    body = (f'<rect x="-900" y="-900" width="{W + 1800}" height="{H + 1800}" fill="#020405"/><g clip-path="url(#rv)">{golden}</g>'
            + put(sub, 540, 1640, lerp(1.6, 1.25, eout(u)), flip=True)
            + dust(0, 110, 26, area=(500, 1100, 580, 1260), col="#FFE6B0", frozen=True, burst=(540, 1180, cl(u * 0.9)))
            + flare(540, 1180, 2000, "#FFC27A", 0.8))
    return cam(body, lerp(1.25, 1.0, eout(u)), 540, 1200), lerp(0.7, 1.0, u)


def sh_end(t, lt, u):
    """13.2–15.0: لقطة واسعة هادئة، البطل وحده في الضوء الذهبي، الجسيمات تخبو."""
    sub = subject(t, 0, lerp(1.2, 0.5, u), col="#1A0E0A", arms=lerp(0.6, 0.75, ease(u)), scarf_len=1.3)
    fade = 1 - ease((u - 0.3) / 0.7)
    body = (sunrise_bg(t, 0.3 + 0.7 * ease(u)) + beam(540, 1180, 80, 1400, 1200, 180, "beamA", 0.28)
            + put(sub, 540, 1530, lerp(0.8, 0.55, ease(u)))
            + f'<g opacity="{fade:.2f}">{dust(t, 80, 27, col="#FFE6B0", speed=0.4)}</g>' + flare(540, 1150, 1800, "#FFC27A", 0.6))
    out = cam(body, lerp(1.12, 1.0, eout(u)), 540, 1300)
    if u > 0.85:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{ein((u - 0.85) / 0.15) * 0.5:.2f}"/>'
    return out, 1.0


SHOTS = [(0.0, 2.3, sh_open), (2.3, 3.6, sh_walk_wide), (3.6, 4.4, sh_feet), (4.4, 5.0, sh_scarf_push)]
edges = [5.0] + BEATS
for i in range(len(BEATS)):
    SHOTS.append((edges[i], edges[i + 1], (lambda k: (lambda t, lt, u: sh_peak(t, lt, u, k)))(i)))
SHOTS += [(8.38, 9.23, sh_hand_slow), (9.23, 9.94, sh_glass), (9.94, 10.5, sh_vast), (10.5, 12.0, sh_orbit),
          (12.0, 12.6, sh_pause), (12.6, 13.2, sh_break), (13.2, 15.01, sh_end)]


def frame(t):
    for a, b, fn in SHOTS:
        if a <= t < b:
            body, warm = fn(t, t - a, (t - a) / (b - a))
            break
    fl = beat_flash(t)
    # تلاشٍ ناعم من الأسود في البداية
    fin = finish(t, warm, fl)
    if t < 0.5:
        fin += f'<rect width="{W}" height="{H}" fill="#000" opacity="{1 - eout(t / 0.5):.2f}"/>'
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
