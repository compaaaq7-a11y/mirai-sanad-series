#!/bin/bash
# bash run.sh OUTDIR ← يرسم 450 إطاراً (30/ث) بأربعة عمّال، ثم يرمّز ويضيف موسيقى Mixkit «Kidding Around» المرخّصة
set -e
D=$1; FPS=30; N=600; WK=4
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$D/f"
step=$(( (N + WK - 1) / WK ))
for w in $(seq 0 $((WK-1))); do
  a=$((w*step)); b=$(( a+step < N ? a+step : N ))
  ( python3 "$HERE/race.py" "$D/f" $FPS $a $b && cd "$HERE/../mv2" && VW=1080 VH=1920 node render_frames.js "$D/f" $a $b ) &
done
wait
ffmpeg -y -loglevel error -framerate $FPS -i "$D/f/%05d.jpg" -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p "$D/video.mp4"
ffmpeg -y -loglevel error -ss 1.0 -t 20 -i "$HERE/music/mk-3.mp3" -af "afade=t=in:d=0.15,afade=t=out:st=18.6:d=1.4,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 "$D/music.wav"
ffmpeg -y -loglevel error -i "$D/video.mp4" -i "$D/music.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$D/bird-race-intro.mp4"
