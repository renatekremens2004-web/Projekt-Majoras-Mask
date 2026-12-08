# Telepod im Kuriositätenladen

Die Kapsel steht seitlich an der rechten Wand des Verkaufsraums. Möbel und Gegenstände im dafür vorgesehenen Wandbereich wurden aus den statischen Raum-Displaylisten entfernt; die zugehörigen zwölf Kollisionspolygone entfallen ebenfalls. Fußboden, Außenwände, Decke, Eingang, Händler, Waren-Actors und Hinterzimmer bleiben erhalten.

Vor die Kapsel treten und **A / Ansehen** drücken. Nach dem kurzen Text „Du öffnest die Tür.“ bewegt sich die mechanische Tür. Nach einer kurzen Pause kippt die tote Brundlefliege heraus und bleibt auf dem Boden liegen. Der zusätzliche Schalter 63 der Kuriositätenladen-Szene hält den geöffneten Zustand im laufenden Dreitagezyklus; der Zeitreset setzt ihn zurück.

## Downloads

- [MP4 als ZIP direkt herunterladen](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Telepod-Kuriositaetenladen-MP4.zip)
- [Update für Doctor-Korrektur 3](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Telepod-Kuriositaetenladen-Update.bps)
- [Komplettpatch für die unveränderte EU-ROM Rev. 1](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Telepod-Kuriositaetenladen-Komplettpatch.bps)

Das Update benötigt die vorherige ROM mit SHA-256 `9f41bc8e2178e907db0f63284532337c1a3dd9979c0c01c883f532e8aa5c85fc`. Die saubere Eingabe des Komplettpatches hat SHA-256 `f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`. Beide Wege erzeugen dieselbe 64-MiB-ROM mit SHA-256 `befe64c6c5a091cd2a20acc2cce99cbe487ae699ec9b211d9a74c2d4a0aa2835`.

Nach dem Patchen die ROM neu starten. Ein alter Emulator-Savestate enthält noch alte Raum- und Modelldaten.

## Modelle und Speicher

Das gelieferte Telepod-Modell hat 179.788 Dreiecke. Seine beweglichen Teile werden getrennt reduziert; die vorhandene mechanische Bewegung wird bis zur geöffneten Stellung übernommen. Die Größe ist an den kleinen Laden angepaßt. Die 9.000 Dreiecke der Brundlefliege werden auf 1.500 reduziert. Die Fliege ist ein starres, texturiertes Modell; ihr Herausfallen verwendet eine eigene Kipp- und Abwärtsbewegung, kein erfundenes Quellskelett.

Zusammen entstehen 5.227 N64-Renderdreiecke, 17 Texturkacheln und acht Transformationsmatrizen pro Pose. 98 Posen enthalten Öffnung, Pause und Fall. Zwei actor-eigene Matrixpuffer verhindern das Überschreiben gerade gezeichneter Posen. Das zusätzliche Overlay ist ausschließlich im Laden geladen. Die normale 8-MiB-Konfiguration von Majora's Mask wird verwendet.

## Prüfungen

[Programm- und Datenprüfungen](../tools/telepod/test-results.txt) untersuchen die ausgelieferte ROM: bestehende Nachrichten und Figuren bleiben erhalten, die neue Actor-ID wird in keinem der 301 bisherigen Räume verwendet, Dateien überlappen sich weder physisch noch virtuell und die CIC-Prüfsumme stimmt. Der tatsächlich kompilierte MIPS-Code wird auf Aktivierung, Ablauf, Endzustand und erneute Initialisierung geprüft.

Im Emulator wurde außerdem ein Szenenwechsel mit erneutem Laden des Geschäfts geprüft: Die Kapsel bleibt offen und die Fliege liegt weiterhin am Boden.

Alle 98 serialisierten Modellposen passen zwischen die Raumwände und unter die Decke. Der tiefste Punkt des quantisierten Körpers endet weniger als 1/8 Spieleinheit vom Boden entfernt. Beim Möbelbereich werden sichtbare Dreiecke und Kollision gemeinsam entfernt.

Die MP4 stammt aus Mupen64Plus-Next mit GLideN64, 1280 × 960 und Spielton. Die Aufnahme setzt als Testbedingung Anfangsort, Uhrzeit und Inventar; Bewegung und Interaktion erfolgen mit Controller-Eingaben und normalen Spielkameras. Es werden keine freien Kamerawinkel oder nachgerenderten Szenen verwendet. Die 50 Bilder/s des PAL-Videos erhöhen nicht die ursprüngliche Animationsrate des Spiels.
