#!/usr/bin/env python3
"""Verify native RGBA poster layers, auto-align drift, graft original pixels (locking product/face details), and build quantitative QA sheets."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw


def find_layers(layer_dir: Path) -> list[tuple[str, Path]]:
    found: list[tuple[str, Path]] = []
    for idx in range(1, 9):
        for pat in (f"L{idx}.png", f"L{idx}.jpg", f"L{idx}.jpeg", f"l{idx}.png", f"l{idx}.jpg", f"l{idx}.jpeg"):
            p = layer_dir / pat
            if p.exists():
                found.append((f"L{idx}", p))
                break
    return found


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def make_checkerboard(w: int, h: int, cell: int = 16) -> Image.Image:
    y, x = np.indices((h, w))
    b = ((x // cell) + (y // cell)) % 2
    dark = np.array([28, 32, 44], dtype=np.uint8)
    light = np.array([44, 50, 66], dtype=np.uint8)
    return Image.fromarray(np.where(b[..., None] == 0, dark, light), mode="RGB").convert("RGBA")


def composite_rgba_stack(layers_f32: list[np.ndarray]) -> np.ndarray:
    rgb = layers_f32[0][..., :3].copy()
    for arr in layers_f32[1:]:
        a = arr[..., 3:4]
        rgb = arr[..., :3] * a + rgb * (1.0 - a)
    return np.clip(rgb, 0.0, 1.0)


def compute_ssim_map(img_a: np.ndarray, img_b: np.ndarray) -> tuple[float, np.ndarray]:
    c1 = 0.01 ** 2
    c2 = 0.03 ** 2
    ssim_channels = []
    for ch in range(3):
        a = img_a[..., ch]
        b = img_b[..., ch]
        mu_a = cv2.GaussianBlur(a, (11, 11), 1.5)
        mu_b = cv2.GaussianBlur(b, (11, 11), 1.5)
        mu_a2 = mu_a * mu_a
        mu_b2 = mu_b * mu_b
        mu_ab = mu_a * mu_b
        sig_a2 = cv2.GaussianBlur(a * a, (11, 11), 1.5) - mu_a2
        sig_b2 = cv2.GaussianBlur(b * b, (11, 11), 1.5) - mu_b2
        sig_ab = cv2.GaussianBlur(a * b, (11, 11), 1.5) - mu_ab
        num = (2.0 * mu_ab + c1) * (2.0 * sig_ab + c2)
        den = (mu_a2 + mu_b2 + c1) * (sig_a2 + sig_b2 + c2)
        ssim_channels.append(num / np.maximum(den, 1e-12))
    ssim_map = np.mean(ssim_channels, axis=0)
    return float(np.mean(ssim_map)), ssim_map


def compute_fidelity_metrics(
    orig_rgb: np.ndarray,
    comp_rgb: np.ndarray,
    mask: np.ndarray | None = None,
) -> dict:
    diff = np.abs(orig_rgb - comp_rgb)
    sq = (orig_rgb - comp_rgb) ** 2
    per_px_err = np.mean(diff, axis=2) * 255.0
    ssim_global, ssim_map = compute_ssim_map(orig_rgb, comp_rgb)

    if mask is not None and int(mask.sum()) >= 64:
        mse = float(np.mean(sq[mask]))
        mae_255 = float(np.mean(diff[mask]) * 255.0)
        p99_255 = float(np.percentile(per_px_err[mask], 99.0))
        ssim_val = float(np.mean(ssim_map[mask]))
    else:
        mse = float(np.mean(sq))
        mae_255 = float(np.mean(diff) * 255.0)
        p99_255 = float(np.percentile(per_px_err, 99.0))
        ssim_val = ssim_global

    psnr = 99.0 if mse < 1e-10 else float(10.0 * math.log10(1.0 / mse))
    return {
        "ssim": round(ssim_val, 4),
        "psnr_db": round(psnr, 2),
        "mae_255": round(mae_255, 2),
        "p99_err_255": round(p99_255, 2),
    }


def masked_ncc(gray_a: np.ndarray, gray_b: np.ndarray, mask: np.ndarray) -> float:
    m = mask > 0
    if int(m.sum()) < 64:
        return 0.0
    va = gray_a[m].astype(np.float64)
    vb = gray_b[m].astype(np.float64)
    va -= va.mean()
    vb -= vb.mean()
    denom = np.linalg.norm(va) * np.linalg.norm(vb)
    if denom < 1e-9:
        return 0.0
    return float(np.dot(va, vb) / denom)


def align_layer_to_original(
    layer_rgba: np.ndarray,
    orig_rgb: np.ndarray,
    valid_mask_u8: np.ndarray,
    is_background: bool,
) -> tuple[np.ndarray, dict]:
    h, w = orig_rgb.shape[:2]
    coverage = float((valid_mask_u8 > 0).mean())
    info = {
        "attempted": False,
        "applied": False,
        "mode": "none",
        "dx_px": 0.0,
        "dy_px": 0.0,
        "scale": 1.0,
        "ncc_before": None,
        "ncc_after": None,
        "coverage_pct": round(coverage * 100.0, 2),
    }
    if coverage < 0.015:
        return layer_rgba, info

    info["attempted"] = True
    work_scale = min(1.0, 640.0 / max(w, h))
    sw = max(64, int(round(w * work_scale)))
    sh = max(64, int(round(h * work_scale)))

    orig_gray = cv2.cvtColor((orig_rgb * 255.0).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    layer_gray = cv2.cvtColor((layer_rgba[..., :3] * 255.0).astype(np.uint8), cv2.COLOR_RGB2GRAY)

    orig_s = cv2.resize(orig_gray, (sw, sh), interpolation=cv2.INTER_AREA)
    layer_s = cv2.resize(layer_gray, (sw, sh), interpolation=cv2.INTER_AREA)
    mask_s = cv2.resize(valid_mask_u8, (sw, sh), interpolation=cv2.INTER_NEAREST)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    mask_s = cv2.erode(mask_s, kernel, iterations=1)

    if int((mask_s > 0).sum()) < 100:
        return layer_rgba, info

    ncc_before = masked_ncc(orig_s, layer_s, mask_s)
    info["ncc_before"] = round(ncc_before, 4)
    info["ncc_after"] = round(ncc_before, 4)

    criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)
    best_warp = None
    best_mode = "none"
    best_ncc = ncc_before

    try:
        warp_t = np.eye(2, 3, dtype=np.float32)
        cv2.findTransformECC(orig_s, layer_s, warp_t, cv2.MOTION_TRANSLATION, criteria, mask_s, 3)
        dx_s, dy_s = float(warp_t[0, 2]), float(warp_t[1, 2])
        if abs(dx_s) <= sw * 0.06 and abs(dy_s) <= sh * 0.06:
            warped_l = cv2.warpAffine(layer_s, warp_t, (sw, sh), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)
            warped_m = cv2.warpAffine(mask_s, warp_t, (sw, sh), flags=cv2.INTER_NEAREST + cv2.WARP_INVERSE_MAP)
            ncc_t = masked_ncc(orig_s, warped_l, warped_m)
            if ncc_t > best_ncc + 0.003:
                best_ncc = ncc_t
                best_warp = warp_t.copy()
                best_mode = "translation"
    except cv2.error:
        pass

    if coverage >= 0.08:
        try:
            warp_a = best_warp.copy() if best_warp is not None else np.eye(2, 3, dtype=np.float32)
            cv2.findTransformECC(orig_s, layer_s, warp_a, cv2.MOTION_AFFINE, criteria, mask_s, 3)
            sx = math.hypot(float(warp_a[0, 0]), float(warp_a[1, 0]))
            sy = math.hypot(float(warp_a[0, 1]), float(warp_a[1, 1]))
            rot_deg = abs(math.degrees(math.atan2(float(warp_a[1, 0]), float(warp_a[0, 0]))))
            dx_s, dy_s = float(warp_a[0, 2]), float(warp_a[1, 2])
            if (
                0.95 <= sx <= 1.05
                and 0.95 <= sy <= 1.05
                and abs(sx - sy) <= 0.018
                and rot_deg <= 1.5
                and abs(dx_s) <= sw * 0.06
                and abs(dy_s) <= sh * 0.06
            ):
                warped_l = cv2.warpAffine(layer_s, warp_a, (sw, sh), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP)
                warped_m = cv2.warpAffine(mask_s, warp_a, (sw, sh), flags=cv2.INTER_NEAREST + cv2.WARP_INVERSE_MAP)
                ncc_a = masked_ncc(orig_s, warped_l, warped_m)
                if ncc_a > best_ncc + 0.005:
                    best_ncc = ncc_a
                    best_warp = warp_a.copy()
                    best_mode = "affine"
        except cv2.error:
            pass

    if best_warp is None:
        return layer_rgba, info

    full_warp = best_warp.copy()
    full_warp[0, 2] /= work_scale
    full_warp[1, 2] /= work_scale

    dx_full = -float(full_warp[0, 2])
    dy_full = -float(full_warp[1, 2])
    scale_est = 0.5 * (
        math.hypot(float(full_warp[0, 0]), float(full_warp[1, 0]))
        + math.hypot(float(full_warp[0, 1]), float(full_warp[1, 1]))
    )
    if math.hypot(dx_full, dy_full) < 0.35 and abs(scale_est - 1.0) < 0.002:
        return layer_rgba, info

    if is_background:
        aligned_rgb = cv2.warpAffine(
            layer_rgba[..., :3],
            full_warp,
            (w, h),
            flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP,
            borderMode=cv2.BORDER_REPLICATE,
        )
        aligned = np.dstack([np.clip(aligned_rgb, 0.0, 1.0), np.ones((h, w, 1), dtype=np.float32)])
    else:
        aligned = cv2.warpAffine(
            layer_rgba,
            full_warp,
            (w, h),
            flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0.0, 0.0, 0.0, 0.0),
        )
        aligned = np.clip(aligned, 0.0, 1.0)

    info.update({
        "applied": True,
        "mode": best_mode,
        "dx_px": round(dx_full, 2),
        "dy_px": round(dy_full, 2),
        "scale": round(1.0 / max(scale_est, 1e-6), 4),
        "ncc_after": round(best_ncc, 4),
    })
    return aligned, info


def smooth_eroded_mask(binary_mask: np.ndarray, erode_px: int, feather_sigma: float) -> np.ndarray:
    m_u8 = (binary_mask.astype(np.uint8)) * 255
    if erode_px > 0:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * erode_px + 1, 2 * erode_px + 1))
        m_u8 = cv2.erode(m_u8, k, iterations=1)
    m_f = m_u8.astype(np.float32) / 255.0
    if feather_sigma > 0:
        m_f = cv2.GaussianBlur(m_f, (0, 0), sigmaX=feather_sigma)
    m_f = np.where(binary_mask, m_f, 0.0)
    return np.clip(m_f, 0.0, 1.0)


def match_layer_tone_to_original(
    layer_rgba: np.ndarray,
    orig_rgb: np.ndarray,
    visible_mask: np.ndarray,
) -> tuple[np.ndarray, dict]:
    m = visible_mask
    if int(m.sum()) < 256:
        return layer_rgba, {"applied": False, "gain": [1.0, 1.0, 1.0], "bias": [0.0, 0.0, 0.0]}

    out = layer_rgba.copy()
    gains, biases = [], []
    for ch in range(3):
        src = layer_rgba[..., ch][m].astype(np.float64)
        dst = orig_rgb[..., ch][m].astype(np.float64)
        resid = dst - src
        med_r = float(np.median(resid))
        mad_r = float(np.median(np.abs(resid - med_r))) + 1e-4
        inliers = np.abs(resid - med_r) <= max(0.08, 2.5 * 1.4826 * mad_r)
        src_in, dst_in = (src[inliers], dst[inliers]) if int(inliers.sum()) >= 128 else (src, dst)

        s_std, d_std = float(np.std(src_in)), float(np.std(dst_in))
        s_mean, d_mean = float(np.mean(src_in)), float(np.mean(dst_in))
        g = float(np.clip(d_std / s_std, 0.84, 1.20)) if s_std > 0.015 else 1.0
        b = float(np.clip(d_mean - g * s_mean, -0.12, 0.12))
        out[..., ch] = np.clip(layer_rgba[..., ch] * g + b, 0.0, 1.0)
        gains.append(round(g, 4))
        biases.append(round(b, 4))

    return out, {"applied": True, "gain": gains, "bias": biases}


def graft_original_pixels(
    layers_f32: list[np.ndarray],
    orig_rgb: np.ndarray,
) -> tuple[list[np.ndarray], list[float], list[dict]]:
    """
    Lock commercial product logos, packaging typography, and portrait faces directly to original_clean.png:
    - Stage 1 (all layers L1..LN): uniform tone lock so hidden background inpainting stays seam-free.
    - Stage 2 (subject layers L2..LN): exact original pixel grafting on unoccluded opaque interiors.
    """
    h, w = orig_rgb.shape[:2]
    n = len(layers_f32)
    grafted = [arr.copy() for arr in layers_f32]
    grafted_pcts = [0.0] * n
    tone_infos: list[dict] = [{"applied": False} for _ in range(n)]
    occluded_above = np.zeros((h, w), dtype=np.float32)

    for idx in range(n - 1, -1, -1):
        arr = grafted[idx]
        alpha = arr[..., 3]
        is_bg = idx == 0

        unoccluded_bin = occluded_above <= 0.04
        visible_opaque = unoccluded_bin if is_bg else (unoccluded_bin & (alpha >= 0.90))

        arr, t_info = match_layer_tone_to_original(arr, orig_rgb, visible_opaque)
        tone_infos[idx] = t_info

        if not is_bg:
            unoccluded_w = smooth_eroded_mask(unoccluded_bin, erode_px=2, feather_sigma=1.5)
            interior_w = smooth_eroded_mask(alpha >= 0.90, erode_px=1, feather_sigma=1.0)
            graft_w = interior_w * unoccluded_w

            color_dist = np.mean(np.abs(arr[..., :3] - orig_rgb), axis=2)
            consistency_guard = np.clip((0.46 - color_dist) / 0.18, 0.0, 1.0)
            consistency_guard = cv2.GaussianBlur(consistency_guard.astype(np.float32), (0, 0), sigmaX=1.2)
            graft_w = graft_w * consistency_guard

            w3 = graft_w[..., None]
            arr[..., :3] = orig_rgb * w3 + arr[..., :3] * (1.0 - w3)
            denom = float((alpha >= 0.5).sum())
            grafted_pcts[idx] = round(float((graft_w > 0.5).sum()) / max(denom, 1.0) * 100.0, 2)

        grafted[idx] = np.clip(arr, 0.0, 1.0)
        occluded_above = np.clip(occluded_above + alpha * (1.0 - occluded_above), 0.0, 1.0)

    return grafted, grafted_pcts, tone_infos


def find_top_error_hotspots(
    orig_rgb: np.ndarray,
    comp_rgb: np.ndarray,
    top_k: int = 3,
    patch_size: int = 160,
) -> list[dict]:
    h, w = orig_rgb.shape[:2]
    ps = max(64, min(patch_size, h // 3, w // 3))
    err = np.mean(np.abs(orig_rgb - comp_rgb), axis=2).astype(np.float32) * 255.0
    score = cv2.boxFilter(err, -1, (ps, ps), normalize=True)

    hotspots = []
    half = ps // 2
    work = score.copy()
    work[:half, :] = -1
    work[h - half :, :] = -1
    work[:, :half] = -1
    work[:, w - half :] = -1

    for rank in range(1, top_k + 1):
        _, max_val, _, max_loc = cv2.minMaxLoc(work)
        if max_val <= 0:
            break
        cx, cy = int(max_loc[0]), int(max_loc[1])
        x1, y1 = max(0, cx - half), max(0, cy - half)
        x2, y2 = min(w, x1 + ps), min(h, y1 + ps)
        x1, y1 = max(0, x2 - ps), max(0, y2 - ps)
        hotspots.append({
            "rank": rank,
            "bbox_px": [x1, y1, x2, y2],
            "bbox_norm": [round(x1 / w, 3), round(y1 / h, 3), round(x2 / w, 3), round(y2 / h, 3)],
            "local_mae_255": round(float(max_val), 2),
        })
        work[max(0, cy - ps) : min(h, cy + ps), max(0, cx - ps) : min(w, cx + ps)] = -1.0

    return hotspots


def build_diff_heatmap_sheet(
    orig_rgb: np.ndarray,
    raw_comp: np.ndarray,
    final_comp: np.ndarray,
    raw_metrics: dict,
    final_metrics: dict,
    hotspots: list[dict],
    out_path: Path,
) -> None:
    h, w = orig_rgb.shape[:2]
    ch = 540
    cw = max(260, int(round(ch * (w / h))))
    pad, hdr = 18, 52

    diff_final = np.mean(np.abs(orig_rgb - final_comp), axis=2)
    amp = np.clip(diff_final * 4.0 * 255.0, 0, 255).astype(np.uint8)
    heat_rgb = cv2.cvtColor(cv2.applyColorMap(amp, cv2.COLORMAP_INFERNO), cv2.COLOR_BGR2RGB)

    for hs in hotspots:
        x1, y1, x2, y2 = hs["bbox_px"]
        cv2.rectangle(heat_rgb, (x1, y1), (x2, y2), (0, 240, 255), max(2, w // 360))
        cv2.putText(
            heat_rgb,
            f"#{hs['rank']} ({hs['local_mae_255']:.1f})",
            (x1 + 6, max(26, y1 + 26)),
            cv2.FONT_HERSHEY_SIMPLEX,
            max(0.55, w / 1600.0),
            (0, 240, 255),
            2,
            cv2.LINE_AA,
        )

    panels = [
        ("Original Clean", (orig_rgb * 255.0).astype(np.uint8), (110, 140, 210)),
        (
            f"Raw Comp | SSIM {raw_metrics['ssim']:.4f} | MAE {raw_metrics['mae_255']:.1f}",
            (raw_comp * 255.0).astype(np.uint8),
            (220, 140, 80),
        ),
        (
            f"Final Comp | SSIM {final_metrics['ssim']:.4f} | MAE {final_metrics['mae_255']:.1f}",
            (final_comp * 255.0).astype(np.uint8),
            (80, 215, 140),
        ),
        (f"Diff Heatmap 4x (P99={final_metrics['p99_err_255']:.1f})", heat_rgb, (245, 95, 110)),
    ]

    sheet = Image.new("RGB", (pad + len(panels) * (cw + pad), pad + hdr + ch + pad), (12, 16, 26))
    draw = ImageDraw.Draw(sheet)
    for i, (title, arr_u8, border_col) in enumerate(panels):
        thumb = Image.fromarray(arr_u8, "RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        x, y = pad + i * (cw + pad), pad + hdr
        sheet.paste(thumb, (x, y))
        draw.rectangle([x - 2, y - 2, x + cw + 1, y + ch + 1], outline=border_col, width=2)
        draw.text((x + 4, pad + 16), title, fill=(240, 245, 255))
    sheet.save(out_path)


def build_detail_crops_sheet(
    orig_rgb: np.ndarray,
    raw_comp: np.ndarray,
    final_comp: np.ndarray,
    raw_hotspots: list[dict],
    out_path: Path,
) -> None:
    h, w = orig_rgb.shape[:2]
    ps = max(96, min(200, h // 3, w // 3))
    fcx, fcy = w // 2, int(h * 0.45)
    fx1 = max(0, min(w - ps, fcx - ps // 2))
    fy1 = max(0, min(h - ps, fcy - ps // 2))
    rows = [("Product / Subject Center (1:1)", [fx1, fy1, fx1 + ps, fy1 + ps])]
    for hs in raw_hotspots[:3]:
        rows.append((f"Raw Hotspot #{hs['rank']} (MAE {hs['local_mae_255']:.1f})", hs["bbox_px"]))

    cell = 240
    pad, hdr, row_hdr = 16, 42, 28
    sheet = Image.new("RGB", (pad + 3 * (cell + pad), pad + hdr + len(rows) * (row_hdr + cell + pad)), (12, 16, 26))
    draw = ImageDraw.Draw(sheet)

    col_titles = ["Original Clean", "Raw Re-Composite", "Final (Aligned + Grafted)"]
    col_colors = [(110, 140, 210), (220, 140, 80), (80, 215, 140)]
    for ci, (ct, cc) in enumerate(zip(col_titles, col_colors)):
        draw.text((pad + ci * (cell + pad) + 4, pad + 10), ct, fill=cc)

    imgs_u8 = [
        (orig_rgb * 255.0).astype(np.uint8),
        (raw_comp * 255.0).astype(np.uint8),
        (final_comp * 255.0).astype(np.uint8),
    ]
    for ri, (label, (x1, y1, x2, y2)) in enumerate(rows):
        y_base = pad + hdr + ri * (row_hdr + cell + pad)
        draw.text((pad, y_base + 4), label, fill=(240, 245, 255))
        y_img = y_base + row_hdr
        for ci, src in enumerate(imgs_u8):
            crop = Image.fromarray(src[y1:y2, x1:x2], "RGB").resize((cell, cell), Image.Resampling.NEAREST)
            x = pad + ci * (cell + pad)
            sheet.paste(crop, (x, y_img))
            draw.rectangle([x - 1, y_img - 1, x + cell, y_img + cell], outline=col_colors[ci], width=2)
    sheet.save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Verify RGBA poster layers, auto-align drift, graft original pixels, and build quantitative QA sheets."
    )
    parser.add_argument("--task-dir", required=True, help="Task workspace directory")
    parser.add_argument("--no-align", action="store_true", help="Disable ECC sub-pixel alignment correction")
    parser.add_argument("--no-graft", action="store_true", help="Disable Original Pixel Grafting (keep raw AI RGB)")
    args = parser.parse_args()

    task_dir = Path(args.task_dir).expanduser().resolve()
    layer_dir = task_dir / "layers"
    raw_backup_dir = task_dir / "layers_raw"
    qa_dir = task_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)

    layers = find_layers(layer_dir)
    if len(layers) < 2:
        raise SystemExit(f"Need at least L1 and L2 in {layer_dir}, found: {layers}")

    manifest_path = qa_dir / "verify_manifest.json"
    prev_written_hashes: dict[str, str] = {}
    if manifest_path.exists():
        try:
            prev_written_hashes = json.loads(manifest_path.read_text(encoding="utf-8")).get("written_hashes", {})
        except Exception:
            prev_written_hashes = {}

    orig_path = task_dir / "original_clean.png"
    has_original = orig_path.exists()

    raw_backup_dir.mkdir(parents=True, exist_ok=True)
    raw_sources: list[Path] = []
    for _, p in layers:
        cur_hash = file_sha256(p)
        backup_file = raw_backup_dir / p.name
        if backup_file.exists() and prev_written_hashes.get(p.name) == cur_hash:
            raw_sources.append(backup_file)
        else:
            shutil.copy2(p, backup_file)
            raw_sources.append(backup_file)

    # Use highest-res layer (typically hero layer) or original_clean as reference size
    base_size: tuple[int, int] | None = None
    if has_original:
        with Image.open(orig_path) as oim:
            base_size = oim.size

    report = []
    raw_layers_f32: list[np.ndarray] = []
    for idx, ((lid, p), src_p) in enumerate(zip(layers, raw_sources)):
        im = Image.open(src_p)
        arr_raw = np.asarray(im)
        if base_size is None:
            base_size = im.size
        has_alpha = im.mode in ("RGBA", "LA")
        zero_pct = round(float((arr_raw[..., -1] == 0).mean() * 100.0), 1) if has_alpha else 0.0
        report.append({
            "layer": lid,
            "file": p.name,
            "size": list(im.size),
            "mode": im.mode,
            "alpha_zero_pct": zero_pct,
            "alpha_ok": True if idx == 0 else (has_alpha and zero_pct > 5.0),
        })
        rgba = im.convert("RGBA")
        if rgba.size != base_size:
            rgba = rgba.resize(base_size, Image.Resampling.LANCZOS)
        raw_layers_f32.append(np.asarray(rgba, dtype=np.float32) / 255.0)

    assert base_size is not None
    orig_rgb: np.ndarray | None = None
    if has_original:
        orig_im = Image.open(orig_path).convert("RGB")
        if orig_im.size != base_size:
            orig_im = orig_im.resize(base_size, Image.Resampling.LANCZOS)
        orig_rgb = np.asarray(orig_im, dtype=np.float32) / 255.0

    raw_comp_rgb = composite_rgba_stack(raw_layers_f32)
    working_layers = [arr.copy() for arr in raw_layers_f32]

    if has_original and orig_rgb is not None and not args.no_align:
        h, w = orig_rgb.shape[:2]
        occluded_above = np.zeros((h, w), dtype=np.float32)
        for idx in range(len(working_layers) - 1, -1, -1):
            if idx == 0:
                valid_mask = (occluded_above < 0.10).astype(np.uint8) * 255
            else:
                valid_mask = ((working_layers[idx][..., 3] >= 0.80) & (occluded_above < 0.10)).astype(np.uint8) * 255
            aligned, align_info = align_layer_to_original(
                working_layers[idx], orig_rgb, valid_mask, is_background=(idx == 0)
            )
            working_layers[idx] = aligned
            report[idx]["alignment"] = align_info
            occluded_above = np.clip(occluded_above + aligned[..., 3] * (1.0 - occluded_above), 0.0, 1.0)
    else:
        for idx in range(len(working_layers)):
            report[idx]["alignment"] = {"attempted": False, "applied": False}

    grafting_enabled = bool(has_original and orig_rgb is not None and not args.no_graft)
    if grafting_enabled and orig_rgb is not None:
        working_layers, graft_pcts, tone_infos = graft_original_pixels(working_layers, orig_rgb)
        for idx, (gp, ti) in enumerate(zip(graft_pcts, tone_infos)):
            report[idx]["grafted_interior_pct"] = gp
            report[idx]["tone_lock"] = ti
    else:
        for idx in range(len(working_layers)):
            report[idx]["grafted_interior_pct"] = 0.0
            report[idx]["tone_lock"] = {"applied": False}

    written_hashes: dict[str, str] = {}
    final_imgs_pil: list[Image.Image] = []
    should_write_back = has_original and (not args.no_align or not args.no_graft)
    for idx, ((_, p), arr) in enumerate(zip(layers, working_layers)):
        u8 = np.clip(np.round(arr * 255.0), 0, 255).astype(np.uint8)
        im_out = Image.fromarray(u8, mode="RGBA")
        final_imgs_pil.append(im_out)
        if should_write_back:
            if idx == 0 and p.suffix.lower() in (".jpg", ".jpeg"):
                im_out.convert("RGB").save(p, quality=96)
            elif idx == 0 and report[idx]["mode"] == "RGB":
                im_out.convert("RGB").save(p)
            else:
                im_out.save(p)
            written_hashes[p.name] = file_sha256(p)

    if should_write_back:
        manifest_path.write_text(
            json.dumps({"written_hashes": written_hashes}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    final_comp_rgb = composite_rgba_stack(working_layers)
    Image.fromarray(np.clip(np.round(final_comp_rgb * 255.0), 0, 255).astype(np.uint8), "RGB").save(
        qa_dir / "recomposited.png"
    )

    raw_metrics = None
    final_metrics = None
    subject_raw_metrics = None
    subject_final_metrics = None
    raw_hotspots: list[dict] = []
    final_hotspots: list[dict] = []
    diff_heatmap_path = None
    detail_crops_path = None
    verdict = "PASS"

    if has_original and orig_rgb is not None:
        fg_alpha = np.zeros(orig_rgb.shape[:2], dtype=np.float32)
        for arr in working_layers[1:]:
            fg_alpha = np.maximum(fg_alpha, arr[..., 3])
        fg_mask = fg_alpha >= 0.85

        raw_metrics = compute_fidelity_metrics(orig_rgb, raw_comp_rgb)
        final_metrics = compute_fidelity_metrics(orig_rgb, final_comp_rgb)
        if int(fg_mask.sum()) >= 256:
            subject_raw_metrics = compute_fidelity_metrics(orig_rgb, raw_comp_rgb, mask=fg_mask)
            subject_final_metrics = compute_fidelity_metrics(orig_rgb, final_comp_rgb, mask=fg_mask)
        raw_hotspots = find_top_error_hotspots(orig_rgb, raw_comp_rgb, top_k=3)
        final_hotspots = find_top_error_hotspots(orig_rgb, final_comp_rgb, top_k=3)

        diff_heatmap_path = qa_dir / "qa_diff_heatmap.png"
        build_diff_heatmap_sheet(
            orig_rgb, raw_comp_rgb, final_comp_rgb, raw_metrics, final_metrics, final_hotspots, diff_heatmap_path
        )
        detail_crops_path = qa_dir / "qa_detail_crops.png"
        build_detail_crops_sheet(orig_rgb, raw_comp_rgb, final_comp_rgb, raw_hotspots, detail_crops_path)

        max_hotspot_mae = max((hs["local_mae_255"] for hs in final_hotspots), default=0.0)
        subj_ssim = subject_final_metrics["ssim"] if subject_final_metrics else final_metrics["ssim"]
        if any(not r["alpha_ok"] for r in report) or final_metrics["ssim"] < 0.88 or subj_ssim < 0.90:
            verdict = "FAIL"
        elif final_metrics["ssim"] < 0.94 or subj_ssim < 0.96 or final_metrics["mae_255"] > 4.5 or max_hotspot_mae > 18.0:
            verdict = "WARN"
        else:
            verdict = "PASS"
    elif any(not r["alpha_ok"] for r in report):
        verdict = "FAIL"

    pw = 340
    ph = int(round(pw * base_size[1] / base_size[0]))
    cb = make_checkerboard(pw, ph)
    panels: list[tuple[str, Image.Image]] = []
    if has_original and orig_rgb is not None:
        panels.append(
            ("Original", Image.fromarray((orig_rgb * 255.0).astype(np.uint8), "RGB").resize((pw, ph), Image.Resampling.LANCZOS))
        )
    for idx, ((lid, _), im_out) in enumerate(zip(layers, final_imgs_pil)):
        thumb = im_out.resize((pw, ph), Image.Resampling.LANCZOS)
        al = report[idx]["alignment"]
        shift_txt = f" d=({al['dx_px']:+.1f},{al['dy_px']:+.1f})" if al.get("applied") else ""
        if idx == 0:
            panels.append((f"{lid} Background{shift_txt}", thumb.convert("RGB")))
        else:
            panels.append(
                (f"{lid} (RGBA {report[idx]['alpha_zero_pct']}%){shift_txt}", Image.alpha_composite(cb, thumb).convert("RGB"))
            )
    comp_lbl = f"Re-Composited (SSIM {final_metrics['ssim']:.4f})" if final_metrics else "Re-Composited"
    panels.append(
        (
            comp_lbl,
            Image.fromarray(np.clip(np.round(final_comp_rgb * 255.0), 0, 255).astype(np.uint8), "RGB").resize(
                (pw, ph), Image.Resampling.LANCZOS
            ),
        )
    )

    sheet = Image.new("RGB", (pw * len(panels), ph + 44), (12, 16, 26))
    draw = ImageDraw.Draw(sheet)
    for i, (label, img) in enumerate(panels):
        sheet.paste(img, (i * pw, 44))
        draw.text((i * pw + 12, 14), label, fill=(240, 245, 255))

    qa_path = qa_dir / "qa_layers_composite.png"
    sheet.save(qa_path)
    print(json.dumps({
        "ok": verdict != "FAIL",
        "verdict": verdict,
        "pixel_grafting_applied": grafting_enabled,
        "fidelity_raw": raw_metrics,
        "fidelity_final": final_metrics,
        "subject_fidelity_raw": subject_raw_metrics,
        "subject_fidelity_final": subject_final_metrics,
        "top_error_hotspots": final_hotspots,
        "qa_sheet": str(qa_path),
        "qa_diff_heatmap": str(diff_heatmap_path) if diff_heatmap_path else None,
        "qa_detail_crops": str(detail_crops_path) if detail_crops_path else None,
        "layers_raw_backup": str(raw_backup_dir),
        "layers": report,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
