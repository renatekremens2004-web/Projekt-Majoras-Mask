# Telepod im Kuriositätenladen

Die Kapsel steht seitlich an der rechten Wand des Verkaufsraums. Möbel und Gegenstände im dafür vorgesehenen Wandbereich wurden aus den statischen Raum-Displaylisten entfernt; die zugehörigen zwölf Kollisionspolygone entfallen ebenfalls. Fußboden, Außenwände, Decke, Eingang, Händler, Waren-Actors und Hinterzimmer bleiben erhalten.

Vor die Kapsel treten und **A / Ansehen** drücken. Nach dem kurzen Text „Du öffnest die Tür.“ bewegt sich die mechanische Tür. Nach einer kurzen Pause kippt die tote Brundlefliege heraus und bleibt auf dem Boden liegen. Der zusätzliche Schalter 63 der Kuriositätenladen-Szene hält den geöffneten Zustand im laufenden Dreitagezyklus; der Zeitreset setzt ihn zurück.

## N64-Modellkorrektur

Die bisherige automatische Reduktion hatte die Rippen und die runde Hülle zerlegt. Die aktuelle Kapsel besitzt deshalb eigens aufgebaute Geometrie: durchgehende Ringe, abgerundete Rippen, eine gewölbte Haube mit 36 Umfangssegmenten, eine gebogene Tür, Rahmen, Scharniere, Kabel und ein eingefasstes Sichtfenster. Sie entsteht ohne Decimate-Schritt. Dach, Hülle und oberer Türrahmen teilen an ihrer Naht dieselben quantisierten Punkte; dort entstehen keine unterschiedlichen Polygonkanten.

Die Größe ist weiterhin auf den Laden abgestimmt; die Position im Laden bleibt erhalten. Die kompilierte Interaktion und sämtliche 98 Fallmatrizen der Fliege sind gegenüber der ausgelieferten ersten Telepod-Fassung bytegleich. Nur das Kapselmodell und seine Türtransformationen wurden ersetzt.

[Neue MP4 direkt als ZIP](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Telepod-N64-Korrektur-MP4.zip) · [Kleines Update für die erste Telepod-Fassung](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Telepod-N64-Korrektur-Update.bps) · [Aktueller Komplettpatch](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Telepod-N64-Korrektur-Komplettpatch.bps)

Das kleine N64-Update benötigt die bisherige Telepod-ROM mit SHA-256 `befe64c6c5a091cd2a20acc2cce99cbe487ae699ec9b211d9a74c2d4a0aa2835`. Es erzeugt dieselbe neue ROM wie der aktuelle Komplettpatch.

## Downloads

- [MP4 als ZIP direkt herunterladen](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Telepod-Kuriositaetenladen-MP4.zip)
- [Update für Doctor-Korrektur 3](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Telepod-Kuriositaetenladen-Update.bps)
- [Komplettpatch für die unveränderte EU-ROM Rev. 1](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Telepod-Kuriositaetenladen-Komplettpatch.bps)

Das Update benötigt die vorherige ROM mit SHA-256 `9f41bc8e2178e907db0f63284532337c1a3dd9979c0c01c883f532e8aa5c85fc`. Die saubere Eingabe des Komplettpatches hat SHA-256 `f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`. Beide Wege erzeugen dieselbe 64-MiB-ROM mit SHA-256 `b5b391e80b95c0922eaca6f1e6bf4f76d0c418397963b1cf6035060d23ff00f6`.

Nach dem Patchen die ROM neu starten. Ein alter Emulator-Savestate enthält noch alte Raum- und Modelldaten.

## Modelle und Speicher

Das gelieferte Telepod-Modell hat 179.788 Dreiecke. Die erste Fassung nutzte eine automatische Reduktion, deren zerlegte Flächen der Anlaß für den Neubau waren. Die aktuelle Außenform wird mit [model_n64.py](../tools/telepod/model_n64.py) aus durchgehenden Profilen und Ringflächen aufgebaut. Ihre editierbare Blender-Datei ist [telepod-n64.blend](../assets/Telepod/telepod-n64.blend). `telepod-reduced.blend` bleibt als vorheriger Prototyp erhalten.

Die gelieferte Brundlefliege bleibt unverändert: 9.000 Quelldreiecke wurden auf 1.500 reduziert. Die Fliege ist ein starres, texturiertes Modell; ihr Herausfallen verwendet eine eigene Kipp- und Abwärtsbewegung, kein erfundenes Quellskelett.

Zusammen entstehen nun 5.708 N64-Renderdreiecke, weiterhin 17 Texturkacheln und acht Transformationsmatrizen pro Pose. 98 Posen enthalten Öffnung, Pause und Fall. Zwei actor-eigene Matrixpuffer verhindern das Überschreiben gerade gezeichneter Posen. Das zusätzliche Overlay ist ausschließlich im Laden geladen und benötigt 247.248 Byte statt zuvor 233.760 Byte. Die normale 8-MiB-Konfiguration von Majora's Mask wird verwendet.

## Prüfungen

[Programm- und Datenprüfungen](../tools/telepod/test-results.txt) untersuchen die ausgelieferte ROM: bestehende Nachrichten und Figuren bleiben erhalten, die neue Actor-ID wird in keinem der 301 bisherigen Räume verwendet, Dateien überlappen sich weder physisch noch virtuell und die CIC-Prüfsumme stimmt. Der tatsächlich kompilierte MIPS-Code wird auf Aktivierung, Ablauf, Endzustand und erneute Initialisierung geprüft.

Im Emulator wurde außerdem ein Szenenwechsel mit erneutem Laden des Geschäfts geprüft: Die Kapsel bleibt offen und die Fliege liegt weiterhin am Boden.

Alle 98 serialisierten Modellposen passen zwischen die Raumwände und unter die Decke. Der tiefste Punkt des quantisierten Körpers endet weniger als 1/8 Spieleinheit vom Boden entfernt. Beim Möbelbereich werden sichtbare Dreiecke und Kollision gemeinsam entfernt.

Die MP4 stammt aus Mupen64Plus-Next mit GLideN64, 1280 × 960 und Spielton. Die Aufnahme setzt als Testbedingung Anfangsort, Uhrzeit und Inventar; Bewegung und Interaktion erfolgen mit Controller-Eingaben und normalen Spielkameras. Es werden keine freien Kamerawinkel oder nachgerenderten Szenen verwendet. Die 50 Bilder/s des PAL-Videos erhöhen nicht die ursprüngliche Animationsrate des Spiels.
