#!/usr/bin/env bash
# «لحن»: تجهيز ACE-Step 1.5 (رخصة MIT، الكود والنماذج) على المعالج بلا بطاقة رسوميات، محلياً ومجاناً.
# الاستعمال: bash setup.sh <مجلد_العمل>      (مثلاً مجلد الجلسة المؤقت)
# يحتاج نحو 11 غيغابايت: 6 للنماذج و5 للبيئة. لا ينزّل نموذج اللغة 1.7B (اختياري، بطيء جداً على المعالج).
set -euo pipefail
W="${1:?مجلد العمل}"
ACE="$W/ace"; V="$W/ace-venv"
COMMIT=ca1e85fe9430179831e6bc6be790c332190a3866          # النسخة التي جُرّبت في 11 ديسمبر 2026

if [ ! -d "$ACE/.git" ]; then
  git clone -q https://github.com/ace-step/ACE-Step-1.5.git "$ACE"
fi
git -C "$ACE" fetch -q --depth 1 origin "$COMMIT" 2>/dev/null || true
git -C "$ACE" checkout -q "$COMMIT"

if [ ! -x "$V/bin/python" ]; then
  python3.12 -m venv "$V"            # ACE-Step يتطلب بايثون أقل من 3.13
fi
# torch من PyPI (موقع pytorch غير مسموح في الشبكة)؛ الزوج 2.10.0 هو ما يطلبه المشروع، وأي زوج آخر لا يتوافق
"$V/bin/pip" install -q --no-cache-dir torch==2.10.0 torchaudio==2.10.0 \
  "transformers==4.57.6" "diffusers==0.39.0" "accelerate==1.16.0" einops==0.8.2 loguru==0.8.0 \
  vector-quantize-pytorch==1.34.1 torchao==0.16.0 numba==0.68.1 scipy==1.18.1 soundfile==0.14.0 \
  diskcache==5.6.3 toml==0.10.2 peft==0.22.0 pytorch-wavelets==1.3.0 PyWavelets==1.10.0 \
  matplotlib==3.11.2 "setuptools==71.1.0" huggingface_hub==0.36.2 typer-slim==0.24.0
"$V/bin/pip" install -q --no-cache-dir --no-deps -e "$ACE"

# النماذج من huggingface بروابط resolve العادية (خادم xet الذي تستعمله أداة التنزيل الرسمية غير مسموح)
M="$ACE/checkpoints"; mkdir -p "$M"
curl -sSL "https://huggingface.co/api/models/ACE-Music/Ace-Step1.5/tree/main?recursive=true" | python3 -c "
import json,sys
for f in json.load(sys.stdin):
    if f['type']=='file' and not f['path'].startswith(('acestep-5Hz-lm','.git')): print(f['path'], f.get('size',0))" |
while read -r p size; do
  if [ -f "$M/$p" ] && [ "$(stat -c %s "$M/$p")" = "$size" ]; then continue; fi
  mkdir -p "$M/$(dirname "$p")"
  curl -sSL --retry 4 -o "$M/$p" "https://huggingface.co/ACE-Music/Ace-Step1.5/resolve/main/$p"
done
rm -rf /root/.cache/pip
du -sh "$M" "$V"
echo "جاهز: $V/bin/python lahn.py gen --ace $ACE ..."
