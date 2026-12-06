#!/usr/bin/env bash
# Render every scene in parallel, then join them into one looping MP4.
# Usage: bash scripts/build_loop.sh [tiramisu|sieve]   (optional alternative for scene 4)
set -e
cd "$(dirname "$0")/.."
mkdir -p build
for i in 0 1 2 3 4; do
  if [ "$i" = 3 ] && [ -n "$1" ]; then python3 scripts/render.py scene 3 "$1" 2>/dev/null &
  else python3 scripts/render.py scene $i 2>/dev/null & fi
done
wait
S3=v3; [ -n "$1" ] && S3="v3_$1"
printf "file 'v0.mp4'\nfile 'v1.mp4'\nfile 'v2.mp4'\nfile '%s.mp4'\nfile 'v4.mp4'\n" "$S3" > build/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i build/list.txt -c copy -movflags +faststart build/isha-winter-loop.mp4
echo "Done: build/isha-winter-loop.mp4"
