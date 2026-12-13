#!/bin/bash
# شورتس «القطة وهدايا الميلاد» (≈30 ث رأسي): مقاطع من الخط الزمني نفسه بكاميرا 9:16، وصوتها من out/mix.wav بالقطع نفسها.
set -e
cd "$(dirname "$0")"
SEG="0:8 11.4:15.8 31:39.2 48:55.6 58.4:60"
i=0; LIST=out/sv_list.txt; : > $LIST; AF=""; IN=""
for s in $SEG; do
  a=${s%%:*}; b=${s##*:}
  python3 render.py --video out/sv_$i.mp4 --vertical --from $a --to $b --workers 4
  ffmpeg -v error -y -i out/mix.wav -ss $a -to $b -c:a pcm_s16le out/sa_$i.wav
  echo "file 'sv_$i.mp4'" >> $LIST; IN="$IN -i out/sa_$i.wav"; AF="$AF[$i:a]"; i=$((i+1))
done
ffmpeg -v error -y -f concat -safe 0 -i $LIST -c copy out/sv_all.mp4
ffmpeg -v error -y $IN -filter_complex "${AF}concat=n=$i:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[a]" -ar 48000 out/sa_all.wav
ffmpeg -v error -y -i out/sv_all.mp4 -i out/sa_all.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "out/القطة-وهدايا-الميلاد-شورتس.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 "out/القطة-وهدايا-الميلاد-شورتس.mp4"
