#!/bin/bash
# 用法: bash scripts/mix_bgm.sh <人声wav> <输出wav> [背景乐wav]
# 作用: 人声前留 1.5 秒、后留 3 秒，垫古琴底乐(0.12)，淡入淡出
set -e
VOICE="$1"; OUT="$2"; BGM="${3:-/tmp/bgm.wav}"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VOICE")
TOTAL=$(python3 -c "print(round(float('$DUR')+4.5,2))")
ffmpeg -y -loglevel error -i "$VOICE" -i "$BGM" -filter_complex "
[0:a]aresample=44100,adelay=1500|1500,apad=pad_dur=3[v];
[1:a]aloop=loop=-1:size=2e9,atrim=0:${TOTAL},volume=0.12,afade=t=in:st=0:d=2,afade=t=out:st=$(python3 -c "print(round(float('$TOTAL')-4,2))"):d=4[m];
[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]" \
 -map "[a]" -ac 2 -ar 44100 "$OUT"
echo "$OUT  ${TOTAL}s"
