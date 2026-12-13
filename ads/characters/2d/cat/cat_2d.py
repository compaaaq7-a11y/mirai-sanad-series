"""القطة المشمشية — شخصية ثنائية الأبعاد جديدة بأسلوب العائلة (خط بني 7، تدرّجات ناعمة، عيون كبيرة بلمعتين).

هيكل رباعي: لكل قائمة عظمتان بطول ثابت (حلّ عكسي من skeleton2d) وحدّ أدنى لانثناء المفصل.
لوحة القطة 640×460، خط الأرض 430. الوضعيات تُعيد SVG كاملاً.

    python3 cat_2d.py preview   ← لوحة المعاينة ومقطع الحركة في preview/
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import skeleton2d as SK  # noqa: E402

INK = "#3a2416"
W, H, GY = 640, 460, 430
FLEG = (55, 52)        # عضد، ساعد القائمة الأمامية
HLEG = (60, 56)        # فخذ، ساق القائمة الخلفية
SH = (392, 330)        # مفصل الكتف (منظر جانبي، الوجه يميناً)
HP = (212, 326)        # مفصل الورك
FAR_DX = 22            # إزاحة القوائم البعيدة

DEFS = """
<linearGradient id="catFur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffc88e"/><stop offset="1" stop-color="#f39a52"/></linearGradient>
<linearGradient id="catFurD" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eaa868"/><stop offset="1" stop-color="#d9803f"/></linearGradient>
<linearGradient id="catWhite" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#f3ebe0"/></linearGradient>
<radialGradient id="catIris" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#b6e07a"/><stop offset="1" stop-color="#5fa64a"/></radialGradient>
<radialGradient id="catCheek" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff8f9a" stop-opacity=".6"/><stop offset="1" stop-color="#ff8f9a" stop-opacity="0"/></radialGradient>
"""


def svg(body, w=W, h=H):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{DEFS}</defs>'
            f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def f(v):
    return f"{v:.1f}"


# ------------------------------------------------------------------ أجزاء
def leg(root, paw, bones, color, w, back_hint, label):
    """قائمة بعظمتين. back_hint: اتجاه انثناء المفصل (−1 للخلف، +1 للأمام) في منظر الوجه يميناً."""
    hint = (root[0] + back_hint * 60, (root[1] + paw[1]) / 2)
    j, e = SK.solve(root, paw, *bones, hint=hint, min_angle=SK.KNEE_MIN, label=label)
    s = SK.stroke(SK.limb_path(root, j, e), color, w)
    s += f'<ellipse cx="{f(e[0] + 6)}" cy="{f(e[1] - 4)}" rx="19" ry="11" fill="{color}" stroke-width="5"/>'
    return s


def eye(cx, cy, rx, ry, gaze=0.0, blink=0.0, happy=False):
    if happy or blink >= 0.85:                          # عين مغمضة: قوس
        return f'<path d="M{f(cx - rx)} {f(cy)} Q{f(cx)} {f(cy - ry * 0.7)} {f(cx + rx)} {f(cy)}" fill="none" stroke-width="6"/>'
    ry2 = ry * (1 - blink)
    gx = gaze * rx * 0.35
    s = f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry2)}" fill="url(#catIris)" stroke-width="5"/>'
    s += f'<ellipse cx="{f(cx + gx)}" cy="{f(cy)}" rx="{f(rx * 0.42)}" ry="{f(ry2 * 0.78)}" fill="#2b1a10" stroke="none"/>'
    if ry2 > ry * 0.35:
        s += f'<circle cx="{f(cx + gx - rx * 0.35)}" cy="{f(cy - ry2 * 0.38)}" r="{f(rx * 0.3)}" fill="#fff" stroke="none"/>'
        s += f'<circle cx="{f(cx + gx + rx * 0.25)}" cy="{f(cy + ry2 * 0.3)}" r="{f(rx * 0.14)}" fill="#fff" stroke="none"/>'
    return s


def head_side(cx, cy, meow=0.0, blink=0.0, gaze=0.3, ear=0.0, happy=False, tilt=0.0):
    """رأس بزاوية ثلاثة أرباع نحو اليمين. ear: ارتعاش الأذن (−1..1)، meow: فتح الفم (0..1)."""
    e1 = ear * 10
    s = f'<g transform="rotate({f(tilt)} {f(cx)} {f(cy)})">'
    # الأذنان (البعيدة أولاً)
    s += (f'<path d="M{f(cx - 64)} {f(cy - 30)} L{f(cx - 52 - e1)} {f(cy - 104)} L{f(cx - 8)} {f(cy - 62)} Z" fill="url(#catFurD)"/>'
          f'<path d="M{f(cx + 2)} {f(cy - 64)} L{f(cx + 40 + e1)} {f(cy - 112)} L{f(cx + 64)} {f(cy - 36)} Z" fill="url(#catFur)"/>'
          f'<path d="M{f(cx + 16)} {f(cy - 64)} L{f(cx + 39 + e1)} {f(cy - 96)} L{f(cx + 52)} {f(cy - 46)} Z" fill="#ffb3bd" stroke="none"/>')
    # الرأس مع خصلتي الخدّين
    s += (f'<path d="M{f(cx - 84)} {f(cy)} C{f(cx - 86)} {f(cy - 64)} {f(cx - 40)} {f(cy - 78)} {f(cx)} {f(cy - 78)} '
          f'C{f(cx + 52)} {f(cy - 78)} {f(cx + 86)} {f(cy - 52)} {f(cx + 86)} {f(cy - 2)} '
          f'L{f(cx + 98)} {f(cy + 18)} L{f(cx + 80)} {f(cy + 26)} C{f(cx + 60)} {f(cy + 70)} {f(cx - 40)} {f(cy + 76)} {f(cx - 70)} {f(cy + 40)} '
          f'L{f(cx - 92)} {f(cy + 30)} L{f(cx - 80)} {f(cy + 14)} Z" fill="url(#catFur)"/>')
    # خطوط الجبهة
    for dx in (-22, 0, 22):
        s += f'<path d="M{f(cx + dx + 8)} {f(cy - 76)} q{f(-2)} 14 {f(2)} 22" fill="none" stroke="#e07f3a" stroke-width="7"/>'
    # الكمامة البيضاء والخدّ
    s += f'<ellipse cx="{f(cx + 42)}" cy="{f(cy + 30)}" rx="40" ry="28" fill="url(#catWhite)" stroke-width="5"/>'
    s += f'<ellipse cx="{f(cx - 34)}" cy="{f(cy + 24)}" rx="22" ry="14" fill="url(#catCheek)" stroke="none"/>'
    # العينان (البعيدة أصغر)
    s += eye(cx - 26, cy - 6, 17, 22, gaze, blink, happy) + eye(cx + 34, cy - 4, 21, 26, gaze, blink, happy)
    # الأنف والفم
    nx, ny = cx + 58, cy + 16
    s += f'<path d="M{f(nx - 9)} {f(ny - 5)} L{f(nx + 9)} {f(ny - 5)} L{f(nx)} {f(ny + 5)} Z" fill="#ff8f9f" stroke-width="4"/>'
    if meow > 0.05:
        oh = 6 + 20 * meow
        s += (f'<ellipse cx="{f(nx - 2)}" cy="{f(ny + 12 + oh / 2)}" rx="{f(9 + 4 * meow)}" ry="{f(oh / 2)}" fill="#7a2f2a" stroke-width="5"/>'
              f'<ellipse cx="{f(nx - 2)}" cy="{f(ny + 12 + oh * 0.75)}" rx="{f(6 + 2 * meow)}" ry="{f(oh / 4)}" fill="#ff8f9f" stroke="none"/>')
    else:
        s += f'<path d="M{f(nx)} {f(ny + 5)} v6 M{f(nx - 12)} {f(ny + 13)} q6 6 12 -2 q6 8 12 2" fill="none" stroke-width="4"/>'
    # الشوارب
    for k in (-1, 0, 1):
        s += f'<path d="M{f(cx + 70)} {f(cy + 26 + k * 7)} l46 {f(k * 9 - 2)}" stroke-width="3"/>'
    return s + "</g>"


def tail(root, sway=0.0, up=1.0, color="url(#catFur)"):
    """ذيل منحنٍ. sway: تمايل الطرف (−1..1)، up: ارتفاعه (0 ممدود للخلف، 1 مرفوع)."""
    x0, y0 = root
    tx = x0 - 90 + 40 * sway - 40 * (1 - up)
    ty = y0 - 150 * up + 40 * (1 - up)
    c1 = (x0 - 70, y0 - 6)
    c2 = (tx - 40 * up, ty + 60 * up)
    d = f"M{f(x0)} {f(y0)} C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(tx)} {f(ty)}"
    return SK.stroke(d, color, 26) + f'<circle cx="{f(tx)}" cy="{f(ty)}" r="10" fill="#e07f3a" stroke="none"/>'


def body_side(cx, cy, crouch=0.0):
    ry = 62 - 8 * crouch
    s = f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="138" ry="{f(ry)}" fill="url(#catFur)"/>'
    for dx in (-60, -25, 10):
        s += f'<path d="M{f(cx + dx)} {f(cy - ry + 4)} q6 20 0 34" fill="none" stroke="#e07f3a" stroke-width="9"/>'
    s += f'<ellipse cx="{f(cx + 96)}" cy="{f(cy + 10)}" rx="40" ry="{f(ry - 8)}" fill="url(#catWhite)" stroke-width="5"/>'
    s += f'<ellipse cx="{f(cx - 10)}" cy="{f(cy + ry - 14)}" rx="70" ry="14" fill="#fff4e6" stroke="none"/>'
    return s


def mirror(s, on):
    return f'<g transform="translate({W} 0) scale(-1 1)">{s}</g>' if on else s


# ------------------------------------------------------------------ منظر جانبي: وقوف/مشي/انحناء
def side(facing="R", walk=None, crouch=0.0, meow=0.0, blink=0.0, gaze=0.3, ear=0.0, sway=0.0, tail_up=1.0,
         head_dy=0.0, look_up=0.0, happy=False):
    """walk: طور المشي 0..1 أو None للوقوف. look_up: رفع الرأس نحو الأعلى (درجات سالبة)."""
    SK.CONTEXT["who"] = f"قطة/جانب{'' if walk is None else ' مشي'}"
    bob = 0.0 if walk is None else 4 * math.sin(4 * math.pi * walk)
    drop = 22 * crouch
    sh = (SH[0], SH[1] + drop + bob)
    hp = (HP[0], HP[1] + drop + bob)
    stride, lift = 34, 26

    def paw(base_x, ph):
        if walk is None:
            return (base_x, GY)
        p = (walk + ph) % 1.0
        if p < 0.5:                                     # تأرجح للأمام
            u = p / 0.5
            return (base_x - stride + 2 * stride * u, GY - lift * math.sin(math.pi * u))
        u = (p - 0.5) / 0.5                              # على الأرض تتراجع
        return (base_x + stride - 2 * stride * u, GY)

    out = ""
    # القوائم البعيدة
    out += leg((sh[0] - FAR_DX, sh[1]), paw(SH[0] - FAR_DX + 8, 0.5), FLEG, "url(#catFurD)", 30, -1, "قائمة أمامية بعيدة")
    out += leg((hp[0] + FAR_DX, hp[1]), paw(HP[0] + FAR_DX - 6, 0.0), HLEG, "url(#catFurD)", 32, -1, "قائمة خلفية بعيدة")
    out += tail((HP[0] - 34, HP[1] - 30 + drop + bob), sway, tail_up)
    out += body_side(302, 300 + drop + bob, crouch)
    out += leg(sh, paw(SH[0] + 8, 0.0), FLEG, "url(#catFur)", 32, -1, "قائمة أمامية قريبة")
    out += leg(hp, paw(HP[0] - 6, 0.5), HLEG, "url(#catFur)", 34, -1, "قائمة خلفية قريبة")
    out += head_side(452, 222 + drop * 0.8 + bob + head_dy, meow, blink, gaze, ear, happy, tilt=look_up)
    return mirror(out, facing == "L")


# ------------------------------------------------------------------ القفز (منظر جانبي)
def jump(facing="R", stage="stretch", sway=0.0):
    """stage: stretch (انطلاق، الجسم ممدود) / tuck (في الهواء) / land (هبوط، الأماميتان للأسفل).
    القوائم مرسومة نسبة إلى الجسم المائل ثم يُمال الكل؛ الحلّ العكسي يحفظ طول العظام."""
    SK.CONTEXT["who"] = f"قطة/قفز {stage}"
    ang = {"stretch": -16, "tuck": -4, "land": 14}[stage]
    if stage == "stretch":
        fp, fp2, hpw, hpw2 = (470, 360), (452, 372), (110, 380), (134, 390)
    elif stage == "tuck":
        fp, fp2, hpw, hpw2 = (420, 410), (404, 416), (240, 414), (256, 418)
    else:
        fp, fp2, hpw, hpw2 = (408, 432), (390, 432), (140, 418), (160, 424)
    out = ""
    out += leg((SH[0] - FAR_DX, SH[1]), fp2, FLEG, "url(#catFurD)", 30, -1, "قفز أمامية بعيدة")
    out += leg((HP[0] + FAR_DX, HP[1]), hpw2, HLEG, "url(#catFurD)", 32, -1, "قفز خلفية بعيدة")
    out += tail((HP[0] - 34, HP[1] - 30), sway, 0.25 if stage == "stretch" else 0.6)
    out += body_side(302, 300)
    out += leg(SH, fp, FLEG, "url(#catFur)", 32, -1, "قفز أمامية قريبة")
    out += leg(HP, hpw, HLEG, "url(#catFur)", 34, -1, "قفز خلفية قريبة")
    out += head_side(452, 222, 0, 0, 0.6)
    g = f'<g transform="rotate({ang} 300 330)">{out}</g>'
    return mirror(g, facing == "L")


# ------------------------------------------------------------------ الجلوس (منظر جانبي) — على القنفة
def sit(facing="R", meow=0.0, blink=0.0, gaze=0.3, ear=0.0, sway=0.0, look_up=0.0, head_dx=0.0, crouch=0.0):
    SK.CONTEXT["who"] = "قطة/جلوس"
    dy = 18 * crouch
    out = ""
    out += leg((368, 326 + dy), (372, GY), FLEG, "url(#catFurD)", 30, -1, "جلوس أمامية بعيدة")
    # الذيل ملتفّ على الأرض أمام الكفّين
    d = f"M250 {f(400 + dy * 0.3)} C200 440 330 452 420 432"
    tw = 30 * sway
    d = f"M250 {f(400 + dy * 0.3)} C190 446 {f(330 + tw)} 456 {f(430 + tw)} {f(430 - abs(tw) * 0.3)}"
    out += SK.stroke(d, "url(#catFur)", 26) + f'<circle cx="{f(430 + tw)}" cy="{f(430 - abs(tw) * 0.3)}" r="10" fill="#e07f3a" stroke="none"/>'
    # الجسم الجالس: إجاصة مائلة + فخذ دائري
    out += f'<ellipse cx="300" cy="{f(330 + dy)}" rx="92" ry="{f(98 - dy * 0.5)}" transform="rotate(-14 300 {f(330 + dy)})" fill="url(#catFur)"/>'
    out += f'<path d="M232 {f(300 + dy)} q8 18 0 34 M262 {f(276 + dy)} q8 18 0 34" fill="none" stroke="#e07f3a" stroke-width="9"/>'
    out += f'<ellipse cx="262" cy="{f(386 + dy * 0.4)}" rx="74" ry="{f(50 - dy * 0.3)}" fill="url(#catFur)"/>'
    out += f'<ellipse cx="356" cy="{f(330 + dy)}" rx="40" ry="{f(62 - dy * 0.4)}" fill="url(#catWhite)" stroke-width="5"/>'
    out += f'<ellipse cx="248" cy="{f(GY - 4)}" rx="34" ry="12" fill="url(#catFur)" stroke-width="5"/>'      # كفّ خلفية
    out += leg((390, 326 + dy), (394, GY), FLEG, "url(#catFur)", 32, -1, "جلوس أمامية قريبة")
    out += head_side(396 + head_dx, 196 + dy, meow, blink, gaze, ear, tilt=look_up)
    return mirror(out, facing == "L")


# ------------------------------------------------------------------ الاستلقاء في الفراش (منظر جانبي)
def lie(facing="R", blink=0.0, happy=False, sway=0.0, gaze=0.3, meow=0.0, settle=1.0):
    """settle: 0 = تنزل (الجسم أعلى قليلاً)، 1 = مستلقية ورأسها على حافة الفراش."""
    SK.CONTEXT["who"] = "قطة/استلقاء"
    up = 26 * (1 - settle)
    out = ""
    tw = 24 * sway
    out += SK.stroke(f"M190 {f(400 - up)} C150 440 {f(300 + tw)} 452 {f(420 + tw)} 438", "url(#catFur)", 24)
    out += f'<circle cx="{f(420 + tw)}" cy="438" r="10" fill="#e07f3a" stroke="none"/>'
    out += f'<ellipse cx="300" cy="{f(396 - up)}" rx="140" ry="{f(44 + up * 0.3)}" fill="url(#catFur)"/>'
    for dx in (-60, -25, 10):
        out += f'<path d="M{300 + dx} {f(356 - up)} q6 16 0 28" fill="none" stroke="#e07f3a" stroke-width="9"/>'
    out += f'<ellipse cx="402" cy="{f(424 - up * 0.5)}" rx="26" ry="11" fill="url(#catFur)" stroke-width="5"/>'
    out += f'<ellipse cx="370" cy="{f(428 - up * 0.5)}" rx="26" ry="11" fill="url(#catFur)" stroke-width="5"/>'
    out += head_side(452, 360 - up * 1.4, meow, blink, gaze, 0, happy, tilt=8 * settle)
    return mirror(out, facing == "L")


# ------------------------------------------------------------------ الأمام والخلف
def front(meow=0.0, blink=0.0, gaze=0.0, ear=0.0, sway=0.0, happy=False):
    SK.CONTEXT["who"] = "قطة/أمام"
    cx = 320
    out = ""
    out += SK.stroke(f"M{cx + 70} 400 C{cx + 150} 400 {f(cx + 160 + 20 * sway)} 330 {f(cx + 128 + 30 * sway)} 290", "url(#catFur)", 26)
    out += f'<circle cx="{f(cx + 128 + 30 * sway)}" cy="290" r="10" fill="#e07f3a" stroke="none"/>'
    out += f'<ellipse cx="{cx}" cy="348" rx="98" ry="84" fill="url(#catFur)"/>'
    out += f'<ellipse cx="{cx - 70}" cy="398" rx="44" ry="34" fill="url(#catFur)"/><ellipse cx="{cx + 70}" cy="398" rx="44" ry="34" fill="url(#catFur)"/>'
    out += f'<ellipse cx="{cx}" cy="350" rx="52" ry="66" fill="url(#catWhite)" stroke-width="5"/>'
    for sx in (-1, 1):
        out += leg((cx + sx * 30, GY - 105), (cx + sx * 30, GY), FLEG, "url(#catFur)", 32, -sx, "أمام قائمة")
    # الرأس المواجه
    hy = 206
    e1 = ear * 10
    out += (f'<path d="M{cx - 82} {hy - 20} L{f(cx - 76 - e1)} {hy - 104} L{cx - 22} {hy - 70} Z" fill="url(#catFur)"/>'
            f'<path d="M{cx + 82} {hy - 20} L{f(cx + 76 + e1)} {hy - 104} L{cx + 22} {hy - 70} Z" fill="url(#catFur)"/>'
            f'<path d="M{cx - 68} {hy - 36} L{f(cx - 70 - e1)} {hy - 88} L{cx - 34} {hy - 64} Z" fill="#ffb3bd" stroke="none"/>'
            f'<path d="M{cx + 68} {hy - 36} L{f(cx + 70 + e1)} {hy - 88} L{cx + 34} {hy - 64} Z" fill="#ffb3bd" stroke="none"/>')
    out += (f'<path d="M{cx - 92} {hy + 4} C{cx - 92} {hy - 66} {cx - 46} {hy - 84} {cx} {hy - 84} C{cx + 46} {hy - 84} {cx + 92} {hy - 66} {cx + 92} {hy + 4} '
            f'L{cx + 106} {hy + 22} L{cx + 86} {hy + 30} C{cx + 66} {hy + 74} {cx - 66} {hy + 74} {cx - 86} {hy + 30} L{cx - 106} {hy + 22} Z" fill="url(#catFur)"/>')
    for dx in (-22, 0, 22):
        out += f'<path d="M{cx + dx} {hy - 82} q-2 14 2 22" fill="none" stroke="#e07f3a" stroke-width="7"/>'
    out += f'<ellipse cx="{cx}" cy="{hy + 36}" rx="46" ry="30" fill="url(#catWhite)" stroke-width="5"/>'
    for sx in (-1, 1):
        out += f'<ellipse cx="{cx + sx * 58}" cy="{hy + 26}" rx="20" ry="12" fill="url(#catCheek)" stroke="none"/>'
    out += eye(cx - 38, hy - 4, 21, 26, gaze, blink, happy) + eye(cx + 38, hy - 4, 21, 26, gaze, blink, happy)
    out += f'<path d="M{cx - 10} {hy + 20} L{cx + 10} {hy + 20} L{cx} {hy + 30} Z" fill="#ff8f9f" stroke-width="4"/>'
    if meow > 0.05:
        oh = 6 + 22 * meow
        out += f'<ellipse cx="{cx}" cy="{f(hy + 38 + oh / 2)}" rx="{f(10 + 4 * meow)}" ry="{f(oh / 2)}" fill="#7a2f2a" stroke-width="5"/>'
    else:
        out += f'<path d="M{cx} {hy + 30} v6 M{cx - 13} {hy + 38} q7 7 13 -2 q6 9 13 2" fill="none" stroke-width="4"/>'
    for sx in (-1, 1):
        for k in (-1, 0, 1):
            out += f'<path d="M{cx + sx * 50} {hy + 36 + k * 7} l{sx * 50} {k * 8 - 2}" stroke-width="3"/>'
    return out


def back(sway=0.0, ear=0.0):
    SK.CONTEXT["who"] = "قطة/خلف"
    cx = 320
    out = ""
    for sx in (-1, 1):
        out += leg((cx + sx * 48, GY - 113), (cx + sx * 48, GY), HLEG, "url(#catFurD)", 32, -sx, "خلف قائمة")
    out += f'<ellipse cx="{cx}" cy="340" rx="100" ry="80" fill="url(#catFur)"/>'
    for dx in (-40, 0, 40):
        out += f'<path d="M{cx + dx - 14} 290 q14 10 28 0" fill="none" stroke="#e07f3a" stroke-width="9"/>'
    hy = 214
    e1 = ear * 10
    out += (f'<path d="M{cx - 80} {hy - 16} L{f(cx - 74 - e1)} {hy - 100} L{cx - 22} {hy - 66} Z" fill="url(#catFurD)"/>'
            f'<path d="M{cx + 80} {hy - 16} L{f(cx + 74 + e1)} {hy - 100} L{cx + 22} {hy - 66} Z" fill="url(#catFurD)"/>')
    out += f'<ellipse cx="{cx}" cy="{hy}" rx="90" ry="78" fill="url(#catFur)"/>'
    for dx in (-24, 0, 24):
        out += f'<path d="M{cx + dx} {hy - 60} q-2 20 2 34" fill="none" stroke="#e07f3a" stroke-width="7"/>'
    out += tail((cx, 380), sway * 1.2, 1.0).replace(f"M{f(cx)} 380.0", f"M{f(cx)} 380.0")
    return out


# ------------------------------------------------------------------ المعاينة
def render(items, outdir):
    os.makedirs(outdir, exist_ok=True)
    man = []
    for name, s, w, h in items:
        p = os.path.join(outdir, name)
        open(p + ".svg", "w").write(s)
        man.append({"svg": p + ".svg", "png": p + ".png", "w": w, "h": h})
    mf = os.path.join(outdir, "manifest.json")
    json.dump(man, open(mf, "w"))
    subprocess.run(["node", os.path.join(os.path.dirname(HERE), "render_svgs.js"), mf], check=True,
                   cwd=os.path.dirname(HERE))
    for m in man:
        os.remove(m["svg"])
    os.remove(mf)


def preview():
    from PIL import Image, ImageDraw
    out = os.path.join(HERE, "preview")
    tmp = os.path.join(out, "_f")
    SK.REPORT.clear()
    poses = [("front", svg(front())), ("side", svg(side())), ("back", svg(back())),
             ("sit_meow", svg(sit("L", meow=1.0, look_up=-10))), ("crouch", svg(side(crouch=1.0, tail_up=0.4))),
             ("jump_stretch", svg(jump(stage="stretch"))), ("jump_land", svg(jump(stage="land"))), ("lie", svg(lie(happy=True)))]
    render([(n, s, W, H) for n, s in poses], tmp)
    sheet = Image.new("RGB", (W * 4, H * 2 + 60), (255, 248, 238))
    d = ImageDraw.Draw(sheet)
    for i, (n, _) in enumerate(poses):
        im = Image.open(os.path.join(tmp, n + ".png"))
        sheet.paste(im, ((i % 4) * W, (i // 4) * (H + 30) + 30), im)
        d.text(((i % 4) * W + 20, (i // 4) * (H + 30) + 8), n, fill=(90, 60, 40))
    sheet.save(os.path.join(out, "cat-sheet.png"))
    # مقطع: مشي ← انحناء ← قفز ← مشي ← دوران ← استلقاء ← مواء
    fr = []
    for i in range(48):
        fr.append(svg(side(walk=(i / 16) % 1, sway=math.sin(i / 5), ear=math.sin(i / 3) * 0.3)))
    for i in range(10):
        fr.append(svg(side(crouch=min(1, i / 6), tail_up=0.4)))
    for st, n in (("stretch", 5), ("tuck", 5), ("land", 5)):
        fr += [svg(jump(stage=st))] * n
    for i in range(32):
        fr.append(svg(side(walk=(i / 16) % 1, sway=math.sin(i / 5))))
    for v in ("back", "L", "front"):
        for i in range(5):
            fr.append(svg(back(sway=0.3)) if v == "back" else svg(side("L")) if v == "L" else svg(front()))
    for i in range(14):
        fr.append(svg(lie(settle=min(1, i / 10), sway=math.sin(i / 4) * 0.5)))
    for i in range(24):
        fr.append(svg(lie(happy=i > 6, blink=0.0, sway=math.sin(i / 6) * 0.4)))
    for i in range(30):
        m = max(0, math.sin((i % 10) / 10 * math.pi)) if i < 30 else 0
        fr.append(svg(sit("L", meow=m, look_up=-10, ear=math.sin(i / 2) * 0.4, sway=math.sin(i / 6))))
    uniq = {}
    seq = []
    for s in fr:
        k = uniq.setdefault(s, f"f{len(uniq):04d}")
        seq.append(k)
    render([(k, s, W, H) for s, k in uniq.items()], tmp)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as fh:
        for k in seq:
            fh.write(f"file '{k}.png'\nduration {1 / 15:.4f}\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-filter_complex", f"color=c=0xfff8ee:s={W}x{H}:r=30[bg];[bg][0]overlay=shortest=1,format=yuv420p", "-r", "30", "-c:v", "libx264", "-crf", "20",
                    os.path.join(out, "cat-moves.mp4")], check=True, cwd=tmp)
    # تمرير لوحة فحص على خلفية فاتحة للمقطع
    subprocess.run(["rm", "-rf", tmp])
    SK.report("(القطة)")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        preview()
