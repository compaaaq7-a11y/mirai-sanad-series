#!/usr/bin/env python3
"""Extract a 6-frame visual QA contact sheet from a rendered 3D poster MP4."""

import argparse
import os
import subprocess
from PIL import Image, ImageDraw


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract 6-frame QA contact sheet from rendered video.")
    parser.add_argument("--video", required=True, help="Path to rendered MP4")
    parser.add_argument("--output", required=True, help="Output PNG path for QA contact sheet")
    parser.add_argument("--times", default="0.6,1.4,2.6,4.2,6.8,10.5", help="Comma-separated timestamps in seconds")
    args = parser.parse_args()

    times = [float(x.strip()) for x in args.times.split(",") if x.strip()]
    out_dir = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(out_dir, exist_ok=True)

    thumbs = []
    for i, t in enumerate(times):
        tmp = os.path.join(out_dir, f"_qa_frame_{i}.png")
        subprocess.run(
            ["ffmpeg", "-y", "-ss", str(t), "-i", args.video, "-frames:v", "1", tmp],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        im = Image.open(tmp).resize((640, 360), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        d.rectangle([10, 10, 125, 42], fill=(0, 0, 0))
        d.text((22, 18), f"t = {t:.1f}s", fill=(255, 255, 255))
        thumbs.append(im)
        os.remove(tmp)

    cols = 3
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (640 * cols, 360 * rows), (8, 10, 15))
    for i, im in enumerate(thumbs):
        sheet.paste(im, ((i % cols) * 640, (i // cols) * 360))
    sheet.save(args.output)
    print(f"Saved QA contact sheet: {args.output}")


if __name__ == "__main__":
    main()
