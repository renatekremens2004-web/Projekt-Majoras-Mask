# Build und Prüfung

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
