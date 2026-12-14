"""الخلفية الخيالية 1920×1080: سماء حبرية، قمر كريمي يذوب، جزر طائرة، آلة إبريق الأيسكريم، حزام سحابي."""
import math
from cats import *

W, H = 1920, 1080
GROUND = 905


def stars():
    out = []
    for i in range(150):
        x = (i * 397 + 113) % 4400 - 1240
        y = (i * 211 + 57) % 2100 - 1450
        s = 3 + (i * 7) % 6
        out.append(line(f"M{x},{y-s} Q{x+1},{y-1} {x+s},{y} Q{x+1},{y+1} {x},{y+s} Q{x-1},{y+1} {x-s},{y} Q{x-1},{y-1} {x},{y-s}Z", 1, CREAM, CREAM))
    return "".join(out)


MOON_STOP = (1400, 250)


def moon(bite=False, c=MOON_STOP, spin=0.0, drip=1.0):
    """قمر كريمي يدور (spin درجة) ويقطر (drip 0–1 طول القطرات)."""
    cx, cy, r = c[0], c[1], 175
    out = []
    drips = (f"M{cx-150},{cy+80} Q{cx-150},{cy+170} {cx-128},{cy+172} Q{cx-112},{cy+170} {cx-112},{cy+130} "
             f"Q{cx-90},{cy+250} {cx-66},{cy+250} Q{cx-44},{cy+246} {cx-50},{cy+160} Q{cx-20},{cy+200} {cx+10},{cy+190} "
             f"Q{cx+40},{cy+300} {cx+66},{cy+298} Q{cx+92},{cy+292} {cx+80},{cy+170} Q{cx+120},{cy+180} {cx+150},{cy+90}Z")
    if drip > 0.02:
        out.append(f'<g transform="translate({cx},{cy}) scale(1,{drip:.3f}) translate({-cx},{-cy})">' + shape(drips, CREAM, 4) + "</g>")
    d = blob(cx, cy, r, r * 0.97, seed=17, amp=0.03, n=14)
    tex = []
    for (x, y, rr) in ((-60, -40, 26), (50, 30, 18), (-20, 70, 14), (70, -70, 12), (-90, 40, 10), (100, 60, 16)):
        tex.append(line(blob(cx + x, cy + y, rr, rr * 0.8, seed=x, amp=0.08, n=8), 1.4))
    for k in range(9):                                        # حبيبات فانيلا
        a = k * 2.4
        tex.append(f'<ellipse cx="{cx + math.cos(a)*110*(0.4+0.06*k):.0f}" cy="{cy + math.sin(a)*100*(0.4+0.06*k):.0f}" rx="3" ry="1.6" fill="{INK}"/>')
    tex = f'<g transform="rotate({spin:.1f} {cx} {cy})">' + "".join(tex) + "</g>"
    if bite:
        out.append(f'<clipPath id="bite"><path d="M-3000,-3000 H5000 V5000 H-3000Z {blob(cx+150, cy-150, 70, 64, seed=2, amp=0.03, n=10)} {blob(cx+40, cy-185, 52, 48, seed=3, amp=0.03, n=10)}" clip-rule="evenodd"/></clipPath>')
        out.append(f'<g clip-path="url(#bite)">{shape(d, CREAM, 4)}{tex}</g>')
        out.append(line(f"M{cx+92},{cy-118} q16,-8 26,6 q10,-14 30,-6 M{cx+10},{cy-150} q14,-6 22,4 q10,-10 26,-4", 3))
    else:
        out.append(shape(d, CREAM, 4) + tex)
    return "".join(out)


def island(cx, cy, rx, ry, col, seed):
    top = blob(cx, cy, rx, ry, seed=seed, amp=0.06, n=10)
    under = f"M{cx-rx*0.9:.0f},{cy} Q{cx-rx*0.5:.0f},{cy+ry*3.2:.0f} {cx:.0f},{cy+ry*3.4:.0f} Q{cx+rx*0.5:.0f},{cy+ry*3.2:.0f} {cx+rx*0.9:.0f},{cy}Z"
    return shape(under, col, 3) + line(f"M{cx-rx*0.4:.0f},{cy+ry*1.2:.0f} q10,{ry*0.8:.0f} 0,{ry*1.4:.0f} M{cx+rx*0.3:.0f},{cy+ry:.0f} q-8,{ry:.0f} 4,{ry*1.6:.0f}", 1.3) + shape(top, col, 3)


def gear(cx, cy, r, ang, fill, teeth=10):
    pts = []
    for k in range(teeth * 2):
        a = math.radians(ang) + math.pi * k / teeth
        rr = r if k % 2 == 0 else r * 0.78
        for da in (-0.12, 0.12):
            pts.append((cx + rr * math.cos(a + da), cy + rr * math.sin(a + da)))
    d = "M" + " L".join(f(p) for p in pts) + "Z"
    return (shape(d, fill, 3.5) + f'<circle cx="{cx}" cy="{cy}" r="{r*0.3:.0f}" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>'
            + f'<circle cx="{cx}" cy="{cy}" r="{r*0.1:.0f}" fill="{INK}"/>')


def machine(lid=0.5, shake=(0, 0), t=0.0, spin=0.0, work=0.0):
    """آلة الأيسكريم: جسم معدني مبرشم، قمع تغذية علوي، مدخنة، تروس ومكابس، لوحة أضواء وذراع، وفوّهة «سوفت سيرف».
    spin = زاوية دوران التروس، work = 0 معطّلة … 1 تعمل (أضواء ودخان ومكابس)."""
    out = []
    # الأنبوب الملتفّ نحو السماء (من خلف الآلة)
    pipe = "M520,400 C560,250 700,260 660,140 S560,20 640,-30"
    out.append(f'<path d="{pipe}" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/><path d="{pipe}" fill="none" stroke="{SAGE}" stroke-width="24" stroke-linecap="round"/>')
    for k in range(4):
        out.append(line(f"M{560+k*25},{300-k*45} l18,10", 3))
    out.append(shape(blob(640, -40, 36, 22, seed=5, amp=0.05), SAGE, 3.5))
    # المدخنة والدخان
    out.append(shape("M150,410 L156,210 Q186,200 214,210 L220,410Z", SAGE, 4))
    out.append(shape("M140,214 Q185,186 230,214 L226,236 Q185,222 144,236Z", INK, 3))
    out.append(line("M160,300 h52 M158,360 h56", 2))
    for k in range(4):
        a = (t * 0.7 + k * 0.25) % 1.0
        if work > 0.05 or k == 0:
            r = 16 + a * 34
            op = (1 - a) * (0.95 if work > 0.05 else 0.4)
            out.append(f'<g opacity="{op:.2f}">' + shape(blob(185 + a * 50 + 8 * math.sin(a * 9 + k), 180 - a * 190, r, r * 0.8, seed=k + 20, amp=0.12, n=9), CREAM, 3) + "</g>")
    # قمع التغذية العلوي
    out.append(shape("M270,250 Q375,232 480,250 L412,372 L338,372Z", CREAM, 4))
    out.append(line("M292,262 Q375,250 458,262 M318,300 h112 M336,336 h78", 1.6))
    # المكابس فوق الجسم
    for k, x0 in enumerate((250, 500)):
        h = 26 + (18 * abs(math.sin(t * 6 + k * 1.6)) if work > 0.05 else 0)
        out.append(shape(f"M{x0-12},{390-h-40} h24 v{h+40} h-24Z", CREAM, 3))
        out.append(shape(f"M{x0-24},{390-h-52} h48 v16 h-48Z", LIME, 3))
    # الجسم المعدني
    body = smooth_closed([(120, 400), (300, 380), (600, 395), (618, 600), (606, 860), (370, 872), (128, 860), (110, 620)])
    out.append(shape(body, PINK, 5))
    out.append(line("M130,470 Q360,455 604,468 M126,780 Q360,792 608,778 M362,470 V780", 2))
    for x, y in ((140, 420), (360, 410), (585, 418), (140, 840), (360, 850), (590, 840), (140, 620), (595, 620)):
        out.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{CREAM}" stroke="{INK}" stroke-width="2"/>')
    # التروس (يسار) خلف نافذة
    out.append(shape(blob(240, 625, 105, 140, seed=11, amp=0.03, n=12), INK, 3))
    out.append(gear(215, 570, 62, spin, LIME, 10))
    out.append(gear(285, 680, 44, -spin * 1.4 + 18, CREAM, 8))
    out.append(gear(200, 715, 30, spin * 2.0, SAGE, 7))
    out.append(line(blob(240, 625, 105, 140, seed=11, amp=0.03, n=12), 4))
    # عين المقياس (يمين)
    out.append(shape(blob(485, 560, 92, 90, seed=12, amp=0.03, n=12), SAGE, 4))
    out.append(eye(485, 560, 66, (0.5, 0.2), lid, 0.2, CREAM, PINK, seed=61))
    for k in range(9):
        a = math.radians(160 + k * 27)
        out.append(line(f"M{485+math.cos(a)*76:.0f},{560+math.sin(a)*76:.0f} l{math.cos(a)*10:.0f},{math.sin(a)*10:.0f}", 2.6))
    # لوحة الأضواء والذراع
    out.append(shape("M392,700 H590 V772 H392Z", CREAM, 3.5))
    for k, col in enumerate((PINK, LIME, CREAM, LIME)):
        on = work > 0.05 and int(t * 6 + k) % 2 == 0
        out.append(f'<circle cx="{420+k*44}" cy="{736}" r="15" fill="{col if on else SAGE}" stroke="{INK}" stroke-width="3"/>')
        if on:
            out.append(f'<circle cx="{420+k*44-5}" cy="{731}" r="4" fill="{CREAM}"/>')
    la = -35 + 60 * work + (6 * math.sin(t * 9) if work > 0.05 else 0)
    out.append(f'<g transform="rotate({la:.1f} 330 830)">' + line("M330,830 L330,760", 10, INK) + line("M330,830 L330,760", 5, SAGE)
               + f'<circle cx="330" cy="756" r="14" fill="{PINK}" stroke="{INK}" stroke-width="3"/></g>')
    out.append(f'<circle cx="330" cy="830" r="9" fill="{INK}"/>')
    # الفوّهة: أنبوب جانبي ينتهي برأس «سوفت سيرف» نجمي
    noz = "M600,560 C650,556 690,566 704,600 L728,626 L700,640 L680,616 C668,596 640,592 604,598Z"
    out.append(shape(noz, CREAM, 4))
    out.append(line("M620,566 v30 M640,564 v30 M660,570 v30", 1.4))
    star = smooth_closed([(SPOUT_X + 18 * math.cos(math.radians(a)) * (1 if k % 2 == 0 else 0.6), SPOUT_Y - 6 + 18 * math.sin(math.radians(a)) * (1 if k % 2 == 0 else 0.6)) for k, a in enumerate(range(0, 360, 36))])
    out.append(shape(star, LIME, 3.5))
    # القاعدة والأقدام
    out.append(shape(blob(365, 878, 270, 26, seed=4, amp=0.03), SAGE, 4))
    for x, fc in ((170, -1), (300, -1), (430, 1), (560, 1)):
        out.append(shoe((x, 912), fc, 1.5))
    return f'<g transform="translate({shake[0]:.1f},{shake[1]:.1f})">' + "".join(out) + "</g>"


SPOUT_X, SPOUT_Y = 722, 640


CONV_Y, CONV_X0, CONV_X1 = 560, 760, 1640


def conveyor(off=0.0):
    """حزام سحابي مرتفع يمتدّ من الفوّهة إلى طاولة الزبون، على أعمدة حبرية. off = إزاحة الغيوم (حركة الحزام)."""
    y = CONV_Y
    out = []
    for xx in (820, 1180, 1560):
        out.append(line(f"M{xx},{y+40} q-20,{(GROUND-y)/2:.0f} 6,{GROUND-y-40}", 9))
        out.append(line(f"M{xx},{y+40} q-20,{(GROUND-y)/2:.0f} 6,{GROUND-y-40}", 4, SAGE))
    out.append(shape(f"M{CONV_X0},{y} H{CONV_X1} Q{CONV_X1+30},{y+20} {CONV_X1},{y+44} H{CONV_X0} Q{CONV_X0-30},{y+20} {CONV_X0},{y}Z", INK, 3))
    out.append(f'<clipPath id="convc"><rect x="{CONV_X0-40}" y="{y-60}" width="{CONV_X1-CONV_X0+80}" height="120"/></clipPath><g clip-path="url(#convc)">')
    o = off % 74
    for k in range(-1, 13):
        out.append(shape(blob(780 + k * 74 + o, y - 4, 44, 24, seed=k % 13 + 30, amp=0.1, n=9), BLUE, 3))
        out.append(line(f"M{760 + k*74 + o:.0f},{y-14} q14,-6 28,0", 1.6, CREAM))
    return "".join(out) + "</g>"


def ground():
    pts = [(x, GROUND + 14 * math.sin(x / 140) - 6) for x in range(-1560, 3600, 120)] + [(3600, H + 900), (-1560, H + 900)]
    d = "M" + " L".join(f(p) for p in pts) + "Z"
    out = [shape(d, LIME, 5)]
    for k in range(150):                                       # رشّات ملوّنة
        x, y = (k * 331) % 5000 - 1500, GROUND + 30 + (k * 97) % 400
        col = (PINK, CREAM, INK)[k % 3]
        a = (k * 47) % 180
        out.append(f'<rect x="{x}" y="{y}" width="16" height="5" rx="2.5" fill="{col}" transform="rotate({a} {x+8} {y+2})"/>')
    return "".join(out)


def counter():
    x = 1760
    return (shape(f"M{x-130},{GROUND-150} H{x+130} V{GROUND-110} H{x-130}Z", PINK, 4)
            + shape(f"M{x-100},{GROUND-110} H{x+100} L{x+90},{GROUND} H{x-90}Z", CREAM, 4)
            + line(f"M{x-60},{GROUND-90} v70 M{x},{GROUND-90} v70 M{x+60},{GROUND-90} v70", 1.5))


def sky(bite=False, mc=MOON_STOP, spin=0.0, drip=1.0):
    return (f'<rect x="-2500" y="-2500" width="7000" height="6000" fill="{INK}"/>' + stars() + moon(bite, mc, spin, drip)
            + island(-120, 140, 90, 26, PINK, 1) + island(980, 120, 60, 18, LIME, 2) + island(1060, 470, 60, 18, PINK, 3)
            + island(720, 330, 40, 12, SAGE, 4) + island(-300, -300, 80, 22, LIME, 5) + island(2300, -500, 90, 24, PINK, 6)
            + island(1300, -900, 60, 16, SAGE, 7) + island(2400, 300, 70, 20, LIME, 8))


FX0, FX1 = 60, 1636          # حدّا المصنع: جدار البداية (يسار) وجدار النهاية (يمين)
ROOF = 40


def factory_back():
    """هيكل المصنع خلف الآلة: سقف منشاري على جملون شبكي، جدار البداية بباب الدخول، جدار النهاية بنافذة التسليم."""
    out = []
    # الجملون الشبكي (يُرى القمر من خلاله)
    out.append(shape(f"M{FX0-20},{ROOF} H{FX1+60} v14 H{FX0-20}Z", PINK, 3.5))
    out.append(shape(f"M{FX0-20},{ROOF+70} H{FX1+60} v12 H{FX0-20}Z", PINK, 3.5))
    zz = " ".join(f"M{x},{ROOF+14} L{x+60},{ROOF+70} L{x+120},{ROOF+14}" for x in range(FX0, FX1, 120))
    out.append(line(zz, 9, INK) + line(zz, 4, SAGE))
    # السقف المنشاري
    d = f"M{FX0-40},{ROOF}"
    for x in range(FX0 - 40, FX1 + 60, 140):
        d += f" L{x},{ROOF-70} L{x+20},{ROOF-70} L{min(x+140, FX1+60)},{ROOF}"
    d += f" L{FX1+60},{ROOF+2} L{FX0-40},{ROOF+2}Z"
    out.append(shape(d, PINK, 4))
    for x in range(FX0 - 40, FX1 + 60, 140):              # زجاج المناور
        out.append(shape(f"M{x+4},{ROOF-62} L{x+18},{ROOF-62} L{x+18},{ROOF-8}Z", CREAM, 2))
    # جدار البداية: كتلة عريضة بباب دخول مقوّس مغلق وسهم أخضر نحو بداية الخطّ
    wall = f"M-320,{ROOF-20} L{FX0},{ROOF-20} L{FX0+10},{GROUND+4} L-320,{GROUND+4}Z"
    out.append(shape(wall, CREAM, 5))
    for y in range(ROOF + 40, GROUND, 70):
        off = 0 if (y // 70) % 2 else 40
        out.append(line(f"M-320,{y} H{FX0+4} " + " ".join(f"M{x},{y} v70" for x in range(-300 + off, FX0, 80)), 1.2))
    out.append(shape(f"M-230,{GROUND} V560 Q-115,420 0,560 V{GROUND}Z", INK, 4))
    out.append(shape(f"M-210,{GROUND} V570 Q-115,450 -20,570 V{GROUND}Z", SAGE, 3))
    out.append(line(f"M-115,465 V{GROUND} M-210,700 H-20", 3))
    out.append(f'<circle cx="-90" cy="740" r="9" fill="{LIME}" stroke="{INK}" stroke-width="3"/>')
    arrow = "M-250,300 H-80 V262 L0,330 L-80,398 V360 H-250Z"
    out.append(shape(arrow, LIME, 4))
    # جدار النهاية: كتلة طوب بنافذة تسليم كبيرة، والزبون والطاولة أمامها
    x0 = FX1
    out.append(shape(f"M{x0},{ROOF-20} L2400,{ROOF-20} L2400,{GROUND+4} L{x0-6},{GROUND+4}Z", CREAM, 5))
    for y in range(ROOF + 40, GROUND, 70):
        off = 0 if (y // 70) % 2 else 40
        out.append(line(f"M{x0},{y} H2400 " + " ".join(f"M{x},{y} v70" for x in range(x0 + 20 + off, 2400, 80)), 1.2))
    out.append(shape(f"M{x0+24},440 H1930 V770 H{x0+24}Z", SAGE, 5))          # فتحة النافذة
    out.append(shape(f"M{x0+40},456 H1914 V770 H{x0+40}Z", INK, 3))
    out.append(line(f"M{x0+40},600 H1914", 2, SAGE))
    out.append(line(f"M2050,300 h200 M2050,330 h160", 3))
    return "".join(out)


def factory_front():
    """مظلّة مخطّطة فوق نافذة التسليم خارج المصنع (نهاية الخطّ)."""
    out = []
    x0, x1, y = FX1 + 10, FX1 + 310, 410
    for k, x in enumerate(range(x0, x1, 40)):
        out.append(shape(f"M{x},{y} H{x+40} L{x+40},{y+40} Q{x+20},{y+58} {x},{y+40}Z", PINK if k % 2 == 0 else CREAM, 3))
    out.append(shape(f"M{x0-6},{y-14} H{x1+4} V{y+4} H{x0-6}Z", INK, 2))
    return "".join(out)


def background(bite=False, lid=0.5, shake=(0, 0), off=0.0, t=0.0, spin=0.0, work=0.0, moon_state=(MOON_STOP, 0.0, 1.0)):
    return sky(bite, *moon_state) + ground() + factory_back() + machine(lid, shake, t, spin, work) + conveyor(off) + counter() + factory_front()


def svg(inner, w=W, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{inner}</svg>'
