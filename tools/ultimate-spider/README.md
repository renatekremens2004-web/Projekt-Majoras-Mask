# Build und Prüfung

## Aktueller Build mit Brutphase

`brood.py` setzt auf dem PAL-Stand `ac7cbeb` mit Fanfare V4 auf. Benötigt werden Python mit NumPy, SciPy und Unicorn sowie die gleiche Zig-Installation wie für `victory.py`. Das Modell und die Gangart der Jungspinnen gewinnt das Werkzeug aus der bereits eingebauten Vogelspinne. Zusätzliche Modelldateien sind für diesen Schritt unnötig.

Aus dem Repository-Stamm mit der privaten PAL-Revision 1 in `../pal.z64` und dem bereits gepatchten V4-Spiel in `../final4/final.z64` ausführen. Die Prüfsumme der Basis steht als `previousSHA256` im [Prüfbericht](../../media/Termina-Finale/preservation.json).

```sh
U=tools/ultimate-spider
git show ac7cbeb:media/Termina-Finale/build.json > ../final4/build.json
git show ac7cbeb:media/Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps > ../final4/Projekt-Aktuell-PAL11.bps
python3 "$U/brood.py" ../final4/final.z64 ../brood
python3 "$U/test_progress.py" ../brood
python3 tools/layton/patch.py ../pal.z64 ../final4/Projekt-Aktuell-PAL11.bps ../final4/final.z64 ../brood/final.z64 ../brood/Projekt-Aktuell-PAL11.bps
python3 "$U/check_brood.py" ../pal.z64 ../final4/final.z64 ../brood ../brood/Projekt-Aktuell-PAL11.bps
python3 "$U/fixture.py" ../brood/final.z64 ../brood/start.mmqa 0 --memory-patch
```

Die Spielinstanz bleibt 7.040 Byte groß. Die neue Bank liegt hinter dem unverändert übernommenen Anfang von DMA-Eintrag 1565. Sie enthält vier aus den Originalposen 0, 4, 8 und 12 berechnete Modelle mit je 268 Dreiecken sowie den Code für die Brutphase. Während dieser Phase braucht die Mutter vier Laufposen. Der übrige Platz in ihrem 37.632 Byte großen Animationspuffer reicht für 24 unabhängige Körper, Kollisionszylinder, zwei Matrixpuffer und die gemeinsame Bank. Die ursprüngliche Animation wird erst nach drei weiteren Updates wieder geladen.

Die Brutphase beginnt einmalig bei höchstens 36 Lebenspunkten. In Schritt 26 schlüpft die erste Gruppe und in Schritt 142 die zweite. Die kleinen Spinnen bekommen pro Angriff eine feste Sprungrichtung, prüfen die Bodenhöhe über den nativen Kollisionscode und reagieren einzeln auf Treffer. Wer den Schwarm schnell besiegt, kann früher wieder die Mutter angreifen. Die übrigen Jungen graben sich ab Schritt 270 nacheinander ein.

Die normale Aufnahme erfolgt mit Variante 9 des Testprogramms. Variante 10 mit Modus 0 und 6.400 Schritten prüft einen Feldwechsel mitten in der zweiten Welle. Variante 7 prüft den noch ausstehenden Herzcontainer nach dem Sieg. Für diese beiden separaten Testläufe wurde die Renderauflösung auf 320 × 240 gestellt. Die MIPS-Prüfung deckt zusätzlich den Abbruch an sechs verschiedenen Stellen ab. Die Befehle zur Aufnahme und zum Verpacken der MP4 stehen weiter unten.

## Frühere Installation und Musikversionen

Die Tools erweitern einen bereits kumulativen PAL-Rev-1-Build. Die bisherigen Build-Helfer unter `doctor`, `layton`, `brundle-labor` und `patrick` werden wiederverwendet.

1. `export.py` mit Blender auf die entpackte `Tarantula-Quelle.zip` anwenden. Das FBX benutzt unterschiedliche Objekt- und Armature-Maßstäbe; vor dem Export wird die Mesh-Weltmatrix an die Armature angepasst. Die ursprüngliche Bind-Pose und die originalen Clips werden verwendet.
2. `bake.py source.json Trantula_1.png AUSGABE` erzeugt die nativen Mesh- und Animationsdaten. Die 1.704 Quelldreiecke ergeben nach UV-Kachelgrenzen 2.128 native Dreiecke. 49 dominierende Deform-Gruppen werden als native Matrizen animiert. Spannweite: 330 Welteinheiten.
3. `split.py AUSGABE` trennt Displaylisten, zwei Vertex-Blöcke und Texturen. Alle RSP-Segmentzuweisungen werden nach dem Zeichnen wiederhergestellt. Animationsclips werden bei Bedarf per DMA geladen; das Actor-Overlay bleibt klein.
4. `music.py media/Labor-Boss-DS.mid MM-Auswahl.sf2 patches.json MUSIK` rendert jede Stimme getrennt mit der bestehenden MM-Sample-Auswahl, mischt Bass, Hauptstimme, Streicherfiguren, Gegenstimmen, Blech und Schlagzeug und erstellt den Loop sowie die MP3. `stream.py` ergänzt Soundfont 11 um zwei Instrumente; bestehende Instrumente, Samples, Hüllkurven und Abstimmungen bleiben erhalten.
5. `build.py BASIS.z64 AUSGABE MUSIK/Laboratory-Boss-MM-Loop.wav BUILD` schreibt den endgültigen kumulativen Build. Keine zusätzliche DMA-Tabellenzeile ist nötig; der vorhandene unkomprimierte Container 8 wird erweitert. Die X/Z-Verschiebung des Wurzelknochens wird beim Zeichnen entfernt: Die KI steuert die Bewegung, die Clips steuern die Haltung und Gliedmaßen. Ein eigener Beiß-Collider liegt vor dem Körper; der Körper-Collider bleibt für Waffen und Kollision getrennt. Laufzeit-Sequenzadressen sind absolute Cartridge-Adressen, nicht die relativen Offsets der ROM-Sequenztabelle.
6. `validate.py BASIS.z64 BUILD/final.z64 erhaltung.json` prüft alle DMA-Dateien, die bestehenden gemeinsamen Actor-Profile und alle zehn ursprünglichen Feld-Actor-Listen. `test_progress.py BUILD` führt den tatsächlich kompilierten MIPS-Code für Begegnungswürfe, maximale Wartezeit, Reset und Sieg aus.
7. `fixture.py` und `native_test.c` sind ausschließlich Testhilfen. Sie ersetzen keinen regulären Spielerzugang im veröffentlichten Build. Der Libretro-Test benutzt Controller-Eingaben, den normalen Renderer und die normale Kamera. Er protokolliert native Treffer, Spielerschaden, Speicher und Wiedereintritt.
8. Der bestehende `tools/patrick/publish_patch.py` erzeugt den BPS gegen die unveränderte europäische Revision 1 und prüft das vollständige Roundtrip-Ergebnis.

PAL-Adressen für DMA, Actor-Kill und Arena-Funktionen wurden am ausgeführten Code geprüft. Besonders `Actor_Kill` liegt hier bei `0x800B6490`; die US-Adresse ist für diese ROM ungeeignet.

V2 ergänzt Rückzug/Neuorientierung und die native Herzcontainer-Aufnahme. Der zuvor unbenutzte Sammelflag 31 der Termina-Ebene erhält eine dauerhafte Reset-Maske. Modellpuffer werden erst drei native Bilder nach dem letzten Zeichnen freigegeben, damit laufende RSP-Aufträge nicht auf wiederverwendeten Speicher zugreifen.

`music_v2.py` verwendet die neue MM-Palette mit Fonts 3, 8, 10, 11, 19, 29 und 32. `palette_audit.py` misst die Klangähnlichkeit; `ds_reference.cpp` rendert die Originalstimmen mit dem vorhandenen SSEQPlayer. Die erzeugten DS-Stems steuern ausschließlich Lautstärkehüllkurven und Stereo-Bewegung der MM-Stimmen.


Musik V5: `prepare_source_bank.py DECODED OUT` baut ausschließlich aus den originalen MM-Wellenformen den Ersatzbank-Payload. Benötigte MM-Fonts: 3, 10, 19, 21, 22, 26, 32; native Drum-Indizes 10, 16, 38 aus Font 32. Die vorhandenen `mm_samples.py`-Tools dekodieren sie aus der sauberen PAL-Rev-1-ROM.

`ds_driven_mm.cpp` verwendet SSEQPlayer aus kodi-ncsf mit `sseq-audit.patch`. Der Patch protokolliert Noten und schaltet beim Stem-Export erst hinter der nativen Kanalvergabe stumm. Build mit `g++ -std=c++14 -O2 -D_LIBCPP_VERSION -I SSEQPlayer ds_driven_mm.cpp SSEQPlayer/*.cpp -o render-mm`. Der Aufruf `render-mm ORIGINAL.sdat OUT/MM-bank.bin OUT/native` ersetzt die acht benutzten Instrumente durch MM-Wellenformen und rendert zwei Durchläufe. `mix_source_sequence.py OUT ORIGINAL_REFERENCE` gleicht die acht Stimmen an die gemessene Originalhierarchie an und prüft sämtliche Noteneinsätze. Die Referenz wird mit `ds_reference.cpp` erzeugt; `source-analysis.json` enthält die gemessenen Loopgrenzen. SSEQPlayer-Lizenz und Änderungen sind beigefügt. Der Treiber dient der Offline-Erzeugung; die ROM nutzt weiterhin den bestehenden MM-Stereostream.

Vor dem V5-Mix `media/Termina-Spinne/V5/source-analysis.json` nach `OUT/source-analysis.json` kopieren und `OUT/native` anlegen. Die Referenz- und MM-Exporte enthalten jeweils getrennte Spuren; im Export selbst bleiben alle Spuren gleichzeitig aktiv, damit die originale Kanalvergabe erhalten bleibt.

V6: `prepare_source_bank.py DECODED OUT --tight-attacks` korrigiert nur die internen Sample-Anfänge der beiden schnellen Figuren und den durch Hochstimmen verkürzten Tom. `mix_source_sequence.py OUT ORIGINAL_REFERENCE 6` hält den Master-RMS von V5. Der eigene Spielstream nutzt Kanalpegel 108 für SFX-Reserve.

Den Prüfpatch im kodi-ncsf-Checkout mit `git apply --unidiff-zero sseq-audit.patch` anwenden; die kontextfreien Hunks vermeiden reine Formatierungszeilen im mitgelieferten Patch.


V7 setzt `--ensemble` in `prepare_source_bank.py` und Revision 7 im Mixer ein. Benötigt werden zusätzlich die Original-MM-Programme aus Font 8. `--choir` verändert ausschließlich die beiden Register-Samples des ursprünglichen Parts 35; es verwendet MM21:12 Aah-Stimmen in natürlicherer Lage. Für die isolierte Variante zuerst die V7-Stems rendern und `mix_source_sequence.py V7 REFERENCE 7 --choir-controls-only` ausführen. Dann nur Spur 7 der Chorbank mit `render-mm SDAT BANK OUT 112 7` rendern und `choral_variant.py V7 OUT CHOR_OUTPUT` ausführen. Außerhalb des Choreinsatzes und des Ausklangs bleibt die akzeptierte V7-WAV exakt erhalten. Die gemessenen Original-RMS-Werte können alternativ als `REFERENCE/levels.json` aus `media/Termina-Spinne/V7/OriginalReferenz.json` verwendet werden.

Bei wenig Plattenplatz schreibt `fixture.py ROM START.mmqa 0 --memory-patch` nur die begrenzten Änderungen für den privaten Teststart. `native-test ROM 3 2 4900 START.mmqa` wendet sie ausschließlich auf seine RAM-Kopie der ROM an und zeichnet den nativen Ton auf; Modus 1 bleibt die vollständige Spielaufnahme. Modelle, Laufzeitcode und Musik der Testkopie werden dabei bytegenau gegen den Produktionsbuild geprüft. Die Produktionsdatei wird nicht verändert.

V9 ergänzt `--low-choir` zusammen mit `--choir`: Quellprogramm 8 erhält einen tieferen MM-Aah-Chor. `--save-choir-controls` im V7-Mixer exportiert zusätzlich die unveränderte tiefe Stimme und rendert den Master weiter. `low_choir_variant.py V7 V8 OUT RENDER_MM SDAT` erzeugt die isolierte Hörfassung; die ersten 27 Sekunden bleiben samplegenau erhalten.

## Vorheriger Build mit Fanfare V4 auf dem V9-Gesamtstand

Die folgenden Schritte benötigen die saubere PAL-Revision 1, den kumulativen V9-Build und den privaten DS-Datenträger. Die früheren Prüfsummen stehen im [Prüfbericht zu V4](https://github.com/renatekremens2004-web/Projekt-Majoras-Mask/blob/ac7cbeb/media/Termina-Finale/preservation.json). Der V9-Patch stammt aus Commit `27f286d`. `build.py` dient weiterhin der historischen Erstinstallation. Für das Update auf V9 nur `victory.py` verwenden. Der ältere Build enthält bereits die Figur, den Kampf und die Musik.

Die Musikwerkzeuge benötigen NumPy, SciPy, mido, ndspy, libfluidsynth und FFmpeg. Die MIPS- und Audio-Werkzeuge verwenden die bisherigen lokalen Installationen von Zig, seq64, sampleconv und Unicorn. Aus dem Repository-Stamm mit privaten Arbeitsdateien außerhalb der Git-Kopie ausführen.

```sh
P=tools/plankton-music
U=tools/ultimate-spider
python3 "$P/extract_four_themes.py" ../private.nds ../source
python3 "$P/mm_samples.py" ../pal.z64 ../samples --fonts 3,8,10,11,19,21,29,32 --drum-font 32 --drums 16,20,23,36,38
python3 "$P/mm_soundfont.py" ../samples ../bank
python3 "$P/spongebob_four_mm.py" ../source ../bank/MM-Auswahl.sf2 ../bank/patches.json ../win --victory-v4
python3 tools/tenna/compare.py media/Termina-Finale/Level-Completed-MM-V3.mp3 ../win/Level-Completed-MM.wav ../win/match Level-Completed 4
python3 "$U/victory.py" ../V9.z64 ../win/Level-Completed-MM.wav ../build
python3 "$U/test_progress.py" ../build
python3 tools/layton/patch.py ../pal.z64 ../V9.bps ../V9.z64 ../build/final.z64 ../build/Projekt-Aktuell-PAL11.bps
python3 "$U/check_victory.py" ../pal.z64 ../V9.z64 ../build ../build/Projekt-Aktuell-PAL11.bps
python3 "$U/fixture.py" ../build/final.z64 ../build/start.mmqa 0 --memory-patch
```

## Timing der Fanfare V4

Beim letzten Treffer blendet das Spiel die Bossmusik aus und spielt den Todeslaut der Spinne. In Schritt 14 folgt einmal der kurze Effekt `0x3878`. Der frühere Aufpralleffekt `0x28D5` erzeugte einen lang anhaltenden, absinkenden Dreiklang. Die neue Sterbesequenz ruft ihn nicht auf.

Der Todesclip läuft über alle 32 Posen. In Schritt 22 erzeugt das Spiel die erste Flamme, die zunächst hinter der Spinne liegt. In Schritt 23 startet die Fanfare. Die Sichtbarkeit der ersten Flamme hängt von der Kameraposition und dem Gelände ab. Der Filmtest prüft den zeitlichen Abstand zum ersten Anschlag im Bild und im dekodierten Ton. In Schritt 61 endet die Darstellung des Körpers. Erst in Schritt 64 werden die fünf Puffer freigegeben. Die letzten Funken beginnen ab Schritt 65. In Schritt 73 wechselt der Darsteller zum Herzcontainer. Ab Schritt 104 kann Link ihn nehmen.

Die Programme 12 und 13 in Font 11 enthalten die beiden einmalig gespielten VADPCM-Kanäle der Fanfare. Die Musik V9 verwendet unverändert 10 und 11. Die Fanfare dauert 4,5 Sekunden einschließlich Hall. Die Teststeuerung erfasst den Wechsel zur Fanfare am erneuten Aktivieren der Musik. Der MIPS-Test kontrolliert die tatsächlichen Befehle und die Freigabe des Speichers.

Für die Aufnahme `native_test.c` wie in `tools/native-preview` beschrieben kompilieren. In einem leeren Arbeitsordner `native-test ROM 9 1 9300 START.mmqa` starten. Variante 9 richtet vor Kampfbeginn den Spielstand ein. Danach liest die Steuerung die Spielsituation und gibt ausschließlich Controller-Tasten und Stickbewegungen aus. Der Emulator schreibt 960 × 720 bei 50/3 Bildern pro Sekunde und 44.100 Hz Stereo-PCM. Der MIPS-Test, der Zustände künstlich setzt, läuft separat.

Die ungeschnittene Aufnahme wird mit `python3 tools/ultimate-spider/film.py AUFNAHME ../win/Level-Completed-MM.wav AUSGABE` verpackt. Die WAV dient ausschließlich dem Vergleich mit dem AAC-Ton. Bildrate und Länge richten sich nach dem vom Emulator ausgegebenen PCM-Takt. Die ersten 200 Bilder gehören zum Vorlauf. Für den separaten Test der liegengebliebenen Belohnung Variante 7, Aufnahmemodus 0 und 4.100 Schritte verwenden.


## Prüfung des Spieltons

`film.py` bestimmt den Jingle-Einsatz anhand von acht Abschnitten der dekodierten AAC-Spur. `death_sound.py` prüft den Abschnitt ab 4,75 Sekunden nach dem ersten Flammeneffekt auf den früheren schwebenden Ton. Das Messfenster ist 250 ms lang. Als Treffer zählen drei gleichzeitig vorhandene Spitzen über −40 dBFS im Bereich von jeweils ±12 Hz um die drei abwärts wandernden Frequenzen. Kurze Einzeltöne wie das normale Aufheben eines Gegenstands können vorkommen. Eine ununterbrochene Folge von mindestens drei Treffern bricht den Filmtest ab.

Der zweite Parameter von `python3 tools/ultimate-spider/death_sound.py VIDEO.mp4 SEKUNDEN` ist der Zeitpunkt der ersten Flammenerzeugung in der jeweiligen MP4. Der ältere Film aus Commit `ec27a6f` hat hier 51.992. Für den neuen Film steht der Wert unter `firstFlameUpdateSec` in [Kampf-Nativ.json](../../media/Termina-Finale/Kampf-Nativ.json).
