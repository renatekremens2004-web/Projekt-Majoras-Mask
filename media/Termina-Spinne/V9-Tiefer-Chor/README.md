# V9: tiefer Chor ab der zweiten Hälfte

Freigegebene Fassung: Der bislang raue Klang der 64 Noten auf Quellspur 5 wird durch 85 Prozent MM-Aah-Chor eine Oktave tiefer und 15 Prozent des bisherigen MM-Klangs ersetzt. Die Tonfolgen und Einsätze stammen weiterhin unverändert aus der Originalsequenz. Die anderen sieben Instrumente einschließlich des V8-Chors bleiben erhalten.

Die ersten 27 Sekunden der unkomprimierten Mischung sind samplegenau gleich zur gelobten V8. Der Austausch beginnt mit einer kurzen Überblendung bei 27,30 Sekunden; der nächste Noteneinsatz liegt bei etwa 27,45 Sekunden. Vor der Loopgrenze wird weich auf den bestehenden Ausklang zurückgeblendet. Der Master wird nicht neu skaliert. Zwei Durchläufe, maximaler Master-Peak 0,85; die eigentliche Spielversion verwendet zusätzlich den bisherigen niedrigeren Kanalpegel.

- [Vollständige Hörfassung](../Laboratory-Boss-MM-V9-Tiefer-Chor.mp3)
- [Vergleich: erst V8, dann V9, jeweils 0:25–0:44](../V8-V9-Tiefer-Chor-Vergleich.mp3)

Die freigegebene V9 ist im kumulativen Gesamtpatch enthalten. `Spielinhalt-Erhaltung.json` prüft die Änderung gegen V8: Ausschließlich die beiden privaten Musik-Samples samt Codec-Daten unterscheiden sich, der gesamte Spielcode sowie alle Modelle und Räume bleiben bytegleich. Die vollständige Kampfaufnahme bleibt weiterhin die unveränderte Aufnahme mit Musik V6.

Erzeugung: V7 aus seiner unveränderten Bank mit `mix_source_sequence.py V7 REFERENCE 7 --save-choir-controls` reproduzieren. Die V8-Bank unverändert lassen. Die neue Bank mit `prepare_source_bank.py DECODED V9 --choir --low-choir` erzeugen, anschließend `low_choir_variant.py V7 V8 V9 RENDER_MM ORIGINAL.sdat`. Die SHA256 der reproduzierten V7- und V8-WAVs werden vor dem Austausch geprüft. Alle 1.400 ursprünglichen Noteneinsätze bleiben exakt erhalten; `bank-audit.json` bestätigt die unveränderten sieben übrigen Instrumente.
