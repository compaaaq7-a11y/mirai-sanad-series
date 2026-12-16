import json, subprocess
from chars2 import *
from cine import scene, foreground, GROUND, W, H
S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/sallah"
G = GROUND + 10
out = []
for name, su, kind in (("cine-morning", 0.0, "clearing"), ("cine-sunset", 1.0, "valley")):
    b = scene(1.0, su, kind)
    b += place(draw_rassous(P(mouth="grin", browA=-3, look=(0.6, -0.4), armR=(70, -200), armL=(-60, -200)), 1.0), 700, G, 1.25)
    b += place(draw_ghusain(P(lid=0.1, mouth="smile", armR=(40, -150), armL=(-36, -150)), 1.0), 900, G, 1.2)
    b += rabbit(1150, G + 6, 1.2, t=1.0, look=(-0.5, 0), flip=True)
    b += hedgehog(1300, G + 8, 1.1, flip=True)
    b += squirrel(520, G + 4, 1.0)
    b += fruit(980, G - 470, 1.4, shine=1.0)
    b += foreground(1.0, su)
    open(f"{S}/{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}</svg>')
    out.append({"svg": f"{S}/{name}.svg", "png": f"{S}/{name}.png", "w": W, "h": H})
json.dump(out, open(f"{S}/pv2.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/pv2.json"], check=True)
