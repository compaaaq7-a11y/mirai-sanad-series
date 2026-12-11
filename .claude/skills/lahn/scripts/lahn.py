"""«لحن» — موسيقى أصلية بلا غناء لمقاطع الفيديو، تتبدّل مع حالات المشاهد. ACE-Step 1.5 (MIT) على المعالج.

  # ورقة موسيقى الفيديو: مقطع لكل حالة، بنفس المقام والسرعة، مدموجة عند القطعات ← score.wav جاهز للفيديو
  ace-venv/bin/python lahn.py score --ace مجلد_ace cues.json --out مجلد

  # مقطوعة واحدة (عدة نسخ) لفيديو بحالة واحدة
  ace-venv/bin/python lahn.py gen --ace مجلد_ace --out مجلد --seconds 60 --n 2 --caption "..." [--bpm 116 --key "C major"]

  # فحص أي ملف صوتي قبل النشر: الارتفاع، الذروة، الصمت الطويل
  python3 lahn.py check ملف.wav ...

مأخوذ من دراسة حزمتَي claude-music (MIT) وclaude-ai-music-skills (ملكية عامة): التوليد بالمعالج، وصف الآلات والمزاج،
وسوم الأقسام بلا كلمات، والإتقان بإعداد موسيقى الأطفال (−14 LUFS، ذروة ≤ −1، تخفيف 3.5 كيلوهرتز −1.5 ديسيبل).
"""
import argparse
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time

TP_LIMIT = -1.0          # أعلى ذروة حقيقية مقبولة (يوتيوب يعيد الضغط فيرفع الذروة قليلاً)
MASTER_TP = -1.5         # نُتقن تحت الحد بهامش
MIN_GEN = 10.0           # أقصر ما يولّده النموذج بثبات


# ---------------------------------------------------------------- أدوات صوت
def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    p = re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", r)
    return (float(i[-1]) if i else None), (float(p[-1]) if p and p[-1] != "-inf" else None)


def silences(path, min_len=2.0):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=n=-45dB:d={min_len}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    durs = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", r)]
    return list(zip(starts, durs))


def master(src, dst, target=-14.0, tp=MASTER_TP, kids_eq=True):
    """إتقان بمرورين (EBU R128) + تخفيف خفيف للحدّة 3.5 كيلوهرتز (إعداد موسيقى الأطفال)."""
    eq = "equalizer=f=3500:t=q:w=1.5:g=-1.5," if kids_eq else ""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", f"{eq}loudnorm=I={target}:TP={tp}:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"): r.rindex("}") + 1])
    af = (f"{eq}loudnorm=I={target}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    ff("-i", src, "-af", af, "-ar", "48000", "-c:a", "pcm_s16le", dst)


# ---------------------------------------------------------------- النموذج
class Engine:
    def __init__(self, ace, model="acestep-v15-turbo"):
        os.environ["TOKENIZERS_PARALLELISM"] = "false"
        sys.path.insert(0, ace)
        import torch
        torch.set_num_threads(os.cpu_count())
        import acestep.core.generation.handler.init_service_downloads as dl
        dl.check_main_model_exists = lambda *x, **k: True   # نموذج اللغة 1.7B اختياري ولا نستعمله على المعالج
        from acestep.handler import AceStepHandler
        from acestep.inference import GenerationConfig, GenerationParams, generate_music
        self.GP, self.GC, self.gen_fn = GenerationParams, GenerationConfig, generate_music
        t0 = time.time()
        self.h = AceStepHandler()
        status, ok = self.h.initialize_service(project_root=ace, config_path=model, device="cpu", use_flash_attention=False,
                                               offload_to_cpu=False, offload_dit_to_cpu=False)
        if not ok:
            raise SystemExit(status)
        for k, v in vars(self.h).items():                 # دقة 32 ≈ 11 غ.ب لا تتّسع؛ نصف الدقة يتّسع في 15 غ.ب
            if isinstance(v, torch.nn.Module):
                v.to(torch.bfloat16)
            elif isinstance(v, torch.Tensor) and v.is_floating_point():
                setattr(self.h, k, v.to(torch.bfloat16))  # كمون الصمت أيضاً، وإلا فشل كل مقطع طوله غير مضاعف لنافذة التجميع
        self.h.dtype = torch.bfloat16
        print(f"تحميل النموذج {time.time() - t0:.0f} ث", flush=True)

    def make(self, caption, seconds, seed, out_wav, bpm=None, key="", time_sig="", structure="", steps=8, shift=1.0):
        """مقطوعة بلا غناء. structure = وسوم أقسام بلا كلمات مثل "[Intro]\\n[Build]\\n[Outro]" لتشكيل البناء."""
        raw = os.path.dirname(os.path.abspath(out_wav))
        lyrics = structure.strip() or "[Instrumental]"
        p = self.GP(caption=caption, lyrics=lyrics, instrumental=True, vocal_language="unknown", bpm=bpm, keyscale=key or "",
                    timesignature=time_sig or "", duration=float(seconds), inference_steps=steps, guidance_scale=0.0,
                    seed=int(seed), shift=shift, task_type="text2music", thinking=False)
        r = self.gen_fn(dit_handler=self.h, llm_handler=None, params=p,
                        config=self.GC(batch_size=1, use_random_seed=False, audio_format="wav"), save_dir=raw)
        if not r or not r.success:
            raise RuntimeError(r.error if r else "فشل التوليد")
        shutil.move(r.audios[0]["path"], out_wav)
        return out_wav


# ---------------------------------------------------------------- ورقة موسيقى الفيديو
def cue_caption(sheet, cue):
    parts = [cue.get("mood", ""), sheet.get("base", "")]
    return ", ".join(p.strip().strip(",") for p in parts if p and p.strip())


def cmd_score(a):
    sheet = json.load(open(a.sheet, encoding="utf-8"))
    cues = sorted(sheet["cues"], key=lambda c: c["from"])
    total = float(sheet.get("duration") or cues[-1]["to"])
    xf = float(sheet.get("crossfade", 0.8))                # دمج القطعات بتداخل قصير
    os.makedirs(a.out, exist_ok=True)
    cache = os.path.join(a.out, "cues")
    os.makedirs(cache, exist_ok=True)
    base_seed = int(sheet.get("seed", random.randrange(1, 2**31)))
    eng = None
    layers = []
    for i, c in enumerate(cues):
        name = c.get("name", f"cue{i + 1:02d}")
        start, end = float(c["from"]), float(c["to"])
        if c.get("silent"):                               # صمت مقصود (لحظة درامية)
            print(f"{name}: صمت {start}–{end}")
            continue
        lead = xf if i > 0 else 0.0                       # يبدأ قبل القطع بقليل ليتداخل
        tail = xf if i < len(cues) - 1 else float(sheet.get("ending", 1.5))
        need = (end - start) + lead + tail
        gen_len = round(max(MIN_GEN, need + 1.0), 1)
        bpm = c.get("bpm", sheet.get("bpm"))
        key = c.get("key", sheet.get("key", ""))
        seed = int(c.get("seed", base_seed + i))
        cap = cue_caption(sheet, c)
        sig = json.dumps([cap, gen_len, bpm, key, c.get("structure", ""), seed, sheet.get("time_sig", "")], ensure_ascii=False)
        hid = hashlib.sha1(sig.encode()).hexdigest()[:10]
        f = os.path.join(cache, f"{name}_{hid}.wav")
        if not os.path.exists(f):                          # يعاد توليد ما تغيّر فقط
            if eng is None:
                eng = Engine(a.ace)
            t0 = time.time()
            eng.make(cap, gen_len, seed, f, bpm=bpm, key=key, time_sig=sheet.get("time_sig", ""), structure=c.get("structure", ""))
            print(f"{name}: {start}–{end} ث ← {time.time() - t0:.0f} ث توليد (بذرة {seed})", flush=True)
        else:
            print(f"{name}: من الذاكرة (بذرة {seed})")
        c["_file"], c["_seed"], c["_caption"], c["_lead"], c["_need"] = f, seed, cap, lead, need
        layers.append(c)
    # تركيب: كل مقطع يُقصّ بطوله، يتلاشى دخولاً وخروجاً، ويوضع في وقته؛ ثم مزج بلا تطبيع
    inputs, filters = [], []
    for k, c in enumerate(layers):
        inputs += ["-i", c["_file"]]
        st = max(0.0, float(c["from"]) - c["_lead"])
        d = c["_need"]
        fin = c["_lead"]
        fout = xf if c is not layers[-1] else float(sheet.get("ending", 1.5))
        chain = f"[{k}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS"
        if fin > 0:
            chain += f",afade=t=in:st=0:d={fin:.3f}"
        chain += f",afade=t=out:st={max(0.0, d - fout):.3f}:d={fout:.3f},adelay={int(st * 1000)}:all=1[c{k}]"
        filters.append(chain)
    mix = "".join(f"[c{k}]" for k in range(len(layers)))
    filters.append(f"{mix}amix=inputs={len(layers)}:normalize=0:dropout_transition=0,apad,atrim=0:{total:.3f}[m]")
    rough = os.path.join(a.out, "_rough.wav")
    ff(*inputs, "-filter_complex", ";".join(filters), "-map", "[m]", "-ar", "48000", rough)
    out = os.path.join(a.out, a.name + ".wav")
    master(rough, out, kids_eq=not a.no_kids_eq)
    os.remove(rough)
    lu, tp = measure(out)
    log = {"engine": "ACE-Step 1.5 turbo (MIT) — بلا غناء، بلا نموذج لغة، 8 خطوات، نصف الدقة على المعالج",
           "sheet": os.path.basename(a.sheet), "bpm": sheet.get("bpm"), "key": sheet.get("key"), "base": sheet.get("base"),
           "lufs": lu, "true_peak": tp, "duration": total,
           "cues": [{"name": c.get("name"), "from": c["from"], "to": c["to"], "caption": c["_caption"], "seed": c["_seed"]}
                    for c in layers] + [{"name": c.get("name"), "from": c["from"], "to": c["to"], "silent": True}
                                        for c in cues if c.get("silent")]}
    with open(os.path.join(a.out, a.name + ".json"), "w", encoding="utf-8") as fh:
        json.dump(log, fh, ensure_ascii=False, indent=1)
    print(f"← {out}  ({lu} LUFS، ذروة {tp})")
    report([out], expect_silent=[(c["from"], c["to"]) for c in cues if c.get("silent")])


def cmd_gen(a):
    eng = Engine(a.ace)
    os.makedirs(a.out, exist_ok=True)
    seeds = [int(s) for s in a.seeds.split(",")] if a.seeds else [random.randrange(1, 2**31) for _ in range(a.n)]
    items = []
    for seed in seeds:
        t0 = time.time()
        raw = os.path.join(a.out, f"_raw_{seed}.wav")
        eng.make(a.caption, a.seconds, seed, raw, bpm=a.bpm, key=a.key or "", time_sig=a.time_sig or "", structure=a.structure or "")
        dst = os.path.join(a.out, f"{a.name}_s{seed}.wav")
        master(raw, dst, kids_eq=not a.no_kids_eq)
        os.remove(raw)
        lu, tp = measure(dst)
        items.append({"file": os.path.basename(dst), "seed": seed, "lufs": lu, "true_peak": tp, "gen_sec": round(time.time() - t0, 1)})
        print(f"{dst}  ({items[-1]['gen_sec']} ث)", flush=True)
    with open(os.path.join(a.out, a.name + ".json"), "w", encoding="utf-8") as fh:
        json.dump({"caption": a.caption, "bpm": a.bpm, "key": a.key, "structure": a.structure, "seconds": a.seconds,
                   "items": items}, fh, ensure_ascii=False, indent=1)
    report([os.path.join(a.out, i["file"]) for i in items])


# ---------------------------------------------------------------- الفحص
def report(paths, expect_silent=()):
    """قائمة فحص قبل النشر (مأخوذة من فحص الإتقان في claude-ai-music-skills): ارتفاع −14±1، ذروة ≤ −1، لا صمت طويل غير مقصود."""
    ok_all = True
    for p in paths:
        lu, tp = measure(p)
        issues = []
        if lu is None or abs(lu + 14) > 1.0:
            issues.append(f"الارتفاع {lu} (المطلوب −14±1)")
        if tp is not None and tp > TP_LIMIT:
            issues.append(f"الذروة {tp} أعلى من {TP_LIMIT} (قد تتشوّه عند ضغط يوتيوب)")
        for s, d in silences(p):
            if not any(a - 1 <= s <= b + 1 for a, b in expect_silent):
                issues.append(f"صمت {d:.1f} ث عند {s:.1f}")
        ok_all &= not issues
        print(("✅ " if not issues else "⚠️ ") + os.path.basename(p) + (": " + "؛ ".join(issues) if issues else f": {lu} LUFS، ذروة {tp}"))
    return ok_all


def cmd_check(a):
    sys.exit(0 if report(a.audio) else 1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score", help="موسيقى فيديو كاملة من ورقة المشاهد")
    s.add_argument("sheet")
    s.add_argument("--ace", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--name", default="score")
    s.add_argument("--no-kids-eq", action="store_true")
    g = sub.add_parser("gen", help="مقطوعة واحدة بعدة نسخ")
    g.add_argument("--ace", required=True)
    g.add_argument("--out", required=True)
    g.add_argument("--name", default="lahn")
    g.add_argument("--caption", required=True, help="بالإنجليزية: نوع + مزاج + آلات + إنتاج")
    g.add_argument("--structure", help='وسوم أقسام بلا كلمات: "[Intro]\\n[Build]\\n[Main Theme]\\n[Outro]"')
    g.add_argument("--seconds", type=float, default=60)
    g.add_argument("--bpm", type=int)
    g.add_argument("--key")
    g.add_argument("--time-sig")
    g.add_argument("--n", type=int, default=2)
    g.add_argument("--seeds")
    g.add_argument("--no-kids-eq", action="store_true")
    c = sub.add_parser("check", help="فحص ملفات صوت قبل النشر")
    c.add_argument("audio", nargs="+")
    a = ap.parse_args()
    {"score": cmd_score, "gen": cmd_gen, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
