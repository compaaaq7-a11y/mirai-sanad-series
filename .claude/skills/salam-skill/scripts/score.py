#!/usr/bin/env python3
"""مؤلّف موسيقى ومؤثرات خاص بكل مقطع (مجاني، بلا حقوق، بلا إنترنت) — قاعدة: لا تكرّر موسيقى إعلان سابق.

  score.py score.json -o soundtrack.wav

score.json:
{ "duration": 28.7, "bpm": 112, "key": "D",            ← غيّر المقام والسرعة والآلات لكل مقطع
  "sections": [ {"from":0, "to":8.6, "style":"pizz"}, {"from":8.6,"to":11.2,"style":"roll"},
                {"from":11.2,"to":15,"style":"rest"}, {"from":15,"to":19.7,"style":"glock"},
                {"from":21.7,"to":28.7,"style":"party"} ],
  "events": [ ["tap",4.22], ["kick",11.22], ["whoosh_up",11.25], ["boing",13.42], ["ding",17.3],
              ["swish",21.7], ["crowd",21.8,4], ["whistle",22.0], ["wah",5.2], ["rise",7.1,1.5], ["steps",8.6,1.3,0.16] ] }

الأنماط: pizz (أوتار نقر + باص + طبل خفيف)، glock (جرس تفكير هادئ)، roll (قرع طبل يتصاعد)، rest (صمت/هواء)،
party (احتفال: تصفيق + باص + تآلفات نحاسية)، march (مارش طبول)، lofi (بيانو كهربائي بطيء).
المؤثرات: tap kick whoosh whoosh_up boing ding swish crowd whistle wah rise steps pop bounce.
"""
import argparse, json, wave
import numpy as np

SR = 44100
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
rng = np.random.default_rng(7)


def hz(semi_from_a4):
    return 440.0 * 2 ** (semi_from_a4 / 12)


def tt(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def add(buf, sig, t0, g=1.0):
    i = int(t0 * SR)
    if i >= len(buf) or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    j = min(len(buf), i + len(sig))
    buf[i:j] += g * sig[:j - i]


def pluck(f, d=0.5):   # Karplus-Strong
    n = int(d * SR); p = max(2, int(SR / f))
    x = rng.uniform(-1, 1, p); out = np.zeros(n)
    for k in range(n):
        out[k] = x[k % p]
        x[k % p] = 0.5 * (x[k % p] + x[(k + 1) % p]) * 0.996
    return out * 0.6


def bell(f, d=1.2):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) + 0.15 * np.sin(2 * np.pi * f * 5.4 * t)) * np.exp(-t * 3.2) * 0.35


def epiano(f, d=1.0):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * f * t) * np.exp(-t * 4))) * env(len(t), 0.01, 0.6) * 0.3


def brass(f, d=0.4):
    t = tt(d); s = np.zeros_like(t)
    for h in range(1, 7):
        s += np.sin(2 * np.pi * f * h * t) / h ** 1.1
    a = np.minimum(1, t / 0.04) * np.exp(-t * 2.5)
    return s * a * 0.18


def flute(f, d=0.5):
    t = tt(d); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.25)
    ph = np.cumsum(f * vib) / SR
    s = np.sin(2 * np.pi * ph) + 0.18 * np.sin(4 * np.pi * ph) + 0.05 * np.sin(6 * np.pi * ph)
    br = lp(rng.uniform(-1, 1, len(t)), 0.08) * 0.08
    return (s + br) * np.minimum(1, t / 0.06) * np.minimum(1, (d - t) / 0.08).clip(0, 1) * 0.22


def bass(f, d=0.4):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * env(len(t), 0.004, d * 0.6) * 0.5


def kickdrum(g=1.0):
    t = tt(0.35)
    return np.sin(2 * np.pi * (45 * t + 90 / 30 * (1 - np.exp(-30 * t)))) * np.exp(-t * 9) * 0.9 * g


def noise(d):
    return rng.uniform(-1, 1, int(d * SR))


def hp(x, a=0.9):   # مرشح تمرير عالٍ بسيط
    y = np.zeros_like(x); p = 0
    for i in range(1, len(x)):
        p = a * (p + x[i] - x[i - 1]); y[i] = p
    return y


def lp(x, a=0.2):
    y = np.zeros_like(x); p = 0
    for i in range(len(x)):
        p += a * (x[i] - p); y[i] = p
    return y


SN = None
def snare(g=1.0):
    global SN
    if SN is None:
        t = tt(0.22)
        SN = (hp(noise(0.22), 0.7) * np.exp(-t * 18) * 0.5 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.4)
    return SN * g


HAT = None
def hat(g=1.0):
    global HAT
    if HAT is None:
        HAT = hp(noise(0.05), 0.95) * np.exp(-tt(0.05) * 70) * 0.25
    return HAT * g


CLAP = None
def clap(g=1.0):
    global CLAP
    if CLAP is None:
        t = tt(0.25); n = hp(noise(0.25), 0.8)
        e = np.exp(-t * 30) + 0.7 * np.exp(-np.maximum(0, t - 0.012) * 30) * (t > 0.012) + 0.5 * np.exp(-np.maximum(0, t - 0.024) * 25) * (t > 0.024)
        CLAP = n * e * 0.35
    return CLAP * g


def scale(key):
    r = NOTE[key] - 9   # بالنسبة لـ A
    return [r + s for s in (0, 2, 4, 5, 7, 9, 11)]


def section(buf, s, bpm, key):
    a, b, st = s['from'], s['to'], s['style']
    beat = 60 / bpm; sc = scale(key); g = s.get('gain', 1.0)
    n_beats = int((b - a) / beat)
    prog = [0, 3, 4, 0] if st != 'lofi' else [0, 5, 3, 4]   # I IV V I / I vi IV V
    for k in range(n_beats):
        t = a + k * beat; bar = k // 4; deg = prog[bar % 4]; root = sc[deg] - 24
        if st == 'pizz':
            add(buf, bass(hz(root), beat * 0.9), t, 0.5 * g) if k % 2 == 0 else None
            for h, off in ((0, 0), (2, 0.5)):
                mel = sc[(deg + [0, 2, 4, 2, 5, 4, 2, 1][(k * 2 + h // 2) % 8]) % 7] + 12
                add(buf, pluck(hz(mel), 0.45), t + off * beat, 0.32 * g)
            add(buf, hat(), t + beat / 2, 0.6 * g)
            if k % 4 == 2: add(buf, snare(0.35), t, g)
        elif st == 'glock':
            for h in range(2):
                mel = sc[(deg + [4, 2, 0, 2][(k * 2 + h) % 4]) % 7] + 24
                add(buf, bell(hz(mel), 1.4), t + h * beat / 2, 0.22 * g)
            if k % 4 == 0: add(buf, epiano(hz(root + 12), beat * 4), t, 0.35 * g)
        elif st == 'lofi':
            if k % 4 == 0:
                for d in (0, 2, 4, 6):
                    add(buf, epiano(hz(sc[(deg + d) % 7] - 12 + (12 if (deg + d) >= 7 else 0)), beat * 4), t, 0.18 * g)
            add(buf, kickdrum(0.5), t, g) if k % 4 in (0, 2) else add(buf, snare(0.25), t, g)
            add(buf, hat(0.5), t + beat / 2, g)
        elif st == 'march':
            add(buf, kickdrum(0.6), t, g) if k % 2 == 0 else add(buf, snare(0.5), t, g)
            add(buf, snare(0.15), t + beat * 0.75, g)
            add(buf, bass(hz(root), beat), t, 0.4 * g)
        elif st == 'party':
            add(buf, kickdrum(0.8), t, g)
            add(buf, bass(hz(root), beat * 0.45), t + beat / 2, 0.5 * g)
            add(buf, hat(0.8), t + beat / 2, g)
            if k % 2 == 1: add(buf, clap(), t, 0.9 * g)
            if k % 2 == 0:
                for d in (0, 2, 4):
                    add(buf, brass(hz(sc[(deg + d) % 7] + (12 if (deg + d) >= 7 else 0)), beat * 0.8), t, 0.35 * g)
    if st == 'folk':   # ريفي هادئ: نقر أوتار (يوكوليلي) بإيقاع أرپيجيو + ناي يغني لحناً بسيطاً
        mel = [4, 2, 0, 2, 4, 4, 4, None, 2, 2, 2, None, 4, 7, 7, None]
        for k in range(int((b - a) / beat)):
            t = a + k * beat; bar = k // 4; deg = [0, 4, 5, 3][bar % 4]
            for j, dd in enumerate((0, 2, 4, 2)):
                add(buf, pluck(hz(sc[(deg + dd) % 7] - 12 + (12 if deg + dd >= 7 else 0)), 0.5), t + j * beat / 4, 0.16 * g)
            if k % 2 == 0: add(buf, bass(hz(sc[deg] - 24), beat * 1.6), t, 0.3 * g)
            m = mel[k % len(mel)]
            if m is not None and s.get('melody', True): add(buf, flute(hz(sc[m % 7] + 12 + (12 if m >= 7 else 0)), beat * 0.95), t, 0.9 * g)
    if st == 'musicbox':   # تهويدة صندوق موسيقى (3/4 بطيء) — تُشعر بالنعاس
        mel = [4, 2, 0, 2, 4, 4, 5, 4, 2, 1, 2, 0]
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 3, 4, 0][(k // 3) % 4]
            add(buf, bell(hz(sc[mel[k % 12] % 7] + 24), 1.6), t, 0.2 * g)
            if k % 3 == 0: add(buf, bell(hz(sc[deg] + 12), 2.2), t, 0.12 * g)
    if st == 'dreampad':   # حالم ملوّن: وسادة تآلفات ناعمة + أرپيجيو لامع سريع
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 5, 3, 4][(k // 4) % 4]
            if k % 4 == 0:
                for dd in (0, 2, 4):
                    tp = tt(beat * 4); f = hz(sc[(deg + dd) % 7] + (12 if deg + dd >= 7 else 0))
                    add(buf, (np.sin(2 * np.pi * f * tp) + 0.3 * np.sin(2 * np.pi * f * 2.003 * tp)) * np.minimum(1, tp / 0.6) * np.minimum(1, (beat * 4 - tp) / 0.6) * 0.07, t, g)
            for j in range(4):
                add(buf, bell(hz(sc[(deg + [0, 2, 4, 7][j]) % 7] + 24 + (12 if j == 3 else 0)), 0.6), t + j * beat / 4, 0.1 * g)
    if st == 'bouncy':   # مرح نشيط: باص متقافز + تصفيق خفيف + لحن صفير
        mel = [0, 2, 4, None, 4, 5, 4, 2, 0, None, 2, 4, 2, 1, 0, None]
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 3, 4, 0][(k // 4) % 4]
            add(buf, bass(hz(sc[deg] - 24), beat * 0.4), t, 0.5 * g); add(buf, bass(hz(sc[deg] - 12), beat * 0.3), t + beat / 2, 0.3 * g)
            if k % 2 == 1: add(buf, clap(0.5), t, g)
            m = mel[k % 16]
            if m is not None: add(buf, flute(hz(sc[m % 7] + 24), beat * 0.45), t, 0.7 * g)
    if st == 'chiptune':   # ألعاب فيديو: أرپيجيو موجة مربعة + باص نابض + طبول ضوضاء (لعالم المكعبات)
        def sq(f, d, duty=0.5):
            tq = tt(d); ph = (f * tq) % 1
            return np.where(ph < duty, 1.0, -1.0) * np.minimum(1, tq / 0.004) * np.exp(-tq * 6) * 0.12
        mel = [0, 2, 4, 7, 4, 2, 4, 5, 7, 9, 7, 4, 2, 4, 0, None]
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 5, 3, 4][(k // 4) % 4]
            for j in range(4):   # أرپيجيو بأربعة نقرات لكل نبضة
                dd = [0, 2, 4, 2][j]; add(buf, sq(hz(sc[(deg + dd) % 7] + 12 + (12 if deg + dd >= 7 else 0)), beat / 4 * 0.9, 0.25), t + j * beat / 4, 0.55 * g)
            add(buf, sq(hz(sc[deg] - 12), beat * 0.45, 0.5) * 1.4, t, g); add(buf, sq(hz(sc[deg] - 12), beat * 0.3, 0.5), t + beat / 2, g)
            if s.get('melody', True):
                m = mel[k % 16]
                if m is not None: add(buf, sq(hz(sc[m % 7] + 24 + (12 if m >= 7 else 0)), beat * 0.8, 0.5) * 1.1, t, g)
            if k % 2 == 0: add(buf, kickdrum(0.6), t, g)
            else: add(buf, hp(noise(0.08), 0.6) * np.exp(-tt(0.08) * 40) * 0.35, t, g)
            add(buf, hat(0.6), t + beat / 2, g)
    if st == 'tech':   # إلكتروني تقني: بيس دوّار بموجة منشارية مفلترة + كيك رباعي + هاي هات 1/16 + أرپيجيو رقمي
        def saw(f, d):
            tq = tt(d); ph = (f * tq) % 1
            return lp((2 * ph - 1) * np.exp(-tq * 5), 0.12)
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 0, 5, 3][(k // 8) % 4]
            add(buf, kickdrum(0.85), t, g)
            for j in range(4): add(buf, hat(0.5 if j % 2 else 0.25), t + j * beat / 4, g)
            add(buf, saw(hz(sc[deg] - 24), beat * 0.45) * 0.55, t + beat / 2, g)
            if k % 2 == 1: add(buf, clap(0.45), t, g)
            if s.get('melody', True):
                for j in range(2):
                    dd = [0, 4, 7, 4][(k * 2 + j) % 4]; f = hz(sc[(deg + dd) % 7] + 12 + (12 if deg + dd >= 7 else 0))
                    tq = tt(beat / 2 * 0.9); add(buf, np.sin(2 * np.pi * f * tq) * np.exp(-tq * 9) * 0.16 + np.sin(4 * np.pi * f * tq) * np.exp(-tq * 14) * 0.05, t + j * beat / 2, g)
    if st == 'marimba':   # مغامرة مرحة: ماريمبا خشبية بنمط متقاطع + باص متقافز + شيكر خفيف + لحن صفارة
        def mar(f, d):
            tq = tt(d); return (np.sin(2 * np.pi * f * tq) + 0.25 * np.sin(2 * np.pi * f * 4 * tq) * np.exp(-tq * 30)) * np.exp(-tq * 9) * 0.2
        mel = [4, None, 5, 4, 2, None, 0, 2, 4, 4, 7, None, 5, 4, 2, None]
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 4, 5, 3][(k // 4) % 4]
            for j, dd in enumerate((0, 4, 2) if k % 2 == 0 else (4, 7, 4)):   # ثلاث نقرات لكل نبضة (ثلاثيات)
                add(buf, mar(hz(sc[(deg + dd) % 7] + (12 if deg + dd >= 7 else 0)), 0.35), t + j * beat / 3, 0.5 * g)
            if k % 2 == 0: add(buf, bass(hz(sc[deg] - 24), beat * 0.6), t, 0.45 * g)
            else: add(buf, bass(hz(sc[deg] - 12), beat * 0.3), t + beat / 2, 0.3 * g)
            for j in range(2): add(buf, hp(noise(0.05), 0.7) * np.exp(-tt(0.05) * 60) * 0.12, t + j * beat / 2 + beat / 4, g)
            if s.get('melody', True):
                m = mel[k % 16]
                if m is not None: add(buf, flute(hz(sc[m % 7] + 12 + (12 if m >= 7 else 0)), beat * 0.9), t, 0.75 * g)
    if st == 'lament':   # حزن رقيق: وسادة صغرى (vi) + ناي ينزل ببطء + نقرات قيثارة متباعدة
        mel = [5, 4, 2, None, 4, 2, 1, None, 2, 1, 0, None, 1, 2, 5, None]
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [5, 3, 4, 5][(k // 4) % 4]
            if k % 4 == 0:
                for dd in (0, 2, 4):
                    tp = tt(beat * 4); f = hz(sc[(deg + dd) % 7] - 12 + (12 if deg + dd >= 7 else 0))
                    add(buf, np.sin(2 * np.pi * f * tp) * np.minimum(1, tp / 0.8) * np.minimum(1, (beat * 4 - tp) / 0.8) * 0.08, t, g)
            if k % 2 == 0: add(buf, pluck(hz(sc[(deg + [0, 2, 4, 2][(k // 2) % 4]) % 7]), 1.0), t, 0.25 * g)
            m = mel[k % 16]
            if m is not None: add(buf, flute(hz(sc[m % 7] + 12), beat * 1.3), t, 0.7 * g)
    if st == 'pulse':   # إلكتروني سينمائي فاخر: باص نابض عميق + وسادة هوائية + نقرات رقمية متلألئة + ضربة ناعمة كل مازورة
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 5, 3, 4][(k // 4) % 4]
            for j in range(2):   # باص ثُمني ناعم
                tq = tt(beat / 2 * 0.95); f = hz(sc[deg] - 24)
                add(buf, lp(np.sin(2 * np.pi * f * tq) + 0.35 * np.sign(np.sin(2 * np.pi * f * tq)), 0.15) * np.exp(-tq * 5) * 0.32, t + j * beat / 2, g)
            if k % 4 == 0:
                add(buf, kickdrum(0.7), t, g)
                for dd in (0, 2, 4, 6):   # وسادة واسعة بتآلف سابع
                    tp = tt(beat * 4); f = hz(sc[(deg + dd) % 7] + (12 if deg + dd >= 7 else 0))
                    add(buf, (np.sin(2 * np.pi * f * tp) + 0.2 * np.sin(2 * np.pi * f * 1.004 * tp)) * np.minimum(1, tp / 0.9) * np.minimum(1, (beat * 4 - tp) / 0.6) * 0.045, t, g)
            if k % 4 == 2: add(buf, clap(0.35), t, g)
            add(buf, hat(0.35), t + beat / 2, g)
            if s.get('melody', True):   # نقرات رقمية متلألئة (أرپيجيو جرسي سريع)
                for j in range(4):
                    if (k + j) % 3 == 0: continue
                    dd = [0, 4, 7, 9][j]; add(buf, bell(hz(sc[(deg + dd) % 7] + 24 + (12 if deg + dd >= 7 else 0)), 0.35), t + j * beat / 4, 0.09 * g)
    if st == 'drumparty':   # أغنية أطفال حماسية: طبول توم منخفضة (دُم) + تصفيق على 2 و4 + باص قافز + لحن «بوق» مشرق قصير
        def tom(f0, d=0.35, g2=1.0):
            tq = tt(d); f = f0 * (1 + 0.6 * np.exp(-tq * 30)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tq * 9) * 0.55 * g2
        mel = [4, 4, 5, 4, 2, None, 0, None, 4, 4, 5, 7, 5, None, 4, None]
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 3, 4, 0][(k // 4) % 4]
            add(buf, tom(110 if k % 2 == 0 else 82), t, g)
            if k % 4 == 3: add(buf, tom(146, 0.25, 0.7), t + beat / 2, g)
            if k % 2 == 1: add(buf, clap(0.7), t, g)
            add(buf, hat(0.5), t + beat / 2, g)
            add(buf, bass(hz(sc[deg] - 24), beat * 0.45), t, 0.55 * g); add(buf, bass(hz(sc[deg] - 12), beat * 0.3), t + beat / 2, 0.35 * g)
            if s.get('melody', True):
                m = mel[k % 16]
                if m is not None: add(buf, brass(hz(sc[m % 7] + 12 + (12 if m >= 7 else 0)), beat * 0.42), t, 0.32 * g)
    if st == 'kidspop':   # بوب أطفال راقص: كيك ناعم على كل نبضة + تصفيق 2/4 + باص أوكتاف قافز + لحن «بلوب» جرسي مرح + أرپيجيو لامع
        def blip(f, d):
            tq = tt(d); return (np.sin(2 * np.pi * f * tq) + 0.35 * np.sin(2 * np.pi * f * 3 * tq) * np.exp(-tq * 18)) * np.exp(-tq * 7) * 0.22
        mel = [0, 2, 4, 4, 5, 4, 2, None, 4, 5, 7, 7, 5, 4, 2, None, 0, 2, 4, 2, 0, None, 4, None, 5, 4, 2, 4, 0, None, None, None]
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 5, 3, 4][(k // 4) % 4]
            add(buf, kickdrum(0.55), t, g)
            if k % 2 == 1: add(buf, clap(0.6), t, g)
            add(buf, hat(0.45), t + beat / 2, g)
            add(buf, bass(hz(sc[deg] - 24), beat * 0.4), t, 0.5 * g); add(buf, bass(hz(sc[deg] - 12), beat * 0.35), t + beat / 2, 0.38 * g)
            for j in range(2): add(buf, bell(hz(sc[(deg + [2, 4][j]) % 7] + 24), 0.3), t + beat / 4 + j * beat / 2, 0.06 * g)
            if s.get('melody', True):
                m = mel[(k * 2) % 32]; m2 = mel[(k * 2 + 1) % 32]
                if m is not None: add(buf, blip(hz(sc[m % 7] + 12 + (12 if m >= 7 else 0)), beat * 0.45), t, g)
                if m2 is not None: add(buf, blip(hz(sc[m2 % 7] + 12 + (12 if m2 >= 7 else 0)), beat * 0.45), t + beat / 2, 0.8 * g)
    if st == 'tension':   # تشويق: أوتار نقر متقطعة منخفضة + نبض خافت
        k = 0; t = a
        while t < b:
            add(buf, pluck(hz(sc[[0, 0, 1, 0][k % 4]] - 24), 0.3), t, 0.4 * g)
            if k % 4 == 0: add(buf, kickdrum(0.25), t, g)
            t += beat / 2; k += 1
    if st == 'chase':   # مطاردة: طبل سريع + باص نابض + نحاسيات قصيرة
        k = 0; t = a
        while t < b:
            add(buf, kickdrum(0.55), t, g) if k % 2 == 0 else add(buf, snare(0.4), t, g)
            add(buf, bass(hz(sc[[0, 0, 3, 4][(k // 4) % 4]] - 24), beat / 2 * 0.9), t, 0.45 * g)
            add(buf, hat(0.8), t + beat / 4, g)
            if k % 4 == 0: add(buf, brass(hz(sc[[0, 0, 3, 4][(k // 4) % 4]]), beat * 0.4), t, 0.3 * g)
            t += beat / 2; k += 1
    if st == 'safari':   # سفاري مرح: كاليمبا (بيانو الإبهام) بنمط متقاطع + جيمبي (دُم/تَك) + شيكر 1/8 + باص دافئ متقافز
        def kal(f, d=0.7):
            tq = tt(d); return (np.sin(2 * np.pi * f * tq) + 0.35 * np.sin(2 * np.pi * f * 5.4 * tq) * np.exp(-tq * 30)) * np.exp(-tq * 5.5) * np.minimum(1, tq / 0.002) * 0.25
        def djembe(low=True):
            tq = tt(0.25); f0 = 95 if low else 260
            return (np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * np.exp(-tq * 40))) / SR) * np.exp(-tq * (14 if low else 30)) * 0.7 + hp(noise(0.25), 0.7) * np.exp(-tq * 60) * (0.1 if low else 0.35))
        mel = [0, 4, 2, 4, 7, 4, 2, 4, 5, 4, 2, 0, 2, 4, 2, None]
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 3, 4, 0][(k // 4) % 4]
            add(buf, djembe(True), t, 0.5 * g) if k % 2 == 0 else add(buf, djembe(False), t, 0.4 * g)
            if k % 4 == 3: add(buf, djembe(False), t + beat / 2, 0.3 * g)
            for h in range(2): add(buf, hp(noise(0.05), 0.85) * np.exp(-tt(0.05) * 70) * (0.25 if h else 0.15), t + h * beat / 2, g)
            add(buf, bass(hz(sc[deg] - 24), beat * 0.5), t, 0.42 * g)
            if k % 2 == 1: add(buf, bass(hz(sc[deg] - 12), beat * 0.3), t + beat / 2, 0.22 * g)
            for h in range(2):
                m = mel[(k * 2 + h) % 16]
                if m is not None and s.get('melody', True): add(buf, kal(hz(sc[(deg + m) % 7] + 12 + (12 if deg + m >= 7 else 0))), t + h * beat / 2, 0.9 * g)
    if st == 'tiptoe':   # تسلّل على رؤوس الأصابع: نقرات منخفضة متقطعة + كاليمبا خافتة بعيدة
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat
            add(buf, pluck(hz(sc[[0, 4, 2, 4][k % 4]] - 12), 0.25), t, 0.35 * g)
            if k % 2 == 1: add(buf, pluck(hz(sc[[1, 3][k // 2 % 2]] - 12), 0.18), t + beat * 0.5, 0.22 * g)
    if st == 'waddle':   # مشية البطريق: باص «أوم-با» نافخ + كاليمبا تتمايل + طبلة خشبية
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 4][(k // 2) % 2]
            if k % 2 == 0: add(buf, brass(hz(sc[deg] - 24), beat * 0.7), t, 0.5 * g)
            else:
                for dd in (2, 4): add(buf, pluck(hz(sc[(deg + dd) % 7]), 0.3), t, 0.25 * g)
            add(buf, bell(hz(sc[[0, 2, 4, 2][k % 4]] + 24), 0.5), t + beat / 2, 0.1 * g)
            tq = tt(0.08); add(buf, np.sin(2 * np.pi * 900 * tq) * np.exp(-tq * 80) * 0.3, t, g)
    if st == 'sparkle':   # لمعان قوس قزح: أرپيجيو كاليمبا عالٍ سريع فوق وسادة ناعمة
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 5, 3, 4][(k // 4) % 4]
            if k % 4 == 0:
                for dd in (0, 2, 4):
                    tp = tt(beat * 4); f = hz(sc[(deg + dd) % 7] + (12 if deg + dd >= 7 else 0))
                    add(buf, np.sin(2 * np.pi * f * tp) * np.minimum(1, tp / 0.4) * np.minimum(1, (beat * 4 - tp) / 0.4) * 0.07, t, g)
            for j in range(4): add(buf, bell(hz(sc[(deg + [0, 2, 4, 7][j]) % 7] + 24), 0.5), t + j * beat / 4, 0.11 * g)
    if st == 'icetruck':   # لحن عربة الآيس كريم (أصلي): جرس معدني «بيبي» من سمّاعة صغيرة + باص «أوم-با» خفيف؛ far=بعيد
        mel = [4, 4, 5, 4, 2, 0, 2, 4, 7, 7, 5, 4, 2, 4, 0, None]
        far = s.get('far', 0); n = int((b - a) / (beat / 2))
        for k in range(n):
            t = a + k * beat / 2; m = mel[k % 16]
            if m is not None:
                tq = tt(beat * 0.45); f = hz(sc[m % 7] + 24 + (12 if m >= 7 else 0)) * (1 + 0.006 * np.sin(2 * np.pi * 6 * tq))
                tone = (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * 0.3) * np.exp(-tq * 5) * np.minimum(1, tq / 0.004)
                tone = hp(lp(tone, 0.35), 0.9)   # سمّاعة صغيرة: بلا باص ولا لمعة زائدة
                add(buf, tone, t, (0.35 if not far else 0.16) * g); add(buf, bell(hz(sc[m % 7] + 36), 0.4), t, (0.06 if not far else 0.02) * g)
            if not far and k % 2 == 0:
                deg = [0, 4][(k // 4) % 2]
                add(buf, bass(hz(sc[deg] - 24), beat * 0.4), t, 0.3 * g) if (k // 2) % 2 == 0 else add(buf, pluck(hz(sc[(deg + 2) % 7] - 12), 0.2), t, 0.15 * g)
    if st == 'surfchase':   # مطاردة «سيرف»: غيتار نقر بتكرار سريع (tremolo) + باص راكض + طبل 2/4 + هاي هات؛ hot=ذروة اللوح
        hot = s.get('hot', 0); riff = [0, 0, 4, 0, 5, 4, 2, 0, 0, 0, 4, 0, 7, 5, 4, 2]
        n = int((b - a) / beat)
        for k in range(n):
            t = a + k * beat; deg = [0, 0, 3, 4][(k // 4) % 4]
            add(buf, kickdrum(0.7), t, g) if k % 2 == 0 else add(buf, snare(0.55), t, g)
            for h in range(4 if hot else 2): add(buf, hat(0.6), t + h * beat / (4 if hot else 2), 0.8 * g)
            for h in range(2): add(buf, bass(hz(sc[(deg + (4 if h else 0)) % 7] - 24), beat * 0.4), t + h * beat / 2, 0.42 * g)
            for h in range(4):
                m = riff[(k * 4 + h) % 16]; f = hz(sc[(deg + m) % 7] + (12 if hot else 0) + (12 if deg + m >= 7 else 0))
                add(buf, pluck(f, 0.16), t + h * beat / 4, (0.2 if h % 2 == 0 else 0.13) * g)
            if k % 8 == 0: add(buf, brass(hz(sc[deg] + (12 if hot else 0)), beat * 0.6), t, 0.3 * g)
    if st == 'bluesy':   # حزن مضحك: «بوق مكتوم» ينزل نغمة نغمة + وسادة منخفضة
        n = int((b - a) / beat); line = [4, 3, 2, 1, 0, None, None, None]
        for k in range(n):
            t = a + k * beat; m = line[(k // 2) % 8]
            if k % 2 == 0 and m is not None: add(buf, lp(brass(hz(sc[m % 7] - 1), beat * 1.8), 0.12), t, 0.5 * g)
            if k % 4 == 0:
                tp = tt(beat * 4); add(buf, np.sin(2 * np.pi * hz(sc[5] - 24) * tp) * np.minimum(1, tp / 0.3) * np.minimum(1, (beat * 4 - tp) / 0.4) * 0.12, t, g)
    if st == 'vibeswing':   # سوينغ دافئ للمقاسمة: فايبرافون مرتجف + باص ماشٍ + فرشاة طبل
        n = int((b - a) / beat); mel = [2, 4, 7, 4, 5, 4, 2, None, 0, 2, 4, 2, 1, 2, 0, None]
        def vib(f, d=0.9):
            tq = tt(d); return (np.sin(2 * np.pi * f * tq) + 0.2 * np.sin(2 * np.pi * f * 4 * tq)) * np.exp(-tq * 2.2) * (1 + 0.35 * np.sin(2 * np.pi * 5.5 * tq)) * np.minimum(1, tq / 0.003) * 0.22
        for k in range(n):
            t = a + k * beat; deg = [0, 5, 1, 4][(k // 4) % 4]
            add(buf, bass(hz(sc[(deg + [0, 2, 4, 5][k % 4]) % 7] - 24), beat * 0.9), t, 0.42 * g)
            if k % 2 == 1: add(buf, lp(noise(0.18), 0.5) * np.exp(-tt(0.18) * 18) * 0.5, t, g)
            add(buf, hp(noise(0.06), 0.8) * np.exp(-tt(0.06) * 50) * 0.18, t + beat * 2 / 3, g)
            for h, off in ((0, 0), (1, 2 / 3)):
                m = mel[(k * 2 + h) % 16]
                if m is not None: add(buf, vib(hz(sc[(deg + m) % 7] + 12 + (12 if deg + m >= 7 else 0))), t + off * beat, 0.9 * g)
    if st == 'comicstep':   # بداية كوميكس مشمسة: باسون مرح بنغمات قصيرة متقطعة (staccato) + نقرة خشب + باص «أوم-با»
        n = int((b - a) / beat); mel = [0, None, 4, None, 2, 4, 7, None, 5, None, 4, 2, 4, None, 0, None]
        def bsn(f, d=0.22):
            tq = tt(d); x = sum(np.sin(2 * np.pi * f * h * tq) / h ** 1.3 for h in (1, 2, 3, 4, 5)); return lp(x, 0.25) * np.minimum(1, tq / 0.01) * np.exp(-tq * 9) * 0.3
        for k in range(n):
            t = a + k * beat; deg = [0, 4][(k // 2) % 2]
            for h in range(2):
                m = mel[(k * 2 + h) % 16]
                if m is not None: add(buf, bsn(hz(sc[(deg + m) % 7] - 12 + (12 if deg + m >= 7 else 0))), t + h * beat / 2, 0.8 * g)
            add(buf, bass(hz(sc[deg] - 24), beat * 0.35), t, 0.35 * g) if k % 2 == 0 else add(buf, pluck(hz(sc[(deg + 4) % 7] - 12), 0.15), t, 0.2 * g)
            tq = tt(0.06); add(buf, np.sin(2 * np.pi * 1200 * tq) * np.exp(-tq * 90) * 0.25, t + beat / 2, g)
    if st == 'frostbells':   # برد وثلج: أجراس زلّاجة (شيكر معدني) + سيليستا مرتجفة (tremolo) + نقر أوتار منخفض يرتعش
        n = int((b - a) / beat); mel = [4, 2, 0, 2, 4, 4, 4, None, 2, 2, 2, None, 4, 7, 7, None]
        for k in range(n):
            t = a + k * beat; deg = [5, 3, 4, 0][(k // 4) % 4]
            for h in range(4):   # أجراس الزلّاجة
                tq = tt(0.09); jb = hp(noise(0.09), 0.95) * np.exp(-tq * 45) * (1 + np.sin(2 * np.pi * 5200 * tq)); add(buf, jb, t + h * beat / 4, (0.14 if h % 2 else 0.22) * g)
            m = mel[k % 16]
            if m is not None:
                tq = tt(beat * 0.9); f = hz(sc[(m) % 7] + 24 + (12 if m >= 7 else 0))
                cel = np.sin(2 * np.pi * f * tq) * np.exp(-tq * 3) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * tq)) * np.minimum(1, tq / 0.003) * 0.2
                add(buf, cel, t, g)
            for j in range(3): add(buf, pluck(hz(sc[deg] - 12 + (0.3 if j % 2 else 0)), 0.1), t + j * beat / 6, 0.12 * g)   # رعشة
    if st == 'calypso':   # حرّ الصيف: طبلة معدنية (steel pan) بلحن كاليبسو + بونغو + باص متقافز
        n = int((b - a) / beat); mel = [0, 2, 4, None, 4, 5, 4, 2, 0, None, 2, 4, 2, 0, None, None]
        def pan(f, d=0.6):
            tq = tt(d); return (np.sin(2 * np.pi * f * tq) + 0.5 * np.sin(2 * np.pi * f * 2.01 * tq) * np.exp(-tq * 6) + 0.25 * np.sin(2 * np.pi * f * 3.98 * tq) * np.exp(-tq * 10)) * np.exp(-tq * 4.5) * np.minimum(1, tq / 0.002) * 0.22
        def bongo(hi=True):
            tq = tt(0.15); f0 = 420 if hi else 300; return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.3 * np.exp(-tq * 50))) / SR) * np.exp(-tq * 28) * 0.5
        for k in range(n):
            t = a + k * beat; deg = [0, 4, 0, 4][(k // 4) % 4]
            add(buf, bass(hz(sc[deg] - 24), beat * 0.3), t, 0.45 * g); add(buf, bass(hz(sc[(deg + 4) % 7] - 24), beat * 0.25), t + beat * 0.75, 0.3 * g)
            add(buf, bongo(True), t + beat / 2, 0.35 * g); add(buf, bongo(False), t + beat * 0.75, 0.25 * g)
            for h in range(2):
                m = mel[(k * 2 + h) % 16]
                if m is not None: add(buf, pan(hz(sc[(deg + m) % 7] + 12 + (12 if deg + m >= 7 else 0))), t + h * beat / 2, 0.9 * g)
    if st == 'tugwar':   # شدّ وجذب: ضربتا نحاس متعاكستان (صعود/هبوط) تتسارعان + تيمباني
        t, k = a, 0
        while t < b:
            p = (t - a) / max(0.01, b - a); deg = 0 if k % 2 == 0 else 4
            add(buf, brass(hz(sc[deg] - 12), 0.18), t, 0.4 * g); tq = tt(0.3)
            add(buf, np.sin(2 * np.pi * (70 if k % 2 == 0 else 98) * tq) * np.exp(-tq * 9) * 0.6, t, g)
            t += beat * (1 - 0.55 * p); k += 1
    if st == 'samba':   # احتفال كرنفال: سوردو (طبل عميق) + تامبورين ١/١٦ + أغوغو (جرسان) + صفّارة + نحاسيات
        n = int((b - a) / beat); ago = [1, 0, 1, 1, 0, 1, 0, 1]
        for k in range(n):
            t = a + k * beat; deg = [0, 3, 4, 0][(k // 4) % 4]; tq = tt(0.5)
            add(buf, np.sin(2 * np.pi * (60 if k % 2 else 52) * tq) * np.exp(-tq * (5 if k % 2 else 9)) * 0.7, t, g)
            for h in range(4): add(buf, hp(noise(0.04), 0.8) * np.exp(-tt(0.04) * 80) * (0.25 if h == 3 else 0.12), t + h * beat / 4, g)
            for h in range(2):
                if ago[(k * 2 + h) % 8]: add(buf, bell(hz(sc[0] + (19 if (k + h) % 2 else 24)), 0.15), t + h * beat / 2, 0.12 * g)
            add(buf, bass(hz(sc[deg] - 24), beat * 0.4), t, 0.4 * g)
            if k % 4 == 3: add(buf, brass(hz(sc[deg] + 7), beat * 0.25), t + beat / 2, 0.3 * g)
            if k % 4 == 0:
                for dd in (0, 2, 4): add(buf, brass(hz(sc[(deg + dd) % 7]), beat * 0.4), t, 0.14 * g)
            if k % 8 == 6: tq2 = tt(0.12); add(buf, np.sin(2 * np.pi * 2800 * tq2 * (1 + 0.04 * np.sin(2 * np.pi * 30 * tq2))) * 0.15 * np.minimum(1, tq2 / 0.01), t, g)
    if st == 'toyband':   # فرقة ألعاب: بيانو ألعاب (نغمات معدنية قصيرة) + غلوكنشبيل + يوكوليلي ضرب + تصفيق صغير؛ soft=هادئ
        soft = s.get('soft', 0); n = int((b - a) / beat); mel = [0, 2, 4, 2, 4, 5, 4, None, 2, 4, 5, 7, 5, 4, 2, None]
        def toyp(f, d=0.35):
            tq = tt(d); return (np.sin(2 * np.pi * f * tq) + 0.6 * np.sin(2 * np.pi * f * 2.76 * tq) * np.exp(-tq * 18) + 0.3 * np.sin(2 * np.pi * f * 5.4 * tq) * np.exp(-tq * 40)) * np.exp(-tq * 7) * np.minimum(1, tq / 0.002) * 0.22
        for k in range(n):
            t = a + k * beat; deg = [0, 3, 4, 0][(k // 4) % 4]
            for h in range(2):
                m = mel[(k * 2 + h) % 16]
                if m is not None: add(buf, toyp(hz(sc[(deg + m) % 7] + 12 + (12 if deg + m >= 7 else 0))), t + h * beat / 2, (0.6 if soft else 0.9) * g)
            if not soft:
                for dd in (0, 2, 4): add(buf, pluck(hz(sc[(deg + dd) % 7] - 12 + (12 if deg + dd >= 7 else 0)), 0.18), t + dd * 0.008, 0.14 * g)
                if k % 2 == 1: add(buf, clap(0.5), t, 0.5 * g)
                if k % 4 == 0: add(buf, bell(hz(sc[deg] + 24), 0.8), t, 0.1 * g)
            add(buf, bass(hz(sc[deg] - 24), beat * 0.35), t, (0.2 if soft else 0.35) * g)
    if st == 'roll':   # قرع يتسارع ويعلو
        t = a
        while t < b:
            p = (t - a) / max(0.01, b - a)
            add(buf, snare(0.15 + 0.5 * p), t, g)
            t += 0.16 - 0.11 * p
        add(buf, bass(hz(sc[4] - 24), b - a), a, 0.25 * g)


BASE = '.'
def load_sample(path, off=0.0, dur=None):
    import subprocess, os
    p = path if os.path.isabs(path) else os.path.join(BASE, path)
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(off), '-i', p] + (['-t', str(dur)] if dur else []) + ['-ac', '1', '-ar', str(SR), '-f', 's16le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.int16).astype(np.float64) / 32768
    return x


def onset_slices(path, n_max=40, L=0.32):
    """يقطع تسجيل خطوات حقيقي إلى خطوات منفردة (عند كل ارتفاع مفاجئ في الطاقة)."""
    x = load_sample(path); hop = 441
    e = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    thr = np.percentile(e, 70); out = []; last = -99
    for i in range(1, len(e)):
        if e[i] > thr and e[i] > 1.8 * e[i - 1] + 1e-4 and (i - last) * hop / SR > 0.2:
            a = max(0, i * hop - int(0.02 * SR)); sl = x[a:a + int(L * SR)].copy()
            sl *= np.minimum(1, np.linspace(0, 6, len(sl)))[::-1].clip(0, 1) ** 0.5 if False else 1
            fo = int(0.08 * SR); sl[-fo:] *= np.linspace(1, 0, fo)
            out.append(sl / max(1e-6, np.abs(sl).max())); last = i
        if len(out) >= n_max: break
    return out


def sfx(buf, name, t0, d=1.0, extra=None, ev=None):
    if name == 'steps_real':   # ["steps_real", من, إلى, الدورة, الطور, "ملف", gain] — خطوة حقيقية عند كل ملامسة قدم
        a, b, per, ph, path = ev[1], ev[2], ev[3], ev[4], ev[5]; g = ev[6] if len(ev) > 6 else 0.6
        sl = onset_slices(path); k = 0
        import math
        t = a + ((ph - a) % per)
        while t < b:
            add(buf, sl[(k * 7) % len(sl)] * g * (0.85 + 0.15 * ((k * 37) % 5) / 4), t); k += 1; t += per
        return
    if name == 'sample':   # تسجيل حقيقي: ["sample", t0, "ملف", gain, from, dur, fade_out]
        path, g = ev[2], ev[3] if len(ev) > 3 else 1.0
        x = load_sample(path, ev[4] if len(ev) > 4 else 0, ev[5] if len(ev) > 5 else None)
        fo = int((ev[6] if len(ev) > 6 else 0.4) * SR)
        if fo and len(x) > fo: x[-fo:] *= np.linspace(1, 0, fo)
        x[:200] *= np.linspace(0, 1, 200)
        add(buf, x / max(1e-6, np.abs(x).max()) * g, t0); return
    if name == 'tap':
        t = tt(0.15); add(buf, np.sin(2 * np.pi * 140 * t) * np.exp(-t * 35) * 0.6 + hp(noise(0.15), 0.6) * np.exp(-t * 60) * 0.2, t0)
    elif name == 'kick':
        add(buf, kickdrum(1.3), t0); t = tt(0.12); add(buf, hp(noise(0.12), 0.5) * np.exp(-t * 40) * 0.5, t0)
    elif name in ('whoosh', 'whoosh_up'):
        dd = d if extra is None else extra; t = tt(dd); n = noise(dd)
        e = np.sin(np.pi * np.minimum(1, t / dd)) ** 2
        add(buf, lp(n, 0.25) * e * 0.9, t0)
        if name == 'whoosh_up':
            add(buf, np.sin(2 * np.pi * (300 * t + 900 * t * t / dd)) * e * 0.15, t0)
    elif name == 'boing':
        t = tt(0.7); f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4)
        add(buf, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 0.55, t0); add(buf, kickdrum(0.5), t0)
    elif name == 'reel':   # بكرة الصنارة: نقرات سريعة متتالية
        k = 0; t = 0
        while t < d:
            tc = tt(0.012); add(buf, hp(noise(0.012), 0.6) * np.exp(-tc * 400) * 0.35, t0 + t); t += 1 / 22; k += 1
    elif name == 'bounce':
        t = tt(0.18); add(buf, np.sin(2 * np.pi * 120 * t) * np.exp(-t * 28) * 0.45, t0)
    elif name == 'xylo':   # ["xylo", t, نصف_درجة_من_A4]: نغمة إكسيليفون واحدة (للعدّ التصاعدي)
        f = hz(d); tq = tt(0.6); add(buf, (np.sin(2 * np.pi * f * tq) + 0.4 * np.sin(2 * np.pi * f * 3.93 * tq) * np.exp(-tq * 25)) * np.exp(-tq * 6) * np.minimum(1, tq / 0.001) * 0.5, t0)
    elif name == 'ding':
        add(buf, bell(hz(15), 1.6), t0, 1.6); add(buf, bell(hz(22), 1.6), t0 + 0.08, 1.0)
    elif name == 'pop':
        t = tt(0.08); add(buf, np.sin(2 * np.pi * (900 - 6000 * t) * t) * np.exp(-t * 50) * 0.4, t0)
    elif name == 'swish':   # الكرة في الشبكة
        t = tt(0.6); add(buf, hp(noise(0.6), 0.85) * np.exp(-t * 6) * (1 - np.exp(-t * 80)) * 0.6, t0)
    elif name == 'crowd':   # هتاف جمهور حقيقي الطابع: أصوات بشرية بحروف علة + تصفيق + صدى ملعب
        add(buf, crowd(d), t0)
    elif name == 'crowd_noise':   # (القديم: ضوضاء — يشبه الوشوشة، لا تستخدمه للتشجيع)
        t = tt(d); n = lp(noise(d), 0.18) * 1.6
        sw = np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 1.2)
        mod = 0.75 + 0.25 * np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 0.7 * t)
        add(buf, n * sw * mod * 0.6, t0)
        for k in range(14):
            s = t0 + rng.uniform(0, d * 0.7); tv = tt(0.35); f = rng.uniform(380, 700)
            add(buf, np.sin(2 * np.pi * (f * tv + 150 * tv * tv)) * np.sin(np.pi * tv / 0.35) * 0.05, s)
    elif name == 'whistle':
        for k, (a, b) in enumerate(((0, 0.18), (0.26, 0.7))):
            t = tt(b - a); f = 2900 + 120 * np.sign(np.sin(2 * np.pi * 32 * t))
            add(buf, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.01) * 0.16, t0 + a)
    elif name == 'wah':   # «وا وا وااا» حزين
        for k, f in enumerate((hz(-10), hz(-11), hz(-12), hz(-13.5))):
            dd = 0.32 if k < 3 else 0.9; t = tt(dd)
            ff = f * (1 + (0.02 * np.sin(2 * np.pi * 6 * t) if k == 3 else 0))
            s = sum(np.sin(2 * np.pi * np.cumsum(ff * h) / SR) / h for h in range(1, 6))
            add(buf, lp(s * np.minimum(1, t / 0.05) * np.exp(-t * 1.2), 0.15) * 0.35, t0 + k * 0.34)
    elif name == 'rise':
        t = tt(d); f = 200 + 900 * (t / d) ** 2
        add(buf, np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d) * 0.12 + lp(noise(d), 0.1) * (t / d) * 0.4, t0)
    elif name == 'steps':
        step = extra or 0.16; t = 0
        while t < d:
            add(buf, sfx_step(), t0 + t); t += step


def crowd(d, voices=90, claps=520):
    from scipy.signal import lfilter, fftconvolve
    n = int(d * SR); out = np.zeros(n)
    VOW = {'a': (800, 1200, 2500), 'e': (400, 2000, 2600), 'o': (500, 850, 2400), 'ay': (700, 1700, 2500)}
    def reson(x, f, bw):
        r = np.exp(-np.pi * bw / SR); th = 2 * np.pi * f / SR
        return lfilter([1 - r], [1, -2 * r * np.cos(th), r * r], x)
    for v in range(voices):
        kind = rng.choice(['m', 'm', 'f', 'k'])
        f0 = {'m': rng.uniform(140, 230), 'f': rng.uniform(260, 380), 'k': rng.uniform(380, 520)}[kind]
        st = rng.uniform(0, d * 0.55) if v > voices * 0.3 else rng.uniform(0, 0.4)
        L = min(d - st, rng.uniform(0.9, 2.8)); m = int(L * SR)
        if m < SR * 0.3: continue
        t = np.arange(m) / SR
        # نبرة «ييييه!»: صعود سريع ثم ثبات ثم هبوط، مع اهتزاز طبيعي
        glide = 1 + 0.35 * np.minimum(1, t / 0.18) - 0.25 * np.maximum(0, (t - L * 0.6) / (L * 0.4))
        f = f0 * glide * (1 + 0.012 * np.sin(2 * np.pi * rng.uniform(4.5, 6.5) * t) + 0.004 * rng.standard_normal(m).cumsum() / np.sqrt(np.arange(1, m + 1)))
        ph = np.cumsum(f) / SR
        src = 2 * (ph % 1) - 1                          # موجة منشارية (صوت الحنجرة)
        src += 0.04 * rng.uniform(-1, 1, m)             # نَفَس خفيف
        vw = VOW[rng.choice(list(VOW))]
        y = sum(reson(src, F * (1.12 if kind != 'm' else 1), 90 + 40 * k) * g for k, (F, g) in enumerate(zip(vw, (1, 0.6, 0.25))))
        e = np.minimum(1, t / 0.08) * np.minimum(1, (L - t) / 0.35) * (0.8 + 0.2 * np.sin(2 * np.pi * rng.uniform(1, 3) * t))
        i = int(st * SR); out[i:i + m] += y[:n - i] * e[:n - i] * rng.uniform(0.4, 1.0)
    out /= max(1e-6, np.abs(out).max())
    # تصفيق: مئات التصفيقات القصيرة بترددات مختلفة
    ap = np.zeros(n); cl = int(0.03 * SR)
    for k in range(claps):
        st = int(rng.uniform(0.15, d - 0.1) * SR)
        if st + cl >= n: continue
        burst = reson(rng.uniform(-1, 1, cl), rng.uniform(900, 2200), 700) * np.exp(-np.arange(cl) / SR * rng.uniform(90, 160))   # تصفيق بنطاق اليد لا هسهسة
        ap[st:st + cl] += burst * rng.uniform(0.3, 1)
    ap /= max(1e-6, np.abs(ap).max())
    mix = out * 0.9 + ap * 0.22
    tail = rng.standard_normal(int(1.1 * SR)) * np.exp(-np.arange(int(1.1 * SR)) / SR * 4.5)   # صدى ملعب
    wet = fftconvolve(mix, tail)[:n]; wet /= max(1e-6, np.abs(wet).max())
    res = mix * 0.7 + wet * 0.35
    t = np.arange(n) / SR
    res *= np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 1.5)
    return res / max(1e-6, np.abs(res).max()) * 0.75


def sfx_step():
    t = tt(0.08)
    return lp(noise(0.08), 0.3) * np.exp(-t * 50) * 0.7


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec'); ap.add_argument('-o', default='soundtrack.wav')
    a = ap.parse_args()
    global BASE
    import os; BASE = os.path.dirname(os.path.abspath(a.spec))
    S = json.load(open(a.spec, encoding='utf-8'))
    D = float(S['duration']); buf = np.zeros(int((D + 2) * SR)); mus = np.zeros_like(buf)
    for s in S.get('sections', []):
        section(mus, s, S.get('bpm', 110), S.get('key', 'C'))
    # تدرّج دخول وخروج المقاطع الموسيقية بنعومة
    buf += mus * S.get('music_gain', 0.8)
    for e in S.get('events', []):
        if e[0] in ('sample', 'steps_real'): sfx(buf, e[0], e[1], ev=e)
        else: sfx(buf, e[0], e[1], e[2] if len(e) > 2 else 1.0, e[3] if len(e) > 3 else None)
    buf = buf[:int(D * SR)]
    fade = int(1.0 * SR); buf[-fade:] *= np.linspace(1, 0, fade)
    buf /= max(1e-6, np.abs(buf).max()) / 0.9
    w = wave.open(a.o, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((buf * 32767).astype(np.int16).tobytes()); w.close()
    print(f'  wrote {a.o} ({D:.1f}s)')


if __name__ == '__main__':
    main()
