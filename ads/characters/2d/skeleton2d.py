"""هيكل عظمي ثنائي الأبعاد لشخصيات العائلة (سند، ميراي، ماما، بابا).

مبادئ مهارة «rigging» منقولة إلى الرسم المسطّح:
- أطوال العظام ثابتة لكل شخصية (لا تطول الذراع ولا تقصر بين وضعية وأخرى).
- المفصل (المرفق/الركبة) يُحسب بالحلّ العكسي لعظمتين من الكتف/الورك إلى الهدف (اليد/الكاحل)،
  وجهة الانثناء تحدّدها نقطة إرشاد (مثل نقطة التحكم القديمة في الإيماءات).
- حدود المفاصل: زاوية المرفق/الركبة الداخلية بين حدّ أدنى و180°.
- التقصير المنظوري: عظمة تتّجه نحو المشاهد تُرى أقصر (معامل بين 0.2 و1) — مسموح صراحةً ومسجَّل.
- كل وضعية تمرّ على مدقّق: هدف بعيد لا يُطال، مفصل خارج حدّه، تقصير خارج المدى ← تُسجَّل في التقرير.

الرسم: الطرف خطّ متّصل كتف←مرفق←رسغ بانحناءات مستديرة (بلا دوائر مفاصل)، ثم اليد.
"""
import math

INK = "#3a2416"

# طول العظمتين (عضد، ساعد) و(فخذ، ساق) بوحدات لوحة الشخصية — مأخوذة من وضعية الوقوف المعتمدة لكل شخصية
SPECS = {
    "sanad": {"arm": (97, 90), "leg": (100, 98), "shoulders": [(172, 520), (348, 520)]},
    "mirai": {"arm": (97, 90), "leg": (100, 98), "shoulders": [(182, 520), (338, 520)]},
    "mama":  {"arm": (146, 136), "leg": (190, 180), "shoulders": [(206, 600), (394, 600)]},
    "baba":  {"arm": (150, 140), "leg": (195, 185), "shoulders": [(190, 580), (410, 580)]},
}
ELBOW_MIN, KNEE_MIN = 28.0, 30.0          # أقلّ زاوية داخلية مسموحة (درجات)
TOL = 10.0                                 # فرق ≤ 10 وحدات (أقل من عرض إصبع) يُمدّ بصمت
FORE_MIN = 0.2                             # أقصى تقصير منظوري: العظمة تُرى بخُمس طولها على الأقل

REPORT = []                                # مدخلات: (مستوى، رسالة)
CONTEXT = {"who": "?"}                    # الشخصية/الوضعية الجاري بناؤها (للتقرير)


def note(level, msg):
    REPORT.append((level, f"{CONTEXT['who']}: {msg}"))


def who_by_shoulder(sh):
    for name, s in SPECS.items():
        for p in s["shoulders"]:
            if abs(sh[0] - p[0]) < 1 and abs(sh[1] - p[1]) < 1:
                return name
    return None


def solve(root, target, l1, l2, hint=None, fore=(1.0, 1.0), min_angle=ELBOW_MIN, label="طرف"):
    """حلّ عكسي لعظمتين. يعيد (المفصل، الطرف الفعلي). fore = معامل التقصير لكل عظمة."""
    for f in fore:
        if not (FORE_MIN - 1e-6 <= f <= 1.0 + 1e-6):
            note("خطأ", f"{label}: تقصير {f:.2f} خارج المدى [{FORE_MIN}، 1]")
    a, b = l1 * fore[0], l2 * fore[1]
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy) or 1e-6
    ux, uy = dx / d, dy / d
    end = target
    if d > a + b:                                            # لا يُطال: نمدّ الطرف إلى أقصاه باتجاه الهدف
        note("تنبيه" if d - a - b > TOL else "سماح", f"{label}: الهدف أبعد من طول الطرف بـ {d - a - b:.0f} — مُدّ الطرف إلى أقصاه")
        d = a + b - 0.01
        end = (root[0] + ux * d, root[1] + uy * d)
    if d < abs(a - b):
        d = abs(a - b) + 0.01
    # زاوية الكتف/الورك عن خطّ الهدف (قانون جيب التمام)
    cos_r = max(-1.0, min(1.0, (a * a + d * d - b * b) / (2 * a * d)))
    ang = math.acos(cos_r)
    side = 1.0
    if hint is not None:                                      # جهة الانثناء: جهة نقطة الإرشاد عن خطّ الهدف
        cr = dx * (hint[1] - root[1]) - dy * (hint[0] - root[0])
        side = 1.0 if cr >= 0 else -1.0
    base = math.atan2(dy, dx) + side * ang
    joint = (root[0] + a * math.cos(base), root[1] + a * math.sin(base))
    # فحص حدّ المفصل: الزاوية الداخلية عند المرفق/الركبة
    cos_j = max(-1.0, min(1.0, (a * a + b * b - d * d) / (2 * a * b)))
    inner = math.degrees(math.acos(cos_j))
    if inner < min_angle - 1e-6:
        note("خطأ", f"{label}: انثناء {inner:.0f}° أقلّ من الحدّ {min_angle:.0f}°")
    return joint, end


def limb_path(p0, p1, p2):
    return f"M{p0[0]:.1f} {p0[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}"


def stroke(d, color, w, ink=True):
    j = 'fill="none" stroke-linejoin="round" stroke-linecap="round"'
    s = f'<path d="{d}" stroke="{INK}" stroke-width="{w + 12}" {j}/>' if ink else ""
    return s + f'<path d="{d}" stroke="{color}" stroke-width="{w}" {j}/>'


def arm(sh, ctrl, end, sleeve, skin, w=52, cuff=None, hand_r=28, fore=(1.0, 1.0)):
    """بديل مطابق لتوقيع build_2d.arm: ctrl صار نقطة إرشاد لجهة المرفق، وطول الذراع ثابت."""
    name = who_by_shoulder(sh)
    if name is None:
        note("تنبيه", f"كتف غير معروف {sh} — رُسمت الذراع بطول تقديري")
        l1 = l2 = math.hypot(end[0] - sh[0], end[1] - sh[1]) / 2 + 1
    else:
        l1, l2 = SPECS[name]["arm"]
    elbow, wrist = solve(sh, end, l1, l2, hint=ctrl, fore=fore, label=f"ذراع {name or ''} عند {sh}")
    d = limb_path(sh, elbow, wrist)
    s = stroke(d, sleeve, w)
    fx, fy = wrist[0] - elbow[0], wrist[1] - elbow[1]
    n = math.hypot(fx, fy) or 1e-6
    if cuff:
        cxx, cyy = wrist[0] - fx / n * 10, wrist[1] - fy / n * 10
        s += f'<circle cx="{cxx:.1f}" cy="{cyy:.1f}" r="{w / 2 + 1:.1f}" fill="{cuff}" stroke-width="5"/>'
    hx, hy = wrist[0] + fx / n * hand_r * 0.55, wrist[1] + fy / n * hand_r * 0.55
    s += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{hand_r}" fill="{skin}" stroke-width="5"/>'
    return s


def elbow_of(sh, ctrl, end, fore=(1.0, 1.0)):
    """موضع المرفق لنفس الحلّ (للأكمام التي تتبع اتجاه العضد) دون تسجيل مكرّر في التقرير."""
    name = who_by_shoulder(sh)
    if name is None:
        return ctrl
    n0 = len(REPORT)
    j, _ = solve(sh, end, *SPECS[name]["arm"], hint=ctrl, fore=fore)
    del REPORT[n0:]
    return j


def leg(who, hip, ankle, color, w, hint=None, fore=(1.0, 1.0), label="ساق"):
    """ساق بالهيكل: ورك ← ركبة (حلّ عكسي) ← كاحل. يعيد (svg، الركبة، الكاحل الفعلي، اتجاه الساق بالدرجات)."""
    l1, l2 = SPECS[who]["leg"]
    knee, end = solve(hip, ankle, l1, l2, hint=hint, fore=fore, min_angle=KNEE_MIN, label=f"{label} {who}")
    ang = math.degrees(math.atan2(end[1] - knee[1], end[0] - knee[0]))
    return stroke(limb_path(hip, knee, end), color, w), knee, end, ang


def report(title=""):
    errs = [m for lv, m in REPORT if lv == "خطأ"]
    warns = [m for lv, m in REPORT if lv == "تنبيه"]
    print(f"— فحص الهيكل {title}: {len(errs)} خطأ، {len(warns)} تنبيه")
    for m in errs:
        print("  ✗", m)
    for m in warns:
        print("  !", m)
    return not errs


# ------------------------------------------------------------------ دورة المشي (من الأمام)
WALK_N = 8                                   # وضعيات الدورة الكاملة (خطوتان)


def phase_from_context():
    """رقم طور المشي من اسم الوضعية الجاري بناؤها: walk3 أو offer~3 ← 3/8، وإلا None."""
    g = CONTEXT["who"].split("/")[-1]
    if g.startswith("walk") and g[4:].isdigit():
        return int(g[4:]) / WALK_N
    if "~" in g:
        return int(g.split("~")[1]) / WALK_N
    return None


def swing(p):
    """مقدار رفع الساق في طورها: يرتفع في نصف الدورة الأول (مرحلة التأرجح) ويكون صفراً وهي على الأرض."""
    p %= 1.0
    return math.sin(2 * math.pi * p) if p < 0.5 else 0.0


def walk_leg(who, hip, ankle, p, color, w, side, lift=40, label="ساق ماشية"):
    """ساق في طور p: ترتفع القدم وتنثني الركبة للأمام (الفخذ يقصر منظورياً لأن الركبة تتقدّم نحو المشاهد)."""
    s = swing(p)
    tgt = (ankle[0], ankle[1] - lift * s)
    hint = (hip[0] + side * 80, (hip[1] + ankle[1]) / 2)
    r = leg(who, hip, tgt, color, w, hint=hint, fore=(1.0 - 0.32 * s, 1.0), label=label)
    return r[0], lift * s


def walk_arms(who, sl, sr, p, k=1.0):
    """ذراعان تتأرجحان عكس الساقين: الذراع المتقدّمة تقترب من الوسط وينثني مرفقها، والمتأخرة تبتعد قليلاً."""
    reach = sum(SPECS[who]["arm"]) - 2
    out = []
    for sh, side, ph in ((sl, -1, p + 0.5), (sr, 1, p)):
        a = math.sin(2 * math.pi * ph) * k                     # +1 أمام، −1 خلف
        fwd = max(0.0, a)
        down = reach * (1 - 0.10 * fwd)                         # تتقدّم اليد نحو المشاهد فتبدو أعلى
        ex = sh[0] + side * (16 - 22 * a)                       # أمام ← نحو الوسط، خلف ← للخارج
        ey = sh[1] + math.sqrt(max(1.0, down * down - (ex - sh[0]) ** 2))
        ctrl = (sh[0] + side * 60, sh[1] + down * 0.5)          # المرفق يبقى للخارج
        out.append((ctrl, (ex, ey)))
    return tuple(out)
