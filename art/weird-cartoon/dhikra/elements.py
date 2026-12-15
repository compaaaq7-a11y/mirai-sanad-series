"""عناصر حلقة «المدينة التي تسرق الذكريات»: غابة الفجر، مدينة الجذع، الحارس، أهل المدينة،
قوارير الذكريات، الورقة المرسومة، غرفة الرسوم، الباب النابض."""
import math, random, sys
sys.path.insert(0, "/home/user/mirai-sanad-series/art/weird-cartoon/duo")
from chars import *
from cats import UID

W, H = 1920, 1080
GROUND = 900
# غابة الفجر الضبابية (خضراء-تركوازية — مختلفة عن ليل «العشّ» الأزرق)
DAWN, DAWN2, DAWN3 = "#2E5B5A", "#5E8F86", "#E8C9A0"
TREE, TREE2 = "#24423F", "#37625B"
MOSS = "#7FB58A"
# مدينة الجذع (خشب عسلي من الداخل)
WOOD, WOOD_D, WOOD_L = "#7A4A2E", "#4E2D1B", "#A86E45"
HONEY = "#FFC85A"
GLASS = "#CFEFF2"
HEART, HEART_D = "#D9465F", "#8E2338"
PAPER = "#F2E6C9"


def place(s, x, y, k=1.0, flip=False, rot=0.0):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-k if flip else k},{k})">{s}</g>'


# ------------------------------------------------------------------ غابة الفجر
def trunk_tree(x, y, h, w, col, seed=0):
    r = random.Random(seed)
    d = (f"M{x - w / 2},{y} C{x - w / 2 + r.uniform(-8, 8)},{y - h * 0.5} {x - w * 0.4},{y - h * 0.8} {x - w * 0.35},{y - h} "
         f"L{x + w * 0.35},{y - h} C{x + w * 0.4},{y - h * 0.8} {x + w / 2 + r.uniform(-8, 8)},{y - h * 0.5} {x + w / 2},{y}Z")
    return f'<path d="{d}" fill="{col}"/>'


def moon_phase(x, y, r, ph, dark):
    """قمر بطور ph (0 محاق … 1 بدر): دائرة مضيئة يغطّيها ظلّ مُزاح. نفس الدالة للسماء ولرسوم الغرفة."""
    b = f'<circle cx="{x}" cy="{y}" r="{r}" fill="{CREAM}" stroke="{INK}" stroke-width="{max(1.5, r / 12):.1f}"/>'
    if ph < 1:
        UID[0] += 1
        b += (f'<clipPath id="mp{UID[0]}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>'
              f'<circle cx="{x - 2 * r * ph:.1f}" cy="{y}" r="{r}" fill="{dark}" clip-path="url(#mp{UID[0]})"/>')
    return b


TODAY = 0.45            # طور قمر الليلة (يظهر في سماء الفجر وتحت آخر رسم)


def dawn_forest(t=0.0, moon=True):
    r = random.Random(5)
    b = f'<defs><linearGradient id="dawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{DAWN}"/>' \
        f'<stop offset="0.75" stop-color="{DAWN2}"/><stop offset="1" stop-color="{DAWN3}"/></linearGradient></defs>'
    b += f'<rect width="{W}" height="{H}" fill="url(#dawn)"/>'
    for i in range(16):                                   # جذوع بعيدة
        b += trunk_tree(r.randint(0, W), GROUND - 40, 900, r.randint(40, 80), "#4F7F77", seed=i)
    b += f'<rect y="{GROUND - 260}" width="{W}" height="260" fill="{DAWN3}" opacity="0.28"/>'
    if moon:                                              # قمر الفجر في فجوة بين الجذوع
        b += f'<circle cx="1560" cy="170" r="74" fill="{CREAM}" opacity="0.12"/>' + moon_phase(1560, 170, 50, TODAY, DAWN)
    for i, x in enumerate((60, 290, 520, 750, 980, 1210, 1790)):   # جذوع قريبة
        b += trunk_tree(x + r.randint(-30, 30), GROUND + 10, 1000, r.randint(90, 130), TREE2, seed=40 + i)
    b += f'<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#2F4A3A"/>' + line(f"M0,{GROUND} H{W}", 4)
    for i in range(30):                                   # طحالب وعشب
        x = r.randint(0, W)
        b += line(f"M{x},{GROUND + 4} q4,-16 10,-20 M{x + 8},{GROUND + 4} q2,-12 -4,-18", 3, MOSS)
    for i in range(24):                                   # غبار ضوء الفجر
        x, y = r.randint(0, W), r.randint(200, 860)
        b += f'<circle cx="{x + 8 * math.sin(t + i):.0f}" cy="{y}" r="{r.choice((2, 3, 4))}" fill="{DAWN3}" opacity="{r.uniform(.3, .7):.2f}"/>'
    return b


def note(k=1.0, fade=0.0):
    """ورقة صغيرة مثبّتة بشوكة — رسم بقلم رصّوص (بلا حروف): رصّوص يضع جناحه على منقاره «شششش»
    وأمامه ظلّ طويل بعلامة سؤال يتحوّل إلى نغمة (= إذا سألك بلحنه عن اسمك فلا تُجب)."""
    b = shape("M-70,-90 L66,-96 L74,84 L-64,92Z", PAPER, 3)
    b += line("M-40,-92 l4,14 M30,-94 l-2,12", 1.2, "#C9B58C")
    b += f'<circle cx="0" cy="-90" r="7" fill="{SAGE}" stroke="{INK}" stroke-width="2"/>'
    op = 1 - fade
    g = ""
    g += line("M-36,10 q-16,-40 10,-58 q30,-14 40,18 q8,30 -20,42 q-22,6 -30,-2Z", 3, PENCIL)     # رأس رصّوص
    g += line("M10,-10 q30,-8 38,6 q-16,6 -36,4", 3, PENCIL)                                     # منقار
    g += line("M-30,30 q20,-18 36,-26", 4, PENCIL)                                              # جناح على المنقار
    g += line("M-16,-24 a6,6 0 1,0 0.1,0", 3, PENCIL)
    g += line("M30,56 q8,-18 18,-8 q6,10 -4,16 M44,66 v4", 3, PENCIL)                            # علامة سؤال صغيرة = النداء
    g += line("M-50,60 h36 M-46,70 l28,-20 M-18,70 l-28,-20", 3, "#C2324E")                     # ✗ (لا تُجب)
    b += f'<g opacity="{op:.2f}">{g}</g>'
    return place(b, 0, 0, k)


def tune_notes(x, y, k=1.0, col=CREAM, n=3, t=0.0):
    """نغمات مرسومة (أشكال لا حروف) = اللحن الذي يناديه."""
    b = ""
    for i in range(n):
        xx, yy = x + i * 46 * k, y - i * 30 * k + 6 * math.sin(t * 3 + i)
        b += f'<ellipse cx="{xx:.0f}" cy="{yy:.0f}" rx="{11 * k:.0f}" ry="{8 * k:.0f}" fill="{col}" stroke="{INK}" stroke-width="2" transform="rotate(-20 {xx:.0f} {yy:.0f})"/>'
        b += line(f"M{xx + 10 * k:.0f},{yy:.0f} v{-34 * k:.0f} q10,6 14,16", 3, col)
    return b


# ------------------------------------------------------------------ قوارير الذكريات
JARS = {
    "laugh": ("#FFB4C8", "ضحكة أم"), "rain": ("#9CC7F0", "يوم ممطر"), "friend": ("#B9E6A8", "وجه صديق"),
    "chick": ("#FFE08A", "فرخ يرسم عصفوراً بالفحم"), "empty": (GLASS, "فارغة"), "duo": ("#E8C9FF", "رصّوص يسلّم غُصين ذكرى"),
}


def memory(kind, t=0.0, act=0.0):
    """المشهد الصغير المتحرّك داخل القارورة (بإحداثيات القارورة: المركز 0,-60)."""
    b = ""
    if kind == "laugh":                                   # منقار أم يضحك
        b += shape("M-30,-70 q30,-30 60,0 q-30,22 -60,0Z", "#F59A52", 2.4) + line("M-26,-68 q26,16 52,0", 2)
        b += f'<circle cx="-14" cy="-86" r="5" fill="{INK}"/>'
        for i in range(3):
            b += line(f"M{28 + i * 6},{-92 - i * 8 + 3 * math.sin(t * 8)} q6,-4 10,0", 2)
    elif kind == "rain":
        b += shape(blob(0, -92, 30, 14, seed=2, amp=.1), "#6E8FB0", 2.4)
        for i in range(5):
            yy = -76 + ((t * 60 + i * 13) % 40)
            b += line(f"M{-20 + i * 10},{yy:.0f} l-3,8", 2, "#2E5A8A")
    elif kind == "friend":
        b += shape(blob(0, -64, 24, 26, seed=6, amp=.05), "#7FC46A", 2.4)
        b += f'<circle cx="-8" cy="-68" r="4" fill="{INK}"/><circle cx="8" cy="-68" r="4" fill="{INK}"/>' + line("M-10,-54 q10,8 20,0", 2)
    elif kind == "chick":                                 # فرخ صغير يرسم عصفوراً بالفحم
        b += shape(blob(-12, -52, 16, 15, seed=9, amp=.05), "#FFD66B", 2.2) + f'<circle cx="-8" cy="-56" r="3" fill="{INK}"/>'
        b += shape("M2,-54 l10,2 l-10,4Z", "#F59A52", 1.6)
        b += line("M4,-44 l14,-18", 4, "#2A2A2A")
        k = 1 + 0.5 * act
        g = line("M0,0 q14,-12 26,0 q-6,12 -20,8 M20,-2 l8,-2", 2.2 / k, "#2A2A2A") + f'<circle cx="16" cy="-3" r="{1.6 / k:.1f}" fill="#2A2A2A"/>'
        if act > 0.4:                                     # يلتفت ويضع جناحه على الزجاج
            g += line(f"M14,6 L{14 + 14 * act:.1f},{-4 - 4 * act:.1f}", 2.4 / k, "#2A2A2A")
        b += place(g, 10 + 8 * act, -92 + 10 * act, k)
    elif kind == "duo":                                   # رصّوص الصغير يسلّم غُصين قارورة ويضع جناحه على منقاره
        b += shape(blob(-18, -64, 15, 16, seed=3, amp=.04), BIRD, 2.2) + shape("M-8,-66 q12,-6 18,2 q-8,4 -18,2Z", BEAK, 1.6)
        b += line("M18,-40 v-36", 6, TWIG) + shape(blob(18, -82, 8, 9, seed=5, amp=.04), TWIG, 2) + f'<circle cx="19" cy="-82" r="4" fill="{CREAM}"/>'
        b += shape("M-2,-56 h8 v10 h-8Z", GLASS, 1.4)
        b += line(f"M-28,-56 Q{-20 + 8 * act:.1f},{-60 - 10 * act:.1f} {-12 + 8 * act:.1f},{-60 - 6 * act:.1f}", 3, BIRD_D)   # جناح يرتفع إلى المنقار
    return b


def jar(kind="empty", t=0.0, glow=1.0, k=1.0, lid=True, act=0.0, rot=0.0):
    col = JARS[kind][0]
    UID[0] += 1
    cid = f"jar{UID[0]}"
    body = "M-38,-110 Q-46,-104 -46,-90 L-46,-12 Q-46,0 -34,0 L34,0 Q46,0 46,-12 L46,-90 Q46,-104 38,-110Z"
    b = f'<ellipse cx="0" cy="-50" rx="{70 * glow:.0f}" ry="{70 * glow:.0f}" fill="{col}" opacity="{0.22 * glow:.2f}"/>' if kind != "empty" else ""
    b += f'<clipPath id="{cid}"><path d="{body}"/></clipPath>'
    b += f'<path d="{body}" fill="{col}" opacity="0.55"/>'
    b += f'<g clip-path="url(#{cid})">{memory(kind, t, act)}</g>'
    b += f'<path d="{body}" fill="none" stroke="{INK}" stroke-width="3.4"/>'
    b += line("M-34,-92 v60", 5, CREAM) .replace('stroke="', 'opacity="0.6" stroke="', 1)
    if lid:
        b += shape("M-34,-122 h68 v14 h-68Z", WOOD_L, 3) + line("M-28,-115 h56", 1.2, WOOD_D)
    return place(b, 0, 0, k, rot=rot)


# ------------------------------------------------------------------ أهل المدينة والحارس (يحتاجون موافقة)
def townsfolk(kind=0, t=0.0, smile=1.0, look=(0, 0)):
    """أهل المدينة: «بلّوطيون» بقبّعة بلّوط وابتسامة مرسومة ثابتة وعينين بلا بؤبؤ (نسوا أسماءهم)،
    وعلى صدر كلٍّ منهم بطاقة اسم فارغة."""
    cols = [("#C98B5A", "#7A4A2E"), ("#9FB874", "#5E7A3A"), ("#D7A3C8", "#8E5A7E"), ("#E3C27A", "#9A7A34"), ("#8FB7D6", "#4E7395"), ("#D98C6E", "#8E4A34")]
    c, cd = cols[kind % 6]
    bob = 3 * math.sin(t * 4 + kind)
    b = ""
    for sx in (-16, 16):                                  # ساقان قصيرتان
        b += line(f"M{sx},-30 q{sx * 0.2:.0f},16 {sx * 0.6:.0f},28", 6 + OUT, INK) + line(f"M{sx},-30 q{sx * 0.2:.0f},16 {sx * 0.6:.0f},28", 6, cd)
        b += shape(blob(sx * 0.6 + 4 * (1 if sx > 0 else -1), -2, 12, 6, seed=sx, amp=.04), INK, 2)
    b += shape(blob(0, -80 + bob, 46, 56, seed=30 + kind, amp=.05), c, 3.6)
    b += shape(f"M-50,{-112 + bob} Q0,{-170 + bob} 50,{-112 + bob} Q0,{-100 + bob} -50,{-112 + bob}Z", cd, 3.4)   # القبّعة
    b += line(f"M0,{-148 + bob} q4,-14 12,-18", 5, cd)
    for i in range(5):
        b += line(f"M{-36 + i * 18},{-118 + bob} l6,-10", 1.4, INK)
    for ex in (-16, 16):                                  # عينان فارغتان بلا بؤبؤ
        b += shape(blob(ex + look[0] * 3, -96 + bob, 9, 10, seed=ex, amp=.02, n=8), CREAM, 2.4)
    b += line(f"M-22,{-72 + bob} Q0,{-72 + 20 * smile + bob} 22,{-72 + bob}", 3.4)                                  # ابتسامة ثابتة
    b += line(f"M-24,{-74 + bob} l-4,-4 M24,{-74 + bob} l4,-4", 2.4)
    b += shape(f"M-14,{-52 + bob} h28 v18 h-28Z", PAPER, 2.2)                                                       # بطاقة اسم فارغة
    for sx in (-1, 1):                                    # ذراعان قصيرتان ثابتتان
        b += line(f"M{44 * sx},{-78 + bob} q{14 * sx},16 {8 * sx},34", 6 + OUT, INK) + line(f"M{44 * sx},{-78 + bob} q{14 * sx},16 {8 * sx},34", 6, cd)
    return b


def guard(t=0.0, arm=0.0, look=(0, 0), lid=0.4, smile=1.0, jar_kind="empty"):
    """الحارس: قفل عادي (جسم ذهبي وحلقة فولاذية فوقه)، فتحة المفتاح في وسطه يُطلّ منها بؤبؤ واحد،
    وابتسامة مخيطة، وساقان، ويد طويلة تمدّ قارورة فارغة (رسم الدخول = ذكرى واحدة)."""
    GOLD, GOLD_D, STEEL, STEEL_D = "#E0B43C", "#A97F1E", "#B9BCC8", "#7C8090"
    b = ""
    sway = 3 * math.sin(t * 2)
    for sx in (-44, 44):                                  # ساقان
        b += line(f"M{sx},-110 L{sx * 1.2},-6", 12 + OUT, INK) + line(f"M{sx},-110 L{sx * 1.2},-6", 12, GOLD_D)
        b += shape(blob(sx * 1.2 + (10 if sx > 0 else -10), -4, 24, 10, seed=sx, amp=.03), INK, 2)
    # الحلقة الفولاذية (U مقلوبة)
    sh = "M-78,-300 L-78,-380 Q-78,-470 0,-470 Q78,-470 78,-380 L78,-300"
    b += line(sh, 44 + OUT, INK) + line(sh, 44, STEEL) + line("M-66,-300 L-66,-376 Q-66,-452 0,-454", 4, "#E6E8F0")
    # جسم القفل
    b += shape("M-120,-310 Q-128,-310 -128,-296 L-128,-122 Q-128,-104 -110,-104 L110,-104 Q128,-104 128,-122 L128,-296 Q128,-310 114,-310Z", GOLD, 5)
    b += line("M-112,-290 h224 M-112,-124 h224", 3, GOLD_D)
    b += line("M-104,-280 v140", 8, "#F6D878")
    for (rx, ry) in ((-104, -296), (104, -296), (-104, -118), (104, -118)):
        b += f'<circle cx="{rx}" cy="{ry}" r="5" fill="{GOLD_D}" stroke="{INK}" stroke-width="1.6"/>'
    # فتحة المفتاح = الوجه: دائرة فيها عين، وتحتها شقّ
    b += shape("M0,-282 a34,34 0 1,1 -0.1,0Z", INK, 2) + shape("M-14,-220 L-26,-160 L26,-160 L14,-220Z", INK, 2)
    b += shape(blob(0, -248, 24, 24, seed=3, amp=.02), CREAM, 2) + f'<circle cx="{look[0] * 9:.1f}" cy="{-246 + look[1] * 7:.1f}" r="10" fill="{INK}"/>'
    if lid:
        b += f'<path d="M-25,-273 h50 v{48 * lid:.0f} h-50Z" fill="{GOLD}" stroke="{INK}" stroke-width="2"/>'
    # ابتسامة مخيطة على جانبي الشقّ
    for sx in (-1, 1):
        b += line(f"M{sx * 34},-176 Q{sx * 70},{-176 + 18 * smile:.0f} {sx * 100},-186", 3.4)
        for i in range(3):
            x = sx * (46 + i * 18)
            b += line(f"M{x},-188 v18", 1.8)
    # اليد الطويلة تمدّ القارورة، والأخرى على الجانب
    hx, hy = 200 + 40 * arm, -200 + 40 * arm + sway
    b += line(f"M124,-220 Q{(124 + hx) / 2:.0f},-130 {hx:.0f},{hy:.0f}", 10 + OUT, INK) + line(f"M124,-220 Q{(124 + hx) / 2:.0f},-130 {hx:.0f},{hy:.0f}", 10, GOLD_D)
    b += place(jar(jar_kind, t, k=0.7), hx, hy + 40)
    b += shape(blob(hx, hy, 16, 14, seed=2, amp=.05), GOLD, 3)
    b += line("M-124,-220 Q-170,-160 -150,-110", 10 + OUT, INK) + line("M-124,-220 Q-170,-160 -150,-110", 10, GOLD_D)
    b += shape(blob(-150, -108, 15, 13, seed=5, amp=.05), GOLD, 3)
    return b


def crowd(x0, x1, y, rows=3, t=0.0, seed=1, look=(0, 0), k=0.8, shade=WOOD_D):
    """مجاميع من أهل المدينة يشاهدون: صفوف، الخلفيّ أصغر وأغمق."""
    r = random.Random(seed)
    b = ""
    for row in range(rows - 1, -1, -1):
        kk = k * (1 - 0.16 * row)
        yy = y - row * 70 * k
        n = int((x1 - x0) / (95 * kk))
        g = ""
        for i in range(n):
            x = x0 + (i + 0.5) * (x1 - x0) / n + r.uniform(-14, 14)
            g += place(townsfolk(r.randint(0, 5), t + r.random() * 6, look=look), x, yy, kk * r.uniform(0.9, 1.08))
        b += g
    return b


# ------------------------------------------------------------------ مدينة الجذع
def city_outside(t=0.0):
    """جذع هائل بنوافذ مضاءة وبوابة مقوّسة، في غابة الفجر."""
    b = dawn_forest(t)
    b += shape(f"M560,{GROUND} C600,600 520,300 600,-20 L1340,-20 C1420,300 1320,600 1380,{GROUND}Z", WOOD, 5)
    for i in range(14):
        x = 600 + i * 55
        b += line(f"M{x},-10 q{(-1) ** i * 20},{300} {(-1) ** i * 10},{GROUND - 40}", 2, WOOD_D)
    r = random.Random(3)
    for i in range(16):                                   # نوافذ كالعيون المضيئة
        x, y = r.randint(640, 1280), r.randint(80, 600)
        fl = 0.85 + 0.15 * math.sin(t * 5 + i)
        b += shape(blob(x, y, 18, 24, seed=i, amp=.06, n=8), HONEY, 2.6).replace(f'fill="{HONEY}"', f'fill="{HONEY}" fill-opacity="{fl:.2f}"')
        b += line(f"M{x - 18},{y} h36", 1.6, WOOD_D)
    b += shape(f"M820,{GROUND} L820,660 Q960,520 1100,660 L1100,{GROUND}Z", "#2A170E", 4)                     # البوابة
    b += f'<path d="M820,{GROUND} L820,660 Q960,520 1100,660 L1100,{GROUND}Z" fill="{HONEY}" opacity="0.18"/>'
    for i in range(7):
        a = math.pi * (0.1 + i * 0.13)
        b += line(f"M{960 - 160 * math.cos(a):.0f},{680 - 130 * math.sin(a):.0f} l{-22 * math.cos(a):.0f},{-22 * math.sin(a):.0f}", 6, WOOD_L)
    return b


def city_inside(t=0.0):
    """داخل الجذع: سوق بطبقات حلقية من الخشب، رفوف وقوارير مضيئة، فوانيس."""
    b = f'<rect width="{W}" height="{H}" fill="{WOOD_D}"/>'
    for i in range(9):                                    # حلقات الجذع (عمر الشجرة) في الخلفية
        b += f'<ellipse cx="960" cy="420" rx="{1100 - i * 110}" ry="{760 - i * 80}" fill="none" stroke="{WOOD if i % 2 else WOOD_L}" stroke-width="{24 - i}" opacity="0.5"/>'
    for (x, y) in ((300, 160), (960, 90), (1620, 170)):    # فوانيس
        sw = 6 * math.sin(t * 2 + x)
        b += line(f"M{x},0 L{x + sw:.0f},{y - 30}", 2)
        b += f'<circle cx="{x + sw:.0f}" cy="{y}" r="80" fill="{HONEY}" opacity="0.15"/>' + shape(blob(x + sw, y, 22, 28, seed=x, amp=.04), HONEY, 3)
    b += f'<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="{WOOD}"/>' + line(f"M0,{GROUND} H{W}", 4)
    for i in range(12):
        b += line(f"M{i * 170},{GROUND + 20} h120 M{i * 170 + 60},{GROUND + 70} h120", 2, WOOD_D)
    return b


def shelf(x, y, kinds, t=0.0, k=1.0):
    b = shape(f"M{x - 20},{y} h{len(kinds) * 120 + 40} v22 h{-(len(kinds) * 120 + 40)}Z", WOOD_L, 3)
    for i, kd in enumerate(kinds):
        if kd:
            b += place(jar(kd, t + i, k=0.8 * k), x + 60 + i * 120, y)
    return b


# ------------------------------------------------------------------ غرفة القلب
DRAW_X = [200, 440, 680, 1240, 1480, 1720]
DRAW_Y = [250, 330, 250, 330, 250, 330]
PHASES = [0.05, 0.2, 0.9, 0.7, 0.3, TODAY]


def heart_room(t=0.0, squeeze=0.0, pulse_rate=1.1, glow=0.0):
    """قلب الشجرة: جدران تنضغط، رسوم قديمة لشخصيتين تشبهانهما، تحت كلٍّ منها «تاريخ» = طور القمر،
    وآخرها طور قمر الليلة (TODAY). وفي الوسط بابٌ ينبض كالقلب."""
    pulse = (0.5 + 0.5 * math.sin(t * 2 * math.pi * pulse_rate)) ** 6
    b = f'<rect width="{W}" height="{H}" fill="#24080F"/>'
    inset = 170 * squeeze
    b += shape(f"M{inset},{inset * 0.6} L{W - inset},{inset * 0.6} L{W - inset},{H} L{inset},{H}Z", "#5A2230", 6)
    for i in range(10):                                   # عروق على الجدران
        x = inset + 120 + i * (W - 2 * inset - 240) / 9
        b += line(f"M{x:.0f},{inset * 0.6:.0f} q30,200 -20,400 q-30,200 10,{H - 400:.0f}", 3, HEART_D)
    for i in range(6):
        x = DRAW_X[i] + (inset * 0.8 if DRAW_X[i] < 960 else -inset * 0.8)
        y = DRAW_Y[i] + inset * 0.3 + 3 * squeeze * math.sin(t * 20 + i)
        b += shape(f"M{x - 90:.0f},{y - 110:.0f} h180 v200 h-180Z", PAPER, 3)
        b += line(f"M{x - 50:.0f},{y + 20:.0f} q-10,-50 20,-60 q26,0 20,34 q-6,26 -40,26Z M{x - 4:.0f},{y - 12:.0f} q20,-4 28,6", 2.6, PENCIL)
        b += line(f"M{x + 46:.0f},{y + 50:.0f} v-80 M{x + 46:.0f},{y - 40:.0f} a12,14 0 1,1 0.1,0", 3, "#6B3E2A")
        b += moon_phase(round(x), round(y + 70), 14, PHASES[i], PAPER)
    s = 1 + 0.05 * pulse
    door = "M-120,0 L-120,-260 Q-120,-340 0,-360 Q120,-340 120,-260 L120,0Z"
    b += f'<ellipse cx="960" cy="{GROUND - 180}" rx="{220 * s:.0f}" ry="{260 * s:.0f}" fill="{HEART}" opacity="{0.15 + 0.25 * pulse + 0.2 * glow:.2f}"/>'
    g = shape(door, HEART, 5)
    for d in ("M-90,-40 q40,-80 -10,-160 q-20,-60 40,-120", "M80,-20 q-50,-90 0,-170 q30,-50 -20,-110", "M-20,-10 q20,-120 10,-300"):
        g += line(d, 4, HEART_D)
    g += shape(blob(70, -150, 14, 14, seed=4, amp=.02), "#F2C14E", 3)
    b += place(g, 960, GROUND, s)
    b += f'<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#2A0E16"/>' + line(f"M0,{GROUND} H{W}", 4)
    return b


def cage_drawing(k, x, y, s=1.0):
    """رسم يظهر وحده على الجدار بخطّ قلم رصّوص: غُصين داخل قفص (k = نسبة الظهور)."""
    paths = ["M0,0 v-160 M0,-160 a16,18 0 1,1 0.1,0 M-4,-178 a3,3 0 1,1 0.1,0 M0,-196 v-20 l-16,-14 M0,-214 l14,-20 M-16,-230 q-10,-8 -18,0 M14,-234 q6,-12 14,-6",   # غُصين
             "M-30,-90 l-24,-20 M30,-90 l24,-24 M-10,0 l-16,30 M10,0 l16,30",
             "M-90,40 Q-90,-260 0,-270 Q90,-260 90,40 Z",                                          # القفص
             "M-60,40 V-210 M-30,40 V-250 M30,40 V-250 M60,40 V-210 M0,-270 v-30 a14,14 0 1,1 0.1,0"]
    b = ""
    for i, d in enumerate(paths):
        u = max(0.0, min(1.0, k * len(paths) - i))
        if u > 0:
            col = "#7A4A2E" if i < 2 else PENCIL
            b += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="8" stroke-linecap="round" pathLength="100" stroke-dasharray="{100 * u:.1f} 100"/>'
    return place(b, x, y, s)


def drawn_door(k=1.0, x=0, y=0, glow=0.0):
    """الباب الذي يرسمه رصّوص بالقلم على الجدار (خطّ مضيء يتقدّم بنسبة k)."""
    d = "M-110,0 L-110,-250 Q-110,-320 0,-330 Q110,-320 110,-250 L110,0"
    L = 1100
    fill = f'<path d="{d}Z" fill="{HONEY}" opacity="{0.85 * glow:.2f}"/>' if glow > 0 else ""
    return place(fill + f'<path d="{d}" fill="none" stroke="{HONEY}" stroke-width="16" opacity="0.35" stroke-dasharray="{L * k:.0f} {L}"/>'
                 f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="7" stroke-linecap="round" stroke-dasharray="{L * k:.0f} {L}"/>', x, y)
