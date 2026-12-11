# Spider Dance: neue Besetzung durchgehend

[MP3 direkt herunterladen – geprüfter Spielton](Spider-Dance-MM-V12-Spielton.mp3)

[Externe WAV-basierte Hörprobe als MP3](Spider-Dance-MM-V12.mp3) · [Gesamtpatch für PAL Rev. 1](Spider-Dance-MM-V12-PAL11.bps) · [Quellen](Spider-Dance-MM-V12-Quellen.zip)

Die neue MM-Besetzung läuft jetzt durch das ganze Stück. Die alten nativen
V10-Einschübe bei **0:36–0:52** und **0:55–1:13** sind vollständig entfernt,
einschließlich ihrer Übergänge. An diesen Stellen spielen nun dieselben
vollständigen MIDI-Stimmen mit der neuen Instrumentierung und Balance weiter.

**0:18–0:27:** Die bereits vorhandene laufende Bassfigur aus Stimme 31 erhält
zusätzlichen Körper und Anschlag durch MM-Tuba in ihrer Basslage. Die
bestehenden Begleitfiguren treten rhythmisch deutlicher hervor, die
Hauptstimme bekommt etwas mehr Präsenz. Keine neu komponierte Basslinie.

**1:28–1:50:** Die schnelle vorhandene Keyboardfigur aus Stimme 19 erhält eine
tiefere MM-Bassgitarren-Dopplung. Die hohe Melodie aus Stimme 0 bekommt eine
tiefere String-Dopplung, die vorhandenen Keyboardnoten zusätzlich den Anschlag
der MM-Marimba. So hat die dünner besetzte Originalpassage mehr Körper und
Bewegung. Keine neu komponierten Melodien oder zusätzlichen Drum-Rhythmen.
Die Oktavlagen und Pegel sind in `arrangement.json` dokumentiert.

Außerhalb dieser vier Bereiche und ihrer jeweils 400 ms breiten Übergangsränder
ist das neue WAV **samplegenau identisch mit V11**. Der Masterpegel wurde dort
nicht verändert. Weiterhin werden alle 34 Originalstimmen mit 17.134 ursprünglichen
Noteneinsätzen verarbeitet; neue Klangdopplungen folgen vorhandenen MIDI-Linien.
Nur originale MM-Samples, keine DS-Samples oder externen Instrumente.

Native Integration: derselbe 32-kHz/VADPCM-Stereostream mit zwei nachgeladenen
Stimmen wie V11. Sämtliche DMA-Adressen, der komplette Code und alle anderen
DMA-Dateien sind gegenüber V11 bytegleich. Nur der Musik-Payload wurde ersetzt;
Labor, akzeptierter Bull Worm, Figuren und Quests bleiben enthalten. Der
Innenraum-Musikmodus verhindert weiterhin den bisherigen Abend-Fade.

Der Spielton wurde über zwei komplette Loops samt Abendwechsel geprüft, ohne
Übersteuerung, Aussetzer oder fehlgeschlagene Arena-Allokation. Mindestens
979.712 Bytes im beobachteten Spielarena-Pool frei; die RAM-Belegung hat sich
gegenüber V11 nicht geändert. Die Spielton-MP3 enthält den vollständigen zweiten
Durchlauf ohne nachträgliche Pegelanhebung oder Filter. In der privaten
Aufnahmefassung waren andere Sequenzen und SFX stumm; im Gesamtpatch sind sie
unverändert aktiv.

Der BPS-Gesamtpatch wurde vollständig auf die saubere europäische MM-ROM
Revision 1 angewandt und mit dem Ziel-ROM verglichen. Details und Hashes stehen
in `installation.json`, `arrangement.json` und `native-audit.json`.
