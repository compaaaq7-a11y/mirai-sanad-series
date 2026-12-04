#!/usr/bin/env python3
"""صانع الصور المتحركة GIF: من فيديو، أو مجلد إطارات، أو صفحة HTML متحركة.

جودة عالية بلوحة ألوان خاصة بكل مقطع (palettegen/paletteuse على مرحلتين)،
وتصغير تلقائي حتى يدخل الملف تحت حدّ الحجم المطلوب.

أمثلة:
  python gif.py video  --in ep.mp4 --start 1.5 --dur 2.4 --width 480 --out hook.gif
  python gif.py video  --in ep.mp4 --start 20 --dur 2 --crop square --bounce --preset whatsapp --out s.gif
  python gif.py frames --in build/frames --fps 12 --width 400 --out loop.gif
  python gif.py html   --in page.html --dur 3 --fps 15 --size 600x600 --out anim.gif
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile

# حدود الحجم الشائعة (ميغابايت) — preset يضبط الحدّ والعرض المبدئي
PRESETS = {
    "whatsapp": (6.0, 480),     # حدّ مشاركة GIF في واتساب (~6MB)؛ يتحوّل عندهم لفيديو
    "telegram": (10.0, 512),
    "discord": (10.0, 480),
    "x": (15.0, 600),           # X/تويتر
    "giphy": (8.0, 480),
    "web": (2.0, 400),          # صفحات المواقع وملفات README
    "email": (1.0, 360),
}


def ff(*args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg: " + r.stderr.strip()[-600:])


def crop_filter(kind):
    if kind == "square":
        return "crop='min(iw,ih)':'min(iw,ih)'"
    if kind == "9:16":
        return "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)'"
    if kind == "16:9":
        return "crop='min(iw,ih*16/9)':'min(ih,iw*9/16)'"
    if kind and ":" in kind and kind.count(":") == 3:      # w:h:x:y صريح
        return "crop=" + kind
    return None


def encode(src_args, out, a, width, fps, colors):
    """تحويل على مرحلتين: لوحة ألوان مثالية ثم تطبيقها مع تنعيم (dither)."""
    chain = []
    c = crop_filter(a.crop)
    if c:
        chain.append(c)
    chain += [f"fps={fps}", f"scale={width}:-2:flags=lanczos"]
    if a.bounce:   # ذهاب وإياب: حلقة سلسة بلا قفزة
        chain.append("split[f][r];[r]reverse,trim=start_frame=1,setpts=PTS-STARTPTS[rv];[f][rv]concat=n=2:v=1:a=0")
    base = ",".join(chain)
    stats = "diff" if a.still_bg else "full"
    dither = {"none": "none", "bayer": "bayer:bayer_scale=3", "sierra": "sierra2_4a", "fs": "floyd_steinberg"}[a.dither]
    graph = (f"{base},split[a][b];[a]palettegen=max_colors={colors}:stats_mode={stats}[p];"
             f"[b][p]paletteuse=dither={dither}:diff_mode=rectangle")
    ff(*src_args, "-filter_complex", graph, "-loop", str(a.loop), out)
    return os.path.getsize(out) / 1e6


def fit(src_args, a):
    """يصغّر العرض ثم الإطارات ثم الألوان حتى يدخل تحت max-mb."""
    width, fps, colors = a.width, a.fps, a.colors
    for _ in range(12):
        mb = encode(src_args, a.out, a, width, fps, colors)
        print(f"  {width}px · {fps}fps · {colors} لون → {mb:.2f} MB")
        if not a.max_mb or mb <= a.max_mb:
            return mb
        if width > 320:
            width = int(width * 0.85) // 2 * 2
        elif fps > 10:
            fps -= 2
        elif colors > 64:
            colors //= 2
        else:
            width = int(width * 0.85) // 2 * 2
    print("⚠️ لم يصل للحدّ المطلوب؛ قصّر المدة أو صغّر الحجم يدوياً")
    return mb


def from_html(a, tmp):
    """يسجّل صفحة HTML إطاراً إطاراً. إن عرّفت الصفحة window.seek(t) تُستعمل (دقيق)،
    وإلا تُجمَّد حركات CSS/Web Animations وتُقدَّم يدوياً."""
    w, h = (int(v) for v in a.size.lower().split("x"))
    js = r"""
const { chromium } = require('playwright');
(async () => {
  const [html, dir, w, h, dur, fps] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +w, height: +h } });
  await p.goto(html.startsWith('http') ? html : 'file://' + html); await p.waitForTimeout(300);
  await p.evaluate(() => window.engineReady);
  const hasSeek = await p.evaluate(() => typeof window.seek === 'function');
  if (!hasSeek) await p.evaluate(() => document.getAnimations().forEach(an => an.pause()));
  const n = Math.round(+dur * +fps);
  for (let i = 0; i < n; i++) {
    const t = i / +fps;
    if (hasSeek) await p.evaluate(t => window.seek(t), t);
    else await p.evaluate(ms => document.getAnimations().forEach(an => an.currentTime = ms), t * 1000);
    await p.screenshot({ path: `${dir}/f${String(i).padStart(5, '0')}.png`, omitBackground: false });
  }
  await b.close();
})();
"""
    jsf = os.path.join(tmp, "rec.js")
    open(jsf, "w").write(js)
    html = a.inp if a.inp.startswith("http") else os.path.abspath(a.inp)
    subprocess.run(["node", jsf, html, tmp, str(w), str(h), str(a.dur), str(a.fps)], check=True)
    return ["-framerate", str(a.fps), "-i", os.path.join(tmp, "f%05d.png")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["video", "frames", "html"])
    ap.add_argument("--in", dest="inp", required=True, help="ملف فيديو، أو مجلد إطارات PNG/JPG، أو صفحة HTML")
    ap.add_argument("--out", required=True)
    ap.add_argument("--start", type=float, default=0.0, help="بداية المقطع بالثواني (فيديو)")
    ap.add_argument("--dur", type=float, default=3.0, help="المدة بالثواني")
    ap.add_argument("--width", type=int, default=480)
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--colors", type=int, default=256)
    ap.add_argument("--crop", help="square | 9:16 | 16:9 | w:h:x:y")
    ap.add_argument("--bounce", action="store_true", help="حلقة ذهاب وإياب")
    ap.add_argument("--dither", default="sierra", choices=["sierra", "bayer", "fs", "none"],
                    help="sierra للصور والتدرّجات، bayer أصغر حجماً، none للرسوم المسطّحة")
    ap.add_argument("--still-bg", action="store_true", help="الخلفية ثابتة: لوحة الألوان للأجزاء المتحركة فقط")
    ap.add_argument("--loop", type=int, default=0, help="0 = تكرار بلا نهاية، -1 = مرة واحدة")
    ap.add_argument("--max-mb", type=float, default=0, help="حدّ الحجم؛ يصغّر تلقائياً حتى يدخل")
    ap.add_argument("--preset", choices=PRESETS, help="whatsapp/telegram/discord/x/giphy/web/email")
    ap.add_argument("--size", default="600x600", help="أبعاد صفحة HTML عند التسجيل")
    a = ap.parse_args()
    if a.preset:
        mb, w = PRESETS[a.preset]
        a.max_mb = a.max_mb or mb
        if a.width == 480:
            a.width = w
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="gif_")
    try:
        if a.mode == "video":
            src = ["-ss", str(a.start), "-t", str(a.dur), "-i", a.inp]
        elif a.mode == "frames":
            files = sorted(glob.glob(os.path.join(a.inp, "*.png")) or glob.glob(os.path.join(a.inp, "*.jpg")))
            if not files:
                sys.exit("لا إطارات PNG/JPG في " + a.inp)
            lst = os.path.join(tmp, "list.txt")
            with open(lst, "w") as f:
                for p in files:
                    f.write(f"file '{os.path.abspath(p)}'\nduration {1 / a.fps}\n")
            src = ["-f", "concat", "-safe", "0", "-i", lst]
        else:
            src = from_html(a, tmp)
        mb = fit(src, a)
        print(f"✅ {a.out} ({mb:.2f} MB)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
