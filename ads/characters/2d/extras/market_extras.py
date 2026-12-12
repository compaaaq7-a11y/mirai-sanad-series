"""باعة السوق ومارّته: ستة وجوه جديدة مبنية على هيكلَي بابا وماما (أطوال العظام نفسها)
بألوان بشرة وملابس مختلفة وإكسسوارات رأس (شماغ وعقال، طاقية، لحية، نظارة، شعر أشيب).
لكل واحد: أمامي، جانبي يمين ويسار (8 إطارات مشي)، خلفي (8)، وتقرير الهيكل.

    python3 extras/market_extras.py OUTDIR [id ...]
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "views"))
import build_2d as B  # noqa: E402
import skeleton2d as SK  # noqa: E402

B.arm = SK.arm

SHEM = ('<pattern id="shem" width="40" height="40" patternUnits="userSpaceOnUse">'
        '<rect width="40" height="40" fill="#f6f1e7"/>'
        '<path d="M0 20 H40 M20 0 V40" stroke="#c23b2e" stroke-width="5"/>'
        '<path d="M0 0 L40 40" stroke="#c23b2e" stroke-width="2" opacity=".5"/></pattern>')

# ------------------------------------------------------------------ إكسسوارات (إحداثيات رأس بابا / ماما)
AGAL = '<g fill="none" stroke="#161616" stroke-width="15"><path d="M{a}"/><path d="M{b}"/></g>'
ACC = {
    "kuffiyeh": {
        "front": ('<path d="M138 330 Q 116 100 300 72 Q 494 100 464 330 L 470 560 Q 420 600 380 560 L 400 330 '
                  'Q 396 220 300 214 Q 204 220 200 330 L 220 560 Q 180 600 130 560 Z" fill="url(#shem)"/>'
                  + AGAL.format(a="150 196 Q 300 140 452 196", b="152 222 Q 300 168 450 222")),
        "side": ('<path d="M440 236 Q 444 146 320 116 Q 200 106 156 200 Q 128 300 148 420 L 160 610 Q 230 640 300 610 '
                 'L 296 470 Q 300 360 326 282 Q 372 236 440 236 Z" fill="url(#shem)"/>'
                 + AGAL.format(a="162 196 Q 300 138 438 212", b="160 222 Q 300 166 438 236")),
        "back": ('<path d="M140 320 Q 130 150 300 130 Q 470 150 460 320 L 476 600 Q 300 650 124 600 Z" fill="url(#shem)"/>'
                 + AGAL.format(a="146 236 Q 300 196 454 236", b="146 262 Q 300 222 454 262")),
    },
    "beard": {
        "front": ('<path d="M184 352 Q 186 468 300 490 Q 414 468 416 352 Q 402 410 362 426 Q 330 448 300 448 '
                  'Q 270 448 238 426 Q 198 410 184 352 Z" fill="url(#hairD)" stroke-width="5"/>'),
        "side_before": '<path d="M398 398',
        "side": ('<path d="M226 372 Q 226 466 302 494 Q 384 500 424 470 Q 446 450 448 418 Q 424 438 402 432 '
                 'Q 372 422 332 420 Q 292 404 272 360 Z" fill="url(#hairD)" stroke-width="5"/>'),
    },
    "cap": {
        "front": ('<path d="M158 254 Q 146 84 300 76 Q 460 84 456 254 Q 300 230 158 254 Z" fill="url(#cap)"/>'
                  '<path d="M304 78 V234" fill="none" stroke="#8e1f1f" stroke-width="5"/>'
                  '<path d="M172 250 Q 304 220 440 250 Q 452 268 426 272 Q 304 250 186 272 Q 160 268 172 250 Z" fill="#a82626"/>'),
        "side": ('<path d="M166 250 Q 156 116 310 106 Q 432 112 446 238 Q 300 226 166 250 Z" fill="url(#cap)"/>'
                 '<path d="M430 232 Q 486 228 516 244 Q 498 262 436 256 Z" fill="#a82626"/>'),
        "back": ('<path d="M158 262 Q 152 136 300 126 Q 448 136 442 262 Q 300 242 158 262 Z" fill="url(#cap)"/>'
                 '<path d="M262 252 Q 300 226 338 252" fill="none" stroke="#8e1f1f" stroke-width="7"/>'),
    },
    "glasses_baba": {
        "front": ('<g fill="none" stroke="#2b2b2b" stroke-width="7"><circle cx="250" cy="312" r="40"/>'
                  '<circle cx="350" cy="312" r="40"/><path d="M290 306 Q 300 298 310 306 M210 304 L170 294 M390 304 L430 294"/></g>'),
        "side": ('<g fill="none" stroke="#2b2b2b" stroke-width="7"><path d="M414 280 Q 426 312 414 346"/>'
                 '<path d="M412 292 L 282 316"/></g>'),
    },
    "glasses_mama": {
        "front": ('<g fill="none" stroke="#2b2b2b" stroke-width="7"><circle cx="252" cy="345" r="43"/>'
                  '<circle cx="348" cy="345" r="43"/><path d="M294 338 Q 300 330 306 338 M209 336 L178 328 M391 336 L422 328"/></g>'),
        "side": ('<g fill="none" stroke="#2b2b2b" stroke-width="7"><path d="M416 300 Q 428 334 416 370"/>'
                 '<path d="M414 314 L 318 330"/></g>'),
    },
}

# ------------------------------------------------------------------ الستة
SKIN_DARK = {"skinS": ("#c48d62", "#ad774e"), "skinSD": ("#b07a50", "#98653e")}
SKIN_LIGHT = {"skinS": ("#f6d2b4", "#ecbd98"), "skinSD": ("#e6bb98", "#d6a57f")}
EXTRAS = {
    "m1": dict(name="بائع الفاكهة", base="baba", acc=["kuffiyeh", "beard"],
               grads={**SKIN_DARK, "sky": ("#f3ead4", "#ddd0ae"), "skyD": ("#ddd0ae", "#c6b892"),
                      "navy": ("#8a5c38", "#6a4428"), "khaki": ("#5a5e68", "#44474f"), "khakiD": ("#44474f", "#33363c"),
                      "hairD": ("#2a1d14", "#170f09")},
               hexes={"#94b8dc": "#e6dbbd", "#3a4a76": "#5a3a22", "#33426a": "#5a3a22", "#5a6c9c": "#6a4428",
                      "#8f7650": "#33363c", "#e9c46a": "#d9c9a0"}),
    "m2": dict(name="بائع المراوح الورقية", base="baba", acc=["glasses_baba"],
               grads={**SKIN_LIGHT, "sky": ("#efc75e", "#d9a93a"), "skyD": ("#d9a93a", "#bf8f28"),
                      "navy": ("#3f7a52", "#2c5c3c"), "khaki": ("#8a6446", "#6e4e36"), "khakiD": ("#6e4e36", "#573c29"),
                      "hairD": ("#c9c9c9", "#9a9a9a")},
               hexes={"#94b8dc": "#d9a93a", "#3a4a76": "#24492f", "#33426a": "#24492f", "#5a6c9c": "#2c5c3c",
                      "#8f7650": "#573c29", "#6b4a30": "#8a8a8a", "#2e1d12": "#6e6e6e"}),
    "m3": dict(name="مارّ بطاقية", base="baba", acc=["cap", "beard"],
               grads={"sky": ("#f0a35e", "#dc8640"), "skyD": ("#dc8640", "#c06e2c"),
                      "navy": ("#e0e3e8", "#c2c7cf"), "khaki": ("#4f6d9a", "#3b5682"), "khakiD": ("#3b5682", "#2c436a"),
                      "hairD": ("#3a2618", "#22150c")},
               hexes={"#94b8dc": "#dc8640", "#3a4a76": "#9aa2ae", "#33426a": "#9aa2ae", "#5a6c9c": "#9aa2ae",
                      "#8f7650": "#2c436a", "#e9c46a": "#7a8290"},
               defs='<linearGradient id="cap" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e04848"/>'
                    '<stop offset="1" stop-color="#b52f2f"/></linearGradient>'),
    "w1": dict(name="بائعة البهارات", base="mama", acc=[],
               grads={"hijab": ("#3f7d5c", "#2d6146"), "purple": ("#c0643c", "#a24e2c"), "purpleD": ("#a24e2c", "#853c20")},
               hexes={"#c9a888": "#255039", "#6b4d93": "#7d3a1e", "#e9c46a": "#f2e6c8"}),
    "w2": dict(name="مارّة بحجاب وردي", base="mama", acc=[],
               grads={**SKIN_DARK, "hijab": ("#f2b6c6", "#e295aa"), "purple": ("#34477a", "#25355e"),
                      "purpleD": ("#25355e", "#1a2748")},
               hexes={"#c9a888": "#c97a90", "#6b4d93": "#1a2748", "#e9c46a": "#f4f4f4"}),
    "w3": dict(name="مارّة بعباءة", base="mama", acc=["glasses_mama"],
               grads={**SKIN_LIGHT, "hijab": ("#3a3a40", "#222226"), "purple": ("#4a4a52", "#34343a"),
                      "purpleD": ("#34343a", "#26262b")},
               hexes={"#c9a888": "#56565e", "#6b4d93": "#26262b", "#e9c46a": "#9a9aa4"}),
}


# ------------------------------------------------------------------ نسخ ملوّنة من الوجوه المعتمدة (للزحام)
EXTRAS["m4"] = dict(EXTRAS["m3"], name="مارّ بطاقية زرقاء",
                    grads={**SKIN_DARK, "sky": ("#7cc48a", "#5aa86a"), "skyD": ("#5aa86a", "#438c53"),
                           "navy": ("#f1e2c4", "#d9c7a2"), "khaki": ("#8a6446", "#6e4e36"), "khakiD": ("#6e4e36", "#573c29"),
                           "hairD": ("#2a1d14", "#170f09")},
                    hexes={"#94b8dc": "#5aa86a", "#3a4a76": "#b8a682", "#33426a": "#b8a682", "#5a6c9c": "#b8a682",
                           "#8f7650": "#573c29", "#e9c46a": "#8a7a5c", "#a82626": "#2a5a9e", "#8e1f1f": "#24508c"},
                    defs='<linearGradient id="cap" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a86d6"/>'
                         '<stop offset="1" stop-color="#2f66b0"/></linearGradient>')
EXTRAS["m4"]["acc"] = ["cap"]
EXTRAS["m5"] = dict(EXTRAS["m1"], name="مارّ بشماغ",
                    grads={**SKIN_LIGHT, "sky": ("#ffffff", "#e6e9ee"), "skyD": ("#e6e9ee", "#cdd2da"),
                           "navy": ("#5c6470", "#454c57"), "khaki": ("#c9b48e", "#ad9870"), "khakiD": ("#ad9870", "#927d58"),
                           "hairD": ("#3a2618", "#22150c")},
                    hexes={"#94b8dc": "#e6e9ee", "#3a4a76": "#353b44", "#33426a": "#353b44", "#5a6c9c": "#454c57",
                           "#8f7650": "#927d58", "#e9c46a": "#c9ccd2"})
EXTRAS["w4"] = dict(EXTRAS["w2"], name="مارّة بحجاب أصفر",
                    grads={"hijab": ("#f5d36a", "#e3b843"), "purple": ("#8a2f3c", "#6e2230"), "purpleD": ("#6e2230", "#561824")},
                    hexes={"#c9a888": "#c49a2c", "#6b4d93": "#561824", "#e9c46a": "#f6e7b0"})
EXTRAS["w5"] = dict(EXTRAS["w3"], name="مارّة بحجاب كحلي",
                    grads={**SKIN_DARK, "hijab": ("#2f3f6e", "#22305a"), "purple": ("#d9c4a0", "#c2aa80"),
                           "purpleD": ("#c2aa80", "#a88f66")},
                    hexes={"#c9a888": "#1a2548", "#6b4d93": "#8f7652", "#e9c46a": "#5a4a33"})
EXTRAS["w5"]["acc"] = []


def recolor_defs(text, grads):
    def one(m):
        gid = m.group(2)
        if gid not in grads:
            return m.group(0)
        cols = grads[gid]
        stops = list(re.finditer(r'stop-color="#[0-9a-fA-F]{6}"', m.group(3)))
        inner, n = m.group(3), len(stops)
        for i, s in reversed(list(enumerate(stops))):
            c = cols[round(i * (len(cols) - 1) / max(1, n - 1))]
            inner = inner[:s.start()] + f'stop-color="{c}"' + inner[s.end():]
        return m.group(1) + inner + m.group(4)
    return re.sub(r'(<(?:linear|radial)Gradient id="(\w+)"[^>]*>)(.*?)(</(?:linear|radial)Gradient>)', one, text, flags=re.S)


def build(eid, out):
    e = EXTRAS[eid]
    import importlib
    mod = importlib.import_module(f"{e['base']}_views")
    acc = [ACC[a] for a in e["acc"]]
    orig_svg, orig_hs, orig_hb, orig_mouth = mod.svg, mod.head_side, mod.head_back, B.mouth_svg
    mod.DEFS_EXTRA = mod.DEFS_EXTRA + SHEM + e.get("defs", "")

    def svg(body):
        for a, b in e["hexes"].items():
            body = body.replace(a, b)
        return recolor_defs(orig_svg(body), e["grads"])

    def head_side(dy, blink=False):
        s = orig_hs(dy, blink)
        for a in acc:
            if "side_before" in a:
                i = s.index(a["side_before"])
                s = s[:i] + a["side"] + s[i:]
            elif "side" in a:
                i = s.rindex("</g>")
                s = s[:i] + a["side"] + s[i:]
        return s

    def head_back(dy):
        s = orig_hb(dy)
        for a in acc:
            if "back" in a:
                i = s.rindex("</g>")
                s = s[:i] + a["back"] + s[i:]
        return s

    def mouth_svg(m, vis, emo):
        pre = "".join(a["front"] for a in acc if a is ACC.get("beard"))
        post = "".join(a["front"] for a in acc if a is not ACC.get("beard"))
        return pre + orig_mouth(m, vis, emo) + post

    mod.svg, mod.head_side, mod.head_back, B.mouth_svg = svg, head_side, head_back, mouth_svg
    g = B.CHARS[e["base"]]["g"]
    stand = g["standing"]
    if e["base"] == "baba":     # يد الوقوف داخل طول الذراع (الكتف 190/410، 580)
        g["standing"] = (((172, 730), (176, 860)), ((428, 730), (424, 860)))
    SK.REPORT.clear()
    try:
        SK.CONTEXT["who"] = e["name"]
        ok = mod.main(out)
    finally:
        g["standing"] = stand
        mod.svg, mod.head_side, mod.head_back, B.mouth_svg = orig_svg, orig_hs, orig_hb, orig_mouth
    return ok


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    ids = sys.argv[2:] or list(EXTRAS)
    ok = True
    for eid in ids:
        d = os.path.join(out, eid)
        print("==", eid, EXTRAS[eid]["name"])
        ok = bool(build(eid, d)) and ok
        base = EXTRAS[eid]["base"]
        mv = sys.modules[f"{base}_views"]
        subprocess.run([sys.executable, os.path.join(ROOT, "views", "make_preview.py"), d, eid, str(mv.W), str(mv.H),
                        str(mv.GROUND_ANKLE), str(mv.STEP), os.path.join(HERE, "preview")], check=True)
    return ok


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "preview"), exist_ok=True)
    sys.exit(0 if main() else 1)
