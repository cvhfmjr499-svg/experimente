# Porsche, Cessna und Jet bei Sonnenuntergang

3D-Szene komplett aus Code (Blender als Python-Paket, Cycles), nach einem Referenz-TikTok von @sid_sanchez_3d. Auf der Tür steht ein rotes あ.

- `setup.sh` holt Blender, Modelle, Texturen und Schrift
- `solve.py` rechnet Kamera und Cessna-Lage aus gemessenen Bildpunkten aus
- `prep.py` macht das あ und misst die Himmelsfarben
- `scene.py <Shot A-F> <Prozent> <Samples> <ausgabe.exr>` baut und rendert ein Bild
- `post.py <ein.exr> <aus.png>` Lichtschein, Tonwerte, feines Korn

Alles aus diesem Ordner starten.

## Quellen
- Porsche 911 GT3 RS (992): supercarmodels, Sketchfab, CC BY
- Cessna 172SP: NLM-Group, Sketchfab, CC BY
- F22 Raptor: NLM-Group, Sketchfab, CC BY
- Bodentexturen: Poly Haven, CC0
- Schrift: Yuji Boku, SIL OFL
