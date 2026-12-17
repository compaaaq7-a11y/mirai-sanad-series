"""معاينة: ورقة الشخصيات + لقطة الغرفة + لقطة القرية + لقطة المائدة."""
import sys, json
import lice as L, world as Wd
from lice import louse, defs
S = sys.argv[1]


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">{defs()}{body}</svg>'


def at(x, y, s, g):
    return f'<g transform="translate({x},{y}) scale({s})">{g}</g>'


t = 1.3
room = Wd.room(t) + Wd.person(t) + Wd.finish()
v = Wd.village_bg(t) + Wd.scalp()
v += Wd.bunting(-40, 300, 700, 340, 10, t) + Wd.bunting(700, 340, 1960, 280, 14, t)
v += Wd.hut(330, 900, 1.0, "#5BC0EB") + Wd.hut(1600, 905, 0.9, "#F7C948", "#F6D8C0")
v += Wd.platform(960, 640, 420)
v += at(960, 640, 1.2, louse("leader", t, "shout", arms=(1.0, 0.6)))
v += at(700, 905, 1.0, louse("guest", t, "shock", arms=(0.8, 0.8))) + at(1200, 910, 0.95, louse("kid", t, "happy", arms=(0.9, 0.3), dance=1))
v += at(540, 885, 0.85, louse("horn", t, "happy", arms=(0.6, 0.6))) + Wd.finish()
f = Wd.village_bg(t, 300) + Wd.scalp(900)
f += Wd.bunting(-40, 200, 1960, 240, 18, t, 80)
f += Wd.table(960, 760, 700, t)
f += at(480, 990, 1.25, louse("chef", t, "happy", arms=(0.5, 0.9))) + at(1420, 1000, 1.35, louse("fat", t, "laugh", arms=(1, 1), dance=1, hat="#5BC0EB"))
f += at(1740, 990, 1.2, louse("snob", t, "smug", arms=(0.2, 0.5))) + at(190, 990, 1.15, louse("drum", t, "laugh", arms=(0.7, 0.9), dance=1, hat="#F7C948"))
f += Wd.finish()
man = []
for n, b in (("p_room", room), ("p_village", v), ("p_feast", f)):
    open(f"{S}/{n}.svg", "w").write(svg(b)); man.append({"svg": f"{S}/{n}.svg", "png": f"{S}/{n}.png", "w": 1920, "h": 1080})
open(f"{S}/sheet.svg", "w").write(L.sheet()); man.append({"svg": f"{S}/sheet.svg", "png": f"{S}/sheet.png", "w": 1920, "h": 1080})
json.dump(man, open(f"{S}/m.json", "w"))
