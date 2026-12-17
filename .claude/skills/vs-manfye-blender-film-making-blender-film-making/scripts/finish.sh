#!/bin/sh
# finish.sh <frames_dir> <out.mp4> [soundtrack.wav] [target_lufs=-16]
# Frames -> H.264 with a touch of film grain (hides 8-bit banding in dark gradients); the soundtrack is
# measured and gained to the target loudness rather than compressed.
set -eu
d=$1; out=$2; wav=${3:-}; target=${4:--16}
vf="noise=alls=2:allf=t,format=yuv420p"
if [ -n "$wav" ]; then
  i=$(ffmpeg -hide_banner -nostats -i "$wav" -af ebur128 -f null - 2>&1 | awk '/^ +I:/{v=$2} END{print v}')
  g=$(awk -v t="$target" -v i="$i" 'BEGIN{printf "%.1f", t-i}')
  ffmpeg -v error -y -framerate 24 -i "$d/frame_%04d.png" -i "$wav" -vf "$vf" -c:v libx264 -preset slow -crf 16 \
    -af "volume=${g}dB" -c:a aac -b:a 192k -movflags +faststart -shortest "$out"
  echo "soundtrack $i LUFS, gain ${g} dB"
else
  ffmpeg -v error -y -framerate 24 -i "$d/frame_%04d.png" -vf "$vf" -c:v libx264 -preset slow -crf 16 -movflags +faststart "$out"
fi
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of default=nw=1 "$out"
