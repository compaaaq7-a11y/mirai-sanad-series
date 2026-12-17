"""شورت «ماذا لو شربت البعوضة الماء؟» العمودي (1080×1920): أربعة مقاطع من الحلقة
(الشرب بدل الدم ← لا بيض ← البركة الجائعة ← السؤال)، مقصوصة من وسط الكادر، مع خطّاف أول ثانيتين
(hookscore 62) وبطاقات عمودية بالعربي والإنجليزي، وبطاقة ختام.
python3 short.py --still 0,5,15 | --frames A B | --audio"""
import sys, os, json, subprocess
mode, args = sys.argv[1], sys.argv[2:]
sys.argv = ["x"]
import render as RN

W, H, FPS = 1080, 1920, 30
SEGS = [(0.0, 12.2), (35.0, 47.0), (53.6, 61.0), (88.2, 95.0)]
DUR = sum(b - a for a, b in SEGS)
S = RN.S + "/short"
CW, CH = 760, 1080
K = W / CW
IMG_Y = 250
FONT = 'font-family="DejaVu Sans"'
HOOK_AR, HOOK_EN = "ماذا لو لم يلدغك البعوض أبداً؟", "What if mosquitoes never bit you again?"
HOOK2_AR, HOOK2_EN = "ستخسر شيئاً لم تنتبه له…", "You'd lose something you never noticed."


def src_time(ts):
    acc = 0.0
    for a, b in SEGS:
        if ts < acc + (b - a):
            return a + ts - acc
        acc += b - a
    return SEGS[-1][1] - 0.01


def txt(x, y, s, size, fill="#F3F2EE", bold=False, it=False, rtl=False, op=1.0):
    return (f'<text x="{x}" y="{y}" {FONT} font-size="{size}"{" font-weight=\"bold\"" if bold else ""}{" font-style=\"italic\"" if it else ""} '
            f'fill="{fill}" stroke="#000" stroke-width="{size * 0.18:.0f}" paint-order="stroke" text-anchor="middle"'
            f'{" direction=\"rtl\"" if rtl else ""} opacity="{op:.2f}">{s}</text>')


VCARDS = {                                   # بطاقات الحلقة مُعاد صفّها للعرض العمودي
    41.4: (["أنثى البعوض تحتاج", "بروتين الدم لتصنع بيضها:", "نحو 100 بيضة في المرة.", "بلا دم… لا بيض."],
           ["Females need blood protein", "to make ~100 eggs at a time.", "No blood… no eggs."], "CDC · Mosquito life cycle"),
    88.2: (["عالم بلا لدغات…", "أم بركة بلا حياة؟", "ماذا تختار؟"],
           ["A world without bites…", "or a pond without life?", "What would you choose?"], "العلماء ما زالوا يختلفون"),
}


def vcard(t):
    for a, b, *_ in RN.CARDS:
        if a <= t < b and a in VCARDS:
            ar, en, src = VCARDS[a]
            op = RN.rng(t, a, a + 0.45) * (1 - RN.rng(t, b - 0.45, b))
            hgt = 90 + 74 * len(ar) + 52 * len(en) + 60
            y0 = 960 - hgt / 2
            g = f'<g opacity="{op:.3f}"><rect width="{W}" height="{H}" fill="#000" opacity="0.5"/>'
            g += f'<rect x="60" y="{y0:.0f}" width="960" height="{hgt}" rx="26" fill="#120E1E" fill-opacity="0.94" stroke="{RN.SCARF}" stroke-width="4"/>'
            y = y0 + 88
            for s in ar:
                g += f'<text x="540" y="{y:.0f}" {FONT} font-weight="bold" font-size="54" fill="#FFF6E0" text-anchor="middle" direction="rtl">{s}</text>'
                y += 74
            for s in en:
                g += f'<text x="540" y="{y:.0f}" {FONT} font-style="italic" font-size="38" fill="#BFD9F2" text-anchor="middle">{s}</text>'
                y += 52
            rtl = ' direction="rtl"' if any("\u0600" <= c <= "\u06FF" for c in src) else ""
            g += f'<text x="540" y="{y + 6:.0f}" {FONT} font-size="30" fill="#B4AEC8" text-anchor="middle"{rtl}>{src}</text>'
            return g + "</g>"
    return ""


RN.card = lambda t: ""                       # بطاقات الأفقي لا تُرسم في الشورت


def frame(ts):
    t = src_time(ts)
    full = RN.frame(t)
    inner = full[full.index(">") + 1:full.rindex("</svg>")]
    scene = (f'<svg x="0" y="{IMG_Y}" width="{W}" height="{CH * K:.0f}" viewBox="{960 - CW / 2} 0 {CW} {CH}">{inner}</svg>')
    o = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#0C0A16"/>{scene}'
    o += (f'<defs><linearGradient id="gt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0C0A16"/><stop offset="1" stop-color="#0C0A16" stop-opacity="0"/></linearGradient>'
          f'<linearGradient id="gb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#0C0A16"/><stop offset="1" stop-color="#0C0A16" stop-opacity="0"/></linearGradient></defs>'
          f'<rect y="{IMG_Y}" width="{W}" height="90" fill="url(#gt)"/><rect y="{IMG_Y + CH * K - 140:.0f}" width="{W}" height="140" fill="url(#gb)"/>')
    # الخطّاف ثم الاسم
    h1 = 1 - RN.rng(ts, 2.6, 3.0)
    if h1 > 0:
        o += txt(540, 120, HOOK_AR, 64, bold=True, rtl=True, op=h1)
        o += txt(540, 190, HOOK_EN, 38, "#CFCDC8", it=True, op=h1)
    h2 = RN.rng(ts, 3.0, 3.4) * (1 - RN.rng(ts, 6.4, 6.8))
    if h2 > 0:
        o += txt(540, 120, HOOK2_AR, 64, bold=True, rtl=True, op=h2)
        o += txt(540, 190, HOOK2_EN, 38, "#CFCDC8", it=True, op=h2)
    o += txt(540, 140, "ماذا لو؟ · What If?", 56, bold=True, op=RN.rng(ts, 6.8, 7.3))
    o += vcard(t)
    end = RN.rng(ts, DUR - 2.2, DUR - 1.7)
    if end > 0:
        o += f'<rect width="{W}" height="{H}" fill="#000" opacity="{0.75 * end:.2f}"/>'
        o += txt(540, 900, "الحلقة كاملة على القناة", 64, bold=True, rtl=True, op=end)
        o += txt(540, 980, "Full episode on the channel", 44, "#CFCDC8", it=True, op=end)
    fade = RN.rng(ts, DUR - 0.4, DUR)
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
elif mode == "--audio":
    parts, labels = [], []
    for i, (a, b) in enumerate(SEGS):
        parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.08,afade=t=out:st={b - a - 0.12:.2f}:d=0.12[a{i}]")
        labels.append(f"[a{i}]")
    fc = ";".join(parts) + f";{''.join(labels)}concat=n={len(SEGS)}:v=0:a=1,afade=t=out:st={DUR - 0.6:.2f}:d=0.6[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{RN.S}/mix.wav", "-filter_complex", fc, "-map", "[o]", f"{S}/short.wav"], check=True)
    print(DUR)
