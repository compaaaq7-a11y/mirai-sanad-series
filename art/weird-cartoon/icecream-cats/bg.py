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
        if 1340 < x < 1780 and y < 470:
            continue
        out.append(line(f"M{x},{y-s} Q{x+1},{y-1} {x+s},{y} Q{x+1},{y+1} {x},{y+s} Q{x-1},{y+1} {x-s},{y} Q{x-1},{y-1} {x},{y-s}Z", 1, CREAM, CREAM))
    return "".join(out)


def moon(bite=False):
    cx, cy, r = 1560, 250, 175
    out = []
    drips = (f"M{cx-150},{cy+80} Q{cx-150},{cy+170} {cx-128},{cy+172} Q{cx-112},{cy+170} {cx-112},{cy+130} "
             f"Q{cx-90},{cy+250} {cx-66},{cy+250} Q{cx-44},{cy+246} {cx-50},{cy+160} Q{cx-20},{cy+200} {cx+10},{cy+190} "
             f"Q{cx+40},{cy+300} {cx+66},{cy+298} Q{cx+92},{cy+292} {cx+80},{cy+170} Q{cx+120},{cy+180} {cx+150},{cy+90}Z")
    out.append(shape(drips, CREAM, 4))
    d = blob(cx, cy, r, r * 0.97, seed=17, amp=0.03, n=14)
    if bite:
        out.append(f'<clipPath id="bite"><path d="M0,0 H{W} V{H} H0Z {blob(cx+150, cy-150, 70, 64, seed=2, amp=0.03, n=10)} {blob(cx+40, cy-185, 52, 48, seed=3, amp=0.03, n=10)}" clip-rule="evenodd"/></clipPath>')
        out.append(f'<g clip-path="url(#bite)">{shape(d, CREAM, 4)}</g>')
        out.append(line(f"M{cx+92},{cy-118} q16,-8 26,6 q10,-14 30,-6 M{cx+10},{cy-150} q14,-6 22,4 q10,-10 26,-4", 3))
    else:
        out.append(shape(d, CREAM, 4))
    for (x, y, rr) in ((-60, -40, 26), (50, 30, 18), (-20, 70, 14), (70, -70, 12), (-90, 40, 10)):
        out.append(line(blob(cx + x, cy + y, rr, rr * 0.8, seed=x, amp=0.08, n=8), 1.4))
    for k in range(9):                                        # حبيبات فانيلا
        a = k * 2.4
        out.append(f'<ellipse cx="{cx + math.cos(a)*110*(0.4+0.06*k):.0f}" cy="{cy + math.sin(a)*100*(0.4+0.06*k):.0f}" rx="3" ry="1.6" fill="{INK}"/>')
    return "".join(out)


def island(cx, cy, rx, ry, col, seed):
    top = blob(cx, cy, rx, ry, seed=seed, amp=0.06, n=10)
    under = f"M{cx-rx*0.9:.0f},{cy} Q{cx-rx*0.5:.0f},{cy+ry*3.2:.0f} {cx:.0f},{cy+ry*3.4:.0f} Q{cx+rx*0.5:.0f},{cy+ry*3.2:.0f} {cx+rx*0.9:.0f},{cy}Z"
    return shape(under, col, 3) + line(f"M{cx-rx*0.4:.0f},{cy+ry*1.2:.0f} q10,{ry*0.8:.0f} 0,{ry*1.4:.0f} M{cx+rx*0.3:.0f},{cy+ry:.0f} q-8,{ry:.0f} 4,{ry*1.6:.0f}", 1.3) + shape(top, col, 3)


def machine(lid=0.5, shake=(0, 0)):
    """آلة إبريق: جسم وردي، عين مقياس ناعسة، أنابيب، فوّهة تُخرج الأيسكريم."""
    x, y = 360, 560
    out = []
    pipe = f"M{x+40},{y-170} C{x+60},{y-330} {x+260},{y-300} {x+230},{y-420} S{x+120},{y-520} {x+200},{y-560}"
    out.append(f'<path d="{pipe}" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round"/><path d="{pipe}" fill="none" stroke="{SAGE}" stroke-width="24" stroke-linecap="round"/>')
    for k in range(5):
        out.append(line(f"M{x+80+k*30},{y-280-k*40} l18,10", 3))
    out.append(shape(blob(x + 200, y - 572, 36, 22, seed=5, amp=0.05), SAGE, 3.5))          # فم الأنبوب نحو القمر
    body = blob(x, y, 210, 175, seed=19, amp=0.06, n=13)
    spout = f"M{x+180},{y+30} C{x+300},{y+10} {x+320},{y+110} {x+360},{y+150} L{x+386},{y+124} C{x+350},{y+60} {x+320},{y-60} {x+190},{y-40}Z"
    out.append(shape(spout, CREAM, 4))
    handle = f"M{x-190},{y-80} C{x-330},{y-110} {x-330},{y+120} {x-180},{y+90}"
    out.append(f'<path d="{handle}" fill="none" stroke="{INK}" stroke-width="40" stroke-linecap="round"/><path d="{handle}" fill="none" stroke="{CREAM}" stroke-width="28" stroke-linecap="round"/>')
    out.append(shape(body, PINK, 5))
    out.append(shape(blob(x, y - 170, 90, 30, seed=8, amp=0.04), CREAM, 4))
    out.append(shape(blob(x, y - 206, 26, 22, seed=9, amp=0.06), LIME, 3.5))
    out.append(line(f"M{x-150},{y+60} q40,30 90,24 M{x-120},{y-100} q20,-14 44,-12 M{x+80},{y+110} q30,6 50,-6", 1.4))
    out.append(eye(x - 20, y - 10, 62, (0.5, 0.2), lid, 0.2, CREAM, PINK, seed=61))                 # عين المقياس
    for k in range(7):
        a = math.radians(200 + k * 20)
        out.append(line(f"M{x-20+math.cos(a)*70:.0f},{y-10+math.sin(a)*70:.0f} l{math.cos(a)*10:.0f},{math.sin(a)*10:.0f}", 2.4))
    out.append(shape(blob(x + 10, y + 190, 150, 26, seed=4, amp=0.04), SAGE, 4))              # قاعدة
    for k in (-1, 1):
        out.append(shoe((x + 10 + k * 110, y + 228), k, 1.6))
    return f'<g transform="translate({shake[0]:.1f},{shake[1]:.1f})">' + "".join(out) + "</g>"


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
        out.append(shape(blob(780 + k * 74 + o, y - 4, 44, 24, seed=k % 13 + 30, amp=0.1, n=9), CREAM, 3))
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


def sky(bite=False):
    return (f'<rect x="-2500" y="-2500" width="7000" height="6000" fill="{INK}"/>' + stars() + moon(bite)
            + island(250, 170, 90, 26, PINK, 1) + island(980, 120, 60, 18, LIME, 2) + island(1260, 380, 70, 20, PINK, 3)
            + island(720, 330, 40, 12, SAGE, 4) + island(-300, -300, 80, 22, LIME, 5) + island(2300, -500, 90, 24, PINK, 6)
            + island(1300, -900, 60, 16, SAGE, 7) + island(2400, 300, 70, 20, LIME, 8))


def background(bite=False, lid=0.5, shake=(0, 0), off=0.0):
    return sky(bite) + ground() + machine(lid, shake) + conveyor(off) + counter()


def svg(inner, w=W, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{inner}</svg>'
