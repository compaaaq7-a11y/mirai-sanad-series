#!/usr/bin/env bash
# tools/story-score.sh: builds audio/story.wav (35 s) for templates/story-v.js from ffmpeg tones and filtered noise only (nothing
# sampled or downloaded: yours to use anywhere). Three layers: a pizzicato music bed that follows the story (bright → minor at the
# night low point → warm major for the payoff), a bass drone, and sound effects on the cuts (whoosh on whips, a pop on the smash,
# a tiny bell for the turn, footsteps on the walks, a shimmer on the flash). Re-time the CUES lines to your own SHOTLIST.
# With a real voice: put it in audio/voice.wav and use the voice/music/sfx lines in templates/story.html (STORY.md "Sound").
set -e
cd "$(dirname "$0")/.."; mkdir -p audio
DUR=${DUR:-35}
IN=(); FC=""; n=0
ms() { awk "BEGIN{printf \"%d\", $1*1000}"; }
add() { # add <freq> <start s> <dur s> <vol>   one plucked sine note
  IN+=(-f lavfi -t "$3" -i "sine=f=$1:r=32000"); FC+="[$n:a]afade=t=out:st=0:d=$3:curve=exp,volume=$4,adelay=$(ms $2)|$(ms $2)[a$n];"; n=$((n+1)); }
noise() { # noise <start> <dur> <vol> <lowpass> <highpass>   filtered noise: whoosh, footstep, pop
  IN+=(-f lavfi -t "$2" -i "anoisesrc=c=pink:r=32000:a=0.9"); FC+="[$n:a]highpass=f=$5,lowpass=f=$4,afade=t=in:st=0:d=0.04,afade=t=out:st=0:d=$2:curve=exp,volume=$3,adelay=$(ms $1)|$(ms $1)[a$n];"; n=$((n+1)); }
tune() { # tune <start> <step> <vol> f1 f2 ... (0 = rest)
  local t=$1 st=$2 v=$3; shift 3; for f in "$@"; do [ "$f" != 0 ] && add "$f" "$t" 0.6 "$v"; t=$(awk "BEGIN{print $t+$st}"); done; }
# MUSIC: hook + build (C major pentatonic, busy), low point (A minor, slow), turn (rising), payoff (warm, C major)
tune 0    0.3 0.22 523 659 784 659 880 784 659 587 523 659 784 880 784 659 587 523 440 523 587 659 523 440 392 440 523 440 392 330 392 440 392 330 294 330 392 330 294 262 294 330 262 247 220 247 262
tune 14.1 0.6 0.2  220 262 330 262 247 0 220 196 220 0
tune 17.9 0.3 0.2  330 392 440 523 440 392 440 523 587 659 587 523 659 784 880 784 659 784 880 1047 880 784 659 784
tune 25.1 0.3 0.24 523 784 659 784 1047 784 659 784 880 1047 880 784 659 523 659 784 880 784 659 523 659 784 1047 784 659 523 659 784 1047 1047
add 131 0 7 0.16; add 110 7 7.1 0.16; add 110 14.1 3.8 0.2; add 87 14.1 3.8 0.12; add 98 17.9 7.2 0.16; add 131 25.1 9.9 0.18
# CUES (seconds = shot starts in templates/story-v.js)
noise 0.0 0.5 0.5 5000 700                                    # hook: Dot's leap
for c in 1.8 6.8; do noise $c 0.32 0.65 7000 900; done   # whip-pans
noise 25.1 0.16 1.0 900 60                                     # smash-cut pop
for s in 1.9 2.15 2.4 2.65 2.9 3.15 3.4 14.2 14.5 14.8 15.1 15.4 15.7 21.6 21.9 22.2 22.5 22.8 23.1; do noise $s 0.05 0.55 1800 300; done   # footsteps
for b in 19.9 20.3 20.7 21.0; do add 2637 $b 0.5 0.12; add 3951 $b 0.4 0.06; done   # the tiny bell
add 1319 28.5 1.2 0.18; add 1760 28.6 1.2 0.12              # card chime: next morning
add 1568 30.5 1.4 0.12; add 2093 30.55 1.4 0.08; add 2637 30.6 1.4 0.06   # flash shimmer
M=""; for i in $(seq 0 $((n-1))); do M="$M[a$i]"; done
ffmpeg -loglevel error -y "${IN[@]}" -filter_complex "${FC}${M}amix=inputs=$n:normalize=0:duration=longest,alimiter=limit=0.9,atrim=0:$DUR,apad=whole_dur=$DUR,afade=t=out:st=$((DUR-2)):d=2,loudnorm=I=-18:TP=-2,aresample=22050" -ac 1 audio/story.wav
echo "story-score: audio/story.wav ($DUR s)"
