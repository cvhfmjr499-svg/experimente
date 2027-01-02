#!/bin/bash
# Setzt gerenderte EXR-Bilder und Ton zum fertigen Video zusammen. Im Ordner mit work/ und vid/ starten.
set -e
PY=${PY:-bv/bin/python}; mkdir -p vid/png
ls vid/final/????.exr | xargs -P 4 -I{} sh -c 'b=$(basename {} .exr); n=$(echo $b | sed "s/^0*//"); '"$PY"' work/post_v.py {} vid/png/$b.png ${n:-0} voll'
ffmpeg -v error -y -framerate 30 -i vid/png/%04d.png -i vid/ton.wav -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf "scale=out_color_matrix=bt709" -c:a aac -b:a 256k -movflags +faststart -t 4 vid/porsche_4s.mp4
