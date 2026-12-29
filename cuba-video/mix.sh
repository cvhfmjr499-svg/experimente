#!/bin/bash
# Voice + music under the rendered video: ./mix.sh cuba_v5.mp4  ->  cuba_v5_music.mp4
# The song starts 21 beats (9.0 s) in, so its drop falls at 9.0 s.
# Calm part: the voice leads, the sound lies quietly under it and dips a little more while she speaks. From the drop on: the sound at full level with clearly audible effects (sfx.wav from edit.py), and it steps back a little around each cut (duck.wav).
set -e; V=$1; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V"); F=$(python3 -c "print($D-1.5)")
ffmpeg -nostdin -v error -y -i voice.wav -i hf/assets/music/dark.wav -i sfx.wav -i duck.wav -filter_complex "
[0:a]aresample=44100,aformat=channel_layouts=stereo,highpass=f=80,acompressor=threshold=-26dB:ratio=3:attack=5:release=90:makeup=1,volume=15dB,alimiter=limit=0.68:attack=3:release=50:level=disabled,asplit=3[v][key][vs];
[1:a]aformat=channel_layouts=stereo,atrim=start=9,asetpts=PTS-STARTPTS,asplit=2[m1][m2];
[m1]volume='if(lt(t,8.8),0.24,0)':eval=frame,afade=t=in:d=0.2[q];
[q][key]sidechaincompress=threshold=0.05:ratio=2.5:attack=10:release=200[calm];
[3:a]aresample=44100,aformat=channel_layouts=stereo[du];
[m2]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo[mm];[mm][du]amultiply,volume='if(lt(t,8.8),0,0.56)':eval=frame,afade=t=out:st=$F:d=1.5,acompressor=threshold=-24dB:ratio=3:attack=10:release=120:makeup=4,volume=2dB[drop];
[2:a]aresample=44100,aformat=channel_layouts=stereo,volume=${SFX:--4}dB,asplit=2[fx][fs];
[calm][drop]amix=inputs=2:duration=longest:normalize=0,asplit=2[mu][ms];
[v][mu][fx]amix=inputs=3:duration=longest:normalize=0,alimiter=limit=0.62:attack=5:release=60:level=disabled,aresample=176400,alimiter=limit=0.68:attack=1:release=25:level=disabled,aresample=44100[a]" \
 -map "[a]" -t $D -ar 44100 mix.wav -map "[vs]" -t $D stem_voice.wav -map "[ms]" -t $D stem_music.wav -map "[fs]" -t $D stem_sfx.wav
ffmpeg -nostdin -v error -y -i "$V" -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "${V%.mp4}_music.mp4"
