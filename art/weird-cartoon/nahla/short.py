"""شورت «النحلة شَهدة» العمودي (1080×1920): السقوط ← القلق ← الحلزون ← الطيران ← العودة، بخطّاف أول ثانيتين
(hookscore 72) وبطاقة ختام.
python3 short.py --still 0,5,15 | --frames A B | --audio"""
import sys, os, json, subprocess
mode, args = sys.argv[1], sys.argv[2:]
sys.argv = ["x"]
import render as RN

W, H, FPS = 1080, 1920, 30
SEGS = [(31.0, 37.2), (50.0, 54.0), (56.5, 59.5), (65.0, 69.0), (72.0, 77.0), (86.5, 92.6), (111.0, 119.6), (122.4, 125.0)]
DUR = sum(b - a for a, b in SEGS)
S = RN.S + "/short"
CW, CH = 760, 1080
K = W / CW
IMG_Y = 250
FONT = 'font-family="DejaVu Sans"'
HOOK_AR, HOOK_EN = "صديقتك تسقط بعيداً عن البيت…", "Your friend falls far from home"
HOOK2_AR, HOOK2_EN = "تغيب 3 أيام… فلماذا بقي الحلزون؟", "and you lose her for 3 days. Why did a snail stay?"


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


def vcard(t):
    return ""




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
    h1 = 1 - RN.rng(ts, 2.4, 2.8)
    if h1 > 0:
        o += txt(540, 120, HOOK_AR, 54, bold=True, rtl=True, op=h1)
        o += txt(540, 190, HOOK_EN, 34, "#CFCDC8", it=True, op=h1)
    h2 = RN.rng(ts, 2.8, 3.2) * (1 - RN.rng(ts, 6.6, 7.0))
    if h2 > 0:
        o += txt(540, 120, HOOK2_AR, 52, bold=True, rtl=True, op=h2)
        o += txt(540, 190, HOOK2_EN, 32, "#CFCDC8", it=True, op=h2)
    o += txt(540, 140, "شَهدة · Shahda", 56, bold=True, op=RN.rng(ts, 6.8, 7.3))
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
