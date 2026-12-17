#!/bin/sh
# final.sh "shot1 shot2 ..."  - run from the film folder (sh/bash; under zsh call it as a script, don't paste).
# One fresh Blender process per shot (keeps memory and frame times flat). Per-shot log in
# render/final_<shot>.log. When everything has run, render/final_done.txt lists each shot in the order given
# with its time, any FAILED shots, and the total wall time. Start it with nohup / in the background.
set -u
mkdir -p render/final
rm -f render/final_done.txt
t0=$(date +%s); rep=""; bad=0
for s in $1; do
  log="render/final_$s.log"
  blender -b --factory-startup -P film.py -- --shot "$s" --out render/final > "$log" 2>&1
  line=$(grep -h "shot $s done:" "$log" | tail -1)
  if [ -z "$line" ] || grep -q "Traceback\|^Error" "$log"; then
    line="[film] shot $s FAILED - see $log"; bad=1
  fi
  rep="$rep$line
"
done
t1=$(date +%s)
printf "%stotal %d s (%d min), frames on disk: %s\n" "$rep" $((t1-t0)) $(((t1-t0)/60)) "$(ls render/final/frame_*.png 2>/dev/null | wc -l | tr -d ' ')" > render/final_done.txt
[ $bad -eq 0 ] || echo "SOME SHOTS FAILED" >> render/final_done.txt
