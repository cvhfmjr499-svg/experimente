# Nacht-Edit

Zweiter Edit mit dem Baukasten aus `takt-edit/`: 15 Szenen, 140 BPM. Schnitte nur auf den 14 harten Schlaegen. Der Song wird rund um jeden Schnitt kurz leiser, damit die Effekte hoerbar sind (ton.py).
Die Uebergaenge stehen in `sauber.py`: jeder ist eine durchgehende Kurve mit dem Hoehepunkt auf dem Schlag. Braucht `fx.py`, `uebergaenge.py` wie der erste Edit. Clips und Song liegen nicht im Repository.

## test11

Testfassung mit 20 Szenen und lauterem Ton. Uebrige Module wie oben; `einzig.py` laesst doppelte Bilder der Quellclips aus.

## test12

Testfassung mit Schnitten auf den gemessenen Trommeln, Uebergang hinter der Stange, schliessenden Aufzugtueren und dem gesungenen Wort im Bild.

## test13

Testfassung ohne Text: Aufzugtueren gehen auf und am Ende zu, Startknopf, ein Kopf an vier Orten, Taxi wischt vom Tag in die Nacht, Zeichen hinter dem Laeufer, Licht geht im Flur bei jedem "mad" weiter aus.

## test14

Testfassung: ein Auto wischt am Anfang die erste Szene herein, sechs Schnitte mit Grunge-Uebergang (Schwarz-Weiss, steile Kurve, Korn, 6 Bilder), Aufzugtueren nur noch am Ende.

## test15

Wie test14, drei kurze Szenen gegen andere Clips getauscht.

## test16

Wie test15, im Flur bleibt der Mann beim Licht-aus-Effekt hell (mann.py stellt ihn frei).

## test17

Wie test16, aber neuer Anfang: erst der Mann vor dem Spiegel, dann am Fenster, danach Startknopf und Straße. Der vorbeifahrende Wagen wischt jetzt die nächste Szene herein.

## test18

Wie test17, die Spiegelszene läuft 1,3 statt 0,43 Sekunden. Auf dem ersten Schlag blitzt der Grunge-Look in der laufenden Szene auf. Die Straßenszene ist dafür raus.

## test19

Wie test18, nach dem vorbeifahrenden Wagen kommt jetzt der Fahrer am Steuer. Im Flur steht das rote Zeichen groß hinter dem Mann und leuchtet bei jedem "mad" kurz auf.

## test20

Wie test19, im Flur ist der Mann größer im Bild und bekommt eigenes Licht: helles Gesicht, sichtbarer Mantel, weicher Schatten auf dem Zeichen.

## test21

Wie test19, aber der Flur ist wieder wie in test18, ohne das große rote Zeichen.

## test22

Wie test21, aber gemischter: weniger Grunge (4 statt 7), dafür drei Bausteine aus `flow.py`. Am Fenster, beim Läufer und nachts auf der Straße behält am Anfang nur die Person Farbe, vor dem Pferd wackelt das Bild und rastet ein, einmal kippt das Bild ins Negativ.

## test23

Auf jedem gesungenen „mad“ hängt der laufende Clip kurz fest, statt neu zu starten (`stottern` in `edit.py`). Die Szenen beginnen dafür schon auf dem harten Schlag davor. Nicht genannte Dateien wie in `test22`.
