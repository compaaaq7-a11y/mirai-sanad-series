"""بطل «من جدّ وجد»: شخصية أيقونية تركوازية (رأس دائري منفصل، جذع مستدير، أطراف سميكة بنهايات مستديرة)
مستوحاة من الأيقونة المرفقة، مع عصابة رأس ذهبية. هيكل بسيط بزوايا للمفاصل؛ الأصل عند منتصف الوركين، y للأسفل."""
import math

TEAL, TEAL_D, TEAL_L = "#17A398", "#0E7C74", "#3FC7BA"
GOLD, GOLD_D = "#F2B33D", "#C98A1E"
FOE, FOE_D = "#3A3550", "#26223A"
FOE_BELT = "#B8403A"

# أطوال (وحدات الرسم)
UA, LA, TH, SH = 60, 56, 78, 76          # عضد، ساعد، فخذ، ساق
TORSO, NECK, HEAD_R = 112, 12, 34
SHW, HIPW = 30, 18                        # نصف عرض الكتفين/الوركين
ARM_W, LEG_W = 24, 32


def P(x, y):
    return f"{x:.1f},{y:.1f}"


def limb(x, y, a1, a2, l1, l2, w, col, kind="leg"):
    """طرف بمفصل طبيعي: عظمتان مستقيمتان بعرض واحد ومفصل مستدير ناعم (بلا نتوء ولا خط).
    a1 زاوية من الأسفل (موجب = للأمام +x)، a2 انثناء نسبي: الركبة تنثني للخلف فقط، والمرفق للأمام فقط."""
    a2 = min(a2, 0) if kind == "leg" else max(a2, 0)
    r1 = math.radians(a1)
    kx, ky = x + l1 * math.sin(r1), y + l1 * math.cos(r1)
    r2 = math.radians(a1 + a2)
    ex, ey = kx + l2 * math.sin(r2), ky + l2 * math.cos(r2)
    d = (f'<path d="M{P(x, y)} L{P(kx, ky)} L{P(ex, ey)}" fill="none" stroke="{col}" stroke-width="{w}" '
         f'stroke-linecap="round" stroke-linejoin="round"/>')
    return d, (ex, ey), (kx, ky)


BASE = dict(lean=0, hl=(8, 0), hr=(-8, 0), kl=(4, 0), kr=(-4, 0), al=(14, -10), ar=(-14, 10), head=(0, 0),
            band=0.0, sweat=0.0, rim=0.0, fist=False)


def figure(pose=None, t=0.0, col=TEAL, dark=None, light=TEAL_L, band=True, belt=None, wind=0.0):
    """pose: lean (ميل الجذع°)، hl/hr (زاوية الفخذ، الركبة) للرجل القريبة/البعيدة، al/ar للذراعين (كتف، مرفق)،
    head (dx,dy)، sweat 0..1، rim (حافة ضوء ذهبية 0..1)."""
    p = dict(BASE); p.update(pose or {})
    dark = dark or col          # كتلة واحدة بلون واحد كالأيقونة: لا حدود ولا مفاصل ظاهرة
    lean = math.radians(p["lean"])
    # الكتفان: فوق الوركين على امتداد الجذع المائل
    sx, sy = TORSO * math.sin(lean), -TORSO * math.cos(lean)
    near, far = [], []
    # الأرجل (البعيدة أغمق)
    d, footR, _ = limb(-HIPW * 0.3, 0, p["hr"][0], p["hr"][1], TH, SH, LEG_W, dark)
    far.append(d)
    d, footL, _ = limb(HIPW * 0.3, 0, p["hl"][0], p["hl"][1], TH, SH, LEG_W, col)
    near.append(d)
    # الذراعان
    d, handR, _ = limb(sx - 6, sy + 14, p["ar"][0], p["ar"][1], UA, LA, ARM_W, dark, "arm")
    far.append(d)
    d, handL, _ = limb(sx + 6, sy + 14, p["al"][0], p["al"][1], UA, LA, ARM_W, col, "arm")
    near.append(d)
    # الجذع: شكل مستدير بين الكتفين والوركين
    ux, uy = math.cos(lean), math.sin(lean)            # اتجاه عرضي
    a = (sx - SHW * ux, sy - SHW * uy); b = (sx + SHW * ux, sy + SHW * uy)
    c = (HIPW * 1.25, 4); e = (-HIPW * 1.25, 4)
    torso = (f'<path d="M{P(*a)} Q{P(sx, sy - 14)} {P(*b)} Q{P(b[0] + 6, (b[1] + c[1]) / 2)} {P(*c)} '
             f'Q0,16 {P(*e)} Q{P(a[0] - 6, (a[1] + e[1]) / 2)} {P(*a)}Z" fill="{col}"/>')
    hx = sx * 1.08 + p["head"][0]
    hy = sy - NECK - HEAD_R + p["head"][1]
    head = f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{HEAD_R}" fill="{col}"/>'
    o = ""
    # حافة ضوء ذهبية (نسخة مزاحة خلف الشكل)
    if p["rim"] > 0:
        body = "".join(far + near) + torso + head
        o += f'<g transform="translate(4,-3)" opacity="{0.85 * p["rim"]:.2f}">' + body.replace(col, GOLD).replace(dark, GOLD_D) + "</g>"
    o += "".join(far) + torso
    if belt:
        o += f'<path d="M{P(-HIPW * 1.3, -10)} L{P(HIPW * 1.3, -10)}" stroke="{belt}" stroke-width="12" stroke-linecap="round"/>'
    o += head + "".join(near)
    if band:
        # عصابة رأس ذهبية بذيلين يرفرفان للخلف (-x) مع الريح
        fl = 0.5 + wind
        w1 = 10 * math.sin(t * (6 + 6 * wind)); w2 = 10 * math.sin(t * (6 + 6 * wind) + 1.3)
        bx, by = hx - HEAD_R * 0.92, hy - 6
        o += (f'<path d="M{P(hx - HEAD_R + 2, hy - 8)} Q{P(hx, hy - 15)} {P(hx + HEAD_R - 2, hy - 8)}" stroke="{GOLD}" stroke-width="9" fill="none" stroke-linecap="round"/>'
              f'<path d="M{P(bx, by)} q{-24 * fl:.1f},{6 + w1 * 0.3:.1f} {-52 * fl:.1f},{8 + w1:.1f}" stroke="{GOLD}" stroke-width="7" fill="none" stroke-linecap="round"/>'
              f'<path d="M{P(bx, by + 2)} q{-20 * fl:.1f},{14 + w2 * 0.3:.1f} {-44 * fl:.1f},{22 + w2:.1f}" stroke="{GOLD_D}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    if p["sweat"] > 0:
        for i, (dx, dy) in enumerate(((HEAD_R + 6, -10), (HEAD_R - 2, 14), (-HEAD_R - 4, 4))):
            ph = (t * 1.4 + i * 0.37) % 1
            op = p["sweat"] * (1 - ph)
            o += (f'<path d="M{hx + dx:.1f},{hy + dy + ph * 30:.1f} q4,7 0,10 q-4,-3 0,-10Z" fill="#BFF3FF" opacity="{op:.2f}" '
                  f'stroke="#E9FCFF" stroke-width="1"/>')
    return o, dict(foot_l=footL, foot_r=footR, hand_l=handL, hand_r=handR, head=(hx, hy))


def foe(pose=None, t=0.0):
    return figure(pose, t, FOE, None, FOE, band=False, belt=FOE_BELT)


# وضعيات أساسية
POSES = {
    "stand": dict(),
    "stance": dict(lean=4, hl=(42, -48), hr=(-38, 4), al=(55, 100), ar=(35, 110), head=(0, 4)),       # وقفة القوس
    "punch": dict(lean=12, hl=(40, -30), hr=(-34, 20), al=(90, 0), ar=(-40, 125)),
    "kick": dict(lean=-24, hl=(100, -2), hr=(-8, 6), al=(60, 95), ar=(-60, 40)),
    "jump": dict(lean=10, hl=(105, -125), hr=(85, -120), al=(150, 15), ar=(130, 20)),
    "crouch": dict(lean=30, hl=(95, -125), hr=(75, -130), al=(50, 80), ar=(30, 90), head=(0, 10)),
    "run": dict(lean=18, hl=(62, -72), hr=(-42, -62), al=(50, 85), ar=(-50, 60)),
    "dodge": dict(lean=-34, hl=(42, -50), hr=(-26, 14), al=(60, 100), ar=(40, 110), head=(-6, 6)),
    "balance": dict(lean=0, hl=(0, 0), hr=(92, -92), al=(90, 0), ar=(-90, 0)),
    "tired": dict(lean=36, hl=(26, -38), hr=(-18, 26), al=(30, 10), ar=(18, 14), head=(4, 14), sweat=1.0),
    "guard": dict(lean=-6, hl=(32, -36), hr=(-34, 30), al=(55, 100), ar=(35, 110)),
    "hero": dict(lean=0, hl=(12, 0), hr=(-12, 0), al=(172, 0), ar=(-14, 8)),
    "fall": dict(lean=-80, hl=(150, -20), hr=(120, -40), al=(-150, 30), ar=(-120, 40), head=(-4, 0)),
    "down": dict(lean=-90, hl=(90, 0), hr=(80, -10), al=(-90, 10), ar=(-100, 10), head=(0, 0)),
    "bow": dict(lean=26, hl=(6, 0), hr=(-6, 0), al=(75, 85), ar=(70, 90), head=(6, 10)),
}


def mix(a, b, u):
    """مزج وضعيتين (أرقام وأزواج)."""
    A = dict(BASE); A.update(a); B = dict(BASE); B.update(b)
    o = {}
    for k in A:
        x, y = A[k], B[k]
        if isinstance(x, tuple):
            o[k] = tuple(x[i] + (y[i] - x[i]) * u for i in range(len(x)))
        elif isinstance(x, bool):
            o[k] = y if u > 0.5 else x
        else:
            o[k] = x + (y - x) * u
    return o
