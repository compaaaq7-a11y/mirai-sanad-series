#!/bin/bash
# تحريك كامل: يقسم الإطارات إلى مقاطع، كل مقطع يُرسم ويُرمّز ثم تُحذف صوره.
# الاستخدام: bash run3d.sh OUTDIR TOTAL_FRAMES WORKERS [SEG]
OUT=$1; N=$2; W=${3:-3}; SEG=${4:-400}; FPS=25
mkdir -p $OUT
cd "$(dirname "$0")"
seg() { a=$1; b=$(( a + SEG < N ? a + SEG : N )); f=$(printf "%s/seg_%05d.mp4" $OUT $a)
  [ -s $f ] && return; d=$OUT/fr_$a; rm -rf $d
  node render3d.js film.js $d --range $a $b $FPS || { echo "FAIL $a"; return; }
  ffmpeg -loglevel error -y -framerate $FPS -start_number $a -i $d/%05d.jpg -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p $f && rm -rf $d
  echo "done $a-$b"; }
export -f seg; export OUT N SEG FPS
seq 0 $SEG $((N-1)) | xargs -P $W -I{} bash -c 'seg {}'
ls $OUT/seg_*.mp4 | sed "s/^/file '/; s/$/'/" > $OUT/list.txt
echo ALLDONE
