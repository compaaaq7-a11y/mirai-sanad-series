"""طفلا العائلة الضيفة (حلقة «القطة وهدايا الميلاد»): مبنيّان على هيكلَي سند وميراي المعتمدين (أطوال العظام نفسها)
بلون بشرة وشعر وملابس مختلفة بوضوح. لكل واحد: أمامي، جانبي يمين ويسار (8 إطارات مشي)، خلفي (8)، وتقرير الهيكل.

    python3 extras/guest_kids.py OUTDIR [k1 k2]
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "views"))
import build_2d as B  # noqa: E402
import skeleton2d as SK  # noqa: E402
from market_extras import recolor_defs  # noqa: E402

B.arm = SK.arm

KIDS = {
    # ولد: بشرة سمراء، شعر أسود، معطف شتوي أحمر، بنطال بنّي، حذاء بخط كحلي، ونجمة صدر بيضاء
    "k1": dict(name="الطفل الضيف", base="sanad",
               grads={"skinS": ("#c48d62", "#ad774e"), "skinSD": ("#b07a50", "#98653e"),
                      "hairF": ("#2a1d14", "#3a2a1e"), "hairT": ("#3a2a1e", "#1a120c"), "hairS": ("#33241a", "#1a120c"),
                      "teal": ("#e5584c", "#c23f37"), "tealD": ("#c23f37", "#9e2f29"),
                      "jeans": ("#8a6446", "#6e4e36"), "jeansD": ("#6e4e36", "#573c29")},
               hexes={"#1f7268": "#9e2f29", "#2c9a8c": "#d14b41", "#d9e8e5": "#f6d3cf", "#2a4260": "#573c29",
                      "#b07f52": "#5a4636", "#a8784e": "#5a4636", "#f08a3c": "#3b5682", "#c9733a": "#2c436a",
                      "#ffd25a": "#ffffff", "#5a3b24": "#120c08"}),
    # بنت: بشرة حنطية، شعر أسود بربطتين حمراوين، فستان بنفسجي منقّط، قميص أصفر فاتح، جوارب خضراء، حذاء بنّي
    "k2": dict(name="الطفلة الضيفة", base="mirai",
               grads={"skinM": ("#e3ad84", "#d29a6f"), "skinMD": ("#d29a6f", "#bf875c"),
                      "hairM": ("#2e2018", "#1c130d"),
                      "coral": ("#9d7ad6", "#7c58bb"), "white": ("#fff6cf", "#f1e3a6"), "whiteD": ("#e6d590", "#d6c37a")},
               hexes={"#5a3820": "#0f0a06", "#6e4628": "#4a3a30", "#e8d83a": "#e04848", "#fff8b0": "#ffc9c9",
                      "#d64545": "#7a4a2a", "#f7968f": "#b89ae0", "#c95a57": "#6a4aa6",
                      "#9a2a3a": "#9a2a3a", "#a93838": "#5e381e", "#e9c46a": "#5fb37a", "#c9a449": "#43925d"}),
}


def build(kid, out):
    e = KIDS[kid]
    import importlib
    mod = importlib.import_module(f"{e['base']}_views")
    orig_svg = mod.svg

    def svg(body):
        for a, b in e["hexes"].items():
            body = body.replace(a, b)
        return recolor_defs(orig_svg(body), e["grads"])

    mod.svg = svg
    SK.REPORT.clear()
    try:
        SK.CONTEXT["who"] = e["name"]
        ok = mod.main(out)
        if os.path.exists(os.path.join(out, "front_new.png")):     # سند يرسم الأمامي باسم front_new
            os.replace(os.path.join(out, "front_new.png"), os.path.join(out, "front.png"))
    finally:
        mod.svg = orig_svg
    return ok


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    ids = sys.argv[2:] or list(KIDS)
    ok = True
    for kid in ids:
        d = os.path.join(out, kid)
        print("==", kid, KIDS[kid]["name"])
        ok = bool(build(kid, d)) and ok
        mv = sys.modules[f"{KIDS[kid]['base']}_views"]
        subprocess.run([sys.executable, os.path.join(ROOT, "views", "make_preview.py"), d, kid, str(mv.W), str(mv.H),
                        str(mv.GROUND_ANKLE), str(getattr(mv, "STEP", 58)), os.path.join(HERE, "preview")], check=True)
    return ok


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    sys.exit(0 if main() else 1)
