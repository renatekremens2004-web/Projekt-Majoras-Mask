# Layton im Sumpf-Spinnenhaus

Kumulative Fassung für Majora’s Mask Europe Revision 1 (PAL11). Enthält die bisherigen
Brundle-, Oggy-, Jabu-/Raab- und Kogoro-Änderungen. B/B2 und die freigegebene Labormusik
bleiben erhalten. Layton steht ausschließlich im Eingang des Sumpf-Spinnenhauses.

## Spielen

- 25 normale Goldene Skulltulas bleiben erhalten. Die große, laufende Spinne im oberen
  Baumraum ersetzt die fünf entfernten Exemplare. Ein Bogentreffer besiegt sie und zählt
  fünf Tokens. Bereits erhaltene Tokens dieser fünf Exemplare werden bei älteren
  Spielständen berücksichtigt; es gibt keine doppelte Gutschrift.
- Bei 30 Tokens überreicht Layton den Zylinder durch die normale Belohnungsanimation.
  Ein bereits vorhandener Wahrheitsmasken-Slot wird automatisch als Zylinder dargestellt.
- Der Zylinder verwendet den ursprünglichen Inventarplatz und sämtliche Funktionen der
  Maske der Wahrheit. Tiere und Mythen-Steine behalten ihre native Reaktion.
- Zylinder tragen und **Steuerkreuz unten** drücken: Guide öffnen. **L/R** blättern,
  **A** vergrößern, im Zoom mit dem Steuerkreuz verschieben, **B/Start** schließen.
  Die Spielwelt und die Dreitage-Uhr pausieren beim Lesen.

Es wird der zuletzt gelieferte **Nintendo Player’s Guide mit 141 Seiten** verwendet,
nicht die vorherige 15-seitige Spielanleitung. Die Seiten sind in Graustufen umgesetzt.

Der Patch erzeugt eine **128-MiB-ROM** für den Emulator. Das ist die ROM-Kapazität;
der Guide belegt im 8-MiB-Arbeitsspeicher einen festen Bereich von 204.864 Bytes für
Seite, Übersicht, Zustand und doppelte Zeichenlisten. Es wird jeweils nur eine Seite
nachgeladen. Der getragene Hut bleibt mit 5.920 Bytes unter dem nativen 0x3800-Limit;
das Belohnungsmodell mit 5.496 Bytes unter dem separaten 0x2000-Limit.

## Originale Quellen

Laytons geliefertes COLLADA-Modell, Texturen und die aus der gelieferten 3DS-Demo
extrahierte Originalanimation bleiben in `model` und `c101` bearbeitbar erhalten.
Die native Umsetzung nutzt seine 49 ursprünglichen Knochen und Ausschnitte aus
Standing-Loop und Hutgeste. Es wird kein vorhandenes MM-NPC-Skelett übergestülpt.

`spider/model/sfb.blend` ist die gelieferte Spinne. Nur `Cube.000` wird eingebaut,
keine Beispielbühne oder übrigen Props. Die 55 Knochen und die ausgewertete
Original-Beinanimation sind in `spider/source.json` erhalten. Die Bewegung im Raum
bleibt auf den freien Boden neben dem Baum begrenzt.

`hat/unpacked/model` enthält das gelieferte Zylindermodell und dessen Albedo.
Die Krempe wurde nach dem Spieltest abgesenkt: Der Hut sitzt auf Links Kopf und
folgt dem Kopfknochen auch beim Laufen und Drehen. Das Inventarbild stammt vom
selben Modell. Die vier PAL-Menünamen und der deutsche Hilfetext wurden angepasst.

`music` enthält die Bearbeitung der gelieferten Spider-Dance-MIDI, die native
Audioseq und die Instrument-/Stimmenzuordnung. 13 ausgewählte Orchesterstimmen
plus Schlagzeug verwenden originale MM-Instrumente aus Bank 3. Höchstens 17
Noten sind gleichzeitig gesetzt, ohne zusätzliche Ausklangstimmen mitzuzählen.
Die vollständige Folge dauert 201,143 Sekunden und springt danach an den Anfang.
Die ursprüngliche MIDI bleibt separat erhalten; es wurden keine neuen Noten erfunden.
SEQ64 2.4 wurde für die native Sequenzkonvertierung verwendet.

Formatreferenzen: [Kuriimu2](https://github.com/FanTranslatorsInternational/Kuriimu2),
[StudioElevenLib](https://github.com/Tiniifan/StudioElevenLib),
[ZeldaRET MM](https://github.com/zeldaret/mm) und [SEQ64](https://github.com/sauraen/seq64).
Die vollständigen Quell-ROMs und die PDF werden nicht als separate Dateien veröffentlicht.

## Erneut bauen

Benötigt werden Python mit NumPy, SciPy, Pillow, PyMuPDF und Mido, der verwendete
Zig-MIPS-Compiler sowie die private kumulative Kogoro-ROM als Basis:
`11fb0e245f73349061f9d05a4b9dc1943a050d0f77caafcdb699816903f4e56b`.
Die fertigen Meshes sind enthalten; Blender ist nur zum erneuten Auswerten der
ursprünglichen Spinnenanimation erforderlich.

```sh
LAYTON_ZIG=/pfad/zu/zig bash tools/layton/compile.sh assets/Layton-Spinnenhaus
python tools/layton/book_pages.py /pfad/zum/Players-Guide.pdf /tmp/layton-pages
python tools/layton/build.py /pfad/zur/Kogoro-ROM.z64 assets/Layton-Spinnenhaus /tmp/layton-pages /tmp/layton-build
python tools/layton/patch.py /pfad/zur/PAL11-Original-ROM.z64 patches/Kogoro-Mori-PAL11.bps /pfad/zur/Kogoro-ROM.z64 /tmp/layton-build/test.z64 /tmp/Layton-Spinnenhaus-PAL11.bps
```

Die optionale Build-Cache-Option `--encoded-guide-rom` vergleicht jede bereits
komprimierte Seite gegen die aktuelle Rasterquelle. Der BPS-Export prüft die
vollständige Ziel-ROM durch erneutes Anwenden auf die Original-ROM.

## Nachweise

Native Spieltests mit Mupen64Plus/GLideN64, tatsächlicher Renderauflösung 960×720:
25 Tokens geben noch keinen Hut; bei 30 erfolgt die native Übergabe. Anschließend
lassen sich Hut und Guide regulär bedienen. Ein echter Bogenschuss erhöht 0 auf 5
und verbraucht genau einen Pfeil. Nach erneutem Betreten bleibt die Spinne verschwunden
und der Zähler bei 5. In diesen Tests trat keine fehlgeschlagene Heap-Zuweisung auf.
Der kleinste gemessene freie Heap betrug 922.512 Bytes.

Die Videos sind Funktionstests mit vorbereiteten Token-/Startpositionen, kein
vollständiger Sammeldurchlauf aller 25 normalen Skulltulas. Die Kamera folgt im
Belohnungs- und Huttest der normalen Spielsteuerung. Frühere Zwischenstandsbilder
mit einer Testkamera sind ausdrücklich als solche bezeichnet.
