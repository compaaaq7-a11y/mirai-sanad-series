"""فيديو موسيقي سينمائي عمودي (1080×1920): ظلام وغموض ← تصاعد ← انفجار بصري ← ضوء ذهبي.
عناصر العالم: ضوء متحرّك، غبار، دخان، أشعة حجمية، انعكاس، شروق ذهبي، وهج عدسة أنامورفي، حبيبات فيلم.
البطل: ظلّ نحيل بمعطف طويل ووشاح كهرماني يتطاير (ثابت الشكل في كل اللقطات)."""
import math, random

W, H = 1080, 1920
DEFS = {}
INK = "#05070B"
TEAL = "#1E5A63"
AMBER = "#F2A541"
GOLD = "#FFD27A"


def defs():
    if "gr" not in DEFS:
        DEFS["b4"] = '<filter id="b4" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>'
        DEFS["b12"] = '<filter id="b12" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="12"/></filter>'
        DEFS["b40"] = '<filter id="b40" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>'
        DEFS["b90"] = '<filter id="b90" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="90"/></filter>'
        DEFS["gr"] = ('<filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="SEED"/>'
                      '<feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0.09 0"/></filter>')
        DEFS["vg"] = ('<radialGradient id="vg" cx="0.5" cy="0.5" r="0.72"><stop offset="0.55" stop-color="#000" stop-opacity="0"/>'
                      '<stop offset="1" stop-color="#000" stop-opacity="0.75"/></radialGradient>')
        DEFS["beam"] = ('<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFF3F0" stop-opacity="0.55"/>'
                        '<stop offset="1" stop-color="#BFF3F0" stop-opacity="0"/></linearGradient>')
        DEFS["beamA"] = ('<linearGradient id="beamA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD9A0" stop-opacity="0.6"/>'
                         '<stop offset="1" stop-color="#FFD9A0" stop-opacity="0"/></linearGradient>')
        DEFS["refl"] = ('<linearGradient id="refl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.35"/>'
                        '<stop offset="0.5" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        DEFS["rmask"] = '<mask id="rmask"><rect x="-2000" y="0" width="5000" height="3000" fill="url(#refl)"/></mask>'
    return "<defs>" + "".join(DEFS.values()) + "</defs>"


def lg(name, stops, vertical=True):
    if name not in DEFS:
        x2, y2 = ("0", "1") if vertical else ("1", "0")
        DEFS[name] = (f'<linearGradient id="{name}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
                      + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>")
    return f"url(#{name})"


def rg(name, c, op=1.0):
    if name not in DEFS:
        DEFS[name] = (f'<radialGradient id="{name}"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/>'
                      f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
    return f"url(#{name})"


def mixc(a, b, u):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * u):02X}" for x, y in zip(a, b))


# ───────────────────────── البطل ─────────────────────────
def _smooth(pts):
    """منحنى Catmull-Rom ناعم عبر النقاط."""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d


def _limb(x0, y0, x1, y1, x2, y2, w0, w1, w2):
    """طرف مستدقّ بمفصل ناعم (ورك/كتف → ركبة/مرفق → قدم/يد)."""
    def nrm(ax, ay, bx, by):
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1
        return -dy / L, dx / L
    n0 = nrm(x0, y0, x1, y1); n2 = nrm(x1, y1, x2, y2)
    n1 = ((n0[0] + n2[0]) / 2, (n0[1] + n2[1]) / 2)
    L = [(x0 + n0[0] * w0, y0 + n0[1] * w0), (x1 + n1[0] * w1, y1 + n1[1] * w1), (x2 + n2[0] * w2, y2 + n2[1] * w2)]
    R = [(x2 - n2[0] * w2, y2 - n2[1] * w2), (x1 - n1[0] * w1, y1 - n1[1] * w1), (x0 - n0[0] * w0, y0 - n0[1] * w0)]
    return _smooth(L) + " L" + _smooth(R)[1:] + " Z"


def subject(t, walk=0.0, wind=1.0, col=INK, rim=0.0, rimcol=TEAL, scarf=AMBER, arms=0.0, phase=0.0, scarf_len=1.0):
    """مسافر بمعطف طويل وقلنسوة، حول القدمين (0,0)، ارتفاعه ~640. walk دورة مشي، arms 0 أسفل → 1 مفتوحتان."""
    ph = t * 2 * math.pi * 0.9 * walk + phase
    o = ""
    bob = abs(math.sin(ph)) * 8 * walk
    hip = -300 + bob
    # الساقان: ركبة تنثني بطبيعية للأمام، القدم ترتفع في الطور الخلفي
    for s in (-1, 1):
        q = math.sin(ph + (0 if s > 0 else math.pi))
        th = math.radians(24 * q * walk)
        kx, ky = 8 * s + math.sin(th) * 150, hip + math.cos(th) * 150
        bend = math.radians(max(0.0, -q) * 50 * walk + 4)
        fx, fy = kx + math.sin(th - bend) * 150, ky + math.cos(th - bend) * 150
        fy = min(fy, 0)
        o += f'<path d="{_limb(8 * s, hip, kx, ky, fx, fy, 19, 13, 9)}" fill="{col}"/>'
        o += f'<ellipse cx="{fx + 14:.0f}" cy="{fy - 4:.0f}" rx="24" ry="9" fill="{col}" transform="rotate({math.degrees(-th + bend) * 0.5:.0f} {fx:.0f} {fy:.0f})"/>'
    # المعطف: كتفان، خصر، ذيل يتطاير مع الريح
    fl = math.sin(t * 3.1) * 16 * wind
    fl2 = math.sin(t * 3.1 + 1.1) * 24 * wind
    sh = -515 + bob
    coat = [(-50, sh + 10), (-58, sh + 90), (-56, sh + 200), (-72 - fl * 0.4, sh + 300), (-90 - fl2, sh + 390),
             (-40 - fl2 * 1.4, sh + 376), (20 - fl2 * 1.2, sh + 384), (66 - fl * 0.6, sh + 370),
             (60, sh + 260), (54, sh + 150), (52, sh + 40), (44, sh)]
    o += f'<path d="{_smooth(coat + [coat[0]])} Z" fill="{col}"/>'
    # الذراعان بمرفق ناعم
    for s in (-1, 1):
        sw = -math.sin(ph + (0 if s > 0 else math.pi)) * 20 * walk
        a1 = math.radians(6 * s + sw + 80 * arms * s)
        ex, ey = s * 46 + math.sin(a1) * 125, sh + 22 + math.cos(a1) * 125
        a2 = a1 - math.radians(14 * s * (1 - arms)) + math.radians(10 * arms * s)
        hx, hy = ex + math.sin(a2) * 115, ey + math.cos(a2) * 115
        o += f'<path d="{_limb(s * 46, sh + 22, ex, ey, hx, hy, 17, 13, 9)}" fill="{col}"/>'
        o += f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="12" fill="{col}"/>'
    # العنق والرأس بقلنسوة
    hy0 = sh - 78
    o += f'<path d="M-16,{sh + 6} L-13,{sh - 30} L13,{sh - 30} L16,{sh + 6} Z" fill="{col}"/>'
    o += (f'<path d="M-44,{hy0 + 20} Q-46,{hy0 - 50} 2,{hy0 - 56} Q48,{hy0 - 52} 44,{hy0 + 10} '
          f'Q42,{hy0 + 52} 8,{hy0 + 66} Q-36,{hy0 + 60} -44,{hy0 + 20} Z" fill="{col}"/>')
    # الوشاح: يلتفّ حول العنق ثم ينساب خلفه بذيل مستدقّ
    o += f'<path d="{_smooth([(-30, sh - 6), (0, sh + 6), (32, sh - 6)])} L30,{sh - 30} Q0,{sh - 18} -30,{sh - 30} Z" fill="{scarf}"/>'
    Ls = 360 * scarf_len
    pts = []
    for i in range(10):
        u = i / 9
        x = -24 - u * Ls * (0.8 + 0.2 * wind)
        y = sh - 14 + u * 50 + math.sin(t * 6.0 * (0.6 + wind) - u * 4.5) * 40 * u * wind - u * u * 50 * wind
        pts.append((x, y))
    up = [(x, y - 15 * (1 - 0.8 * i / 9)) for i, (x, y) in enumerate(pts)]
    dn = [(x, y + 15 * (1 - 0.8 * i / 9)) for i, (x, y) in enumerate(pts)][::-1]
    o += f'<path d="{_smooth(up)} L{_smooth(dn)[1:]} Z" fill="{scarf}"/>'
    if rim > 0:
        o = (f'<g transform="translate(-7,-5)" opacity="{rim:.2f}" filter="url(#b4)">{o.replace(col, rimcol).replace(scarf, rimcol)}</g>' + o)
    return o


# ───────────────────────── عناصر العالم ─────────────────────────
def dust(t, n=70, seed=1, area=(0, 0, W, H), col="#CFEFF0", speed=1.0, frozen=False, burst=None):
    """غبار عائم؛ burst=(x,y,u) لانفجار جسيمات للخارج."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    o = ""
    for i in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1)
        r = rnd.uniform(1.5, 5.5)
        v = 0 if frozen else speed
        x += math.sin(t * 0.4 * v + i) * 30 * v + t * 12 * v
        y += -t * rnd.uniform(6, 22) * v + math.cos(t * 0.5 * v + i) * 18 * v
        if burst:
            bx, by, u = burst
            a = math.atan2(y - by, x - bx)
            d = 700 * (1 - (1 - u) ** 3)
            x += math.cos(a) * d * rnd.uniform(0.4, 1); y += math.sin(a) * d * rnd.uniform(0.4, 1)
        if not burst:
            x = (x - x0) % (x1 - x0) + x0; y = (y - y0) % (y1 - y0) + y0
        op = 0.25 + 0.55 * abs(math.sin(t * 0.8 + i * 1.7))
        o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{col}" opacity="{op:.2f}"/>'
    return o


def smoke(t, cols=("#1B3A42", "#0E2228"), n=9, seed=4, y=1400, op=0.5):
    rnd = random.Random(seed)
    o = ""
    for i in range(n):
        x = (rnd.uniform(-300, W + 300) + t * rnd.uniform(15, 45)) % (W + 600) - 300
        yy = y + rnd.uniform(-500, 300) + math.sin(t * 0.3 + i) * 40
        rx, ry = rnd.uniform(260, 520), rnd.uniform(120, 260)
        o += f'<ellipse cx="{x:.0f}" cy="{yy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{cols[i % 2]}" opacity="{op:.2f}" filter="url(#b40)"/>'
    return o


def beam(x, top, w0, w1, h, ang, grad="beam", op=1.0):
    return (f'<g transform="rotate({ang:.1f} {x} {top})" opacity="{op:.2f}" filter="url(#b12)">'
            f'<polygon points="{x - w0 / 2},{top} {x + w0 / 2},{top} {x + w1 / 2},{top + h} {x - w1 / 2},{top + h}" fill="url(#{grad})"/></g>')


def orb(x, y, r, col="#BFF3F0", op=1.0):
    return (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 4:.0f}" fill="{rg("org" + col.strip("#"), col, 0.35)}" opacity="{op:.2f}"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="#FFFFFF" opacity="{op:.2f}" filter="url(#b4)"/>')


def flare(x, y, w=1600, col="#7FD8FF", op=0.6):
    """وهج عدسة أنامورفي: خط أفقي طويل ناعم + حلقات صغيرة."""
    return (f'<g opacity="{op:.2f}" style="mix-blend-mode:screen"><ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w / 2:.0f}" ry="5" fill="{col}" filter="url(#b4)"/>'
            f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w / 4:.0f}" ry="2" fill="#FFFFFF"/>'
            f'<circle cx="{W - x * 0.8:.0f}" cy="{H - y * 0.6:.0f}" r="40" fill="none" stroke="{col}" stroke-width="3" opacity="0.4"/>'
            f'<circle cx="{W - x * 0.6:.0f}" cy="{H - y * 0.4:.0f}" r="18" fill="{col}" opacity="0.25"/></g>')


def dark_bg(t, light=0.0):
    o = f'<rect x="-900" y="-900" width="{W + 1800}" height="{H + 1800}" fill="{lg("dk", [(0, "#03060A"), (0.6, "#071419"), (1, "#020406")])}"/>'
    o += f'<ellipse cx="540" cy="1180" rx="900" ry="520" fill="{TEAL}" opacity="{0.18 + 0.2 * light:.2f}" filter="url(#b90)"/>'
    return o


def floor(y=1500, col="#0A171C"):
    return (f'<rect x="-900" y="{y}" width="{W + 1800}" height="{H - y + 900}" fill="{lg("fl", [(0, "#0D2228"), (1, "#020507")])}"/>'
            f'<rect x="-900" y="{y}" width="{W + 1800}" height="3" fill="#2F6E78" opacity="0.5"/>')


def reflection(svg_subject, x, y, sc):
    """انعكاس على أرض مبلّلة: نسخة مقلوبة تتلاشى."""
    return (f'<g transform="translate({x},{y}) scale({sc},{-sc * 0.9})" opacity="0.28" filter="url(#b4)">{svg_subject}</g>')


def sunrise_bg(t, u=1.0):
    """منظر الشروق الذهبي الواسع: سماء متدرّجة، شمس بوهج، جبال بعيدة وضباب."""
    o = f'<rect x="-900" y="-900" width="{W + 1800}" height="{H + 1800}" fill="{lg("sky", [(0, "#0F2E3A"), (0.35, "#3E5A6A"), (0.62, "#E79A55"), (0.75, "#FFD27A"), (1, "#7A4A2A")])}"/>'
    sy = 1180 - 40 * u
    o += f'<circle cx="540" cy="{sy:.0f}" r="520" fill="{rg("sunb", "#FFD9A0", 0.7)}"/>'
    o += f'<circle cx="540" cy="{sy:.0f}" r="120" fill="#FFF4D6" filter="url(#b12)"/>'
    for k, (yy, col, amp, seed) in enumerate([(1250, "#8C5A43", 70, 2), (1330, "#5E3A2E", 110, 5), (1440, "#3A2420", 150, 9)]):
        rnd = random.Random(seed)
        pts = [(-900, yy)]
        x = -900
        while x < W + 900:
            x += rnd.uniform(90, 200)
            pts.append((x, yy - rnd.uniform(0, amp)))
        d = "M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts) + f" L{W + 900},{H + 900} L-900,{H + 900} Z"
        o += f'<path d="{d}" fill="{col}"/>'
        o += f'<rect x="-900" y="{yy - 40}" width="{W + 1800}" height="120" fill="#FFD9A0" opacity="{0.18 - k * 0.04:.2f}" filter="url(#b40)"/>'
    o += f'<rect x="-900" y="1440" width="{W + 1800}" height="1400" fill="{lg("gnd", [(0, "#3A2420"), (1, "#140B08")])}"/>'
    return o


def finish(t, warm=0.0, flash=0.0):
    """تدرّج لوني (ظلال فيروزية/إضاءات كهرمانية) + حبيبات + تعتيم أطراف + وميض إيقاعي."""
    seed = int(t * 24) % 50
    defs()
    DEFS["gr"] = ('<filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="%d"/>'
                  '<feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0.09 0"/></filter>') % seed
    o = f'<rect width="{W}" height="{H}" fill="{mixc("#0B3A44", "#FFB347", warm)}" opacity="0.12" style="mix-blend-mode:soft-light"/>'
    o += f'<rect width="{W}" height="{H}" filter="url(#gr)"/><rect width="{W}" height="{H}" fill="url(#vg)"/>'
    if flash > 0:
        o += f'<rect width="{W}" height="{H}" fill="#FFF3DA" opacity="{min(0.6, flash):.2f}"/>'
    return o
