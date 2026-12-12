#!/bin/bash
# التركيب النهائي: افتتاحية ثانيتين من لحظة الهرع (23.8–25.8، مقرّبة) ثم الحلقة كاملة، بالصوت نفسه.
#   bash assemble.sh MUSIC.wav   (بعد render.py --video out/full-silent.mp4 و --shorts out/shorts-silent.mp4)
set -e
cd "$(dirname "$0")"
T=$(mktemp -d)
python3 mix_audio.py "$1" $T/mix.wav
ffmpeg -v error -y -ss 23.8 -t 2 -i $T/mix.wav -af "afade=t=out:st=1.75:d=0.25" $T/open.wav
ffmpeg -v error -y -i $T/open.wav -i $T/mix.wav -filter_complex "[0:a][1:a]concat=n=2:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" $T/final.wav
for kind in full shorts; do
  if [ $kind = full ]; then Z="crop=1372:772:548:258,scale=1920:1080"; NAME="سند-يضيع-في-السوق"; else Z="crop=830:1476:125:222,scale=1080:1920"; NAME="سند-يضيع-في-السوق-شورتس"; fi
  ffmpeg -v error -y -i out/$kind-silent.mp4 -i $T/final.wav -filter_complex \
    "[0:v]trim=23.8:25.8,setpts=PTS-STARTPTS,$Z,setsar=1[o];[0:v]setsar=1[m];[o][m]concat=n=2:v=1:a=0[v]" \
    -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest "out/$NAME.mp4"
done
python3 /home/user/mirai-sanad-series/.claude/skills/lahn/scripts/lahn.py check $T/final.wav | tail -1
rm -rf $T
