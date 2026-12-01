# coding: utf-8
"""
بديل حرّ تجارياً لكاشف InsightFace (نماذجه للاستعمال غير التجاري فقط).
- إن أُعطيت نقاط الوجه الخمس يدوياً (LP_PTS5 = ملف JSON: {"w":..,"h":..,"pts":[[عين يسرى],[عين يمنى],[أنف],[فم يسار],[فم يمين]]})
  وكانت الصورة بنفس المقاس، تُستعمل كما هي — مثالي لشخصياتنا الكرتونية لأننا نعرف إحداثيات عيونها من الـ SVG.
- وإلا: كاشف Haar المدمج في OpenCV (BSD) يعطي مربع الوجه، ونقدّر منه النقاط الخمس؛
  ثم يصقلها نموذج المعالم الخاص بـ LivePortrait (landmark.onnx) إلى 203 نقطة.
"""
import json, os
import cv2
import numpy as np


class _Face(dict):
    __getattr__ = dict.get


class FreeFaceAnalysis:
    def __init__(self, **kwargs):
        self.det = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_default.xml'))
        self.manual = None
        p = os.environ.get('LP_PTS5')
        if p and os.path.exists(p):
            self.manual = json.load(open(p))

    def prepare(self, *a, **k): pass
    def warmup(self): pass

    @staticmethod
    def _pts_from_box(x, y, w, h):
        return np.array([[x + .32 * w, y + .40 * h], [x + .68 * w, y + .40 * h], [x + .50 * w, y + .58 * h],
                         [x + .36 * w, y + .76 * h], [x + .64 * w, y + .76 * h]], dtype=np.float32)

    def get(self, img_bgr, **kwargs):
        h, w = img_bgr.shape[:2]
        m = self.manual
        if m and m['w'] == w and m['h'] == h:
            pts = np.array(m['pts'], dtype=np.float32)
        else:
            g = cv2.equalizeHist(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY))
            faces = self.det.detectMultiScale(g, scaleFactor=1.1, minNeighbors=5, minSize=(max(40, w // 8), max(40, w // 8)))
            if len(faces) == 0:
                # إطار مقصوص مسبقاً على الوجه (مثل فيديوهات القيادة 512×512): نفترض الوجه في منتصفه
                pts = self._pts_from_box(.2 * w, .18 * h, .6 * w, .68 * h)
            else:
                x, y, bw, bh = max(faces, key=lambda f: f[2] * f[3])
                pts = self._pts_from_box(x, y, bw, bh)
        x0, y0 = pts.min(0); x1, y1 = pts.max(0)
        return [_Face(bbox=np.array([x0, y0, x1, y1]), landmark_2d_106=pts, kps=pts)]
