# بيانات النشر (منشورة عبر publish/shorts/dua-desert.json)

انظر `publish/shorts/dua-desert.json` للعنوان والوصف والوسوم.
- الدعاء: «اللهم إني أسألك الهدى والتقى والعفاف والغنى» (مسلم)، «يا مقلب القلوب ثبت قلبي على دينك» (الترمذي).
- الصوت: `dua.txt` ← ar-SA-HamedNeural (‎-18٪، ‎-4Hz) ← `dua-voice.mp3`؛ يبدأ عند 10.6 ث مع ارتفاع الكفّين. فُحص بـ Whisper.
- الخلفية الصوتية: `python3 ambience.py`، ثم مزجها مع الصوت في `soundtrack.wav`.
- الإخراج: `node ../../.claude/skills/salam-skill/scripts/rec_html_par.mjs $PWD/dua.html $PWD/dua-desert.mp4 31 4 $PWD/soundtrack.wav`
