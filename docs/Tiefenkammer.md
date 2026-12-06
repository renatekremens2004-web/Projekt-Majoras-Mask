# Tiefenkammer

Die Tiefenkammer wird beim Betreten als eigene Szene geladen. Der spätere Eingang ist ein Teleportloch. Sein Standort wird vom Nutzer festgelegt, wenn der Raum ins reguläre Spiel eingebaut wird.

Der Raumtest enthält einen schmalen Fallschacht und eine breite Felskammer mit N64-Wasser. Unterwassernebel und Beleuchtung greifen beim Abtauchen. Die Kollision reicht bis zum Boden der Kammer.

## Separater Raumtest

Der Test basiert auf Test 77 und der europäischen Revision 1. Er belegt die Szene `0002` und den internen Testeingang `5C00`. Die Spielaufnahme startet dort über den Emulator mit Thaddäus. In der aktuellen Fassung liegt der Spawnpunkt frei im Schacht. Ein bündiger, unsichtbarer Abschnitt im Boden dient im Raumtest als Rückweg zur Schädelküste. Der Raumtest ist separat vom regulären Patch abgelegt.

Die Tiefsee-Fassung verwendet dunklere Fels- und Wassertexturen, blaugrünen Unterwassernebel und zerklüftete Wandrippen. Dadurch bleiben die entfernten Wände lange im Dunkeln. Erst beim Sinken zeichnen sich die Konturen der Kammer und der Boden ab.

- [Raumtest mit direktem Fall (BPS)](../patches/Tiefenkammer-Freier-Fall-Raumtest.bps)
- [Aufnahme vom direkten Fall bis zum Grund (MP4)](../media/Tiefenkammer-Freier-Fall-Raumtest.mp4)
- [Vergrößerter Raumtest mit grünem Unterwasserlicht (BPS)](../patches/Tiefenkammer-Gruenlicht-Raumtest.bps)
- [Aufnahme mit grünem Unterwasserlicht (MP4)](../media/Tiefenkammer-Gruenlicht-Raumtest.mp4)
- [Vergrößerter Raumtest (BPS)](../patches/Tiefenkammer-Abgrund-Raumtest.bps)
- [Aufnahme vom Fallschacht bis zum Grund (MP4)](../media/Tiefenkammer-Abgrund-Raumtest.mp4)
- [Tiefsee-Raumtest (BPS)](../patches/Tiefenkammer-Tiefsee-Raumtest.bps)
- [Aufnahme der Tiefsee-Fassung (MP4)](../media/Tiefenkammer-Tiefsee-Raumtest.mp4)
- [Erster Raumtest (BPS)](../patches/Tiefenkammer-Raumtest.bps)

Im vergrößerten Raumtest liegt der Absprung etwa 1.500 N64-Einheiten über der Wasseroberfläche. An der Wasserlinie ist der Schacht etwa 260 Einheiten breit. Die Kammer öffnet sich erst unter Wasser und erreicht ungefähr 5.200 Einheiten Breite und 2.400 Einheiten Tiefe. Der Raumtest verwendet eigene N64-Geometrie. Als Referenz dienen die Proportionen des R50-Modells und die fünf Ansichten vom Schachteinstieg bis zum Blick vom Boden nach oben.

Der neuere Lichttest verwendet das trübe Grün der Ölplattform-Referenz und lokal begrenzte helle Bereiche an Fels und Boden. Das Raumlayout entspricht dem vergrößerten Raumtest.

Die Fassung mit direktem Fall rendert 696 Raumdreiecke einschließlich der Wasserfläche. Raum- und Szenendaten belegen zusammen 59.516 Bytes vor zusätzlichen Laufzeitdaten. Der Emulator-Test läuft mit 8 MiB RDRAM.
