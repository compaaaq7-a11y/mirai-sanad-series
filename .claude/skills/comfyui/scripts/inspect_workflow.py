#!/usr/bin/env python3
"""فحص سير عمل ComfyUI (صيغة API JSON) بلا تشغيل ولا شبكة.
يسرد: النماذج المطلوبة ومجلداتها، الـLoRA وقوّتها، العقد الخارجية (custom nodes = كود يُراجَع)،
عقد الحفظ (output_node)، العقد القابلة للتعديل (نص، بذرة، أبعاد، إطارات)، عقد Partner المدفوعة،
وفخّ الفيديو: EmptyLatentImage مع batch_size كبير (صور غير مترابطة تومض).
الاستعمال: python3 -I inspect_workflow.py workflow_api.json [--json]
"""
import json, sys

CORE_PREFIXES = ("KSampler", "CheckpointLoader", "CLIP", "VAE", "Empty", "Save", "Preview", "Load", "Lora",
                 "UNET", "Unet", "Conditioning", "Image", "Latent", "ControlNet", "Model", "Sampler",
                 "BasicScheduler", "BasicGuider", "RandomNoise", "SamplerCustom", "Flux", "Wan", "Hunyuan",
                 "TextEncode", "Ace", "Upscale", "DualCLIP", "TripleCLIP", "ConditioningZeroOut", "Mask")
LOADER_DIR = {"ckpt_name": "checkpoints", "unet_name": "diffusion_models", "clip_name": "text_encoders",
              "clip_name1": "text_encoders", "clip_name2": "text_encoders", "clip_name3": "text_encoders",
              "vae_name": "vae", "lora_name": "loras", "control_net_name": "controlnet",
              "model_name": "upscale_models", "clip_vision": "clip_vision"}
SAVERS = ("SaveImage", "SaveVideo", "SaveAnimatedWEBP", "SaveAnimatedPNG", "VHS_VideoCombine",
          "SaveAudio", "SaveAudioMP3", "SaveAudioOpus", "SaveWEBM", "SaveGLB")
TEMPLATED = ("text", "seed", "noise_seed", "width", "height", "length", "frames", "batch_size",
             "steps", "cfg", "image", "filename_prefix", "tags", "lyrics", "seconds", "duration")
PAID_HINTS = ("Gemini", "Seedance", "MiniMax", "Kling", "Luma", "Pika", "Runway", "OpenAI", "Ideogram",
              "Recraft", "Stability", "Veo", "BFL", "Moonvalley", "Tripo", "Rodin", "ByteDance", "Api", "API")


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    wf = json.load(open(sys.argv[1], encoding="utf-8"))
    if "nodes" in wf and "links" in wf:
        print("✗ هذه صيغة الواجهة (UI) لا API. صدّرها من ComfyUI بخيار Export (API)."); sys.exit(1)
    models, loras, custom, savers, knobs, paid, warns = [], [], [], [], [], [], []
    for nid, node in wf.items():
        if not isinstance(node, dict) or "class_type" not in node:
            continue
        ct, inp = node["class_type"], node.get("inputs", {})
        for k, v in inp.items():
            if k in LOADER_DIR and isinstance(v, str):
                (loras if k == "lora_name" else models).append((nid, ct, v, LOADER_DIR[k]))
            if k in TEMPLATED and not isinstance(v, list):
                knobs.append((nid, ct, k, str(v)[:60]))
        if ct.startswith("Lora") and "lora_name" in inp:
            loras[-1] = loras[-1] + (inp.get("strength_model"), inp.get("strength_clip"))
        if ct in SAVERS or ct.startswith("Save"):
            savers.append((nid, ct))
        if not ct.startswith(CORE_PREFIXES):
            custom.append((nid, ct))
        if any(h in ct for h in PAID_HINTS) and not ct.startswith(("Wan", "Hunyuan", "Load", "CLIP")):
            paid.append((nid, ct))
        if ct == "EmptyLatentImage" and isinstance(inp.get("batch_size"), int) and inp["batch_size"] > 4:
            warns.append(f"العقدة {nid}: EmptyLatentImage بـ batch_size={inp['batch_size']}: إن كان هذا فيديو فهو فخّ (صور تومض). استعمل latent فيديو (length).")
    if "--json" in sys.argv:
        print(json.dumps(dict(models=models, loras=loras, custom_nodes=custom, savers=savers, knobs=knobs,
                              paid=paid, warnings=warns), ensure_ascii=False, indent=1)); return
    print(f"عقد: {sum(1 for n in wf.values() if isinstance(n, dict))}")
    print("\nالنماذج المطلوبة (ضعها في ComfyUI/models/<المجلد>/، وتحقّق من رخصتها):")
    for nid, ct, name, d in models: print(f"  [{nid}] {ct}: {name}  ← models/{d}/")
    if loras:
        print("\nLoRA (سجّل الاسم والقوة):")
        for l in loras: print(f"  [{l[0]}] {l[2]}" + (f"  model={l[4]} clip={l[5]}" if len(l) > 4 else ""))
    print("\nعقد الحفظ (output_node = رقم العقدة كنص، اختر النهائية):")
    for nid, ct in savers: print(f'  "{nid}"  {ct}')
    if not savers: warns.append("لا توجد عقدة حفظ: لن يخرج ملف.")
    print("\nالعقد القابلة للتعديل (نص، بذرة، أبعاد…):")
    for nid, ct, k, v in knobs: print(f"  [{nid}] {ct}.{k} = {v}")
    if custom:
        print("\n⚠ عقد خارجية (custom nodes) = كود Python يُثبَّت ويعمل على جهازك. لا تُثبَّت إلا بإذن وبعد مراجعة مستودعها:")
        for nid, ct in custom: print(f"  [{nid}] {ct}")
    if paid:
        print("\n💲 عقد Partner/API مستضافة (تحتاج حساب Comfy ورصيداً مدفوعاً؛ ليست مجانية ولا محلية):")
        for nid, ct in paid: print(f"  [{nid}] {ct}")
    for w in warns: print("\n✗ " + w)
    print("\nالنتيجة:", "revise" if (warns or custom or paid) else "pass")


if __name__ == "__main__":
    main()
