#!/bin/bash
# Song only, cut so the drop lands on the picture drop: ./mix.sh aura_v1.mp4 -> aura_v1_music.mp4
set -e; V=$1; read S0 END BLACK < song.txt
ffmpeg -nostdin -v error -y -ss $S0 -t $END -i hf/assets/music/matryoshka.mp3 -af "afade=t=in:d=0.25,afade=t=out:st=$BLACK:d=0.6,volume=-1.2dB,alimiter=limit=0.8:level=disabled" -ar 44100 mix.wav
ffmpeg -nostdin -v error -y -i "$V" -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart "${V%.mp4}_music.mp4"
