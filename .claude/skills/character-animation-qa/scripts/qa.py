#!/usr/bin/env python3
"""فحص جودة التحريك قبل عرض أي معاينة أو تسليم (طبقات المهارة 2–6) — يُخرج pass / revise / fail.

  python3 qa.py --html <مشهد.html> [--mp4 <نهائي.mp4>] [--samples 12] [--out qa_dir] [--expect-audio] [--size 1080x1920]

طبقات الفحص:
  [المتصفح] أخطاء الصفحة/الكونسول/ملفات مفقودة، وجود seek/DURATION/engineReady، إطارات فارغة، إطارات متجمّدة (لا حركة بين العيّنات).
  [MP4]     الأبعاد، المدة مقابل DURATION، وجود الصوت وعلوّه، إطارات سوداء، تجمّد طويل.
ثم لوحة إطارات contact.jpg للمراجعة البصرية (أطراف منفصلة، طبقات خاطئة، شخصيات خارج الإطار، تعابير غير مقروءة، نص مكسور).
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('--html'); ap.add_argument('--mp4'); ap.add_argument('--samples', type=int, default=12)
ap.add_argument('--out', default='qa_out'); ap.add_argument('--expect-audio', action='store_true'); ap.add_argument('--size', default='1080x1920')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
fail, revise, ok = [], [], []
arr = lambda f: np.asarray(Image.open(f).convert('L').resize((135, 240)), dtype=np.float32)

def judge_frames(files, label):
    ims = [arr(f) for f in files]
    blank = [os.path.basename(f) for f, im in zip(files, ims) if im.std() < 2.0]
    if blank: (fail if len(blank) == len(ims) else revise).append(f'{label}: إطارات فارغة/بلون واحد {blank}')
    diffs = [float(np.abs(x - y).mean()) for x, y in zip(ims, ims[1:])]
    still = sum(d < 0.15 for d in diffs)
    if diffs and still == len(diffs): fail.append(f'{label}: لا حركة إطلاقاً بين العيّنات')
    elif diffs and still > len(diffs) // 2: revise.append(f'{label}: {still}/{len(diffs)} عيّنات متطابقة تقريباً (حركة ميتة؟ أضف خمولاً حيّاً)')
    else: ok.append(f'{label}: حركة موجودة (متوسط الفرق {np.mean(diffs):.1f})' if diffs else f'{label}: إطار واحد')
    return files

frames = []
if a.html:
    html = os.path.abspath(a.html)
    # الملفات المحلية المشار إليها في الصفحة
    src = open(html, encoding='utf-8').read(); base = os.path.dirname(html)
    refs = set(re.findall(r'''(?:src|href)=["'](?!https?:|data:|#)([^"']+)["']''', src))
    missing = [r for r in refs if not os.path.exists(os.path.join(base, r.split('?')[0]))]
    (fail if missing else ok).append(f'ملفات مرتبطة مفقودة: {missing}' if missing else f'كل الملفات المرتبطة موجودة ({len(refs)})')
    dur = None
    probe = subprocess.run(['node', f'{HERE}/frames.cjs', html, f'{a.out}/html', '0'], capture_output=True, text=True)
    try: dur = json.loads(probe.stdout.strip().splitlines()[-1])['api'].get('dur')
    except Exception: pass
    dur = dur or 10
    ts = ','.join(f'{dur * (i + 0.5) / a.samples:.2f}' for i in range(a.samples))
    r = subprocess.run(['node', f'{HERE}/frames.cjs', html, f'{a.out}/html', ts], capture_output=True, text=True)
    try: info = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: fail.append('تعذّر تحميل المشهد في المتصفح: ' + r.stderr[-300:]); info = None
    if info:
        api = info['api']
        if api['seek'] != 'function': fail.append('لا توجد window.seek — المُخرِج لن يعمل')
        else: ok.append(f'واجهة المُخرِج: seek ✓، DURATION={api["dur"]}، engineReady={"✓" if api["ready"] else "✗"}')
        if not api['ready']: revise.append('window.engineReady غير معرّفة — قد تُلتقط إطارات قبل تحميل الخطوط')
        if info['errors']: fail.append(f'أخطاء المتصفح ({len(info["errors"])}): ' + ' | '.join(info['errors'][:5]))
        else: ok.append('لا أخطاء في المتصفح')
        frames = judge_frames(info['files'], 'المعاينة')

if a.mp4:
    pj = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', a.mp4], capture_output=True, text=True).stdout or '{}')
    vs = [s for s in pj.get('streams', []) if s['codec_type'] == 'video']; au = [s for s in pj.get('streams', []) if s['codec_type'] == 'audio']
    if not vs: fail.append('MP4 بلا مسار فيديو')
    else:
        v = vs[0]; size = f'{v["width"]}x{v["height"]}'; d = float(pj['format']['duration'])
        (ok if size == a.size else revise).append(f'الأبعاد {size}' + ('' if size == a.size else f' (المتوقّع {a.size})'))
        ok.append(f'المدة {d:.2f} ث، {v.get("r_frame_rate")} إطار/ث، {v["codec_name"]}/{v.get("pix_fmt")}')
        if v.get('pix_fmt') != 'yuv420p': revise.append('pix_fmt ليس yuv420p — قد لا يعمل على كل الهواتف')
        if a.html and 'dur' in dir() and abs(d - dur) > 0.5: revise.append(f'مدة MP4 ({d:.1f}) تختلف عن DURATION ({dur})')
        if au:
            vol = subprocess.run(['ffmpeg', '-i', a.mp4, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
            mv = re.search(r'mean_volume: (-?[\d.]+)', vol); xv = re.search(r'max_volume: (-?[\d.]+)', vol)
            m, x = float(mv.group(1)), float(xv.group(1))
            (ok if -26 < m < -10 and x <= -0.5 else revise).append(f'الصوت: متوسط {m} dB، ذروة {x} dB' + ('' if -26 < m < -10 and x <= -0.5 else ' (خارج المعقول: الهدف قرابة −15 LUFS بلا قصّ)'))
        else: (fail if a.expect_audio else ok).append('لا يوجد مسار صوت' + (' والمطلوب صوت!' if a.expect_audio else ' (صامت)'))
        bd = subprocess.run(['ffmpeg', '-i', a.mp4, '-vf', 'blackdetect=d=0.4:pix_th=0.08', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
        blacks = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', bd)
        if blacks: revise.append(f'مقاطع سوداء: {[(float(s), float(e)) for s, e in blacks][:4]} (مقصودة؟)')
        fz = subprocess.run(['ffmpeg', '-i', a.mp4, '-vf', 'freezedetect=n=0.0003:d=2.5', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
        freezes = re.findall(r'freeze_start: ([\d.]+)', fz)
        if freezes: revise.append(f'تجمّد ≥ 2.5 ث يبدأ عند {[float(f) for f in freezes][:4]} (أضف حركة خمول؟)')
        os.makedirs(f'{a.out}/mp4', exist_ok=True); mf = []
        for i in range(a.samples):
            t = d * (i + 0.5) / a.samples; f = f'{a.out}/mp4/m_{t:.2f}.png'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', a.mp4, '-frames:v', '1', f], check=False); mf.append(f)
        frames = judge_frames(mf, 'MP4')

if frames:   # لوحة إطارات للمراجعة البصرية (الطبقة 6)
    th = [Image.open(f).convert('RGB').resize((216, 384)) for f in frames if os.path.exists(f)]
    cols = 6; rows = (len(th) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 216, rows * 384), 'white')
    for i, im in enumerate(th): sheet.paste(im, ((i % cols) * 216, (i // cols) * 384))
    sheet.save(f'{a.out}/contact.jpg', quality=85)

verdict = 'fail' if fail else 'revise' if revise else 'pass'
print({'pass': '✅ pass', 'revise': '🟡 revise', 'fail': '❌ fail'}[verdict])
for t, L in (('❌', fail), ('🟡', revise), ('✓', ok)):
    for x in L: print(f'  {t} {x}')
print(f'  ← راجع بعينك: {a.out}/contact.jpg (أطراف منفصلة، طبقات، خروج عن الإطار، تعابير، نص)')
json.dump({'verdict': verdict, 'fail': fail, 'revise': revise, 'ok': ok}, open(f'{a.out}/qa.json', 'w'), ensure_ascii=False, indent=1)
sys.exit(0 if verdict == 'pass' else 1)
