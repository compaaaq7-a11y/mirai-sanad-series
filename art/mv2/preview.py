"""معاينة الأسلوب: الطفل ينتظر عند النافذة، الأم في السوق، الوزّة والبطّة «واك واك»، لقاء الباب الذهبي."""
import sys, json
import look as L
import chars as C
import world as Wd
S = sys.argv[1]


def svg(b):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">{L.defs()}{b}</svg>'


def put(s, x, y, sc, flip=False):
    return f'<g transform="translate({x},{y}) scale({-sc if flip else sc},{sc})">{s}</g>'


t = 2.0
f1 = (Wd.room(t, 1.0, 0.55) + Wd.stool(660, 1260) + put(C.child(t, "sit", "sad", look=(-0.6, -0.8)), 620, 1440, 1.25)
      + L.dust(t, 40, 2, col="#FFE6B0", speed=0.3) + L.finish(t, 0.4))
f2 = (Wd.sky() + Wd.buildings(t, 1460, 5, lit=0.4) + Wd.stall(200, 1500, 0) + Wd.stall(900, 1500, 1) + Wd.ground(1480)
      + Wd.lantern(540, 360, t) + put(C.mother(4.3, walk=1.0, look=(1, 0)), 520, 1760, 1.35)
      + L.beam(900, -100, 80, 700, 2200, 18, "beamA", 0.5) + L.dust(t, 50, 4, col="#FFE6B0") + L.finish(t, 0.8))
f3 = (f'<rect width="1080" height="1920" fill="{C.lg("bgw", [(0, "#F6D3A0"), (1, "#E8A25E")])}"/>' + L.orb(540, 700, 60, "#FFF1CF", 0.5)
      + put(C.goose(t, honk=1.0), 420, 1320, 2.4) + put(C.duck(t, honk=0.8), 780, 1380, 2.2, flip=True)
      + f'<g transform="translate(540,1880) scale(2.4)">{C.bag(0, -150, t, peek=0)}</g>' + L.dust(t, 60, 5, col="#FFFFFF") + L.finish(t, 0.9))
f4 = (f'<rect x="-900" y="-900" width="2880" height="3720" fill="#3A2A20"/>' + Wd.door(t, 1.0) + Wd.ground(1480, "#6E4A32", "#3A2618", "flr2")
      + put(C.mother(t, carry=False, arms=0.9, expr="happy"), 600, 1500, 1.0) + put(C.child(t, "stand", "happy", arms=0.9, walk=0), 470, 1640, 1.05)
      + L.dust(t, 70, 6, col="#FFE6B0") + L.flare(540, 1200, 1800, "#FFC27A", 0.6) + L.finish(t, 1.0))
man = []
for n, b in (("p1", f1), ("p2", f2), ("p3", f3), ("p4", f4)):
    open(f"{S}/{n}.svg", "w").write(svg(b)); man.append({"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": 1080, "h": 1920})
json.dump(man, open(f"{S}/m.json", "w"))
