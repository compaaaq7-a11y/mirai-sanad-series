"""شخصيات «القطة وهدايا الميلاد»: وجوه العائلة الثابتة (ads/characters/2d) وطفلا العائلة الضيفة المعتمدان.

سند: هوديه الفيروزي المعتمد. ميراي: فستان وردي بقميصها الأبيض، مع ضفيرتيها ومشبكيهما.
الضيفان k1 وk2 بألوانهما المعتمدة (extras/guest_kids.py).

    python3 build_chars.py            # يكتب chars/<id>/character.json + PNG، وchars/side/<who>/*.png
"""
import importlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
C2 = os.path.join(HERE, "..", "characters", "2d")
for p in (C2, os.path.join(C2, "views"), os.path.join(C2, "extras")):
    sys.path.insert(0, p)
import build_2d as B  # noqa: E402
import skeleton2d as SK  # noqa: E402
from market_extras import recolor_defs  # noqa: E402
from guest_kids import KIDS  # noqa: E402

B.arm = SK.arm
OUT = os.path.join(HERE, "chars")
os.makedirs(OUT, exist_ok=True)
shutil.copy(os.path.join(C2, "render_svgs.js"), os.path.join(OUT, "render_svgs.js"))

# ميراي بفستان وردي (يختلف عن الفستان البنفسجي للضيفة وعن المرجاني المعتاد)
PINK = {"grads": {"coral": ("#ff8fbf", "#ec5f9c")},
        "hexes": {"#f7968f": "#e0478c", "#c95a57": "#c2477a"}}
RECOLOR = {"sanad": None, "mirai": PINK, "k1": KIDS["k1"], "k2": KIDS["k2"]}


def recolor(text, e):
    if not e:
        return text
    for a, b in e["hexes"].items():
        text = text.replace(a, b)
    return recolor_defs(text, e["grads"])


# ------------------------------------------------------------------ الإيماءات الأمامية (لوحة 520×1060)
def gestures(sl, sr):
    g = B.gestures(sl, sr, (sl[0] - 22, 705), (sr[0] + 22, 705))
    cx = (sl[0] + sr[0]) / 2
    g.update({
        # تحمل صندوقاً أمام صدرها: اليدان على جانبي الصندوق
        "hold": (((sl[0] + 10, sl[1] + 120), (cx - 62, sl[1] + 150)), ((sr[0] - 10, sr[1] + 120), (cx + 62, sr[1] + 150))),
        # تضع الهدية تحت الشجرة: اليدان منخفضتان أمامها
        "place": (((sl[0] - 30, sl[1] + 100), (cx - 60, sl[1] + 178)), ((sr[0] + 30, sr[1] + 100), (cx + 60, sr[1] + 178))),
        # تُري شيئاً (كتاب/قبعة) أمام صدرها مرفوعاً قليلاً
        "show": (((sl[0] - 40, sl[1] + 90), (cx - 70, sl[1] + 70)), ((sr[0] + 40, sr[1] + 90), (cx + 70, sr[1] + 70))),
        # تقدّم الصندوق نحو اليسار / اليمين (الذراعان ممدودتان بطولهما الحقيقي)
        "give_L": (((sl[0] - 70, sl[1] + 60), (sl[0] - 125, sl[1] + 120)), ((sr[0] - 40, sr[1] + 110), (sr[0] - 95, sr[1] + 150))),
        "give_R": (((sl[0] + 40, sl[1] + 110), (sl[0] + 95, sl[1] + 150)), ((sr[0] + 70, sr[1] + 60), (sr[0] + 125, sr[1] + 120))),
        # ترفع القبعة بيدها اليمنى عالياً
        "wave": (g["standing"][0], ((sr[0] + 70, sr[1] - 30), (sr[0] + 45, sr[1] - 176))),
        "lift_L": (((sl[0] - 100, sl[1] + 10), (sl[0] - 130, sl[1] - 110)), g["standing"][1]),
        "lift": (g["standing"][0], ((sr[0] + 100, sr[1] + 10), (sr[0] + 130, sr[1] - 110))),
    })
    return g


DY_KNEEL = 130


def kneel_gestures(sl, sr):
    """جاثٍ خلف الطاولة المنخفضة: اليدان على سطحها (y≈870 بعد إزاحة الجسم)، أو ترفعان شيئاً أمام الصدر."""
    cx = (sl[0] + sr[0]) / 2
    return {
        "standing": (((sl[0] - 40, sl[1] + 110), (cx - 80, sl[1] + 176)), ((sr[0] + 40, sr[1] + 110), (cx + 80, sr[1] + 176))),
        "wrap_a": (((sl[0] - 40, sl[1] + 110), (cx - 100, sl[1] + 178)), ((sr[0] + 30, sr[1] + 100), (cx + 40, sr[1] + 160))),
        "wrap_b": (((sl[0] - 30, sl[1] + 100), (cx - 40, sl[1] + 160)), ((sr[0] + 40, sr[1] + 110), (cx + 100, sr[1] + 178))),
        "show": (((sl[0] - 40, sl[1] + 90), (cx - 70, sl[1] + 70)), ((sr[0] + 40, sr[1] + 90), (cx + 70, sr[1] + 70))),
        "happy": B.gestures(sl, sr, (0, 0), (0, 0))["happy"],
    }


def kneel(body_fn, trousers, sk):
    """الجزء العلوي من الوقوف (فوق الورك) منزاحاً للأسفل، وتحته حِجر مثنيّ (جلوس على الكعبين)."""
    def f(g):
        top = body_fn(g)
        return (f'<defs><clipPath id="up"><rect x="-200" y="-200" width="920" height="{800 + 200}"/></clipPath></defs>'
                f'<g transform="translate(0 {DY_KNEEL})">'
                f'<path d="M150 790 Q 140 880 168 900 Q 260 928 352 900 Q 380 880 370 790 Z" fill="{trousers}"/>'
                f'<g clip-path="url(#up)">{top}</g></g>')
    return f


SL_S, SR_S, SL_M, SR_M = (172, 520), (348, 520), (182, 520), (338, 520)


def variant(base, body=None, g=None, head_dy=0, name=None):
    c = dict(base)
    if body:
        c["body"] = body
    c["g"], c["head_dy"] = g, head_dy
    if name:
        c["name"] = name
    return c


def front_rigs():
    S, M = B.CHARS["sanad"], B.CHARS["mirai"]
    return {
        "sanad": (variant(S, g=gestures(SL_S, SR_S)), "sanad"),
        "mirai": (variant(M, g=gestures(SL_M, SR_M)), "mirai"),
        "sanad_kneel": (variant(S, kneel(B.sanad_body, "url(#jeans)", S["skin"]), kneel_gestures(SL_S, SR_S), DY_KNEEL), "sanad"),
        "mirai_kneel": (variant(M, kneel(B.mirai_body, "url(#coral)", M["skin"]), kneel_gestures(SL_M, SR_M), DY_KNEEL), "mirai"),
        "k1": (variant(S, g=gestures(SL_S, SR_S), name=KIDS["k1"]["name"]), "k1"),
        "k2": (variant(M, g=gestures(SL_M, SR_M), name=KIDS["k2"]["name"]), "k2"),
    }


def build_front():
    orig = B.svg
    B.HERE = OUT
    rigs = front_rigs()
    allc = {k: v[0] for k, v in rigs.items()}
    for cid, (c, look) in rigs.items():
        e = RECOLOR[look]
        B.svg = lambda w, h, body, e=e: recolor(orig(w, h, body), e)

        def tagged(arms, f=c["body"], cid=cid, gs=c["g"]):
            SK.CONTEXT["who"] = f"{cid}/" + next((k for k, v in gs.items() if v is arms), "?")
            return f(arms)
        B.CHARS.clear()
        B.CHARS[cid] = dict(allc[cid], body=tagged)
        B.build([cid])
    B.svg = orig


# ------------------------------------------------------------------ المشي الجانبي (حرّ / يحمل صندوقاً)
def build_side():
    jobs = []
    for who in ("sanad", "mirai"):
        mod = importlib.import_module(f"{who}_views")
        e = RECOLOR[who]
        d = os.path.join(OUT, "side", who)
        os.makedirs(d, exist_ok=True)
        for carry in (False, True):
            mod.HOLD.clear()
            if carry:            # اليدان أمام الصدر تحت الصندوق (ضمن طول الذراع 187)
                mod.HOLD.update({"near": (350, 680), "far": (334, 676)})
            for facing in "RL":
                SK.CONTEXT["who"] = f"{who}/جانبي{'-يحمل' if carry else ''}-{facing}"
                for i in range(8):
                    name = f"{'carry' if carry else 'walk'}_{facing}_{i}"
                    sp = os.path.join(d, name + ".svg")
                    open(sp, "w", encoding="utf-8").write(recolor(mod.svg(f'<g filter="url(#ol)">{mod.side_walk(i / 8, facing)}</g>'), e))
                    jobs.append({"svg": sp, "png": os.path.join(d, name + ".png"), "w": mod.W, "h": mod.H})
                name = f"{'carry' if carry else 'walk'}_{facing}_stand"
                sp = os.path.join(d, name + ".svg")
                open(sp, "w", encoding="utf-8").write(recolor(mod.svg(f'<g filter="url(#ol)">{mod.side_walk(None, facing)}</g>'), e))
                jobs.append({"svg": sp, "png": os.path.join(d, name + ".png"), "w": mod.W, "h": mod.H})
        mod.HOLD.clear()
    man = os.path.join(OUT, "side", "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", os.path.join(C2, "render_svgs.js"), man], check=True)
    for j in jobs:
        os.remove(j["svg"])


if __name__ == "__main__":
    SK.REPORT.clear()
    what = sys.argv[1:] or ["front", "side"]
    if "front" in what:
        build_front()
    if "side" in what:
        build_side()
    if not SK.report("(القطة وهدايا الميلاد — كل الوضعيات)"):
        sys.exit("✗ الهيكل فيه أخطاء")
