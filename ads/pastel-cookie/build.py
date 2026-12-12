"""«سند وميراي يتقاسمان الكعكة» — رسم مسطّح بألوان باستيل وتكوين متناظر (لقطة أمامية في المنتصف).
الشخصيات الرسمية الثابتة (ads/characters/2d) بملابس باستيل خاصة بهذا العمل، والتدرّجات تُسطَّح لوناً واحداً.

    python3 build.py preview OUT.png
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
C2 = os.path.join(HERE, "..", "characters", "2d")
sys.path.insert(0, C2)
import build_2d as B  # noqa: E402
import skeleton2d as SK  # noqa: E402

B.arm = SK.arm
W, H = 1080, 1920
INK = "#4a3428"
FLAT = {   # تدرّج ← لون واحد (باستيل)
    "skinS": "#f0c4a0", "skinM": "#f8d6c0", "hairF": "#8a6247", "hairT": "#7a5438", "hairM": "#7d5a40",
    "teal": "#9fd9c8", "jeans": "#a9c0e4", "knitT": "#9fd9c8", "coral": "#f5b2bb", "white": "#fffaf2",
}
HEX = {"#1f7268": "#6db8a4", "#2c9a8c": "#86cbb8", "#2a4260": "#7f98c2", "#f08a3c": "#f7b98c", "#ffd25a": "#ffe39a",
       "#c95a57": "#e2939c", "#d64545": "#ee9aa2", "#f7968f": "#f5b2bb", "#e8d83a": "#f6e59a", "#f2c24a": "#f6dc8f",
       "#e9c46a": "#f3dc9a"}


def flat_defs(defs):
    def one(m):
        gid, inner = m.group(2), m.group(3)
        stops = re.findall(r'stop-color="(#\w+)"', inner)
        c = FLAT.get(gid)
        if c:
            inner = re.sub(r'stop-color="#\w+"', f'stop-color="{c}"', inner)
        return m.group(1) + inner + m.group(4)
    return re.sub(r'(<(?:linear|radial)Gradient id="(\w+)"[^>]*>)(.*?)(</(?:linear|radial)Gradient>)', one, defs, flags=re.S)


def recolor(s):
    for a, b in HEX.items():
        s = s.replace(a, b)
    return s


OL = (f'<filter id="ol" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="dilate" radius="5" result="d"/>'
      f'<feFlood flood-color="{INK}"/><feComposite in2="d" operator="in" result="o"/><feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def kid(cid, x, ankle, s, g="standing", emo="happy", gaze="M"):
    c = B.CHARS[cid]
    body = c["body"](c["g"][g] if isinstance(g, str) else g)
    head = c["head"].format(**c["head_args"](0))
    face = B.eyes_svg(c["eyes"], emo, gaze) + B.mouth_svg(c["mouth"], "X", "sad" if emo in ("sad", "worried") else "happy")
    face = face.replace('id="eye', f'id="{cid}eye').replace('url(#eye', f'url(#{cid}eye')
    if c.get("T"):
        head, face = f'<g transform="{c["T"]}">{head}', f'{face}</g>'
    return (f'<g transform="translate({x - 260 * s:.1f} {ankle - 985 * s:.1f}) scale({s})">'
            f'<g filter="url(#ol)" stroke="{INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">{recolor(body + head + face)}</g></g>')


# ------------------------------------------------------------------ الديكور: غرفة شاي وردية متناظرة حول x = 540
P = {"wall": "#f6cfc8", "wall2": "#f1bdb6", "mint": "#a9dcc8", "mintD": "#8cc9b2", "butter": "#f8e3a3", "cream": "#fff4e2",
     "lav": "#cdbfe6", "peach": "#f7c59f", "sky": "#cfe6f3", "rose": "#e89aa4", "wood": "#d9b48f"}


def mirror(svg):
    return svg + f'<g transform="translate({W} 0) scale(-1 1)">{svg}</g>'


def room():
    s = f'<rect width="{W}" height="{H}" fill="{P["wall"]}"/>'
    s += f'<rect y="0" width="{W}" height="120" fill="{P["wall2"]}"/>'
    s += ''.join(f'<rect x="{x}" y="120" width="44" height="1030" fill="{P["wall2"]}" opacity=".55"/>' for x in range(20, W, 88))
    # نافذة مقوّسة في المنتصف بإطار نعناعي، وسماء
    s += f'<path d="M330 760 V420 A210 210 0 0 1 750 420 V760 Z" fill="{P["mint"]}" stroke="{INK}" stroke-width="7"/>'
    s += f'<path d="M362 740 V424 A178 178 0 0 1 718 424 V740 Z" fill="{P["sky"]}" stroke="{INK}" stroke-width="6"/>'
    s += f'<path d="M540 250 V740 M362 520 H718" stroke="{P["mint"]}" stroke-width="16"/>'
    s += f'<circle cx="540" cy="600" r="46" fill="{P["butter"]}" stroke="none"/>'          # شمس صغيرة في المنتصف
    side = ''
    # رفّ بجرار متطابقة، ومصباح معلّق، وإطار صورة دائري
    side += f'<rect x="70" y="560" width="210" height="18" fill="{P["wood"]}" stroke="{INK}" stroke-width="5"/>'
    for k, col in enumerate((P["lav"], P["peach"], P["mint"])):
        side += f'<rect x="{86 + k * 66}" y="{486}" width="50" height="74" rx="10" fill="{col}" stroke="{INK}" stroke-width="5"/>'
        side += f'<rect x="{82 + k * 66}" y="476" width="58" height="16" rx="5" fill="{P["cream"]}" stroke="{INK}" stroke-width="4"/>'
    side += f'<path d="M175 0 V230" stroke="{INK}" stroke-width="4"/><path d="M120 290 Q 175 200 230 290 Z" fill="{P["butter"]}" stroke="{INK}" stroke-width="5"/>'
    side += f'<circle cx="175" cy="790" r="62" fill="{P["cream"]}" stroke="{INK}" stroke-width="6"/><circle cx="175" cy="790" r="40" fill="{P["lav"]}" stroke="none"/>'
    # إزار نعناعي بألواح
    side += f'<rect x="0" y="1150" width="540" height="230" fill="{P["mint"]}" stroke="{INK}" stroke-width="6"/>'
    side += ''.join(f'<rect x="{x}" y="1180" width="96" height="170" rx="8" fill="none" stroke="{P["mintD"]}" stroke-width="6"/>' for x in (30, 160, 290, 420))
    # أرض مربّعات كريمية وزبدية
    for r in range(7):
        for k in range(6):
            col = P["cream"] if (r + k) % 2 else P["butter"]
            side += f'<rect x="{k * 90}" y="{1380 + r * 80}" width="90" height="80" fill="{col}"/>'
    return s + mirror(side)


def table():
    s = f'<rect x="150" y="1250" width="780" height="40" rx="10" fill="{P["cream"]}" stroke="{INK}" stroke-width="6"/>'
    sc = ''.join(f'<path d="M{x} 1290 a32 32 0 0 0 64 0" fill="{P["rose"]}" stroke="{INK}" stroke-width="5"/>' for x in range(158, 922, 64))
    s += f'<rect x="150" y="1288" width="780" height="330" fill="{P["rose"]}" stroke="{INK}" stroke-width="6"/>' + sc
    s += f'<path d="M150 1450 H930" stroke="{P["cream"]}" stroke-width="12" stroke-dasharray="2 22"/>'
    return s


def cookie(cx, cy, r=86):
    chips = ''.join(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="9" fill="#8a5a3c" stroke="none"/>'
                    for dx, dy in ((-40, -20), (10, -45), (45, 5), (-15, 30), (30, 40), (-55, 25), (0, 0)))
    return (f'<ellipse cx="{cx}" cy="{cy + 34}" rx="{r + 40}" ry="26" fill="{P["cream"]}" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#e9b97c" stroke="{INK}" stroke-width="6"/>{chips}')


def scale_(cx, base, tilt=0.0, left="", right=""):
    """ميزان كفّتين باستيل على الطاولة (أدنى من الوجوه)؛ tilt موجب ينزل الكفّة اليمنى. left/right: ما في الكفّتين."""
    import math
    top, arm = base - 170, 150
    a = math.radians(tilt * 9)
    lx, ly = cx - arm * math.cos(a), top - arm * math.sin(a)
    rx, ry = cx + arm * math.cos(a), top + arm * math.sin(a)
    s = f'<rect x="{cx - 54}" y="{base - 20}" width="108" height="20" rx="8" fill="{P["butter"]}" stroke="{INK}" stroke-width="6"/>'
    s += f'<rect x="{cx - 8}" y="{top}" width="16" height="{base - top - 18}" fill="{P["butter"]}" stroke="{INK}" stroke-width="6"/>'
    s += f'<path d="M{lx:.1f} {ly:.1f} L{rx:.1f} {ry:.1f}" stroke="{INK}" stroke-width="22"/><path d="M{lx:.1f} {ly:.1f} L{rx:.1f} {ry:.1f}" stroke="{P["butter"]}" stroke-width="10"/>'
    for (x, y, what) in ((lx, ly, left), (rx, ry, right)):
        s += f'<path d="M{x:.1f} {y:.1f} L{x - 46:.1f} {y + 70:.1f} M{x:.1f} {y:.1f} L{x + 46:.1f} {y + 70:.1f}" stroke="{INK}" stroke-width="4"/>'
        s += what.replace("CX", f"{x:.1f}").replace("CY", f"{y + 62:.1f}")
        s += f'<path d="M{x - 62:.1f} {y + 70:.1f} H{x + 62:.1f} Q {x + 56:.1f} {y + 100:.1f} {x:.1f} {y + 100:.1f} Q {x - 56:.1f} {y + 100:.1f} {x - 62:.1f} {y + 70:.1f} Z" fill="{P["mint"]}" stroke="{INK}" stroke-width="6"/>'
    s += f'<circle cx="{cx}" cy="{top}" r="15" fill="{P["rose"]}" stroke="{INK}" stroke-width="5"/>'
    return s


def preview(out):
    body = room() + kid("sanad", 300, 1560, 0.85) + kid("mirai", 780, 1560, 0.85) + table() + scale_(540, 1252) + cookie(540, 1232, 70)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{flat_defs(B.DEFS)}{OL}</defs>'
           f'<g stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')
    sp = out.replace(".png", ".svg")
    open(sp, "w", encoding="utf-8").write(svg)
    man = sp + ".json"
    json.dump([{"svg": sp, "png": out, "w": W, "h": H}], open(man, "w"))
    subprocess.run(["node", os.path.join(C2, "render_svgs.js"), man], check=True)


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(os.path.abspath(sys.argv[2]))
    SK.report("(سند وميراي — الكعكة)")
