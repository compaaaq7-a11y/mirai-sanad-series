"""مزج صوت الحلقة: موسيقى «لحن» + ضجيج السوق (CC0 من freesound) بغلاف يتبع المشاهد.

    python3 mix_audio.py MUSIC.wav OUT.wav
المصادر: sfx/esperaza.mp3 = «Esperaza market crowd binaural» (freesound 704777، CC0)
         sfx/thai.mp3     = «Thailand market ext covered busy» (freesound 177695، CC0)
         sfx/whoosh.mp3   = «Swoosh 15 Windy» (qubodup، freesound 60002، CC0)
         sfx/boing.mp3    = «Funny Boing» (se2001، freesound 543641، CC0)
"""
import subprocess
import sys

import numpy as np

SR, DUR = 48000, 63.0
HERE = __file__.rsplit("/", 1)[0] or "."


def load(path, start=0.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-i", path, "-t", str(DUR), "-f", "f32le",
                          "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    out = np.zeros((int(SR * DUR), 2), np.float32)
    out[:len(a)] = a[:len(out)]
    return out


def env(keys):
    """غلاف بالديسيبل من مفاتيح (زمن، dB) بانتقال ناعم."""
    t = np.arange(int(SR * DUR)) / SR
    ts, vs = zip(*keys)
    return (10 ** (np.interp(t, ts, vs) / 20))[:, None].astype(np.float32)


music = load(sys.argv[1])
crowd = load(f"{HERE}/sfx/esperaza.mp3", 4.0) * 10 ** ((-16.1 + 16.1) / 20)    # المصدر عند −16 LUFS
busy = load(f"{HERE}/sfx/thai.mp3", 10.0) * 10 ** ((23.0 - 16.1) / 20)        # يُرفع إلى مستوى الأوّل
# مستويات الضجيج (dB نسبةً إلى −16 LUFS): حيوية في المدخل، تعلو مع الزحام والإفلات، تطغى عند الضياع، وتهدأ عند اللقاء
crowd_db = [(0, -40), (0.8, -14), (11.0, -14), (12.0, -8), (14.4, -8), (14.6, -16), (20.4, -16), (21.4, -9),
            (35.8, -9), (36.2, -15), (42.4, -16), (43.0, -20), (55.0, -20), (61.0, -28), (63, -60)]
busy_db = [(0, -60), (11.0, -60), (12.0, -14), (14.4, -14), (14.6, -60), (20.4, -60), (21.6, -12), (35.8, -12),
           (36.4, -60), (63, -60)]
music_db = [(0, 0), (20.4, 0), (21.6, -3), (35.6, -3), (36.4, 0), (63, 0)]
mix = music * env(music_db) + crowd * env(crowd_db) + busy * env(busy_db)

# اللحظة الطريفة: ريح تطيّر الدوّارة (17.0)، «بوينغ» حين تحطّ على رأسه (18.2)، وريح تعيدها (19.4)
def place(clip, at, db):
    global mix
    n = int(at * SR)
    c = clip[:len(mix) - n]
    nz = np.nonzero(np.abs(c).max(axis=1) > 1e-4)[0]
    c = c[:nz[-1] + 1] if len(nz) else c[:0]
    mix[n:n + len(c)] += c * 10 ** (db / 20)


whoosh, boing = load(f"{HERE}/sfx/whoosh.mp3"), load(f"{HERE}/sfx/boing.mp3")
place(whoosh, 16.9, -6)
place(boing, 18.15, 18)
place(whoosh, 19.3, -6)
peak = np.abs(mix).max()
if peak > 0.89:
    mix *= 0.89 / peak
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", sys.argv[2]],
               input=mix.astype(np.float32).tobytes(), check=True)
print("mixed", sys.argv[2], f"peak {peak:.2f}")
