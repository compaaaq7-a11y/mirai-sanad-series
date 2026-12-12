#!/bin/bash
# مزج «الكعكة الواحدة»: موسيقى lahn + مؤثرات CC0 (freesound 334210 «Eating Biscuit»، 452371 «Small Bell»، 60002 whoosh)
set -e
cd "$(dirname "$0")"
ffmpeg -v error -y -i music/pastel-cookie.wav -i sfx/biscuit.mp3 -i sfx/ding.mp3 -i sfx/whoosh.mp3 -filter_complex "
[0]aformat=channel_layouts=stereo,volume=-2dB[m];
[1]atrim=0.70:1.05,asetpts=PTS-STARTPTS,afade=t=out:st=0.25:d=0.1,volume=6dB,adelay=10250|10250,aformat=channel_layouts=stereo[crack];
[1]atrim=1.42:1.95,asetpts=PTS-STARTPTS,afade=t=out:st=0.4:d=0.13,volume=6dB,adelay=27500|27500,aformat=channel_layouts=stereo[chomp];
[2]atrim=0:1.6,asetpts=PTS-STARTPTS,afade=t=out:st=1.1:d=0.5,volume=-4dB,adelay=23300|23300,aformat=channel_layouts=stereo[ding];
[3]volume=-8dB,adelay=22400|22400,aformat=channel_layouts=stereo[wh1];
[3]volume=-12dB,adelay=17400|17400,aformat=channel_layouts=stereo[wh2];
[m][crack][chomp][ding][wh1][wh2]amix=inputs=6:normalize=0,atrim=0:30,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map "[a]" -ar 48000 out/mix.wav
ffmpeg -v error -y -i out/silent.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "out/الكعكة-الواحدة.mp4"
ffmpeg -v error -i "out/الكعكة-الواحدة.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
