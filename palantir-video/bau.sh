#!/bin/bash
# ./bau.sh SOURCE_DIR SOUND.wav OUT.mp4 CACHE_DIR   picture, then all checks at the same time
set -e; python3 edit.py "$1" "$2" "$3" "$4" | grep -E 'FOREIGN|frames' || true
python3 pruefen.py "$3" "$2" "$4" "$1" > "$4/p1.txt" & python3 ../cuba-video/pruefe_blitze.py "$3" > "$4/p2.txt" & wait; grep -vE '^3/4.*[0-9] $' "$4/p1.txt"; cat "$4/p2.txt"
python3 ton.py "$2" "$3" "${3%.mp4}_ton.mp4"
