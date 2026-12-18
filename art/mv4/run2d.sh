#!/bin/bash
# bash run2d.sh OUTDIR  ← يرسم كل الإطارات (30 إطاراً/ث) بأربعة عمّال ثم يرمّز الفيديو ويضيف صوت الأغنية الأصلي دون تعديل
set -e
D=$1; FPS=30; N=2418; WK=4
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$D/f"
step=$(( (N + WK - 1) / WK ))
for w in $(seq 0 $((WK-1))); do
  a=$((w*step)); b=$(( a+step < N ? a+step : N ))
  ( python3 "$HERE/film.py" "$D/f" $FPS $a $b && cd "$HERE/../mv2" && VW=1080 VH=1920 node render_frames.js "$D/f" $a $b ) &
done
wait
ffmpeg -y -loglevel error -framerate $FPS -i "$D/f/%05d.jpg" -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -movflags +faststart "$D/video.mp4"
ffmpeg -y -loglevel error -i "$D/video.mp4" -ss 30.9 -t 80.6 -i "$SRC" -map 0:v -map 1:a -c:v copy -c:a copy -shortest "$D/mama-2d-flat.mp4"
