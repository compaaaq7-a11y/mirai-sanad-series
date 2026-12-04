#!/usr/bin/env python3
"""استنساخ صوت (بإذن صاحبه فقط) بنموذج Chatterbox Multilingual — MIT، مجاني، محلي على المعالج، يدعم العربية.

  ‎$VENV/bin/python -I docs/voices/clone/clone.py <عيّنة wav 10–20 ث> <مجلد الإخراج> "جملة ١" "جملة ٢" ...

الإعداد في docs/voices/clone/README.md. الناتج فيه علامة مائية خفية (Perth) تبيّن أنه مولَّد.
"""
import sys, os, time, warnings
os.environ.setdefault('HF_HUB_DISABLE_XET', '1')   # خادم Xet محجوب في البيئة السحابية
warnings.filterwarnings('ignore')
import soundfile as sf
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

ref, out, texts = sys.argv[1], sys.argv[2], sys.argv[3:]
EXAG = float(os.environ.get('EXAG', 0.4))   # 0.3 هادئ/حزين … 0.7 حماسي
CFG = float(os.environ.get('CFG', 0.5))     # أقل = أبطأ وأهدأ
os.makedirs(out, exist_ok=True)
m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
for i, txt in enumerate(texts, 1):
    t = time.time()
    wav = m.generate(txt, language_id='ar', audio_prompt_path=ref, exaggeration=EXAG, cfg_weight=CFG)
    sf.write(os.path.join(out, f'line{i:02d}.wav'), wav.squeeze(0).numpy(), m.sr)
    print(i, f'{time.time() - t:.0f}s', txt, flush=True)
