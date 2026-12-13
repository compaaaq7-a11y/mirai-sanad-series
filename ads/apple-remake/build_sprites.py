"""شخصيات «يا تفاحة يا حمرا» الجديدة: التفاحات الثلاث (حمراء، صفراء، خضراء) بوجوه، والقنفذ، والهدهد.

التفاحة 300×320: تعابير sad, happy, sing, yum, surprised، وفم «يم» مغلق (chew).
القنفذ 380×260 ينظر يميناً: walk_0, walk_1, stand, shake (الأشواك تهتزّ)، و«ظهر» لحمل التفاحة عند BACK.
الهدهد 380×320 ينظر يميناً: fly_up, fly_down, stand، وطرف المنقار عند BEAK (التفاحة تتدلّى منه).

    python3 build_sprites.py      ← sprites/*.png  و sprites/anchors.json
"""
import json
import math
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(os.path.dirname(HERE), "characters", "2d")
OUT = os.path.join(HERE, "sprites")
INK = "#3a2416"

APPLES = {
    "red": ("#ff6b6b", "#d62839", "#2e8b3e"),
    "yellow": ("#ffe36e", "#f2b705", "#2e8b3e"),
    "green": ("#a8e063", "#4caf50", "#23703a"),
}

DEFS = f"""
<radialGradient id="cheek" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ff8f9a" stop-opacity=".75"/><stop offset="1" stop-color="#ff8f9a" stop-opacity="0"/></radialGradient>
<linearGradient id="spine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5a3b"/><stop offset="1" stop-color="#5e3a22"/></linearGradient>
<linearGradient id="hface" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6e0bd"/><stop offset="1" stop-color="#e6c595"/></linearGradient>
<linearGradient id="hoop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7b36a"/><stop offset="1" stop-color="#e08a3c"/></linearGradient>
"""


def svg(w, h, body, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 2}" height="{h * 2}"><defs>{DEFS}{extra}</defs>'
            f'<g stroke="{INK}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round">{body}</g></svg>')


# ------------------------------------------------------------------ التفاحة
def eye(cx, cy, mode):
    if mode == "closed":            # ^ ^ سعيدة
        return f'<path d="M{cx - 20} {cy + 6} Q {cx} {cy - 18} {cx + 20} {cy + 6}" fill="none" stroke-width="8"/>'
    ry = 30 if mode == "surprised" else 26
    s = f'<ellipse cx="{cx}" cy="{cy}" rx="22" ry="{ry}" fill="#fff" stroke-width="6"/>'
    py = cy + (6 if mode == "sad" else 3)
    s += f'<circle cx="{cx + 2}" cy="{py}" r="{11 if mode == "surprised" else 14}" fill="#2a1a10" stroke="none"/>'
    s += f'<circle cx="{cx + 7}" cy="{py - 6}" r="5" fill="#fff" stroke="none"/>'
    return s


def apple(color, expr):
    c0, c1, leaf = APPLES[color]
    extra = f'<radialGradient id="ap" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></radialGradient>'
    s = '<path d="M150 86 Q 146 52 164 26" fill="none" stroke="#6b3f1c" stroke-width="12"/>'
    s += f'<path d="M160 52 Q 200 18 242 38 Q 204 74 160 52 Z" fill="{leaf}" stroke-width="6"/><path d="M168 50 Q 200 38 230 40" fill="none" stroke="#bff0a0" stroke-width="4"/>'
    s += ('<path d="M150 84 C 118 56 38 52 28 142 C 18 234 90 304 150 292 C 210 304 282 234 272 142 C 262 52 182 56 150 84 Z" fill="url(#ap)"/>')
    s += '<ellipse cx="88" cy="128" rx="18" ry="32" fill="#fff" opacity=".5" stroke="none" transform="rotate(-22 88 128)"/>'
    eyes = {"sad": "open", "happy": "open", "sing": "open", "yum": "closed", "surprised": "surprised", "chew": "closed"}[expr]
    if eyes == "open" and expr == "sad":
        eyes = "sad"
    s += eye(112, 172, eyes) + eye(188, 172, eyes)
    s += '<ellipse cx="80" cy="212" rx="22" ry="13" fill="url(#cheek)" stroke="none"/><ellipse cx="220" cy="212" rx="22" ry="13" fill="url(#cheek)" stroke="none"/>'
    if expr == "sad":
        s += '<path d="M88 150 L130 134 M212 150 L170 134" stroke-width="7"/>'
        s += '<path d="M124 244 Q 150 222 176 244" fill="none" stroke-width="7"/>'
        s += '<path d="M86 206 Q 74 228 86 238 Q 98 228 86 206 Z" fill="#7fd0ff" stroke-width="4"/>'
    elif expr == "happy":
        s += '<path d="M120 222 Q 150 254 180 222" fill="none" stroke-width="7"/>'
    elif expr in ("sing", "yum"):
        s += '<path d="M118 216 Q 150 270 182 216 Q 150 228 118 216 Z" fill="#7a1f1f" stroke-width="6"/>'
        s += '<path d="M134 246 Q 150 236 166 246 Q 150 258 134 246 Z" fill="#ff7b8a" stroke="none"/>'
    elif expr == "surprised":
        s += '<ellipse cx="150" cy="236" rx="16" ry="20" fill="#7a1f1f" stroke-width="6"/>'
    elif expr == "chew":
        s += '<path d="M130 228 Q 140 240 150 228 Q 160 240 170 228" fill="none" stroke-width="7"/>'
    return svg(300, 320, s, extra)


# ------------------------------------------------------------------ القنفذ
HEDGE_W, HEDGE_H = 380, 260
BACK = (170, 70)       # مركز قاعدة التفاحة المحمولة على الظهر


def hedgehog(pose):
    s = ""
    # الأرجل (خلف الجسم)
    ph = {"walk_0": 1, "walk_1": -1}.get(pose, 0)
    for x, dx in ((110, ph), (150, -ph), (220, ph), (255, -ph)):
        s += f'<ellipse cx="{x + dx * 12}" cy="230" rx="18" ry="16" fill="#5e3a22" stroke-width="5"/>'
    # الأشواك: قوس مسنّن فوق الجسم
    jit = 6 if pose == "shake" else 0
    pts = []
    n = 22
    for i in range(n + 1):
        a = math.radians(185 + (355 - 185) * i / n)
        r = 150 if i % 2 else 112
        j = (jit if i % 4 == 1 else -jit) if jit else 0
        pts.append((175 + r * math.cos(a) + j, 210 + r * .82 * math.sin(a)))
    d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + " L300 214 Q 175 236 40 212 Z"
    s += f'<path d="{d}" fill="url(#spine)"/>'
    for i in range(1, n, 2):
        a = math.radians(185 + (355 - 185) * i / n)
        s += f'<path d="M{175 + 70 * math.cos(a):.0f} {210 + 58 * math.sin(a):.0f} L{175 + 128 * math.cos(a):.0f} {210 + 105 * math.sin(a):.0f}" stroke="#c48d62" stroke-width="4"/>'
    # البطن والوجه (يمين)
    s += '<path d="M40 212 Q 175 248 300 214 Q 250 250 175 252 Q 90 250 40 212 Z" fill="url(#hface)" stroke-width="6"/>'
    s += '<path d="M262 120 Q 330 140 356 192 Q 360 210 340 214 Q 300 226 262 214 Q 236 170 262 120 Z" fill="url(#hface)"/>'
    s += '<circle cx="352" cy="200" r="12" fill="#2a1a10" stroke-width="4"/>'
    s += '<ellipse cx="300" cy="166" rx="12" ry="14" fill="#2a1a10" stroke="none"/><circle cx="304" cy="161" r="4.5" fill="#fff" stroke="none"/>'
    s += '<ellipse cx="312" cy="194" rx="14" ry="8" fill="url(#cheek)" stroke="none"/>'
    s += '<path d="M318 210 Q 330 220 342 212" fill="none" stroke-width="5"/>'
    s += '<path d="M270 126 Q 262 100 280 104 Q 290 112 282 128" fill="#e6c595" stroke-width="5"/>'
    if pose == "shake":
        s += ''.join(f'<path d="M{x} {y} q -10 -16 0 -32" fill="none" stroke-width="5" opacity=".7"/>' for x, y in ((40, 120), (20, 170), (300, 70)))
    return svg(HEDGE_W, HEDGE_H, s)


# ------------------------------------------------------------------ الهدهد
HOOP_W, HOOP_H = 420, 380
BEAK = (412, 246)      # طرف المنقار (التفاحة الخضراء تتدلّى منه من ساقها)
WING = '<path d="M0 0 Q 50 -24 104 6 Q 86 58 6 46 Q -14 24 0 0 Z" fill="#2a1a10"/><path d="M16 14 H84 M12 30 H74" stroke="#fff" stroke-width="7"/>'


def hoopoe(pose):
    ang = {"fly_up": -115, "fly_down": 35, "stand": 0}[pose]
    s = '<g transform="translate(0 60)">'
    # الذيل
    s += '<path d="M120 200 L30 250 L44 270 L136 222 Z" fill="#2a1a10"/><path d="M60 238 l12 18 M84 226 l12 18" stroke="#fff" stroke-width="6"/>'
    # الجناح البعيد (خلف الجسم)
    if pose != "stand":
        s += f'<g transform="translate(210 168) rotate({ang + 12}) scale(.9)" opacity=".85">{WING}</g>'
    # الأرجل
    if pose == "stand":
        s += '<path d="M190 250 V290 M214 250 V290 M178 292 H204 M202 292 H228" stroke="#5e3a22" stroke-width="7"/>'
    else:
        s += '<path d="M190 248 L176 270 M214 248 L200 272" stroke="#5e3a22" stroke-width="7"/>'
    s += '<path d="M110 200 Q 130 140 210 140 Q 280 140 290 200 Q 280 258 200 258 Q 130 256 110 200 Z" fill="url(#hoop)"/>'
    # التاج المروحي بأطراف سوداء
    for a in range(200, 330, 18):
        r = math.radians(a)
        bx, by = 280 + 30 * math.cos(r), 112 + 30 * math.sin(r)
        tx, ty = 280 + 104 * math.cos(r), 112 + 104 * math.sin(r)
        nx, ny = -math.sin(r) * 15, math.cos(r) * 15
        s += (f'<path d="M{bx - nx:.0f} {by - ny:.0f} L{tx - nx * .7:.0f} {ty - ny * .7:.0f} Q {tx + 10 * math.cos(r):.0f} {ty + 10 * math.sin(r):.0f} {tx + nx * .7:.0f} {ty + ny * .7:.0f} L{bx + nx:.0f} {by + ny:.0f} Z" fill="#f0a050" stroke-width="5"/>')
        s += f'<path d="M{tx - nx * .6:.0f} {ty - ny * .6:.0f} L{tx + nx * .6:.0f} {ty + ny * .6:.0f}" stroke="#2a1a10" stroke-width="10"/>'
    s += '<circle cx="290" cy="140" r="48" fill="url(#hoop)"/>'
    # منقار طويل رفيع منحنٍ
    s += '<path d="M330 142 Q 380 150 412 186 Q 372 166 330 162 Z" fill="#3a2a20" stroke-width="5"/>'
    s += '<ellipse cx="304" cy="132" rx="12" ry="14" fill="#2a1a10" stroke="none"/><circle cx="308" cy="127" r="4.5" fill="#fff" stroke="none"/>'
    s += '<ellipse cx="300" cy="160" rx="13" ry="8" fill="url(#cheek)" stroke="none"/>'
    # الجناح القريب
    s += f'<g transform="translate({150 if pose == "stand" else 196} {182 if pose == "stand" else 168}) rotate({ang})">{WING}</g>'
    return svg(HOOP_W, HOOP_H, s + '</g>')


def main():
    os.makedirs(OUT, exist_ok=True)
    items = {}
    for col in APPLES:
        for ex in ("sad", "happy", "sing", "yum", "surprised", "chew"):
            items[f"apple_{col}_{ex}"] = (apple(col, ex), 300, 320)
    for p in ("walk_0", "walk_1", "stand", "shake"):
        items[f"hedgehog_{p}"] = (hedgehog(p), HEDGE_W, HEDGE_H)
    for p in ("fly_up", "fly_down", "stand"):
        items[f"hoopoe_{p}"] = (hoopoe(p), HOOP_W, HOOP_H)
    jobs = []
    for name, (body, w, h) in items.items():
        sp = os.path.join(OUT, name + ".svg")
        open(sp, "w", encoding="utf-8").write(body)
        jobs.append({"svg": sp, "png": os.path.join(OUT, name + ".png"), "w": w * 2, "h": h * 2})
    man = os.path.join(OUT, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(CH, "render_svgs.js"), man], check=True)
    for j in jobs:
        os.remove(j["svg"])
    os.remove(man)
    json.dump({"hedgehog_back": BACK, "hoopoe_beak": BEAK, "apple_stem_top": (164, 26), "apple_size": (300, 320)},
              open(os.path.join(OUT, "anchors.json"), "w"))


if __name__ == "__main__":
    main()
