"""عناصر حلقة «آخر قطعة خشب» — عالم خيالي أسود: غابة أشجارها ملتوية كالأصابع تحمل فوانيس زرقاء باهتة،
رماد أسود يتساقط بدل الثلج، قمر أخضر خلف غيوم بنفسجية، كوخ ملتوٍ مائل من ألواح وجذوع مجوّفة،
مدفأة حجرية فمها واسع بأسنان غير منتظمة ودخانها يلتفّ كأذرع رفيعة. النار كرتونية بلا إصابات."""
import math, random, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/duo")
from chars import *
import importlib.util as _iu
_sp = _iu.spec_from_file_location("dhikra_el", "/home/user/mirai-sanad-series/art/weird-cartoon/dhikra/elements.py")
_dk = _iu.module_from_spec(_sp); _sp.loader.exec_module(_dk)
place = _dk.place

W, H = 1920, 1080
GROUND = 900
# بنفسجي وأسود وأزرق بارد، والبرتقالي المحمرّ للنار فقط
VOID, SKY1, SKY2 = "#0F0A1A", "#1C1230", "#3A2462"
CLOUD, CLOUD_D = "#3B2765", "#2A1B4A"
MOON, MOON_D = "#9BE36A", "#6FB548"
LANT, LANT_D = "#9CCBFF", "#5E8FD0"
TREE, TREE_D = "#1E1530", "#120C1E"
FROST, FROST_D, FROST_S = "#B8C2E8", "#8E98C8", "#6E78A8"        # صقيع أزرق بارد على الأرض
ASHF = "#0B0812"                                                  # رقاقات الرماد السوداء
WALL, WALL_D, WALL_L = "#4A3570", "#33244F", "#5E4688"
FLOOR, FLOOR_D = "#3A2A3E", "#261B2A"
STONE, STONE_D, STONE_L = "#5A5470", "#3C3650", "#77708E"
IRON_D = "#25232F"
WOOD, WOOD_D, WOOD_L = "#8E6A55", "#62463A", "#A9836C"
FIRE1, FIRE2, FIRE3 = "#FF5A2A", "#FFA43B", "#FFE89A"
ASH, SMOKE, SOOT = "#8A8398", "#6E6684", "#1A141F"
EMBER = "#FF4A1F"


def _mix(a, b, u):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(x + (y - x) * max(0, min(1, u))):02X}" for x, y in zip(pa, pb))


def _op(svg, o):
    return svg.replace("<path", f'<path opacity="{max(0, min(1, o)):.2f}"', 1)


# ------------------------------------------------------------------ رماد وريح
def ash_fall(t, n=110, seed=1, op=0.95, wind=90, area=(0, 0, W, H), col=ASHF):
    """رقاقات رماد سوداء تهبط متمايلة (حدّ فاتح رفيع ليظهر على الخلفية الداكنة)."""
    r = random.Random(seed)
    x0a, y0a, wa, ha = area
    b = ""
    for i in range(n):
        x0, sp, sz = r.uniform(0, wa), r.uniform(50, 110), r.choice((4, 6, 8))
        y = y0a + (r.uniform(0, ha) + t * sp) % ha
        x = x0a + (x0 + t * wind + 22 * math.sin(t * 1.6 + i)) % wa
        a = (t * 90 + i * 37) % 360
        b += (f'<rect x="{x - sz / 2:.0f}" y="{y - sz / 3:.0f}" width="{sz}" height="{sz * 0.6:.1f}" rx="1.5" fill="{col}" '
              f'stroke="#4E3E70" stroke-width="1" opacity="{op * r.uniform(.6, 1):.2f}" transform="rotate({a:.0f} {x:.0f} {y:.0f})"/>')
    return b


def frost_flake(x, y, s=1.0):
    """ندفة صقيع زرقاء واحدة (التي تطفئ الجمرة في النهاية)."""
    b = ""
    for a in (0, 60, 120):
        b += line(f"M{-14 * math.cos(math.radians(a)):.1f},{-14 * math.sin(math.radians(a)):.1f} L{14 * math.cos(math.radians(a)):.1f},{14 * math.sin(math.radians(a)):.1f}", 3, LANT)
    return place(b, x, y, s)


def wind_lines(x, y, t, n=4, ln=120, op=0.6, dirx=1):
    b = ""
    for i in range(n):
        u = (t * 1.6 + i / n) % 1.0
        xx = x + dirx * u * 260
        yy = y + i * 26 + 8 * math.sin(t * 5 + i)
        b += _op(line(f"M{xx:.0f},{yy:.0f} q{dirx * ln / 2:.0f},-14 {dirx * ln:.0f},0", 3, FROST_D), op * (1 - u))
    return b


# ------------------------------------------------------------------ الغابة السوداء
def finger_tree(x, y, h, s=1.0, t=0.0, sway=1.0, seed=0, lanterns=True, sil=0.0):
    """شجرة جذعها ملتوٍ وأغصانها خمسة أصابع معقوفة، تتدلّى منها فوانيس زرقاء باهتة."""
    r = random.Random(seed)
    sw = 14 * sway * math.sin(t * 0.7 + seed)
    col = _mix(TREE, "#000000", sil)
    b = shape(f"M-30,0 C-40,{-h * 0.3:.0f} 20,{-h * 0.5:.0f} -6,{-h * 0.75:.0f} C-20,{-h * 0.9:.0f} {sw:.0f},{-h:.0f} {8 + sw:.0f},{-h:.0f} "
              f"C{30 + sw:.0f},{-h * 0.9:.0f} 24,{-h * 0.6:.0f} 34,{-h * 0.4:.0f} C44,{-h * 0.2:.0f} 34,-10 30,0Z", col, 4)
    tips = []
    bx, by = sw + 4, -h * 0.94
    b += shape(blob(bx, by + 10, 40, 30, seed=seed, amp=0.08), col, 4)          # راحة الكفّ
    for i in range(5):                                     # أربعة أصابع وإبهام، كل إصبع بمفصلين ينحني للداخل
        a = math.radians(-150 + i * 30 + r.uniform(-6, 6)) if i < 4 else math.radians(-20)
        L1, L2 = h * r.uniform(0.16, 0.22), h * r.uniform(0.12, 0.16)
        x0, y0 = bx + 30 * math.cos(a), by + 20 * math.sin(a)
        k1 = (x0 + L1 * math.cos(a) + sw * 0.3, y0 + L1 * math.sin(a))
        inward = 0.9 if (bx - k1[0]) > 0 else -0.9
        a2 = a + inward * (0.7 + 0.15 * math.sin(t * 0.8 + i + seed))
        k2 = (k1[0] + L2 * math.cos(a2), k1[1] + L2 * math.sin(a2))
        a3 = a2 + inward * 0.8
        tip = (k2[0] + 26 * math.cos(a3), k2[1] + 26 * math.sin(a3))
        d = f"M{x0:.0f},{y0:.0f} L{k1[0]:.0f},{k1[1]:.0f} L{k2[0]:.0f},{k2[1]:.0f} L{tip[0]:.0f},{tip[1]:.0f}"
        b += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{24 - 2 * (i == 4)}" stroke-linecap="round" stroke-linejoin="round"/>'
        b += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{17 - 2 * (i == 4)}" stroke-linecap="round" stroke-linejoin="round"/>'
        b += f'<circle cx="{k1[0]:.0f}" cy="{k1[1]:.0f}" r="11" fill="{col}" stroke="{INK}" stroke-width="2.6"/>'   # مفصل
        tips.append((k1[0], k1[1] + 8))
    if lanterns and sil < 0.8:
        for j, (ex, ey) in enumerate(tips[0:4:2]):
            k = 0.5 + 0.5 * math.sin(t * 2 + j + seed)
            sw2 = 6 * math.sin(t * 1.3 + j)
            lx, ly = ex + sw2, ey + 60
            b += line(f"M{ex:.0f},{ey:.0f} L{lx:.0f},{ly - 22:.0f}", 2, INK)
            b += f'<circle cx="{lx:.0f}" cy="{ly:.0f}" r="{46 + 6 * k:.0f}" fill="{LANT}" opacity="{(0.12 + 0.06 * k) * (1 - sil):.2f}"/>'
            b += shape(blob(lx, ly, 15, 20, seed=j, amp=0.05), _mix(LANT, LANT_D, 0.3 * k), 3)
    return place(b, x, y, s)


def dark_world(t=0.0, fire=0.0, ground=True, horizon=GROUND - 40):
    """سماء سوداء بنفسجية، قمر أخضر خلف غيوم، أشجار الأصابع بفوانيسها؛ مع النار تصير ظلالاً وضوءاً برتقالياً."""
    b = (f'<defs><linearGradient id="dw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VOID}"/>'
         f'<stop offset="1" stop-color="{_mix(SKY2, "#7A2E20", fire)}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#dw)"/>')
    # القمر الأخضر وغيوم بنفسجية تمرّ أمامه
    b += f'<circle cx="1480" cy="230" r="150" fill="{MOON}" opacity="0.18"/>'
    b += shape(blob(1480, 230, 105, 105, seed=2, amp=0.02, n=14), MOON, 4) + shape(blob(1450, 200, 22, 18, seed=5), MOON_D, 0) + shape(blob(1520, 260, 14, 12, seed=6), MOON_D, 0)
    for i, (cx, cy, rx) in enumerate(((1300, 260, 260), (1700, 200, 220), (500, 150, 300), (900, 320, 240))):
        x = cx + 60 * math.sin(t * 0.12 + i)
        b += shape(blob(x, cy, rx, 60, seed=10 + i, amp=0.12), CLOUD if i % 2 else CLOUD_D, 0)
    if fire > 0:
        b += f'<ellipse cx="960" cy="640" rx="1000" ry="560" fill="{FIRE1}" opacity="{0.25 * fire:.2f}"/>'
    r = random.Random(4)
    for i in range(7):                                     # صفّ خلفي
        x = 80 + i * 300 + r.uniform(-60, 60)
        b += finger_tree(x, horizon + 10, r.uniform(380, 520), 0.7, t, 0.8, seed=i, sil=max(0.5, fire), lanterns=fire < 0.5)
    for i, x in enumerate((60, 1880)):                     # أشجار أمامية على الطرفين
        b += finger_tree(x, horizon + 40, 640, 1.0, t, 1.0, seed=20 + i, sil=fire)
    if ground:
        b += shape(f"M0,{horizon + 10} Q480,{horizon - 30} 960,{horizon} T1920,{horizon + 10} V{H} H0Z", _mix(FROST, "#5A3A40", 0.6 * fire), 4)
        b += line(f"M200,{horizon + 60} q60,-10 120,0 M900,{horizon + 90} q80,-10 160,0 M1500,{horizon + 50} q60,-10 120,0", 2, FROST_S)
    return b


# ------------------------------------------------------------------ الكوخ الملتوي من الخارج
def cabin_out(x, y, k=1.0, burn=0.0, collapse=0.0, t=0.0, door_open=0.0, ruin=0.0):
    """كوخ من ألواح ملتوية وجذوع مجوّفة، مائل كأنه سيسقط. burn: يحترق، collapse: ينهار، ruin: أطلال سوداء."""
    lean = -6 - 10 * collapse
    wall = _mix(WALL, SOOT, 0.8 * burn)
    b = ""
    if ruin < 1:
        sag = 70 * collapse
        b += shape(f"M-250,0 C-262,-120 -238,-200 -246,{-300 + sag:.0f} L250,{-286 + sag * 1.4:.0f} C258,-180 240,-90 252,0Z", wall, 4.4)
        for i in range(1, 6):                              # ألواح ملتوية
            yy = -i * 52
            b += line(f"M-244,{yy} C-120,{yy - 10} 0,{yy + 12} 120,{yy - 6} S240,{yy + 4} 246,{yy + sag * i / 10:.0f}", 2.4, WALL_D)
        for sx in (-250, 250):                             # جذوع مجوّفة في الأركان
            b += shape(f"M{sx - 22},0 C{sx - 30},-120 {sx - 16},-220 {sx - 22},{-300 + sag:.0f} L{sx + 22},{-300 + sag:.0f} C{sx + 26},-200 {sx + 18},-100 {sx + 22},0Z", _mix(WOOD_D, SOOT, burn), 3.6)
            b += shape(blob(sx, -300 + sag, 22, 12, seed=3), "#0E0A14", 3)
        if collapse < 0.9:                                 # سقف مائل مكسور
            b += shape(f"M-310,{-286 + sag:.0f} L-40,{-470 + sag * 2:.0f} L30,{-440 + sag * 2:.0f} L320,{-270 + sag * 1.4:.0f}Z", _mix(CLOUD_D, SOOT, burn), 4.4)
            b += line(f"M-200,{-350 + sag:.0f} l80,-40 M100,{-380 + sag * 2:.0f} l90,40", 2.4, WALL)
        b += shape(f"M130,{-430 + sag * 2:.0f} C120,-470 160,-500 150,-540 l40,0 c6,40 -24,60 -14,{110 + sag * 2:.0f}Z", STONE, 3.6)   # مدخنة حجرية ملتوية
        b += shape("M-70,0 C-74,-80 -64,-140 -70,-176 L44,-168 C40,-110 48,-60 44,0Z", "#120C1E" if door_open else WOOD_D, 3.6)
        if not door_open:
            b += f'<circle cx="24" cy="-86" r="7" fill="{SCARF}" stroke="{INK}" stroke-width="2.4"/>'
        b += shape("M100,-230 l100,-8 l6,92 l-104,6Z", FIRE2 if burn > 0 else LANT, 3.6) + line("M152,-234 v92 M100,-186 h104", 3, INK)
    else:                                                  # أطلال سوداء: أعمدة متفحّمة بحوافّ جمرية خافتة
        b += shape("M-300,0 Q-150,-60 0,-30 Q160,-70 300,0Z", "#2A2030", 3.6)
        for px, h_, a in ((-230, 230, -10), (-120, 120, 16), (10, 190, -4), (140, 100, 24), (240, 210, 8)):
            post = shape(f"M-20,0 L-14,{-h_} L2,{-h_ - 18} L16,{-h_ + 8} L20,0Z", SOOT, 3.6) + line(f"M-8,-10 L-6,{-h_ + 20}", 2, "#7A3A2A")
            b += place(post, px, -20, 1.0, rot=a)
        b += line("M-240,-150 L120,-80", 18 + 6, INK) + line("M-240,-150 L120,-80", 18, SOOT)    # عارضة ساقطة
    if burn > 0 and ruin < 1:
        for i, (fx, fy, s) in enumerate(((-180, -300, 1.4), (-40, -400, 1.8), (110, -340, 1.5), (220, -270, 1.2), (0, -170, 1.1))):
            if burn > i * 0.15:
                b += flame(fx, fy + 70 * collapse, s * min(1, (burn - i * 0.15) * 3), t + i)
        b += smoke_arms(40, -520, t, 1.3 * burn)
    if ruin > 0:
        b += smoke_arms(0, -60, t, 0.7 * ruin, n=3)
    return place(f'<g transform="rotate({lean:.1f})">{b}</g>', x, y, k)


# ------------------------------------------------------------------ داخل الكوخ
DOORX, WINX, STOVEX = 230, 1600, 960


def cabin_in(t=0.0, door=0.0, window=0.0, warm=0.0, frostpile=1.0, fire_world=0.0):
    """الغرفة: ألواح ملتوية بنفسجية، سقف مائل بفجوة يهبط منها الرماد، نافذة تطلّ على أشجار الأصابع تتمايل."""
    b = f'<rect width="{W}" height="{H}" fill="{WALL}"/>'
    for i in range(15):                                    # ألواح ملتوية
        x = i * 132 + 10
        b += line(f"M{x},0 C{x + 18},200 {x - 14},500 {x + 10},{GROUND}", 3, WALL_D)
        b += line(f"M{x + 60},{120 + (i * 37) % 300} q8,30 -2,60", 1.6, WALL_L)
    b += shape(f"M0,0 H{W} V60 L0,110Z", WALL_D, 4)        # سقف مائل
    b += shape("M700,0 L760,84 L830,58 L890,80 L930,0Z", VOID, 3.6)     # الفجوة
    b += ash_fall(t, 12, seed=7, op=0.95, wind=10, area=(700, 0, 230, GROUND - 60))
    # النافذة: أشجار الأصابع تتحرّك ببطء في الخارج
    wx = WINX
    win = f'<rect x="{wx - 130}" y="240" width="260" height="230" fill="{_mix(SKY2, "#7A2E20", fire_world)}"/>'
    win += finger_tree(wx - 60, 520, 300, 0.8, t, 2.2, seed=31, sil=fire_world)
    win += finger_tree(wx + 90, 540, 260, 0.7, t, 2.6, seed=33, sil=fire_world)
    win += ash_fall(t, 10, seed=9, op=1, wind=60, area=(wx - 130, 240, 260, 230))
    b += f'<defs><clipPath id="wcl"><rect x="{wx - 130}" y="240" width="260" height="230"/></clipPath></defs><g clip-path="url(#wcl)">{win}</g>'
    b += shape(f"M{wx - 130},240 h260 v230 h-260Z", "none", 6)
    if window > 0:
        b += shape(f"M{wx - 130},240 l{-90 * window:.0f},30 v170 l{90 * window:.0f},30Z", WALL_L, 3.6)
        b += wind_lines(wx - 200, 300, t, 5, 160, 0.8 * window, -1)
        b += ash_fall(t, 26, seed=12, op=1, wind=-420, area=(wx - 900, 240, 900, 600))
    else:
        b += line(f"M{wx + 4},240 C{wx - 6},320 {wx + 10},400 {wx},470 M{wx - 130},355 C{wx - 40},346 {wx + 40},366 {wx + 130},352", 6, WOOD_D)
    b += wind_lines(wx - 150, 290, t, 3, 90, 0.45, -1)
    # الأرض
    b += f'<rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="{FLOOR}"/>' + line(f"M0,{GROUND} H{W}", 5, INK)
    for i in range(8):
        b += line(f"M{i * 260 + 60},{GROUND + 20 + (i % 3) * 40} q70,-8 140,0", 2, FLOOR_D)
    if frostpile > 0:                                      # كومة صقيع زرقاء تحت النافذة
        f = frostpile
        b += shape(f"M{wx - 220},{GROUND + 4} Q{wx - 120},{GROUND - 90 * f:.0f} {wx},{GROUND - 110 * f:.0f} Q{wx + 120},{GROUND - 90 * f:.0f} {wx + 220},{GROUND + 4}Z", FROST, 4)
        b += line(f"M{wx - 120},{GROUND - 50 * f:.0f} q40,-16 80,-6", 2, FROST_D)
    # الباب الملتوي
    b += shape(f"M{DOORX - 110},{GROUND} C{DOORX - 118},700 {DOORX - 100},520 {DOORX - 110},420 L{DOORX + 110},430 C{DOORX + 104},600 {DOORX + 116},760 {DOORX + 110},{GROUND}Z", VOID, 5)
    if door < 1:                                           # الباب مفصّله يمين؛ يُغلق من اليمين إلى اليسار
        dw = 220 * (1 - door)
        ex = DOORX + 110 - dw
        b += shape(f"M{ex:.0f},{GROUND} L{ex:.0f},428 L{DOORX + 110},430 C{DOORX + 104},600 {DOORX + 116},760 {DOORX + 110},{GROUND}Z", WOOD_D, 5)
        for j in range(3):
            xx = ex + dw * (j + 1) / 4
            b += line(f"M{xx:.0f},436 C{xx + 8:.0f},560 {xx - 8:.0f},740 {xx:.0f},{GROUND - 10}", 2, "#4A3228")
        if door < 0.3:
            b += f'<circle cx="{ex + 30:.0f}" cy="680" r="9" fill="{SCARF}" stroke="{INK}" stroke-width="2.6"/>'
    else:
        b += ash_fall(t, 16, seed=3, op=1, wind=300, area=(DOORX - 110, 420, 220, GROUND - 420))
    if warm > 0:                                           # ضوء النار
        b += f'<ellipse cx="{STOVEX}" cy="{GROUND - 160}" rx="{520 + 30 * math.sin(t * 9):.0f}" ry="380" fill="{FIRE2}" opacity="{0.15 * warm:.3f}"/>'
    return b


def stove(x, y, k=1.0, door=0.0, fire=0.0, coal=0.0, t=0.0, ash=0.0, smoke=0.0, pipe=True):
    """مدفأة حجرية غريبة: حجارة مكدّسة، فم واسع بأسنان حجرية غير منتظمة (بلا وجه)، وشبكة حديدية تُفتح."""
    b = ""
    if pipe:                                               # مدخنة حجرية ملتوية إلى السقف
        b += shape(f"M-40,-330 C-60,-480 -20,-600 -44,{-y + 40} L44,{-y + 40} C24,-620 62,-470 40,-330Z", STONE, 4)
        b += line("M-38,-420 q40,8 78,-4 M-44,-560 q44,10 86,-2", 2.4, STONE_D)
    # جسم من حجارة مكدّسة
    r = random.Random(7)
    b += shape("M-200,0 C-214,-120 -200,-260 -170,-330 L170,-330 C204,-250 214,-120 200,0Z", STONE, 4.6)
    for row in range(4):
        for j in range(4):
            cx = -150 + j * 100 + (40 if row % 2 else 0) + r.uniform(-10, 10)
            cy = -40 - row * 78
            if abs(cx) < 200:
                b += shape(blob(cx, cy, 44, 30, seed=row * 7 + j, amp=0.12), STONE_L if (row + j) % 3 == 0 else STONE, 2.4)
    b += shape("M-220,-330 C-150,-360 150,-352 224,-330 L210,-300 L-206,-304Z", STONE_D, 4)
    # الفم الواسع بأسنان غير منتظمة
    b += shape("M-130,-60 C-150,-150 -110,-240 0,-246 C110,-240 150,-150 130,-60Z", "#0B0712", 4.2)
    teeth_top = [(-110, -210, 26, 34), (-62, -236, 20, 46), (-18, -244, 30, 30), (32, -240, 18, 52), (78, -222, 28, 36)]
    for (tx, ty, w_, h_) in teeth_top:
        b += shape(f"M{tx - w_ / 2},{ty} L{tx + w_ / 2},{ty + 4} L{tx + 4},{ty + h_}Z", "#D8D2E4", 2.6)
    for (tx, w_, h_) in ((-96, 24, 30), (-40, 30, 44), (20, 22, 26), (74, 30, 40)):
        b += shape(f"M{tx - w_ / 2},-62 L{tx + w_ / 2},-64 L{tx + 2},{-62 - h_}Z", "#D8D2E4", 2.6)
    if coal > 0:                                           # فحم يلمع «جائعاً»
        for i, (cx, cy) in enumerate(((-50, -92), (-6, -96), (40, -90), (-26, -108), (18, -110))):
            g = 0.5 + 0.5 * math.sin(t * 5 + i)
            b += f'<circle cx="{cx}" cy="{cy}" r="13" fill="{EMBER}" opacity="{coal * (0.45 + 0.55 * g):.2f}" stroke="{INK}" stroke-width="2"/>'
    if ash > 0:
        b += shape("M-110,-66 Q-60,-104 0,-90 Q60,-106 110,-66Z", ASH, 2.4)
    if fire > 0:
        b += flame(0, -70, 0.85 * fire, t)
    if door < 1:                                           # شبكة حديدية أمام الفم
        dw = 1 - door
        for j in range(6):
            xx = -110 + j * 44
            b += line(f"M{xx * dw:.0f},-70 V{-200 - 30 * math.cos(xx / 140):.0f}", 6, IRON_D)
        b += line(f"M{-120 * dw:.0f},-150 H{120 * dw:.0f}", 6, IRON_D)
    if smoke > 0:
        b += smoke_arms(0, -250, t, smoke, n=3)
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


def smoke_arms(x, y, t, k=1.0, n=4):
    """دخان يلتفّ كأذرع رفيعة تنتهي بأصابع صغيرة."""
    if k <= 0:
        return ""
    b = ""
    for i in range(n):
        ph = t * 1.1 + i * 1.7
        L = (220 + 60 * i) * k
        a0 = -90 + (i - (n - 1) / 2) * 26
        pts = []
        for s in range(7):
            u = s / 6
            ang = math.radians(a0 + 40 * math.sin(ph + u * 3.2) * u)
            pts.append((x + 30 * math.sin(ph + u * 4) * u + L * u * math.cos(ang) * 0.5, y + L * u * math.sin(ang)))
        d = f"M{pts[0][0]:.0f},{pts[0][1]:.0f} " + " ".join(f"L{px:.0f},{py:.0f}" for px, py in pts[1:])
        b += _op(line(d, 16 * k, SMOKE), 0.8) + _op(line(d, 6 * k, "#9C94B2"), 0.6)
        ex, ey = pts[-1]
        for f_ in (-30, 0, 30):                            # أصابع الدخان
            a = math.radians(a0 + f_ + 20 * math.sin(ph))
            b += _op(line(f"M{ex:.0f},{ey:.0f} q{10 * math.cos(a):.0f},{14 * math.sin(a):.0f} {26 * math.cos(a):.0f},{26 * math.sin(a):.0f}", 6 * k, SMOKE), 0.8)
    return b


def smoke_room(t, k=1.0, y0=70):
    if k <= 0:
        return ""
    b = ""
    for i in range(10):
        x = (i * 230 + 40 * math.sin(t * 0.7 + i)) % (W + 200) - 100
        b += _op(shape(blob(x, y0 + 40 + 20 * math.sin(t + i), 170, 70 + 140 * k, seed=i + 3, amp=0.2), SMOKE, 0), 0.5 * k)
    return b


def steam(x, y, t, k=1.0):
    b = ""
    for i in range(8):
        u = (t * 0.9 + i / 8) % 1.0
        r = (40 + 90 * u) * k
        b += _op(shape(blob(x + (i - 4) * 30 + 30 * math.sin(t * 2 + i), y - 300 * u, r, r * 0.8, seed=i, amp=0.1), "#E6E8F6", 0), 0.85 * (1 - u))
    return b


def ash_cloud(x, y, t, k=1.0):
    b = ""
    for i in range(9):
        a = i / 9 * 2 * math.pi
        r = 220 * k
        b += _op(shape(blob(x + r * 0.7 * math.cos(a), y + r * 0.4 * math.sin(a), 90 * k, 70 * k, seed=i, amp=0.15), ASH, 0), 0.8)
    return b


def chair(x, y, k=1.0, broken=0.0):
    """كرسي خشبي ملتوٍ وحيد؛ broken 0→1 ينهار إلى ألواح."""
    if broken <= 0:
        b = shape("M-70,-170 C-20,-176 30,-164 70,-170 v24 C30,-140 -20,-152 -70,-146Z", WOOD, 3.6)
        b += shape("M-66,-146 h18 C-44,-90 -56,-40 -48,0 h-18 C-74,-50 -62,-100 -66,-146Z M48,-146 h18 C70,-90 60,-40 66,0 h-18 C40,-50 52,-100 48,-146Z", WOOD_D, 3.4)
        b += shape("M-66,-170 h18 C-40,-250 -58,-310 -48,-360 h-18 C-76,-300 -60,-240 -66,-170Z M48,-170 h18 C74,-260 56,-320 66,-370 h-18 C40,-310 58,-250 48,-170Z", WOOD_D, 3.4)
        b += shape("M-66,-360 C-20,-372 30,-356 66,-370 v40 C30,-318 -20,-334 -66,-320Z", WOOD, 3.4)
        return place(b, x, y, k)
    b = ""
    for i, (px, py, ang, L) in enumerate(((-120, -10, 8, 150), (-10, -14, -6, 146), (110, -8, 82, 140), (60, -30, -20, 190), (-80, -40, 30, 132))):
        u = broken
        b += f'<g transform="translate({px * u:.0f},{py * u:.0f}) rotate({ang * u:.0f})">{shape(f"M{-L / 2:.0f},-10 h{L} v20 h{-L}Z", WOOD if i % 2 else WOOD_D, 3.4)}</g>'
    return place(b, x, y, k)


def plank(x, y, ang=0.0, L=150, k=1.0):
    return place(shape(f"M{-L / 2:.0f},-10 C{-L / 4:.0f},-16 {L / 4:.0f},-4 {L / 2:.0f},-10 v20 C{L / 4:.0f},6 {-L / 4:.0f},16 {-L / 2:.0f},10Z", WOOD, 3.4)
                 + line(f"M{-L / 2 + 14:.0f},-2 h{L - 40:.0f}", 1.4, WOOD_D), x, y, k, rot=ang)


def ember(x, y, glow=1.0, t=0.0, r=14):
    b = ""
    if glow > 0:
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 3.4:.0f}" fill="{FIRE2}" opacity="{0.25 * glow:.2f}"/>'
    col = _mix("#3E3946", EMBER, glow * (0.8 + 0.2 * math.sin(t * 7)))
    b += shape(blob(x, y, r, r * 0.8, seed=5, amp=0.12, n=8), col, 2.6)
    return b


def soot(x, y, k=1.0, seed=1):
    r = random.Random(seed)
    b = ""
    for i in range(6):
        b += f'<ellipse cx="{x + r.uniform(-50, 50) * k:.0f}" cy="{y + r.uniform(-60, 60) * k:.0f}" rx="{r.uniform(10, 22) * k:.0f}" ry="{r.uniform(6, 14) * k:.0f}" fill="{SOOT}" opacity="0.55"/>'
    return b


def sharp_stone(x, y, rot=0.0, k=1.0):
    """حجر صوّان للشرر."""
    b = shape("M-44,16 L-30,-30 L-4,-50 L18,-40 L52,-12 L34,18Z", STONE, 3.6)
    b += shape("M-30,-30 L-4,-50 L18,-40 L-6,-30Z", STONE_L, 0)
    b += line("M18,-40 L52,-12", 4, "#E6E2F0")
    return place(b, x, y, k, rot=rot)


def basket(x, y, rot=0.0, k=1.0):
    """سلة حطب منسوجة (مركزها عند المقبض العلوي)."""
    b = shape("M-56,0 C-60,40 -44,84 -36,90 L36,90 C44,84 60,40 56,0Z", "#7A5A3E", 3.6)
    for i in range(1, 4):
        b += line(f"M{-56 + 4 * i},{22 * i} C-20,{22 * i + 8} 20,{22 * i - 6} {56 - 4 * i},{22 * i}", 2.2, "#4E3826")
    for j in range(-2, 3):
        b += line(f"M{j * 20},4 L{j * 14},86", 1.6, "#4E3826")
    b += shape("M-62,-6 C-30,-14 30,-14 62,-6 L60,8 C30,2 -30,2 -60,8Z", "#946E4C", 3.2)
    b += line("M-40,-4 C-34,-56 34,-56 40,-4", 6 + OUT, INK) + line("M-40,-4 C-34,-56 34,-56 40,-4", 6, "#946E4C")
    return place(b, x, y, k, rot=rot)


def stick(x, y, ang=0.0, k=1.0):
    """عود حطب صغير: آخر قطعة خشب."""
    b = shape("M-46,-7 C-20,-11 20,-4 46,-7 L48,6 C20,9 -20,4 -46,7Z", WOOD, 3.2)
    b += line("M14,-6 l10,-14 l6,4", 3, INK) + shape("M24,-20 l10,-4 l-2,10Z", "#5ED69B", 2)
    return place(b, x, y, k, rot=ang)


def frost_mouth(x, y, k=1.0, a=1.0):
    """صقيع داخل فم المدفأة: طبقة زرقاء على القاع وجليد يتدلّى من الأسنان."""
    if a <= 0:
        return ""
    b = shape("M-120,-64 Q-60,-112 0,-96 Q60,-114 120,-64Z", FROST, 2.6)
    b += line("M-90,-80 q20,-8 40,0 M10,-94 q24,-8 46,2", 2, FROST_D)
    for (tx, ty, h_) in ((-110, -178, 40), (-62, -192, 54), (-18, -216, 34), (32, -190, 60), (78, -188, 42)):
        b += shape(f"M{tx - 8},{ty} L{tx + 8},{ty} L{tx + 1},{ty + h_}Z", "#DDE6FF", 2)
    for (sx, sy) in ((-70, -140), (40, -150), (-10, -170), (90, -120)):
        b += line(f"M{sx - 8},{sy} h16 M{sx},{sy - 8} v16 M{sx - 6},{sy - 6} l12,12 M{sx + 6},{sy - 6} l-12,12", 2, "#DDE6FF")
    return f'<g opacity="{min(1, a):.2f}">{place(b, x, y, k)}</g>'


def spark(x, y, s=1.0, op=1.0):
    """شرارة نجمية كبيرة واضحة."""
    d = " ".join(f"{'M' if i == 0 else 'L'}{x + (14 if i % 2 == 0 else 5) * s * math.cos(i * math.pi / 4):.0f},{y + (14 if i % 2 == 0 else 5) * s * math.sin(i * math.pi / 4):.0f}" for i in range(8)) + "Z"
    return f'<path d="{d}" fill="{FIRE3}" stroke="{FIRE1}" stroke-width="2.4" opacity="{op:.2f}"/>'
