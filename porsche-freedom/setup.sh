#!/bin/bash
# Holt Blender (Python-Paket), Modelle, Texturen und Schrift. Sketchfab braucht SKETCHFAB_TOKEN oder einen Proxy, der ihn einsetzt.
set -e; cd "$(dirname "$0")"; mkdir -p work out models tex font ref
python3 -m venv bv; bv/bin/pip install -q bpy==5.3.1 numpy scipy pillow opencv-python-headless OpenEXR
m(){ mkdir -p models/$2; u=$(curl -s https://api.sketchfab.com/v3/models/$1/download -H "Authorization: Token ${SKETCHFAB_TOKEN:-x}" | python3 -c "import json,sys;print(json.load(sys.stdin)['glb']['url'])"); curl -s -o models/$2/m.glb "$u"; }
m bbb0f6181a52416bb776713cfd4987dd carA; m c9cadc2f026946da8cf9715a683739e9 cessna; m 2a64abf0866a405c865466c7642ca689 jetA
for t in mud_cracked_dry_riverbed_002 aerial_sand; do for k in Diffuse Displacement; do
 curl -s -o tex/${t}_$k.jpg "$(curl -s https://api.polyhaven.com/files/$t | python3 -c "import json,sys;print(json.load(sys.stdin)['$k']['2k']['jpg']['url'])")"; done; done
mkdir -p hdri; for t in mud_cracked_dry_03 dry_ground_01; do for k in Diffuse Displacement; do
 curl -s -o tex/${t}_$k.jpg "$(curl -s https://api.polyhaven.com/files/$t | python3 -c "import json,sys;print(json.load(sys.stdin)['$k']['4k']['jpg']['url'])")"; done; done
curl -s -o hdri/syferfontein_0d_clear_puresky.hdr "$(curl -s https://api.polyhaven.com/files/syferfontein_0d_clear_puresky | python3 -c "import json,sys;print(json.load(sys.stdin)['hdri']['8k']['hdr']['url'])")"
curl -s -o font/YujiBoku-Regular.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/yujiboku/YujiBoku-Regular.ttf
echo "Jetzt Referenzbild ref/f_0.1.png (Frame bei 0,1 s) ablegen, dann: bv/bin/python solve.py && bv/bin/python prep.py"
