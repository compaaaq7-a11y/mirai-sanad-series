"""معاينة الأسلوب السينمائي: الافتتاح المظلم بالطفل عند النافذة، الأم تمشي في الأزقّة، مسرح ظلّ للحكاية، اللقاء في الشروق."""
import sys, json
import look as L
import cine as C
S = sys.argv[1]


def svg(b):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">{L.defs()}{b}</svg>'


def put(s, x, y, sc, flip=False):
    return f'<g transform="translate({x},{y}) scale({-sc if flip else sc},{sc})">{s}</g>'


t = 2.0
out = L.dark_bg(t, 0.2) + C.city_night(t, 1350, 4) + L.orb(820, 520, 16, "#FFE6B0") + L.dust(t, 40, 9, col="#FFE6B0", speed=0.4)
f1 = (f'<rect x="-900" y="-900" width="2880" height="3720" fill="#020406"/>' + C.window(t, 540, 820, 640, 780, out)
      + L.beam(820, 520, 10, 600, 1500, 28, "beamA", 0.35) + put(C.child(t, "sit", rim=0.9, rimcol="#9FE3E6", look_up=0.6), 470, 1270, 1.1)
      + L.dust(t, 60, 1) + L.finish(t, 0.05))
sub = C.mother(4.0, walk=1.0, wind=0.9, rim=0.9)
f2 = (L.dark_bg(4, 0.6) + C.city_night(4, 1300, 8, lit=0.15) + L.beam(300, -50, 60, 520, 1700, 12, op=0.8) + L.beam(800, -50, 40, 420, 1700, -10, op=0.5) + L.floor()
      + L.smoke(4, op=0.45) + L.reflection(sub, 540, 1500, 1.15) + put(sub, 540, 1500, 1.15) + L.dust(4, 80, 3) + L.flare(300, 110, 1300, op=0.45) + L.finish(4, 0.15))
tale = (f'<rect x="200" y="400" width="700" height="1000" fill="none"/>' + put(C.child(8, "stand", rim=0), 470, 1260, 1.5)
        + f'<path d="M560,880 L660,800" stroke="{L.INK}" stroke-width="10" stroke-linecap="round"/>' + L.orb(664, 792, 10, "#FFB347"))
f3 = (L.dark_bg(8, 0.2) + C.shadow_stage(540, 900, 380, tale) + L.dust(8, 70, 7, col="#FFE6B0", frozen=True)
      + put(C.child(8, "stand", rim=1.0, rimcol=L.AMBER, look_up=0.4), 870, 2050, 2.2, flip=True) + L.finish(8, 0.4))
f4 = (L.sunrise_bg(14) + L.beam(540, 1180, 80, 1400, 1200, 180, "beamA", 0.3)
      + put(C.mother(14, 0, 1.3, col="#1A0E0A", arms=0.85, carry=False, kneel=1.0, shawl_len=1.3), 600, 1560, 0.75)
      + put(C.child(14, "run", walk=0.4, col="#1A0E0A", arms=0.8), 500, 1560, 0.75)
      + L.dust(14, 70, 9, col="#FFE6B0") + L.flare(540, 1180, 1800, "#FFC27A", 0.7) + L.finish(14, 1.0))
man = []
for n, b in (("c1", f1), ("c2", f2), ("c3", f3), ("c4", f4)):
    open(f"{S}/{n}.svg", "w").write(svg(b)); man.append({"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": 1080, "h": 1920})
json.dump(man, open(f"{S}/m.json", "w"))
