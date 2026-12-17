"""شورت «الهاتف» العمودي (1080×1920): مشهد متجر الإلكترونيات 166–200 من الفيلم،
مقصوصاً من وسط الكادر، مع خطّاف في أول ثانيتين، وترجمة عربية + إنجليزية بخط أكبر، وبطاقة ختام.
python3 short.py --still 0,5,15 | --frames A B"""
import sys, os, json, subprocess
mode, args = sys.argv[1], sys.argv[2:]
sys.argv = ["x"]
import render as RN
import places as PL

W, H, FPS = 1080, 1920, 30
T0, T1 = 166.0, 200.0
DUR = T1 - T0
S = RN.S + "/short"
CW, CH = 760, 1080                    # القصّ من الكادر الأفقي
K = W / CW                            # ≈1.42
IMG_Y = 250
FONT = 'font-family="DejaVu Sans"'


def wrap(text, n):
    out, line = [], ""
    for w in text.split():
        if line and len(line) + 1 + len(w) > n:
            out.append(line); line = w
        else:
            line = (line + " " + w).strip()
    return out + ([line] if line else [])


def txt(x, y, s, size, fill="#F3F2EE", bold=False, it=False, rtl=False, op=1.0):
    return (f'<text x="{x}" y="{y}" {FONT} font-size="{size}"{" font-weight=\"bold\"" if bold else ""}{" font-style=\"italic\"" if it else ""} '
            f'fill="{fill}" stroke="#000" stroke-width="{size * 0.18:.0f}" paint-order="stroke" text-anchor="middle"'
            f'{" direction=\"rtl\"" if rtl else ""} opacity="{op:.2f}">{s.replace("&", "&amp;")}</text>')


def frame(ts):
    t = T0 + ts
    for a, b, fn in RN.SCENES:
        if a <= t < b:
            world = fn(t)
    cx, cy, z = RN.camera(t)
    scene = (f'<svg x="0" y="{IMG_Y}" width="{W}" height="{CH * K:.0f}" viewBox="{960 - CW / 2} 0 {CW} {CH}">'
             f'<rect width="1920" height="1080" fill="#000"/><g transform="translate(960,540) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{world}</g></svg>')
    o = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#000"/>{scene}'
    # تدرّج يدمج الصورة بالأسود أعلى وأسفل
    o += (f'<defs><linearGradient id="gt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
          f'<linearGradient id="gb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient></defs>'
          f'<rect y="{IMG_Y}" width="{W}" height="90" fill="url(#gt)"/><rect y="{IMG_Y + CH * K - 140:.0f}" width="{W}" height="140" fill="url(#gb)"/>')
    # الرأس: خطّاف أول ثانيتين، ثم اسم الفيلم
    hook = 1 - RN.rng(ts, 2.4, 2.9)
    if hook > 0:
        o += txt(540, 120, "معه 39 دولاراً فقط", 74, bold=True, rtl=True, op=hook)
        o += txt(540, 200, "He has only $39", 48, "#CFCDC8", it=True, op=hook)
    o += txt(540, 130, "الهاتف · The Phone", 56, bold=True, op=RN.rng(ts, 2.8, 3.4))
    # بطاقة السعر (مقارنة الجديد بالمستعمل)
    for a, b, x, y, ar, en, warn in RN.MONEY:
        if a <= t < b:
            op = RN.rng(t, a, a + 0.6) * (1 - RN.rng(t, b - 0.5, b))
            o += f'<g transform="translate(540,{IMG_Y + 120}) scale(0.95) translate(-960,-150)">{PL.price_card(960, 150, ar, en, op, warn)}</g>'
    # الترجمة: عربي ثم إنجليزي، ملفوفة على عرض الشاشة العمودية
    for a, b, who, text, en in RN.SUB:
        if a <= t < b:
            op = RN.rng(t, a, a + 0.3) * (1 - RN.rng(t, b - 0.3, b))
            ar_l, en_l = wrap(text, 30), wrap(en, 36)
            y = 1690 - 30 * (len(ar_l) + len(en_l))
            for ln in ar_l:
                o += txt(540, y, ln, 50, bold=True, rtl=True, op=op); y += 66
            y += 6
            for ln in en_l:
                o += txt(540, y, ln, 38, "#CFCDC8", it=True, op=op); y += 50
    # بطاقة الختام
    end = RN.rng(ts, DUR - 2.4, DUR - 1.8)
    if end > 0:
        o += f'<rect width="{W}" height="{H}" fill="#000" opacity="{0.7 * end:.2f}"/>'
        o += txt(540, 900, "الفيلم كاملاً على القناة", 64, bold=True, rtl=True, op=end)
        o += txt(540, 980, "Full film on the channel", 44, "#CFCDC8", it=True, op=end)
    fade = max(1 - RN.rng(ts, 0, 0.4), RN.rng(ts, DUR - 0.4, DUR))
    if fade > 0:
        o += f'<rect width="{W}" height="{H}" fill="#000" opacity="{fade:.2f}"/>'
    return o + "</svg>"


os.makedirs(f"{S}/frames", exist_ok=True)
if mode == "--still":
    man = []
    for ts in [float(x) for x in args[0].split(",")]:
        open(f"{S}/st_{ts}.svg", "w").write(frame(ts))
        man.append({"svg": f"{S}/st_{ts}.svg", "png": f"{S}/st_{ts}.png", "w": W, "h": H})
    json.dump(man, open(f"{S}/st.json", "w"))
    subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/st.json"], check=True, stdout=subprocess.DEVNULL)
elif mode == "--frames":
    for i in range(int(args[0]), int(args[1])):
        open(f"{S}/frames/{i:05d}.svg", "w").write(frame(i / FPS))
