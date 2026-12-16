"""«الهاتف» — فيلم درامي قصير للكبار (4:50)، دمى بشرية بيضاء في مدينة سوداء.
python3 render.py --still 1,9,30 | --frames A B | --check"""
import math, sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people as PP
from people import draw, place, walk, subtitle, subtitle_en, phone, phone_in_hand, SK, LAST, INK, WHITE
import city as C
import places as PL

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/hatif"
W, H, FPS, DUR = 1920, 1080, 30, 290.0
FY = 960


def sm(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (tuple, list)):
        return type(a)(lerp(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


def kf(t, keys, ease=True):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            return lerp(v0, v1, sm(u) if ease else u)
    return keys[-1][1]


def rng(t, a, b):
    return sm((t - a) / (b - a))


def pulse(t, a, b):
    return math.sin(math.pi * (t - a) / (b - a)) if a < t < b else 0.0


def P(*ws, **kw):
    d = {}
    for w in ws:
        d.update(w)
    d.update(kw)
    return PP.P(d)


# ------------------------------------------------------------------ الحوار (ترجمة سينمائية بلا أصوات)
SUB = [
    (16.0, 18.6, "R", "…لا. ليس اليوم.", "No… not today."),
    (32.0, 35.6, "R", "ألو؟… ألو؟", "Hello?… Hello?"),
    (41.4, 44.6, "R", "عفواً… كم الساعة؟", "Excuse me… what time is it?"),
    (49.2, 54.2, "R", "هاتفي مات، والمقابلة اليوم. لا أستطيع شراء هاتف جديد.", "My phone died, and the interview is today. I can't afford a new phone."),
    (55.2, 59.2, "G", "لا تشترِ أول شيء تراه. سنجد حلاً.", "Don't buy the first thing you see. We'll find a way."),
    (69.6, 73.8, "T", "الإصلاح مكلف… وقد لا ينجح.", "Repairs are expensive… and it might not work."),
    (83.0, 87.4, "T", "يمكنني إصلاحه، لكنك قد تدفع أكثر من قيمته.", "I can fix it, but you might pay more than it's worth."),
    (88.6, 93.0, "R", "كل شيء أملكه تقريباً موجود داخله.", "Almost everything I own is inside it."),
    (110.0, 112.8, "R", "أستطيع أن أقترض من…", "I could borrow from…"),
    (113.2, 118.6, "G", "الهاتف مهم، لكنه ليس أهم من أن نخسر الشهر كله.", "The phone matters, but not more than losing the whole month."),
    (160.6, 165.0, "VM", "رسالة صوتية، 9:52 ص: «تمّ تأجيل مقابلتك… اتصل بنا لتحديد موعد جديد.»", "Voicemail, 9:52 AM: “Your interview has been postponed… please call us to reschedule.”"),
    (179.6, 182.8, "R", "سأبدو كأنني فشلت.", "I'll look like I failed."),
    (183.6, 189.6, "G", "الفشل ليس أن تشتري الأرخص. الفشل أن تشتري ما لا تستطيع دفعه.", "Failure isn't buying the cheaper one. Failure is buying what you can't pay for."),
    (193.0, 195.6, "R", "…هل يمكنني تجربته؟", "…Can I try it?"),
    (203.6, 208.8, "T", "أشتري القديم كقطع غيار، وأخفّض لك سعر المستعمل قليلاً.", "I'll buy your old one for parts, and lower the used one's price a little."),
    (243.6, 249.0, "R", "تعطّل هاتفي وفاتني الموعد. أعتذر… أحتاج هذه الفرصة.", "My phone broke and I missed the appointment. I'm sorry… I need this chance."),
    (250.0, 255.0, "EMP", "«يمكن إعادة جدولة المقابلة غداً في التاسعة. احضر في الوقت المحدد.»", "“We can reschedule the interview for tomorrow at nine. Be on time.”"),
    (276.4, 279.0, "R", "ألو… نعم، أنا في الطريق.", "Hello… yes, I'm on my way."),
]


def talk(t, who):
    for a, b, w, *_ in SUB:
        if w == who and a + 0.1 <= t < b - 0.3:
            return 0.3 + 0.6 * abs(math.sin(t * 12))
    return 0.0


def man(x, pose, t, k=1.0, flip=False, y=FY, op=1.0):
    pose = P(pose, talk=talk(t, "R")) if "talk" not in pose else pose
    g = place(draw("R", pose, t), x, y, k, flip)
    return g if op >= 1 else f'<g opacity="{op:.2f}">{g}</g>'


def woman(x, pose, t, k=0.97, flip=False, y=FY):
    pose = P(pose, talk=talk(t, "G")) if "talk" not in pose else pose
    return place(draw("G", pose, t), x, y, k, flip)


def tech(x, pose, t, k=1.0, flip=True, y=FY):
    pose = P(pose, talk=talk(t, "T")) if "talk" not in pose else pose
    return place(draw("T", pose, t), x, y, k, flip)


def ghost(x, who, t, seed=0, k=0.95, flip=False):
    """راكب منشغل بهاتفه: دمية باهتة، رأس منحنٍ وشاشة مضيئة."""
    pose = P(face="neutral", look=(0.3, 1), nod=14, phone="near", screen=0.9, cracked=False, hands=[(-30, -250), (80, -390)],
             blink=1.0 if (t * 0.7 + seed) % 4 < 0.12 else 0.0)
    return f'<g opacity="0.55">{place(draw(who, pose, t), x, FY, k, flip)}</g>' + C.glow(x + (-1 if flip else 1) * 80 * k, FY - 430 * k, 60, 40, 0.18)


# وضعيات ثابتة
R_HANG = dict(hands=[(-34, -250), (40, -250)])
G_HOLD = dict(hands=[(30, -360), (36, -240)])
R_PHONE = dict(phone="near", hands=[(-30, -250), (84, -392)], look=(0.4, 0.9), nod=10)
G_PHONE = dict(phone="near", hands=[(30, -360), (80, -372)], look=(0.4, 0.9), nod=8, screen=0.9)
R_EAR = dict(phone="ear", hands=[(-30, -250), (40, -520)], look=(0.6, 0.1))
R_SIT = lambda seat: dict(dy=300 - seat, ankles=[(70, -12), (96, -12)], hands=[(40, -seat + 20), (70, -seat + 10)])
G_SIT = lambda seat: dict(dy=284 - seat, ankles=[(64, -12), (88, -12)], hands=[(40, -seat + 40), (64, -seat + 26)])


def mixpose(p0, p1, u):
    out = {}
    for k_ in set(p0) | set(p1):
        a_, b_ = p0.get(k_), p1.get(k_)
        if a_ is None or b_ is None or isinstance(a_, str):
            out[k_] = b_ if u > 0.5 else a_
        elif isinstance(a_, list):
            out[k_] = [lerp(x, y, u) for x, y in zip(a_, b_)]
        else:
            out[k_] = lerp(a_, b_, u)
    return out


def walker(t, keys, who, run=0.0, k=1.0, **kw):
    x = kf(t, keys, ease=False)
    moving = any(t0 <= t < t1 and v0 != v1 for (t0, v0), (t1, v1) in zip(keys, keys[1:]))
    pose = P(walk(x, who, run, k) if moving else {}, **kw)
    flip = keys[-1][1] < keys[0][1]
    return x, pose, flip


# ================================================================== ١) المدينة تستيقظ 0–30
def s1(t):
    if t < 4.0:
        return C.street(t) + C.finish()
    if t < 8.0:                                           # رصيف قطار مزدحم وقطار يمرّ
        b = PL.station(t)
        x = -2200 + (t - 4.0) * 1100
        tr = f'<rect x="{x:.0f}" y="300" width="2000" height="520" rx="40" fill="#0D0D10" stroke="{C.LN}" stroke-width="4"/>'
        for i in range(12):
            tr += f'<rect x="{x + 60 + i * 160:.0f}" y="380" width="110" height="150" rx="10" fill="#E8E6E0" opacity="0.8"/>'
        b += tr + C.glow(960, 460, 900, 80, 0.12)
        for i in range(5):
            b += ghost(260 + i * 330, "RG"[i % 2], t, i, 0.8, i % 2 == 1)
        return b + C.finish()
    b = C.apartment(t, 0.2 + 0.3 * rng(t, 8, 20))
    y = 930
    # الباب ينفتح على ضوء الممرّ
    if t > 24.0:
        op = rng(t, 24.0, 25.0)
        b += f'<rect x="150" y="280" width="{250 * op:.0f}" height="600" fill="#F3F2EE" opacity="0.9"/>' + C.glow(275, 580, 260, 320, 0.3 * op)
    if t < 19.5:
        sit = R_SIT(200)
        lit = 1.0 if t < 13.4 else 0.0
        dead = t >= 13.4
        press = pulse(t, 14.4, 14.8) + pulse(t, 15.4, 15.8) + pulse(t, 18.8, 19.2)
        face = "tired" if t < 12 else ("surprised" if t < 15 else "stress")
        pose = P(sit, R_PHONE, hands=[(30, -170), (90 - 4 * press, -300 - 6 * press)], screen=lit, dead=dead, face=face,
                 blink=1.0 if 9.0 < t < 9.3 else 0.0, nod=14, look=(0.4, 1))
        b += man(840, pose, t, 1.0, y=y)
    elif t < 23.0:
        up = rng(t, 19.5, 20.4)
        zipu = rng(t, 21.4, 22.6)
        pose = P(mixpose(R_SIT(200), dict(dy=0, ankles=[(-22, -12), (24, -12)], hands=[(-34, -250), (40, -250)]), up),
                 face="stress", look=(-0.6, 0), breath=1)
        if t > 20.4:
            pose["hands"] = [(-20, -260), (lerp(-10, 20, zipu), lerp(-300, -470, zipu))] if t > 21.4 else [(-34, -250), (-30, -300)]
        b += man(840, pose, t, 1.0, y=y, flip=t > 20.4)
    elif t < 27.0:
        x, pose, flip = walker(t, [(23.0, 840.0), (24.2, 420.0), (27.0, 420.0)], "R", 0.3, face="stress", look=(-0.6, 0))
        if t > 24.2:
            pose = P(face="stress", hands=[(-34, -250), (70, -420)], look=(-0.6, 0))
        b += man(x, pose, t, 1.0, y=y, flip=True, op=1 - rng(t, 26.0, 27.0))
    else:
        b = C.street(t)
        x, pose, flip = walker(t, [(27.0, 200.0), (30.0, 1100.0)], "R", 0.4, face="stress", look=(0.6, 0))
        b += man(x, pose, t, 1.0)
    # تنفّس متوتر
    return b + C.finish()


# ================================================================== ٢) اللحظة الخطأ 30–60
def s2(t):
    if t < 45.0:
        b = C.bus(t)
        if 38.0 <= t < 41.0:                      # اللوحة الإعلانية
            b += C.ad_board(960, 330, ["المقابلة: 10:30 — Interview", "مبنى الواحة، ط7 — Oasis Bldg, Fl. 7"])
        else:
            b += C.ad_board(1380, 70, ["المقابلة: 10:30 — Interview", "مبنى الواحة، ط7 — Oasis Bldg, Fl. 7"])
        sway = 6 * math.sin(t * 1.3)
        for i, (gx, gw) in enumerate(((330, "G"), (1240, "R"), (1500, "G"))):
            b += ghost(gx + sway, gw, t, i, 0.95, i == 2)
        if t < 36.0:
            pose = P(R_EAR, face="worried", hands=[(10, -560), (40, -520)], look=(0.6, 0.1))
        elif t < 41.0:
            pose = P(R_PHONE, face="stress", dead=True, hands=[(10, -560), (84, -392)])
        else:
            pose = P(face="worried", hands=[(10, -560), (110, -360)], look=(0.8, 0))
        b += man(860 + sway, pose, t, 1.02)
        if 36.0 <= t < 38.0:                      # لقطة قريبة: الشاشة تنطفئ نهائياً
            b = PL.base() + f'<g transform="translate(960,540) scale(11)">{phone((0, 0), -6, 1, cracked=True, screen=max(0, 1 - (t - 36.0) * 3), ui=True)}</g>'
        return b + C.finish()
    b = PL.payphone_street(t) if t < 54.6 else C.apartment(t, 0.5)
    if t < 54.6:
        hx, hy = PL.PAY
        pose = P(R_EAR, phone="handset", face="stress" if t < 49 else "worried", hands=[(10, -300), (40, -520)], look=(0.7, 0))
        b += man(1060, pose, t, 1.0)
        hand = PP.LAST["R"]["ear"]
        b += f'<path d="M{hx},{hy + 60} C{hx - 60},{hy + 200} {1060 + hand[0]},{FY + hand[1] + 120} {1060 + hand[0]:.0f},{FY + hand[1]:.0f}" fill="none" stroke="{C.LN}" stroke-width="3"/>'
    else:
        b += woman(1300, P(G_HOLD, phone="ear", hands=[(30, -360), (40, -500)], face="worried" if t < 57 else "neutral", look=(-0.4, 0.2)), t, flip=True)
    return b + C.finish()


# ================================================================== ٣) محل الصيانة 60–95
def s3(t):
    b = PL.repair_shop(t, counter=False)
    look_r = (0.6, 0.2)
    if t < 75.0 or t >= 82.0:
        exam = rng(t, 64.0, 65.0) * (1 - rng(t, 74.0, 75.0))
        b += tech(1250, P(face="neutral" if t < 69 else "worried", phone="near" if exam > 0.5 else None, screen=0.0, dead=True, cracked=True,
                          hands=[(-40, -250), (lerp(40, 84, exam), lerp(-250, -400, exam))], look=(0.3, 0.9) if exam > 0.5 else (0.6, 0.1), nod=10 * exam), t)
        b += PL.shop_counter()
        if t < 64.0:
            xg, pg, _ = walker(t, [(60.0, -100.0), (63.4, 480.0)], "G")
            xr, pr, _ = walker(t, [(60.0, 100.0), (63.8, 720.0)], "R")
            b += woman(xg, P(pg, G_HOLD if t > 63.4 else {}, face="neutral"), t) + man(xr, P(pr, face="worried"), t)
        else:
            low = t > 88.0
            b += woman(480, P(G_HOLD, face="worried" if t > 70 else "neutral", look=(0.7, -0.1)), t)
            b += man(720, P(R_HANG, face="sad_smile" if low else "worried", look=(0.6, 0.3) if low else look_r, nod=8 if low else 0), t)
        if 82.0 <= t < 86.0:                    # ينظر إلى الهاتف المستعمل في الواجهة
            b += C.glow(1450, PL.FLOOR - 120, 120, 120, 0.2)
    else:                                       # لقطة قريبة: النقود القليلة على الزجاج
        b = PL.base() + f'<rect x="0" y="300" width="{W}" height="780" fill="#0D0D10" stroke="{C.LN}" stroke-width="3"/>'
        for i, v in enumerate((20, 10, 5)):
            x = 760 + i * 70 + 10 * rng(t, 75.5 + i * 0.6, 76.2 + i * 0.6)
            b += f'<g transform="translate({x:.0f},{600 - i * 14}) rotate({-6 + i * 7})">{PL.banknote(v, 1.35)}</g>'
        for i in range(4):
            b += f'<g transform="translate({1180 + i * 70},{720 + (i % 2) * 30})">{PL.coin(1, 1.0)}</g>'
        b += f'<g transform="translate(330,540) rotate(-10)"><rect x="-200" y="-120" width="400" height="240" rx="20" fill="#3A3836" stroke="{C.LN}" stroke-width="3"/>' \
             f'<path d="M-200,-40 L200,-40" stroke="{C.LN}" stroke-width="2"/></g>'
    return b + C.finish()


# ================================================================== ٤) حسابات قاسية 95–130
SEAT = PL.FLOOR - 150


def cafe_scene(t, rface="worried", gface="neutral", gl=(0.7, 0), rl=(-0.7, 0.2), extra=None):
    b = PL.cafe(t) + PL.chair(700) + PL.chair(1220, flip=True)
    fy = PL.FLOOR + 30
    b += woman(700, P(G_SIT(fy - SEAT), face=gface, look=gl, notebook=False), t, y=fy)
    b += man(1220, P(R_SIT(fy - SEAT), face=rface, look=rl, **(extra or {})), t, flip=True, y=fy)
    b += PL.cafe_table(960, SEAT - 40)
    return b


def s4(t):
    if t < 100.0:
        b = cafe_scene(t)
    elif t < 110.0:
        b = PL.cu_money(t, rng(t, 100.6, 106.0), rng(t, 104.0, 109.6))
    elif t < 119.0:
        b = cafe_scene(t, rface="worried" if t < 113 else "sad_smile", gface="talk" if 113.2 < t < 118.6 else "neutral",
                       rl=(-0.7, 0.4) if t > 113 else (-0.7, 0.0))
    elif t < 124.0:
        b = PL.cu_notebook(t, [("أجرة المواصلات · Transport", "$40"), ("الطعام · Food", "$150"), ("الإيجار · Rent", "$600"), ("الهاتف · Phone", "$ ؟")], rng(t, 119.2, 123.0), "ميزانية الشهر · Monthly budget")
    elif t < 127.0:
        b = cafe_scene(t, rface="tired", rl=(0.2, 0.9))
    else:
        b = PL.cu_watch(t, 9, 41)
    return b + C.finish()


# ================================================================== ٥) المدينة بلا هاتف 130–165
def s5(t):
    if t < 136.0:
        b = PL.cu_map(t, rng(t, 130.4, 135.6))
    elif t < 142.0:
        b = C.street(t)
        x, pr, _ = walker(t, [(136.0, 100.0), (142.0, 1500.0)], "R", 0.5)
        xg, pg, _ = walker(t, [(136.0, -100.0), (142.0, 1300.0)], "G", 0.5)
        b += woman(xg, P(pg, face="neutral", look=(0.6, 0)), t) + man(x, P(pr, face="stress", look=(0.6, 0)), t)
    elif t < 150.0:
        b = PL.stairs(t)
        x = kf(t, [(142.0, 150.0), (150.0, 1500.0)], ease=False)
        y = PL.stair_y(x) + 40
        xg = x - 200
        yg = PL.stair_y(xg) + 40
        b += woman(xg, P(walk(xg * 1.3, "G"), face="tired", look=(0.6, -0.3)), t, y=yg)
        b += man(x, P(walk(x * 1.3, "R"), face="stress", look=(0.6, -0.4), tilt=10), t, y=y)
    elif t < 156.0:
        b = PL.closed_building(t)
        if t < 152.0:
            x, pr, _ = walker(t, [(150.0, 200.0), (152.0, 760.0)], "R", 1.0)
            b += man(x, P(pr, face="stress"), t)
        else:
            pant = abs(math.sin(t * 5))
            b += man(760, P(dy=40, tilt=24 + 3 * pant, ankles=[(-40, -12), (40, -12)], hands=[(60, -170), (90, -180)], face="stress", look=(0.3, 0.6)), t)
        xg, pg, _ = walker(t, [(150.0, -100.0), (154.0, 480.0)], "G", 0.5)
        b += woman(xg, P(pg, face="worried", look=(0.6, -0.4)), t)
    elif t < 158.0:
        b = PL.cu_watch(t, 10, 34, shake=0.5)
    elif t < 160.6:
        b = PL.maze(t, rng(t, 158.0, 160.4))
    else:
        b = PL.payphone_street(t)
        hx, hy = PL.PAY
        b += man(1060, P(R_EAR, phone="handset", face="tired" if t < 163 else "sad_smile", hands=[(10, -300), (40, -520)], look=(0.7, 0.3), nod=6 * rng(t, 162, 164)), t)
        hand = PP.LAST["R"]["ear"]
        b += f'<path d="M{hx},{hy + 60} C{hx - 60},{hy + 200} {1060 + hand[0]},{FY + hand[1] + 120} {1060 + hand[0]:.0f},{FY + hand[1]:.0f}" fill="none" stroke="{C.LN}" stroke-width="3"/>'
        b += woman(1460, P(G_HOLD, face="worried", look=(-0.6, 0)), t, flip=True)
    return b + C.finish()


# ================================================================== ٦) الاختيار الصعب 165–200
def s6(t):
    b = PL.store(t)
    gx = kf(t, [(165.0, 1700.0), (171.0, 1700.0), (174.0, 1180.0)], ease=False)
    if t < 171.0:
        b += man(860, P(face="neutral", look=(0.4, -0.2), hands=[(-34, -250), (40, -250)]), t)
        b += C.glow(900, FY - 520, 80, 90, 0.16 + 0.08 * math.sin(t * 2))       # انعكاس الشاشات على الوجه
    else:
        show = rng(t, 174.0, 175.0)
        moving = t < 174.0
        gp = P(walk(gx, "G") if moving else {}, G_HOLD, face="talk" if 183.6 < t < 189.6 else "neutral", look=(-0.6, 0),
               phone="near" if show > 0.5 else None, screen=0.9, cracked=False, hands=[(30, -360), (lerp(36, 110, show), lerp(-240, -400, show))])
        b += woman(gx, gp, t, flip=True)
        try_ = rng(t, 195.6, 196.6)
        rf = "neutral" if t < 179 else ("worried" if t < 190 else "sad_smile")
        rp = P(face=rf, look=(0.6, 0.1) if t < 190 else (0.4, 0.8), hands=[(-34, -250), (40, -250)])
        if try_ > 0.5:
            rp = P(rp, R_PHONE, screen=0.9, cracked=False)
        b += man(860, rp, t)
    return b + C.finish()


# ================================================================== ٧) كرامة تحت الضغط 200–235
def s7(t):
    if 214.6 <= t < 222.0:
        return PL.cu_photo(t, rng(t, 214.8, 216.4)) + C.finish()
    b = PL.repair_shop(t, counter=False)
    give = rng(t, 226.0, 227.4)
    shake_ = pulse(t, 227.6, 229.4)
    tp = P(face="talk" if 203.6 < t < 208.8 else "neutral", look=(0.6, 0.1), hands=[(-40, -250), (lerp(40, 226, max(give, shake_)), lerp(-250, -380, max(give, shake_)) + 8 * math.sin(t * 9) * shake_)])
    b += tech(1250, tp, t)
    b += PL.shop_counter()
    if t < 203.0:
        xg, pg, _ = walker(t, [(200.0, -100.0), (202.6, 480.0)], "G")
        xr, pr, _ = walker(t, [(200.0, 100.0), (203.0, 760.0)], "R")
        b += woman(xg, P(pg, face="neutral"), t) + man(xr, P(pr, face="tired"), t)
    else:
        b += woman(480, P(G_HOLD, face="sad_smile" if t > 222 else "neutral", look=(0.7, 0)), t)
        hes = 209.0 < t < 214.6
        if t < 226.0:
            rp = P(R_PHONE, dead=t < 213.6, screen=1.0 if t >= 213.6 else 0, face="worried" if hes else ("sad_smile" if t > 222 else "neutral"),
                   hands=[(-30, -250), (84 - 6 * pulse(t, 212.6, 213.6), -392)])
            if 222.0 < t < 226.0:              # ينقل الصورة إلى بطاقة ذاكرة صغيرة
                rp = P(rp, hands=[(lerp(-30, 60, rng(t, 222.4, 223.6)), lerp(-250, -380, rng(t, 222.4, 223.6))), (84, -392)])
        elif t < 230.0:
            rp = P(face="sad_smile", look=(0.6, 0), hands=[(-34, -250), (lerp(40, 226, max(give, shake_)), lerp(-250, -380, max(give, shake_)) + 8 * math.sin(t * 9) * shake_)],
                   phone="near" if give < 0.9 else None, dead=True, phoneAng=-60)
        else:
            pk = rng(t, 230.6, 232.0)
            rp = P(face="sad_smile", look=(0.6, 0.2), hands=[(-34, -250), (lerp(84, 50, pk), lerp(-392, -290, pk))], phone="near" if pk < 0.8 else None,
                   screen=0.6, cracked=False, nod=6 * pk)
        b += man(760, rp, t)
    return b + C.finish()


# ================================================================== ٨) بداية واقعية 235–270
def station_scene(t, rp, gp):
    b = PL.station(t)
    fy = PL.FLOOR + 30
    b += woman(760, P(G_SIT(fy - SEAT), gp), t, y=fy)
    b += man(1080, P(R_SIT(fy - SEAT), rp), t, y=fy)
    return b


def s8(t):
    if t < 240.0:
        b = station_scene(t, dict(face="tired", look=(0.6, 0.8)), dict(face="neutral", look=(0.7, 0), notebook=True))
    elif t < 256.0:
        call = t >= 241.4
        rp = dict(R_EAR, face="talk" if 243.6 < t < 249 else ("worried" if t < 250 else ("neutral" if t < 255 else "calm")), look=(0.6, 0.2),
                  hands=[(40, -150), (40, -520)]) if call else dict(R_PHONE, screen=1, cracked=False, hands=[(40, -150), (84, -300)])
        b = station_scene(t, rp, dict(face="worried" if t < 250 else "neutral", look=(0.8, -0.1)))
    elif t < 259.0:
        breath = pulse(t, 256.0, 258.6)
        b = station_scene(t, dict(face="calm", nod=-6 * breath, look=(0.6, 0)), dict(face="sad_smile", look=(0.8, -0.1)))
    elif t < 263.0:
        b = PL.cu_notebook(t, [("مقابلة: غداً · Interview: tomorrow", "9:00")], rng(t, 259.4, 261.6), "مواعيد · Appointments")
    elif t < 266.0:
        b = station_scene(t, dict(face="sad_smile", look=(-0.7, 0.4)), dict(face="neutral", look=(0.4, 0.8), notebook=True, hands=[(40, -260), (80, -250)]))
    else:
        b = PL.cu_notebook(t, [("أجرة المواصلات · Transport", "$40"), ("الطعام · Food", "$150"), ("الإيجار · Rent", "$600"), ("قسط الهاتف 1/6 · Phone installment", "$15")], 0.75 + 0.25 * rng(t, 266.4, 268.6), "ميزانية الشهر · Monthly budget")
    return b + C.finish()


# ================================================================== ٩) النهاية 270–290
def s9(t):
    if t < 286.0:
        b = C.street(t)
        x, pr, _ = walker(t, [(270.0, 300.0), (276.0, 1060.0), (281.0, 1060.0)], "R")
        xg, pg, _ = walker(t, [(270.0, 120.0), (276.0, 860.0), (281.0, 860.0)], "G")
        for cx in (x, xg):                               # الخطوط حولهما أوضح
            b += C.glow(cx, FY - 300, 200, 360, 0.08)
        ring = 276.0 <= t < 276.6
        rp = P(pr, face="calm" if t > 279 else "neutral", look=(0.6, 0))
        if t >= 276.0:
            rp = P(rp, R_EAR, face="talk" if 276.4 < t < 279 else "smile", hands=[(-34, -250), (40, -520)])
        b += woman(xg, P(pg, face="smile" if t > 279 else "neutral", look=(0.6, 0) if t < 276 else (0.8, -0.1)), t)
        b += man(x, rp, t)
        if 281.0 <= t:
            op = rng(t, 281.2, 282.2)
            b += f'<rect width="{W}" height="{H}" fill="#000" opacity="{0.55 * op:.2f}"/>'
            for i, (tl, te) in enumerate((("أحياناً لا تستطيع شراء ما تريد…", "Sometimes you can't buy what you want…"),
                                          ("لكن يمكنك اختيار ما يساعدك على الاستمرار.", "but you can choose what helps you keep going."))):
                o2 = rng(t, 281.4 + 1.2 * i, 282.4 + 1.2 * i)
                b += f'<text x="960" y="{420 + 170 * i}" font-family="DejaVu Sans" font-weight="bold" font-size="54" fill="#F3F2EE" text-anchor="middle" direction="rtl" opacity="{o2:.2f}">{tl}</text>'
                b += f'<text x="960" y="{480 + 170 * i}" font-family="DejaVu Sans" font-style="italic" font-size="36" fill="#B9B7B2" text-anchor="middle" opacity="{o2:.2f}">{te}</text>'
        return b + C.finish()
    b = PL.base()
    S_ = f'fill="{WHITE}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"'
    g = f'<path d="M-150,300 C-230,420 -200,640 -120,760 L260,760 C300,600 280,420 190,300 Z" {S_}/>'   # الكف والمعصم خلف الهاتف
    g += PP.phone((0, 0), 0, 11, screen=0.0)
    face = PP.head((0, 0), PP.P(face="calm"), t, "R")
    g += f'<g transform="translate(20,-40) scale(2.6)" opacity="0.2">{face}</g>'   # انعكاس وجهه على الشاشة
    for i, fy in enumerate((40, 150, 255)):   # أصابع تلتف على الحافة اليمنى
        g += f'<path d="M150,{fy + 30} C200,{fy + 20} 215,{fy - 50} 175,{fy - 62} C150,{fy - 66} 150,{fy - 40} 162,{fy - 30} L150,{fy - 30}" {S_}/>'
    g += f'<path d="M-205,420 C-230,330 -205,250 -170,220 C-150,205 -125,225 -140,262 L-160,330 C-150,380 -150,400 -140,420 Z" {S_}/>'   # الإبهام على الحافة اليسرى
    b += f'<g transform="translate(960,520) rotate(-4)">{g}</g>'
    return b + C.finish()


SCENES = [(0, 30, s1), (30, 60, s2), (60, 95, s3), (95, 130, s4), (130, 165, s5), (165, 200, s6), (200, 235, s7), (235, 270, s8), (270, 290.1, s9)]

# الكاميرا (t0, t1, (cx,cy,z) من، إلى)
SHOTS = [
    (0, 4, (960, 540, 1.0), (1060, 520, 1.06)), (4, 8, (960, 540, 1.0), (960, 540, 1.0)),
    (8, 12, (900, 600, 1.15), (880, 600, 1.25)), (12, 13.4, (900, 560, 1.6), (900, 560, 1.7)), (13.4, 16, (880, 600, 1.5), (880, 600, 1.55)),
    (16, 19.5, (860, 520, 1.8), (860, 520, 1.9)), (19.5, 23, (900, 600, 1.2), (900, 600, 1.2)), (23, 27, (640, 600, 1.1), (500, 600, 1.1)),
    (27, 30, (960, 540, 1.0), (1000, 540, 1.0)),
    (30, 36, (880, 520, 1.5), (880, 500, 1.6)), (36, 38, (960, 540, 1.0), (960, 540, 1.0)), (38, 41, (960, 340, 1.8), (960, 340, 1.9)),
    (41, 45, (960, 560, 1.0), (980, 560, 1.05)), (45, 49.2, (1120, 600, 1.1), (1120, 600, 1.2)), (49.2, 54.6, (1080, 480, 1.7), (1080, 470, 1.8)),
    (54.6, 60, (1300, 480, 1.7), (1300, 470, 1.8)),
    (60, 64, (960, 540, 1.0), (960, 540, 1.0)), (64, 69.6, (1250, 520, 1.5), (1250, 500, 1.6)), (69.6, 75, (1200, 480, 1.9), (1200, 480, 2.0)),
    (75, 82, (960, 540, 1.0), (960, 540, 1.04)), (82, 86, (1400, 760, 2.0), (1400, 760, 2.1)), (86, 88.6, (960, 560, 1.0), (960, 560, 1.0)),
    (88.6, 95, (760, 470, 2.0), (760, 470, 2.15)),
    (95, 100, (960, 560, 1.0), (960, 560, 1.06)), (100, 110, (960, 540, 1.0), (960, 540, 1.03)), (110, 113.2, (1200, 520, 1.8), (1200, 520, 1.85)),
    (113.2, 119, (720, 520, 1.8), (720, 520, 1.9)), (119, 124, (960, 540, 1.0), (960, 540, 1.05)), (124, 127, (1220, 520, 2.0), (1220, 520, 2.1)),
    (127, 130, (960, 600, 1.0), (960, 600, 1.08)),
    (130, 136, (960, 540, 1.0), (980, 540, 1.1)), (136, 142, (800, 560, 1.1), (1300, 560, 1.1)), (142, 150, (700, 500, 1.0), (1300, 380, 1.0)),
    (150, 156, (700, 560, 1.15), (760, 560, 1.25)), (156, 158, (960, 640, 1.2), (960, 640, 1.3)), (158, 160.6, (960, 540, 1.0), (960, 540, 1.0)),
    (160.6, 165, (1100, 480, 1.7), (1100, 480, 1.85)),
    (165, 171, (900, 520, 1.4), (880, 480, 1.7)), (171, 179.6, (1000, 560, 1.1), (1000, 560, 1.1)), (179.6, 183.6, (860, 470, 2.0), (860, 470, 2.05)),
    (183.6, 190, (1180, 470, 1.9), (1180, 470, 2.0)), (190, 193, (1000, 560, 1.2), (1000, 560, 1.25)), (193, 200, (960, 520, 1.5), (960, 520, 1.6)),
    (200, 203.6, (960, 540, 1.0), (960, 540, 1.0)), (203.6, 209, (1250, 500, 1.7), (1250, 500, 1.75)), (209, 214.6, (760, 470, 2.1), (760, 450, 2.3)),
    (214.6, 222, (960, 540, 1.0), (960, 540, 1.08)), (222, 226, (780, 520, 1.6), (780, 520, 1.65)), (226, 230, (1000, 500, 1.4), (1000, 500, 1.45)),
    (230, 235, (760, 560, 1.4), (760, 560, 1.3)),
    (235, 240, (960, 560, 1.0), (960, 560, 1.05)), (240, 250, (1060, 500, 1.6), (1060, 500, 1.7)), (250, 256, (960, 540, 1.3), (960, 540, 1.35)),
    (256, 259, (1080, 470, 2.0), (1080, 470, 2.1)), (259, 263, (960, 540, 1.0), (960, 540, 1.04)), (263, 266, (900, 540, 1.3), (900, 540, 1.35)),
    (266, 270, (960, 540, 1.0), (960, 540, 1.05)),
    (270, 276, (700, 560, 1.1), (960, 560, 1.15)), (276, 281, (1000, 500, 1.6), (1000, 500, 1.65)), (281, 286, (960, 540, 1.0), (960, 540, 1.0)),
    (286, 290.1, (960, 540, 1.0), (960, 560, 1.1)),
]


def camera(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            t0, t1, a, b = s
            cx, cy, z = lerp(a, b, sm((t - t0) / (t1 - t0)))
            break
    else:
        cx, cy, z = 960, 540, 1.0
    cx = min(max(cx, 960 / z), W - 960 / z)
    cy = min(max(cy, 540 / z), H - 540 / z)
    return cx, cy, z


MONEY = [
    (76.4, 82.0, 960, 150, "معه 39 دولاراً فقط", "He has only $39", False),
    (78.2, 82.0, 960, 310, "الإصلاح: نحو 110 دولارات", "Repair: about $110", True),
    (82.4, 86.0, 960, 150, "هاتف مستعمل: 120 دولاراً", "Used phone: $120", False),
    (175.2, 179.4, 960, 150, "الجديد 899 دولاراً، والمستعمل 120", "New: $899  ·  Used: $120", False),
    (209.0, 214.4, 960, 150, "المستعمل: من 120 إلى 90 دولاراً", "Used phone: $120 → $90", False),
    (209.8, 214.4, 960, 310, "يُدفع على 6 أقساط، 15 دولاراً للقسط", "Paid in 6 installments of $15", False),
]


def overlays(t):
    out = ""
    for a, b, who, text, en in SUB:
        if a <= t < b:
            op = rng(t, a, a + 0.3) * (1 - rng(t, b - 0.3, b))
            size = 38 if len(text) < 50 else 32
            if who in ("VM", "EMP"):
                out += f'<rect x="140" y="905" width="1640" height="150" rx="10" fill="#000" opacity="{0.55 * op:.2f}"/>'
            out += subtitle(text, op, 965, size)
            out += subtitle_en(en, op, 1020, 30 if len(en) < 70 else 26)
    # بطاقات توضيح المال (ثابتة على الشاشة)
    for a, b, x, y, ar, en, warn in MONEY:
        if a <= t < b:
            out += PL.price_card(x, y, ar, en, rng(t, a, a + 0.6) * (1 - rng(t, b - 0.5, b)), warn)
    fade = max(1 - rng(t, 0.0, 1.0), rng(t, 288.6, 290.0))
    for a in (30.0, 60.0, 95.0, 130.0, 165.0, 200.0, 235.0, 270.0):
        fade = max(fade, pulse(t, a - 0.5, a + 0.5))
    if fade > 0:
        out += f'<rect width="{W}" height="{H}" fill="#000" opacity="{fade:.2f}"/>'
    return out


def frame(t):
    for a, b, fn in SCENES:
        if a <= t < b:
            world = fn(t)
            break
    cx, cy, z = camera(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#000"/>'
            f'<g transform="translate(960,540) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g>{overlays(t)}</svg>')


if __name__ == "__main__":
    mode = sys.argv[1]
    os.makedirs(f"{S}/frames", exist_ok=True)
    if mode == "--still":
        man_ = []
        for t in [float(x) for x in sys.argv[2].split(",")]:
            open(f"{S}/st_{t}.svg", "w").write(frame(t))
            man_.append({"svg": f"{S}/st_{t}.svg", "png": f"{S}/st_{t}.png", "w": W, "h": H})
        json.dump(man_, open(f"{S}/st.json", "w"))
        subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/st.json"], check=True, stdout=subprocess.DEVNULL)
        SK.report("لقطات")
    elif mode == "--frames":
        for i in range(int(sys.argv[2]), int(sys.argv[3])):
            open(f"{S}/frames/{i:05d}.svg", "w").write(frame(i / FPS))
    elif mode == "--check":
        for i in range(0, int(DUR * FPS), 5):
            frame(i / FPS)
        SK.report("الهاتف (كل 1/6 ث)")
