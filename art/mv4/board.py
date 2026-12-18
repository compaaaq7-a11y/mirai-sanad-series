"""لوحة القصة: لقطة من كل مشهد عند لحظته في الأغنية → SVG للرسم ثم HTML للوحة."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film as F
TIMES = [1.6, 5.6, 8.9, 12.4, 16.6, 19.5, 23.0, 29.5, 38.9, 46.8, 51.6, 60.2, 65.4, 67.4, 71.6, 75.6, 80.0]
out = sys.argv[1]
caps = []
for i, t in enumerate(TIMES):
    open(f"{out}/{i:05d}.svg", "w").write(F.frame(t))
    cap = next(c for a, b, fn, c in F.TIMELINE if a <= t < b)
    caps.append((t, cap))
m, s = divmod(0, 60)
cells = "".join(f'<div class="c"><img src="{i:05d}.jpg"><p><b>{int(t // 60)}:{t % 60:04.1f}</b> {c}</p></div>' for i, (t, c) in enumerate(caps))
open(f"{out}/board.html", "w").write(f'''<html dir="rtl"><head><meta charset="utf-8"><style>
body{{margin:0;background:#FFF4DE;font-family:"Baloo Bhaijaan 2",sans-serif;width:2400px}}
h1{{text-align:center;color:#E94F6A;font-size:64px;margin:24px 0 0}} h2{{text-align:center;color:#4A3B5C;font-size:30px;margin:0 0 16px}}
.g{{display:grid;grid-template-columns:repeat(6,1fr);gap:18px;padding:0 24px 24px}}
.c{{background:#fff;border-radius:18px;padding:10px;box-shadow:0 4px 10px #0002}} img{{width:100%;border-radius:10px;display:block}}
p{{margin:8px 4px 2px;font-size:22px;line-height:1.35;color:#4A3B5C}} b{{color:#E94F6A}}</style></head><body>
<h1>ماما زمانها جاية — رسوم مسطّحة بأسلوب كتب القصص</h1><h2>لوحة القصة: لقطة من كل مشهد عند توقيته في الأغنية (0:00 → 1:20)</h2>
<div class="g">{cells}</div></body></html>''')
