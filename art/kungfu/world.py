"""عالم الفيلم: سماء بأوقات اليوم، شمس، طبقات ضباب، أشجار صنوبر وقيقب بمنظور جوّي، بوابة شرقية، ساحة حجرية،
دمية خشبية، جذوع توازن، حواجز، ساحة النزال، وقمة الجبل. كل شيء SVG بإحداثيات 1920×1080."""
import math, random

W, H = 1920, 1080
TOD = {   # أعلى السماء، الأفق، لون الضباب، ظلّ الجبال البعيدة، الأرض، شدة الذهب
    "predawn": ("#1B2545", "#6B6F8F", "#A9AEC6", "#3B4262", "#4A4E5E", 0.2),
    "dawn":    ("#2E4A6E", "#F2B27A", "#F6D7B8", "#5D6A8A", "#7B6E64", 0.8),
    "day":     ("#4FA3D9", "#CFE8F2", "#E6F2F2", "#7FA3B5", "#9A8E7E", 0.4),
    "sunset":  ("#3B2A5A", "#F08A4B", "#F4B98A", "#5A4468", "#6E5650", 1.0),
    "night":   ("#070B1E", "#1E2A4E", "#3A4670", "#141B36", "#262A3A", 0.0),
    "sunrise": ("#2A3F6E", "#FFC36B", "#FFE2B0", "#5C6B94", "#80705E", 1.0),
}


def lerpc(a, b, u):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * u):02X}" for x, y in zip(a, b))


def pal(k1, k2=None, u=0.0):
    a = TOD[k1]
    if not k2:
        return a
    b = TOD[k2]
    return tuple(lerpc(a[i], b[i], u) if i < 5 else a[i] + (b[i] - a[i]) * u for i in range(6))


def sky(p, sun=None, stars=0.0, t=0.0):
    top, hor, mist, far, gr, gold = p
    o = (f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
         f'<stop offset="0.75" stop-color="{hor}"/></linearGradient>'
         f'<radialGradient id="sg"><stop offset="0" stop-color="#FFF3C8" stop-opacity="0.95"/><stop offset="0.25" stop-color="#FFD27A" stop-opacity="0.55"/>'
         f'<stop offset="1" stop-color="#FFB040" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="vg" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient>'
         f'<filter id="gr" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="{int(t * 24) % 97}"/>'
         f'<feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 1.2 -0.25"/></filter>'
         f'<filter id="bl"><feGaussianBlur stdDeviation="18"/></filter></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#sk)"/>')
    if stars > 0:
        rnd = random.Random(7)
        for i in range(140):
            x, y = rnd.random() * W, rnd.random() * 620
            tw = 0.5 + 0.5 * math.sin(t * 2 + i)
            o += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.random() * 1.8 + 0.6:.1f}" fill="#FFF" opacity="{stars * (0.3 + 0.6 * tw):.2f}"/>'
    if sun:
        x, y, r = sun
        o += f'<circle cx="{x}" cy="{y}" r="{r * 6}" fill="url(#sg)"/><circle cx="{x}" cy="{y}" r="{r}" fill="#FFF0C2"/>'
    return o


def mountains(p, y0=640, seed=1, col=None, amp=160, n=7, op=1.0):
    """قمم كارستية شرقية: أعمدة صخرية مستديرة الرؤوس متفاوتة الارتفاع."""
    rnd = random.Random(seed)
    col = col or p[3]
    o = f'<rect x="-100" y="{y0}" width="{W + 200}" height="{H - y0 + 50}" fill="{col}" opacity="{op}"/>'
    x = -120
    while x < W + 100:
        w = rnd.randint(110, 230)
        h = rnd.randint(int(amp * 0.5), amp + 80)
        top = y0 - h
        o += (f'<path d="M{x},{y0 + 2} C{x + w * 0.05:.0f},{top + h * 0.35:.0f} {x + w * 0.15:.0f},{top:.0f} {x + w * 0.5:.0f},{top:.0f} '
              f'C{x + w * 0.85:.0f},{top:.0f} {x + w * 0.95:.0f},{top + h * 0.35:.0f} {x + w},{y0 + 2}Z" fill="{col}" opacity="{op}"/>')
        x += int(w * rnd.uniform(0.55, 0.9))
    return o


def mist(p, y, h=160, op=0.6, t=0.0, drift=20):
    o = ""
    for i in range(3):
        dx = (t * drift * (1 + i * 0.4)) % 900 - 450
        o += (f'<ellipse cx="{300 + i * 650 + dx:.0f}" cy="{y + i * 18}" rx="{700}" ry="{h / 2:.0f}" fill="{p[2]}" '
              f'opacity="{op * (0.55 - i * 0.12):.2f}" filter="url(#bl)"/>')
    return o


def clump(cx, cy, w, h, col, seed):
    """تاج أوراق كالسحابة: دوائر متداخلة بقاعدة مسطّحة."""
    rnd = random.Random(seed)
    o = f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{w / 2:.0f}" ry="{h * 0.32:.0f}" fill="{col}"/>'
    n = max(3, int(w / 40))
    for i in range(n):
        x = cx - w / 2 + w * (i + 0.5) / n
        r = h * (0.38 + 0.25 * rnd.random()) * (1 - abs(i - (n - 1) / 2) / n * 0.8)
        o += f'<circle cx="{x:.0f}" cy="{cy - r * 0.45:.0f}" r="{r:.0f}" fill="{col}"/>'
    return o


def pine(x, y, s, col, seed=0):
    """صنوبر شرقي: جذع متعرّج وأغصان أفقية تحمل تيجاناً كالسحاب."""
    rnd = random.Random(seed)
    lean = rnd.choice((-1, 1))
    o = (f'<path d="M{x},{y} C{x + lean * 30 * s:.0f},{y - 120 * s:.0f} {x - lean * 40 * s:.0f},{y - 200 * s:.0f} {x + lean * 20 * s:.0f},{y - 320 * s:.0f}" '
         f'stroke="{col}" stroke-width="{18 * s:.1f}" fill="none" stroke-linecap="round"/>')
    tiers = ((-1, 0.42, 170), (1, 0.62, 150), (-1, 0.8, 120), (1, 0.97, 100))
    for i, (side, f, w) in enumerate(tiers):
        bx, by = x + lean * 10 * s, y - 330 * s * f
        tx = bx + side * (40 + rnd.random() * 40) * s
        o += f'<path d="M{bx:.0f},{by + 10 * s:.0f} Q{(bx + tx) / 2:.0f},{by - 6 * s:.0f} {tx:.0f},{by - 4 * s:.0f}" stroke="{col}" stroke-width="{7 * s:.1f}" fill="none"/>'
        o += clump(tx, by - 10 * s, w * s, 56 * s, col, seed * 10 + i)
    return o


def treeline(p, y, s, seed, col, n=9):
    rnd = random.Random(seed)
    o = ""
    for i in range(n):
        x = -100 + i * (W + 200) / n + rnd.randint(-60, 60)
        o += pine(x, y, s * (0.8 + rnd.random() * 0.4), col, seed + i)
    return o


def gate(x, y, s, col="#9B3128", roof="#2F2626"):
    """بوابة صينية (بايفانغ): عمودان، عارضة ولوحة، وسقف بأطراف مرفوعة."""
    def roof_path(yy, half, th):
        return (f'<path d="M{x - half * s:.0f},{yy - 30 * s:.0f} Q{x - half * 0.8 * s:.0f},{yy:.0f} {x - half * 0.55 * s:.0f},{yy:.0f} '
                f'L{x + half * 0.55 * s:.0f},{yy:.0f} Q{x + half * 0.8 * s:.0f},{yy:.0f} {x + half * s:.0f},{yy - 30 * s:.0f} '
                f'L{x + half * 0.7 * s:.0f},{yy - th * s:.0f} L{x - half * 0.7 * s:.0f},{yy - th * s:.0f}Z" fill="{roof}"/>')
    o = (f'<rect x="{x - 170 * s:.0f}" y="{y - 330 * s:.0f}" width="{28 * s:.0f}" height="{330 * s:.0f}" fill="{col}"/>'
         f'<rect x="{x + 142 * s:.0f}" y="{y - 330 * s:.0f}" width="{28 * s:.0f}" height="{330 * s:.0f}" fill="{col}"/>'
         f'<rect x="{x - 185 * s:.0f}" y="{y - 290 * s:.0f}" width="{370 * s:.0f}" height="{20 * s:.0f}" fill="{col}"/>'
         f'<rect x="{x - 60 * s:.0f}" y="{y - 330 * s:.0f}" width="{120 * s:.0f}" height="{40 * s:.0f}" fill="#2A1E1A" stroke="#F2B33D" stroke-width="{3 * s:.1f}"/>')
    o += roof_path(y - 330 * s, 260, 46)
    return o


def courtyard(p, y=800, cam_x=0):
    """أرضية حجرية بخطوط منظور."""
    gr = p[4]
    o = f'<rect x="-200" y="{y}" width="{W + 400}" height="{H - y + 50}" fill="{gr}"/>'
    o += f'<rect x="-200" y="{y}" width="{W + 400}" height="6" fill="#000" opacity="0.18"/>'
    for i in range(-14, 15):
        x0 = W / 2 + i * 70 - cam_x * 0.2
        o += f'<line x1="{x0:.0f}" y1="{y}" x2="{W / 2 + i * 260 - cam_x:.0f}" y2="{H + 40}" stroke="#000" stroke-opacity="0.12" stroke-width="2"/>'
    for j, yy in enumerate((y + 30, y + 75, y + 140, y + 230)):
        o += f'<line x1="-200" y1="{yy}" x2="{W + 200}" y2="{yy}" stroke="#000" stroke-opacity="0.10" stroke-width="2"/>'
    return o


def dummy(x, y, s=1.0, arm=0.0):
    """دمية خشبية (مو يان تشوانغ) بثلاث أذرع."""
    w = "#7A4A2A"
    o = f'<rect x="{x - 26 * s:.0f}" y="{y - 300 * s:.0f}" width="{52 * s:.0f}" height="{300 * s:.0f}" rx="{20 * s:.0f}" fill="{w}"/>'
    for (dy, a) in ((-230, -12 + arm), (-200, 12 - arm), (-120, 25)):
        o += (f'<path d="M{x + 20 * s:.0f},{y + dy * s:.0f} l{80 * s * math.cos(math.radians(a)):.0f},{80 * s * math.sin(math.radians(a)):.0f}" '
              f'stroke="#5C341C" stroke-width="{14 * s:.0f}" stroke-linecap="round"/>')
    return o


def stump(x, y, h, s=1.0):
    return (f'<rect x="{x - 30 * s:.0f}" y="{y - h:.0f}" width="{60 * s:.0f}" height="{h:.0f}" fill="#6B4428"/>'
            f'<ellipse cx="{x}" cy="{y - h:.0f}" rx="{30 * s:.0f}" ry="{9 * s:.0f}" fill="#A9784F"/>'
            f'<ellipse cx="{x}" cy="{y - h:.0f}" rx="{16 * s:.0f}" ry="{4 * s:.0f}" fill="none" stroke="#6B4428" stroke-width="2"/>')


def hurdle(x, y, s=1.0):
    c = "#9C6B3E"
    return (f'<rect x="{x - 60 * s:.0f}" y="{y - 90 * s:.0f}" width="{120 * s:.0f}" height="{14 * s:.0f}" fill="{c}"/>'
            f'<rect x="{x - 56 * s:.0f}" y="{y - 90 * s:.0f}" width="{10 * s:.0f}" height="{90 * s:.0f}" fill="{c}"/>'
            f'<rect x="{x + 46 * s:.0f}" y="{y - 90 * s:.0f}" width="{10 * s:.0f}" height="{90 * s:.0f}" fill="{c}"/>')


def bag(x, y, ang, s=1.0):
    """كيس تدريب معلّق يتأرجح (للتفادي)."""
    r = math.radians(ang)
    bx, by = x + 260 * s * math.sin(r), y + 260 * s * math.cos(r)
    return (f'<line x1="{x}" y1="{y}" x2="{bx:.0f}" y2="{by:.0f}" stroke="#3A2A20" stroke-width="5"/>'
            f'<rect x="{bx - 34 * s:.0f}" y="{by:.0f}" width="{68 * s:.0f}" height="{130 * s:.0f}" rx="{26 * s:.0f}" fill="#8A3B2E" '
            f'transform="rotate({-ang:.1f} {bx:.0f} {by:.0f})"/>')


def peak(p, x=960, y=760):
    """قمة جبل صخرية في المقدمة."""
    return (f'<path d="M{x - 900},{H + 20} L{x - 220},{y + 60} L{x - 120},{y + 10} L{x - 40},{y} L{x + 60},{y + 8} L{x + 160},{y + 70} '
            f'L{x + 900},{H + 20}Z" fill="#2B2F45"/>'
            f'<path d="M{x - 120},{y + 10} L{x - 40},{y} L{x + 60},{y + 8} L{x + 20},{y + 30} L{x - 60},{y + 26}Z" fill="#F2B33D" opacity="0.55"/>')


def finish(t, grade_col="#F2B33D", grade=0.10, grain=0.06):
    """طبقات الإنهاء: تدرّج لوني ناعم + حبيبات + تظليل الحواف (أسلوب سينمائي)."""
    return (f'<rect width="{W}" height="{H}" fill="{grade_col}" opacity="{grade}" style="mix-blend-mode:soft-light"/>'
            f'<rect width="{W}" height="{H}" filter="url(#gr)" opacity="{grain}"/>'
            f'<rect width="{W}" height="{H}" fill="url(#vg)"/>')


def bars(h=70):
    """أشرطة سينمائية 2.39:1 تقريباً."""
    return f'<rect width="{W}" height="{h}" fill="#000"/><rect y="{H - h}" width="{W}" height="{h}" fill="#000"/>'
