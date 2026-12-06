import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../.claude/skills/claude-drawing/lib'))
import numpy as np
from PIL import Image, ImageFilter
from twilight import TwilightStorybook
W, H = 1080, 1920
stages = sys.argv[2] if len(sys.argv) > 2 else None
t = TwilightStorybook(W, H, seed=21, stages_dir=stages)
HZ = 1180
t.dusk_sky(horizon=HZ)
t.cloud(-40, 520, 930, 60); t.cloud(80, 640, 1040, 40); t.streak(60, 560, 1100)
t.sun(210, HZ - 30, 46)
t.stage('dusk')
t.night_split([(330, 0), (560, 500), (900, HZ)], soft=300)
t.night_sky(); t.stage('night'); t.milky_way((1180, 60), (700, 640), width=130, rift=0.35); t.stars(1500)
t.moon(830, 300, 52); t.shooting_star((560, 210), (420, 300))
t.stage('sky')
t.hills([(0, HZ + 20), (300, HZ - 25), (700, HZ + 5), (1080, HZ - 15)])
t.striped_hill([(0, HZ + 70), (540, HZ + 45), (1080, HZ + 65)])
t.stage('hills')
t.trees([(140, HZ + 60), (180, HZ + 64), (930, HZ + 58)], 14)
crest = [(0, 1420), (540, 1330), (1080, 1380)]
t.meadow(crest)
t.stage('land')
# ---- سند وميراي (الشكل الرسمي v2) بإطار ملصق أبيض، صغيران والكاميرا بعيدة
def sticker(path, scale, foot):
    im = Image.open(path); bb = im.getbbox(); im = im.crop(bb)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    pad = 14; big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad)); big.alpha_composite(im, (pad, pad))
    a = big.split()[3].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1))
    white = Image.new('RGBA', big.size, (252, 248, 238, 0)); white.putalpha(a)
    white.alpha_composite(big); x0 = int(foot[0] - white.width / 2); y0 = int(foot[1] - white.height + pad)
    A = np.zeros((H, W), np.float32); Cc = np.zeros((H, W, 3), np.float32)
    arr = np.asarray(white, np.float32) / 255
    A[y0:y0 + white.height, x0:x0 + white.width] = arr[..., 3]
    Cc[y0:y0 + white.height, x0:x0 + white.width] = arr[..., :3]
    return A, Cc, (x0, y0, white.width, white.height)
gx = 540; gy = 1352
# ظلّ على العشب
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
sh = np.exp(-(((xx - gx) / 170) ** 2 + ((yy - gy - 4) / 16) ** 2))
t.fill(sh, '#1d2418', 0.45)
for k, fx in (('S', gx - 78), ('M', gx + 70)):
    A, Cc, box = sticker(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'char_{k}.png'), 0.36, (fx, gy))
    t.fill(A, Cc, 1.0, lit=True)
t.stage('kids0')
t.jar_lantern(gx + 2, gy + 22, 42)
t.fireflies([(gx + 40, gy - 80), (gx - 120, gy - 140), (gx + 150, gy - 40), (gx - 40, gy - 210), (gx + 230, gy - 150)], 1.2, trails=1)
t.stage('kids')
t.finish(edge=0)
t.save(sys.argv[1], stages)
