"""معاينة الشكل: افتتاح مظلم، تصاعد بالظل والأشعة، لقطة قريبة، الشروق الذهبي."""
import sys, json
import look as L
S = sys.argv[1]


def svg(b):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">{L.defs()}{b}</svg>'


t = 1.2
f1 = L.dark_bg(t) + L.smoke(t, op=0.35) + L.orb(620, 820, 26) + L.beam(620, 820, 10, 500, 1100, -8, op=0.5) + L.dust(t, 90) + L.finish(t)
sub = L.subject(4.0, walk=1.0, wind=0.8, rim=0.9)
f2 = (L.dark_bg(4, 0.6) + L.beam(300, -50, 60, 520, 1700, 12, op=0.9) + L.beam(780, -50, 40, 420, 1700, -10, op=0.6) + L.floor()
      + L.smoke(4, op=0.45) + L.reflection(sub, 540, 1500, 1.15) + f'<g transform="translate(540,1500) scale(1.15)">{sub}</g>'
      + L.dust(4, 80, 3) + L.flare(300, 120, 1400, op=0.5) + L.finish(4, 0.1))
# لقطة قريبة: جانب الوجه مع لمعة العين والوشاح
f3 = (L.dark_bg(8, 0.3) + L.smoke(8, op=0.3) + f'<g transform="translate(560,2300) scale(3.2)">{L.subject(8, 0, 0.6, rim=1.0, rimcol="#F2A541")}</g>'
      + L.orb(520, 380, 9, "#FFE6B0", 0.9) + L.dust(8, 60, 7, frozen=True, col="#FFE6B0") + L.finish(8, 0.3))
f4 = (L.sunrise_bg(14) + L.beam(540, 1180, 80, 1400, 1200, 180, "beamA", 0.25) + f'<g transform="translate(540,1520) scale(0.6)">{L.subject(14, 0, 1.2, col="#1A0E0A", arms=0.7, scarf_len=1.3)}</g>'
      + L.dust(14, 70, 9, col="#FFE6B0") + L.flare(540, 1180, 1800, "#FFC27A", 0.7) + L.finish(14, 1.0))
man = []
for n, b in (("f1", f1), ("f2", f2), ("f3", f3), ("f4", f4)):
    open(f"{S}/{n}.svg", "w").write(svg(b)); man.append({"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": 1080, "h": 1920})
json.dump(man, open(f"{S}/m.json", "w"))
