# Heimkehr

Edit (14,3 s, 1440x1080, 30 Bilder/s) auf einen Beat mit 146 BPM. Start, All, Wiedereintritt, Landung im Ozean.
Farbregel: alles schwarz-weiß, nur Feuer bleibt orange, nur der Ozean bleibt blau.

1. `python3 clips_holen.py` holt die Clips (rund 750 MB, liegen nicht im Repo).
2. Den Sound als `a.wav` in diesen Ordner legen (liegt nicht im Repo).
3. `python3 ton_holen.py` holt echtes Raketengrollen und Kapselgeräusche von der NASA nach `son/`.
4. Soundeffekte mit earshot nach `sfx/` rechnen: `mkdir -p sfx; xargs -a klaenge.txt -L 1 sh -c 'earshot make --sound $0 --seed $2 -o sfx/$1.wav'`
5. `python3 sfx.py` mischt Song und Effekte zu `mix.wav` und misst, ob jeder Effekt über dem Song hörbar ist.
6. `python3 edit.py 0 430` rendert alle Bilder, `bash enc.sh` macht das Video mit Ton.

In `sfx.py` steht in `E` jeder Effekt mit Bildnummer, Klang, Pegel, Seite und wie stark der Song kurz leiser wird.
Regel für den Ton: der Song bleibt vorne, `grenze` hält alle Effekte mindestens 5 dB darunter.
In `edit.py` steht der Text in `ZEILEN` (Liedzeile, Wort für Wort auf dem Gesang), der schnelle Anfang in `anfang`.
In `edit.py`: `S` = Szenen, `BASS` = Schläge mit Stärke, `U` = Übergänge, `OF` = Ein-Bild-Effekte. Zeiten sind Rasterpunkte des Songs (0,2048 s).

## Quellen
Alle Aufnahmen: NASA, images.nasa.gov. In der Regel nicht urheberrechtlich geschützt. NASA unterstützt oder bewirbt dieses Video nicht. Für Werbung gelten die NASA-Medienregeln.

- KSC-20221116-MH-AJN01-0001-Artemis_I_Isolated_Launch_Views-3314595
- KSC-20260401-MH-AJN01-0001-Artemis_II_Isolated_Launch_Views-M19183
- art001m1203451716
- GOPR1149
- GP011149
- A2 chutes to splashdown
- KSC-20221211-MH-JBP01-0001-Artemis_1_Orion_Splash_Down_6K_Video-3312491
- jsc2022m000172_Earth_in_4K_Expedition_65_Edition
- jsc2023m000111_Earth_in_4K_Space_Station_Expedition_67_68_Edition
- GSFC_20160426_SDO_m12224_SolarFlare_4K
- ART-SAW1_2022_325_1230A_SHARED_art001m1203251230A
- jsc2026m000932_Spacewalk_101_AVAIL1080p
- jsc2024m000081_Training Montage – Astronaut Group 23_HighQuality MP4
- _art002m1201002333A_SHARED_ART-SAW1_2026_100_2333A