"""أدوات «السلّة»: جذع ملقى، صخرة منخفضة، شجيرة، خريطة، عصا، أغصان محمولة، السلة العملاقة، كومة أوراق، جحر، تاج غصن."""
import math
from chars2 import shape, line, blob, INK, CREAM, leaf, OUT, basket, fruit


def log_h(x, y, k=1.0):
    g = shape("M-150,0 C-156,-30 -150,-62 -134,-70 L130,-74 C146,-64 150,-30 144,0Z", "#7A5234", 3.4)
    g += line("M-110,-20 L100,-24 M-90,-46 L80,-50", 2, "#5A3A22")
    g += shape(blob(140, -36, 16, 36, seed=3, amp=0.05, n=10), "#D9A066", 3)
    g += f'<ellipse cx="140" cy="-36" rx="9" ry="22" fill="none" stroke="#B67A45" stroke-width="1.6"/>'
    g += shape(blob(-60, -72, 26, 8, seed=2, amp=0.1, n=9), "#7DBA5A", 2.4)
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})">{g}</g>'


def rock(x, y, k=1.0):
    g = shape("M-170,0 C-180,-60 -140,-140 -60,-156 C10,-170 110,-150 150,-90 C176,-50 172,-16 160,0Z", "#9C968C", 3.6)
    g += f'<path d="M20,-160 C90,-150 150,-100 160,-30 C150,-60 110,-120 40,-140Z" fill="#C8C2B6" opacity="0.8"/>'
    g += line("M-120,-40 q30,-20 60,-10 M-20,-110 q30,-10 50,4", 2, "#76706A")
    g += shape(blob(-90, -126, 50, 14, seed=5, amp=0.12, n=10), "#7DBA5A", 2.4)
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})">{g}</g>'


ROCK_TOP = -158   # أعلى الصخرة (محلياً)


def bush(x, y, k=1.0, shake=0.0, t=0.0):
    sx = 6 * math.sin(t * 30) * shake
    g = ""
    for i, (dx, dy, r) in enumerate(((-60, -40, 60), (10, -60, 70), (70, -36, 56), (-10, -20, 70))):
        g += shape(blob(dx + sx, dy, r, r * 0.8, seed=i + 2, amp=0.12, n=11), ["#4E8E4A", "#5E9E52", "#3F7A3E", "#56984E"][i], 3)
    g += f'<path d="M-30,-100 C10,-120 60,-100 90,-70 C50,-90 10,-100 -30,-96Z" fill="#9AD27A" opacity="0.7"/>'
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})">{g}</g>'


def map_paper(x, y, k=1.0, open_=1.0, rot=0.0):
    w = 120 * open_ + 10
    g = shape(f"M{-w / 2:.1f},-46 L{w / 2:.1f},-50 L{w / 2 + 4:.1f},40 L{-w / 2 - 2:.1f},44Z", "#F2E4BE", 3)
    if open_ > 0.6:
        g += line("M-44,20 L-14,-20 L6,6 L26,-30 L48,18", 2.4, "#7A6A50")
        g += line("M-40,30 q30,-10 50,0 q20,10 34,-4", 2, "#C0503A") + line("M30,-6 l8,8 M38,-6 l-8,8", 2.4, "#C0503A")
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({k:.3f})">{g}</g>'


def stick(p, ang, L=110, w=7, col="#8C6238"):
    a = math.radians(ang)
    q = (p[0] + L * math.cos(a), p[1] + L * math.sin(a))
    d = f"M{p[0]:.1f},{p[1]:.1f} L{q[0]:.1f},{q[1]:.1f}"
    return line(d, w + OUT, INK) + line(d, w, col), q


def branch(p, ang, L=260, w=12):
    """غصن طويل محمول بفروع صغيرة وورقات."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    q = (p[0] + L * ca, p[1] + L * sa)
    d = f"M{p[0] - L * 0.5 * ca:.1f},{p[1] - L * 0.5 * sa:.1f} L{q[0] - L * 0.5 * ca:.1f},{q[1] - L * 0.5 * sa:.1f}"
    out = line(d, w + OUT, INK) + line(d, w, "#7A5234")
    for u, side in ((0.15, 1), (0.35, -1), (0.6, 1)):
        bx, by = p[0] + (u - 0.5) * L * ca, p[1] + (u - 0.5) * L * sa
        ex, ey = bx + 40 * math.cos(a - side * 0.7), by + 40 * math.sin(a - side * 0.7)
        out += line(f"M{bx:.1f},{by:.1f} L{ex:.1f},{ey:.1f}", 5 + OUT, INK) + line(f"M{bx:.1f},{by:.1f} L{ex:.1f},{ey:.1f}", 5, "#7A5234")
        out += leaf(ex, ey, math.degrees(a) - side * 40, 18)
    return out


def giant_basket(x, y, grow=1.0, tilt=0.0, uneven=0.0, t=0.0, shake=0.0, fruits=0):
    """السلة العملاقة: grow مراحل البناء (0..1)، uneven ارتفاع الجهة اليسرى، tilt ميلان (درجات) حول الزاوية اليمنى السفلى."""
    W, Hh = 440, 280
    h = Hh * min(1, grow * 1.2)
    rows = int(10 * grow)
    sx = 4 * math.sin(t * 25) * shake
    g = ""
    for i in range(fruits):
        g += fruit(-W * 0.8 + (i % 9) * W * 0.2, -h - 18 - 18 * (i // 9), 0.9)
    lh = h + 60 * uneven
    body = f"M{-W:.0f},{-lh:.0f} L{W:.0f},{-h:.0f} L{W * 0.86:.0f},0 L{-W * 0.86:.0f},0Z"
    g += shape(body, "#B5793F", 4)
    for r in range(1, rows + 1):
        u = r / (10 + 1)
        yl, yr = -lh + lh * u, -h + h * u
        g += line(f"M{-W + 20 * u:.0f},{yl:.0f} L{W - 20 * u:.0f},{yr:.0f}", 5, "#8C5A2B")
    for j in range(-8, 9):
        xx = j * W / 9
        top = -lh + (lh - h) * (j + 9) / 18
        g += line(f"M{xx:.0f},{top:.0f} L{xx * 0.88:.0f},0", 4, "#8C5A2B")
    g += shape(f"M{-W - 14:.0f},{-lh - 16:.0f} L{W + 14:.0f},{-h - 16:.0f} L{W + 10:.0f},{-h + 4:.0f} L{-W - 10:.0f},{-lh + 4:.0f}Z", "#C98A4B", 3)
    return f'<g transform="translate({x + sx:.1f},{y:.1f}) rotate({tilt:.2f} {W * 0.86:.0f} 0)">{g}</g>'


def leaf_pile(x, y, k=1.0, t=0.0, settle=1.0):
    g = ""
    for i in range(16):
        a = i * 2.4
        dx, dy = 260 * math.cos(a) * (0.3 + 0.7 * ((i * 37) % 10) / 10), -70 * abs(math.sin(a)) * settle - 10
        g += shape(blob(dx, dy, 70, 40, seed=i, amp=0.14, n=10), ["#6FA84E", "#A8C05A", "#8C6238", "#5E9446"][i % 4], 2.6)
    for i in range(7):
        a = math.radians(-160 + i * 24)
        g += line(f"M{40 * math.cos(a) * 2:.0f},-40 L{150 * math.cos(a):.0f},{-90 + 60 * abs(math.cos(a)):.0f}", 8 + OUT, INK) + line(f"M{40 * math.cos(a) * 2:.0f},-40 L{150 * math.cos(a):.0f},{-90 + 60 * abs(math.cos(a)):.0f}", 8, "#7A5234")
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})">{g}</g>'


def burrow(x, y, k=1.0):
    g = shape("M-90,0 C-80,-70 80,-70 90,0Z", "#7E6A4A", 3) + shape(blob(0, -14, 36, 24, seed=2, amp=0.05, n=9), "#2A1E14", 2.4)
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})">{g}</g>'


def crown(x, y, k=1.0):
    d = "M-30,0 L-24,-30 L-10,-8 L0,-36 L10,-8 L24,-30 L30,0"
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({k:.3f})">{line(d, 6 + OUT, INK) + line(d, 6, "#7A5234")}{leaf(0, -36, -90, 14)}</g>'


def ground_plan(x0, y, x1, prog):
    """رسم الخطة على الأرض: سلة طويلة تمتدّ نحو الجبل (يظهر تدريجياً)."""
    L = (x1 - x0)
    pts = f"M{x0},{y} L{x0 + 40},{y - 50} L{x1},{y - 70} L{x1 - 30},{y}Z"
    per = 2 * L + 200
    return (f'<path d="{pts}" fill="none" stroke="#5A3A22" stroke-width="7" stroke-linecap="round" stroke-dasharray="{per:.0f}" stroke-dashoffset="{per * (1 - prog):.0f}"/>'
            + "".join(f'<path d="M{x0 + 60 + i * (L - 100) / 8:.0f},{y - 52 - 2 * i} L{x0 + 50 + i * (L - 100) / 8:.0f},{y}" stroke="#5A3A22" stroke-width="5" opacity="{min(1, max(0, prog * 9 - i)):.2f}"/>' for i in range(8)))
