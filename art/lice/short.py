"""نسخة الشورتس العمودية من «وليمة القمل»: مقاطع مختارة من الفيلم، تبدأ بخطّاف السقوط على المائدة.
الاستعمال: --still | --frames A B | --audio"""
import os, sys, json, subprocess
os.environ["VERT"] = "1"
import render as R

S = R.S
# (من، إلى، مركز الكادر الأفقي في العالم)
SEGS = [(50.0, 52.6, 980), (9.8, 13.0, 1080), (15.4, 20.0, 960), (32.8, 37.0, 1350), (40.0, 44.0, 960), (48.6, 53.6, 980),
        (56.6, 61.6, 1120), (62.0, 66.0, 960), (70.0, 74.0, 960), (77.0, 85.0, 960), (85.0, 92.5, 1240)]
FPS = 30
FR = []
for a, b, f in SEGS:
    n = round((b - a) * FPS)
    FR += [(a + i / FPS, f) for i in range(n)]
N = len(FR)


def hook_title(i):
    tt = i / FPS
    u = R.rng(tt, 0.1, 0.6, R.eout) * (1 - R.rng(tt, 2.2, 2.6))
    R.TQ.append(("وليمة القمل", "The Lice Feast", 250, u, 110, "#FFF7E6")) if u > 0 else None
    return R.vtitles()


def vframe(i):
    t, f = FR[i]
    o = R.frame(t, f)
    if i < 80:
        o = o.replace("</svg>", hook_title(i) + "</svg>")
    # نهاية: تلاشٍ أخير
    if i > N - 30:
        o = o.replace("</svg>", f'<rect width="1080" height="1920" fill="#1A0A20" opacity="{(i - (N - 30)) / 30:.2f}"/></svg>')
    return o


if __name__ == "__main__":
    mode = sys.argv[1]
    out = f"{S}/vframes"
    os.makedirs(out, exist_ok=True)
    if mode == "--still":
        man = []
        for i in [int(x) for x in sys.argv[2].split(",")]:
            open(f"{S}/v_{i}.svg", "w").write(vframe(i))
            man.append({"svg": f"{S}/v_{i}.svg", "png": f"{S}/v_{i}.png", "w": 1080, "h": 1920})
        json.dump(man, open(f"{S}/vst.json", "w"))
        subprocess.run(["node", "/home/user/mirai-sanad-series/ads/characters/2d/render_svgs.js", f"{S}/vst.json"], check=True, stdout=subprocess.DEVNULL)
    elif mode == "--frames":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i in range(a, min(b, N)):
            open(f"{out}/{i:05d}.svg", "w").write(vframe(i))
    elif mode == "--n":
        print(N)
    elif mode == "--audio":
        # قصّ صوت الفيلم بنفس المقاطع مع تداخل صغير، ثم إتقان بمرورين
        parts, fl = [], []
        for k, (a, b, f) in enumerate(SEGS):
            parts += ["-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f"{S}/mix.wav"]
        n = len(SEGS)
        fc = "".join(f"[{k}:a]afade=t=in:d=0.04,afade=t=out:st={SEGS[k][1] - SEGS[k][0] - 0.04:.3f}:d=0.04[a{k}];" for k in range(n))
        fc += "".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1,afade=t=out:st={N / FPS - 1.0:.2f}:d=1.0"
        base = ["ffmpeg", "-v", "info", "-y"] + parts
        import re
        r = subprocess.run(base + ["-filter_complex", fc + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[o]", "-map", "[o]", "-f", "null", "-"],
                           capture_output=True, text=True)
        mm = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
        ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:"
              f"measured_LRA={mm['input_lra']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true")
        subprocess.run(base + ["-filter_complex", fc + "," + ln + "[o]", "-map", "[o]", "-ar", "48000", f"{S}/vmix.wav"], check=True, capture_output=True)
        print("ok", N / FPS)
