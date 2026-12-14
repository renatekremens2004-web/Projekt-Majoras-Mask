# Gezielte Prüfung

Der geprüfte ROM-Zielhash steht in `Build.json`. Der Patch wurde erneut auf die saubere europäische Revision 1 angewendet und ergibt exakt dieses Ziel (`Patch.json`). Die ROM selbst wird nicht mitgeliefert.

`Erhaltung.json` vergleicht den neuen Stand mit `17ec8da`: 1.582 bestehende DMA-Dateien sind bytegleich; die Änderungen betreffen DMA-Verzeichnis, Core-Verweise, Jabus Szene, Raum und Actor-Overlay. Alle bestehenden Dialog- und Musikdaten bleiben gleich. Die bisherige Raumgeometrie ist bis auf den Verweis auf die verlängerte Actorliste bytegleich. Die bisher im ROM abgelegten Reserven bleiben erhalten.

`Nativer-Rundgang-Tag2` protokolliert die frische Aufnahme des kompletten Rundwegs: Weltposition, Richtung, Routenzeit, Wasser und Raumhautbewegung. Die Kamera wird mit normalem Stick/Z bedient. `Raumstart-Tag1` und `Raumstart-Tag3` sind zusätzliche isolierte Startproben des fertigen Builds, keine vollständigen Tagesdurchläufe. In allen drei Proben: 405.632 Byte kleinster freier Arenablock, keine beobachteten Allokationsfehler; 10.771 von 28.552 Kollisionsknoten belegt. Der Raum beansprucht 890.336 Byte. Diese Proben ersetzen keinen vollständigen Spieldurchlauf.

`Quelldateien.json` enthält die ursprünglichen Archiv- und Datei-Hashes. Die Archive enthalten Source-MDL/VVD/VTX sowie VMT/VTF-Materialien; der Konverter liest diese Daten, statt Inhalte daraus auszuführen. Die Inventarprüfung ist keine Garantie für Schadsoftwarefreiheit.
