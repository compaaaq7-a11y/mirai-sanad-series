"""المقطع القصير العمودي لـ«أثر الدم» (yt-shorts): 60–80 ث — غُصين يرى الحبل، يتسلّق، الجرس يرنّ، الذئب يفلت رصّوص، الضمّة.
قصّ متّجه (SVG) من لقطات الحلقة نفسها إلى 1080×1920 بلا فقدان دقة.  python3 short.py A B"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R

T0, T1 = 60.0, 80.0
CX = [(60.0, 1220.0), (63.5, 1280.0), (64.4, 1000.0), (70.0, 960.0), (71.6, 1080.0), (72.2, 900.0), (73.0, 1000.0),
      (74.0, 940.0), (75.0, 790.0), (80.0, 790.0)]
VW = 1080 * 9 / 16
OUT = f"{R.S}/short"


def vframe(t):
    s = R.frame(t)
    cx = R.kf(t, CX)
    x0 = min(max(cx - VW / 2, 0), 1920 - VW)
    head = f'<svg xmlns="http://www.w3.org/2000/svg" width="{R.W}" height="{R.H}" viewBox="0 0 {R.W} {R.H}">'
    assert s.startswith(head)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="{x0:.1f} 0 {VW:.2f} 1080">' + s[len(head):]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for i in range(a, b):
        open(f"{OUT}/{i:05d}.svg", "w").write(vframe(T0 + i / R.FPS))
