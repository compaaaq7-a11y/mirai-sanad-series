#!/usr/bin/env python3
"""Render comicPanels draw plans locally; no narration, image generation or network.

All coordinates use manifest.canvas; all intervals are half-open integer frames.
The original RGB pixels remain the final color truth. See draw-on-whiteboard.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from prepare_asset_sheet import validate_source_assets
from production_choices import DEFAULT_CTA_LINES, PREVIOUS_DEFAULT_CTA_LINES, validate_cta_lines

from whiteboard_paths import (
    _zhang_suen_skeleton, trace_8connected, _resample_stroke_points,
    _chaikin_smooth, _order_skeleton_strokes,
)

FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
FFPROBE = os.environ.get("FFPROBE", "ffprobe")
REFERENCE_WIDTH = 1080
TEXT_CLEARANCE_PX = 16
CAPTION_CLEARANCE_PX = 24
PRODUCTION_CAPTION_BOTTOM_Y = 1420
POINT_TOLERANCE_PX = 24
MAX_ACTIVE_STILL_FRAMES = 12
HAND_EVENT_HIDE_FRAMES = 2
SHORT_TRANSITION_MAX_FRAMES = 27
OBJECT_CLEARANCE_PX = 16
COMPLEX_OUTLINE_TARGET_PX = 24
MAIN_CONTENT_HORIZONTAL_MARGIN_PX = 80
CHANNEL_VISUAL_PROFILE_ID = "zh-ink-explainer-v5"
CHANNEL_VISUAL_PROFILE_VERSION = 5
SOURCE_VISUAL_PROFILES = frozenset({
    ("zh-ink-explainer-v3", 3),
    ("zh-ink-explainer-v4", 4),
    (CHANNEL_VISUAL_PROFILE_ID, CHANNEL_VISUAL_PROFILE_VERSION),
})
SUPPORTED_VISUAL_PROFILES = SOURCE_VISUAL_PROFILES | {("zh-ink-explainer-v2", 2)}
VISUAL_MEDIUM = "whiteboard-ink-explainer"
REFERENCE_GRAMMAR_MODE = "narrated-whiteboard-build"
DRAWING_TOOL_ASSET_ID = "whiteboard-hand-pen-v1"
CANONICAL_DRAWING_TOOL = Path(__file__).resolve().parents[1] / "assets/drawing-tool/pen.png"
DRAWING_TOOL_STORY_FILE = "assets/drawing-tool/卡通手笔.png"
DRAWING_TOOL_SHA256 = "f38a1fc0d204576d34560ca19ca41565e7193f9478b409b3ee686ec15038c6e9"
DRAWING_TOOL_SIZE = [260, 260]
DRAWING_TOOL_TIP_ANCHOR = [20, 20]
VOICE_GAIN_DB = 0
BGM_GAIN_DB = -11
BGM_NARRATION_DUCKING_DB = -3
SFX_GAIN_DB = -6
SFX_NARRATION_DUCKING_DB = -2
CAPTION_NORMALIZATION = "caption-v1"
CAPTION_STRIP_CHARS = frozenset("，。？！；：、…—“”‘’（）【】《》〈〉")
FIXED_CTA = {
    "lines": DEFAULT_CTA_LINES.copy(),
    "fontFamily": "Wawati SC",
    "fill": "#FFFFFF",
    "stroke": "#000000",
    "strokeWidth": 4,
    "center": [540, 960],
    "minDurationFrames": 30,
}


def integer(value, name, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name}: expected integer >= {minimum}")
    return value


def interval(value, name, limit, minimum=2):
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{name}: expected [startFrame, endFrame]")
    a, b = (integer(v, name) for v in value)
    if b > limit or b - a < minimum:
        raise ValueError(f"{name}: outside page or fewer than {minimum} frames")
    return a, b


def shape_mask(shape, width, height):
    """Rectangles or polygons, strictly within the exact output canvas."""
    mask = np.zeros((height, width), np.uint8)
    if ("rect" in shape) == ("polygon" in shape):
        raise ValueError("shape must contain exactly one of rect or polygon")
    if "rect" in shape:
        values = shape["rect"]
        if len(values) != 4:
            raise ValueError("rect must be [x,y,width,height]")
        x, y, w, h = (integer(v, "rect") for v in values)
        if not w or not h or x + w > width or y + h > height:
            raise ValueError("rect outside canvas or empty")
        mask[y:y+h, x:x+w] = 1
    elif "polygon" in shape:
        points = shape["polygon"]
        if len(points) < 3:
            raise ValueError("polygon needs at least three points")
        for point in points:
            if len(point) != 2:
                raise ValueError("polygon point must be [x,y]")
            x, y = (integer(v, "polygon") for v in point)
            if x >= width or y >= height:
                raise ValueError("polygon outside canvas")
        cv2.fillPoly(mask, [np.array(points, dtype=np.int32)], 1)
    else:
        raise ValueError("shape needs rect or polygon")
    if not mask.any():
        raise ValueError("empty shape")
    return mask.astype(bool)


def owned_masks(regions, width, height):
    """Ownership is local to the same source and explicit mask combination."""
    raw = [shape_mask(r["shape"], width, height) for r in regions]
    later_by_source = {}
    masks = [None] * len(regions)
    for i in range(len(regions)-1, -1, -1):
        source_key = (regions[i].get("sourceFile", "__panel__"),
                      regions[i].get("inkMaskFile"), regions[i].get("accentMaskFile"),
                      regions[i].get("sourceToneMaskFile"))
        later = later_by_source.setdefault(source_key, np.zeros((height, width), bool))
        protected = np.zeros_like(later)
        for shape in regions[i].get("protectedRegions", []):
            protected |= shape_mask(shape, width, height)
        if np.any(protected & raw[i] & ~later):
            raise ValueError(f"{regions[i]['id']}: protected pixels lack a later owner")
        masks[i] = raw[i] & ~later & ~protected
        later |= raw[i]
    return masks


def region_sources(source, plan, root, width, height):
    """Reuse the RGB + explicit mask contract for optional overlapping objects."""
    ink, accent = load_source_masks(plan, root, width, height)
    result = {}
    for region in plan["regions"]:
        if region.get("sourceFile"):
            with Image.open(resolve(root, region["sourceFile"])) as image:
                if image.size != (width, height):
                    raise ValueError("region sourceFile must match canvas")
                # Preserve antialiased RGBA edges. Dropping alpha turns every
                # translucent edge pixel into opaque dark RGB, which looks like
                # a synthetic thick outline after reveal and video encoding.
                rgba_source = image.convert("RGBA")
                paper = Image.new("RGBA", (width, height), (*rgb(plan["baseColor"]), 255))
                pixels = np.array(Image.alpha_composite(paper, rgba_source).convert("RGB"))
            own_ink, own_accent = load_source_masks(region, root, width, height)
            result[region["id"]] = (pixels, own_ink, own_accent)
        else:
            if region.get("inkMaskFile") or region.get("accentMaskFile") or region.get("sourceToneMaskFile"):
                raise ValueError("region mask override requires sourceFile")
            result[region["id"]] = (source, ink, accent)
    return result


def visible_object_masks(plan, sources, masks):
    """Return actual ink/accent pixels grouped by authored semantic object."""
    objects = {}
    for region, ownership in zip(plan["regions"], masks):
        object_id = region.get("semanticObjectId")
        if object_id is None:
            continue
        _, ink, accent = sources[region["id"]]
        pixels = (ink | accent) & ownership
        objects.setdefault(object_id, np.zeros_like(pixels))
        objects[object_id] |= pixels
    return objects


def resolve(root, name):
    path = Path(name)
    return path if path.is_absolute() else root / path


def scaled(value, width, minimum=1):
    """Scale 1080-canvas geometry rules for synthetic and alternate canvases."""
    return max(minimum, int(math.ceil(value * width / REFERENCE_WIDTH)))


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_markdown_section(path, heading):
    """Return one level-two Markdown section as the caption source truth."""
    lines = Path(path).read_text().splitlines()
    marker = f"## {heading}"
    try:
        start = next(index for index, line in enumerate(lines) if line.strip() == marker) + 1
    except StopIteration as exc:
        raise ValueError(f"caption source is missing section {marker}") from exc
    end = next((index for index in range(start, len(lines))
                if lines[index].startswith("## ")), len(lines))
    section = "\n".join(lines[start:end]).strip()
    if not section:
        raise ValueError(f"caption source section {marker} is empty")
    return section


def normalize_caption_text(text, protected_ranges=(), source_offset=0):
    """caption-v1 removes display punctuation/whitespace outside protected ranges."""
    output = []
    for local_index, char in enumerate(text):
        source_index = source_offset + local_index
        protected = any(start <= source_index < end for start, end, *_ in protected_ranges)
        if protected or (not char.isspace() and char not in CAPTION_STRIP_CHARS):
            output.append(char)
    return "".join(output)


def validate_caption_document(captions, root):
    """Bind every displayed subtitle deterministically to the confirmed script."""
    if captions.get("captionSchemaVersion") != 1:
        raise ValueError("semantic captions require captionSchemaVersion=1")
    # caption-v1 is the strict, lossless mode.  This story deliberately uses
    # the skill's semantic-display mode: cue text is a readable compression of
    # the confirmed narration, while sourceTextRange still partitions the
    # complete 朗读正文.  Keep the source binding and frame/geometry checks,
    # but do not reject a semantically rewritten display string as if it were
    # a verbatim subtitle.
    strict = captions.get("sourceNormalization") == CAPTION_NORMALIZATION
    source_section = captions.get("sourceSection", "朗读正文")
    source_file = captions.get("sourceTextFile", "story/配音稿.md")
    if not isinstance(source_file, str) or not source_file:
        raise ValueError("semantic captions require sourceTextFile")
    source = extract_markdown_section(resolve(root, source_file), source_section)
    protected = captions.get("protectedSourceRanges", [])
    if not isinstance(protected, list):
        raise ValueError("protectedSourceRanges must be a list")
    protected_ranges = []
    for item in protected:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
            raise ValueError("protectedSourceRanges require nonempty IDs")
        value = item.get("sourceTextRange")
        if not isinstance(value, list) or len(value) != 2:
            raise ValueError(f"protected range {item['id']} requires sourceTextRange")
        start = integer(value[0], f"protected range {item['id']} start")
        end = integer(value[1], f"protected range {item['id']} end")
        if not start < end <= len(source):
            raise ValueError(f"protected range {item['id']} is outside the narration source")
        expected = source[start:end]
        if item.get("text") != expected:
            raise ValueError(f"protected range {item['id']} text differs from the narration source")
        protected_ranges.append((start, end, item["id"]))
    protected_ranges.sort()
    for first, second in zip(protected_ranges, protected_ranges[1:]):
        if second[0] < first[1]:
            raise ValueError("protectedSourceRanges cannot overlap")

    cues = captions.get("cues")
    if not isinstance(cues, list) or not cues:
        raise ValueError("语义字幕.json requires nonempty cues")
    cursor = 0
    frame_end = 0
    cue_ids = set()
    rebuilt = []
    for cue in cues:
        cue_id = cue.get("id")
        if not isinstance(cue_id, str) or not cue_id or cue_id in cue_ids:
            raise ValueError("caption cue IDs must be nonempty and unique")
        cue_ids.add(cue_id)
        value = cue.get("sourceTextRange")
        if not isinstance(value, list) or len(value) != 2:
            raise ValueError(f"caption {cue_id} requires sourceTextRange")
        start = integer(value[0], f"caption {cue_id} source start")
        end = integer(value[1], f"caption {cue_id} source end")
        if start != cursor or not start < end <= len(source):
            raise ValueError("caption sourceTextRanges must partition the narration source in order")
        for protected_start, protected_end, protected_id in protected_ranges:
            if protected_start < start < protected_end or protected_start < end < protected_end:
                raise ValueError(f"caption {cue_id} splits protected range {protected_id}")
        expected = normalize_caption_text(source[start:end], protected_ranges, start)
        display_text = cue.get("text") if not strict else expected
        if not isinstance(display_text, str) or not display_text.strip():
            raise ValueError(f"caption {cue_id} normalizes to empty text")
        if strict and cue.get("text") != expected:
            raise ValueError(f"caption {cue_id} text must equal normalized sourceTextRange")
        cue_start = integer(cue.get("startFrame"), f"caption {cue_id} startFrame")
        cue_end = integer(cue.get("endFrame"), f"caption {cue_id} endFrame")
        if cue_end <= cue_start or cue_start < frame_end:
            raise ValueError("caption frame ranges must be positive, ordered and nonoverlapping")
        finite(cue.get("x"), f"caption {cue_id} x")
        finite(cue.get("y"), f"caption {cue_id} y")
        finite(cue.get("measuredWidthPx"), f"caption {cue_id} measuredWidthPx", 1)
        finite(cue.get("measuredHeightPx"), f"caption {cue_id} measuredHeightPx", 1)
        cursor, frame_end = end, cue_end
        rebuilt.append(expected if strict else source[start:end])
    if cursor != len(source):
        raise ValueError("caption sourceTextRanges must cover the complete narration source")
    if strict and "".join(rebuilt) != normalize_caption_text(source, protected_ranges):
        raise ValueError("caption text does not reconstruct the normalized narration source")

    # Caption visibility must begin with the first actually timed source
    # character.  This catches alignment-window failures where a phrase is
    # audible several seconds before its subtitle cue.  User-supplied audible
    # locations are represented in the same character authority and therefore
    # pass the same deterministic check instead of becoming a render-only hack.
    character_path = root / "captions/字词时间轴.json"
    if character_path.exists():
        try:
            character_document = json.loads(character_path.read_text())
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError("captions/字词时间轴.json is unreadable") from exc
        characters = character_document.get("characters")
        if not isinstance(characters, list) or not characters:
            raise ValueError("字词时间轴.json requires nonempty characters")
        manual_ids = {
            item.get("cueId") for item in captions.get("manualTimingCorrections", [])
            if isinstance(item, dict)
        }
        for cue in cues:
            start, end = cue["sourceTextRange"]
            timed = [item for item in characters
                     if isinstance(item, dict)
                     and isinstance(item.get("sourceTextRange"), list)
                     and item["sourceTextRange"][0] >= start
                     and item["sourceTextRange"][1] <= end
                     and isinstance(item.get("startSec"), (int, float))]
            if not timed:
                raise ValueError(f"caption {cue['id']}: source range has no timed character")
            first_frame = math.floor(min(item["startSec"] for item in timed) * 30 + 1e-6)
            cue_start = cue["startFrame"]
            if cue_start not in (first_frame, first_frame + 1):
                raise ValueError(
                    f"caption {cue['id']}: startFrame {cue_start} must match first spoken "
                    f"character frame {first_frame} (one-frame rounding tolerance)"
                )
            if any(item.get("alignmentStatus") == "manual-user-time-correction" for item in timed):
                if cue["id"] not in manual_ids:
                    raise ValueError(
                        f"caption {cue['id']}: manual character timing requires manualTimingCorrections provenance"
                    )
    return source


def load_production_documents(root, required):
    """Load the caption/timeline authorities used by deterministic checks."""
    caption_path = root / "captions/语义字幕.json"
    timeline_path = root / "story/视听时间轴.json"
    if not caption_path.exists() or not timeline_path.exists():
        if required:
            raise ValueError("production draw-on requires captions/语义字幕.json and story/视听时间轴.json")
        return None, None
    try:
        captions = json.loads(caption_path.read_text())
        timeline = json.loads(timeline_path.read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("caption or audiovisual timeline is unreadable") from exc
    if not isinstance(captions, dict) or not isinstance(captions.get("cues"), list):
        raise ValueError("语义字幕.json requires cues")
    if not isinstance(timeline, list):
        raise ValueError("视听时间轴.json must be a list")
    return captions, timeline


def validate_semantic_windows(manifest, captions, timeline):
    """Enforce bidirectional voice/event coverage without silent drawing."""
    if captions is None:
        return
    cue_map = {}
    for cue in captions["cues"]:
        cue_id = cue.get("id")
        if not isinstance(cue_id, str) or cue_id in cue_map:
            raise ValueError("caption cue IDs must be nonempty and unique")
        start = integer(cue.get("startFrame"), f"caption {cue_id} startFrame")
        end = integer(cue.get("endFrame"), f"caption {cue_id} endFrame")
        if end <= start:
            raise ValueError(f"caption {cue_id}: invalid interval")
        cue_map[cue_id] = (start, end)

    active_ids = set()
    coverage = {cue_id: [] for cue_id in cue_map}
    for panel in manifest["comicPanels"]:
        panel_start, panel_end = panel["startFrame"], panel["endFrame"]
        overlapping_cues = [cue_id for cue_id, (start, end) in cue_map.items()
                            if start < panel_end and end > panel_start]
        if panel["presentation"] == "static":
            if overlapping_cues:
                raise ValueError(
                    f"{panel['id']}: static panels cannot overlap narrated cues {overlapping_cues}"
                )
            continue
        for event in panel["drawPlan"]["events"]:
            event_cues = event["semanticCueIds"]
            missing = [cue for cue in event_cues if cue not in cue_map]
            if missing:
                raise ValueError(f"{panel['id']}/{event['id']}: unknown semantic cues {missing}")
            event_start = panel["startFrame"] + event["startFrame"]
            event_end = panel["startFrame"] + event["endFrame"]
            if not event_cues:
                if event["kind"] != "hold":
                    raise ValueError(f"{panel['id']}/{event['id']}: only a silent hold may omit semanticCueIds")
                overlaps = [cue_id for cue_id, (start, end) in cue_map.items()
                            if start < event_end and end > event_start]
                if overlaps:
                    raise ValueError(
                        f"{panel['id']}/{event['id']}: silent hold overlaps narrated cues {overlaps}"
                    )
                continue
            windows = sorted(cue_map[cue] for cue in event_cues)
            merged = []
            for start, end in windows:
                if merged and start <= merged[-1][1]:
                    merged[-1] = (merged[-1][0], max(merged[-1][1], end))
                else:
                    merged.append((start, end))
            if not any(event_start >= start and event_end <= end for start, end in merged):
                raise ValueError(
                    f"{panel['id']}/{event['id']}: event interval [{event_start},{event_end}) "
                    f"falls outside its exact cited voice windows {merged}"
                )
            if event["kind"] in ("reveal", "annotate", "point"):
                active_ids.add(event["id"])
            if event["kind"] == "hold":
                reason = event.get("holdReason")
                if not isinstance(reason, str) or not reason.strip():
                    raise ValueError(f"{panel['id']}/{event['id']}: narrated hold requires holdReason")
            for cue_id in event_cues:
                start, end = cue_map[cue_id]
                clipped = (max(start, event_start), min(end, event_end))
                if clipped[0] < clipped[1]:
                    coverage[cue_id].append(clipped)

        passive_limit = panel["drawPlan"].get("layoutPolicy", {}).get("maxPassiveNarrationFrames")
        if passive_limit is not None:
            passive_limit = integer(passive_limit, "maxPassiveNarrationFrames", 1)
            run_start = None
            run_end = None
            run_ids = []
            for event in panel["drawPlan"]["events"]:
                if event["kind"] == "hold":
                    if run_start is None:
                        run_start = event["startFrame"]
                        run_ids = []
                    run_end = event["endFrame"]
                    run_ids.append(event["id"])
                    continue
                if run_start is not None and run_end - run_start > passive_limit:
                    raise ValueError(
                        f"{panel['id']}: consecutive narrated holds {run_ids} span "
                        f"{run_end-run_start} frames, above maxPassiveNarrationFrames={passive_limit}"
                    )
                run_start = run_end = None
                run_ids = []
            if run_start is not None and run_end - run_start > passive_limit:
                raise ValueError(
                    f"{panel['id']}: consecutive narrated holds {run_ids} span "
                    f"{run_end-run_start} frames, above maxPassiveNarrationFrames={passive_limit}"
                )

    for item in timeline or []:
        if item.get("timingBasis") not in ("alignedPause", "visualHold"):
            continue
        bound = set(item.get("motionPlanIds", [])) & active_ids
        if bound:
            raise ValueError(
                f"timeline {item.get('id', '<unknown>')}: silent intervals cannot bind active events {sorted(bound)}"
            )

    for cue_id, (start, end) in cue_map.items():
        merged = []
        for a, b in sorted(coverage[cue_id]):
            if merged and a <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(merged[-1][1], b))
            else:
                merged.append((a, b))
        if merged != [(start, end)]:
            raise ValueError(
                f"caption {cue_id}: narrated frames [{start},{end}) require complete draw/annotate/point/hold coverage; "
                f"got {merged}"
            )


def finite(value, name, minimum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name}: expected finite number")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name}: must be >= {minimum}")
    return value


def uses_source_visual_profile(manifest):
    profile = manifest.get("channelVisualProfile")
    return isinstance(profile, dict) and (profile.get("id"), profile.get("version")) in SOURCE_VISUAL_PROFILES


def validate_channel_visual_profile(manifest):
    profile = manifest.get("channelVisualProfile")
    if not isinstance(profile, dict):
        raise ValueError("production manifest requires channelVisualProfile")
    if (profile.get("id"), profile.get("version")) not in SUPPORTED_VISUAL_PROFILES:
        expected = ", ".join(f"{name} version {version}" for name, version in sorted(SUPPORTED_VISUAL_PROFILES))
        raise ValueError(f"channelVisualProfile must match one of: {expected}")
    if manifest.get("visualMedium") != VISUAL_MEDIUM:
        raise ValueError(f"visualMedium must be {VISUAL_MEDIUM}")
    grammar = manifest.get("referenceGrammar")
    if not isinstance(grammar, dict) or grammar.get("mode") != REFERENCE_GRAMMAR_MODE:
        raise ValueError(f"referenceGrammar.mode must be {REFERENCE_GRAMMAR_MODE}")


def validate_fixed_cta(manifest, required=True):
    cta = manifest.get("fixedCta")
    if cta is None and not required:
        return
    if not isinstance(cta, dict):
        raise ValueError("fixedCta requires the selected two-line text and channel style")
    minimum = cta.get("minDurationFrames")
    if type(minimum) is not int or minimum not in (30, 60):
        raise ValueError("fixedCta.minDurationFrames must be 30 (new) or 60 (legacy)")
    expected = {**FIXED_CTA, "minDurationFrames": minimum}
    version = manifest.get("productionChoicesVersion")
    if version is None:
        if cta not in (expected, {**expected, "lines": PREVIOUS_DEFAULT_CTA_LINES}):
            raise ValueError("fixedCta must use the exact channel CTA text, font, colors, center and duration")
    else:
        if type(version) is not int or version != 1:
            raise ValueError("productionChoicesVersion must be 1")
        validate_cta_lines(cta.get("lines"))
        if {k: v for k, v in cta.items() if k != "lines"} != {k: v for k, v in expected.items() if k != "lines"}:
            raise ValueError("fixedCta must retain the channel font, colors, center and duration")
    panels = manifest.get("comicPanels", [])
    matches = [panel for panel in panels if panel.get("staticKind") == "fixed-cta"]
    if len(matches) != 1:
        raise ValueError("production manifest requires exactly one fixed-cta panel")
    panel = matches[0]
    if panel is not panels[-1] or panel.get("presentation") != "static":
        raise ValueError("fixed-cta must be the final static panel")
    if "file" in panel:
        raise ValueError("fixed-cta is rendered deterministically and must not provide file")
    if panel["endFrame"] - panel["startFrame"] < minimum:
        raise ValueError(f"fixed-cta duration is shorter than {minimum} frames")
    if panel.get("semanticCueIds"):
        raise ValueError("fixed-cta must not bind narration cues")


def validate_voice_before_cta(manifest, root, fps):
    """Ensure the CTA starts after every sample in the confirmed WAV."""
    mapping_path = root / "audio" / "配乐音频映射.json"
    if not mapping_path.exists():
        return
    mapping = json.loads(mapping_path.read_text())
    voice = mapping.get("voice")
    if not isinstance(voice, dict):
        raise ValueError("audio mapping requires voice")
    if voice.get("gainDb") != VOICE_GAIN_DB:
        raise ValueError(f"voice.gainDb must equal fixed channel value {VOICE_GAIN_DB}")
    for cue in mapping.get("bgm", []):
        if cue.get("gainDb") != BGM_GAIN_DB or cue.get("narrationDuckingDb") != BGM_NARRATION_DUCKING_DB:
            raise ValueError(
                f"BGM gain must be {BGM_GAIN_DB} dB with narration ducking "
                f"{BGM_NARRATION_DUCKING_DB} dB"
            )
    sound_effects = mapping.get("soundEffects", [])
    if not isinstance(sound_effects, list):
        raise ValueError("audio mapping soundEffects must be a list")
    for cue in sound_effects:
        if cue.get("gainDb") != SFX_GAIN_DB or cue.get("narrationDuckingDb") != SFX_NARRATION_DUCKING_DB:
            raise ValueError(
                f"sound effect gain must be {SFX_GAIN_DB} dB with narration ducking "
                f"{SFX_NARRATION_DUCKING_DB} dB"
            )
    voice_file = resolve(root, voice.get("file"))
    try:
        with wave.open(str(voice_file), "rb") as stream:
            required_end = math.ceil(stream.getnframes() * fps / stream.getframerate())
    except (wave.Error, EOFError) as error:
        raise ValueError("confirmed narration must be a readable PCM WAV") from error
    mapped_end = integer(voice.get("endFrame"), "voice.endFrame", 1)
    if mapped_end < required_end:
        raise ValueError(
            f"voice.endFrame {mapped_end} cuts off narration WAV ending at frame {required_end}"
        )
    cta = next((panel for panel in manifest.get("comicPanels", [])
                if panel.get("staticKind") == "fixed-cta"), None)
    if cta is not None and cta["startFrame"] < mapped_end:
        raise ValueError("fixed-cta starts before the confirmed narration WAV ends")


def validate_tool(tool, root, canonical=False):
    if "label" in tool:
        raise ValueError("drawingTool.label is obsolete: use an RGBA PNG and remove label")
    runtime_path = resolve(root, tool["file"])
    with Image.open(runtime_path) as image:
        if image.format != "PNG" or image.mode != "RGBA" or image.getextrema()[3][0] == 255 or image.getextrema()[3][1] == 0:
            raise ValueError("drawingTool requires RGBA with visible pixels and transparency")
        if list(image.size) != tool["sourceSize"]:
            raise ValueError("drawingTool.sourceSize differs from actual image")
    w, h = tool["sourceSize"]
    x, y = tool["tipAnchor"]
    if not (0 <= finite(x, "tipAnchor.x") < w and 0 <= finite(y, "tipAnchor.y") < h):
        raise ValueError("tip anchor outside untrimmed source image")
    if finite(tool["displayWidth"], "displayWidth", 1) > 1080:
        raise ValueError("drawingTool wider than output canvas")
    if finite(tool.get("rotationDeg", 0), "rotationDeg") != 0:
        raise ValueError("drawingTool.rotationDeg must remain 0; the fixed hand cannot rotate")
    if not canonical:
        return
    if tool["file"] != DRAWING_TOOL_STORY_FILE:
        raise ValueError(f"drawingTool.file must be {DRAWING_TOOL_STORY_FILE}")
    asset_id = tool.get("assetId")
    digest = tool.get("assetSha256")
    configured_source = tool.get("canonicalSourceFile")
    if asset_id == DRAWING_TOOL_ASSET_ID:
        expected = {
            "assetSha256": DRAWING_TOOL_SHA256,
            "sourceSize": DRAWING_TOOL_SIZE,
            "tipAnchor": DRAWING_TOOL_TIP_ANCHOR,
        }
        for field, value in expected.items():
            if tool.get(field) != value:
                raise ValueError(f"drawingTool.{field} must equal the bundled asset value {value!r}")
        canonical_path = CANONICAL_DRAWING_TOOL
        if configured_source and resolve(root, configured_source).resolve() != canonical_path:
            raise ValueError("Use a new drawingTool.assetId for a custom source")
    else:
        if not isinstance(asset_id, str) or not asset_id.strip() or not configured_source:
            raise ValueError("Custom drawingTool requires assetId and canonicalSourceFile")
        canonical_path = resolve(root, configured_source)
    if not canonical_path.is_file():
        raise ValueError(f"Canonical drawing tool is missing: {canonical_path}")
    if sha256_file(canonical_path) != digest:
        raise ValueError("drawingTool.assetSha256 must match the canonical PNG")
    if sha256_file(runtime_path) != digest:
        raise ValueError("Story drawing tool must be a byte-for-byte copy of the canonical asset")


def validate_panel(panel, width, height, teaching_plan_version=None):
    start = integer(panel["startFrame"], "startFrame")
    end = integer(panel["endFrame"], "endFrame")
    minimum = FIXED_CTA["minDurationFrames"] if (
        panel.get("presentation") == "static" and panel.get("staticKind") == "fixed-cta"
    ) else 60
    if end - start < minimum:
        raise ValueError(f"{panel['id']}: page must last at least {minimum} frames")
    mode = panel["presentation"]
    if mode not in ("static", "draw-on"):
        raise ValueError("unknown presentation")
    if "openingCamera" in panel or "cameraMoves" in panel:
        raise ValueError("draw-on canvas must remain fixed; only the drawing hand may move")
    if mode == "static":
        static_kind = panel.get("staticKind")
        if static_kind == "fixed-cta":
            if "file" in panel:
                raise ValueError("fixed-cta must not provide file")
        elif static_kind == "image":
            if not panel.get("file"):
                raise ValueError("static image panel requires file")
        else:
            raise ValueError("static panel requires staticKind=image or fixed-cta")
        return []
    cues = panel.get("semanticCueIds", [])
    if not isinstance(cues, list) or not cues or any(not isinstance(cue, str) or not cue for cue in cues):
        raise ValueError("draw-on panel requires semanticCueIds")
    plan = panel["drawPlan"]
    duration = end - start
    complete = integer(plan["completeFrame"], "completeFrame", 1)
    if duration - complete < 30:
        raise ValueError("complete page must hold for at least 30 frames within duration")
    return validate_cumulative(panel, width, height, teaching_plan_version)


def pure_background(plan, root, width, height):
    pixels = np.full((height, width, 3), rgb(plan["baseColor"]), np.uint8)
    if plan.get("baseFile"):
        with Image.open(resolve(root, plan["baseFile"])) as base:
            if base.size != (width, height):
                raise ValueError("baseFile must match canvas")
            if not np.array_equal(np.array(base.convert("RGB")), pixels):
                raise ValueError("baseFile must be a uniform image matching baseColor; draw content in regions")
    return pixels


def validate_manifest(manifest, root, production=True):
    version = manifest["schemaVersion"]
    if version != 7:
        raise ValueError("schemaVersion must be 7; provide explicit ink/accent masks and ink-first events")
    drawing_order_version = manifest.get('drawingOrderVersion', 1)
    if type(drawing_order_version) is not int or drawing_order_version not in (1, 2):
        raise ValueError('drawingOrderVersion must be 1 or 2; existing stories are not migrated')
    if drawing_order_version == 2:
        for panel in manifest['comicPanels']:
            if panel['presentation'] == 'draw-on':
                for region in panel['drawPlan']['regions']:
                    data = json.loads(resolve(root, region['orderedSourceFile']).read_text())
                    if data.get('schemaVersion') != 2:
                        raise ValueError('drawingOrderVersion=2 requires ordered-source.schemaVersion=2 for every object')
    canvas = manifest.get("canvas", {"width": 1080, "height": 1920, "fps": 30})
    w, h = integer(canvas["width"], "width", 2), integer(canvas["height"], "height", 2)
    if canvas["fps"] != 30 or w % 2 or h % 2:
        raise ValueError("requires 30 fps and even output dimensions")
    if production and (w, h) != (1080, 1920):
        raise ValueError("production canvas must be 1080x1920")
    from story_title import validate_header_title
    validate_header_title(manifest, root)
    if production:
        validate_channel_visual_profile(manifest)
        from production_choices import validate_manifest_choices
        validate_manifest_choices(manifest, root)
        validate_fixed_cta(manifest)
        validate_voice_before_cta(manifest, root, canvas["fps"])
    elif "fixedCta" in manifest:
        validate_fixed_cta(manifest, required=False)
    if "sourceAssets" in manifest:
        validate_source_assets(manifest, root, write_outputs=False)
    grid_source_paths = {
        resolve(root, asset["file"]).resolve()
        for asset in manifest.get("sourceAssets", [])
        if asset.get("mode") == "grid"
    }
    requires_draw = any(panel.get("presentation") == "draw-on" for panel in manifest.get("comicPanels", []))
    captions, timeline = load_production_documents(root, required=production and requires_draw)
    narration_source = None
    if captions is not None:
        narration_source = validate_caption_document(captions, root)
        if production:
            for cue in captions["cues"]:
                if cue.get("y") != PRODUCTION_CAPTION_BOTTOM_Y:
                    raise ValueError(
                        f"caption {cue.get('id')}: visible bottom must be fixed at "
                        f"y={PRODUCTION_CAPTION_BOTTOM_Y} (500px from the bottom)"
                    )
    validate_semantic_windows(manifest, captions, timeline)
    from teaching_plan import validate_teaching_plan
    character_document = None
    if manifest.get("teachingPlanVersion") in (2, 3):
        character_path = resolve(root, "captions/字词时间轴.json") if captions else None
        if character_path is None or not character_path.is_file():
            raise ValueError("teachingPlanVersion>=2 requires the character timeline")
        if resolve(root, captions.get("characterTimelineFile", "captions/字词时间轴.json")) != character_path:
            raise ValueError("teachingPlanVersion>=2 must use the same canonical character timeline as captions")
        try:
            character_document = json.loads(character_path.read_text())
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError("teachingPlanVersion>=2 character timeline is unreadable") from exc
    validate_teaching_plan(manifest, captions, narration_source, character_document)
    if manifest.get("teachingPlanVersion") == 3:
        for panel in manifest['comicPanels']:
            if panel['presentation'] == 'draw-on' and not any(e.get('revealMode') == 'source' for e in panel['drawPlan']['events']):
                raise ValueError('teachingPlanVersion=3 requires source mode and ordered glyphs')
    previous, ids, output_paths, input_paths = None, set(), set(), set()
    draw_targets = {}
    for asset in manifest.get("sourceAssets", []):
        input_paths.add(resolve(root, asset["file"]).resolve())
        for cell in asset["cells"]:
            input_paths.add(resolve(root, cell["contentMaskFile"]).resolve())
            crop_size = tuple(cell["cropRect"][2:])
            for field in ("outputFile", "outputMaskFile"):
                prepared_path = resolve(root, cell[field])
                input_paths.add(prepared_path.resolve())
                with Image.open(prepared_path) as prepared:
                    if prepared.size != crop_size:
                        raise ValueError(f"{cell['id']}: {field} differs from cropRect size")
    has_draw = False
    for panel in manifest["comicPanels"]:
        if panel["id"] in ids:
            raise ValueError("duplicate panel ID")
        ids.add(panel["id"])
        validate_panel(panel, w, h, manifest.get("teachingPlanVersion"))
        if previous is not None and panel["startFrame"] != previous:
            raise ValueError("page intervals must be contiguous and ordered")
        if previous is None and panel["startFrame"] != 0:
            raise ValueError("first page must start at frame 0")
        previous = panel["endFrame"]
        if panel["presentation"] == "static" and panel.get("staticKind") == "fixed-cta":
            continue
        image_path = resolve(root, panel["file"])
        input_paths.add(image_path.resolve())
        if panel["presentation"] == "draw-on" and image_path.resolve() in grid_source_paths:
            raise ValueError(f"{panel['id']}: a source asset grid cannot be used directly as a draw-on panel")
        with Image.open(image_path) as image:
            if panel["presentation"] == "draw-on" and image.size != (w, h):
                raise ValueError("draw-on source must match canvas; prepare layout before annotation")
        if panel["presentation"] == "draw-on":
            has_draw = True
            plan = panel["drawPlan"]
            if production and plan.get("baseColor") != "#E8DFCF":
                raise ValueError("production draw-on baseColor must match the fixed channel paper: #E8DFCF")
            if plan.get("baseFile"):
                base_path = resolve(root, plan["baseFile"])
                input_paths.add(base_path.resolve())
                pure_background(plan, root, w, h)
            with Image.open(image_path) as image:
                sources = region_sources(np.array(image.convert("RGB")), plan, root, w, h)
            masks = owned_masks(plan["regions"], w, h)
            uses_source_profile = uses_source_visual_profile(manifest)
            if not uses_source_profile and (any(r.get("sourceToneMaskFile") or r.get("orderedSourceFile") for r in plan["regions"]) or any(e.get("revealMode") == "source" for e in plan["events"])):
                raise ValueError("source mode requires channelVisualProfile v3 through v5")
            for region, mask in zip(plan["regions"], masks):
                draw_targets[(panel["id"], region["id"])] = region.get("semanticObjectId")
                _, ink, accent = sources[region["id"]]
                if not np.any(ink & mask):
                    raise ValueError(f"{region['id']}: object requires drawable ink pixels")
                for field in ("sourceFile", "inkMaskFile", "accentMaskFile", "sourceToneMaskFile", "orderedSourceFile"):
                    if region.get(field):
                        region_input = resolve(root, region[field]).resolve()
                        if field == "sourceFile" and region_input in grid_source_paths:
                            raise ValueError(
                                f"{panel['id']}/{region['id']}: a source asset grid cannot be used directly as sourceFile"
                            )
                        input_paths.add(region_input)
            for event in plan["events"]:
                if event["kind"] == "reveal" and event["revealMode"] == "fill":
                    index = next(i for i, r in enumerate(plan["regions"]) if r["id"] == event["targetIds"][0])
                    _, _, accent = sources[event["targetIds"][0]]
                    if not np.any(accent & masks[index]):
                        raise ValueError("fill event has no accent pixels; omit the event")
            for field in ("inkMaskFile", "accentMaskFile", "sourceToneMaskFile"):
                if plan.get(field):
                    input_paths.add(resolve(root, plan[field]).resolve())
            font_path = manifest.get("annotationFontFile")
            if uses_source_profile:
                from ordered_text import prepare_v3_annotations
                import sys
                prepared = prepare_v3_annotations(plan, w, h, resolve(root, font_path) if font_path else None, root, sys.modules[__name__], manifest.get("teachingPlanVersion"))
            else:
                prepared = prepare_annotations(plan, w, h, resolve(root, font_path) if font_path else None)
            if uses_source_profile:
                for annotation in plan['annotations']:
                    if annotation['kind'] == 'text':
                        ordered_path = resolve(root, annotation['orderedStrokeFile'])
                        input_paths.add(ordered_path.resolve())
                        for char in json.loads(ordered_path.read_text())['characters']:
                            input_paths.add(resolve(root, char['source']).resolve())
            if production:
                validate_main_content_horizontal_safe_area(panel, sources, masks, prepared, w)
            if manifest.get("teachingPlanVersion") == 3:
                from ordered_text import validate_guide_prediction
                validate_guide_prediction(panel, prepared, character_document, captions["fps"])
            from story_title import validate_header_content_clearance
            validate_header_content_clearance(manifest, sources, masks, prepared)
            validate_annotation_clearance(panel, sources, masks, prepared)
            validate_leaders(panel, sources, masks, prepared)
            validate_strict_layout(panel, sources, masks, prepared)
            validate_point_paths(panel, sources, masks, prepared, w)
            validate_caption_clearance(panel, sources, masks, prepared, captions, w, h)
            if uses_source_profile:
                validate_v3_geometry(panel, sources, masks, prepared, root, w, h)
            if any(a["kind"] == "text" for a in plan["annotations"]):
                input_paths.add(resolve(root, font_path).resolve())
            for name in panel["drawOutputs"].values():
                output = resolve(root, name).resolve()
                if output in output_paths:
                    raise ValueError("duplicate derived output path")
                output_paths.add(output)
    if uses_source_visual_profile(manifest):
        validate_opening_states(manifest, captions)
    if not ids:
        raise ValueError("comicPanels is empty")
    mapped_targets = set()
    for asset in manifest.get("sourceAssets", []):
        for cell in asset["cells"]:
            target = (cell["targetPanelId"], cell["targetRegionId"])
            if target not in draw_targets:
                raise ValueError(
                    f"{cell['id']}: targetPanelId/targetRegionId must reference a draw-on region"
                )
            if target in mapped_targets:
                raise ValueError(f"{cell['id']}: source asset target region is mapped more than once")
            mapped_targets.add(target)
            if draw_targets[target] != cell["semanticObjectId"]:
                raise ValueError(f"{cell['id']}: semanticObjectId must match its target draw-on region")
    if has_draw:
        validate_tool(manifest["drawingTool"], root, canonical=production)
        input_paths.add(resolve(root, manifest["drawingTool"]["file"]).resolve())
    if output_paths & input_paths:
        raise ValueError("derived output would overwrite an input")
    return w, h


def load_source_masks(plan, root, width, height):
    def read(name):
        with Image.open(resolve(root, name)) as image:
            if image.mode != "L" or image.size != (width, height):
                raise ValueError("source mask requires exact-size grayscale PNG")
            values = np.array(image)
            if not np.all((values == 0) | (values == 255)):
                raise ValueError("source masks must be binary 0/255")
            return values > 0
    if not plan.get("inkMaskFile"):
        raise ValueError("inkMaskFile is required; do not infer strokes from detailed paintings")
    ink = read(plan["inkMaskFile"])
    if plan.get("sourceToneMaskFile") and plan.get("accentMaskFile"):
        raise ValueError("sourceToneMaskFile replaces accentMaskFile; do not mix modes")
    color_file = plan.get("sourceToneMaskFile") or plan.get("accentMaskFile")
    accent = read(color_file) if color_file else np.zeros_like(ink)
    if not ink.any() or np.any(ink & accent):
        raise ValueError("ink mask must be nonempty and disjoint from accent mask")
    return ink, accent


def grid_strokes(mask, step):
    """Serpentine occupied cells; anchors stay on allowed pixels, including edges."""
    ys, xs = np.where(mask)
    if not len(xs):
        return []
    strokes = []
    for row, y in enumerate(range(int(ys.min()), int(ys.max()) + 1, step)):
        points = []
        for x in range(int(xs.min()), int(xs.max()) + 1, step):
            yy, xx = np.where(mask[y:y+step, x:x+step])
            if not len(xx):
                continue
            nearest = np.argmin((xx - step/2)**2 + (yy - step/2)**2)
            points.append((int(x + xx[nearest]), int(y + yy[nearest])))
        if row % 2:
            points.reverse()
        # Split holes rather than drawing bridges across unowned content.
        current = []
        for point in points:
            if current and math.dist(current[-1], point) > step * 2:
                strokes.append(current)
                current = []
            current.append(point)
        if current:
            strokes.append(current)
    return strokes


def ink_strokes(mask, mode):
    if mode == "skeleton" and mask.any():
        skeleton = _zhang_suen_skeleton(mask)
        strokes = trace_8connected(skeleton, min_points=2)
        if strokes:
            smoothed = [
                _resample_stroke_points(_chaikin_smooth(stroke, 1), 2.5)
                for stroke in strokes
            ]
            # Complete one spatially isolated object before moving to the next.
            # A single global nearest-endpoint walk can otherwise hop between
            # unrelated ImageGen stickers, which looks like an unfinished
            # drawing followed by a random jump.
            return _group_skeleton_strokes(mask, smoothed)
    return grid_strokes(mask, 4)


def _group_skeleton_strokes(mask, strokes):
    """Order skeleton strokes by isolated object, then by local continuity."""
    if not strokes:
        return []
    # ImageGen line art has small gaps inside one object but large gutters
    # between semantic stickers.  A 31px bridge joins the former without
    # merging the authored separated groups.
    kernel = np.ones((31, 31), np.uint8)
    _, labels = cv2.connectedComponents(cv2.dilate(mask.astype(np.uint8), kernel), 8)
    groups = {}
    for stroke in strokes:
        votes = []
        for x, y in stroke:
            ix, iy = int(round(x)), int(round(y))
            if 0 <= iy < labels.shape[0] and 0 <= ix < labels.shape[1]:
                label = int(labels[iy, ix])
                if label:
                    votes.append(label)
        label = max(set(votes), key=votes.count) if votes else 0
        groups.setdefault(label, []).append(stroke)
    def group_key(item):
        strokes_for_group = item[1]
        points = [point for stroke in strokes_for_group for point in stroke]
        return (min(point[1] for point in points), min(point[0] for point in points), item[0])
    ordered = []
    for _, group in sorted(groups.items(), key=group_key):
        ordered.extend(_order_skeleton_strokes(group))
    return ordered


def path_events(strokes, spacing=3):
    """(x,y,penDown) samples. Explicit lifts never reveal pixels."""
    events, previous = [], None
    for stroke in strokes:
        if not stroke:
            continue
        if previous is not None:
            target = stroke[0]
            lift_count = max(1, math.ceil(math.dist(previous, target) / spacing))
            for t in np.linspace(0, 1, lift_count + 1)[1:]:
                events.append((previous[0]*(1-t)+target[0]*t,
                               previous[1]*(1-t)+target[1]*t, False))
        events.append((*stroke[0], True))
        for a, b in zip(stroke, stroke[1:]):
            count = max(1, math.ceil(math.dist(a, b)/spacing))
            events.extend((a[0]+(b[0]-a[0])*i/count,
                           a[1]+(b[1]-a[1])*i/count, True) for i in range(1, count+1))
        previous = stroke[-1]
    return events


def covered_ink_strokes(mask, radius, spacing=3):
    """Trace the real ink, then trace only residual pixels; never fill grid cells."""
    strokes = ink_strokes(mask, "skeleton")
    covered = np.zeros(mask.shape, np.uint8)
    traced = np.zeros((*mask.shape, 3), np.uint8)
    white = np.full_like(traced, 255)
    def mark(paths):
        previous = None
        for x, y, down in path_events(paths, spacing=spacing):
            if not down:
                previous = None
                continue
            a = previous or (x, y)
            reveal_ink_segment(traced, white, mask, a, (x, y), radius)
            previous = (x, y)
        covered[...] = traced[:, :, 0]
    mark(strokes)
    while True:
        residual = mask & (covered == 0)
        if not residual.any():
            break
        extra = ink_strokes(residual, "skeleton")
        if not extra:
            raise ValueError("untraceable ink mask")
        before = np.count_nonzero(covered)
        strokes.extend(extra)
        mark(extra)
        if np.count_nonzero(covered) == before:
            raise ValueError("ink coverage made no progress")
    return strokes


def reveal_ink_segment(canvas, source, allowed, a, b, radius):
    """Continuous segment clipped to authored ink, following the upstream renderer."""
    h, w = allowed.shape
    x0 = max(0, math.floor(min(a[0], b[0]))-radius-1)
    y0 = max(0, math.floor(min(a[1], b[1]))-radius-1)
    x1 = min(w, math.ceil(max(a[0], b[0]))+radius+2)
    y1 = min(h, math.ceil(max(a[1], b[1]))+radius+2)
    segment = np.zeros((y1-y0, x1-x0), np.uint8)
    cv2.line(segment, (round(a[0])-x0, round(a[1])-y0),
             (round(b[0])-x0, round(b[1])-y0), 255, radius*2+1, cv2.LINE_AA)
    selected = (segment > 0) & allowed[y0:y1, x0:x1]
    canvas[y0:y1, x0:x1][selected] = source[y0:y1, x0:x1][selected]


def stamp(canvas, source, allowed, point, radius, ink=None):
    """Local ROI only. Color brush has a solid core and a feathered outer edge."""
    x, y = (int(round(v)) for v in point)
    h, w = allowed.shape
    x0, x1, y0, y1 = max(0, x-radius), min(w, x+radius+1), max(0, y-radius), min(h, y+radius+1)
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.ogrid[y0:y1, x0:x1]
    distance = np.sqrt((xx-x)**2 + (yy-y)**2)
    permit = allowed[y0:y1, x0:x1]
    dst, src = canvas[y0:y1, x0:x1], source[y0:y1, x0:x1]
    if ink is not None:
        reveal = (distance <= radius) & permit & ink[y0:y1, x0:x1]
        dst[reveal] = src[reveal]
    else:
        alpha = np.clip((radius-distance)/(radius/2), 0, 1) * permit
        mixed = np.rint(dst*(1-alpha[..., None]) + src*alpha[..., None]).astype(np.uint8)
        dst[...] = mixed


def rgb(value):
    if not isinstance(value, str) or len(value) != 7 or not value.startswith("#"):
        raise ValueError("color must be #RRGGBB")
    try:
        return tuple(int(value[i:i+2], 16) for i in (1, 3, 5))
    except ValueError as exc:
        raise ValueError("invalid color") from exc


def points_in_canvas(points, width, height, minimum=1):
    if not isinstance(points, list) or len(points) < minimum:
        raise ValueError("path has too few points")
    for point in points:
        if not isinstance(point, list) or len(point) != 2:
            raise ValueError("path points must be [x,y]")
        x, y = (finite(v, "path coordinate", 0) for v in point)
        if x >= width or y >= height:
            raise ValueError("path point outside canvas")


def annotation_strokes(annotation):
    points = annotation["points"]
    strokes = [points + [points[0]] if annotation.get("closed") else points]
    if annotation.get("arrow"):
        a, b = points[-2:]
        length = math.dist(a, b)
        if not length:
            raise ValueError("arrow needs a nonzero final segment")
        size = max(8, annotation["width"] * 3)
        dx, dy = (b[0]-a[0])/length, (b[1]-a[1])/length
        strokes.append([(b[0]-size*dx-size*.5*dy, b[1]-size*dy+size*.5*dx),
                        b, (b[0]-size*dx+size*.5*dy, b[1]-size*dy-size*.5*dx)])
    return strokes


def validate_layout_policy_structure(panel, width):
    """Validate object identity, authored order and declared overlap exceptions."""
    plan = panel["drawPlan"]
    policy = plan.get("layoutPolicy")
    if policy is None:
        return
    if not isinstance(policy, dict):
        raise ValueError(f"{panel['id']}: layoutPolicy must be an object")
    clearance = integer(policy.get("objectClearancePx"), "objectClearancePx",
                        scaled(OBJECT_CLEARANCE_PX, width))
    integer(policy.get("complexOutlineTargetPx"), "complexOutlineTargetPx",
            max(clearance, scaled(COMPLEX_OUTLINE_TARGET_PX, width)))
    object_ids = []
    region_objects = {}
    for region in plan["regions"]:
        object_id = region.get("semanticObjectId")
        if not isinstance(object_id, str) or not object_id:
            raise ValueError(f"{panel['id']}/{region['id']}: semanticObjectId is required by layoutPolicy")
        region_objects[region["id"]] = object_id
        if object_id not in object_ids:
            object_ids.append(object_id)
    order = policy.get("objectOrder")
    if not isinstance(order, list) or len(order) != len(set(order)) or set(order) != set(object_ids):
        raise ValueError(f"{panel['id']}: objectOrder must list every semanticObjectId exactly once")
    exceptions = policy.get("overlapExceptions", [])
    if not isinstance(exceptions, list):
        raise ValueError(f"{panel['id']}: overlapExceptions must be a list")
    pairs = set()
    for exception in exceptions:
        ids = exception.get("objectIds") if isinstance(exception, dict) else None
        if (not isinstance(ids, list) or len(ids) != 2 or ids[0] == ids[1]
                or any(item not in object_ids for item in ids)):
            raise ValueError(f"{panel['id']}: overlap exception requires two known objects")
        pair = frozenset(ids)
        if pair in pairs:
            raise ValueError(f"{panel['id']}: duplicate overlap exception")
        pairs.add(pair)
        if exception.get("type") not in ("contact", "holding", "occlusion"):
            raise ValueError(f"{panel['id']}: overlap exception type must be contact, holding or occlusion")
        if not isinstance(exception.get("reason"), str) or not exception["reason"].strip():
            raise ValueError(f"{panel['id']}: overlap exception requires a factual reason")
    revealed_order, current = [], None
    for event in plan["events"]:
        if event.get("kind") != "reveal":
            continue
        object_id = region_objects.get(event["targetIds"][0])
        if object_id != current:
            if object_id in revealed_order:
                raise ValueError(
                    f"{panel['id']}: cannot return to semantic object {object_id} after drawing another object"
                )
            expected = order[len(revealed_order)] if len(revealed_order) < len(order) else None
            if object_id != expected:
                raise ValueError(f"{panel['id']}: reveal order must follow objectOrder; expected {expected}")
            revealed_order.append(object_id)
            current = object_id
    if revealed_order != order:
        raise ValueError(f"{panel['id']}: every semantic object must have one contiguous reveal block")


def validate_cumulative(panel, width, height, teaching_plan_version=None):
    plan = panel["drawPlan"]
    short_transition_limit(plan)
    duration = panel["endFrame"] - panel["startFrame"]
    rgb(plan["baseColor"])
    integer(plan.get("brushRadius", 24), "brushRadius", 2)
    integer(plan.get("inkRadius", 4), "inkRadius", 1)
    if plan.get("inkPath", "skeleton") != "skeleton":
        raise ValueError("inkPath must be skeleton for continuous strokes")
    if "events" not in plan or not plan["events"]:
        raise ValueError("cumulative plan requires events")
    regions, annotations = plan["regions"], plan["annotations"]
    if any(annotation.get("kind") == "text" for annotation in annotations):
        minimum_clearance = scaled(TEXT_CLEARANCE_PX, width)
        if "textClearancePx" not in plan:
            raise ValueError(f"textClearancePx is required for knowledge text and must be >= {minimum_clearance}")
        integer(plan["textClearancePx"], "textClearancePx", minimum_clearance)
    definitions = regions + annotations
    ids = [item["id"] for item in definitions]
    if any(not isinstance(i, str) or not i for i in ids) or len(ids) != len(set(ids)):
        raise ValueError("region and annotation IDs must be nonempty and unique")
    region_ids = {r["id"] for r in regions}
    annotation_map = {a["id"]: a for a in annotations}
    masks = owned_masks(regions, width, height)
    if any(not mask.any() for mask in masks):
        raise ValueError("cumulative region has no owned pixels")
    for annotation in annotations:
        if annotation.get("role") == "leader" or "bindsTextId" in annotation:
            text_id = annotation.get("bindsTextId", "<missing>")
            context = f"{panel['id']}/leader={annotation['id']}/text={text_id}"
            if "bindsTextId" not in annotation:
                raise ValueError(f"{context}: text leader requires bindsTextId")
            if annotation["kind"] != "path" or annotation.get("closed"):
                raise ValueError(f"{context}: leader must be an open path")
            if not isinstance(text_id, str) or text_id == annotation["id"] or text_id not in annotation_map or annotation_map[text_id]["kind"] != "text":
                raise ValueError(f"{context}: bindsTextId must reference another text annotation")
            subjects = annotation.get("subjectIds")
            if not isinstance(subjects, list) or not subjects or any(s not in region_ids for s in subjects) or set(subjects) != set(annotation_map[text_id].get("subjectIds", [])):
                raise ValueError(f"{context}: leader and text must reference the same objects")
        subjects = annotation.get("subjectIds")
        standalone = annotation.get("standalone", False)
        if type(standalone) is not bool:
            raise ValueError("standalone must be a boolean")
        if standalone:
            if annotation.get("kind") != "text" or subjects != [] or annotation.get("anchorSubjectId") is not None or annotation.get("bindsTextId") is not None:
                raise ValueError("standalone text must have empty subjectIds and no illustration anchor or leader")
        elif not isinstance(subjects, list) or not subjects or any(s not in ids for s in subjects):
            raise ValueError("annotation must refer to known subjectIds")
        if not isinstance(annotation.get("meaning"), str) or not annotation["meaning"].strip():
            raise ValueError("annotation needs its explanatory meaning")
        rgb(annotation["color"])
        kind = annotation["kind"]
        if kind == "path":
            points_in_canvas(annotation["points"], width, height, 2)
            integer(annotation["width"], "path width", 1)
            if annotation.get("arrow") and annotation.get("closed"):
                raise ValueError("closed annotation cannot also be an arrow")
            margin = math.ceil(annotation["width"] / 2)
            for stroke in annotation_strokes(annotation):
                if any(not (margin <= x < width-margin and margin <= y < height-margin)
                       for x, y in stroke):
                    raise ValueError("annotation stroke or arrowhead outside canvas")
        elif kind == "text":
            if annotation.get("revealStyle", "draw") != "draw":
                raise ValueError("text revealStyle must be draw; appear is not allowed for knowledge text")
            shape_mask({"rect": annotation["rect"]}, width, height)
            integer(annotation["fontSize"], "fontSize", 1)
            integer(annotation["strokeWidth"], "strokeWidth", 0)
            rgb(annotation["strokeColor"])
            if not isinstance(annotation["text"], str) or not annotation["text"].strip() or any(
                    c in annotation["text"] for c in "\n\r\t"):
                raise ValueError("annotation text must be a nonempty single line")
        else:
            raise ValueError("annotation kind must be path or text")
    previous, event_ids, visible, revealed = 0, set(), set(), set()
    for event in plan["events"]:
        if not isinstance(event["id"], str) or not event["id"] or event["id"] in event_ids:
            raise ValueError("event ID must be nonempty and unique")
        event_ids.add(event["id"])
        kind = event["kind"]
        if kind not in ("reveal", "annotate", "point", "hold"):
            raise ValueError("unknown cumulative event kind")
        a, b = interval([event["startFrame"], event["endFrame"]], "event", duration,
                        minimum=1 if kind == "hold" else 2)
        if a < previous:
            raise ValueError("events must be chronological and nonoverlapping")
        previous = b
        cues = event.get("semanticCueIds")
        if (not isinstance(cues, list) or any(c not in panel["semanticCueIds"] for c in cues)
                or (not cues and kind != "hold")):
            raise ValueError("event semanticCueIds must reference this chapter")
        targets = event.get("targetIds")
        if not isinstance(targets, list) or len(targets) != len(set(targets)) or any(t not in ids for t in targets):
            raise ValueError("event has invalid targetIds")
        if kind in ("reveal", "annotate"):
            if len(targets) != 1 or b > plan["completeFrame"]:
                raise ValueError("drawing requires one target and must finish before completeFrame")
            target = targets[0]
            if (kind == "annotate" and annotation_map[target].get("kind") == "text"
                    and len(cues) != 1):
                anchor = annotation_map[target].get("speechAnchor", {})
                if teaching_plan_version not in (2, 3) or (teaching_plan_version == 2 and anchor.get("cueIds") != cues):
                    raise ValueError(
                        "knowledge text annotate must bind exactly one semantic cue; "
                        "version 2 cross-cue writing requires matching speechAnchor.cueIds; version 3 cites its actual preparation cues"
                    )
            if kind == "reveal":
                mode = event.get("revealMode")
                if target not in region_ids or mode not in ("ink", "fill", "source"):
                    raise ValueError("reveal requires a region and ink or fill mode")
                if (target, mode) in revealed or (target, "fill") in revealed or (target, "source") in revealed or (mode == "source" and any(t == target for t, _ in revealed)):
                    raise ValueError("region cannot be redrawn after fill or repeat a reveal phase")
                if mode == "fill" and (target, "ink") not in revealed:
                    raise ValueError("every object must have an ink event before fill")
                revealed.add((target, mode))
            else:
                if target not in annotation_map or target in visible:
                    raise ValueError("annotation must be introduced exactly once")
                if any(s not in visible for s in annotation_map[target]["subjectIds"]):
                    annotation = annotation_map[target]
                    context = f"{panel['id']}/leader={target}/text={annotation['bindsTextId']}: " if "bindsTextId" in annotation else ""
                    raise ValueError(context + "annotation subjects must already be visible; object ink must finish before leader")
            visible.add(target)
        elif any(t not in visible for t in targets) or (kind == "point" and not targets):
            raise ValueError("point or hold targets must already be visible")
        if kind == "point":
            reason = event.get("pointReason")
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError(
                    "point requires pointReason; use a hidden hold when no explicit reminder is needed"
                )
            points_in_canvas(event["points"], width, height)
    if any((target, "ink") not in revealed and (target, "source") not in revealed for target in region_ids):
        raise ValueError("every object requires an ink event; fill-only plans are rejected")
    if visible != set(ids):
        raise ValueError("every region and annotation must be introduced by an event")
    validate_layout_policy_structure(panel, width)
    outputs = panel["drawOutputs"]
    if not outputs.get("video") or not outputs.get("tipTrack"):
        raise ValueError("drawOutputs requires video and tipTrack")
    return masks


def prepare_annotations(plan, width, height, font_path):
    """Build independent RGBA annotation layers from paths and the real font."""
    prepared = {}
    cmap = None
    if any(a["kind"] == "text" for a in plan["annotations"]):
        if font_path is None:
            raise ValueError("text annotations require annotationFontFile")
        from fontTools.ttLib import TTFont
        with TTFont(font_path) as font:
            cmap = font.getBestCmap()
            if font['name'].getDebugName(6) != 'DFWaWaSC-W5':
                raise ValueError("annotationFontFile must be the real Wawati SC font")
    for annotation in plan["annotations"]:
        layer = Image.new("RGBA", (width, height))
        painter = ImageDraw.Draw(layer)
        if annotation["kind"] == "path":
            strokes = annotation_strokes(annotation)
            for stroke in strokes:
                painter.line([tuple(p) for p in stroke], fill=(*rgb(annotation["color"]), 255),
                             width=annotation["width"], joint="curve")
            radius = max(2, math.ceil(annotation["width"] / 2) + 1)
            events = path_events(strokes, spacing=1)
        else:
            text = annotation["text"]
            if any(ord(c) not in cmap for c in text):
                raise ValueError("annotation text has missing font glyphs")
            font = ImageFont.truetype(str(font_path), annotation["fontSize"])
            x, y, w, h = annotation["rect"]
            sw = annotation["strokeWidth"]
            bounds = painter.textbbox((0, 0), text, font=font, stroke_width=sw)
            if bounds[2]-bounds[0] > w or bounds[3]-bounds[1] > h:
                raise ValueError("annotation text and outline do not fit rect")
            origin = (x-bounds[0], y-bounds[1])
            painter.text(origin, text, font=font, fill=annotation["color"],
                         stroke_width=sw, stroke_fill=annotation["strokeColor"])
            mask = np.array(layer)[:, :, 3] > 0
            # Character order is deterministic; font outlines are not a claim
            # about calligraphic stroke order. Residual strokes cover thick glyphs.
            strokes = []
            for i in range(len(text)):
                left = x if i == 0 else round(origin[0] + font.getlength(text[:i]))
                right = x+w if i == len(text)-1 else round(origin[0] + font.getlength(text[:i+1]))
                glyph = mask.copy()
                glyph[:, :left] = False
                glyph[:, right:] = False
                if plan.get("annotationPathMode", "skeleton") == "grid":
                    strokes.extend(grid_strokes(glyph, 4))
                else:
                    strokes.extend(covered_ink_strokes(glyph, 3, spacing=1))
            radius = 3
            events = path_events(strokes, spacing=1)
        prepared[annotation["id"]] = (np.array(layer), events, radius)
    return prepared


def validate_annotation_clearance(panel, sources, masks, prepared):
    """Keep knowledge text in authored whitespace, clear of illustration pixels."""
    plan = panel["drawPlan"]
    object_pixels = np.zeros_like(masks[0], dtype=bool)
    for region, ownership in zip(plan["regions"], masks):
        _, ink, accent = sources[region["id"]]
        object_pixels |= (ink | accent) & ownership
    clearance = integer(plan.get("textClearancePx", scaled(TEXT_CLEARANCE_PX, masks[0].shape[1])),
                        "textClearancePx", 0)
    kernel = np.ones((clearance * 2 + 1, clearance * 2 + 1), np.uint8) if clearance else None
    for annotation in plan["annotations"]:
        if annotation["kind"] != "text":
            continue
        glyph = prepared[annotation["id"]][0][:, :, 3] > 0
        protected = cv2.dilate(glyph.astype(np.uint8), kernel).astype(bool) if kernel is not None else glyph
        overlap = protected & object_pixels
        if overlap.any():
            raise ValueError(
                f"{panel['id']}/text={annotation['id']}: knowledge text plus {clearance}px clearance "
                f"overlaps {int(np.count_nonzero(overlap))} illustration pixels"
            )


def validate_main_content_horizontal_safe_area(panel, sources, masks, prepared, width):
    """Keep every actual main-content pixel inside the fixed horizontal safe area."""
    margin = scaled(MAIN_CONTENT_HORIZONTAL_MARGIN_PX, width)
    safe_left, safe_right = margin, width - margin

    def check(item_type, item_id, pixels):
        _, xs = np.nonzero(pixels)
        if not len(xs):
            return
        left, right = int(xs.min()), int(xs.max())
        if left < safe_left or right > safe_right:
            raise ValueError(
                f"{panel['id']}/{item_type}={item_id}: visible pixel bounds "
                f"x={left}..{right} outside main-content horizontal safe area "
                f"x={safe_left}..{safe_right}"
            )

    plan = panel["drawPlan"]
    for region, ownership in zip(plan["regions"], masks):
        _, ink, accent = sources[region["id"]]
        check("object", region.get("semanticObjectId", region["id"]), (ink | accent) & ownership)
    for annotation in plan["annotations"]:
        check("annotation", annotation["id"], prepared[annotation["id"]][0][:, :, 3] > 0)


def validate_strict_layout(panel, sources, masks, prepared):
    """Enforce authored object spacing and collision-free annotation channels."""
    plan = panel["drawPlan"]
    policy = plan.get("layoutPolicy")
    if policy is None:
        return
    width = masks[0].shape[1]
    clearance = integer(policy["objectClearancePx"], "objectClearancePx",
                        scaled(OBJECT_CLEARANCE_PX, width))
    kernel = np.ones((clearance * 2 + 1, clearance * 2 + 1), np.uint8)
    region_pixels = {}
    regions_by_object = {}
    for region, ownership in zip(plan["regions"], masks):
        _, ink, accent = sources[region["id"]]
        region_pixels[region["id"]] = (ink | accent) & ownership
        regions_by_object.setdefault(region["semanticObjectId"], []).append(region)
    objects = visible_object_masks(plan, sources, masks)

    mobile_min_width = policy.get("mobileMinVisibleObjectWidthPx")
    if mobile_min_width is not None:
        mobile_min_width = integer(mobile_min_width, "mobileMinVisibleObjectWidthPx", 1)
        for object_id, pixels in objects.items():
            _, xs = np.nonzero(pixels)
            visible_width = int(xs.max() - xs.min() + 1) if len(xs) else 0
            if visible_width < mobile_min_width:
                raise ValueError(
                    f"{panel['id']}/{object_id}: visible width {visible_width}px is below "
                    f"mobileMinVisibleObjectWidthPx={mobile_min_width}"
                )

    union = np.zeros_like(next(iter(objects.values())), dtype=bool)
    for pixels in objects.values():
        union |= pixels
    for value in prepared.values():
        union |= value[0][:, :, 3] > 0
    ys, xs = np.nonzero(union)

    mobile_span = policy.get("mobileContentMinSpanPx")
    if mobile_span is not None:
        if (not isinstance(mobile_span, list) or len(mobile_span) != 2):
            raise ValueError("mobileContentMinSpanPx must be [width,height]")
        min_span_width = integer(mobile_span[0], "mobileContentMinSpanPx width", 1)
        min_span_height = integer(mobile_span[1], "mobileContentMinSpanPx height", 1)
        span_width = int(xs.max() - xs.min() + 1) if len(xs) else 0
        span_height = int(ys.max() - ys.min() + 1) if len(ys) else 0
        if span_width < min_span_width or span_height < min_span_height:
            raise ValueError(
                f"{panel['id']}: mobile content span {span_width}x{span_height}px is below "
                f"mobileContentMinSpanPx={min_span_width}x{min_span_height}"
            )
    mobile_bottom = policy.get("mobileContentBottomMinY")
    if mobile_bottom is not None:
        mobile_bottom = integer(mobile_bottom, "mobileContentBottomMinY", 1)
        actual_bottom = int(ys.max()) if len(ys) else -1
        if actual_bottom < mobile_bottom:
            raise ValueError(
                f"{panel['id']}: completed content bottom y={actual_bottom} is above "
                f"mobileContentBottomMinY={mobile_bottom}; enlarge or redistribute semantic content"
            )
    exception_pairs = {
        frozenset(exception["objectIds"]): exception
        for exception in policy.get("overlapExceptions", [])
    }
    object_ids = policy["objectOrder"]
    for index, first in enumerate(object_ids):
        for second in object_ids[index + 1:]:
            pair = frozenset((first, second))
            if pair in exception_pairs:
                for object_id in pair:
                    if any(not region.get("sourceFile") or not region.get("inkMaskFile")
                           for region in regions_by_object[object_id]):
                        raise ValueError(
                            f"{panel['id']}/{first}+{second}: overlap exception requires independent sourceFile and inkMaskFile layers"
                        )
                continue
            protected = cv2.dilate(objects[first].astype(np.uint8), kernel).astype(bool)
            overlap = protected & objects[second]
            if overlap.any():
                raise ValueError(
                    f"{panel['id']}/{first}+{second}: visible objects violate {clearance}px clearance"
                )

    annotations = {item["id"]: item for item in plan["annotations"]}
    annotation_pixels = {
        item_id: layer[0][:, :, 3] > 0 for item_id, layer in prepared.items()
    }
    text_ids = [item["id"] for item in plan["annotations"] if item["kind"] == "text"]
    for index, first in enumerate(text_ids):
        protected = cv2.dilate(annotation_pixels[first].astype(np.uint8), kernel).astype(bool)
        for second in text_ids[index + 1:]:
            if np.any(protected & annotation_pixels[second]):
                raise ValueError(f"{panel['id']}/{first}+{second}: knowledge texts violate {clearance}px clearance")

    path_ids = [item["id"] for item in plan["annotations"] if item["kind"] == "path"]
    for index, path_id in enumerate(path_ids):
        path = annotations[path_id]
        path_pixels = annotation_pixels[path_id]
        bound_text = path.get("bindsTextId")
        for text_id in text_ids:
            if text_id == bound_text:
                continue
            protected = cv2.dilate(annotation_pixels[text_id].astype(np.uint8), kernel).astype(bool)
            if np.any(protected & path_pixels):
                raise ValueError(f"{panel['id']}/{path_id}+{text_id}: path crosses a knowledge text clearance")
        for other_id in path_ids[index + 1:]:
            if np.any(path_pixels & annotation_pixels[other_id]):
                raise ValueError(f"{panel['id']}/{path_id}+{other_id}: annotation paths cross")
        subjects = path.get("subjectIds", [])
        for region_id, pixels in region_pixels.items():
            if region_id in subjects:
                continue
            protected = cv2.dilate(path_pixels.astype(np.uint8), kernel).astype(bool)
            if np.any(protected & pixels):
                raise ValueError(f"{panel['id']}/{path_id}: path crosses unrelated object {region_id}")
        if path.get("role") == "leader" or path.get("closed"):
            continue
        if len(subjects) >= 2:
            start_id, end_id = path.get("fromSubjectId"), path.get("toSubjectId")
            if (start_id not in subjects or end_id not in subjects or start_id == end_id
                    or start_id not in region_pixels or end_id not in region_pixels):
                raise ValueError(
                    f"{panel['id']}/{path_id}: relation path requires distinct fromSubjectId and toSubjectId"
                )
            tolerance = path["width"] / 2 + 1

            def touches(mask, point):
                ys, xs = np.nonzero(mask)
                return bool(np.any((xs - point[0]) ** 2 + (ys - point[1]) ** 2 <= tolerance ** 2))

            if not touches(region_pixels[start_id], path["points"][0]):
                raise ValueError(f"{panel['id']}/{path_id}: first endpoint does not touch fromSubjectId")
            if not touches(region_pixels[end_id], path["points"][-1]):
                raise ValueError(f"{panel['id']}/{path_id}: last endpoint does not touch toSubjectId")


def validate_leaders(panel, sources, masks, prepared):
    """Check explicit text leaders against their actual content and event order."""
    plan = panel["drawPlan"]
    regions = {r["id"]: mask for r, mask in zip(plan["regions"], masks)}
    all_object_pixels = np.zeros_like(next(iter(regions.values())), dtype=bool)
    for region, ownership in zip(plan["regions"], masks):
        _, ink, accent = sources[region["id"]]
        all_object_pixels |= (ink | accent) & ownership
    annotations = {a["id"]: a for a in plan["annotations"]}
    events = plan["events"]
    max_length = finite(plan.get("leaderMaxLengthPx", 180), "leaderMaxLengthPx", 1)
    groups = {}
    for line in annotations.values():
        if "bindsTextId" not in line:
            continue
        text_id = line["bindsTextId"]
        def fail(reason):
            raise ValueError(f"{panel['id']}/leader={line['id']}/text={text_id}: {reason}")
        if line["kind"] != "path" or line.get("closed"):
            fail("leader must be an open path")
        length = sum(math.dist(a, b) for a, b in zip(line["points"], line["points"][1:]))
        if length > max_length:
            fail(f"leader length {length:.1f}px exceeds {max_length:g}px; place text beside the object")
        if not isinstance(text_id, str) or text_id == line["id"] or text_id not in annotations or annotations[text_id]["kind"] != "text":
            fail("bindsTextId must reference another text annotation")
        text = annotations[text_id]
        if set(line["subjectIds"]) != set(text["subjectIds"]) or any(x not in regions for x in line["subjectIds"]):
            fail("leader and text must reference the same objects")
        index = next(i for i, e in enumerate(events) if e["kind"] == "annotate" and e["targetIds"] == [line["id"]])
        event = events[index]
        actual = np.zeros_like(next(iter(regions.values())), dtype=bool)
        for subject in line["subjectIds"]:
            _, ink, accent = sources[subject]
            painted = ink.copy()
            if any(e["kind"] == "reveal" and e["targetIds"] == [subject] and e.get("revealMode") in ("fill", "source") and e["endFrame"] <= event["startFrame"] for e in events):
                painted |= accent
            actual |= painted & regions[subject]
        tolerance = line["width"] / 2 + 1
        def touches(mask, point):
            ys, xs = np.nonzero(mask)
            return bool(np.any((xs-point[0])**2 + (ys-point[1])**2 <= tolerance**2))
        if not touches(actual, line["points"][0]):
            fail("object endpoint does not touch visible object pixels")
        glyph = prepared[text_id][0][:, :, 3] > 0
        boundary = glyph & ~cv2.erode(glyph.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        x, y, w, h = text["rect"]
        px, py = line["points"][-1]
        # Distance to each of the four finite rectangle edges.
        edge_distance = min(math.hypot(px-ex, py-min(max(py, y), y+h)) for ex in (x, x+w))
        edge_distance = min(edge_distance, *(math.hypot(py-ey, px-min(max(px, x), x+w)) for ey in (y, y+h)))
        if not touches(boundary, (px, py)) and edge_distance > tolerance:
            fail("text endpoint does not touch glyph boundary or text rect edge")
        line_pixels = prepared[line["id"]][0][:, :, 3] > 0
        contact = np.zeros_like(line_pixels, dtype=np.uint8)
        cv2.circle(contact, tuple(round(v) for v in line["points"][0]), math.ceil(tolerance) + 2, 1, -1)
        covered = line_pixels & all_object_pixels & ~contact.astype(bool)
        if covered.any():
            fail(f"leader path covers {int(np.count_nonzero(covered))} illustration pixels beyond its object endpoint")
        groups.setdefault(text_id, []).append((index, line))
    for text_id, lines in groups.items():
        text_index = next(i for i, e in enumerate(events) if e["kind"] == "annotate" and e["targetIds"] == [text_id])
        indices = sorted(i for i, _ in lines)
        context = f"{panel['id']}/leader={','.join(line['id'] for _, line in lines)}/text={text_id}"
        if indices != list(range(text_index-len(lines), text_index)):
            raise ValueError(f"{context}: leaders must immediately precede their text")
        sequence = [events[i] for i in indices + [text_index]]
        if not set.intersection(*(set(e["semanticCueIds"]) for e in sequence)):
            raise ValueError(f"{context}: leaders and text must share a semantic cue")
        if any(a["endFrame"] != b["startFrame"] for a, b in zip(sequence, sequence[1:])):
            raise ValueError(f"{context}: leaders and text must be consecutive without gaps")


def validate_point_paths(panel, sources, masks, prepared, width):
    """Pointing must visit the declared visible targets without empty-space loops."""
    plan = panel["drawPlan"]
    targets = {}
    for region, ownership in zip(plan["regions"], masks):
        _, ink, accent = sources[region["id"]]
        targets[region["id"]] = (ink | accent) & ownership
    for annotation in plan["annotations"]:
        targets[annotation["id"]] = prepared[annotation["id"]][0][:, :, 3] > 0
    tolerance = scaled(POINT_TOLERANCE_PX, width, minimum=2)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (tolerance * 2 + 1, tolerance * 2 + 1))
    detour_allowance = scaled(96, width, minimum=8)
    for event in plan["events"]:
        if event["kind"] != "point":
            continue
        samples = path_events([event["points"]], spacing=1)
        authored = [(round(x), round(y)) for x, y, _ in samples]
        def touches(target_id, points):
            nearby = cv2.dilate(targets[target_id].astype(np.uint8), kernel).astype(bool)
            return any(0 <= x < nearby.shape[1] and 0 <= y < nearby.shape[0] and nearby[y, x]
                       for x, y in points)
        for target_id in event["targetIds"]:
            if not touches(target_id, authored):
                raise ValueError(
                    f"{panel['id']}/{event['id']}: point path never reaches target {target_id} "
                    f"within {tolerance}px"
                )
        if not touches(event["targetIds"][-1], [authored[-1]]):
            raise ValueError(f"{panel['id']}/{event['id']}: point path must end beside its final target")
        route_length = sum(math.dist(a, b) for a, b in zip(event["points"], event["points"][1:]))
        direct = math.dist(event["points"][0], event["points"][-1])
        if route_length > direct * 1.75 + detour_allowance:
            raise ValueError(f"{panel['id']}/{event['id']}: point path takes an unnecessary detour")


def caption_rect(cue, captions, width, height):
    """Return the full visible subtitle bounds expanded by the universal clearance."""
    try:
        x = finite(cue["x"], "caption x")
        bottom = finite(cue["y"], "caption y")
        measured_width = finite(cue["measuredWidthPx"], "caption measuredWidthPx", 1)
        measured_height = finite(cue["measuredHeightPx"], "caption measuredHeightPx", 1)
    except KeyError as exc:
        raise ValueError("caption cues require measured visible bounds") from exc
    style = captions.get("textStyles", {}).get(cue.get("style"), {})
    stroke = finite(style.get("strokeWidth", 0), "caption strokeWidth", 0)
    clearance = scaled(CAPTION_CLEARANCE_PX, width, minimum=2)
    left = max(0, math.floor(x - measured_width / 2 - stroke - clearance))
    right = min(width, math.ceil(x + measured_width / 2 + stroke + clearance))
    top = max(0, math.floor(bottom - measured_height - stroke - clearance))
    lower = min(height, math.ceil(bottom + stroke + clearance))
    return left, top, right, lower


def validate_caption_clearance(panel, sources, masks, prepared, captions, width, height):
    """Reject content that can coexist with the actual subtitle visible rectangle."""
    if captions is None:
        return
    plan = panel["drawPlan"]
    target_pixels = {}
    for region, ownership in zip(plan["regions"], masks):
        _, ink, accent = sources[region["id"]]
        target_pixels[region["id"]] = (ink | accent) & ownership
    for annotation in plan["annotations"]:
        target_pixels[annotation["id"]] = prepared[annotation["id"]][0][:, :, 3] > 0
    introduced = {}
    for event in plan["events"]:
        if event["kind"] in ("reveal", "annotate"):
            introduced.setdefault(event["targetIds"][0], event["startFrame"])
    panel_start, panel_end = panel["startFrame"], panel["endFrame"]
    for cue in captions["cues"]:
        cue_start, cue_end = cue.get("startFrame"), cue.get("endFrame")
        if not isinstance(cue_start, int) or not isinstance(cue_end, int) or cue_end <= panel_start or cue_start >= panel_end:
            continue
        left, top, right, lower = caption_rect(cue, captions, width, height)
        for target_id, start in introduced.items():
            if panel_start + start >= cue_end:
                continue
            overlap = target_pixels[target_id][top:lower, left:right]
            if overlap.any():
                raise ValueError(
                    f"{panel['id']}/{target_id}: visible pixels overlap subtitle {cue['id']} "
                    f"expanded by {scaled(CAPTION_CLEARANCE_PX, width, minimum=2)}px"
                )


def short_transition_limit(plan):
    """Only adjacent planned actions may share a brief pen-up transition."""
    return integer(plan.get("handContinuityPolicy", {}).get(
        "shortTransitionMaxFrames", SHORT_TRANSITION_MAX_FRAMES),
        "handContinuityPolicy.shortTransitionMaxFrames", 0)


def short_transition_pairs(plan):
    actions = [e for e in plan["events"] if e["kind"] != "hold"]
    pairs = {}
    for previous, following in zip(actions, actions[1:]):
        gap = following["startFrame"] - previous["endFrame"]
        unit_a, unit_b = previous.get("teachingUnitId"), following.get("teachingUnitId")
        related = unit_a == unit_b if unit_a or unit_b else bool(
            set(previous["semanticCueIds"]) & set(following["semanticCueIds"]))
        if related and 0 < gap <= short_transition_limit(plan):
            for frame in range(previous["endFrame"], following["startFrame"]):
                pairs[frame] = (previous, following)
    return pairs


def path_arc_lengths(samples):
    """True geometry length, independent of the path's sampling density."""
    xy = np.asarray([(x, y) for x, y, _ in samples], dtype=float)
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))] if len(xy) else np.array([])


def sample_path_at_distance(samples, arc, distance):
    """Interpolate the same path consumed by ink; never snap back to old ink."""
    if not samples:
        raise ValueError("Cannot sample an empty drawing path")
    distance = min(float(arc[-1]), max(0.0, float(distance)))
    count = min(len(samples), int(np.searchsorted(arc, distance, side="right")))
    index = max(0, count - 1)
    x = float(np.interp(distance, arc, [s[0] for s in samples]))
    y = float(np.interp(distance, arc, [s[1] for s in samples]))
    down = bool(samples[index][2])
    if index + 1 < len(samples) and arc[index + 1] > distance:
        down = down and bool(samples[index + 1][2])
    return x, y, down, count


def render_cumulative(source, panel, masks, root, annotation_font, teaching_plan_version=None):
    plan = panel["drawPlan"]
    if any(e.get("revealMode") == "source" for e in plan["events"]):
        from source_color_render import render_source
        import sys
        if teaching_plan_version == 3:
            yield from render_source(source, panel, masks, root, annotation_font, sys.modules[__name__], teaching_plan_version)
        else:
            yield from render_source(source, panel, masks, root, annotation_font, sys.modules[__name__])
        return
    h, w = source.shape[:2]
    canvas = pure_background(plan, root, w, h)
    annotations = prepare_annotations(plan, w, h, annotation_font)
    regions = {r["id"]: mask for r, mask in zip(plan["regions"], masks)}
    sources = region_sources(source, plan, root, w, h)
    validate_annotation_clearance(panel, sources, masks, annotations)
    validate_leaders(panel, sources, masks, annotations)
    validate_point_paths(panel, sources, masks, annotations, w)
    overlay = Image.new("RGBA", (w, h))
    composed, index, samples, consumed = canvas.copy(), 0, [], 0
    active, arc, previous_tip = None, None, None
    bridges, bridge_geometry = short_transition_pairs(plan), {}

    def first_sample_for(event):
        kind = event["kind"]
        targets = event["targetIds"]
        target = targets[0] if targets else None
        if kind == "reveal":
            mode = event["revealMode"]
            draw_source, ink, accent = sources[target]
            allowed = regions[target] & (ink if mode == "ink" else accent)
            radius = plan.get("inkRadius", 4) if mode == "ink" else plan.get("brushRadius", 24)
            if mode == "ink":
                strokes = covered_ink_strokes(allowed, radius)
            else:
                differs = allowed & np.any(draw_source != canvas, axis=2)
                strokes = grid_strokes(differs, max(1, radius//3))
            candidate = path_events(strokes)
        elif kind == "annotate":
            candidate = annotations[target][1]
        elif kind == "point":
            candidate = path_events([event["points"]], spacing=1)
        else:
            candidate = []
        return candidate[0] if candidate else None

    for frame in range(panel["endFrame"] - panel["startFrame"]):
        tip = {"x": 0, "y": 0, "visible": False, "penDown": False,
               "phase": "hold", "regionId": None, "eventId": None}
        if index < len(plan["events"]) and frame >= plan["events"][index]["endFrame"]:
            index += 1
        event = plan["events"][index] if index < len(plan["events"]) else None
        dirty = False
        if event and event["startFrame"] <= frame < event["endFrame"]:
            a, b, kind = event["startFrame"], event["endFrame"], event["kind"]
            targets = event["targetIds"]
            target = targets[0] if targets else None
            tip.update(phase=kind, regionId=target, eventId=event["id"])
            if event is not active:
                active, consumed, samples = event, 0, []
                last_down = None
                if kind == "reveal":
                    mode = event["revealMode"]
                    draw_source, ink, accent = sources[target]
                    allowed = regions[target] & (ink if mode == "ink" else accent)
                    radius = plan.get("inkRadius", 4) if mode == "ink" else plan.get("brushRadius", 24)
                    differs = allowed & np.any(draw_source != canvas, axis=2)
                    strokes = covered_ink_strokes(allowed, radius) if mode == "ink" else grid_strokes(differs, max(1, radius//3))
                    samples = path_events(strokes) if differs.any() else []
                elif kind == "annotate":
                    pixels, samples, radius = annotations[target]
                    reveal = np.zeros((h, w), np.uint8)
                    before = overlay.copy()
                elif kind == "point":
                    samples = path_events([event["points"]], spacing=1)
                if samples and previous_tip and previous_tip["visible"]:
                    # Connector and ink share one clock; no independent hand filter.
                    start = (previous_tip["x"], previous_tip["y"], False)
                    samples = [start, (samples[0][0], samples[0][1], False)] + list(samples)
                arc = path_arc_lengths(samples)
            progress = (frame-a)/max(1, b-a-1)
            count = 0
            if samples:
                x, y, down, count = sample_path_at_distance(samples, arc, progress*float(arc[-1]))
                if frame == a:
                    count, down = 0, False
            if kind == "point":
                tip.update(x=float(x), y=float(y), visible=True, penDown=False)
            elif kind in ("reveal", "annotate"):
                for x, y, down in samples[consumed:count]:
                    if down:
                        if kind == "reveal":
                            if mode == "ink":
                                reveal_ink_segment(canvas, draw_source, allowed, last_down or (x, y), (x, y), radius)
                            else:
                                stamp(canvas, draw_source, allowed, (x, y), radius)
                        else:
                            a_point = last_down or (x, y)
                            cv2.line(reveal, tuple(round(v) for v in a_point), (round(x), round(y)), 255, radius*2+1, cv2.LINE_AA)
                        last_down = (x, y)
                    else:
                        last_down = None
                if count > consumed:
                    dirty = True
                if samples:
                    tip.update(x=x, y=y, visible=True, penDown=bool(down), pathProgress=progress)
                    # Paint the current fractional segment with the same interpolated
                    # position. The next frame resumes from it without a pause.
                    if frame > a and down:
                        if kind == "reveal":
                            if mode == "ink":
                                reveal_ink_segment(canvas, draw_source, allowed, last_down or (x,y), (x,y), radius)
                            else:
                                stamp(canvas, draw_source, allowed, (x,y), radius)
                        else:
                            cv2.line(reveal, tuple(round(v) for v in (last_down or (x,y))),
                                     (round(x),round(y)), 255, radius*2+1, cv2.LINE_AA)
                        last_down, dirty = (x,y), True
                if dirty and kind == "annotate":
                    visible_pixels = pixels.copy()
                    visible_pixels[:, :, 3] = np.minimum(pixels[:, :, 3], reveal)
                    overlay = Image.alpha_composite(before, Image.fromarray(visible_pixels))
                consumed = count
                if frame == b-1:
                    if kind == "reveal":
                        expected = allowed
                        if not np.array_equal(canvas[expected], draw_source[expected]):
                            raise ValueError(f"{panel['id']}/{event['id']}: {np.count_nonzero(expected & np.any(canvas != draw_source, axis=2))} uncovered pixels; refusing a finishing reveal")
                    elif np.any((pixels[:, :, 3] > 0) & (reveal == 0)):
                        raise ValueError("annotation path did not cover its layer")
            elif kind == "hold" and frame in bridges:
                previous, following = bridges[frame]
                key = (previous["id"], following["id"])
                if key not in bridge_geometry:
                    target_sample = first_sample_for(following)
                    if previous_tip and previous_tip["visible"] and target_sample:
                        bridge_geometry[key] = ((previous_tip["x"], previous_tip["y"]), target_sample[:2])
                if key in bridge_geometry:
                    start, end = bridge_geometry[key]
                    q = (frame-previous["endFrame"]+1)/(following["startFrame"]-previous["endFrame"]+1)
                    tip.update(x=start[0]*(1-q)+end[0]*q, y=start[1]*(1-q)+end[1]*q,
                               visible=True, penDown=False, phase="pen-up-transition")
        if dirty:
            composed = np.array(Image.alpha_composite(Image.fromarray(canvas).convert("RGBA"), overlay).convert("RGB"))
        previous_tip = dict(tip)
        yield composed, tip


def render_frames(source, panel, root=Path("."), annotation_font=None, teaching_plan_version=None):
    """Yield the shared chapter canvas and hand state at each integer frame."""
    h, w = source.shape[:2]
    masks = validate_panel(panel, w, h, teaching_plan_version)
    if panel["presentation"] != "draw-on":
        raise ValueError("static panels are composed directly by Remotion")
    if teaching_plan_version == 3:
        yield from render_cumulative(source, panel, masks, root, annotation_font, teaching_plan_version)
    else:
        yield from render_cumulative(source, panel, masks, root, annotation_font)


def validate_tip_track(tips, panel, width, height, tool=None, root=Path("."), captions=None, teaching_plan_version=None, header_title=None):
    """Enforce continuous drawing, explicit lifts and subtitle clearance."""
    if len(tips) != panel["endFrame"] - panel["startFrame"]:
        raise ValueError(f"{panel['id']}: tip track length differs from panel duration")
    if header_title is not None:
        from story_title import header_content_top
        boundary = header_content_top(header_title)
        for f, tip in enumerate(tips):
            if tip.get('visible') and tip['y'] < boundary:
                raise ValueError(f"{panel['id']}/frame={panel['startFrame']+f}: 真实笔尖进入顶部辅助标题区")
    bridges = short_transition_pairs(panel["drawPlan"])
    if teaching_plan_version == 3:
        from ordered_text import validate_guide_completion
        validate_guide_completion(tips, panel, root, captions)
    elif captions and any(e.get("revealMode") == "source" for e in panel["drawPlan"]["events"]):
        chars = json.loads((root / "captions/字词时间轴.json").read_text())["characters"]
        annotations = {a["id"]: a for a in panel["drawPlan"]["annotations"]}
        for event in panel["drawPlan"]["events"]:
            if event["kind"] != "annotate": continue
            anchor = annotations[event["targetIds"][0]].get("speechAnchor", {})
            if not anchor.get("sourceTextRange"): continue
            a,b = anchor["sourceTextRange"]
            spoken = [c for c in chars if a <= c["sourceTextRange"][0] < b and isinstance(c.get("startSec"),(int,float))]
            if not spoken: raise ValueError("annotation trigger lacks actual spoken timing")
            first = next((f+panel["startFrame"] for f in range(event["startFrame"],event["endFrame"]) if tips[f].get("newInkPixels",0)>0),None)
            lo = math.floor(min(c["startSec"] for c in spoken)*30+1e-6)
            hi = math.ceil(max(c["endSec"] for c in spoken)*30-1e-6)
            if first is None or not lo-1<=first<=hi: raise ValueError("actual annotation first ink missed spoken trigger")
    for event in panel["drawPlan"]["events"]:
        if event["kind"] == "hold":
            frames = tips[event["startFrame"]:event["endFrame"]]
            if any(t["penDown"] or t.get("newInkPixels",0) for t in frames):
                raise ValueError("hold/pen-up transition cannot draw")
            if any(t["visible"] and t["phase"] != "pen-up-transition" for t in frames):
                raise ValueError("reading holds hide the hand; only planned short pen-up transitions stay visible")
            if any(t["visible"] and f not in bridges for f,t in enumerate(frames,event["startFrame"])):
                raise ValueError("visible hold is outside a planned short pen-up transition")
            continue
        if event["kind"] not in ("reveal", "annotate", "point"):
            continue
        frames = tips[event["startFrame"]:event["endFrame"]]
        if not frames or any(tip["eventId"] != event["id"] for tip in frames):
            raise ValueError(f"{panel['id']}/{event['id']}: active frames must retain their event identity")
        hidden_lead = 0
        while hidden_lead < len(frames) and not frames[hidden_lead]["visible"]:
            if frames[hidden_lead]["penDown"]:
                raise ValueError(f"{panel['id']}/{event['id']}: hidden transition cannot draw")
            hidden_lead += 1
        if hidden_lead >= len(frames) or (frames[hidden_lead]["penDown"] and not (event["kind"] in ("reveal", "annotate") and frames[hidden_lead].get("newInkPixels", 0) > 0)):
            raise ValueError(f"{panel['id']}/{event['id']}: first visible frame requires preparation or actual new ink")
        if hidden_lead > HAND_EVENT_HIDE_FRAMES:
            raise ValueError(f"{panel['id']}/{event['id']}: event transition hides the hand too long")
        visible_run = frames[hidden_lead:]
        if event["kind"] in ("reveal", "annotate") and (
                "handContinuityPolicy" in panel["drawPlan"] or any("pathProgress" in t for t in frames)):
            values = [t.get("pathProgress") for t in frames]
            if any(v is None or not math.isfinite(v) for v in values) or values[0] != 0 or values[-1] != 1 or any(
                    b <= a for a,b in zip(values, values[1:])):
                raise ValueError(f"{panel['id']}/{event['id']}: drawing progress must advance continuously")
        if any(not tip["visible"] for tip in visible_run):
            raise ValueError(f"{panel['id']}/{event['id']}: hand must not flicker during an active event")
        if event["kind"] == "point" and any(tip["penDown"] for tip in visible_run):
            raise ValueError(f"{panel['id']}/{event['id']}: point hand must remain visible without drawing")
        if any(tip["penDown"] and not tip["visible"] for tip in frames):
            raise ValueError(f"{panel['id']}/{event['id']}: drawing samples must show the hand")
        still = 0
        for previous, current in zip(frames, frames[1:]):
            if not previous["visible"] or not current["visible"]:
                still = 0
                continue
            distance = math.hypot(current["x"] - previous["x"], current["y"] - previous["y"])
            still = still + 1 if distance < 1 else 0
            if still > MAX_ACTIVE_STILL_FRAMES:
                raise ValueError(
                    f"{panel['id']}/{event['id']}: active hand is stationary for more than "
                    f"{MAX_ACTIVE_STILL_FRAMES} frames; use hold for observation"
                )

    if captions is None:
        return
    cues = [cue for cue in captions["cues"]
            if cue["endFrame"] > panel["startFrame"] and cue["startFrame"] < panel["endFrame"]]
    for local_frame, tip in enumerate(tips):
        if not tip["visible"]:
            continue
        global_frame = panel["startFrame"] + local_frame
        cue = next((item for item in cues if item["startFrame"] <= global_frame < item["endFrame"]), None)
        if cue is None:
            continue
        screen_tip = (tip["x"], tip["y"])
        left, top, right, lower = caption_rect(cue, captions, width, height)
        if left <= screen_tip[0] < right and top <= screen_tip[1] < lower:
            raise ValueError(
                f"{panel['id']}/frame={global_frame}: drawing tip overlaps subtitle {cue['id']} protection"
            )


def render_panel(source, panel, video_path, track_path, root=Path("."), annotation_font=None,
                 drawing_tool=None, captions=None, teaching_plan_version=None, header_title=None):
    h, w = source.shape[:2]
    video_path.parent.mkdir(parents=True, exist_ok=True)
    track_path.parent.mkdir(parents=True, exist_ok=True)
    # Temporary outputs are never referenced as successful production assets.
    temp = video_path.with_name(video_path.stem + ".partial.mp4")
    temp_track = track_path.with_name(track_path.name + ".partial")
    tips = []
    try:
        command = [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                   "-s:v", f"{w}x{h}", "-r", "30", "-i", "pipe:0", "-an",
                   "-c:v", "libx264", "-crf", "0", "-preset", "medium", "-pix_fmt", "yuv444p",
                   "-movflags", "+faststart", str(temp)]
        # A separate encoder process avoids duplicate AVFoundation classes from
        # importing OpenCV and PyAV's different FFmpeg builds into one process.
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE) as encoder:
            try:
                for local_frame, (pixels, tip) in enumerate(render_frames(source, panel, root, annotation_font, teaching_plan_version)):
                    encoder.stdin.write(pixels.tobytes())
                    tips.append(tip)
                encoder.stdin.close()
                encoder.stdin = None
                _, error = encoder.communicate()
                if encoder.returncode:
                    raise ValueError(f"FFmpeg encoding failed: {error.decode(errors='replace')[-1000:]}")
            except BaseException:
                encoder.kill()
                encoder.wait()
                raise
        if teaching_plan_version == 3:
            validate_tip_track(tips, panel, w, h, drawing_tool, root, captions, teaching_plan_version, header_title)
        else:
            validate_tip_track(tips, panel, w, h, drawing_tool, root, captions, header_title=header_title)
        metadata = json.loads(subprocess.check_output([FFPROBE, "-v", "error", "-show_streams",
                                                      "-of", "json", str(temp)]))
        streams = metadata["streams"]
        vs = streams[0]
        if len(streams) != 1 or (vs["width"], vs["height"], vs["avg_frame_rate"], int(vs["nb_frames"])) != (w, h, "30/1", len(tips)):
            raise ValueError("encoded clip dimensions/rate/frame count mismatch")
        temp_track.write_text(json.dumps({"panelId": panel["id"], "width": w, "height": h,
            "fps": 30, "durationInFrames": len(tips), "frames": tips}, ensure_ascii=False))
        temp.replace(video_path)
        temp_track.replace(track_path)
    finally:
        temp.unlink(missing_ok=True)
        temp_track.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--root", type=Path, required=True, help="current story resource root")
    parser.add_argument("--panel", help="render only this panel; validate the whole manifest")
    parser.add_argument("--check", action="store_true", help="validate without rendering")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text())
        validate_manifest(manifest, args.root)
        captions, _ = load_production_documents(
            args.root, required=any(panel.get("presentation") == "draw-on" for panel in manifest["comicPanels"])
        )
        for panel in manifest["comicPanels"]:
            for name in panel.get("drawOutputs", {}).values():
                if resolve(args.root, name).resolve() == args.manifest.resolve():
                    raise ValueError("derived output would overwrite the manifest")
        selected = [p for p in manifest["comicPanels"] if not args.panel or p["id"] == args.panel]
        if not selected:
            raise ValueError("unknown --panel")
        if args.check:
            print("MECHANICALLY VALID: schema, captions, cue coverage, channel profile, fixed hand asset, source assets, files, object order, spacing, ownership and frame intervals")
            return
        for panel in selected:
            if panel["presentation"] != "draw-on":
                continue
            with Image.open(resolve(args.root, panel["file"])) as image:
                source = np.array(image.convert("RGB"))
            render_panel(source, panel, resolve(args.root, panel["drawOutputs"]["video"]),
                         resolve(args.root, panel["drawOutputs"]["tipTrack"]), args.root,
                         resolve(args.root, manifest["annotationFontFile"])
                         if manifest.get("annotationFontFile") else None,
                         manifest.get("drawingTool"), captions, manifest.get("teachingPlanVersion"), manifest.get("headerTitle"))
            print(f"MECHANICALLY VALID: {panel['id']}, {panel['endFrame']-panel['startFrame']} frames")
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"draw-on: {exc}\n")


def validate_v3_geometry(panel, sources, masks, prepared, root, width, height):
    """Check declared geometry and exact original foreground coverage only."""
    from ordered_source import compile_source
    plan = panel['drawPlan']
    region_ids = {r['id'] for r in plan['regions']}
    ink_union = np.zeros((height, width), bool)
    tone_union = np.zeros_like(ink_union)
    for region, ownership in zip(plan['regions'], masks):
        label = f"{panel['id']}/{region['id']}"
        for key in ('sourceFile', 'inkMaskFile', 'sourceToneMaskFile', 'orderedSourceFile'):
            if not region.get(key):
                raise ValueError(f'{label}: v3–v5 requires {key}')
        with Image.open(resolve(root, region['sourceFile'])) as image:
            if image.mode != 'RGBA':
                raise ValueError(f'{label}: v3–v5 source must be RGBA')
            alpha = np.array(image)[:, :, 3] > 0
        _, ink, tone = sources[region['id']]
        if not np.array_equal(alpha, ink | tone):
            raise ValueError(f'{label}: real ink and source tones must cover full original alpha')
        if np.any(alpha & ~ownership):
            raise ValueError(f'{label}: region ownership clips original foreground')
        size = region.get('plannedVisibleSize')
        if not isinstance(size, list) or len(size) != 2:
            raise ValueError(f'{label}: plannedVisibleSize is required')
        size = [finite(v, 'plannedVisibleSize', 1) for v in size]
        yy, xx = np.where(alpha)
        actual = [int(xx.max()-xx.min()+1), int(yy.max()-yy.min()+1)]
        if any(abs(a-b) > b*.1 + 1e-9 for a, b in zip(actual, size)):
            raise ValueError(f'{label}: visible size {actual} differs from plannedVisibleSize {size} by more than 10%')
        events = [e for e in plan['events'] if e['kind']=='reveal' and e['targetIds']==[region['id']]]
        if len(events)!=1 or events[0].get('revealMode')!='source':
            raise ValueError(f'{label}: v3–v5 requires exactly one source reveal')
        compile_source(resolve(root, region['orderedSourceFile']), region, ink, tone, ownership)
        ink_union |= ink; tone_union |= tone
    p_ink, p_tone = load_source_masks(plan, root, width, height)
    if not np.array_equal(p_ink, ink_union) or not np.array_equal(p_tone, tone_union & ~ink_union):
        raise ValueError(f"{panel['id']}: stale global real-ink/source-tone masks")
    for annotation in plan['annotations']:
        if annotation['kind'] != 'text':
            continue
        if annotation.get('standalone') is True:
            continue
        target = annotation.get('anchorSubjectId')
        if target not in region_ids or target not in annotation['subjectIds']:
            raise ValueError(f"{panel['id']}/{annotation['id']}: anchorSubjectId must be a declared subject region")
        _, ink, tone = sources[target]
        distance = cv2.distanceTransform((~(ink | tone)).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
        glyph = prepared[annotation['id']][0][:, :, 3] > 0
        if not glyph.any() or float(distance[glyph].min()) > 100 * width / 1080 + 1e-6:
            raise ValueError(f"{panel['id']}/{annotation['id']}: guide is farther than 100px from anchorSubjectId")


def validate_opening_states(manifest, captions):
    if not captions or not captions.get('cues'):
        raise ValueError('v3–v5 openingStates require actual voice captions')
    first = min(c['startFrame'] for c in captions['cues'])
    end = max(c['endFrame'] for c in captions['cues'])
    states = []
    for panel in manifest['comicPanels']:
        for state in panel.get('compositionPlan', {}).get('openingStates', []):
            frame = integer(state.get('globalFrame'), 'openingStates.globalFrame')
            if not panel['startFrame'] <= frame < panel['endFrame'] or panel['presentation']!='draw-on':
                raise ValueError('opening state must belong to its narrated panel')
            targets = state.get('requiredReadyIds')
            regions = {r['id'] for r in panel['drawPlan']['regions']}
            if not isinstance(targets, list) or not targets or len(set(targets))!=len(targets) or any(t not in regions for t in targets):
                raise ValueError('opening state requires named real object regions')
            if not isinstance(state.get('purpose'), str) or not state['purpose'].strip():
                raise ValueError('opening state requires concrete viewing purpose')
            for target in targets:
                event = next((e for e in panel['drawPlan']['events'] if e['kind']=='reveal' and e['targetIds']==[target]),None)
                if event is None or panel['startFrame']+event['endFrame']-1 > frame:
                    raise ValueError(f'opening object {target} is not complete at declared frame')
            states.append(frame)
    states.sort()
    expected = 1 + int(end>first+150) + int(end>first+300)
    if len(states)!=expected or not first+60 <= states[0] <= min(first+120,end-1):
        raise ValueError('v3–v5 opening checkpoints must include actual voice +2–4s, +5s and +10s when within narration')
    for actual, offset in zip(states[1:], [150,300]):
        if abs(actual-first-offset)>1:
            raise ValueError('opening checkpoint must follow actual voice +5s/+10s')


if __name__ == "__main__":
    main()
