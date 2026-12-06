# Tiefenkammer

Die Tiefenkammer wird beim Betreten als eigene Szene geladen. Der Eingang liegt in einem gemauerten Brunnen auf der neuen Insel bei Lulu am Kap der Zoras. Vom Wasser führt der flache Uferhang zur Treppe am Brunnen. Beim Fallen durch den offenen Schacht spielt der originale Erdloch-Übergang. Solange die Kammer geflutet ist, braucht Link die Thaddäus-Maske. In den anderen Formen erscheint ein Hinweis und Link landet wieder vor dem Brunnen.

- [Patch mit Brunneninsel und Tentakelkampf (BPS)](../patches/Tiefenkammer-Ton.bps)
- [Aktuelle Tonprobe aus dem Kampf und beim Ablassen (MP4)](../media/Tiefenkammer-Ton.mp4)
- [Frühere Spielaufnahme mit Kampf und Wiedereinstieg (MP4)](../media/Tiefenkammer-Zyklus.mp4)

Der Oktopus dreht sich beim Verfolgen zu Thaddäus. Das Spiel berechnet Zwischenposen aus den vorberechneten Modellen. Beim Ausholen hebt der Oktopus einen oder beide Vorderarme. Die Verformung wird entlang der Arme zwischen benachbarten Gelenken gemischt. Die Trefferprüfung folgt den Armen beim seitlichen Hieb und beim beidarmigen Schlag. Der seitliche Hieb kostet drei Viertel eines Herzens, der beidarmige Schlag ein volles Herz. Der Tentakel zischt beim Vorschlagen und trifft mit einem kurzen, weichen Schlag. Der Oktopus bleibt mit fünf Flossentreffern besiegbar.

Während der Pegel sinkt, ist der Wasserablauf auch am Kammerboden zu hören. Sobald die Kammer trocken ist, stoppt das Spiel noch laufende Wassergeräusche. Danach erscheinen der Herzcontainer und der originale Bosswarp, der Thaddäus auf die Brunneninsel zurückbringt. Beim erneuten Sprung in den Brunnen landet Link unten in der trockenen Kammer und kann sie über den Bosswarp verlassen. Ein neuer Dreitageszyklus bringt das Wasser und den Oktopus zurück. Ein eingesammelter Herzcontainer bleibt auch danach eingesammelt.

Der Raumtest enthält einen schmalen Fallschacht und eine breite Felskammer mit N64-Wasser. Unterwassernebel und Beleuchtung greifen beim Abtauchen. Die Kollision reicht bis zum Boden der Kammer.

## Separater Raumtest

Der Test basiert auf Test 77 und der europäischen Revision 1. Er belegt die Szene `0002` und den internen Testeingang `5C00`. Die Spielaufnahme startet dort über den Emulator mit Thaddäus, der frei in den Schacht fällt. Der Raumtest ist separat vom regulären Patch abgelegt.

Die Tiefsee-Fassung verwendet dunklere Fels- und Wassertexturen, blaugrünen Unterwassernebel und zerklüftete Wandrippen. Dadurch bleiben die entfernten Wände lange im Dunkeln. Erst beim Sinken zeichnen sich die Konturen der Kammer und der Boden ab.

- [Raumtest mit Oktopus-Kampf (BPS)](../patches/Tiefenkammer-Oktopus-Raumtest.bps)
- [Oktopus-Kampf mit Wasserablauf und Rückwarp (MP4)](../media/Tiefenkammer-Oktopus-Raumtest.mp4)
- [Raumtest mit Magnapinna und Musik (BPS)](../patches/Tiefenkammer-Magnapinna-Raumtest.bps)
- [Aufnahme mit Magnapinna und Musik (MP4)](../media/Tiefenkammer-Magnapinna-Raumtest.mp4)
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

Im Magnapinna-Test schwebt ein einzelner Tintenfisch in der Ferne. Die Fassung reduziert das Modell auf 2.377 Dreiecke und übernimmt die Originalbewegung aus dem Rig in 20 vorberechneten Posen. Im Schacht ist die Musik aus. Sobald Thaddäus eingetaucht ist, startet `magnapinna.mp3` als ADPCM-Stream von der Cartridge. Im Magnapinna-Test führt ein unsichtbarer Abschnitt im Boden zurück an die Schädelküste.

Im Oktopus-Test beginnt der Hinterhalt, nachdem Thaddäus ein Stück auf dem Grund gelaufen ist. Der Oktopus hat matte, dunkle Farben und holt vor jedem Tentakelstoß hörbar aus. Fünf Treffer mit den geworfenen Flossen beenden den Kampf. Zum Werfen hält man B kurz gedrückt und lässt wieder los. Z kann den Oktopus anvisieren. Bei jedem Wurf zählt höchstens ein Treffer.

Nach dem letzten Treffer rollt der Oktopus zur Seite, zieht die Arme ein und löst sich im aufgewirbelten Sediment auf. Der Wasserspiegel sinkt, die Musik endet beim Auftauchen und der Magnapinna bleibt auf dem trockenen Felsboden liegen. Der Herzcontainer erscheint im trockenen Raum. Der leuchtende Rückwarp führt zur Schädelküste. Der Oktopus verwendet 1.740 Dreiecke und 12 vorberechnete Posen aus dem bereitgestellten Rig. Seine Posen brauchen knapp 242 KiB zusätzlich im Raum. Der Raumtest läuft mit 8 MiB RDRAM und setzt das Expansion Pak voraus.

Das Modell „Magnapinna Squid“ stammt von dotflare und steht unter CC BY 4.0. Für den Raumtest wurden Geometrie, Texturauflösung und Animation für N64 angepasst. [Modell](https://sketchfab.com/3d-models/magnapinna-squid-be2b90cc7e2f436bb7a689a45aa256c1) · [dotflare](https://sketchfab.com/Dotflare) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
