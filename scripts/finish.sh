#!/bin/sh
# Exact master_pack.zip cinema grade (soft bloom, lifted blacks, saturation, vignette, -14 LUFS) — ZERO captions!
# Usage: sh scripts/finish.sh frames_dir audio/vo.mp3 audio/sfx_bed.wav out/cap-never-went-back-toy3d.mp4
set -e
FRAMES="$1"
VO="$2"
SFX="$3"
OUT="$4"

mkdir -p "$(dirname "$OUT")"
ffmpeg -y -framerate 30 -i "$FRAMES/f_%04d.png" -i "$VO" -i "$SFX" -filter_complex \
"[0:v]format=gbrp,split[a][b];\
[b]curves=all='0/0 0.7/0.2 1/1',gblur=sigma=14[g];\
[a][g]blend=all_mode=screen:all_opacity=0.30,\
curves=all='0/0.04 0.25/0.23 0.75/0.79 1/0.96',\
eq=saturation=1.08,vignette=PI/6,format=yuv420p[v];\
[1:a]volume=1.0[vo];[2:a]volume=0.80[sfx];\
[vo][sfx]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0,\
loudnorm=I=-14:TP=-1.5:LRA=4[au]" \
-map "[v]" -map "[au]" -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 44100 -movflags +faststart -shortest "$OUT"
