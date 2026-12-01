#!/usr/bin/env bash
# تثبيت LivePortrait في مجلد عمل مؤقت (خارج المستودع) مع الكاشف الحرّ بدل InsightFace غير التجاري.
#   bash .claude/skills/liveportrait/setup.sh <مجلد_العمل>
# يحتاج: github.com و huggingface.co (مسموحان). PyTorch موجود عادةً في البيئة؛ إن لم يوجد ثبّته للمعالج.
set -euo pipefail
W=${1:?مجلد العمل}; HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$W"
[ -d "$W/lp/.git" ] || git clone -q --depth 1 https://github.com/KlingTeam/LivePortrait.git "$W/lp"
python3 -c "import torch" 2>/dev/null || pip install -q torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -q tyro rich pykalman imageio-ffmpeg ffmpeg-python scikit-image pyyaml scipy imageio huggingface_hub
# OpenCV و onnxruntime: لا تثبّت نسخة ثانية فوق الموجودة (نسختان من OpenCV تُفسدان cv2)
python3 -c "import cv2; cv2.CascadeClassifier" 2>/dev/null || pip install -q opencv-contrib-python-headless
python3 -c "import onnxruntime" 2>/dev/null || pip install -q onnxruntime
# الرقعة: كاشف حرّ (نقاط يدوية للكرتون، أو Haar من OpenCV) بدل InsightFace
cp "$HERE/patch/face_analysis_free.py" "$W/lp/src/utils/"
python3 - "$W/lp/src/utils/cropper.py" <<'EOF'
import sys; p=sys.argv[1]; s=open(p).read()
if 'FreeFaceAnalysis' not in s:
    a=s.index('        self.face_analysis_wrapper = FaceAnalysisDIY('); b=s.index('        self.face_analysis_wrapper.warmup()')
    s=s[:a]+'        from .face_analysis_free import FreeFaceAnalysis  # بديل حرّ لـ InsightFace (غير تجاري)\n        self.face_analysis_wrapper = FreeFaceAnalysis()\n'+s[b:]
    s=s.replace('from .face_analysis_diy import FaceAnalysisDIY\n',''); open(p,'w').write(s)
print('cropper patched')
EOF
# الأوزان الأساسية فقط (605MB) — لا ننزّل insightface
HF_HUB_DISABLE_XET=1 python3 - "$W/lp" <<'EOF'
import sys; from huggingface_hub import hf_hub_download
for f in ['base_models/appearance_feature_extractor.pth','base_models/motion_extractor.pth','base_models/spade_generator.pth',
          'base_models/warping_module.pth','retargeting_models/stitching_retargeting_module.pth','landmark.onnx']:
    hf_hub_download('KlingTeam/LivePortrait','liveportrait/'+f, local_dir=sys.argv[1]+'/pretrained_weights')
print('weights ok')
EOF
cp "$HERE"/templates/*.pkl "$W/lp/assets/examples/driving/" 2>/dev/null || true
echo "جاهز: cd $W/lp && python3 inference.py -s صورة.jpg -d assets/examples/driving/d0.mp4 -o out --flag-force-cpu"
