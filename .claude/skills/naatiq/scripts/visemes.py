"""تحويل الكلمات إلى أشكال الفم (Rhubarb A–H + X) للعربية والإنجليزية.

A مغلق مضغوط (ب م) | B فتحة خفيفة بالأسنان (أغلب الحروف، الكسرة، الياء) | C مفتوح (الفتحة)
D مفتوح واسع (الألف الممدودة) | E استدارة خفيفة | F شفتان مضمومتان (الضمة، الواو) | G أسنان على الشفة (ف)
H اللسان للأعلى (ل) | X راحة/صمت
"""
import re

VISEMES = "ABCDEFGHX"

# ---------------------------------------------------------------- العربية
AR_FATHA, AR_DAMMA, AR_KASRA, AR_SUKUN, AR_SHADDA = "َ", "ُ", "ِ", "ْ", "ّ"
AR_TANWIN = {"ً": "C", "ٌ": "F", "ٍ": "B"}          # ً ٌ ٍ
AR_SHORT = {AR_FATHA: "C", AR_DAMMA: "F", AR_KASRA: "B"}
AR_CONS = {}
for ch in "بمپ":
    AR_CONS[ch] = "A"
for ch in "فڤ":
    AR_CONS[ch] = "G"
AR_CONS["ل"] = "H"
for ch in "تثدذرزسشصضطظجكقنهحخعغءئؤةگچژ":
    AR_CONS[ch] = "B"
AR_LONG = {"ا": "D", "آ": "D", "ى": "D", "أ": "C", "إ": "B", "و": "F", "ي": "B"}
AR_MARKS = set("ًٌٍَُِّْٰٕٓٔ")
AR_LETTERS = set(AR_CONS) | set(AR_LONG)


def is_arabic(word):
    return any("؀" <= c <= "ۿ" for c in word)


def arabic_phones(word):
    """قائمة (شكل الفم، وزن المدة). الحروف بلا تشكيل تأخذ فتحة ضمنية بعدها ما لم يتبعها حرف مدّ أو تكن آخر الكلمة."""
    w = re.sub(r"[^؀-ۿ]", "", word).replace("ـ", "")
    out = []
    i = 0
    letters = [c for c in w]
    n = len(letters)
    while i < n:
        c = letters[i]
        if c in AR_MARKS:
            i += 1
            continue
        marks = []
        j = i + 1
        while j < n and letters[j] in AR_MARKS:
            marks.append(letters[j])
            j += 1
        nxt = letters[j] if j < n else ""
        is_last = j >= n
        if c in ("ا", "آ", "ى") and out:
            out.append(("D", 2.2))                       # مدّ بالألف
        elif c in ("و", "ي") and out and not marks and out[-1][0] in ("C", "F", "B") and not is_last and nxt not in AR_LETTERS:
            out.append((AR_LONG[c], 2.0))                # مدّ بالواو أو الياء
        elif c in ("و", "ي") and out and not marks and is_last:
            out.append((AR_LONG[c], 2.0))
        elif c in AR_CONS or c in AR_LONG:
            v = AR_CONS.get(c, "B" if c in "يإئ" else "F" if c in "وؤ" else "C")
            if c in ("أ", "إ", "آ"):
                v = {"أ": "C", "إ": "B", "آ": "D"}[c]
            reps = 2 if AR_SHADDA in marks else 1
            for _ in range(reps):
                out.append((v, 1.0))
            vowel = None
            for m in marks:
                if m in AR_SHORT:
                    vowel = (AR_SHORT[m], 1.2)
                elif m in AR_TANWIN:
                    vowel = (AR_TANWIN[m], 1.2)
                    out.append(vowel)
                    out.append(("B", 0.8))               # نون التنوين
                    vowel = None
            if vowel:
                out.append(vowel)
            elif AR_SUKUN not in marks and not marks and not is_last and nxt not in ("ا", "آ", "ى", "و", "ي") and c not in "اآى":
                out.append(("C", 1.0))                   # حركة ضمنية لنص بلا تشكيل
        i = j
    return out or [("C", 1.0)]


# ---------------------------------------------------------------- الإنجليزية (ARPAbet)
ARPA = {}
for p in "P B M".split():
    ARPA[p] = "A"
for p in "CH D DH G HH JH K N NG S SH T TH Y Z ZH IY IH R".split():
    ARPA[p] = "B"
for p in "EH AE AH EY AY".split():
    ARPA[p] = "C"
for p in "AA AW".split():
    ARPA[p] = "D"
for p in "AO ER OY".split():
    ARPA[p] = "E"
for p in "UW UH OW W".split():
    ARPA[p] = "F"
for p in "F V".split():
    ARPA[p] = "G"
ARPA["L"] = "H"
ARPA_VOWELS = {"IY", "IH", "EH", "AE", "AH", "EY", "AY", "AA", "AW", "AO", "ER", "OY", "UW", "UH", "OW"}

_G2P = None


def english_phones(word):
    global _G2P
    w = re.sub(r"[^A-Za-z']", "", word)
    if not w:
        return [("C", 1.0)]
    try:
        if _G2P is None:
            from g2p_en import G2p
            _G2P = G2p()
        phones = [re.sub(r"\d", "", p) for p in _G2P(w) if p.strip()]
    except Exception:
        phones = []
        for ch in w.upper():                             # بديل تقريبي بلا مكتبة
            phones.append({"A": "AE", "E": "EH", "I": "IH", "O": "OW", "U": "UH"}.get(ch, ch if ch in ARPA else "D"))
    return [(ARPA.get(p, "B"), 1.6 if p in ARPA_VOWELS else 1.0) for p in phones] or [("C", 1.0)]


def word_phones(word):
    return arabic_phones(word) if is_arabic(word) else english_phones(word)


def spread(word, start, end, fps, min_frames=2):
    """يوزّع مدة الكلمة على أشكال فمها بحسب الأوزان، ويدمج المتجاور المتطابق، ويضمن حدّاً أدنى من الإطارات."""
    phones = word_phones(word)
    f0, f1 = round(start * fps), max(round(end * fps), round(start * fps) + 1)
    total = sum(w for _, w in phones)
    runs, t = [], f0
    for k, (v, w) in enumerate(phones):
        n = max(1, round((f1 - f0) * w / total)) if k < len(phones) - 1 else max(1, f1 - t)
        if runs and runs[-1][0] == v:
            runs[-1][2] += n
        else:
            runs.append([v, t, n])
        t += n
    merged = []
    for v, s, n in runs:                                 # أشكال أقصر من الحد الأدنى تذوب في جارتها
        if merged and n < min_frames:
            merged[-1][2] += n
        else:
            merged.append([v, s, n])
    return [(v, s, s + n - 1) for v, s, n in merged]
