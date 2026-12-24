#!/bin/bash
# Voice + music under the rendered video: ./mix.sh aura_v2.mp4  ->  aura_v2_music.mp4
set -e; V=$1; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V"); F=$(python3 -c "print($D-1.3)")
ffmpeg -nostdin -v error -y -i hf/voice_lola.mp3 -ss 154.835 -i hf/assets/music/matryoshka.mp3 -filter_complex "[1:a]atrim=0:$D,asetpts=PTS-STARTPTS,volume=-16dB,afade=t=in:d=0.3,afade=t=out:st=$F:d=1.3[m];[0:a]aresample=44100,volume=4dB,apad[v];[v][m]amix=inputs=2:duration=shortest:normalize=0,acompressor=threshold=-24dB:ratio=3:attack=10:release=120:makeup=4,volume=2dB,alimiter=limit=0.7:attack=5:release=60:level=disabled[a]" -map "[a]" -t $D -ar 44100 mix.wav
ffmpeg -nostdin -v error -y -i "$V" -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "${V%.mp4}_music.mp4"
