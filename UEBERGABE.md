# Übergabe: TikTok-Erklärvideos (@ck)

Stand: 22.12.2026. Diese Datei ersetzt den alten Chat. Lies sie ganz, dann `jpmorgan-video/build.py`
(neuester Stand der Technik). Ältere Ordner nur öffnen, wenn du etwas daraus brauchst.

## 1. Wo alles liegt
- Repo `cvhfmjr499-svg/experimente`, Branch **`claude/clever-cerf-54y2pj`**. Auf `main` fehlen die Videos:
  zuerst `git fetch origin claude/clever-cerf-54y2pj` und diesen Stand auschecken. Auf welchen Branch gepusht
  wird, sagt die neue Sitzung.
- Neueste Vorlage: `jpmorgan-video/`. Weitere mit gleicher Technik (`build.py`): `madoff-video`, `clearview-video`,
  `thiel-video`, `karp-video`, `nso-video`, `blackrock-video`.
- Älterer Aufbau (`build_hf.py`, `scenes.py`): `us-debt-video`, `world-economy-video`, `palantir-video`,
  `openai-video`, `anduril-video`, `anduril-trailer`. `quantum-video` enthält nur ein Skript.
- **Nicht im Repo** (gitignored): Song, neuere Stimmen, fertige Videos. Das Nötige liegt im privaten Artifact
  „Gepäck: experimente“, slug `0a67505c-e6a7-4964-8985-89301485887b`. Selbst abholen mit `mcp__claude-artifacts__read_file`
  und `paths` (höchstens 4 MB pro Aufruf), der Nutzer muss nichts hochladen:
  - `dateien/matryoshka.mp3` nach `<projekt>/hf/assets/music/` (sha256 6a01c2fc…)
  - `dateien/jpmorgan_voice.mp3` nach `jpmorgan-video/voice.mp3` und `jpmorgan-video/hf/voice_lola.mp3` (sha256 9decda78…)
  - `dateien/jpmorgan_v1_music.mp4.part00.bin` bis `part07.bin`: fertiges Video, mit `cat` zusammensetzen
  Die Stimmen und Videos der älteren Projekte sind nicht dabei.

## 2. So will der Nutzer arbeiten
- Antworten auf Deutsch, kurz, ohne Technik-Sprache. Am Ende ein bis zwei Zeilen: was fehlt, was ungeprüft ist.
- Schnell sein, aber nichts anfangen, was nicht bestellt wurde. Fragt der Nutzer nach Ideen, nur Ideen liefern.
- Nach „stop“ nur tun, was die neue Nachricht verlangt.
- Reihenfolge: Thema → Skript als Text → **auf Freigabe warten** → Stimme → Video → auf Wunsch Cover und Captions.
- „Text-Inspiration“ heißt: Erzählstil für ein eigenes Skript. Nie den Look der Einblendungen ändern.

## 3. Feste Regeln für die Videos
- Sprache Englisch, 1920×1080, 24 fps, ca. 55–65 s, roter Hintergrund, schwarze Bebas-Neue-Titel, Handle `@ck`.
- Skript wie Palantir/Anduril/BlackRock: kurze Sätze, Zahlen, am Ende eine Wendung. Name „JP Morgan“.
- Nur echte Bilder, viele Bilder und viele echte Personen. Quellen in `CREDITS.txt`. Keine erfundenen Zitate,
  Schätzungen kennzeichnen.
- Bild muss zum gesprochenen Wort passen. Text nie auf Gesichtern; bei Personen steht der Titel in der rechten Hälfte.
- Logo-Bilder ohne Titel (`@NONE`), nie kurz Logo und dann schnell Text. Anfang: Logo blass hinter dem Titel.
- Hinter waagerechten Augen-Streifen darf kein Text sichtbar sein. Rote Augen gab es nur für das Karp-Video.
- Personen haben eine dünne schwarze Kontur.
- Captions ohne Emojis. Cover 1080×1920, rot, zwei Zeilen Bebas, Person oder Logo.

## 4. Stimme und Musik
- ElevenLabs **nur** für Sprache. Stimme „Leonore“, `voice_id jBRhSers81BlpOFtm8p2`, Modell `eleven_v4`,
  zwei Takes erzeugen, **immer Take 2**.
- Wortzeiten: aus dem ElevenLabs-Ergebnis (`media[].words`). Fehlen sie: lokal mit faster-whisper, Audio dabei als
  numpy-Array übergeben (die Dateiöffnung ist fehlerhaft).
- Musik „Matryoshka II“ (drenchrome), 145 BPM, erster Schlag bei 0.3388 s. Musik -16 dB, Stimme +4 dB.

## 5. Ablauf für ein neues Video
1. `jpmorgan-video` ohne Bilder und Renders kopieren, `script.txt` und `hf/meta.json` anpassen.
2. Stimme nach `hf/voice_lola.mp3`. In `build.py`: `VOICE`, `END`, `MEDIA`, `TITLES`, Logo setzen. Zeiten = Wortzeiten.
3. Personen: Foto nach `assets/src/`, in `PEOPLE` eintragen, `python3 prep_faces.py NAME && python3 prep_persons.py NAME`.
   Logos und Fotos: `slide()` und `duo()` in `madoff-video/prep_slides.py`.
4. `python3 build.py`, dann in `hf/`: `npx --yes hyperframes@0.10.34 check` und `... snapshot --at 1,3,5`. Bilder ansehen.
5. Render als Hintergrund-Task (ca. 8 Min; mit `&` in der Shell bricht er ab):
   `npx --yes hyperframes@0.10.34 render --fps 24 --quality high --crf 19 --output ../X.mp4 > render.log 2>&1`
6. Ton mischen, im Projektordner:
```bash
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 X.mp4); F=$(python3 -c "print($D-1.3)")
ffmpeg -y -i hf/voice_lola.mp3 -i hf/assets/music/matryoshka.mp3 -filter_complex "[1:a]atrim=0:$D,asetpts=PTS-STARTPTS,volume=-16dB,afade=t=in:d=0.3,afade=t=out:st=$F:d=1.3[m];[0:a]aresample=44100,volume=4dB,apad[v];[v][m]amix=inputs=2:duration=shortest:normalize=0,acompressor=threshold=-24dB:ratio=3:attack=10:release=120:makeup=4,volume=2dB,alimiter=limit=0.7:attack=5:release=60:level=disabled[a]" -map "[a]" -t $D -ar 44100 mix.wav
ffmpeg -y -i X.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart X_music.mp4
```
7. Kontaktbogen (1 Bild pro Sekunde) ansehen, `X_music.mp4` schicken, committen und pushen (nie Songs oder Videos).

## 6. Stand JP Morgan
Fertig: `jpmorgan_v1_music.mp4` (57 s), zwei Cover (`cover_tiktok.png` mit J.P. Morgan, `cover_tiktok_logo.png` mit
Chase-Logo), Captions. Der Nutzer hat das Video noch nicht kommentiert. Offen:
- Jamie Dimon (19.4–24.2 s): kein Foto, nur Rot mit Text. Wikimedia antwortet mit 429. Kommt `assets/src/dimon.jpg`
  an, Schritt 3 mit `dimon` ausführen; `build.py` nimmt ihn dann automatisch.
- First Republic (ab 32.8 s): Foto liegt in `assets/src/firstrep.jpg`, noch nicht eingebaut. Der Nutzer wurde gefragt,
  hat nicht geantwortet.
- Ohne passendes Bild: London Whale; Washington Mutual zeigt nur ein Wall-Street-Foto.
- `CREDITS.txt`: Lizenzen sind nur grob eingetragen, Fotografen und genaue Lizenzen fehlen. `firstrep.jpg` fehlt ganz.

## 7. Bekannte Schwächen am System
- `build.py` wird für jedes Video kopiert (7 Kopien). Inhalt und Technik stecken in derselben Datei; Verbesserungen
  kommen nie in ältere Kopien. Kommentare und Startbefehl oben in der Datei stammen noch vom Anduril-Trailer.
- Mischen und Cover sind keine Skripte im Repo, sie werden jedes Mal neu getippt.
- Text auf Gesichtern und leere rote Stellen werden nur per Auge gefunden.
- Bilder werden zu spät gesucht: oft fehlen sie erst beim Bauen. Besser vor der Stimme prüfen. Wikimedia sperrt bei vielen
  Anfragen; langsam laden oder den Nutzer um ein Foto bitten.
- Die Lautstärke wurde nie gemessen, nur nach festen Werten eingestellt.
- Video ist Querformat, das Cover Hochformat. So bisher geliefert, nicht ungefragt ändern.
- In `palantir-video`, `us-debt-video`, `world-economy-video` liegen ältere Stimmen-MP3s im Repo.
