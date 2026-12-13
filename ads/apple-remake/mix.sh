#!/bin/bash
# مزج «يا تفاحة يا حمرا»: أغنية المستخدم كاملة + مؤثرات CC0 خفيفة (freesound) ← out/mix.wav (‎-14 LUFS)
# الأغنية مستخرجة من الفيديو المنشور (2 ديسمبر): out/song.wav
set -e
cd "$(dirname "$0")"
S=sfx
# (ملف، بداية القصّ، مدة، وقت الظهور، كسب dB)
EV=(
  "fs538152 0 0.45 8.55 2"      # حفيف خلف النافورة (قبل ظهور القنفذ)
  "fs538152 0 0.45 9.05 0"
  "fs741368 0 0.25 9.95 -6"     # «بوب» القنفذ يطلّ
  "fs570301 0.5 1.0 10.4 4"     # شمشمة القنفذ
  "fs277291 0 1.0 14.0 -8"      # التفاحة الصفراء تقفز
  "fs506545 0 0.11 15.0 -8"     # تستقرّ على الغصن
  "fs735366 1.0 2.2 10.9 2"     # هديل يُسمع قبل ظهور الهدهد
  "fs414671 0 1.1 11.3 16"      # خفق أجنحة: يهبط إلى الدرابزين
  "fs414671 0 1.1 13.9 16"      # يطير بالخضراء
  "fs506545 0 0.11 14.9 -8"     # الخضراء تستقرّ
  "fs60002 0 0.44 41.1 -8"      # القنفذ يتدحرج
  "fs60002 0 0.44 42.6 -8"
  "fs880771 0 1.3 45.6 -6"      # لمعة الحمراء
  "fs880771 0 1.3 47.6 -6"      # الصفراء
  "fs880771 0 1.3 49.7 -6"      # الخضراء
  "fs414671 0 1.1 50.4 16"      # الهدهد يهبط إلى الأصيص
  "fs414671 0 1.1 51.4 16"
  "fs880771 0 1.0 66.1 -9"
  "fs880771 0 1.0 66.7 -9"
  "fs880771 0 1.0 67.8 -9"
)
ins=(-i out/song.wav)
flt=""
mixin="[0:a]"
n=1
for e in "${EV[@]}"; do
  read -r f ss du at g <<<"$e"
  ins+=(-i "$S/$f.mp3")
  ms=$(python3 -c "print(int($at*1000))")
  flt+="[$n:a]atrim=$ss:$(python3 -c "print($ss+$du)"),asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo,afade=t=out:st=$(python3 -c "print(max(0,$du-0.08))"):d=0.08,volume=${g}dB,adelay=${ms}|${ms}[e$n];"
  mixin+="[e$n]"
  n=$((n + 1))
done
flt+="${mixin}amix=inputs=$n:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[out]"
ffmpeg -y -loglevel error "${ins[@]}" -filter_complex "$flt" -map "[out]" -ar 48000 out/mix.wav
echo "← out/mix.wav"
