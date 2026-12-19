"""لوحة القصة لمقدّمة «سباق الطيور»: لقطة من كل مشهد."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import race as R
TIMES = [1.3, 3.9, 5.3, 6.6, 8.6, 11.0, 14.3]
out = sys.argv[1]
caps = []
for i, t in enumerate(TIMES):
    open(f"{out}/{i:05d}.svg", "w").write(R.frame(t))
    caps.append((t, next(c for a, b, fn, c in R.TIMELINE if a <= t < b)))
cells = "".join(f'<div class="c"><img src="{i:05d}.jpg"><p><b>{t:04.1f} ث</b> {c}</p></div>' for i, (t, c) in enumerate(caps))
open(f"{out}/board.html", "w").write(f'''<html dir="rtl"><head><meta charset="utf-8"><style>
body{{margin:0;background:#FFF4DE;font-family:"Baloo Bhaijaan 2",sans-serif;width:2400px}}
h1{{text-align:center;color:#4D96FF;font-size:64px;margin:24px 0 0}} h2{{text-align:center;color:#4A3B5C;font-size:30px;margin:0 0 16px}}
.g{{display:grid;grid-template-columns:repeat(7,1fr);gap:16px;padding:0 20px 24px}}
.c{{background:#fff;border-radius:18px;padding:10px;box-shadow:0 4px 10px #0002}} img{{width:100%;border-radius:10px;display:block}}
p{{margin:8px 4px 2px;font-size:22px;line-height:1.35;color:#4A3B5C}} b{{color:#E94F6A}}</style></head><body>
<h1>سباق الطيور — مقدّمة 15 ثانية</h1><h2>لوحة القصة: لقطة من كل مشهد (الكتابة هنا للوحة فقط، والمشاهد بلا كتابة)</h2>
<div class="g">{cells}</div></body></html>''')
