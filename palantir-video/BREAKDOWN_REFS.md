# Messungen aus den 13 Referenzvideos (video-1zu1, Dezember 2026)

Gemessen mit probe.py / analyze_frames.py / audio.py / frames.py, Kontaktbögen Bild für Bild angesehen.

| Punkt | Gemessen | Quelle | Umsetzung in v9 |
|---|---|---|---|
| Format | 1024×576 bzw. 576×1024, 24 fps (eine 30 fps) | probe.py | 1920×1080, 24 fps |
| Takt | Schnitte im Abstand von 10/20/30/40 Bildern = ganze Beats (~144 BPM) | events.json cuts | Song 145 BPM (direkt am Song gemessen), alles auf Beats |
| Hintergrund | flaches Rot #E9001C | pick r01/r04/r06 | #E9001C |
| Person hell | Rot = Helligkeit^1,8, p90 R ≈ 100–125; Grün ≈ 0,52·R, Blau ≈ 0,78·R in den Lichtern, Schatten fast schwarz | Pixel-Mediane r01 F108/F204/F426 | prep_faces.py: gleiche Kurve, p90 R 101–130 |
| Person dunkel | p90 R ≈ 20, p99 ≈ 58: Kontur sichtbar, nicht flach schwarz | r01 F324/F444 | p90 R 17–26 |
| Komplett schwarzer Umriss | nur bei eigenen Profil-Schattenbildern oder Personen ohne Foto | r01 F155, r06 F180/F250 | nicht verwendet |
| Hell/dunkel-Wechsel | hart, ohne Blende, auf jedem Beat abwechselnd, solange die Person steht | p90-Verlauf r01 F100–560; r04/r06 Kontaktbögen | jeder Beat abwechselnd |
| Kamera innerhalb Beat | ca. +1 % Zoom pro Beat | ORB-Skalierung r01 F105→114, F313→322 | +1 % pro Beat |
| Wortwechsel bei gleicher Person | Bildausschnitt bleibt gleich (frühere Messung +17 % war ein Messfehler: zu wenige Vergleichspunkte zwischen hell und dunkel) | Kontaktbogen r01 F108–F132 | gleich |
| Personen-Ausschnitt | [geschätzt aus Kontaktbogen, nicht gemessen] Kopfmitte ~0,23 B, Kopfoberkante ~0,13 H, Kopfbreite ~0,22 B, Anzug fast schwarz | Vergleichsbogen r01/r04/r06 | prep_faces.py PEOPLE |
| Wort-Einblendung | 1–2 Bilder unscharf, dann scharf | r04 F104–105 | 2 Bilder |
| Wort neben Person | Mitte bei ca. 70–72 % der Breite, Versalhöhe ca. 18 % der Höhe | textbox r01 F120, r04 F100 | Textblock 990–1690 px |

[unsicher] Schriftart: Bebas Neue wirkt gleich, ist aber nicht sicher bestimmbar.
[unsicher] Musiklautstärke der Referenzen nicht getrennt messbar (Stimme und Musik gemischt).
