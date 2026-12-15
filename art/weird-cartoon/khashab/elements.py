"""عناصر حلقة «آخر قطعة خشب»: كوخ خشبي بنفسجي في عاصفة ثلجية، مدفأة حديدية جائعة، كرسي وحيد،
نار ودخان وبخار وسخام، والكوخ يحترق من الخارج. كوميديا سوداء كرتونية بلا إصابات."""
import math, random, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/duo")
from chars import *
import importlib.util as _iu
_sp = _iu.spec_from_file_location("dhikra_el", "/home/user/mirai-sanad-series/art/weird-cartoon/dhikra/elements.py")
_dk = _iu.module_from_spec(_sp); _sp.loader.exec_module(_dk)
place = _dk.place

W, H = 1920, 1080
GROUND = 900
# لوحة بنفسجية شتوية
STORM1, STORM2 = "#2E2350", "#5B4A86"
SNOW, SNOW_D, SNOW_S = "#EEEAF6", "#C8C0DC", "#A79CC4"
WALL, WALL_D, WALL_L = "#5A4482", "#45336A", "#6E58A0"
FLOOR, FLOOR_D = "#6A4A3E", "#4E352C"
IRON, IRON_D, IRON_L = "#3C3A4C", "#25232F", "#5C5A70"
WOOD, WOOD_D, WOOD_L = "#B9824F", "#8A5A33", "#D7A878"
FIRE1, FIRE2, FIRE3 = "#FF6A2B", "#FFB23B", "#FFF1A0"
ASH, SMOKE, SOOT = "#9A93A8", "#8C8698", "#2B2433"
EMBER = "#FF5A1F"


# ------------------------------------------------------------------ الثلج والريح
def flakes(t, n=120, seed=1, op=0.9, wind=260, area=(0, 0, W, H)):
    r = random.Random(seed)
    x0a, y0a, wa, ha = area
    b = ""
    for i in range(n):
        x0, sp, sz = r.uniform(0, wa), r.uniform(120, 240), r.choice((2.6, 3.6, 5.0))
        y = y0a + (r.uniform(0, ha) + t * sp) % ha
        x = x0a + (x0 + t * wind + 18 * math.sin(t * 2 + i)) % wa
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{sz}" fill="{SNOW}" opacity="{op * r.uniform(.5, 1):.2f}"/>'
    return b


def wind_lines(x, y, t, n=4, ln=120, op=0.6, dirx=1):
    b = ""
    for i in range(n):
        u = (t * 1.6 + i / n) % 1.0
        xx = x + dirx * u * 260
        yy = y + i * 26 + 8 * math.sin(t * 5 + i)
        b += line(f"M{xx:.0f},{yy:.0f} q{dirx * ln / 2:.0f},-14 {dirx * ln:.0f},0", 3, SNOW) .replace("<path", f'<path opacity="{op * (1 - u):.2f}"')
    return b


# ------------------------------------------------------------------ الكوخ من الخارج
def storm_sky(t=0.0, fire=0.0):
    b = (f'<defs><linearGradient id="st" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{STORM1}"/>'
         f'<stop offset="1" stop-color="{STORM2}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#st)"/>')
    if fire > 0:
        b += f'<ellipse cx="960" cy="560" rx="900" ry="520" fill="{FIRE1}" opacity="{0.22 * fire:.2f}"/>'
    r = random.Random(4)
    for i in range(9):                                     # أشجار صنوبر بعيدة
        x = r.uniform(0, W); h = r.uniform(220, 380)
        b += shape(f"M{x - 70:.0f},{GROUND - 40} L{x:.0f},{GROUND - 40 - h:.0f} L{x + 70:.0f},{GROUND - 40}Z", "#3B2E62", 0)
        b += shape(f"M{x - 40:.0f},{GROUND - 40 - h * 0.55:.0f} L{x:.0f},{GROUND - 40 - h:.0f} L{x + 40:.0f},{GROUND - 40 - h * 0.55:.0f}Z", SNOW_D, 0)
    b += shape(f"M0,{GROUND - 30} Q480,{GROUND - 70} 960,{GROUND - 40} T1920,{GROUND - 30} V{H} H0Z", SNOW, 4)
    return b


def cabin_out(x, y, k=1.0, burn=0.0, collapse=0.0, t=0.0, door_open=0.0):
    """كوخ صغير: جدران ألواح، سقف ثلجي، مدخنة، باب ونافذة. burn 0→1 يحترق، collapse 0→1 ينهار."""
    sag = 60 * collapse
    char = burn
    wall = _mix(WALL, SOOT, 0.7 * char)
    b = shape(f"M-260,0 L-260,{-300 + sag * 0.5:.0f} L260,{-300 + sag:.0f} L260,0Z", wall, 4.4)
    for i in range(1, 6):
        yy = -i * 50
        b += line(f"M-256,{yy} L256,{yy + sag * i / 12:.0f}", 2, WALL_D)
    if collapse < 0.9:                                     # السقف
        b += shape(f"M-320,{-290 + sag * 0.5:.0f} L0,{-470 + sag * 2.2:.0f} L320,{-290 + sag:.0f}Z", _mix("#3A2A55", SOOT, char), 4.4)
        if burn < 0.5:
            b += shape(f"M-330,{-286 + sag * 0.5:.0f} L0,{-484 + sag * 2.2:.0f} L330,{-286 + sag:.0f} L300,{-300:.0f} L0,{-455:.0f} L-300,-300Z", SNOW, 3)
    b += shape(f"M120,{-420 + sag * 2:.0f} h50 v90 h-50Z", IRON, 3.6)  # المدخنة
    b += shape("M-60,0 v-170 h110 v170Z", "#1E1630" if door_open else WOOD_D, 3.6)    # الباب
    if not door_open:
        b += f'<circle cx="30" cy="-86" r="7" fill="{SCARF}" stroke="{INK}" stroke-width="2.4"/>'
    b += shape("M110,-220 h100 v90 h-100Z", FIRE2 if burn > 0 else "#2A2045", 3.6) + line("M160,-220 v90 M110,-175 h100", 3, INK)
    if burn > 0:
        for i, (fx, fy, s) in enumerate(((-180, -300, 1.4), (-40, -380, 1.8), (110, -330, 1.5), (220, -260, 1.2), (0, -170, 1.1))):
            if burn > i * 0.15:
                b += flame(fx, fy + sag, s * min(1, (burn - i * 0.15) * 3), t + i)
        b += smoke_column(40, -480 + sag * 2, t, 1.0 * burn)
    return place(b, x, y, k)


def _mix(a, b, u):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(x + (y - x) * max(0, min(1, u))):02X}" for x, y in zip(pa, pb))


# ------------------------------------------------------------------ داخل الكوخ
DOORX, WINX, STOVEX = 230, 1600, 960


def cabin_in(t=0.0, door=0.0, window=0.0, smoke=0.0, warm=0.0, burn=0.0, snowpile=1.0):
    """الغرفة: جدار ألواح بنفسجية، أرض خشبية، باب يسار، نافذة مكسورة يمين، فجوة في السقف."""
    b = f'<rect width="{W}" height="{H}" fill="{WALL}"/>'
    for i in range(14):                                    # ألواح الجدار
        x = i * 140 + 20
        b += line(f"M{x},0 V{GROUND}", 3, WALL_D)
        b += line(f"M{x + 60},{100 + (i * 37) % 300} q6,30 0,60", 1.4, WALL_L)
    b += f'<rect x="0" y="0" width="{W}" height="70" fill="{WALL_D}"/>' + line(f"M0,70 H{W}", 4, INK)
    # فجوة السقف: ثلج يتسرّب
    b += shape("M700,0 L760,70 L830,40 L880,70 L930,0Z", STORM1, 3.6)
    b += flakes(t, 14, seed=7, op=0.8, wind=20, area=(700, 0, 230, GROUND - 60))
    # النافذة المكسورة
    wx = WINX
    b += shape(f"M{wx - 130},240 h260 v230 h-260Z", STORM1, 5)
    b += flakes(t, 18, seed=9, op=0.9, wind=-200, area=(wx - 130, 240, 260, 230))
    if window > 0:                                         # النافذة مفتوحة: الريح تدخل
        b += shape(f"M{wx - 130},240 l{-90 * window:.0f},30 v170 l{90 * window:.0f},30Z", "#7E70A8", 3.6)
        b += wind_lines(wx - 200, 300, t, 5, 160, 0.8 * window, -1)
    else:
        b += line(f"M{wx},240 v230 M{wx - 130},355 h260", 6, WOOD_D)
        b += shape(f"M{wx + 40},250 l40,40 l-30,20 l40,50", "none", 2) if False else line(f"M{wx + 30},250 l34,46 l-24,22 l36,52", 2.4, SNOW_D)
    b += wind_lines(wx - 150, 290, t, 3, 90, 0.45, -1)
    # الأرض
    b += f'<rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="{FLOOR}"/>' + line(f"M0,{GROUND} H{W}", 5, INK)
    for i in range(8):
        b += line(f"M{i * 260 + 60},{GROUND + 20 + (i % 3) * 40} h140", 2, FLOOR_D)
    if snowpile > 0:                                       # كومة الثلج تحت النافذة
        b += shape(f"M{wx - 220},{GROUND + 4} Q{wx - 120},{GROUND - 90 * snowpile:.0f} {wx},{GROUND - 110 * snowpile:.0f} Q{wx + 120},{GROUND - 90 * snowpile:.0f} {wx + 220},{GROUND + 4}Z", SNOW, 4)
    # الباب
    b += shape(f"M{DOORX - 110},{GROUND} V420 H{DOORX + 110} V{GROUND}Z", "#1E1630", 5)
    if door < 1:
        dw = 220 * (1 - door)
        b += shape(f"M{DOORX - 110},{GROUND} V420 H{DOORX - 110 + dw:.0f} V{GROUND}Z", WOOD_D, 5)
        for j in range(3):
            b += line(f"M{DOORX - 110 + dw * (j + 1) / 4:.0f},430 V{GROUND - 10}", 2, "#6A4428")
        if door < 0.3:
            b += f'<circle cx="{DOORX - 110 + dw - 30:.0f}" cy="680" r="9" fill="{SCARF}" stroke="{INK}" stroke-width="2.6"/>'
    else:
        b += flakes(t, 16, seed=3, op=0.9, wind=300, area=(DOORX - 110, 420, 220, GROUND - 420))
    if warm > 0:                                           # ضوء النار الدافئ
        b += f'<ellipse cx="{STOVEX}" cy="{GROUND - 160}" rx="{520 + 30 * math.sin(t * 9):.0f}" ry="380" fill="{FIRE2}" opacity="{0.16 * warm:.3f}"/>'
    return b


def stove(x, y, k=1.0, door=0.0, fire=0.0, coal=0.0, t=0.0, ash=0.0, pipe=True):
    """مدفأة حديدية بطنها مستدير، بابها يُفتح يميناً، وأنبوب يصعد إلى السقف."""
    b = ""
    if pipe:
        b += shape(f"M-28,-300 V{-y + 70} H28 V-300Z", IRON, 4)
        b += line(f"M-28,-600 h56 M-28,-420 h56", 3, IRON_D)
    b += shape("M-150,-30 L-130,0 L-110,-30Z M110,-30 L130,0 L150,-30Z", IRON_D, 3.4)   # أرجل
    b += shape(blob(0, -170, 160, 150, seed=3, amp=0.02, n=14), IRON, 4.6)
    b += shape("M-170,-300 h340 v-26 h-340Z", IRON_D, 4)
    b += line("M-120,-250 q-20,80 0,170", 3, IRON_L)
    # فتحة الباب
    b += shape("M-80,-220 h160 v110 h-160Z", "#140F1C", 4)
    if coal > 0:                                           # فحم يلمع «جائعاً»
        for i, (cx, cy) in enumerate(((-40, -122), (0, -126), (40, -120), (-20, -134), (22, -136))):
            g = 0.5 + 0.5 * math.sin(t * 5 + i)
            b += f'<circle cx="{cx}" cy="{cy}" r="12" fill="{EMBER}" opacity="{coal * (0.5 + 0.5 * g):.2f}" stroke="{INK}" stroke-width="2"/>'
    if ash > 0:
        b += shape("M-76,-112 Q-40,-140 0,-128 Q40,-142 76,-112Z", ASH, 2.4)
    if fire > 0:
        b += flame(0, -112, 0.55 * fire, t, clip=True)
    if door < 1:                                           # الباب الحديدي (يدور على مفصله الأيمن)
        dw = 160 * (1 - door)
        b += shape(f"M{80 - dw:.0f},-220 h{dw:.0f} v110 h{-dw:.0f}Z", IRON_D, 4)
        if door < 0.5:
            b += line(f"M{80 - dw + 20:.0f},-190 v50", 6, IRON_L)
    else:
        b += shape("M80,-220 l50,-14 v110 l-50,14Z", IRON_D, 4)
    return place(b, x, y, k)


def flame(x, y, s=1.0, t=0.0, clip=False):
    """لهب كرتوني من ثلاث طبقات يرتعش."""
    if s <= 0:
        return ""
    f = math.sin(t * 13) * 0.08 + math.sin(t * 21) * 0.05
    out = ""
    for col, sc_ in ((FIRE1, 1.0), (FIRE2, 0.7), (FIRE3, 0.4)):
        h = 160 * sc_ * (1 + f)
        w = 70 * sc_
        d = (f"M{-w:.0f},0 C{-w:.0f},{-h * 0.4:.0f} {-w * 0.3:.0f},{-h * 0.5:.0f} {-w * 0.2 + 14 * math.sin(t * 9):.0f},{-h:.0f} "
             f"C{w * 0.1:.0f},{-h * 0.6:.0f} {w * 0.6:.0f},{-h * 0.7:.0f} {w * 0.5 + 10 * math.sin(t * 11):.0f},{-h * 0.8:.0f} "
             f"C{w:.0f},{-h * 0.4:.0f} {w:.0f},{-h * 0.1:.0f} {w * 0.8:.0f},0Z")
        out += shape(d, col, 3.4 if col == FIRE1 else 0)
    return place(out, x, y, s)


def smoke_column(x, y, t, k=1.0, n=6, drift=60):
    b = ""
    for i in range(n):
        u = (t * 0.35 + i / n) % 1.0
        r = (30 + 70 * u) * k
        b += shape(blob(x + drift * u + 14 * math.sin(t + i), y - 420 * u * k, r, r * 0.8, seed=i, amp=0.1), SMOKE, 0).replace(
            "<path", f'<path opacity="{0.75 * (1 - u):.2f}"')
    return b


def smoke_room(t, k=1.0, y0=70):
    """دخان يملأ أعلى الغرفة."""
    if k <= 0:
        return ""
    b = ""
    for i in range(10):
        x = (i * 230 + 40 * math.sin(t * 0.7 + i)) % (W + 200) - 100
        b += shape(blob(x, y0 + 40 + 20 * math.sin(t + i), 170, 70 + 140 * k, seed=i + 3, amp=0.12), SMOKE, 0).replace(
            "<path", f'<path opacity="{0.55 * k:.2f}"')
    return b


def steam(x, y, t, k=1.0):
    b = ""
    for i in range(8):
        u = (t * 0.9 + i / 8) % 1.0
        r = (40 + 90 * u) * k
        b += shape(blob(x + (i - 4) * 30 + 30 * math.sin(t * 2 + i), y - 300 * u, r, r * 0.8, seed=i, amp=0.1), "#F4F2FA", 0).replace(
            "<path", f'<path opacity="{0.85 * (1 - u):.2f}"')
    return b


def ash_cloud(x, y, t, k=1.0):
    b = ""
    for i in range(9):
        a = i / 9 * 2 * math.pi
        r = 220 * k
        b += shape(blob(x + r * 0.7 * math.cos(a), y + r * 0.4 * math.sin(a), 90 * k, 70 * k, seed=i, amp=0.15), ASH, 0).replace(
            "<path", f'<path opacity="{0.8:.2f}"')
    return b


def chair(x, y, k=1.0, broken=0.0):
    """كرسي خشبي وحيد؛ broken 0→1 ينهار إلى ألواح."""
    if broken <= 0:
        b = shape("M-70,-170 h140 v24 h-140Z", WOOD, 3.6)                 # المقعد
        b += shape("M-66,-146 h18 v146 h-18Z M48,-146 h18 v146 h-18Z", WOOD_D, 3.4)
        b += shape("M-66,-170 h18 v-190 h-18Z M48,-170 h18 v-190 h-18Z", WOOD_D, 3.4)
        b += shape("M-66,-360 h132 v40 h-132Z M-66,-280 h132 v22 h-132Z", WOOD, 3.4)
        return place(b, x, y, k)
    b = ""
    for i, (px, py, ang, L) in enumerate(((-120, -10, 8, 150), (-10, -14, -6, 146), (110, -8, 82, 140), (60, -30, -20, 190), (-80, -40, 30, 132))):
        u = broken
        b += f'<g transform="translate({px * u:.0f},{py * u:.0f}) rotate({ang * u:.0f})">{shape(f"M{-L / 2:.0f},-10 h{L} v20 h{-L}Z", WOOD if i % 2 else WOOD_D, 3.4)}</g>'
    return place(b, x, y, k)


def plank(x, y, ang=0.0, L=150, k=1.0):
    return place(shape(f"M{-L / 2:.0f},-10 h{L} v20 h{-L}Z", WOOD, 3.4) + line(f"M{-L / 2 + 14:.0f},-2 h{L - 40:.0f}", 1.4, WOOD_D), x, y, k, rot=ang)


def ember(x, y, glow=1.0, t=0.0, r=14):
    b = ""
    if glow > 0:
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 3.4:.0f}" fill="{FIRE2}" opacity="{0.25 * glow:.2f}"/>'
    col = _mix("#55505E", EMBER, glow * (0.8 + 0.2 * math.sin(t * 7)))
    b += shape(blob(x, y, r, r * 0.8, seed=5, amp=0.12, n=8), col, 2.6)
    return b


def soot(x, y, k=1.0, seed=1):
    """بقع سخام فوق الشخصية."""
    r = random.Random(seed)
    b = ""
    for i in range(6):
        b += f'<ellipse cx="{x + r.uniform(-50, 50) * k:.0f}" cy="{y + r.uniform(-60, 60) * k:.0f}" rx="{r.uniform(10, 22) * k:.0f}" ry="{r.uniform(6, 14) * k:.0f}" fill="{SOOT}" opacity="0.55"/>'
    return b
