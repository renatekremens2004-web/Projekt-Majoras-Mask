# Bernd das Brot

Bernd sucht im Lauf der drei Tage einen neuen Wohnort und findet überall einen Grund zum Meckern. Die ersten beiden Auftritte und der alternative Ranch-Text übernehmen den diktierten Wortlaut. Die übrigen Texte sind neu. [Alle sieben Dialoge als TXT](Bernd-Dialoge.txt).

| Zeit | Ort |
|---|---|
| Tag 1 | Ost-Unruhstadt, auf der Seite der Jongleure |
| Nacht 1 | Milchstraße, vor der Felsensperre zur Romani-Ranch |
| Tag 2 | Südlicher Sumpf, nahe dem Eingang aus Richtung Unruhstadt |
| Nacht 2 | Bergdorf, nahe dem südlichen Zugang |
| Tag 3 | Schädelküste, am Strand in der Nähe des Zugangs vom Feld |
| Nacht 3 | Ikana-Canyon, beim unteren Zugang |

Tag bedeutet 06:00 bis 18:00 Uhr, Nacht 18:00 bis 06:00 Uhr. Bernd verwendet die nativen Halbtag-Markierungen und prüft die Zeit zusätzlich im Update. Die vorhandene Halbtag-Logik des Spiels kann ihn beim Zeitwechsel neu laden. Er läuft nicht in Echtzeit zwischen den Regionen. Sumpf und Bergdorf enthalten ihn sowohl in der ursprünglichen als auch in der geheilten Variante.

Der Milchstraßen-Dialog liest Schalter 1 der Szene über die originale Funktion `Flags_GetSwitch`. Er wechselt nach dem Beseitigen des Felsens auch im selben Besuch. Die Tests des offenen Zustands verwenden einen vorbereiteten Teststand; das Legen und Zünden eines Pulverfasses ist in diesen Aufnahmen nicht durchgespielt.

Das bereitgestellte OBJ hat kein Skelett. Bernd verwendet zunächst seine stehende Modellpose. Er ist in der deutschen Sprache aktiv. 2.646 Dreiecke und rund 54 KiB Actor-Daten passen ohne das Entfernen anderer Figuren oder Gegner. Die Texturen wurden angepasst und ihre Wiederholung wiederhergestellt. Die ursprünglichen Modellnormalen ermöglichen die Beleuchtung durch die Spielumgebung. Luigis Mütze nutzt ebenfalls ihre Modellnormalen und die native Beleuchtung. Die ROM bleibt 64 MiB groß; Majora nutzt weiterhin 8 MiB RDRAM. Veränderte Raumdaten werden verlustfrei als Yaz0 gespeichert. Textbanken bleiben für die nativen Teil-Lesezugriffe unkomprimiert.

[Bild bei Tag](../media/Bernd-Tag.png) · [Bild bei Nacht](../media/Bernd-Nacht.png) · [Luigis korrigiertes L](../media/Luigi-L-korrigiert.png)

[Sieben kurze Spielausschnitte als HD-MP4s im ZIP](../media/Bernd-HD-MP4.zip). Die Clips zeigen die sechs Orte und den zusätzlichen offenen Ranch-Zustand, nicht jeden Dialog vollständig. Sie verwenden vorbereitete Spielstände und eine feste Nahansicht der Testkamera, damit Gesicht und Beleuchtung sichtbar sind. Die Textboxen stammen aus dem Spiel. Die Kameraänderung ist nicht im Patch enthalten. Für die Küstenaufnahme wurde zusätzlich der native Spielerstart in einer separaten Test-ROM vorübergehend neben Bernd versetzt; dieser Teststart ist ebenfalls nicht im Patch enthalten. Die Geometrie wurde direkt in 1280×960 gerendert.

## Patch

Nur eine passende Variante anwenden:

- [Update auf die letzte Luigi-Mützen-/Bewegungsversion](../patches/Bernd-und-Luigi-Update.bps). Eingabe-SHA-256: `002242e67e6e6579d105931c3a8b1ca791ca23f2f76371a32acaeee95ce7c665`.
- [Komplettes Zusatzupdate auf Fortschritt-Debug V2](../patches/Bernd-und-Luigi-DEBUG-V2.bps). Eingabe-SHA-256: `1df253b87991875470f061fe99ab56304454aa0e59c4c619fe1a1457be405ec3`. Enthält auch die bisherigen Fisch-/Podracer-Updates und die Mütze.

Beide erzeugen dieselbe ROM mit SHA-256 `ced6bba41a10768f1219066a1b231d6f21743b187ea91678cfadf779d0f15f03`. Sie passen nicht direkt auf die unveränderte Nintendo-ROM.

## Prüfung

432 automatisierte MIPS-Prüffälle testen Tageszeit, Tag, Felszustand, Gesprächsannahme und die Wiederherstellung des Stacks. Beide BPS-Dateien erzeugen bytegenau die Ziel-ROM. Unbeteiligte DMA-Dateien sind unverändert; sämtliche bisherigen Einträge in den bearbeiteten Raum-Actorlisten bleiben erhalten. Die neuen Text-IDs sind eindeutig. Zusätzliche Emulatorprüfungen zeigen Laden, Darstellung und Textboxen an den sechs Orten sowie den alternativen Ranch-Text. Nicht der gesamte übrige Hack wurde erneut durchgespielt.

Die Quellen sind unter `tools/bernd` archiviert. Der Einbau verwendet zusätzlich die lokalen ROM-Hilfen und Arbeitsdateien dieser Sitzung und ist kein unabhängiger Komplett-Build.
