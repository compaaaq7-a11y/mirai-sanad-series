# المصدر

- **الأصل:** مهارة «YouTube Content»، أرسلها المستخدم في 2026-12-08: SKILL.md وfetch_youtube.py وsave_analysis.py وsearch_knowledge.py وtest_fetch.py.
- **المراجعة:** قُرئت كل الملفات كاملة؛ لا تنزيل وتشغيل، ولا `eval`، ولا إرسال بيانات.
- **ما غيّرناه ولماذا:**
  - جلب البيانات صار عبر `googleapis.com` بدل yt-dlp وyoutube-transcript-api، اللتين تتصلان بـ youtube.com مباشرة وهذا يخالف قاعدة الأمان.
  - الأرشيف انتقل إلى `reports/competitors/youtube/`، فالمكان الأصلي `~/.claude/knowledge` يضيع مع الجلسة.
  - أضفنا فحص رقم الفيديو لمنع الكتابة خارج المجلد (path traversal).
  - حذفنا الاعتماد على `uv` وpyyaml.
  - استبدلنا `test_fetch.py` الشبكي بالاختبار `test_offline.py`.
  - كتبنا `analysis-modes.md` بأنفسنا لأنه لم يصل، وأضفنا أسلوب «معادلة الرواج».
