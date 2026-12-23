# Pfingstrosen für Farzana

Ein Strauß aus winzigen Code-Wörtern, komplett in Python gerechnet (15 s, 1080x1920, 30 fps, ohne Ton).

    pip install numpy numba scipy pillow
    python3 film.py standbild 4 9        # Einzelbilder bei 4 s und 9 s
    python3 film.py film strauss.mp4     # ganzer Film ("halb" anhängen für kleine Vorschau)

`modell.py` baut Blüten, Papier und Schleife, `film.py` macht Kamera, Licht, Schrift und Export.
Der Name steht in `film.py` unter `NAME`. Braucht ffmpeg und JetBrains Mono (für die winzigen Wörter). Schriftzug: Cormorant Garamond (OFL).

## Leuchtende Pfingstrosen

`leuchten.py` ist das zweite Video: durchsichtige, leuchtende Blüten wachsen und gehen auf, mit Rauch und Sternen.
Aufruf wie oben (`python3 leuchten.py film aus.mp4`), ein Buchstabe lässt sich unter `LETTER` eintragen.
