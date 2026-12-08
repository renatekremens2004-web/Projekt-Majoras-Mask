# Telepod im Kuriositätenladen – angepaßtes Originalmodell

Die aktuelle Kapsel verwendet ausschließlich das vom Nutzer gelieferte **telepod6.blend**. Der zwischenzeitliche prozedurale Neubau wurde verworfen und aus den aktiven Assets entfernt. Die sieben Originalteile, die charakteristische Rippenform, die Schläuche, die Tür und ihre mechanische Animation stammen aus dieser Datei.

Die Kapsel steht seitlich an der rechten Wand des Verkaufsraums. Möbel und Gegenstände im dafür vorgesehenen Wandbereich wurden aus den statischen Raum-Displaylisten entfernt; die zugehörigen zwölf Kollisionspolygone entfallen ebenfalls. Fußboden, Außenwände, Decke, Eingang, Händler, Waren-Actors und Hinterzimmer bleiben erhalten.

Vor die Kapsel treten und **A / Ansehen** drücken. Nach „Du öffnest die Tür.“ bewegt sich die originale Türmechanik. Nach einer kurzen Pause fällt die tote Brundlefliege heraus und bleibt auf dem Boden liegen. Der zusätzliche Schalter 63 der Kuriositätenladen-Szene hält den geöffneten Zustand im laufenden Dreitagezyklus; der Zeitreset setzt ihn zurück.

## Downloads

- [Aktuelle MP4 direkt als ZIP](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Telepod-Originalmodell-MP4.zip)
- [Update für die zuletzt gelieferte N64-Neubau-Fassung](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Telepod-Originalmodell-Update.bps)
- [Komplettpatch für die unveränderte EU-ROM Rev. 1](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Telepod-Originalmodell-Komplettpatch.bps)

Das Originalmodell-Update benötigt die zuletzt gelieferte ROM mit SHA-256 `b5b391e80b95c0922eaca6f1e6bf4f76d0c418397963b1cf6035060d23ff00f6`. Die saubere Eingabe des Komplettpatches hat SHA-256 `f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`. Beide Wege erzeugen dieselbe 64-MiB-ROM mit SHA-256 `9eef08fbb47a996a68ecdb61945dce65024643345f32023d491ede2b5404ac03`.

Der stabile [Doctor-Korrektur-3-Updatepfad](../patches/Telepod-Kuriositaetenladen-Update.bps) benötigt weiterhin `9f41bc8e2178e907db0f63284532337c1a3dd9979c0c01c883f532e8aa5c85fc` und erzeugt ebenfalls die aktuelle Originalmodell-Fassung. Ältere ausdrücklich versionierte N64-Korrektur-Dateien sind überholte Veröffentlichungen.

Nach dem Patchen die ROM neu starten. Ein alter Emulator-Savestate enthält noch alte Raum- und Modelldaten.

## Quelle und Anpassungen

Das unveränderte [gelieferte ZIP](../assets/Telepod/source/telepod.zip) und die [Quellen-/Materialdaten](../assets/Telepod/original-provenance.json) sind beigefügt. Die enthaltene `source/telepod6.blend` hat SHA-256 `95cd6447371cb024aba6088e3157e673c6637bdfdeba3c114ed99e25f249329b`.

Die [bearbeitbare Blender-Datei](../assets/Telepod/telepod-original-n64.blend) enthält die Originalteile nach dem Bereinigen. Es wurden deckungsgleiche Punkte zusammengeführt, annähernd ebene Flächen vereinfacht und vollständig verdeckte Dreiecke anhand geschlossener/geöffneter Originalposen entfernt. Die sichtbaren Teile wurden nicht durch neu konstruierte Formen ersetzt. Die Materialfarben werden aus den tatsächlichen Blender-Nodes statt aus den abweichenden Vorschaufarben gelesen und für die N64-Palette umgewandelt; Rauheit und Glanz der Originalmaterialien fließen in eine vereinfachte N64-Materialpalette ein. Die Blender-Shader selbst können auf dem N64 nicht unverändert laufen.

Aus 179.788 Quelldreiecken bleiben 13.774 Kapseldreiecke erhalten. Die Brundlefliege bleibt unverändert bei 1.500 reduzierten Dreiecken aus ihrem gelieferten Scan. Nach N64-Konvertierung entstehen 14.739 Renderdreiecke, 17 Texturkacheln und acht Transformationsmatrizen pro Pose. Die 98 Posen enthalten originale Türbewegung, Pause und den unveränderten Fall der Fliege. Zwei actor-eigene Matrixpuffer verhindern das Überschreiben gerade gezeichneter Posen. Das zusätzliche Overlay ist ausschließlich im Laden geladen und benötigt 551.296 Byte. Die normale 8-MiB-Konfiguration von Majora's Mask wird verwendet.

## Prüfungen

[Programm- und Datenprüfungen](../tools/telepod/test-results.txt) untersuchen die ausgelieferte ROM. Bestehende Nachrichten und Figuren bleiben erhalten, die neue Actor-ID wird in keinem der 301 bisherigen Räume verwendet, Dateien überlappen sich weder physisch noch virtuell und die CIC-Prüfsumme stimmt. Der tatsächlich kompilierte MIPS-Code wird auf Aktivierung, Ablauf, Endzustand und erneute Initialisierung geprüft.

Die [Quellenprüfung](../tools/telepod/original-test-results.txt) führt alle exportierten Kapsel-Eckpunkte auf Originalvertices zurück. Der maximale Transformations-Rundungsfehler liegt unter 0,000012 Spieleinheiten. In 16 Vergleichsansichten der geschlossenen/geöffneten Original- und angepaßten Modelle beträgt die Silhouettenüberschneidung mindestens 98,46 Prozent. Die [Vergleichsansichten](../assets/Telepod/silhouette-comparison.png) zeigen links die Originalquelle und rechts die Anpassung; die [Messwerte](../assets/Telepod/silhouette-check.json) dokumentieren alle Ansichten.

Der kompilierte Interaktionscode, die Raumänderungen und sämtliche 784 Mechanik-/Fliegenmatrizen sind gegenüber der ersten Veröffentlichung mit dem Originalmodell unverändert. Alle 98 serialisierten Modellposen passen zwischen die Raumwände und unter die Decke. Der tiefste Punkt des quantisierten Körpers endet weniger als 1/8 Spieleinheit vom Boden entfernt.

Für das größere Modell wurden acht gewöhnliche DMA-Nutzdaten physisch umgeordnet, damit ein zusammenhängender, vorher geprüft leerer ROM-Bereich entsteht. Ihre virtuellen Adressen und sämtliche Nutzdatenbytes bleiben unverändert. Es werden ausschließlich die physischen DMA-Einträge angepaßt; unbekannte Daten werden nicht gelöscht. Die Datei- und Inhaltsprüfungen erfassen diese Umordnung.

Die MP4 stammt aus Mupen64Plus-Next mit GLideN64, 1280 × 960 und Spielton. Anfangsort, Uhrzeit und Inventar sind gesetzte Testbedingungen; Annäherung, Interaktion und Bewegung erfolgen mit Controller-Eingaben und normalen Spielkameras. Es werden keine freien Kamerawinkel oder nachgerenderten Szenen verwendet. Die 50 Bilder/s des PAL-Videos erhöhen nicht die ursprüngliche Animationsrate des Spiels.
