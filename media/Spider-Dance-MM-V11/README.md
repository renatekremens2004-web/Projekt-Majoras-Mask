# Spider Dance: klare Hauptstimme und kräftiger MM-Bass

[MP3 direkt herunterladen – geprüfter Spielton](Spider-Dance-MM-V11-Spielton.mp3)

[Externe WAV-basierte Hörprobe als MP3](Spider-Dance-MM-V11.mp3) · [Gesamtpatch für PAL Rev. 1](Spider-Dance-MM-V11-PAL11.bps) · [Quellen](Spider-Dance-MM-V11-Quellen.zip)

Die Hauptstimme bekommt einen durchgehenden MM-String/Synth-Charakter mit hörbaren
Übergaben zwischen den vorhandenen Melodieteilen. Originale MM-Tuba und
Bassgitarre liefern Körper und Anschlag; der tiefe MM-Synth ergänzt dieselbe
Bassfigur. Begleitfiguren, Klavier, Marimba und die vorhandene Percussion bleiben
hörbar. Es werden keine neuen Melodien oder Schlagzeugrhythmen komponiert.

Die gelieferten 34 Orchesterstimmen mit 17.134 ursprünglichen Noteneinsätzen
werden vor der Mischung unabhängig gerendert. So entfallen die Auslassungen
der früheren Reduktion auf 16 native Kanäle. Alle Klänge stammen aus der
bereitgestellten MM-Samplebank; keine DS-Samples und keine externen Instrumente.
Oktavlagen, verlängerte Phrasenbindungen, Doppelungen und Pegel sind im
Arrangementbericht dokumentiert. Die ruhiger besetzten Stellen bleiben in der
Komposition erhalten, ihre vorhandenen Stimmen sind präsenter abgemischt.

Die gelobten Abschnitte **0:36–0:52** und **0:55–1:13** sind im neuen WAV
samplegenau aus der vorherigen nativen V10-Hörprobe übernommen. Je 400 ms
Übergang liegen außerhalb dieser Abschnitte. MP3 sowie der 32-kHz/VADPCM-Spielton
sind verlustbehaftete Ableitungen; die beiden MP3s sind daher nicht bitidentisch.

Der Gesamtpatch enthält die Musik im Sumpfspinnenhaus als zwei vom ROM
nachgeladene Stereostimmen. Das komplette PCM-Stück wird nicht in den RDRAM
geladen. Die übrigen Font-32-Instrumente und alle Trommeln bleiben bestehen,
Font 3 samt Labor und akzeptiertem Bull Worm ist unverändert. Die bisherige
Raumeinstellung hat die Musik um 17:10 ausgeblendet; jetzt verwendet das Haus
den originalen Innenraum-Musikmodus 0x13. Das Strandspinnenhaus ist unverändert.
Auch alle anderen bisherigen Quest-, Modell- und Starwalker-Änderungen bleiben
enthalten, einschließlich des großen T in „Those“.

Geprüft im nativen Spiel mit 8 MiB RAM: zwei vollständige Durchläufe und der
Abendwechsel, keine Musikunterbrechung, keine Übersteuerung und keine fehlgeschlagene
Arena-Allokation. Mindestens 979.712 Bytes im beobachteten Spielarena-Pool frei;
das ist keine Messung sämtlicher separater Audio-Pools. Der Spielton-MP3 entstammt
dem vollständigen zweiten Loop ohne nachträgliche Pegelanhebung oder Filter.
Für die reine Musikaufnahme waren andere Sequenzen und Soundeffekte nur in einer
privaten Aufnahmefassung stummgeschaltet; diese Änderungen sind nicht im Patch.

Der BPS-Gesamtpatch wurde vollständig auf die saubere europäische MM-ROM
Revision 1 angewandt und mit dem Ziel-ROM verglichen. Hashes und Änderungsumfang
stehen in `installation.json`, Pegel-/Loop-Prüfungen in `native-audit.json`.
