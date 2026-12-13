# Aktueller kumulativer PAL-Patch

`Projekt-Aktuell-PAL11.bps` wird auf die unveränderte europäische Majora’s-Mask-ROM, Revision 1, angewendet. Ausgangs-SHA256: `f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`. Die ROM selbst ist nicht enthalten. Die früheren Änderungen bleiben im kumulativen Patch erhalten.

## Milchbar und Sumpf-Spinnenhaus

Am zweiten Abend übernimmt Wawario den Barkeeper. Milch kostet dann 10, Chateau Romani 100 Rubine. Die vier Begrüßungsseiten sind getrennt. An den anderen Tagen bleiben der bisherige Barkeeper und die normalen Preise erhalten. Wawarios Originalmodell verwendet seine eigenen Gelenke; Materialwechsel, Zähne, Haarflächen und die Matrix-Übersetzungen wurden korrigiert.

Die gelieferte Mario-Kappe ist am animierten Kopf des bisherigen Barkeepers befestigt. Ihr unterer Rand sitzt oberhalb der Stirn; sie wird mit dem Kopf bewegt. Der Hund im Sumpf-Spinnenhaus sagt beim Hochheben mit dem Wahrheits-Zylinder: „Wuff Wuff! Ich muss den Pinken fangen Wuff!“ Die bisherige Masken- und Aufhebe-Bedingung bleibt erhalten.

## Pikmin

| Tempel | Helfer |
| --- | --- |
| Dämmerwald | Rot, dickes Lila, Weiß |
| Pic Hibernia | Stein, Eis, Rot |
| Schädelbucht | Blau, Gelb, Rot |
| Felsenturm, beide Ausrichtungen | geflügeltes Pink, hellgrünes Leucht-Pikmin, Rot |

Die winzigen Helfer bewegen ihre Beine und tragen gelegentlich native Items, darunter Herzen, Rubine, Magie und Pfeile. Im Dämmerwald kommen zusätzlich zwei feindliche Pilz-Pikmin vor: Sie verfolgen Link, verursachen Berührungsschaden und können besiegt werden. Insgesamt gibt es 62 Instanzen; nur die zum Tempel passende Modellbank wird geladen. Der größte gemeinsame Modellpuffer ist 118.272 Byte groß.

Das separat gelieferte Pastell-Pikmin ist 26,25 Einheiten hoch. Es steht zunächst im Eingangsraum des Gibdo-Brunnens. Nach dem vollständigen Gespräch erscheint es unten am Felsenturm, vor dem Aufstieg. Die beiden vom Nutzer vorgegebenen Dialoge bleiben wortgetreu; Seitenumbrüche berücksichtigen Satzgrenzen. Kopf und Stiel sind animiert. Der Zustand benutzt den bisher unbenutzten Wochenwert `99_40`, getrennt von den vorhandenen Questwerten `99_10` und `99_20`.

## Prüfung

- Ausgeführter MIPS-Code: Wawario-Rabatt für Tag, Uhrzeit/Schedule und Sprache; unveränderte Bytecode-Opcodes und ausgerichtete Speicherzugriffe.
- Native Käufe: 250 → 240 Rubine für Milch, 250 → 150 für Chateau, jeweils das richtige Flaschen-Item.
- Native Tempelaufnahmen: alle fünf Tempelvarianten mit drei bewegten, animierten Helfern. Magie und Rubine wurden tatsächlich eingesammelt. Die automatischen Laufwege erreichten den getragenen Gegenstand in Schädelbucht und im umgedrehten Felsenturm nicht; dort ist Bewegung und Tragen geprüft.
- Pilz-Pikmin: echter Berührungsschaden und anschließender Abschuss mit dem Bogen, Herz-Drop.
- Pastell-Pikmin: beide Dialoge im Emulator; erster Dialog schaltet die zweite Begegnung frei. Zusätzliche MIPS-Prüfung aller vier Kombinationen aus Standort und Begegnungszustand, bestehende Flags bleiben erhalten.
- Der gemeinsame DMA-Container wurde mit den bisherigen Helfern erneut im Emulator geladen: alle drei Farben animieren sich und ein getragener Rubin wurde eingesammelt.
- Keine beobachteten Arena-Allokationsfehler oder Objektüberläufe in den beschriebenen Proben. Dies sind gezielte Prüfungen, kein vollständiger Drei-Tage-Spieldurchlauf.
- 1.549 bisherige DMA-Dateien blieben unverändert. Von den vorhandenen deutschen Meldungen wurden ausschließlich die beiden vorgesehenen Hundetexte geändert; die übrigen 4.715 blieben erhalten.
- Der BPS wird nach dem Erzeugen erneut auf die saubere ROM angewendet und muss exakt dem gebauten Ziel entsprechen.

## Quellen und Werkzeuge

Die bereitgestellten Modellquellen liegen unter `Quellen/`. Die Skripte sind unter `tools/wawario`, `tools/mario-cap`, `tools/pikmin` und `tools/pastel-pikmin` abgelegt. Die Idle-Pose des DynOS-Modells benutzt die SM64-Animation `anim_C5.inc.c` aus `n64decomp/sm64` (`assets/anims/anim_C5.inc.c`).

Reihenfolge der hier geänderten Module: bisheriger `Pikmin-Items`-Build → Wawario-Modell und Overlay → Mario-Kappe → Hundetext → erweiterte Pikmin-Bänke → Pastell-Pikmin. Die Blender-Rigs werden vor dem jeweiligen ROM-Build exportiert. Benötigt werden Blender 4.3, Python mit Pillow/NumPy, die vorhandenen Projektwerkzeuge und der MIPS-Compiler aus Zig. `test_discount.py` und `test_progress.py` führen den tatsächlich kompilierten MIPS-Code mit Unicorn aus. Die nativen Testtreiber verwenden Mupen64Plus Next; ihre Startpositionen dienen der isolierten Prüfung und verändern die Produktions-Spawnpunkte von Link nicht.
