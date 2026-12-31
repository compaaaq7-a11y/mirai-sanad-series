# موسيقى أصلية مؤلفة برمجياً (بلا عيّنات خارجية) لمشهد «مسرح الغروب» — 60 ث، 44.1 kHz
import math, random, struct, wave
SR = 44100; DUR = 60.0; N = int(SR * DUR)
buf = [0.0] * N
random.seed(7)

def add(start, length, fn, gain=1.0):
    i0 = int(start * SR); n = int(length * SR)
    for i in range(n):
        j = i0 + i
        if 0 <= j < N:
            buf[j] += gain * fn(i / SR, i / n)

def pluck(freq, vol):
    def f(t, p):
        return vol * math.exp(-t * 5.0) * (math.sin(2 * math.pi * freq * t) + .3 * math.sin(4 * math.pi * freq * t))
    return f

def bass(freq, vol):
    def f(t, p):
        return vol * math.exp(-t * 3.0) * math.sin(2 * math.pi * freq * t)
    return f

def drum(vol):
    def f(t, p):
        return vol * math.exp(-t * 18) * math.sin(2 * math.pi * (120 - 60 * t) * t)
    return f

def noise(vol, decay):
    def f(t, p):
        return vol * math.exp(-t * decay) * (random.random() * 2 - 1)
    return f

def clap(vol):
    def f(t, p):
        return vol * math.exp(-t * 30) * (random.random() * 2 - 1) * (1 if t < .15 else .4)
    return f

# سلّم خماسي (دو الكبير الخماسي): C D E G A
PENT = {'C4': 261.6, 'D4': 293.7, 'E4': 329.6, 'G4': 392.0, 'A4': 440.0, 'C5': 523.3, 'D5': 587.3, 'E5': 659.3, 'G5': 784.0}
# لحن مبسط يتكرر (كل نوتة 0.5 ث)
MEL = ['C4', 'E4', 'G4', 'A4', 'G4', 'E4', 'D4', 'E4', 'G4', 'A4', 'C5', 'A4', 'G4', 'E4', 'D4', 'C4']
BASS = ['C4', 'A4', 'G4', 'G4']

# 1) الكواليس 0–10: لحن خفيف بنبض هادئ
t = 0.0
for k in range(int(10 / .5)):
    add(k * .5, .45, pluck(PENT[MEL[k % len(MEL)]] / 2, .10))
# 2) العروض 10–25: إيقاع أعلى بنبض ربع ثانية، وتصفيق عند كل بطاقة
for k in range(int(15 / .5)):
    st = 10 + k * .5
    add(st, .45, pluck(PENT[MEL[k % len(MEL)]], .14))
    if k % 2 == 0: add(st, .3, bass(PENT[BASS[(k // 2) % 4]] / 4, .16))
for c in (10.4, 14.1, 17.9, 21.6):
    add(c, .25, clap(.22))
# 3) السؤال 25–38: توتّر بنبض بطيء وصوت طبل عند كل بطاقة
for c in (25.0, 31.0, 34.5):
    add(c, .35, drum(.5))
for k in range(int(13 / .5)):
    add(25 + k * .5, .3, pluck(PENT[MEL[(k + 3) % len(MEL)]] / 2, .08))
# 4) الركض 38–50: إيقاع متسارع وصوت هواء
add(38, 6, noise(.05, .3))
for k in range(int(12 / .25)):
    add(38 + k * .25, .12, clap(.12) if k % 2 else drum(.25))
# 5) الذروة 50–60: صعود ثم كورال ختامي
add(50, 3, noise(.12, 1.2))
for k, n in enumerate(['C4', 'E4', 'G4', 'C5']):
    add(53 + k * .25, 1.5, pluck(PENT[n], .22))
for n in ('C4', 'E4', 'G4'):
    add(53, 6.5, pluck(PENT[n] / 2, .10))
for k in range(int(6 / .5)):
    add(53 + k * .5, .45, pluck(PENT[MEL[k % len(MEL)]], .16))
add(53, 7, drum(.4))

# تطبيع وقص لمنع التشويه، ومنحنى دخول/خروج
peak = max(1e-9, max(abs(x) for x in buf))
gain = .85 / peak
out = bytearray()
for i, x in enumerate(buf):
    env = min(1.0, i / (SR * .3)) * min(1.0, (N - i) / (SR * .8))
    v = max(-1.0, min(1.0, x * gain * env))
    out += struct.pack('<h', int(v * 32767))
with wave.open('music.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(out))
print('music ok', N / SR, 's')
