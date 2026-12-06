import glob, os, subprocess, numpy as np
from PIL import Image
fr = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'st/*.png'))); imgs = [np.asarray(Image.open(f).convert('RGB'), np.float32) for f in fr]
paper = np.full_like(imgs[0], [244, 236, 222])
imgs = [paper] + imgs
FPS = 30; hold, fade = 0.6, 0.6
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
     '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'drawing.mp4')], stdin=subprocess.PIPE)
def put(a): p.stdin.write(np.clip(a, 0, 255).astype(np.uint8).tobytes())
for i in range(len(imgs) - 1):
    for _ in range(int(hold * FPS)): put(imgs[i])
    n = int(fade * FPS)
    for k in range(n):
        u = (k + 1) / n; u = u * u * (3 - 2 * u); put(imgs[i] * (1 - u) + imgs[i + 1] * u)
for _ in range(int(3.0 * FPS)): put(imgs[-1])
p.stdin.close(); p.wait()
