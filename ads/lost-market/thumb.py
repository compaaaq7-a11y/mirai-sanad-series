"""صورة غلاف «سند يضيع في السوق»: سند كبير خائف في المقدّمة، والسوق المزدحم خلفه، وماما وميراي بعيدتان.
بلا نصّ على الصورة.

    python3 thumb.py out/thumbnail.jpg
"""
import sys

from PIL import ImageEnhance, ImageFilter

import render as R

T = 24.3
F = R.Frame(T)
F.bg("wide")
R.vendors(F, "wide")
R.pinwheels(F, "wide_pins", 0.3)
R.lanes(F, "wide")
# ماما وميراي بعيدتان يميناً تبتعدان (لا تريانه)
F.walker("mirai_holdR", 3, 1620 + R.OFF * 0.3, 880, 0.3)
F.walker("mama_hold1R", 2, 1620, 880, 0.3)
F.c = ImageEnhance.Brightness(F.c.filter(ImageFilter.GaussianBlur(2.2))).enhance(0.88)
F.occ = F.occ.point(lambda v: 0)
s, ank, cx = 1.0, 1040, 560
left = cx - 260 * s
F.shadow(cx, ank + 40, 340)
F.front("sanad", left, ank, s, "panic", "R", "worried", "R")
for ux, uy, k in ((480, 140, 0.9), (520, 230, 0.7), (40, 200, 0.8)):
    F.obj("sweat", left + ux * s, ank - (985 - uy) * s, k * s)
F.c.convert("RGB").resize((1280, 720), R.Image.LANCZOS).save(sys.argv[1], quality=92)
print("thumbnail", sys.argv[1])
