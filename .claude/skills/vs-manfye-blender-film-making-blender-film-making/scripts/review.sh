#!/bin/sh
# review.sh <frames_dir> <out_dir> [first] [last] [step=3] [cols=4]
#   Numbered sheets (cols x cols) of every <step>-th frame -> <out_dir>/sheet_NN.png. first/last default to
#   the lowest/highest frame number present, so partial frame sets work. cols=3 gives bigger tiles for faces.
# review.sh crop <frames_dir> <out.png> <frame> <w:h:x:y>
#   The same 1:1 crop from three consecutive frames side by side: grain that changes between them will
#   flicker in motion; detail that holds still is real. Sheets are downscaled and hide this - always crop
#   around lights, haze, eyes and fur before calling a shot clean.
# review.sh stills <stills_dir> <out.png> [cols=4]
#   Key-pose sheet from --stills / --frames output (<shot>_<frame>.png), sorted by frame number and labelled.
set -eu
if [ "$1" = "crop" ]; then
  d=$2; out=$3; f=$4; c=$5; in=""; n=0
  for g in $f $((f+1)) $((f+2)); do
    p=$(printf "%s/frame_%04d.png" "$d" "$g"); [ -f "$p" ] && in="$in -i $p" && n=$((n+1))
  done
  # shellcheck disable=SC2086
  ffmpeg -v error -y $in -filter_complex "$(i=0; s=""; while [ $i -lt $n ]; do s="$s[$i]crop=$c[c$i];"; i=$((i+1)); done; i=0; while [ $i -lt $n ]; do s="$s[c$i]"; i=$((i+1)); done; echo "${s}hstack=$n")" "$out"
  echo "$out"; exit 0
fi
if [ "$1" = "stills" ]; then
  d=$2; out=$3; cols=${4:-4}; tmp=$(mktemp -d); i=0
  for p in $(ls "$d"/*_[0-9][0-9][0-9][0-9].png | awk -F_ '{print $NF" "$0}' | sort -n | cut -d' ' -f2-); do
    b=$(basename "$p" .png)
    ffmpeg -v error -y -i "$p" -vf "scale=640:-1,drawtext=text='$b':x=8:y=8:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.5" "$(printf "%s/t_%03d.png" "$tmp" $i)"
    i=$((i+1))
  done
  rows=$(( (i + cols - 1) / cols ))
  ffmpeg -v error -y -i "$tmp/t_%03d.png" -frames:v 1 -vf "tile=${cols}x${rows}" "$out"
  rm -rf "$tmp"; echo "$out ($i stills)"; exit 0
fi
d=$1; o=$2
nums=$(ls "$d"/frame_*.png | sed 's/.*frame_0*\([0-9][0-9]*\)\.png/\1/' | sort -n)
first=${3:-$(echo "$nums" | head -1)}; last=${4:-$(echo "$nums" | tail -1)}; step=${5:-3}; cols=${6:-4}
w=$((1920/cols)); mkdir -p "$o"; per=$((cols*cols*step)); i=0; s=$first
while [ "$s" -le "$last" ]; do
  ffmpeg -v error -y -start_number "$s" -i "$d/frame_%04d.png" -frames:v 1 -vf \
    "select='not(mod(n\,$step))*lt(n\,$((last-s+1)))',setpts=N/TB,scale=$w:-1,drawtext=text='%{eif\:$s+n*$step\:d}':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.5,tile=${cols}x${cols}" \
    "$(printf "%s/sheet_%02d.png" "$o" "$i")"
  i=$((i+1)); s=$((s+per))
done
ls "$o"/sheet_*.png
