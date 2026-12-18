#!/bin/bash
# bash run.sh OUTDIR ← يرسم كل الإطارات (30/ث) بأربعة عمّال، ثم يرمّز ويضيف الأغنية كما هي (نسخ بلا إعادة ترميز)
set -e
D=$1; FPS=30; N=3181; WK=4
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$D/f"
step=$(( (N + WK - 1) / WK ))
for w in $(seq 0 $((WK-1))); do
  a=$((w*step)); b=$(( a+step < N ? a+step : N ))
  ( python3 "$HERE/milk.py" "$D/f" $FPS $a $b && cd "$HERE/../mv2" && VW=1080 VH=1920 node render_frames.js "$D/f" $a $b ) &
done
wait
ffmpeg -y -loglevel error -framerate $FPS -i "$D/f/%05d.jpg" -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -movflags +faststart "$D/video.mp4"
ffmpeg -y -loglevel error -i "$D/video.mp4" -i "$HERE/milk-song.mp3" -map 0:v -map 1:a -c:v copy -c:a copy -movflags +faststart "$D/milk-song-2d.mp4"
