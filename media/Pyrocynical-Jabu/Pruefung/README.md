# Gezielte Prüfung

Der geprüfte ROM-Zielhash steht in `Build.json`. Der Patch wurde erneut auf die saubere europäische Revision 1 angewendet und ergibt exakt dieses Ziel (`Patch.json`). Die ROM selbst wird nicht mitgeliefert.

`Erhaltung.json` vergleicht den neuen Stand mit `17ec8da`: 1.582 bestehende DMA-Dateien sind bytegleich; die Änderungen betreffen DMA-Verzeichnis, Core-Verweise, Jabus Szene, Raum und Actor-Overlay. Alle bestehenden Dialog- und Musikdaten bleiben gleich. Die bisherige Raumgeometrie ist bis auf den Verweis auf die verlängerte Actorliste bytegleich. Die bisher im ROM abgelegten Reserven bleiben erhalten.

`Nativer-Rundgang-Tag2` protokolliert die frische Aufnahme des kompletten Rundwegs: Weltposition, Richtung, Routenzeit, Wasser und Raumhautbewegung. Die Kamera wird mit normalem Stick/Z bedient, danach mit C-oben und dem Stick in der nativen Ich-Perspektive. Kamerakoordinaten werden nur gelesen. `Raumstart-Tag1` und `Raumstart-Tag3` sind zusätzliche isolierte Startproben des fertigen Builds, keine vollständigen Tagesdurchläufe. In allen drei Proben: 458.032 Byte kleinster freier Arenablock, keine beobachteten Allokationsfehler; 10.771 von 28.552 Kollisionsknoten belegt. Der Raum beansprucht 837.920 Byte. Diese Proben ersetzen keinen vollständigen Spieldurchlauf.

`Importpruefung.json` prüft die Source-Körpergruppen und die Übereinstimmung aller 64 Bindematrizen. Die Gewichte kommen aus den ursprünglichen Vertex-IDs. Korrigierte UV-Achse und Dreiecksrichtung, verschweißte Exportnähte und getrennte Budgets für Kopf und Augen beheben den bisherigen Import. Die Standbewegung verwendet vier, die Laufbewegung acht interpolierte Phasen.

`Quelldateien.json` enthält die ursprünglichen Archiv- und Datei-Hashes. Die Archive enthalten Source-MDL/VVD/VTX sowie VMT/VTF-Materialien; der Konverter liest diese Daten, statt Inhalte daraus auszuführen. Die Inventarprüfung ist keine Garantie für Schadsoftwarefreiheit.


Die Tagesdialoge werden in `Dialogbau.json`, `Dialog-Erhaltung.json` und `Dialog-Patch.json` geprüft. Gegen den freigegebenen Modellstand `3915e52` bleiben 1.582 DMA-Dateien bytegleich, darunter die komplette Szene und der komplette Raum mitsamt Modell- und Bewegungsdaten. Alle alten Meldungen und die Musikdaten bleiben gleich. Es kommen genau `0x2F9B` und `0x2F9C` hinzu. Die deutsche Textbank behält ihre feste VROM-Basis.

`Dialog-Tag1` und `Dialog-Tag2` protokollieren jeweils einen echten A-Knopf-Dialog, sein Ende und die anschließende Spielerbewegung. Der Gesprächsstatus des Actors wird gelesen; es werden keine Message- oder Kamerakoordinaten von außen gesetzt. Die Filmfassung schneidet die beiden Tagesproben direkt hintereinander, ohne Titelkarten.
