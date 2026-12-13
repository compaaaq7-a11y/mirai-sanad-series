"""أدوات «القطة وهدايا الميلاد» بمقاس العالم (3200×1800): صناديق الهدايا، القبعة الصوفية، كتاب الصور، ورق التغليف، ندف الثلج والظلّ.

    python3 build_sprites.py      # يكتب sprites/*.png
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(HERE, "..", "characters", "2d")
OUT = os.path.join(HERE, "sprites")
INK = "#3a2416"


def svg(body, w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<g stroke="{INK}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


def gift(w, h, box, box_d, rib, bow=True, dots=None):
    """صندوق ملفوف من الأمام: جسم وغطاء أعرض قليلاً، شريط عمودي وأفقي، وفيونكة."""
    W, H = w + 40, h + 90
    x0, y0 = 20, 80
    s = f'<rect x="{x0}" y="{y0 + 26}" width="{w}" height="{h - 26}" rx="8" fill="{box}"/>'
    if dots:
        s += "".join(f'<circle cx="{x0 + 18 + (i % 4) * (w - 36) / 3}" cy="{y0 + 50 + (i // 4) * (h - 70) / 2}" r="7" fill="{dots}" stroke="none"/>' for i in range(12))
    s += f'<rect x="{x0 - 10}" y="{y0}" width="{w + 20}" height="34" rx="8" fill="{box_d}"/>'
    s += f'<rect x="{x0 + w / 2 - 14}" y="{y0}" width="28" height="{h}" fill="{rib}"/>'
    s += f'<rect x="{x0}" y="{y0 + 26 + (h - 26) / 2 - 12}" width="{w}" height="24" fill="{rib}"/>'
    if bow:
        cx = x0 + w / 2
        s += (f'<path d="M{cx} {y0} C {cx - 60} {y0 - 60} {cx - 80} {y0 - 6} {cx} {y0} Z" fill="{rib}"/>'
              f'<path d="M{cx} {y0} C {cx + 60} {y0 - 60} {cx + 80} {y0 - 6} {cx} {y0} Z" fill="{rib}"/>'
              f'<circle cx="{cx}" cy="{y0 - 4}" r="13" fill="{rib}"/>')
    return s, W, H


def open_box(w, h):
    """صندوق كرتوني مفتوح (من الأمام) بجانبيه القلّابين."""
    W, H = w + 120, h + 60
    x0, y0 = 60, 50
    s = (f'<path d="M{x0} {y0 + 10} L{x0 - 50} {y0 - 30} L{x0 + 6} {y0 - 40} L{x0 + 30} {y0 + 10} Z" fill="#d9a066"/>'
         f'<path d="M{x0 + w} {y0 + 10} L{x0 + w + 50} {y0 - 30} L{x0 + w - 6} {y0 - 40} L{x0 + w - 30} {y0 + 10} Z" fill="#d9a066"/>'
         f'<path d="M{x0 + 10} {y0 + 10} H{x0 + w - 10} L{x0 + w - 24} {y0 + 30} H{x0 + 24} Z" fill="#7a4a24"/>'
         f'<rect x="{x0}" y="{y0 + 24}" width="{w}" height="{h - 24}" rx="6" fill="#e8b273"/>'
         f'<path d="M{x0 + 20} {y0 + 50} H{x0 + w - 20}" stroke="#c98a4a" stroke-width="5"/>')
    return s, W, H


def hat():
    """قبعة صوفية حمراء بحافة بيضاء مضلّعة وكرة صوف."""
    s = ('<path d="M40 190 Q 40 70 150 60 Q 260 70 260 190 Z" fill="#e63946"/>'
         '<path d="M90 186 Q 96 110 120 76 M150 186 V64 M210 186 Q 204 110 180 76" fill="none" stroke="#b72633" stroke-width="5"/>'
         '<rect x="28" y="170" width="244" height="56" rx="24" fill="#ffffff"/>'
         + "".join(f'<path d="M{52 + i * 22} 178 V218" stroke="#d6dde6" stroke-width="5"/>' for i in range(10))
         + '<circle cx="150" cy="46" r="36" fill="#ffffff"/><path d="M130 40 l12 6 M150 26 v14 M164 48 l12 -6" stroke="#d6dde6" stroke-width="4"/>')
    return s, 300, 250


def book():
    """كتاب صور مفتوح الغلاف أمامياً: غلاف أزرق بنجمة صفراء ورسم بيت ثلجي."""
    s = ('<rect x="20" y="20" width="220" height="260" rx="14" fill="#3d7bd9"/>'
         '<rect x="20" y="20" width="34" height="260" rx="10" fill="#2a5aa6"/>'
         '<rect x="74" y="50" width="146" height="120" rx="12" fill="#cfe8ff"/>'
         '<path d="M110 150 V112 L146 86 L182 112 V150 Z" fill="#ffb4a2"/><path d="M104 114 L146 80 L188 114" fill="none" stroke="#fff" stroke-width="10"/>'
         '<rect x="136" y="122" width="22" height="28" fill="#ffe17a" stroke-width="4"/>'
         '<path d="M147 196 l9 18 l20 3 l-15 13 l4 20 l-18 -10 l-18 10 l4 -20 l-15 -13 l20 -3 Z" fill="#ffd23f"/>')
    return s, 260, 300


def paper():
    """ورقة تغليف مبسوطة على الطاولة (منظور خفيف): خضراء بندف بيضاء."""
    s = ('<path d="M40 20 H360 L390 120 H10 Z" fill="#2fa36b"/>'
         + "".join(f'<path d="M{70 + i * 60} {50 + (i % 2) * 34} m-10 0 h20 m-10 -10 v20" stroke="#fff" stroke-width="4"/>' for i in range(5)))
    return s, 400, 140


def roll():
    s = ('<rect x="10" y="20" width="200" height="44" rx="20" fill="#e63946"/>'
         '<ellipse cx="200" cy="42" rx="14" ry="22" fill="#ffd0d4"/>'
         + "".join(f'<circle cx="{40 + i * 36}" cy="42" r="6" fill="#fff" stroke="none"/>' for i in range(5)))
    return s, 230, 84


def flake():
    return ('<circle cx="16" cy="16" r="11" fill="#ffffff" stroke="none" opacity=".95"/>', 32, 32)


def shadow():
    return ('<ellipse cx="100" cy="20" rx="96" ry="16" fill="#5a3520" stroke="none" opacity=".28"/>', 200, 40)


def glow():
    return ('<defs><radialGradient id="g"><stop offset="0" stop-color="#fff6c0" stop-opacity=".95"/><stop offset=".35" stop-color="#ffe17a" stop-opacity=".5"/>'
            '<stop offset="1" stop-color="#ffe17a" stop-opacity="0"/></radialGradient></defs><circle cx="60" cy="60" r="60" fill="url(#g)" stroke="none"/>', 120, 120)


def heart():
    return ('<path d="M40 70 C 10 50 4 26 20 14 C 32 6 40 16 40 24 C 40 16 48 6 60 14 C 76 26 70 50 40 70 Z" fill="#ff5d8f"/>', 80, 80)


ITEMS = {
    # هديتا الشجرة (يحملهما الطفلان عند الدخول)
    "gift_tree_s": gift(150, 130, "#e63946", "#c22a38", "#ffd23f", dots="#ffffff"),
    "gift_tree_m": gift(130, 120, "#7c5cd6", "#5f43b3", "#ff8fbf"),
    # هديتا العائلة الضيفة بعد التغليف (سند: أخضر بشريط أحمر — ميراي: ذهبي بشريط أحمر)
    "gift_hat": gift(150, 120, "#2fa36b", "#21865a", "#e63946"),
    "gift_book": gift(150, 120, "#ffc93c", "#f0a91e", "#e63946", dots="#fff4c4"),
    "box_open": open_box(150, 110),
    "hat": hat(), "book": book(), "paper": paper(), "roll": roll(),
    "flake": flake(), "shadow": shadow(), "glow": glow(), "heart": heart(),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    man = []
    for n, (body, w, h) in ITEMS.items():
        p = os.path.join(OUT, n)
        open(p + ".svg", "w").write(svg(body, w, h))
        man.append({"svg": p + ".svg", "png": p + ".png", "w": w, "h": h})
    mf = os.path.join(OUT, "manifest.json")
    json.dump(man, open(mf, "w"))
    subprocess.run(["node", os.path.join(CH, "render_svgs.js"), mf], check=True, cwd=CH)
    for m in man:
        os.remove(m["svg"])
    os.remove(mf)


if __name__ == "__main__":
    main()
