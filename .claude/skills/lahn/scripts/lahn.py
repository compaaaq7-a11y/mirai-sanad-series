"""«لحن» — موسيقى وأغانٍ أصلية محلياً ومجاناً بـ ACE-Step 1.5 (MIT) على المعالج.

  # عدة نسخ بنفس الوصف (يحمّل النموذج مرة واحدة) ← wav بارتفاع يوتيوب −14 LUFS + manifest.json
  ace-venv/bin/python lahn.py gen --ace مجلد_ace --out مجلد --seconds 60 --n 3 \
      --caption "playful children's cartoon music, marimba, ukulele, ..." [--lyrics كلمات.txt --lang ar] [--bpm 116 --key "C major"]

  # فحص النسخ وترتيبها: وضوح الكلمات المغنّاة (whisper) + صمت زائد + ارتفاع الصوت
  whisper-venv/bin/python lahn.py check --lyrics كلمات.txt مجلد/*.wav

المبدأ مأخوذ من claude-music (MIT): ولّد عدة نسخ ثم اختر الأفضل بمقياس، لا بالتخمين.
"""
import argparse
import difflib
import json
import os
import random
import re
import subprocess
import sys
import time


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def normalize(src, dst, target=-14.0):
    """تطبيع بمرورين (EBU R128) إلى ارتفاع يوتيوب، وذروة لا تتجاوز −1."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", f"loudnorm=I={target}:TP=-1:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"): r.rindex("}") + 1])
    af = (f"loudnorm=I={target}:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", "48000", dst], check=True)


def cmd_gen(a):
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    sys.path.insert(0, a.ace)
    import torch
    torch.set_num_threads(os.cpu_count())
    import acestep.core.generation.handler.init_service_downloads as dl
    dl.check_main_model_exists = lambda *x, **k: True    # نموذج اللغة 1.7B اختياري ولا نستعمله على المعالج
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music

    lyrics = open(a.lyrics, encoding="utf-8").read().strip() if a.lyrics else ""
    seeds = [int(s) for s in a.seeds.split(",")] if a.seeds else [random.randrange(1, 2**31) for _ in range(a.n)]
    os.makedirs(a.out, exist_ok=True)
    raw = os.path.join(a.out, "_raw")
    t0 = time.time()
    h = AceStepHandler()
    status, ok = h.initialize_service(project_root=a.ace, config_path=a.model, device="cpu", use_flash_attention=False,
                                      offload_to_cpu=False, offload_dit_to_cpu=False)
    if not ok:
        raise SystemExit(status)
    for v in vars(h).values():                           # المعالج يحمّل بدقة 32 (≈11 غ.ب)؛ نصف الدقة يتّسع في 15 غ.ب
        if isinstance(v, torch.nn.Module):
            v.to(torch.bfloat16)
    h.dtype = torch.bfloat16
    print(f"تحميل {time.time() - t0:.0f} ث", flush=True)
    items = []
    for seed in seeds:
        p = GenerationParams(caption=a.caption, lyrics=lyrics, instrumental=not lyrics, vocal_language=a.lang,
                             bpm=a.bpm, keyscale=a.key or "", timesignature=a.time_sig or "", duration=a.seconds,
                             inference_steps=a.steps, guidance_scale=0.0, seed=seed, shift=a.shift,
                             task_type="text2music", thinking=False)
        t1 = time.time()
        r = generate_music(dit_handler=h, llm_handler=None, params=p,
                           config=GenerationConfig(batch_size=1, use_random_seed=False, audio_format="wav"), save_dir=raw)
        if not r or not r.success:
            print("فشل", seed, r.error if r else ""); continue
        src = r.audios[0]["path"]
        dst = os.path.join(a.out, f"{a.name}_s{seed}.wav")
        normalize(src, dst)
        os.remove(src)
        lu, pk = loudness(dst)
        items.append({"file": os.path.basename(dst), "seed": seed, "seconds": a.seconds, "lufs": lu, "peak": pk,
                      "gen_sec": round(time.time() - t1, 1)})
        print(f"{dst}  ({items[-1]['gen_sec']} ث)", flush=True)
    man = {"engine": "ACE-Step 1.5 turbo (MIT) — بلا نموذج لغة، 8 خطوات، نصف الدقة على المعالج",
           "caption": a.caption, "lyrics": lyrics, "lang": a.lang, "bpm": a.bpm, "key": a.key,
           "time_sig": a.time_sig, "shift": a.shift, "items": items}
    with open(os.path.join(a.out, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
    try:
        os.rmdir(raw)
    except OSError:
        pass


# ---------------------------------------------------------------- الفحص والترتيب
AR_DIAC = re.compile("[ً-ْٰـ]")


def norm(w):
    w = AR_DIAC.sub("", w.lower())
    w = re.sub("[أإآٱ]", "ا", w).replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"[^\w]", "", w)


def lyric_words(text):
    return [norm(w) for w in re.sub(r"\[[^\]]*\]", " ", text).split() if norm(w)]


def silences(path, min_len=2.0):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=n=-45dB:d={min_len}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return round(sum(float(x) for x in re.findall(r"silence_duration: ([\d.]+)", r)), 1)


def cmd_check(a):
    want = lyric_words(open(a.lyrics, encoding="utf-8").read()) if a.lyrics else []
    model = None
    rows = []
    for path in a.audio:
        row = {"file": os.path.basename(path), "silence_sec": silences(path)}
        row["lufs"], row["peak"] = loudness(path)
        if want:
            if model is None:
                import numpy as np
                from faster_whisper import WhisperModel
                model = WhisperModel(a.model, device="cpu", compute_type="int8")
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                                 capture_output=True, check=True).stdout
            pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
            segs, _ = model.transcribe(pcm, language=a.lang, beam_size=5)
            heard_text = " ".join(s.text for s in segs)
            heard = lyric_words(heard_text)
            # بالحروف لا بالكلمات: «نكفز» بدل «نقفز» قريبة، لا خطأ كامل
            wa, hb = " ".join(want), " ".join(heard)
            sm = difflib.SequenceMatcher(a=wa, b=hb, autojunk=False)
            row["words_clear"] = round(sum(b.size for b in sm.get_matching_blocks()) / max(1, len(wa)), 2)
            row["heard"] = heard_text.strip()
        # الأعلى أفضل: وضوح الكلمات أولاً، ثم أقل صمت زائد
        row["score"] = round(row.get("words_clear", 1.0) - 0.02 * row["silence_sec"], 3)
        rows.append(row)
    rows.sort(key=lambda r: -r["score"])
    for r in rows:
        extra = f"  وضوح الكلمات {int(r['words_clear'] * 100)}%" if "words_clear" in r else ""
        print(f"{r['score']:6.3f}  {r['file']}{extra}  صمت {r['silence_sec']} ث  {r['lufs']} LUFS")
        if r.get("heard"):
            print("        سُمع:", r["heard"])
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gen")
    g.add_argument("--ace", required=True, help="مجلد ACE-Step (فيه checkpoints)")
    g.add_argument("--out", required=True)
    g.add_argument("--name", default="lahn")
    g.add_argument("--caption", required=True, help="بالإنجليزية: نوع + مزاج + آلات + صوت + إنتاج")
    g.add_argument("--lyrics", help="ملف كلمات بوسوم [Verse] [Chorus]؛ بلا كلمات = موسيقى فقط")
    g.add_argument("--lang", default="unknown", help="ar / en ...")
    g.add_argument("--seconds", type=float, default=60)
    g.add_argument("--bpm", type=int)
    g.add_argument("--key")
    g.add_argument("--time-sig")
    g.add_argument("--n", type=int, default=2, help="عدد النسخ")
    g.add_argument("--seeds", help="بذور محددة مثل 12,99 لإعادة نسخة بعينها")
    g.add_argument("--steps", type=int, default=8)
    g.add_argument("--shift", type=float, default=1.0)
    g.add_argument("--model", default="acestep-v15-turbo")
    c = sub.add_parser("check")
    c.add_argument("audio", nargs="+")
    c.add_argument("--lyrics")
    c.add_argument("--lang", default="ar")
    c.add_argument("--model", default="medium")
    c.add_argument("--json")
    a = ap.parse_args()
    {"gen": cmd_gen, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
