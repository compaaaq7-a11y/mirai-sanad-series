"""شخصيات «سند يضيع في السوق»: العائلة بملابسها المعتمدة الثابتة (ads/characters/2d) والهيكل العظمي في كل طرف.

1) منصّات «ناطق» أمامية (chars/<id>/character.json): sanad, mirai, mama, mama_kneel — بإيماءات هذا العمل
   (يد مرفوعة تمسك يد الأم، إشارة إلى الدوّارات، يد الأم على كتف سند وهي جاثية).
2) متتاليات المشي الجانبي والخلفي (chars/seq/<name>_<i>.png) من views/*_views.py، مع الأيدي الممسوكة مثبّتة (HOLD).

تخطيط الإمساك بالوحدات (إحداثيات لوحة الأم؛ كاحل الطفل 985 يقابل كاحل الأم 1440، أي إزاحة 455):
  جانبي يميناً: يد الأم القريبة (174،845) للخلف بيد سند البعيدة، ويدها البعيدة (426،845) للأمام بيد ميراي القريبة.
               ورك سند = ورك الأم − 194 (خلفها في الجهة القريبة)، وورك ميراي = ورك الأم + 194 (أمامها في الجهة البعيدة).
               فإذا توقّف سند ابتعدت الأم وميراي أمامه مباشرة بلا تراكب على الشاشة.
  أمامي/خلفي: يدا الأم (150،870) و(450،870)؛ لوحة سند تبدأ عند +388 وميراي عند −298، والأرض واحدة.

    python3 build_chars.py
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
C2 = os.path.join(HERE, "..", "characters", "2d")
sys.path.insert(0, C2)
sys.path.insert(0, os.path.join(C2, "views"))
import build_2d as B  # noqa: E402
import skeleton2d as SK  # noqa: E402

B.arm = SK.arm
import sanad_views as SV  # noqa: E402
import mirai_views as MV  # noqa: E402
import mama_views as AV  # noqa: E402

OUT = os.path.join(HERE, "chars")
SEQ = os.path.join(OUT, "seq")
os.makedirs(SEQ, exist_ok=True)
JS = os.path.join(C2, "render_svgs.js")
shutil.copy(JS, os.path.join(OUT, "render_svgs.js"))

# ------------------------------------------------------------------ الإيماءات الأمامية (كلها ضمن طول الذراع)
SL_S, SR_S, SL_M, SR_M = (172, 520), (348, 520), (182, 520), (338, 520)
GS = B.gestures(SL_S, SR_S, (150, 705), (370, 705))
GS["pointing"] = (((SL_S[0] - 60, SL_S[1] + 40), (SL_S[0] - 150, SL_S[1] - 100)), GS["standing"][1])
GS["panic"] = (((SL_S[0] - 70, SL_S[1] + 50), (SL_S[0] - 140, SL_S[1] - 20)),     # ذراعان مفتوحتان جانباً «أين ماما؟» بعيداً عن الوجه
               ((SR_S[0] + 70, SR_S[1] + 50), (SR_S[0] + 140, SR_S[1] - 20)))
GS["hold_l"] = (((70, 540), (62, 420)), GS["standing"][1])
GM = B.gestures(SL_M, SR_M, (160, 690), (360, 690))
GM["hold_r"] = (GM["standing"][0], ((450, 540), (448, 420)))
GMOM = B.gestures((206, 600), (394, 600), (176, 880), (424, 880), up=230)
GMOM["hold2"] = (((120, 760), (150, 870)), ((480, 760), (450, 870)))

DY_KNEEL = 430
KNEEL = {
    "pat": (((150, 760), (170, 860)), ((520, 680), (634, 560))),      # اليسرى على ركبتها، واليمنى على كتف سند الواقف
    "standing": (((176, 760), (176, 880)), ((424, 760), (424, 880))),
}


def mom_kneel(g):
    (lc, le), (rc, re_) = g
    sk = "url(#skinS)"
    return f"""
<g transform="translate(0 {DY_KNEEL})">
<path d="M196 590 Q 300 556 404 590 L444 880 Q 516 950 524 1000 Q 462 1020 412 1008 Q 372 1034 300 1012 Q 228 1034 188 1008 Q 120 1022 44 1000 Q 52 950 156 880 Z" fill="url(#purple)"/>
<path d="M252 880 Q 236 950 238 1018 M348 880 Q 364 950 362 1018 M156 900 Q 120 950 110 1006 M444 900 Q 480 950 490 1006" fill="none" stroke="#6b4d93" stroke-width="5" opacity=".7"/>
<path d="M214 820 Q 300 836 386 820 L390 862 Q 300 878 210 862 Z" fill="#e9c46a"/>
<path d="M300 846 l-30 70 M300 846 l26 74" stroke="#e9c46a" stroke-width="16"/><circle cx="300" cy="846" r="14" fill="#e9c46a"/>
{SK.arm((206, 600), lc, le, "url(#purple)", sk, w=58, cuff="#e9c46a", hand_r=30)}
{SK.arm((394, 600), rc, re_, "url(#purple)", sk, w=58, cuff="#e9c46a", hand_r=30)}
</g>"""


def variant(base, g, body=None, head_dy=0, **kw):
    c = dict(base)
    c["g"] = g
    if body:
        c["body"] = body
    c["head_dy"] = head_dy
    c.update(kw)
    return c


FRONT = {
    "sanad": variant(B.CHARS["sanad"], GS),
    "mirai": variant(B.CHARS["mirai"], GM),
    "mama": variant(B.CHARS["mama"], GMOM),
    "mama_kneel": variant(B.CHARS["mama"], KNEEL, mom_kneel, DY_KNEEL, W=760),
}

# ------------------------------------------------------------------ متتاليات المشي
P_NEAR, P_FAR = (174, 845), (426, 845)      # يد الأم القريبة للخلف (سند يمشي خلفها)، والبعيدة للأمام (ميراي أمامها في الجهة البعيدة)
SEQS = [
    # (اسم، وحدة، نوع، اتجاه، HOLD)
    ("sanad_holdR", SV, "side", "R", {"far": (P_NEAR[0] + 156, P_NEAR[1] - 455)}),
    ("sanad_standR", SV, "stand", "R", {}),
    ("sanad_runR", SV, "side", "R", {}),         # هرعٌ يبحث عن أمّه
    ("sanad_runL", SV, "side", "L", {}),
    ("mirai_holdR", MV, "side", "R", {"near": (P_FAR[0] - 232, P_FAR[1] - 455)}),
    ("mirai_holdL", MV, "side", "L", {"near": (P_FAR[0] - 232, P_FAR[1] - 455)}),
    ("mama_hold2R", AV, "side", "R", {"near": P_NEAR, "far": P_FAR}),
    ("mama_hold1R", AV, "side", "R", {"far": P_FAR}),
    ("mama_hold1L", AV, "side", "L", {"far": P_FAR}),
    ("mama_back2", AV, "back", None, {"L": ((120, 760), (150, 870)), "R": ((480, 760), (450, 870))}),
    ("sanad_backL", SV, "back", None, {"L": ((70, 540), (62, 420))}),
    ("mirai_backR", MV, "back", None, {"R": ((450, 540), (448, 420))}),
]


def build_seqs():
    jobs = []
    for name, mod, kind, facing, hold in SEQS:
        mod.HOLD.clear()
        mod.HOLD_BACK.clear()
        (mod.HOLD_BACK if kind == "back" else mod.HOLD).update(hold)
        SK.CONTEXT["who"] = name
        frames = [None] if kind == "stand" else [i / 8 for i in range(8)]
        for i, p in enumerate(frames):
            body = mod.back_walk(p) if kind == "back" else mod.side_walk(p, facing)
            sp = os.path.join(SEQ, f"{name}_{i}.svg")
            open(sp, "w", encoding="utf-8").write(mod.svg(f'<g filter="url(#ol)">{body}</g>'))
            jobs.append({"svg": sp, "png": os.path.join(SEQ, f"{name}_{i}.png"), "w": mod.W, "h": mod.H})
    man = os.path.join(SEQ, "manifest.json")
    json.dump(jobs, open(man, "w"))
    subprocess.run(["node", JS, man], check=True)
    for j in jobs:
        os.remove(j["svg"])


if __name__ == "__main__":
    B.HERE = OUT
    B.CHARS.clear()
    for cid, c in FRONT.items():
        def tagged(arms, f=c["body"], cid=cid, gs=c["g"]):
            SK.CONTEXT["who"] = f"{cid}/" + next((k for k, v in gs.items() if v is arms), "?")
            return f(arms)
        c["body"] = tagged
    B.CHARS.update(FRONT)
    B.build()
    build_seqs()
    if not SK.report("(كل الوضعيات والمتتاليات)"):
        sys.exit("✗ الهيكل فيه أخطاء — لا إخراج قبل إصلاحها")
