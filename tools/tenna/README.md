# Tenna für den kumulativen PAL11-Build

Die bereitgestellte FF7-Fassung hat bereits 1.048 Dreiecke und ein eigenes Rig. Die Geometrie wurde nicht reduziert. Die 18 gewichteten Originalknochen bleiben erhalten; fünf ungewichtete Endmarker werden nicht in die native Bank übernommen. Die Dominantgewichte unterscheiden sich höchstens um 0,00051 vom Original. Die vorhandene 128×128-Textur wird unverändert verwendet und für F3DEX2 in Kacheln mit gemeinsamen Randtexeln geteilt. Dadurch entstehen 1.370 native Dreiecke. Die Modellbank ist 111.888 Bytes groß, das komplette kompilierte NPC-Overlay 113.808 Bytes. Normale werden exportiert und mit nativer Raumbeleuchtung gezeichnet.

Die drei neuen zyklischen Aktionen sind Idle (48 Bilder), Walk (32) und Talk (48), jeweils mit 16 Bildern pro Sekunde. Der Lauf ist ohne horizontale Wurzelverschiebung vorbereitet und hält die Füße auf dem Boden. Die Figur ist zunächst 100 Welteinheiten hoch, mit Bodenursprung und Blickrichtung +Z. Standort, Route und Dialog werden später festgelegt. Die normalen Parameter sind 0; die Parameter 1 und 2 wählen Lauf- und Gesprächsanimation ausschließlich für die Vorschau aus. Ein Laufpfad ist noch nicht eingerichtet.

`Tenna-Ready.json` verbindet das Modell mit seiner Musik. Die MIDI-Übertragung enthält alle zehn Originalparts und 1.048 Noten bei unveränderten 190 BPM. Ausschließlich originale MM-Wellenformen sind hörbar. Bass, Bläser, Orgel, Synthesizerfiguren, beide Klavierstimmen, Schlagzeug und der einzelne Streicherakzent bleiben enthalten. Die MP3 zeigt zwei Durchläufe. Die native VADPCM-Fassung benötigt zwei Audiostimmen und dauert 32,842 Sekunden pro Loop; Sampledaten, Codec-Bücher und Loopzustände stehen in `Tenna-Audio.bin/json`. Der empfohlene Spielkanalpegel ist 108.

Tenna ist noch nicht im regulären Spiel platziert. Sein vorbereiteter Controller hat daher keine Gesprächs-IDs. Auch die Musik ist noch keinem Spielereignis zugewiesen. Der aktive Gesamtbuild bleibt unverändert. Der Emulatortest setzt ausschließlich in einer privaten RAM-Kopie der ROM Tenna an Graggles Testposition im Sumpf; er prüft alle drei Aktionen, Raumlicht und Speicher. Dabei bleiben 805.040 Bytes frei und es gibt keine Speicherfehler. Der Test verwendet die normale Spielkamera. Die Studio-Animationsvorschau ist separat gekennzeichnet. Die Musik-MP3 ist eine externe Hörfassung; die Spielaufnahme enthält die normale Sumpfmusik.

Die Quellen in `assets` sind die unverändert hochgeladenen Dateien. Das vorbereitete Blend/GLB enthält Rig und alle drei Aktionen; GLB benötigt keine externen Texturen. Das N64-Paket verwendet PAL-Adressen und benötigt beim endgültigen Einbau einen erneut geprüften freien Actor-Slot und Overlaybereich. Die vorgeschlagenen Werte in `Tenna-Overlay.json` beziehen sich auf den dort angegebenen Basis-SHA256. `overlay.py` verändert die ROM nicht.

```sh
blender -b --factory-startup --disable-autoexec --python tools/tenna/prepare.py -- QUELLE RIG
python3 tools/tenna/bake.py RIG BANK
python3 tools/tenna/overlay.py BASIS.z64 BANK BANK
python3 tools/tenna/validate.py RIG BANK pruefung.json
python3 tools/tenna/music_v2.py QUELLE.mid MM.sf2 patches.json WORK/music
python3 tools/tenna/match_music.py WORK BASELINE.wav
python3 tools/tenna/native_audio.py MUSIK/Tenna-MM-Loop.wav MUSIK
```

Für die Musik werden mido, NumPy, SciPy und libfluidsynth verwendet. Die MM-Bank entsteht mit `tools/plankton-music/mm_samples.py` und `mm_soundfont.py` aus der vorhandenen PAL11-ROM. Native Controller und Testtreiber verwenden die vorhandenen Zig-/Mupen-Helfer. Die endgültige NPC-Platzierung und die Aktivierung seines Themas bleiben ein separater Einbauschritt.

Musik V2 korrigiert die fehlende Zuordnung der elektrischen Snare (MIDI-Key 40). Die tatsächlich gerenderten Primärnoten werden gegen die Quelle gezählt; die 1.048 Quellnoten dürfen nicht nur als Dateieigenschaft gemeldet werden. V2 behält die V1-Instrumentenschichten bei und ergänzt metrische Spielakzente, vier Phrasenbögen, eine kurze frühe Raumreflexion für Bläser und breitere Reflexionen für die Begleitung. `match_music.py` verwendet einen konstanten Pegelabgleich und misst die beiden Vergleichsausschnitte separat. Die unveränderte V1-PCM-Referenz liegt im Git-Stand `dbd5bde` unter `tools/tenna/model/Tenna-MM-Loop-32k.wav`. Die erste Fassung hatte tatsächlich 1.008 gerenderte Primärnoten; V2 enthält alle 1.048.

## V3 mit getrennter Beckenartikulation

Die PAL-Bank wie in [der Anleitung für das Spinnenfinale](../ultimate-spider/README.md) mit allen 64 Schlagzeugplätzen von Font 32 erzeugen. Das fünfte Argument von `music_v2.py` aktiviert V3. Ohne das Verzeichnis der dekodierten Samples bleibt das Verhalten von V2 erhalten.

```sh
python3 tools/tenna/music_v2.py tools/tenna/assets/MIKE-the-BOARD-please.mid ../bank/MM-Auswahl.sf2 ../bank/patches.json ../tenna/music ../samples
python3 tools/tenna/compare.py media/Tenna/Tenna-MM-V2.mp3 ../tenna/music/Tenna-MM-Loop.wav ../tenna/match Tenna
python3 tools/tenna/native_audio.py ../tenna/match/Tenna-MM-Loop.wav ../tenna/native
```

Der Vergleich misst die getrennten Abschnitte nach der MP3-Kodierung erneut. Der VADPCM-Rücklesetest prüft die vorbereitete Musik außerhalb des Spiels. Die Platzierung und das auslösende Ereignis bleiben offen.
