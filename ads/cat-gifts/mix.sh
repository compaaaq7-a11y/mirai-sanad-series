#!/bin/bash
# مزج «القطة وهدايا الميلاد»: موسيقى lahn (ري الكبير 110bpm) + مؤثرات CC0 من freesound:
# مواء 448084 «Cute Kitten Meow» (البداية والنهاية: الحلقة تدور)، 479272 «New Cat Meow 1»، 110010 «cat meow II»؛
# جرس الميلاد 414316 «Christmas Bell 4» (رنّة واحدة عند الانتقال إلى الطاولة)؛ خطوات 119914 «Footsteps on Wooden Floor»؛
# ورق 344433 «Wrapping Paper Rustle» و353125 «Paper Rustle»؛ صندوق 95561 «cardboardbox.wav».
#   bash mix.sh out/video.mp4 out/القطة-وهدايا-الميلاد.mp4 [بداية نهاية]   ← للشورتس: مقطع من المسار نفسه
set -e
cd "$(dirname "$0")"
IN=${1:-out/video.mp4}; OUT=${2:-out/القطة-وهدايا-الميلاد.mp4}
S=sfx
d() { echo "adelay=$(printf '%.0f' "$(echo "$1*1000" | bc)")|$(printf '%.0f' "$(echo "$1*1000" | bc)")"; }
ffmpeg -v error -y -i music/cat-gifts.wav -i $S/fs448084.mp3 -i $S/fs479272.mp3 -i $S/fs110010.mp3 -i $S/fs414316.mp3 \
  -i $S/fs119914.mp3 -i $S/fs344433.mp3 -i $S/fs353125.mp3 -i $S/fs95561.mp3 -filter_complex "
[0]aformat=channel_layouts=stereo,volume=-3dB[m];
[1]asplit=2[mw1a][mw1b];
[mw1a]volume=5dB,$(d 0.0),aformat=channel_layouts=stereo[mw1];
[mw1b]volume=5dB,$(d 58.75),aformat=channel_layouts=stereo[mw4];
[2]volume=4dB,$(d 2.45),aformat=channel_layouts=stereo[mw2];
[3]volume=5dB,$(d 6.75),aformat=channel_layouts=stereo[mw3];
[4]atrim=0:2.45,asetpts=PTS-STARTPTS,afade=t=out:st=1.7:d=0.75,volume=-1dB,$(d 27.45),aformat=channel_layouts=stereo[bell];
[5]asplit=2[st1][st2];
[st1]atrim=0.5:3.9,asetpts=PTS-STARTPTS,afade=t=in:d=0.4,volume=-4dB,$(d 3.6),aformat=channel_layouts=stereo[steps1];
[st2]atrim=0.5:3.4,asetpts=PTS-STARTPTS,volume=-9dB,$(d 39.3),aformat=channel_layouts=stereo[steps2];
[6]asplit=6[p1][p2][p3][p4][p5][p6];
[p1]atrim=0.18:1.45,asetpts=PTS-STARTPTS,volume=-3dB,$(d 28.3),aformat=channel_layouts=stereo[r1];
[p2]atrim=1.61:3.5,asetpts=PTS-STARTPTS,volume=-5dB,$(d 29.6),aformat=channel_layouts=stereo[r2];
[p3]atrim=3.98:4.9,asetpts=PTS-STARTPTS,volume=-3dB,$(d 32.95),aformat=channel_layouts=stereo[r3];
[p4]atrim=3.98:4.9,asetpts=PTS-STARTPTS,volume=-3dB,$(d 35.95),aformat=channel_layouts=stereo[r4];
[p5]atrim=5.79:6.67,asetpts=PTS-STARTPTS,volume=-4dB,$(d 50.95),aformat=channel_layouts=stereo[r5];
[p6]atrim=5.79:6.67,asetpts=PTS-STARTPTS,volume=-4dB,$(d 54.8),aformat=channel_layouts=stereo[r6];
[7]asplit=4[q1][q2][q3][q4];
[q1]volume=-2dB,$(d 33.25),aformat=channel_layouts=stereo[pop1];
[q2]volume=-2dB,$(d 36.25),aformat=channel_layouts=stereo[pop2];
[q3]volume=-6dB,$(d 48.9),aformat=channel_layouts=stereo[take1];
[q4]volume=-6dB,$(d 53.95),aformat=channel_layouts=stereo[take2];
[8]asplit=5[b1][b2][b3][b4][b5];
[b1]atrim=0:0.6,asetpts=PTS-STARTPTS,volume=-9dB,$(d 12.55),aformat=channel_layouts=stereo[t1];
[b2]atrim=0:0.6,asetpts=PTS-STARTPTS,volume=-9dB,$(d 14.55),aformat=channel_layouts=stereo[t2];
[b3]atrim=1.82:2.5,asetpts=PTS-STARTPTS,volume=-13dB,$(d 19.35),aformat=channel_layouts=stereo[land];
[b4]atrim=0:0.6,asetpts=PTS-STARTPTS,volume=-9dB,$(d 40.8),aformat=channel_layouts=stereo[t3];
[b5]atrim=0:0.6,asetpts=PTS-STARTPTS,volume=-9dB,$(d 42.1),aformat=channel_layouts=stereo[t4];
[m][mw1][mw2][mw3][mw4][bell][steps1][steps2][r1][r2][r3][r4][r5][r6][pop1][pop2][take1][take2][t1][t2][land][t3][t4]amix=inputs=23:normalize=0,atrim=0:60,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map "[a]" -ar 48000 out/mix.wav
if [ -n "$3" ]; then exit 0; fi
ffmpeg -v error -y -i "$IN" -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$OUT"
ffmpeg -v error -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
