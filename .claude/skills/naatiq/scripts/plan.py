"""من توقيت الكلمات إلى خط زمني (timeline.json): الفم لكل إطار، والعينان والرأس والجسم لكل كلمة، والرمش، والكاميرا.

الاختيار بالقواعد افتراضياً (مجاني، ثابت بالبذرة). ومع --llm claude يطلب من Claude (أداة claude المحلية) وسوماً لكل كلمة
من القيم الموجودة فعلاً في الشخصية فقط، كما يفعل synctoon بثماني طلبات، لكن في طلب واحد.
"""
import json
import random
import re
import subprocess

from rig import Rig
from visemes import spread

AR_HAPPY = "فرح سعيد حلو جميل رائع ممتاز شكرا شكراً هيا يلا نلعب نضحك حب أحب أحبك برافو أحسنت".split()
AR_SAD = "حزين آخ اخ وجع يوجع توجع ألم بكى يبكي أسف آسف خايف خوف حار احترق مكسور".split()
AR_WORRY = "انتبه احذر لا خطر حذاري حذار ابتعد ابعد".split()
EN_HAPPY = "happy great love yay fun nice good wow thanks".split()
EN_SAD = "sad hurt ouch sorry cry bad".split()
TALK_GESTURES = ["explain", "answer", "idea", "pointing", "talking", "hello", "happy"]
SILENT_GESTURES = ["standing", "stand", "idle"]


def pick(options, available, rnd=None):
    opts = [o for o in options if o in available]
    if not opts:
        return None
    return rnd.choice(opts) if rnd else opts[0]


PAUSE = 0.35   # ثوانٍ: وقفة نَفَس بين كلمتين تبدأ عندها جملة جديدة وإيماءة جديدة (فكرة من pytoon)


def rule_tags(words, rigs, seed, pause=PAUSE):
    """الجملة تنتهي عند موضع نَفَس: علامة ترقيم، أو صمت بين كلمتين، أو "br" (نهاية سطر في الكلمات أو مقطع whisper).
    كلمات الأغاني من whisper متلاصقة وبلا ترقيم غالباً، فتكون "br" هي ما يغيّر الإيماءة في بداية الجملة لا وسطها."""
    rnd = random.Random(seed)
    tags = []
    sentence = 0
    for i, w in enumerate(words):
        t = w["word"]
        bare = re.sub(r"[^\w]", "", t)
        prev = words[i - 1] if i else None
        if prev and (prev.get("br") or re.search(r"[.!?؟،,…]$", prev["word"]) or w["start"] - prev["end"] >= pause):
            sentence += 1
        emo = "happy"
        if bare in AR_SAD or bare.lower() in EN_SAD:
            emo = "sad"
        elif bare in AR_WORRY:
            emo = "worried"
        elif bare in AR_HAPPY or bare.lower() in EN_HAPPY or t.endswith("!"):
            emo = "happy"
        if t.endswith(("?", "؟")):
            emo = "confused"
        tags.append({"emotion": emo, "sentence": sentence})
    gest_by_sentence = {}
    for g in tags:
        s = g["sentence"]
        if s not in gest_by_sentence:
            gest_by_sentence[s] = rnd.random()
        g["g"] = gest_by_sentence[s]
    return tags


def llm_tags(words, rig, model="sonnet"):
    allowed = {"emotion": rig.tag_values("eyes", "emotion"), "gesture": rig.tag_values("body", "gesture"),
               "head": rig.tag_values("head", "angle")}
    prompt = (
        "أنت مخرج رسوم متحركة ثنائية الأبعاد. لكل كلمة في القائمة اختر emotion وgesture وhead من القيم المسموحة فقط، "
        "بما يناسب معنى الجملة، وغيّر الإيماءة مع كل جملة لا مع كل كلمة. أعد JSON فقط: مصفوفة بطول الكلمات، كل عنصر "
        '{"emotion":..,"gesture":..,"head":..}.\n'
        f"القيم المسموحة: {json.dumps(allowed, ensure_ascii=False)}\n"
        f"الكلمات: {json.dumps([w['word'] for w in words], ensure_ascii=False)}"
    )
    r = subprocess.run(["claude", "-p", "--output-format", "json", "--model", model, prompt], capture_output=True, text=True, timeout=600)
    txt = json.loads(r.stdout)["result"]
    arr = json.loads(txt[txt.index("["): txt.rindex("]") + 1])
    if len(arr) != len(words):
        raise ValueError("طول الرد لا يطابق الكلمات")
    out = []
    for a in arr:
        out.append({k: (a.get(k) if a.get(k) in allowed[k] else None) for k in allowed})
    return out


def emotion_for(rig, emo):
    have = rig.tag_values("eyes", "emotion")
    for e in (emo, {"confused": "confuse", "worried": "worried", "sad": "sad"}.get(emo), "happy", "content"):
        if e in have:
            return e
    return have[0] if have else None


def mouth_emotion(rig, emo):
    for k, v in rig.data.get("emotion_sets", {}).items():
        if emo in v:
            return k
    return rig.data.get("defaults", {}).get("mouth_emotion", "happy")


def compress(states, keys):
    runs, prev, start = [], None, 0
    for f, st in enumerate(states + [None]):
        if st != prev:
            if prev is not None:
                changed = {k: v for k, v in prev.items() if not runs or runs[-1]["_full"].get(k) != v}
                runs.append({"from": start, "to": f - 1, "layers": changed, "_full": prev})
            prev, start = st, f
    for r in runs:
        r.pop("_full")
    return runs


def build(words, cast, fps, frames, seed=7, background=None, use_llm=False, size=(1920, 1080), audio=None, backgrounds=None):
    """cast: قائمة {"character": مسار, "speaks": "all"|[فهارس الكلمات], "stage": {...}}"""
    rnd = random.Random(seed)
    tracks = []
    base_tags = rule_tags(words, None, seed)
    for ci, c in enumerate(cast):
        rig = Rig(c["character"])
        speaks = set(range(len(words))) if c.get("speaks", "all") == "all" else set(c["speaks"])
        tags = None
        if use_llm:
            try:
                tags = llm_tags(words, rig)
            except Exception as e:                       # بلا رد صالح: نعود للقواعد
                print("تنبيه: فشل طلب Claude، استعملت القواعد:", e)
        d = rig.data.get("defaults", {})
        gestures = rig.tag_values("body", "gesture")
        talk = [g for g in TALK_GESTURES if g in gestures] or gestures
        idle = pick(SILENT_GESTURES, gestures) or d.get("body", "").split("/")[0] or gestures[0]
        heads = rig.tag_values("head", "angle")
        gest_of, prev_g = {}, None                      # إيماءة لكل جملة، ولا تتكرر إيماءة جملتين متتاليتين
        for bt in base_tags:
            s = bt["sentence"]
            if s not in gest_of:
                k = int(bt["g"] * len(talk)) % len(talk)
                if len(talk) > 1 and talk[k] == prev_g:
                    k = (k + 1) % len(talk)
                gest_of[s] = prev_g = talk[k]
        last_vis, var = None, {}
        st = [{"body": rig.find("body", gesture=idle), "head": d.get("head", heads[0] if heads else None),
               "eyes": rig.find("eyes", emotion=emotion_for(rig, d.get("emotion", "happy")), gaze="M"), "mouth": "X",
               "mouth_emotion": d.get("mouth_emotion", "happy")} for _ in range(frames)]
        for i, w in enumerate(words):
            f0, f1 = round(w["start"] * fps), min(frames - 1, round(w["end"] * fps))
            nxt = round(words[i + 1]["start"] * fps) if i + 1 < len(words) else frames
            hold = min(nxt, f1 + int(0.6 * fps))         # تبقى تعابير الكلمة قليلاً بعدها
            bt = base_tags[i]
            emo = emotion_for(rig, (tags[i]["emotion"] if tags and tags[i]["emotion"] else bt["emotion"]))
            if i in speaks:
                g = tags[i]["gesture"] if tags and tags[i]["gesture"] else gest_of[bt["sentence"]]
                hd = tags[i]["head"] if tags and tags[i]["head"] else ("M" if bt["sentence"] % 3 else (heads[bt["sentence"] % len(heads)] if heads else "M"))
            else:
                g, hd = idle, ("L" if ci == 0 else "R") if len(cast) > 1 and "L" in heads else "M"   # المستمع ينظر إلى المتكلّم
            body = rig.find("body", gesture=g)
            eyes = rig.find("eyes", emotion=emo, gaze=hd if hd in ("L", "M", "R") else "M")
            for f in range(f0, max(f0 + 1, hold)):
                if f < frames:
                    st[f].update(body=body, head=hd, eyes=eyes, mouth_emotion=mouth_emotion(rig, emo))
            if i in speaks:
                for v, a, b in spread(w["word"], w["start"], w["end"], fps):
                    mv = v
                    if rig.mouth_variants(v) > 1:        # الشكل نفسه مرتين متتاليتين ← البديل الآخر (فكرة من pytoon)
                        if v == last_vis:
                            var[v] = var.get(v, 0) + 1
                        mv = f"{v}:{var.get(v, 0) % rig.mouth_variants(v)}"
                    last_vis = v
                    for f in range(a, min(b + 1, frames)):
                        st[f]["mouth"] = mv
        overrides = []
        bl = rig.data.get("blink", {"every_frames": 80, "jitter": 20})
        f = int(bl["every_frames"] * (0.5 + rnd.random()))
        while f < frames - 3:
            eyes_now = st[f]["eyes"]
            info = rig.asset("eyes", eyes_now).get("tags", {})
            seq = [rig.find("eyes", emotion=info.get("emotion"), blink=k) for k in (1, 2, 3)]
            if all("blink" in rig.asset("eyes", s).get("tags", {}) for s in seq):
                overrides.append({"from": f, "to": f + 2, "seq": {"eyes": seq}, "kind": "blink"})
            f += bl["every_frames"] + rnd.randint(-bl.get("jitter", 0), bl.get("jitter", 0))
        tracks.append({"character": c["character"], "stage": c.get("stage", {}), "runs": compress(st, None), "overrides": overrides})
    scene = {"runs": [{"from": 0, "to": frames - 1, "layers": {"background": background}}]} if background else {}
    tl = {"schema": "naatiq-timeline/1", "fps": fps, "frames": frames, "size": list(size), "seed": seed,
          "audio": audio, "backgrounds": backgrounds, "scene": scene, "tracks": tracks}
    return tl
