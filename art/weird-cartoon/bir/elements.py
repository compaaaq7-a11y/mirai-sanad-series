"""عناصر حلقة «البئر الذي لا يعكس الوجوه»: قرية الشموع الليلية، برج الساعة، البئر، الدرج،
قاعة الوجوه الممحوّة، المخلوق الورقي، أهل القرية الشمعيّون، الكبير وسجلّه، الحبر."""
import math, random, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/duo")
from chars import *
from cats import UID
import importlib.util as _iu
_sp = _iu.spec_from_file_location("dhikra_el", "/home/user/mirai-sanad-series/art/weird-cartoon/dhikra/elements.py")
_dk = _iu.module_from_spec(_sp); _sp.loader.exec_module(_dk)
place, tune_notes, drawn_door, dawn_forest = _dk.place, _dk.tune_notes, _dk.drawn_door, _dk.dawn_forest

W, H = 1920, 1080
GROUND = 900
# قرية ليلية بلون حبر بنفسجي رمادي ونوافذ خردلية (مختلفة عن ليل «العشّ» الأزرق)
NIGHT1, NIGHT2 = "#211D2E", "#3A3350"
HOUSE, HOUSE_D, ROOF = "#5B5170", "#3F3852", "#8A5A6E"
STONE, STONE_D, STONE_L = "#7D7A86", "#55525E", "#A3A0AA"
WIN = "#F2C14E"
INKC = "#1F2A5C"          # الحبر (بدل الدم): أزرق نيلي داكن
WAX, WAX_D = "#F1E3C2", "#CDB88E"
FLAME, FLAME_D = "#FFB43C", "#FF7A2E"
PAPERW, PAPERW_D = "#D9D2C0", "#A79E88"
CANDLE_COLS = [("#F1E3C2", "#CDB88E"), ("#E8C6C0", "#BF948C"), ("#CFD8C2", "#9FAE90"), ("#D9CBE6", "#A895BF")]


def ink_drip(x, y, ln=40, w=8, t=0.0):
    """لطخة حبر نيلي تقطر."""
    d = ln * (0.8 + 0.2 * math.sin(t * 2))
    return (shape(blob(x, y, w * 2.2, w * 1.1, seed=x, amp=.2, n=9), INKC, 0)
            + f'<path d="M{x - w / 2:.0f},{y} q{w / 2:.0f},{d:.0f} {w:.0f},0Z" fill="{INKC}"/>'
            + f'<circle cx="{x:.0f}" cy="{y + d + w * 0.6:.0f}" r="{w * 0.55:.1f}" fill="{INKC}"/>')


# ------------------------------------------------------------------ القرية
def house(x, y, w, h, seed, lit=1.0, t=0.0, portrait=0.0):
    r = random.Random(seed)
    tilt = r.uniform(-4, 4)
    b = shape(f"M{-w / 2},0 L{-w / 2 + 6},{-h} L{w / 2 - 4},{-h - 6} L{w / 2},0Z", HOUSE, 4)
    b += shape(f"M{-w / 2 - 20},{-h + 4} L{r.uniform(-20, 20):.0f},{-h - w * 0.55:.0f} L{w / 2 + 20},{-h - 4}Z", ROOF, 4)
    for i in range(2):                                    # نوافذ
        wx = -w / 4 + i * w / 2
        fl = lit * (0.8 + 0.2 * math.sin(t * 4 + seed + i))
        b += shape(f"M{wx - 22},{-h * 0.62} h44 v50 h-44Z", WIN if lit else HOUSE_D, 3).replace(f'fill="{WIN}"', f'fill="{WIN}" fill-opacity="{fl:.2f}"')
        b += line(f"M{wx},{-h * 0.62} v50 M{wx - 22},{-h * 0.62 + 25} h44", 2, HOUSE_D)
    b += shape(f"M-26,0 v-90 q26,-26 52,0 v90Z", HOUSE_D, 3)
    if portrait > 0:                                      # وجه يعود مرسوماً بالحبر على الجدار
        b += f'<g opacity="{min(1, portrait):.2f}">' + line(f"M{-w / 2 + 30},{-h * 0.25} q-10,-40 20,-50 q30,0 26,34 q-6,26 -40,22Z", 4, INKC) \
             + f'<circle cx="{-w / 2 + 44}" cy="{-h * 0.25 - 26}" r="4" fill="{INKC}"/>' + ink_drip(-w / 2 + 40, -h * 0.25 + 6, 30, 6, t) + '</g>'
    return place(b, x, y, 1.0, rot=tilt)


def clock_tower(x, y, t=0.0, hour=11.9):
    b = shape("M-80,0 L-70,-520 L70,-520 L80,0Z", STONE_D, 4)
    b += shape("M-100,-520 L0,-640 L100,-520Z", ROOF, 4)
    b += f'<circle cx="0" cy="-430" r="62" fill="{WAX}" stroke="{INK}" stroke-width="4"/>'
    for i in range(12):
        a = i / 12 * 2 * math.pi
        b += line(f"M{52 * math.sin(a):.1f},{-430 - 52 * math.cos(a):.1f} l{6 * math.sin(a):.1f},{-6 * math.cos(a):.1f}", 3)
    am = (hour % 1) * 2 * math.pi
    ah = (hour % 12) / 12 * 2 * math.pi
    b += line(f"M0,-430 l{28 * math.sin(ah):.1f},{-28 * math.cos(ah):.1f}", 7) + line(f"M0,-430 l{46 * math.sin(am):.1f},{-46 * math.cos(am):.1f}", 4)
    b += shape("M-30,-300 q30,-40 60,0 v60 h-60Z", NIGHT1, 3)     # فتحة الجرس
    sw = 10 * math.sin(t * 6) if 11.99 < hour < 12.05 else 0
    b += place(shape("M-18,0 q0,-30 18,-34 q18,4 18,34Z", "#C9A23A", 3), 0, -246, 1.0, rot=sw)
    return place(b, x, y)


def village_bg(t=0.0, hour=11.9, lit=1.0, portraits=0.0):
    r = random.Random(4)
    b = f'<defs><linearGradient id="vn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT1}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient></defs>'
    b += f'<rect width="{W}" height="{H}" fill="url(#vn)"/>'
    for i in range(80):
        b += f'<circle cx="{r.randint(0, W)}" cy="{r.randint(0, 500)}" r="{r.choice((1.2, 1.8, 2.4))}" fill="{CREAM}" opacity="{r.uniform(.2, .6):.2f}"/>'
    b += clock_tower(1560, GROUND - 40, t, hour)
    for i, (x, w, h) in enumerate(((180, 260, 300), (470, 220, 360), (760, 240, 280), (1140, 230, 330), (1820, 260, 300))):
        b += house(x, GROUND - 20, w, h, i, lit, t, portraits * (1 if i % 2 == 0 else 0.0) if portraits < 1 else min(1, portraits - i * 0.1 + 0.4))
    b += f'<rect y="{GROUND - 20}" width="{W}" height="{H - GROUND + 20}" fill="{STONE_D}"/>' + line(f"M0,{GROUND - 20} H{W}", 4)
    for i in range(26):                                   # حجارة الساحة
        x, y = r.randint(0, W), r.randint(GROUND, H - 20)
        b += shape(blob(x, y, r.randint(26, 46), r.randint(10, 16), seed=i, amp=.1, n=8), STONE, 2)
    return b


def well(t=0.0, stain=0.0, reflect=None, x=960, y=GROUND + 20):
    """البئر الحجري القديم: ماؤه مرآة سوداء تعكس السماء ولا تعكس الوجوه، وعلى حافته لطخة حبر."""
    b = shape("M-170,0 L-160,-150 L160,-150 L170,0Z", STONE, 4)
    for row in range(3):
        for i in range(6):
            xx = -150 + i * 56 + (28 if row % 2 else 0)
            b += line(f"M{xx},{-row * 50} v-50", 2, STONE_D)
        b += line(f"M-165,{-row * 50 - 50} h330", 2, STONE_D)
    b += shape("M-190,-150 Q0,-196 190,-150 Q0,-110 -190,-150Z", STONE_L, 4)          # الحافة
    b += f'<ellipse cx="0" cy="-152" rx="160" ry="22" fill="#0B0A12"/>'                # الماء الأسود
    b += f'<ellipse cx="-40" cy="-156" rx="26" ry="5" fill="{CREAM}" opacity="0.35"/>'  # انعكاس القمر فقط
    for sx in (-1, 1):                                    # عمودا البكرة
        b += shape(f"M{sx * 150 - 12},-150 v-230 h24 v230Z", WOOD_D if False else "#5A3E2E", 3)
    b += shape("M-176,-380 h352 v20 h-352Z", "#7A5A44", 3)
    b += line("M0,-360 v120", 3, "#C9B79C") + shape("M-26,-240 h52 l-8,46 h-36Z", "#7A5A44", 3)
    if stain > 0:
        b += f'<g opacity="{min(1, stain):.2f}">' + ink_drip(90, -158, 50 * stain, 9, t) + ink_drip(116, -150, 30 * stain, 6, t + 1) + '</g>'
    return place(b, x, y)


def stairs_hall(t=0.0, erase=0.0):
    """تحت البئر: درج حجري يلتفّ نزولاً إلى قاعة ضيقة، جدرانها مليئة بوجوه ممحوّة بالممحاة (بدل الأسماء)."""
    b = f'<rect width="{W}" height="{H}" fill="#14121C"/>'
    b += shape(f"M0,120 L{W},120 L{W},{GROUND} L0,{GROUND}Z", "#2E2A3A", 0)
    r = random.Random(8)
    for i in range(12):                                   # حجارة الجدار
        for j in range(5):
            x = i * 170 + (85 if j % 2 else 0) - 40
            y = 160 + j * 140
            b += shape(f"M{x},{y} h160 v130 h-160Z", "#3A3548", 2)
    for i in range(22):                                   # الوجوه الممحوّة: رسم وجه ثم خطوط ممحاة فوقه
        x, y = 120 + (i % 11) * 165 + r.randint(-20, 20), 260 + (i // 11) * 260 + r.randint(-30, 30)
        b += line(f"M{x - 30},{y + 10} q-6,-44 24,-50 q32,-2 30,34 q-4,28 -40,26Z", 3, PAPERW)
        b += f'<circle cx="{x - 14}" cy="{y - 20}" r="3" fill="{PAPERW}"/><circle cx="{x + 4}" cy="{y - 22}" r="3" fill="{PAPERW}"/>'
        for k in range(4):
            b += line(f"M{x - 40 + k * 6},{y - 40 + k * 18} l{70 - k * 4},-12", 7, "#4E4860")
    # الدرج النازل من فتحة البئر (أعلى اليسار)
    for i in range(7):
        b += shape(f"M{40 + i * 70},{120 + i * 60} h120 v24 h-120Z", STONE, 3)
    b += f'<ellipse cx="160" cy="90" rx="150" ry="40" fill="{CREAM}" opacity="0.12"/>'
    b += f'<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#1A1724"/>' + line(f"M0,{GROUND} H{W}", 4)
    return b


# ------------------------------------------------------------------ الشخصيات الجديدة (تحتاج موافقة)
def candle_folk(kind=0, t=0.0, bowl=True, look=(0, 0), sad=0.0, flame=1.0):
    """أهل القرية «الشمعيّون»: شمعة بوجه مستدير ولهب صغير فوق رؤوسهم، عيونهم مغمضة مطمئنة،
    ويحملون أوعية فارغة."""
    c, cd = CANDLE_COLS[kind % 4]
    bob = 2 * math.sin(t * 3 + kind)
    b = ""
    for sx in (-16, 16):
        b += line(f"M{sx},-30 v28", 7 + OUT, INK) + line(f"M{sx},-30 v28", 7, cd)
        b += shape(blob(sx + (6 if sx > 0 else -6), -2, 13, 6, seed=sx, amp=.03), INK, 2)
    b += shape(f"M-40,{-30 + bob} L-36,{-190 + bob} Q0,{-204 + bob} 36,{-190 + bob} L40,{-30 + bob} Q0,{-20 + bob} -40,{-30 + bob}Z", c, 3.6)
    for dx in (-26, 6, 24):                               # قطرات شمع
        b += shape(f"M{dx - 6},{-190 + bob} q6,{30 + dx % 7 * 3} 12,0Z", c, 2)
    b += line(f"M0,{-196 + bob} v-14", 3)                                                  # الفتيل
    fl = flame * (1 + 0.15 * math.sin(t * 13 + kind))
    if flame > 0:
        b += f'<ellipse cx="0" cy="{-226 + bob}" rx="{26 * fl:.0f}" ry="{30 * fl:.0f}" fill="{FLAME}" opacity="0.25"/>'
        b += shape(f"M0,{-210 + bob} q-14,-14 0,{-34 * fl:.0f} q14,20 0,{34 * fl:.0f}Z", FLAME, 2.4)
    if sad < 0.5:                                         # عينان مغمضتان مطمئنتان
        for ex in (-14, 14):
            b += line(f"M{ex - 8},{-140 + bob} q8,6 16,0", 3)
        b += line(f"M-10,{-112 + bob} q10,6 20,0", 2.6)
    else:                                                 # تذكّروا: عيون مفتوحة ودمعة شمع
        for ex in (-14, 14):
            b += f'<circle cx="{ex + look[0] * 2}" cy="{-140 + bob}" r="7" fill="{CREAM}" stroke="{INK}" stroke-width="2.4"/><circle cx="{ex + look[0] * 3}" cy="{-139 + bob}" r="3" fill="{INK}"/>'
        b += line(f"M-10,{-108 + bob} q10,-6 20,0", 2.6) + shape(f"M18,{-130 + bob} q4,12 0,16 q-4,-4 0,-16Z", cd, 1.6)
    if bowl:
        b += shape(f"M-46,{-82 + bob} Q0,{-40 + bob} 46,{-82 + bob}Z", "#8A6A4A", 3)
        for sx in (-1, 1):
            b += line(f"M{38 * sx},{-120 + bob} q{14 * sx},20 {8 * sx},38", 6 + OUT, INK) + line(f"M{38 * sx},{-120 + bob} q{14 * sx},20 {8 * sx},38", 6, cd)
    return b


def elder(t=0.0, book=0.0, erase=0.0):
    """كبير القرية: شمعة طويلة ذائبة بنظارة، يحمل سجلاً كبيراً وممحاة."""
    c, cd = "#E9DDBF", "#BFAE85"
    b = ""
    for sx in (-20, 20):
        b += line(f"M{sx},-30 v28", 8 + OUT, INK) + line(f"M{sx},-30 v28", 8, cd)
        b += shape(blob(sx + (7 if sx > 0 else -7), -2, 15, 7, seed=sx, amp=.03), INK, 2)
    b += shape("M-50,-30 L-44,-300 Q-10,-320 6,-296 Q30,-330 44,-300 L50,-30 Q0,-18 -50,-30Z", c, 4)
    for dx in (-34, -4, 26):
        b += shape(f"M{dx - 7},-300 q7,{50 + dx % 5 * 6} 14,0Z", c, 2)
    b += line("M0,-310 v-16", 3) + shape(f"M0,-326 q-16,-16 0,-40 q16,24 0,40Z", FLAME, 2.6)
    for ex in (-18, 18):                                  # نظارة وعينان متعبتان
        b += f'<circle cx="{ex}" cy="-230" r="16" fill="{CREAM}" fill-opacity="0.6" stroke="{INK}" stroke-width="3"/>'
        b += line(f"M{ex - 8},-228 q8,5 16,0", 2.6)
    b += line("M-2,-230 h4", 3) + line("M-14,-190 q14,-6 28,0", 2.6)
    b += line("M-10,-176 q10,30 -4,60 M10,-176 q-6,26 8,50", 1.4, cd)                    # تجاعيد شمع
    # السجلّ الكبير مفتوح
    bx, by = 0, -120
    b += shape(f"M{bx - 110},{by - 60} L{bx},{by - 50} L{bx + 110},{by - 60} L{bx + 110},{by + 30} L{bx},{by + 40} L{bx - 110},{by + 30}Z", PAPERW, 3)
    b += line(f"M{bx},{by - 50} v90", 2.4)
    for i in range(2):                                    # وجوه مرسومة في الصفحة، وآخرها يُمحى
        x0 = bx - 80 + i * 110
        b += line(f"M{x0},{by + 10} q-4,-30 18,-34 q22,0 20,24 q-4,18 -28,16Z", 2.4, PENCIL)
    if erase > 0:
        b += f'<rect x="{bx + 26}" y="{by - 34}" width="{56 * min(1, erase):.0f}" height="50" fill="{PAPERW}"/>'
        b += shape(f"M{bx + 30 + 50 * min(1, erase):.0f},{by - 40} l30,-14 l14,24 l-30,14Z", ERASER, 2.4)
    for sx in (-1, 1):
        b += line(f"M{46 * sx},-200 Q{90 * sx},-160 {104 * sx},-130", 9 + OUT, INK) + line(f"M{46 * sx},-200 Q{90 * sx},-160 {104 * sx},-130", 9, cd)
    return b


def paper_creature(t=0.0, ink=1.0, rise=1.0, look=(0, 0), arms=0.0, mouth=0.0):
    """المخلوق: إنسان ورقي هزيل مُبلَّل كرسمٍ مُحي، عيناه **عينا رصّوص** (واحدة كبيرة وأخرى صغيرة)،
    والحبر يقطر من فمه، وعلى ذراعه ريشة زرقاء صغيرة."""
    sway = 4 * math.sin(t * 1.6)
    b = ""
    for sx in (-22, 22):                                  # ساقان رفيعتان مطويّتان
        b += line(f"M{sx},-150 Q{sx * 2.2},-80 {sx * 1.2},-4", 9 + OUT, INK) + line(f"M{sx},-150 Q{sx * 2.2},-80 {sx * 1.2},-4", 9, PAPERW)
    body = f"M-46,-140 C-60,-240 -40,-330 -10,-350 L14,-350 C44,-330 62,-240 46,-140 Q0,-126 -46,-140Z"
    b += shape(body, PAPERW, 4)
    for d in ("M-30,-180 l22,-14 l10,18", "M10,-240 l18,-10 l6,20", "M-20,-300 l14,6", "M26,-170 l-12,-20"):   # تجاعيد الورق المبلول
        b += line(d, 1.6, PAPERW_D)
    b += shape(blob(-14, -250, 20, 34, seed=5, amp=.2), PAPERW_D, 0).replace("<path", '<path opacity="0.5"')
    # الرأس
    hx = sway
    b += shape(blob(hx, -400, 62, 66, seed=17, amp=.08), PAPERW, 4)
    b += shape(blob(hx + 20, -380, 30, 22, seed=3, amp=.2), PAPERW_D, 0).replace("<path", '<path opacity="0.45"')
    # عينا رصّوص: كبيرة وصغيرة، باهتتان
    b += eye(hx - 18, -414, 26, look, 0.25, 0.28, CREAM, PAPERW_D, seed=71)
    b += eye(hx + 26, -424, 15, look, 0.25, 0.34, CREAM, PAPERW_D, seed=72)
    # فم يقطر حبراً
    b += shape(f"M{hx - 14},-368 Q{hx},{-360 + 10 * mouth:.0f} {hx + 14},-368 Q{hx},-374 {hx - 14},-368Z", INK, 2)
    if ink > 0:
        b += f'<g opacity="{min(1, ink):.2f}">' + ink_drip(hx + 2, -366, 40 + 20 * math.sin(t * 1.3), 6, t) + '</g>'
    # ذراعان طويلتان؛ والريشة الزرقاء على الذراع
    for sx in (-1, 1):
        ex, ey = sx * (70 + 40 * arms), -200 - 120 * arms
        d = f"M{sx * 40},-310 Q{sx * 90},-270 {ex:.0f},{ey:.0f}"
        b += line(d, 9 + OUT, INK) + line(d, 9, PAPERW)
        b += shape(blob(ex, ey, 12, 12, seed=sx, amp=.1), PAPERW, 2.4)
    b += shape(f"M60,-268 q22,-16 34,-8 q-10,16 -34,8Z", BIRD, 2.4) + line("M62,-268 l28,-6", 1.4, BIRD_D)   # الريشة الزرقاء
    return place(b, 0, 0, 1.0) if rise >= 1 else f'<g opacity="{rise:.2f}">{b}</g>'
