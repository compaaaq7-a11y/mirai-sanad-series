"""لوحة معاينة: وضعيات البطل والخصم + إطاران للأسلوب (الساحة فجراً، والقمة عند الشروق)."""
import json, subprocess
from hero import figure, foe, POSES, TEAL
import world as Wd

S = "/tmp/claude-0/-home-user-mirai-sanad-series/99ecd4d2-c959-5016-99da-d7e40d273049/scratchpad/kungfu"
OUT = "/home/user/mirai-sanad-series/art/kungfu"


def svg(body, w=1920, h=1080):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'


# 1) الوضعيات
names = ["stand", "stance", "punch", "kick", "jump", "run", "dodge", "balance", "tired", "fall", "bow", "hero"]
b = '<rect width="2900" height="760" fill="#F4EEE2"/>'
for i, n in enumerate(names):
    x, y = 120 + i * 220, 520 - (60 if n == "jump" else 0) - (80 if n in ("fall",) else 0)
    g, _ = figure(POSES[n], t=0.3)
    b += f'<g transform="translate({x},{y}) scale(0.85)">{g}</g>'
    b += f'<text x="{x}" y="700" font-family="DejaVu Sans" font-size="26" text-anchor="middle" fill="#333">{n}</text>'
g, _ = foe(POSES["guard"])
b += f'<g transform="translate(2780,520) scale(1.15) scale(-1,1)">{g}</g>'
b += '<text x="2780" y="740" font-family="DejaVu Sans" font-size="26" text-anchor="middle" fill="#333">الخصم</text>'
open(f"{S}/poses.svg", "w").write(svg(b, 2900, 760))

# 2) الساحة فجراً
p = Wd.pal("dawn")
f = Wd.sky(p, sun=(1380, 560, 46)) + Wd.mountains(p, 620, 3, amp=200) + Wd.mist(p, 600, 220, 0.8)
f += Wd.treeline(p, 760, 0.9, 5, Wd.lerpc(p[3], "#24304A", 0.4)) + Wd.mist(p, 720, 180, 0.6)
f += Wd.gate(960, 800, 1.0) + Wd.courtyard(p, 800) + Wd.dummy(1500, 860, 1.0)
f += Wd.stump(380, 900, 90) + Wd.stump(470, 900, 120)
g, _ = figure(POSES["stance"], t=0.3)
f += f'<g transform="translate(900,770) scale(1.15)">{g}</g>' + Wd.mist(p, 1000, 100, 0.2)
f += Wd.finish(0.3) + Wd.bars()
open(f"{S}/frame_dawn.svg", "w").write(svg(f))

# 3) القمة عند الشروق
p = Wd.pal("sunrise")
f = Wd.sky(p, sun=(1180, 600, 60)) + Wd.mountains(p, 700, 8, amp=240, col="#6E79A0") + Wd.mist(p, 700, 260, 0.9)
f += Wd.mountains(p, 820, 11, amp=160, col="#454E73") + Wd.mist(p, 840, 200, 0.6) + Wd.peak(p, 900, 760)
g, _ = figure(POSES["hero"], t=0.3, wind=1.0)
f += f'<g transform="translate(900,600) scale(1.0)">{g}</g>'
f += ('<text x="960" y="250" font-family="DejaVu Sans" font-weight="bold" font-size="74" fill="#FFF3D6" stroke="#000" '
      'stroke-opacity="0.35" stroke-width="6" paint-order="stroke" text-anchor="middle" direction="rtl">من جدّ وجد، ومن زرع حصد</text>')
f += Wd.finish(0.3, grade=0.14) + Wd.bars()
open(f"{S}/frame_peak.svg", "w").write(svg(f))

man = [{"svg": f"{S}/poses.svg", "png": f"{S}/poses.png", "w": 2900, "h": 760},
       {"svg": f"{S}/frame_dawn.svg", "png": f"{S}/frame_dawn.png", "w": 1920, "h": 1080},
       {"svg": f"{S}/frame_peak.svg", "png": f"{S}/frame_peak.png", "w": 1920, "h": 1080}]
json.dump(man, open(f"{S}/p.json", "w"))
subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/p.json"], check=True)
