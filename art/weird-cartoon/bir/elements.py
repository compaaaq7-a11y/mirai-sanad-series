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


def village_bg(t=0.0, hour=11.9, lit=1.0, portraits=0.0, bell=0.0, moon=True):
    r = random.Random(4)
    b = f'<defs><linearGradient id="vn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NIGHT1}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient></defs>'
    b += f'<rect width="{W}" height="{H}" fill="url(#vn)"/>'
    for i in range(80):
        b += f'<circle cx="{r.randint(0, W)}" cy="{r.randint(0, 500)}" r="{r.choice((1.2, 1.8, 2.4))}" fill="{CREAM}" opacity="{r.uniform(.2, .6):.2f}"/>'
    if moon:
        b += f'<circle cx="1260" cy="150" r="90" fill="{CREAM}" opacity="0.08"/>' + shape(blob(1260, 150, 56, 56, seed=3, amp=.02), "#EFE6CF", 3)
        b += f'<circle cx="1244" cy="140" r="9" fill="#DCCFAE"/><circle cx="1278" cy="166" r="6" fill="#DCCFAE"/>'
    b += clock_tower(1560, GROUND - 40, t, hour if not bell else 12.0 + 0.0001 * bell)
    order = (2, 0, 4, 1, 3)                               # ترتيب انطفاء النوافذ / عودة الوجوه
    for i, (x, w, h) in enumerate(((180, 260, 300), (470, 220, 360), (760, 240, 280), (1140, 230, 330), (1820, 260, 300))):
        li = max(0.0, min(1.0, lit * 5 - order[i]))
        pi = max(0.0, min(1.0, portraits * 5 - order[i]))
        b += house(x, GROUND - 20, w, h, i, li, t, pi)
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
    for i in range(13):
        b += shape(f"M{40 + i * 70},{120 + i * 60} h120 v24 h-120Z", STONE, 3)
        b += f'<path d="M{40 + i * 70},{144 + i * 60} h120 l-70,60 h-50Z" fill="#000" opacity="0.25"/>'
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


def elder(t=0.0, book=1.0, erase=0.0, lean=1.0):
    """كبير القرية: شمعة عادية مستقيمة (أطول وأعرض من الأهالي) بلحية بيضاء طويلة ونظارة،
    وساقان قصيرتان جداً، ويتّكئ على عصا، ويحمل السجلّ ويمحو منه بالممحاة."""
    c, cd = "#EFE4C8", "#C9B78E"
    sway = 2 * math.sin(t * 1.5)
    b = ""
    for sx in (-22, 22):                                  # ساقان قصيرتان جداً
        b += line(f"M{sx},-14 v12", 9 + OUT, INK) + line(f"M{sx},-14 v12", 9, cd)
        b += shape(blob(sx + (7 if sx > 0 else -7), -2, 15, 7, seed=sx, amp=.03), INK, 2)
    g = ""
    g += shape("M-58,-14 L-58,-330 Q0,-344 58,-330 L58,-14 Q0,-4 -58,-14Z", c, 4)           # الشمعة المستقيمة
    g += shape("M-58,-330 Q0,-316 58,-330 Q0,-344 -58,-330Z", "#F7EEDA", 3)                  # سطحها
    for dx, ln in ((-40, 40), (30, 60)):                  # قطرتا شمع فقط
        g += shape(f"M{dx - 7},-328 q7,{ln} 14,0Z", c, 2)
    g += line("M0,-336 v-18", 3) + f'<ellipse cx="0" cy="-376" rx="24" ry="30" fill="{FLAME}" opacity="0.25"/>'
    g += shape(f"M0,-354 q-15,-15 0,{-38 + 3 * math.sin(t * 11):.0f} q15,23 0,{38 - 3 * math.sin(t * 11):.0f}Z", FLAME, 2.6)
    # الحاجبان الكثيفان والنظارة والعينان المتعبتان
    for ex in (-22, 22):
        g += line(f"M{ex - 16},-282 q16,-10 32,0", 6, "#FFFFFF") + line(f"M{ex - 16},-282 q16,-10 32,0", 1.4)
        g += f'<circle cx="{ex}" cy="-258" r="17" fill="{CREAM}" fill-opacity="0.55" stroke="{INK}" stroke-width="3.4"/>'
        g += line(f"M{ex - 8},-256 q8,5 16,0", 2.8)
    g += line("M-5,-258 h10", 3.4) + line("M-39,-262 l-18,-6 M39,-262 l18,-6", 2.6)
    g += shape("M-8,-238 q8,12 16,0", c, 2.4)                                               # أنف صغير
    # لحية بيضاء طويلة متموّجة حتى قرب الساقين
    beard = "M-46,-236 Q-60,-150 -34,-90 Q-20,-50 -6,-34 Q0,-26 6,-34 Q24,-56 36,-96 Q60,-160 46,-236 Q24,-222 0,-226 Q-24,-222 -46,-236Z"
    g += shape(beard, "#FFFFFF", 3.4)
    for d in ("M-30,-200 q-8,50 6,96", "M-10,-210 q-4,70 6,150", "M14,-208 q6,60 -2,120", "M32,-196 q6,40 -4,80"):
        g += line(d, 1.4, "#C8C8D2")
    g += line("M-16,-224 q16,8 32,0", 2.4)                                                   # فم تحت الشارب
    b += f'<g transform="rotate({-4 * lean + sway:.1f} 0 -14)">{g}</g>'
    # العصا: اليد اليمنى تتّكئ عليها
    b += line("M58,-190 Q96,-170 110,-150", 9 + OUT, INK) + line("M58,-190 Q96,-170 110,-150", 9, cd)
    b += line("M114,-170 L124,0", 9, "#6A4A36") + line("M114,-170 q-4,-26 -26,-24", 9, "#6A4A36")
    b += shape(blob(112, -150, 13, 11, seed=3, amp=.05), c, 3)
    # السجلّ في اليد اليسرى
    if book > 0:
        bx, by = -120, -150
        b += line("M-58,-190 Q-86,-170 -96,-150", 9 + OUT, INK) + line("M-58,-190 Q-86,-170 -96,-150", 9, cd)
        b += shape(f"M{bx - 70},{by - 44} L{bx},{by - 36} L{bx + 70},{by - 44} L{bx + 70},{by + 26} L{bx},{by + 34} L{bx - 70},{by + 26}Z", PAPERW, 3)
        b += line(f"M{bx},{by - 36} v70", 2.2)
        b += line(f"M{bx - 54},{by + 10} q-4,-26 14,-30 q18,0 16,20 q-4,16 -22,14Z", 2.2, PENCIL)
        b += line(f"M{bx + 14},{by + 10} q-4,-26 14,-30 q18,0 16,20 q-4,16 -22,14Z", 2.2, PENCIL)
        if erase > 0:
            e = min(1, erase)
            b += f'<rect x="{bx + 10}" y="{by - 26}" width="{50 * e:.0f}" height="46" fill="{PAPERW}"/>'
            b += shape(f"M{bx + 14 + 44 * e:.0f},{by - 30} l26,-12 l12,22 l-26,12Z", ERASER, 2.4)
        b += shape(blob(-96, -148, 13, 11, seed=4, amp=.05), c, 3)
    return b


def paper_creature(t=0.0, ink=1.0, rise=1.0, look=(0, 0), arms=0.0, mouth=0.0, bow=0.0, lid=0.25, point=None):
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
    hb = ""
    b0 = b
    b = ""
    b += shape(blob(hx, -400, 62, 66, seed=17, amp=.08), PAPERW, 4)
    b += shape(blob(hx + 20, -380, 30, 22, seed=3, amp=.2), PAPERW_D, 0).replace("<path", '<path opacity="0.45"')
    # عينا رصّوص: كبيرة وصغيرة، باهتتان
    b += eye(hx - 18, -414, 26, look, lid, 0.28, CREAM, PAPERW_D, seed=71)
    b += eye(hx + 26, -424, 15, look, lid, 0.34, CREAM, PAPERW_D, seed=72)
    # فم يقطر حبراً
    b += shape(f"M{hx - 14},-368 Q{hx},{-360 + 10 * mouth:.0f} {hx + 14},-368 Q{hx},-374 {hx - 14},-368Z", INK, 2)
    if ink > 0:
        b += f'<g opacity="{min(1, ink):.2f}">' + ink_drip(hx + 2, -366, 40 + 20 * math.sin(t * 1.3), 6, t) + '</g>'
    b = b0 + f'<g transform="translate({20 * bow:.1f},{90 * bow:.1f}) rotate({30 * bow:.1f} 0 -350)">{b}</g>'
    # ذراعان طويلتان؛ والريشة الزرقاء على الذراع
    for sx in (-1, 1):
        ex, ey = sx * (70 + 40 * arms), -200 - 120 * arms
        if point is not None and sx == 1:
            ex, ey = point
        d = f"M{sx * 40},-310 Q{sx * 90},-270 {ex:.0f},{ey:.0f}"
        b += line(d, 9 + OUT, INK) + line(d, 9, PAPERW)
        b += shape(blob(ex, ey, 12, 12, seed=sx, amp=.1), PAPERW, 2.4)
    b += shape(f"M60,-268 q22,-16 34,-8 q-10,16 -34,8Z", BIRD, 2.4) + line("M62,-268 l28,-6", 1.4, BIRD_D)   # الريشة الزرقاء
    return place(b, 0, 0, 1.0) if rise >= 1 else f'<g opacity="{rise:.2f}">{b}</g>'


def water_view(t=0.0, ripple=0.0):
    """داخل البئر من الأعلى: إطار حجري دائري، وماء أسود يعكس القمر والنجوم فقط."""
    b = f'<rect width="{W}" height="{H}" fill="#0B0A12"/>'
    b += f'<ellipse cx="960" cy="560" rx="900" ry="620" fill="{STONE_D}"/>'
    for i in range(24):
        a = i / 24 * 2 * math.pi
        x, y = 960 + 760 * math.cos(a), 560 + 520 * math.sin(a)
        b += shape(blob(x, y, 120, 70, seed=i, amp=.08, n=8, rot=a), STONE, 3)
    b += f'<ellipse cx="960" cy="560" rx="640" ry="420" fill="#07060C" stroke="{INK}" stroke-width="6"/>'
    r = random.Random(2)
    for i in range(40):
        x, y = 960 + r.uniform(-560, 560), 560 + r.uniform(-360, 360)
        if ((x - 960) / 600) ** 2 + ((y - 560) / 390) ** 2 < 1:
            b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.choice((1.5, 2.2))}" fill="{CREAM}" opacity="{r.uniform(.2, .5):.2f}"/>'
    rp = 6 * ripple * math.sin(t * 9)
    b += f'<g transform="translate({rp:.1f},0)"><circle cx="1100" cy="470" r="70" fill="{CREAM}" opacity="0.08"/>' + shape(blob(1100, 470, 46, 46, seed=3, amp=.02), "#EFE6CF", 2) + '</g>'
    if ripple:
        for k in range(3):
            rr = 60 + ((t * 120 + k * 80) % 260)
            b += f'<ellipse cx="900" cy="600" rx="{rr * 1.5:.0f}" ry="{rr:.0f}" fill="none" stroke="{CREAM}" stroke-width="2" opacity="{0.35 * ripple * (1 - rr / 320):.2f}"/>'
    return b


def page_flip(k, x, y, s=1.0):
    """صفحة تنقلب (k من 0 إلى 1) فوق السجلّ."""
    sx = math.cos(math.pi * k)
    return place(f'<g transform="scale({sx:.3f},1)"><path d="M0,-36 L70,-44 L70,26 L0,34Z" fill="{PAPERW}" stroke="{INK}" stroke-width="2.4"/></g>', x, y, s)


def well_front(x=960, y=GROUND + 20):
    """الجدار الأمامي للبئر وحافته الأمامية (يُرسم فوق من يقفز داخله)."""
    b = shape("M-170,0 L-160,-150 Q0,-128 160,-150 L170,0Z", STONE, 4)
    for row in range(3):
        for i in range(6):
            xx = -150 + i * 56 + (28 if row % 2 else 0)
            b += line(f"M{xx},{-row * 50} v-50", 2, STONE_D)
        b += line(f"M-165,{-row * 50 - 50} h330", 2, STONE_D)
    b += shape("M-190,-150 Q0,-110 190,-150 Q0,-130 -190,-150Z", STONE_L, 4)
    return place(b, x, y)


def barrel(x=330, y=906, wk=1.0):
    a, c = 70 * wk, 80 * wk
    return place(shape(f"M{-a},0 L{-c},-146 Q0,-166 {c},-146 L{a},0Z", "#6A4A36", 4)
                 + line(f"M{-c + 2},-106 h{2 * c - 4} M{-a - 4},-46 h{2 * a + 8}", 3, "#4A3426")
                 + line(f"M{-c * 0.35:.0f},-150 v146 M{c * 0.35:.0f},-150 v146", 2, "#4A3426"), x, y)


def wall_face(x, y, k=1.0, erase=0.0, col=PAPERW):
    """وجه مرسوم حديثاً على الجدار، تمحوه الممحاة شيئاً فشيئاً."""
    b = f'<g opacity="{1 - 0.85 * erase:.2f}">' + line("M-30,10 q-6,-44 24,-50 q32,-2 30,34 q-4,28 -40,26Z", 3, col)
    b += f'<circle cx="-14" cy="-20" r="3" fill="{col}"/><circle cx="4" cy="-22" r="3" fill="{col}"/>' + line("M-14,0 q8,6 16,0", 2.4, col) + '</g>'
    n = int(4 * erase + 0.999)
    for k2 in range(n):
        b += line(f"M{-40 + k2 * 6},{-40 + k2 * 18} l{70 - k2 * 4},-12", 7, "#4E4860")
    return place(b, x, y, k)
