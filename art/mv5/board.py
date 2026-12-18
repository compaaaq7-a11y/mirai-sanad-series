"""لوحة القصة لأغنية الحليب: لقطة من كل مشهد عند لحظته."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import milk as M
TIMES = [2.6, 6.4, 11.2, 14.4, 19.9, 27.6, 31.2, 36.0, 40.0, 45.6, 49.6, 53.0, 58.6, 67.2, 74.6, 77.4, 82.1, 87.0, 92.6, 103.4]
out = sys.argv[1]
caps = []
for i, t in enumerate(TIMES):
    open(f"{out}/{i:05d}.svg", "w").write(M.frame(t))
    caps.append((t, next(c for a, b, fn, c in M.TIMELINE if a <= t < b)))
cells = "".join(f'<div class="c"><img src="{i:05d}.jpg"><p><b>{int(t // 60)}:{t % 60:04.1f}</b> {c}</p></div>' for i, (t, c) in enumerate(caps))
open(f"{out}/board.html", "w").write(f'''<html dir="rtl"><head><meta charset="utf-8"><style>
body{{margin:0;background:#FFF4DE;font-family:"Baloo Bhaijaan 2",sans-serif;width:2400px}}
h1{{text-align:center;color:#4D96FF;font-size:64px;margin:24px 0 0}} h2{{text-align:center;color:#4A3B5C;font-size:30px;margin:0 0 16px}}
.g{{display:grid;grid-template-columns:repeat(7,1fr);gap:16px;padding:0 20px 24px}}
.c{{background:#fff;border-radius:18px;padding:10px;box-shadow:0 4px 10px #0002}} img{{width:100%;border-radius:10px;display:block}}
p{{margin:8px 4px 2px;font-size:21px;line-height:1.35;color:#4A3B5C}} b{{color:#E94F6A}}</style></head><body>
<h1>أغنية الحليب — رسوم مسطّحة بأسلوب كتب القصص</h1><h2>لوحة القصة: لقطة من كل مشهد عند توقيته في الأغنية (0:00 → 1:46)</h2>
<div class="g">{cells}</div></body></html>''')
