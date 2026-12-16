"""أماكن «الهاتف» الإضافية: محل الصيانة، المقهى الليلي، الدرج، المبنى المغلق، متجر الإلكترونيات، المحطة، الهاتف العمومي، متاهة المدينة،
ولقطات قريبة (النقود، الدفتر، الساعة، الخريطة، الصورة). كلها سوداء بخطوط بيضاء."""
import math
from city import *
from people import phone, line as pline, INK, WHITE


def base():
    return defs() + f'<rect width="{W}" height="{H}" fill="{BG}"/>'


def floor_lines(y=FLOOR, op=0.3):
    b = L(f"M0,{y} L{W},{y}", 3) + f'<rect x="0" y="{y}" width="{W}" height="{H - y}" fill="#050506"/>'
    for i in range(12):
        b += L(f"M{i * 200 - 100},{y} L{(i * 200 - 100 - 960) * 1.6 + 960:.0f},{H}", 1.2, op)
    return b


def shelf_phones(x, y, n, gap, s=1.0, lit=0.0, t=0.0):
    out = ""
    for i in range(n):
        out += phone((x + i * gap, y), 0, s, screen=lit * (0.6 + 0.4 * math.sin(t * 1.3 + i)), ui=lit > 0)
    return out


def repair_shop(t=0.0, fluor=1.0, counter=True):
    """محل ضيّق لإصلاح الهواتف: رفوف أجهزة، لوحة أدوات، مصباح فلوري يرتجف، طاولة زجاجية وواجهة فيها هاتف مستعمل."""
    b = base()
    fl = fluor * (0.85 + 0.15 * (math.sin(t * 37) > 0.93))
    b += R(560, 60, 800, 14, 1, 2.4) + glow(960, 90, 520, 60, 0.28 * fl)
    b += f'<path d="M560,74 L1360,74 L1700,{FLOOR} L220,{FLOOR}Z" fill="#FFFFFF" opacity="{0.05 * fl:.2f}"/>'
    # الجدار الخلفي: رفوف وهواتف ولوحة أدوات
    for j in range(3):
        y = 220 + j * 130
        b += L(f"M180,{y} L900,{y}", 3)
        b += shelf_phones(230, y - 36, 10, 70, 0.95)
    b += R(1020, 200, 520, 300, 1, 2.4)
    for i in range(9):
        x = 1050 + i * 54
        b += L(f"M{x},{290} L{x},{350 + 30 * (i % 3)}", 2) + f'<circle cx="{x}" cy="290" r="5" fill="none" stroke="{LN}" stroke-width="1.6"/>'
    b += L("M1060,440 q60,-40 120,0 q60,40 120,0", 2, 0.7)        # سلك ملفوف
    b += f'<text x="1280" y="250" font-family="DejaVu Sans" font-weight="bold" font-size="34" fill="{LN}" text-anchor="middle" direction="rtl">صيانة هواتف</text><text x="1280" y="285" font-family="DejaVu Sans" font-style="italic" font-size="22" fill="#B9B7B2" text-anchor="middle">Phone Repair</text>'
    if counter:
        b += shop_counter()
    b += floor_lines() if not counter else ''
    return b


def shop_counter():
    b = ''
    # الطاولة الزجاجية والواجهة
    b += R(260, FLOOR - 250, 1400, 26, 1, 3, BG)
    b += R(280, FLOOR - 224, 1360, 224, 1, 3, "#0D0D10")
    b += L(f"M300,{FLOOR - 200} L1620,{FLOOR - 200}", 1, 0.4)
    b += shelf_phones(380, FLOOR - 130, 6, 110, 1.1)
    # الهاتف المستعمل المعروض ببطاقة سعر
    b += phone((1450, FLOOR - 120), 0, 1.5, screen=0.35, ui=False)
    b += R(1494, FLOOR - 176, 110, 62, 1, 2, BG, 4) + f'<text x="1549" y="{FLOOR - 152}" font-family="DejaVu Sans" font-size="18" fill="{LN}" text-anchor="middle">مستعمل Used</text>' \
         f'<text x="1549" y="{FLOOR - 124}" font-family="DejaVu Sans" font-weight="bold" font-size="22" fill="{LN}" text-anchor="middle">$120</text>'
    b += floor_lines()
    return b


def cafe(t=0.0):
    """مقهى ليلي صغير: نافذة كبيرة على الشارع الممطر، مصابيح معلّقة، طاولة ومقعدان."""
    b = base()
    b += f'<clipPath id="cw"><rect x="100" y="120" width="1720" height="560"/></clipPath><g clip-path="url(#cw)">{skyline(t, 700, 0.75, 5, 0.6)}'
    for i in range(70):                       # مطر على الزجاج
        x = (i * 97) % 1720 + 100
        y = (i * 53 + t * 240) % 560 + 120
        b += L(f"M{x},{y:.0f} l-4,24", 1.2, 0.35)
    b += '</g>' + R(100, 120, 1720, 560, 1, 4) + L("M960,120 L960,680", 3)
    for x in (560, 1360):
        b += L(f"M{x},0 L{x},170", 2) + f'<path d="M{x - 50},170 L{x + 50},170 L{x + 26},140 L{x - 26},140Z" fill="{BG}" stroke="{LN}" stroke-width="2.4"/>' + glow(x, 200, 160, 90, 0.3)
    b += floor_lines(FLOOR, 0.25)
    return b


def cafe_table(x=960, y=FLOOR - 230):
    """الطاولة في المقدّمة (تُرسم بعد الشخصيات الجالسة)."""
    return (f'<ellipse cx="{x}" cy="{y}" rx="330" ry="46" fill="{BG}" stroke="{LN}" stroke-width="3"/>' + L(f"M{x},{y + 46} L{x},{FLOOR}", 6) +
            L(f"M{x - 120},{FLOOR} L{x + 120},{FLOOR}", 4) +
            f'<path d="M{x + 160},{y - 40} L{x + 200},{y - 40} L{x + 196},{y - 6} L{x + 164},{y - 6}Z" fill="{BG}" stroke="{LN}" stroke-width="2.2"/>' +
            L(f"M{x + 200},{y - 32} q16,4 0,18", 2.2) + L(f"M{x + 174},{y - 56} q-6,-10 2,-18 M{x + 188},{y - 58} q-6,-10 2,-18", 1.4, 0.5))


def chair(x, flip=False, seat=FLOOR - 150):
    s = -1 if flip else 1
    return (L(f"M{x - 60 * s},{seat} L{x + 60 * s},{seat} M{x - 50 * s},{seat} L{x - 56 * s},{FLOOR} M{x + 50 * s},{seat} L{x + 56 * s},{FLOOR} "
              f"M{x - 60 * s},{seat} L{x - 70 * s},{seat - 190}", 4))


def stairs(t=0.0, steps=14):
    """درج طويل بين المباني."""
    b = base() + skyline(t, 560, 0.7, 11, 0.5)
    for i in range(steps):
        x0, y0 = 200 + i * 110, FLOOR - i * 46
        b += L(f"M{x0},{y0} L{x0 + 110},{y0} L{x0 + 110},{y0 - 46}", 3)
        b += f'<path d="M{x0},{y0} L{x0 + 110},{y0} L{x0 + 110},{H} L{x0},{H}Z" fill="#060607"/>'
    b += L(f"M200,{FLOOR - 120} L{200 + steps * 110},{FLOOR - 120 - steps * 46}", 3)
    for i in range(0, steps, 2):
        b += L(f"M{200 + i * 110},{FLOOR - i * 46} L{200 + i * 110},{FLOOR - i * 46 - 120}", 2)
    return b


def stair_y(x, steps=14):
    i = max(0, min(steps - 1, int((x - 200) / 110)))
    return FLOOR - i * 46


def closed_building(t=0.0):
    """مبنى المقابلة من الخلف: باب حديدي مغلق، لافتة «المدخل من الجهة الأخرى»، وكاميرا مراقبة."""
    b = base() + skyline(t, 640, 0.6, 13, 0.45)
    b += R(560, 80, 800, FLOOR - 80, 1, 4, BG)
    b += windows(600, 120, 720, 420, 8, 6, t, 21, 0.08)
    b += R(820, FLOOR - 300, 280, 300, 1, 4, "#0D0D10")
    for i in range(14):
        b += L(f"M{830 + i * 19},{FLOOR - 290} L{830 + i * 19},{FLOOR - 6}", 2, 0.7)
    b += R(720, FLOOR - 640, 480, 100, 1, 2.4, BG, 6)
    b += f'<text x="960" y="{FLOOR - 594}" font-family="DejaVu Sans" font-weight="bold" font-size="28" fill="{LN}" text-anchor="middle" direction="rtl">المدخل من الجهة الأخرى ←</text><text x="960" y="{FLOOR - 556}" font-family="DejaVu Sans" font-style="italic" font-size="22" fill="#B9B7B2" text-anchor="middle">← Entrance on the other side</text>'
    b += floor_lines()
    return b


def store(t=0.0):
    """متجر إلكترونيات لامع: منصّات هواتف مضيئة، شاشات ضخمة، إضاءة باردة قوية."""
    b = base()
    for i in range(3):
        b += R(220 + i * 540, 110, 420, 240, 1, 3, "#111114", 6) + glow(430 + i * 540, 230, 220, 120, 0.22)
        b += f'<path d="M{260 + i * 540},300 C{340 + i * 540},{200 + 30 * math.sin(t + i)} {460 + i * 540},{280} {600 + i * 540},180" fill="none" stroke="{LN}" stroke-width="3"/>'
    for i in range(4):
        x = 280 + i * 460
        b += R(x - 140, FLOOR - 330, 280, 24, 1, 3, BG) + R(x - 120, FLOOR - 306, 240, 306, 1, 3, "#0B0B0D")
        for k in range(3):
            b += phone((x - 70 + k * 70, FLOOR - 370), 0, 1.6, screen=0.95, ui=True)
        b += glow(x, FLOOR - 370, 160, 60, 0.25)
        b += f'<text x="{x}" y="{FLOOR - 290}" font-family="DejaVu Sans" font-weight="bold" font-size="26" fill="{LN}" text-anchor="middle">${899 + 100 * (i % 2)}</text>'
    b += floor_lines(FLOOR, 0.35)
    for i in range(4):
        b += f'<rect x="{180 + i * 460}" y="{FLOOR + 8}" width="200" height="90" fill="#FFFFFF" opacity="0.07" filter="url(#g8)"/>'
    return b


def station(t=0.0):
    """رصيف محطة القطار: مقعد طويل، ساعة كبيرة، لوحة مواعيد، قطار يمرّ أحياناً."""
    b = base()
    b += R(0, 120, W, 40, 1, 3) + L("M0,160 L1920,160", 1.4, 0.5)
    b += f'<circle cx="1500" cy="300" r="80" fill="{BG}" stroke="{LN}" stroke-width="4"/>'
    hh, mm = 4.2, (t * 0.2) % 60
    for a_, ln_, w_ in ((mm / 60 * 360, 64, 3), (hh / 12 * 360, 44, 5)):
        a = math.radians(a_ - 90)
        b += L(f"M1500,300 L{1500 + ln_ * math.cos(a):.1f},{300 + ln_ * math.sin(a):.1f}", w_)
    b += R(260, 220, 600, 200, 1, 3, "#101013", 6)
    for i in range(4):
        b += L(f"M290,{270 + i * 40} L{560 + 40 * (i % 2)},{270 + i * 40} M700,{270 + i * 40} L820,{270 + i * 40}", 3, 0.8)
    for x in (120, 1000, 1800):
        b += L(f"M{x},160 L{x},{FLOOR}", 6)
    b += L(f"M0,{FLOOR - 60} L{W},{FLOOR - 60}", 2, 0.4)
    # المقعد
    b += L(f"M520,{FLOOR - 150} L1400,{FLOOR - 150} M540,{FLOOR - 150} L540,{FLOOR} M1380,{FLOOR - 150} L1380,{FLOOR} M520,{FLOOR - 150} L510,{FLOOR - 330} L1410,{FLOOR - 330} L1400,{FLOOR - 150}", 4)
    for i in range(1, 6):
        b += L(f"M{510 + i * 150},{FLOOR - 330} L{520 + i * 150},{FLOOR - 150}", 1.4, 0.4)
    b += floor_lines()
    b += L(f"M0,{FLOOR + 40} L{W},{FLOOR + 40}", 6) + L(f"M0,{FLOOR + 50} L{W},{FLOOR + 50}", 2, 0.5)
    return b


def payphone_street(t=0.0):
    """شارع ليلي وهاتف عمومي قديم بغطاء معدني."""
    b = street(t)
    x = 1200
    b += f'<path d="M{x - 120},{FLOOR - 560} L{x + 120},{FLOOR - 560} L{x + 100},{FLOOR - 520} L{x - 100},{FLOOR - 520}Z" fill="{BG}" stroke="{LN}" stroke-width="3"/>'
    b += L(f"M{x - 100},{FLOOR - 520} L{x - 100},{FLOOR} M{x + 100},{FLOOR - 520} L{x + 100},{FLOOR}", 4) + glow(x, FLOOR - 500, 120, 40, 0.3)
    b += R(x - 50, FLOOR - 440, 100, 170, 1, 3, "#101013", 8)
    for i in range(4):
        for j in range(3):
            b += R(x - 30 + j * 22, FLOOR - 380 + i * 22, 14, 14, 1, 1.4)
    b += R(x - 40, FLOOR - 426, 80, 30, 1, 2, "#101013", 3)
    return b


PAY = (1200, FLOOR - 440)


def maze(t=0.0, prog=1.0):
    """المدينة كمتاهة من الأعلى: شوارع بيضاء ومسار متعرّج يضلّ ثم يعود."""
    b = base()
    for i in range(14):
        b += L(f"M{i * 150},0 L{i * 150},{H}", 3, 0.6)
    for j in range(9):
        b += L(f"M0,{j * 130} L{W},{j * 130}", 3, 0.6)
    for i in range(13):
        for j in range(8):
            if (i * 7 + j * 3) % 5 == 0:
                b += R(i * 150 + 20, j * 130 + 20, 110, 90, 0.5, 1.6, "#121215")
    path = [(150, 1040), (150, 650), (600, 650), (600, 390), (450, 390), (450, 130), (1050, 130), (1050, 520), (1350, 520), (1350, 260), (1650, 260)]
    d = "M" + " L".join(f"{x},{y}" for x, y in path)
    b += f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="6000" stroke-dashoffset="{6000 * (1 - prog):.0f}"/>'
    b += f'<circle cx="1650" cy="260" r="20" fill="none" stroke="{LN}" stroke-width="4"/>'
    return b


# ------------------------------------------------------------------ لقطات قريبة
def banknote(v, s=1.0):
    """ورقة نقدية واضحة: قيمتها بالدولار في الوسط والزوايا."""
    w, h = 220 * s, 100 * s
    g = f'<rect x="{-w / 2:.0f}" y="{-h / 2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{6 * s:.0f}" fill="#E8E6E0" stroke="{INK}" stroke-width="3"/>'
    g += f'<rect x="{-w / 2 + 12 * s:.0f}" y="{-h / 2 + 10 * s:.0f}" width="{w - 24 * s:.0f}" height="{h - 20 * s:.0f}" rx="4" fill="none" stroke="#8A8884" stroke-width="2"/>'
    g += f'<ellipse cx="0" cy="0" rx="{30 * s:.0f}" ry="{34 * s:.0f}" fill="none" stroke="#8A8884" stroke-width="2"/>'
    g += f'<text x="0" y="{13 * s:.0f}" font-family="DejaVu Sans" font-weight="bold" font-size="{36 * s:.0f}" fill="{INK}" text-anchor="middle">${v}</text>'
    for sx, sy in ((-1, -1), (1, 1)):
        g += f'<text x="{sx * (w / 2 - 30 * s):.0f}" y="{sy * (h / 2 - 22 * s) + 8 * s:.0f}" font-family="DejaVu Sans" font-weight="bold" font-size="{20 * s:.0f}" fill="#5A5854" text-anchor="middle">{v}</text>'
    return g


def coin(v=1, s=1.0):
    r = 30 * s
    return (f'<circle cx="0" cy="0" r="{r:.0f}" fill="#CFCDC8" stroke="{INK}" stroke-width="3"/><circle cx="0" cy="0" r="{r - 6 * s:.0f}" fill="none" stroke="#8A8884" stroke-width="1.5"/>'
            f'<text x="0" y="{9 * s:.0f}" font-family="DejaVu Sans" font-weight="bold" font-size="{24 * s:.0f}" fill="{INK}" text-anchor="middle">{v}</text>')


def price_card(x, y, ar, en, op=1.0, warn=False):
    """بطاقة توضيح المال: سطر عربي وتحته ترجمة إنجليزية."""
    if op <= 0:
        return ""
    w = max(640, 25 * len(ar) + 80, 17 * len(en) + 80)
    g = f'<g opacity="{op:.2f}"><rect x="{x - w / 2}" y="{y - 62}" width="{w}" height="124" rx="14" fill="#000" fill-opacity="0.82" stroke="{LN}" stroke-width="{4 if warn else 2.4}"/>'
    g += f'<text x="{x}" y="{y - 6}" font-family="DejaVu Sans" font-weight="bold" font-size="44" fill="{LN}" text-anchor="middle" direction="rtl">{ar}</text>'
    g += f'<text x="{x}" y="{y + 40}" font-family="DejaVu Sans" font-style="italic" font-size="30" fill="#B9B7B2" text-anchor="middle">{en}</text></g>'
    return g


def cu_money(t=0.0, piles=0.0, labels=0.0, move=0.0):
    """أعلى الطاولة: نقود قليلة تُقسَّم إلى أربع كومات بأسماء الفواتير ومبالغها."""
    b = base() + f'<rect x="160" y="80" width="1600" height="920" rx="30" fill="#0E0E11" stroke="{LN}" stroke-width="3"/>'
    names = [("أجرة المواصلات", "Transport", "$40"), ("الطعام", "Food", "$150"), ("الإيجار", "Rent", "$600"), ("الهاتف", "Phone", "$ ؟")]
    notes = [[20, 20], [50, 50, 50], [100, 100, 100, 100, 100, 100], []]
    k = 0
    for i, ((nm, en, amt), ns) in enumerate(zip(names, notes)):
        px, py = 360 + i * 400, 560
        for j, v in enumerate(ns):
            sx, sy = 960 + (k % 4) * 30 - 60, 520 + (k // 4) * 24
            u = max(0.0, min(1.0, piles * 1.4 - k * 0.04))
            x, y = sx + (px - sx) * u, sy + (py - j * 16 - sy) * u
            b += f'<g transform="translate({x:.0f},{y:.0f}) rotate({-8 + 6 * ((k * 37) % 5)})">{banknote(v, 1.2)}</g>'
            k += 1
        if not ns:                                   # كومة الهاتف فارغة
            b += f'<rect x="{px - 130}" y="{py - 60}" width="260" height="120" rx="8" fill="none" stroke="#5A5854" stroke-width="3" stroke-dasharray="12 10"/>'
        if labels > 0:
            o = max(0.0, min(1.0, labels * 4 - i))
            b += f'<text x="{px}" y="{py + 140}" font-family="DejaVu Sans" font-weight="bold" font-size="36" fill="{LN}" text-anchor="middle" direction="rtl" opacity="{o:.2f}">{nm}</text>'
            b += f'<text x="{px}" y="{py + 182}" font-family="DejaVu Sans" font-style="italic" font-size="28" fill="#B9B7B2" text-anchor="middle" opacity="{o:.2f}">{en}</text>'
            b += f'<text x="{px}" y="{py + 240}" font-family="DejaVu Sans" font-weight="bold" font-size="44" fill="{LN}" text-anchor="middle" opacity="{o:.2f}">{amt}</text>'
    return b


def cu_notebook(t=0.0, rows=None, prog=1.0, title="ميزانية الشهر"):
    """دفتر حسابات أبيض على خلفية سوداء، تُكتب سطوره تدريجياً."""
    rows = rows or []
    b = base() + f'<g transform="rotate(-3 960 540)"><rect x="460" y="90" width="1000" height="900" rx="10" fill="#F1F0EC" stroke="{INK}" stroke-width="4"/>'
    for i in range(16):
        b += f'<circle cx="490" cy="{130 + i * 54}" r="9" fill="#0A0A0C"/>'
        b += f'<path d="M520,{200 + i * 46} L1420,{200 + i * 46}" stroke="#C7C5BF" stroke-width="2"/>'
    b += f'<text x="1400" y="170" font-family="DejaVu Sans" font-weight="bold" font-size="38" fill="#151517" text-anchor="start" direction="rtl">{title}</text>'
    for i, (a_, v) in enumerate(rows):
        o = max(0.0, min(1.0, prog * len(rows) - i))
        b += (f'<text x="1400" y="{238 + i * 92}" font-family="DejaVu Sans" font-size="32" fill="#151517" text-anchor="start" direction="rtl" opacity="{o:.2f}">{a_}</text>'
              f'<text x="560" y="{238 + i * 92}" font-family="DejaVu Sans" font-weight="bold" font-size="40" fill="#151517" opacity="{o:.2f}">{v}</text>')
    return b + "</g>"


def cu_watch(t=0.0, hh=9, mm=0, shake=0.0):
    """ساعة يد قديمة على المعصم، عقرب الثواني يدور."""
    b = base() + f'<path d="M0,620 C400,560 1400,560 1920,640 L1920,900 C1400,820 400,820 0,880Z" fill="{WHITE}" stroke="{INK}" stroke-width="4"/>'
    x, y = 960 + shake * math.sin(t * 40), 640
    b += R(x - 90, 380, 180, 520, 1, 3, "#1A1A1E", 20)
    b += f'<circle cx="{x}" cy="{y}" r="170" fill="#F1F0EC" stroke="{INK}" stroke-width="10"/>'
    for i in range(12):
        a = math.radians(i * 30)
        b += f'<path d="M{x + 140 * math.sin(a):.1f},{y - 140 * math.cos(a):.1f} L{x + 158 * math.sin(a):.1f},{y - 158 * math.cos(a):.1f}" stroke="#151517" stroke-width="6"/>'
    sec = (t * 6) % 360
    for ang, ln_, w_ in ((hh % 12 * 30 + mm * 0.5, 80, 12), (mm * 6, 125, 8), (sec, 140, 3)):
        a = math.radians(ang)
        b += f'<path d="M{x},{y} L{x + ln_ * math.sin(a):.1f},{y - ln_ * math.cos(a):.1f}" stroke="#151517" stroke-width="{w_}" stroke-linecap="round"/>'
    return b + f'<circle cx="{x}" cy="{y}" r="12" fill="#151517"/>'


def cu_map(t=0.0, trace=0.0):
    """خريطة ورقية مطبوعة قديمة بين يدين، وإصبع يتبع مساراً خاطئاً."""
    b = base() + f'<path d="M300,140 L1620,180 L1640,960 L280,930Z" fill="#E9E7E1" stroke="{INK}" stroke-width="4"/>'
    for i in range(10):
        b += f'<path d="M{320 + i * 132},160 L{300 + i * 134},940" stroke="#B9B7B2" stroke-width="{6 if i % 3 == 0 else 2}"/>'
    for j in range(7):
        b += f'<path d="M300,{240 + j * 110} L1630,{260 + j * 110}" stroke="#B9B7B2" stroke-width="{6 if j % 2 == 0 else 2}"/>'
    b += f'<path d="M760,180 L760,940" stroke="#B9B7B2" stroke-width="2" stroke-dasharray="10 10"/>'
    b += f'<circle cx="1300" cy="420" r="28" fill="none" stroke="#151517" stroke-width="5"/><text x="1300" y="380" font-family="DejaVu Sans" font-size="30" fill="#151517" text-anchor="middle" direction="rtl">مبنى الواحة · Oasis</text>'
    px, py = 500 + 700 * trace, 820 - 300 * trace + 120 * math.sin(trace * 6)
    b += f'<path d="M500,820 Q{(500 + px) / 2},{(820 + py) / 2 - 80} {px:.0f},{py:.0f}" fill="none" stroke="#151517" stroke-width="4" stroke-dasharray="14 10"/>'
    b += f'<path d="M{px:.0f},{py:.0f} l-10,190 l70,0 l-30,-190Z" fill="{WHITE}" stroke="{INK}" stroke-width="3"/>'
    b += f'<ellipse cx="{px + 6:.0f}" cy="{py + 8:.0f}" rx="22" ry="28" fill="{WHITE}" stroke="{INK}" stroke-width="3"/>'
    for side in (0, 1):
        x0 = 220 if side == 0 else 1700
        b += f'<ellipse cx="{x0}" cy="560" rx="90" ry="130" fill="{WHITE}" stroke="{INK}" stroke-width="4"/>'
    return b


def cu_photo(t=0.0, op=1.0):
    """صورة قديمة على شاشة الهاتف: رصّوص وغُصين شابّان في أول يوم عمل، أمام مبنى."""
    import people as PP
    ph = (f'<rect x="560" y="60" width="800" height="960" rx="70" fill="#1B1B1F" stroke="{LN}" stroke-width="6"/>'
          f'<rect x="584" y="84" width="752" height="912" rx="50" fill="#D8D6D0" opacity="{op:.2f}"/>')
    inner = R(600, 300, 720, 520, 0.0, 0)
    pr = PP.place(PP.draw("R", PP.P(face="smile", hands=[(-34, -250), (40, -250)], look=(0.6, 0))), 860, 960, 0.95)
    pg = PP.place(PP.draw("G", PP.P(face="smile", hands=[(30, -360), (36, -240)], look=(-0.2, 0))), 1080, 960, 0.95)
    bld = "".join(f'<rect x="{620 + i * 140}" y="{200 + (i % 2) * 60}" width="110" height="700" fill="#B9B7B2" stroke="#8A8884" stroke-width="2"/>' for i in range(5))
    crack = PP.line("M700,180 L820,300 L760,420 M820,300 L980,260 L1120,360 M980,260 L940,120", 3, "#F3F2EE", 0.8)
    return base() + ph + f'<clipPath id="phc"><rect x="584" y="84" width="752" height="912" rx="50"/></clipPath><g clip-path="url(#phc)" opacity="{op:.2f}">{bld}{pr}{pg}</g>' + crack
