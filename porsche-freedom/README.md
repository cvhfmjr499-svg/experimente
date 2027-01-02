# Porsche, Cessna und Jet bei Sonnenuntergang

3D-Szene komplett aus Code (Blender als Python-Paket, Cycles), nach einem Referenz-TikTok von @sid_sanchez_3d. Auf der Tür steht ein rotes あ.

- `setup.sh` holt Blender, Modelle, Texturen und Schrift
- `solve.py` rechnet Kamera und Cessna-Lage aus gemessenen Bildpunkten aus
- `prep.py` macht das あ und misst die Himmelsfarben
- `scene.py <Shot A-F> <Prozent> <Samples> <ausgabe.exr>` baut und rendert ein Bild
- `post.py <ein.exr> <aus.png>` Lichtschein, Tonwerte, feines Korn


Version 2 (fotorealistischer):

- `berge.py` lädt echte Höhendaten der Black Rock Desert
- `prep2.py` misst die Belichtung am fotografierten Himmel
- `scene2.py` und `post2.py` wie oben, mit Himmelsfoto, Bodenrelief, Staub auf dem Lack und Filmkurve

Version 3 (aktuell): `scene3.py` und `post3.py` mit tief stehender Abendsonne, echten Oberflächen an Felgen, Innenraum und Jet, und Staub im Gegenlicht. Aufruf wie bei Version 2.

Video (4 Sekunden, Sekunde 5 bis 9 der Vorlage), ohne Sonne und ohne Schlagschatten wie im Original:

- `solve_v.py` rechnet Kamera, Cessna und Jet aus gemessenen Bildpunkten, `himmel.py` misst den Himmelsverlauf
- `scene_v.py 0-30 67 20 vid/final` rendert die Bilder 0 bis 29, dann 30-60, 60-90, 90-120 (setzt nach Abbruch fort)
- `ton.py` mischt den Ton, `post_v.py` macht den Filmlook, `video.sh` baut die MP4
- Schnell: `scene_v.py 18-70 45 10 vid/schnell vb=1 vbo=1` (Staub vereinfacht), danach `fertig.py`: Filmlook für alle Bilder, fehlende Zwischenbilder werden berechnet
- `pose_v.json` und `himmel.json` gehören in den Ordner `work/`

Alles aus diesem Ordner starten.

## Quellen
- Porsche 911 GT3 RS (992): supercarmodels, Sketchfab, CC BY
- Cessna 172SP: NLM-Group, Sketchfab, CC BY
- F22 Raptor: NLM-Group, Sketchfab, CC BY
- Bodentexturen und Himmel (Syferfontein 0d Clear): Poly Haven, CC0
- Höhendaten: Terrain Tiles auf AWS (Mapzen, USGS 3DEP)
- Schrift: Yuji Boku, SIL OFL
