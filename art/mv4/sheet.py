"""لوحة الشخصيات: أمامي/جانبي + أطوار المشي (للتحقق من الهيكل)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast as K
from look import defs, W, H

def one(fn, x, y, sc, facing=1, pose=None, **h):
    r = fn()
    if pose: pose(r)
    else: K.stand(r)
    K.finish_head(r, **h)
    if r.kind == "mother":
        r.part("skirt", 5, K.skirt_svg(r, h.get("sway", 0)))
    return K.place(r, x, y, sc, facing)

def build():
    o = '<rect width="1080" height="1920" fill="#FFF4DE"/>'
    for y in (700, 1300, 1880):
        o += f'<rect x="0" y="{y}" width="1080" height="6" fill="#E8C9A0"/>'
    o += one(lambda: K.child("front"), 170, 700, 1.3, expr="happy", sing=0.6)
    o += one(lambda: K.child("side"), 420, 700, 1.3)
    o += one(lambda: K.child("front", shirt="#F28CB1", girl=True, dress="#F28CB1"), 680, 700, 1.3, expr="smile")
    o += one(lambda: K.child("front", shirt="#7BC67E", legw=0.32), 920, 700, 1.3, expr="sad")
    o += one(lambda: K.mother("front"), 240, 1300, 1.0, expr="happy")
    o += one(lambda: K.mother("side"), 600, 1300, 1.0)
    # أطوار مشي
    for i in range(5):
        d = i * 52
        o += one(lambda: K.child("side"), 120 + i * 200, 1880, 1.1, pose=lambda r, d=d: K.walk(r, d))
    for i in range(2):
        o += one(lambda: K.mother("side"), 850 + i * 130, 1300, 0.85, pose=lambda r, i=i: K.walk(r, i * 130))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs()}{o}</svg>'

if __name__ == "__main__":
    open(sys.argv[1], "w").write(build())
