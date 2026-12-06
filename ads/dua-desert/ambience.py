# أصوات الطبيعة لـ «دعاء في الصحراء» (مولّدة محلياً، بلا حقوق): ريح تتبع منحنى WIND في dua.html، فحيح رمل في العصفة،
# صمت تام بعد الدعاء، ثم صراصير ليل خافتة ونسمة. python3 ambience.py → ambience.wav (31 ث، 48kHz ستيريو)
import numpy as np, wave
SR, DUR = 48000, 31.0
t = np.arange(int(SR * DUR)) / SR
sm = lambda p: (lambda q: q * q * (3 - 2 * q))(np.clip(p, 0, 1))
seg = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)
WIND = 1.0 * (1 - sm(seg(t, 1.8, 3.2))) + .5 * sm(seg(t, 1.8, 3.2)) * (1 - sm(seg(t, 9.6, 11.4))) \
     + .12 * sm(seg(t, 9.6, 11.4)) * (1 - sm(seg(t, 20.6, 21.8))) + .18 * sm(seg(t, 26, 28))
rng = np.random.default_rng(7)
def lowpass(x, a):                       # مرشّح أحادي القطب
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def lp_fast(x, a, n=2):
    from scipy.signal import lfilter
    for _ in range(n): x = lfilter([a], [1, a - 1], x)
    return x
try: lp = lp_fast
except Exception: lp = lambda x, a, n=2: lowpass(x, a)
out = np.zeros((len(t), 2))
for ch in range(2):
    n = rng.normal(0, 1, len(t))
    body = lp(n, .012, 2) * 9                                   # هدير الريح المنخفض
    whistle = lp(n, .06, 1) * (1 + .5 * np.sin(2 * np.pi * (.21 + .03 * ch) * t))  # صفير يتموّج
    gust = (lp(n, .35, 1) - lp(n, .05, 1)) * 1.4 * (1 - sm(seg(t, .2, 3.4)))      # فحيح الرمل في العصفة الأولى
    w = WIND ** 1.3
    out[:, ch] = (body * .55 + whistle * .35) * w + gust * WIND
# صراصير الليل (من 25.5 ث): نبضات قصيرة 4.4 كيلوهرتز
cr = np.zeros(len(t)); k = 25.5
while k < DUR - .3:
    for j in range(3):
        s0 = int((k + j * .055) * SR); L = int(.035 * SR); tt = np.arange(L) / SR
        if s0 + L < len(cr): cr[s0:s0 + L] += np.sin(2 * np.pi * 4400 * tt) * np.sin(np.pi * tt / tt[-1]) ** 2
    k += .62 + rng.random() * .25
cr *= .05 * sm(seg(t, 25.5, 27.5))
out[:, 0] += cr; out[:, 1] += np.roll(cr, int(.012 * SR)) * .8
out *= .32 / (np.abs(out).max() + 1e-9)
out *= (1 - sm(seg(t, DUR - .6, DUR)))[:, None]                           # تلاشٍ صغير في النهاية
pcm = (np.clip(out, -1, 1) * 32767).astype(np.int16)
with wave.open('ambience.wav', 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
print('ambience.wav', DUR, 's')
