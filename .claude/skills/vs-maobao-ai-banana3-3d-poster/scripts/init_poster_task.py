#!/usr/bin/env python3
"""Initialize a timestamped YYYYMMDD_HHMMSS workspace for banana3-3d-poster."""

import argparse
import json
import os
import shutil
from datetime import datetime
from PIL import Image
import numpy as np


ASPECT_CANDIDATES = [
    ("9:16", 9 / 16),
    ("2:3", 2 / 3),
    ("3:4", 3 / 4),
    ("1:1", 1.0),
    ("4:3", 4 / 3),
    ("3:2", 3 / 2),
    ("16:9", 16 / 9),
]


def detect_aspect_ratio(w: int, h: int) -> str:
    r = w / h
    return min(ASPECT_CANDIDATES, key=lambda kv: abs(kv[1] - r))[0]


def auto_crop_solid_border(im: Image.Image, tol: float = 10.0) -> tuple[Image.Image, bool]:
    arr = np.array(im.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    if h < 120 or w < 120:
        return im, False

    def is_uniform_row(y: int) -> bool:
        return float(arr[y].std()) < tol

    def is_uniform_col(x: int) -> bool:
        return float(arr[:, x].std()) < tol

    top = 0
    while top < h // 8 and is_uniform_row(top):
        top += 1
    bottom = h - 1
    while bottom > h - h // 8 and is_uniform_row(bottom):
        bottom -= 1
    left = 0
    while left < w // 8 and is_uniform_col(left):
        left += 1
    right = w - 1
    while right > w - w // 8 and is_uniform_col(right):
        right -= 1

    cropped = (top > 4) or (left > 4) or (bottom < h - 5) or (right < w - 5)
    if cropped and (right - left > w * 0.7) and (bottom - top > h * 0.7):
        return im.crop((left, top, right + 1, bottom + 1)), True
    return im, False


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize a banana3-3d-poster workspace.")
    parser.add_argument("--image", required=True, help="Path to source image")
    parser.add_argument("--base-dir", default="./3d-poster-tasks", help="Root folder for poster tasks")
    args = parser.parse_args()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    task_dir = os.path.abspath(os.path.join(args.base_dir, ts))
    for sub in ("layers", "qa", "video-demo", "output"):
        os.makedirs(os.path.join(task_dir, sub), exist_ok=True)

    ext = os.path.splitext(args.image)[1].lower() or ".png"
    raw_dst = os.path.join(task_dir, f"original_raw{ext}")
    shutil.copy2(args.image, raw_dst)

    im = Image.open(args.image).convert("RGB")
    orig_size = list(im.size)
    clean_im, was_cropped = auto_crop_solid_border(im)
    clean_path = os.path.join(task_dir, "original_clean.png")
    clean_im.save(clean_path)

    cw, ch = clean_im.size
    info = {
        "task_dir": task_dir,
        "raw_image": raw_dst,
        "clean_image": clean_path,
        "original_size": orig_size,
        "cropped_size": [cw, ch],
        "border_cropped": was_cropped,
        "aspect_ratio": detect_aspect_ratio(cw, ch),
    }
    print(json.dumps(info, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
