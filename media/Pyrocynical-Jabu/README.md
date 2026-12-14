# Pyrocynical in Jabus zweitem Magen

Das gelieferte Source-Modell ist im zweiten Magen als bewegte Figur eingebaut. Die Standardvariante wurde auf 1.696 Dreiecke und 58 Welteinheiten Höhe reduziert. Die bearbeitbare Blender-Szene enthält die ursprünglichen 64 Knochen und die über Source-Vertex-IDs übernommenen Gewichte. Die ursprüngliche Datei lieferte nur eine einbildrige Standpose; Stand- und Laufbewegungen wurden auf diesem Rig neu erstellt.

Die Figur folgt einem kleinen Rundweg neben dem Durchgang. Sie läuft mit Beinbewegung und Armschwung, bremst an den Wegpunkten ab und macht Pausen mit Kopfbewegung. Wenn Link zu nahe steht, wartet sie. Ein nativer OC-Zylinder und ein Bodenschatten begleiten sie. An Tag 1 verwendet er die Begrüßung und den Kink-Nachsatz, an Tag 2 kommentiert er Raabs Zustand und an Tag 3 die Knochenreste. Die Texte stehen mit IDs in [Dialoge.json](Dialoge.json). Beim Gespräch pausiert der Rundweg, die Figur wendet sich Link zu und setzt ihren Weg fort, wenn das Gespräch beendet ist und Link Platz macht. Sie erscheint an allen drei Tagen; Raab, Skelett, Knochen, Fernseher, Woody und die vorhandene Musik bleiben erhalten.

Vier Stand- und acht Laufphasen sind als kompakte Positionen und Normalen gespeichert. Drei RSP-Puffer werden interpoliert; Texturkoordinaten und Materialdaten werden gemeinsam benutzt. Die Figur reagiert mit ihren Normalen auf das native Raumlicht. Die Source-Augenprojektion ist in die gelieferten Augenmaterialien gebacken. Alle anderen Text-, Musik-, Raum- und Modelldateien bleiben bytegleich zum vorherigen Stand.

Die [korrigierte Spielaufnahme](Pyrocynical-Korrigiert-720p.mp4) zeigt den Rundgang ohne Schnitte in 960×720 mit normaler Spielkamera und originalem Spielton. [Nähere Ansicht im Spiel](Pyrocynical-Korrigiert.png). [Material- und Geometriekontrolle in Blender](Pyrocynical-Modellkontrolle.png). Quellen: [Rig mit zwei Animationen und Konvertierung](../../tools/pyrocynical/), [nativer Ablauf](../../tools/jabu-stomach/three_actor.c). Prüfdaten stehen in [Pruefung](Pruefung/).

Die Korrektur behebt die verkehrt übernommene vertikale Source-UV-Achse, die entgegengesetzte DX90-Dreiecksrichtung und die beim Reduzieren getrennt behandelten Exportnähte. Die Teile werden vor der Reduktion zusammengeführt, Kopf und Augen getrennt geschützt, Materialausschnitte gezielter genutzt. Die Raumdatei ist mit der detaillierteren Figur 837.920 Byte groß. Die ältere Aufnahme zeigt den vorherigen fehlerhaften Import.

Die [beiden Tagesdialoge im Spiel](Pyrocynical-Dialoge-720p.mp4) wurden neu mit normalen Spieleingaben aufgenommen. Die [Sprachvorlage](Sprachvorlage.md) nennt die tatsächlich gelesene Gesprächsquelle.

Die überarbeiteten Fassungen gelten getrennt für Tag 1 (`0x2F9B`), Tag 2 (`0x2F9C`) und Tag 3 (`0x2F9D`). Die längeren Texte haben jetzt Seitenumbrüche an Satzgrenzen. Die älteren Dialogaufnahmen zeigen den vorherigen Wortlaut.
