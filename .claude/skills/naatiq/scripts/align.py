"""توقيت كل كلمة من الصوت محلياً ومجاناً (faster-whisper)، مع مطابقة نص معروف (كلمات أغنية أو سيناريو) إن وُجد."""
import difflib
import json
import re

AR_DIAC = re.compile("[ً-ْٰـ]")


def norm(w):
    w = AR_DIAC.sub("", w.lower())
    w = re.sub("[أإآٱ]", "ا", w).replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"[^\w]", "", w)


def transcribe(audio, language=None, model="medium"):
    from faster_whisper import WhisperModel
    import subprocess

    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0          # فكّ الصوت بـ ffmpeg لا بمكتبة av
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(pcm,language=language, word_timestamps=True, vad_filter=False, beam_size=5)
    words = []
    for s in segs:
        for w in s.words or []:
            t = w.word.strip()
            if t:
                words.append({"word": t, "start": round(w.start, 3), "end": round(w.end, 3)})
        if words:
            words[-1]["br"] = True                       # نهاية مقطع whisper = موضع نَفَس
    return words, info.language, info.duration


def fit_script(script_words, heard):
    """يعطي كلمات النص المكتوب توقيت الكلمات المسموعة المطابقة، ويستكمل غير المطابق بالتوزيع بين جيرانه."""
    a = [norm(w) for w in script_words]
    b = [norm(h["word"]) for h in heard]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(script_words)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (heard[j1 + k]["start"], heard[j1 + k]["end"])
        elif tag == "replace" and j2 > j1:
            s, e = heard[j1]["start"], heard[j2 - 1]["end"]
            n = i2 - i1
            for k in range(n):
                times[i1 + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
    i = 0
    while i < len(times):                                # فجوات بلا مطابقة
        if times[i] is None:
            j = i
            while j < len(times) and times[j] is None:
                j += 1
            s = times[i - 1][1] if i > 0 else (heard[0]["start"] if heard else 0.0)
            e = times[j][0] if j < len(times) else (heard[-1]["end"] if heard else s + 0.4 * (j - i))
            e = max(e, s + 0.2 * (j - i))
            for k in range(i, j):
                times[k] = (s + (e - s) * (k - i) / (j - i), s + (e - s) * (k - i + 1) / (j - i))
            i = j
        else:
            i += 1
    return [{"word": w, "start": round(t[0], 3), "end": round(t[1], 3)} for w, t in zip(script_words, times)]


def even_split(script_words, duration, lead=0.3):
    """بلا تعرّف على الكلام: توزيع زمني بحسب طول الكلمة (للتجربة السريعة فقط)."""
    weights = [max(2, len(norm(w))) for w in script_words]
    span = max(0.5, duration - 2 * lead)
    t, out = lead, []
    for w, k in zip(script_words, weights):
        d = span * k / sum(weights)
        out.append({"word": w, "start": round(t, 3), "end": round(t + d * 0.9, 3)})
        t += d
    return out


def line_ends(script_text):
    """فهارس آخر كلمة في كل سطر من النص (نهاية السطر في كلمات الأغنية = موضع نَفَس)."""
    out, n = set(), 0
    for line in script_text.splitlines():
        k = len(line.split())
        if k:
            n += k
            out.add(n - 1)
    return out


def mark_breaths(words, ends):
    for i in ends:
        if i < len(words):
            words[i]["br"] = True
    return words


def align(audio, script_text=None, language=None, model="medium", duration=None, no_asr=False):
    script_words = script_text.split() if script_text else None
    ends = line_ends(script_text) if script_text else set()
    if no_asr:
        return {"source": "even", "words": mark_breaths(even_split(script_words, duration), ends)}
    heard, lang, dur = transcribe(audio, language, model)
    if script_words:
        words = mark_breaths(fit_script(script_words, heard), ends)
        return {"source": f"whisper-{model}+script", "language": lang, "duration": dur, "words": words, "heard": heard}
    return {"source": f"whisper-{model}", "language": lang, "duration": dur, "words": heard}


def save(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
