# Aktueller kumulativer PAL-Patch

`Projekt-Aktuell-PAL11.bps` wird auf die unveränderte europäische Majora’s-Mask-ROM, Revision 1, angewendet. Ausgangs-SHA256: `f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`. Die ROM selbst ist nicht enthalten. Die früheren Änderungen bleiben im kumulativen Patch erhalten.

Aktuelle Download-Übersicht: [Patch, Musik und bisherige Aufnahmen](../Aktuelle-Downloads.md). Die neue Geisterfassung verwendet Ikana-Instrumente; die Eule sitzt erhöht auf der vorhandenen Statue. Die aktuelle Patrick-Musik ist V6.

## Unter Null

In [Unter Null](../Unter-Null/README.md) stehen neun Figuren in T-Pose, darunter Ran und die drei Verwandlungen des Hacks. Tayas Dialog ist auf Deutsch spielbar. Die [Aufnahme](../Unter-Null/Unter-Null-720p.mp4) zeigt die Begegnung bis zur Rückkehr nach Süd-Unruh-Stadt. Das Südtor führt im Gesamtpatch weiter zur Termina-Ebene. Zum Erkunden gibt es einen [eigenen Testpatch](../Unter-Null/Unter-Null-Suedtor-PAL11.bps). Eine der beiden Fassungen auf das unveränderte PAL-Original in Revision 1 anwenden.

## Spinnenfinale

Die [neue Spielaufnahme](../Termina-Finale/README.md) zeigt den längeren Kampf mit 60 Lebenspunkten, zwei Wellen von Jungspinnen und der Bossmusik V9. Die Fanfare V4 beginnt, während die Spinne in Flammen aufgeht. [Tenna V3](../Tenna/README.md) bleibt separat vorbereitet.

## Wizrobes fünf Ansagen

Die beiden Kämpfe in Pic Hibernia sowie Burg Ikana, Felsenturmtempel und Verborgener Schrein haben jeweils den vorgegebenen Dialog vor Kampfbeginn. Drei gelieferte Tänze sind auf Wizrobes originales Skelett übertragen; zusätzlich wird sein Originaltanz beschleunigt verwendet. Kamera und Posen blenden wieder in die native Einleitungssequenz zurück. Die Kampflogik und alle vorhandenen Raum-, Modell-, Musik- und Questdaten bleiben erhalten. [Neue Spielaufnahme, Dialog-IDs und Prüfung](../Wizrobe/).

## Graggle im Sumpf

Graggle steht auf festem Boden beim Hexenhaus, abseits der vorhandenen Gesprächsfiguren. Sein geliefertes Modell ist auf 1.214 native Dreiecke reduziert und erhält ein eigenes Sechs-Knochen-Rig mit Kopf-, Körper- und Armbewegungen. Er ist normal ansprechbar; Text-ID `0x2F9E` enthält den vorgegebenen Graggle-Zeit-/Oktorok-Dialog mit vier an Satzgrenzen getrennten Seiten. Er bleibt auch im gereinigten Sumpf am selben Platz vorhanden. [Native Spielaufnahme, Bild, Quelle und Prüfungen](../Graggle/).

## Jabus verbundener Innenraum

Die drei Mägen und ihre runden Verbindungen bilden jetzt einen zusammenhängenden Raum ohne Ladeblenden oder verschwindende Verschlussflächen. Boden und Wände sind geschlossen; die Haut atmet mit drei RSP-Puffern. Flaches natives Wasser liegt in den Kammern. Die originale Mund-Wasserfläche wird transparent gezeichnet. Der innere Mund ist auf 65 % verkleinert, mit gedeckten Schleimhautfarben und dunklerer Beleuchtung. Originale Texturmuster bleiben erhalten; die Kammern gehen von fleischfarben über dunkler bis bläulich über.

Raabs Text 0x2F80 verwendet sechs feste Sinnabschnitte. Sein Tintenfisch hat seine transparenten Armlücken zurück, eine 64×64-CI4-Textur und mehr Abstand zum Boden. Die Gesprächskamera zeigt ihn mit. Der Bullworm-Stream und seine MM-Bank bleiben unverändert. [Frische native 720p-Rundgänge, Bilder und Prüfungen](../Jabu-Innenraum-Neu/).

Das gelieferte Pyrocynical-Modell läuft im zweiten Magen auf einem kleinen Rundweg, mit Beinschritten, Armschwung, Wendungen und Pausen mit Kopfbewegung. Der Import korrigiert die vertikale Source-UV-Achse und die DX90-Dreiecksrichtung und führt die an Exportnähten getrennten Eckpunkte vor der Reduktion zusammen. Kopf und Augen haben eigene Detailbudgets; insgesamt bleiben 1.696 Dreiecke. Die Bewegungen benutzen das ursprüngliche 64-Knochen-Rig und über Vertex-IDs übernommene Gewichte. Sie wartet, wenn Link zu nahe steht. Ein nativer Kollisionszylinder und das Raumlicht begleiten die Bewegung. [Korrigierte Aufnahme, bearbeitbares Rig und Prüfung](../Pyrocynical-Jabu/).

Pyrocynical ist normal ansprechbar. An Tag 1 begrüßt er Link und bezeichnet den Aufenthalt im Wal beiläufig als einen seiner Kinks; ab Tag 2 kommentiert er den Typen mit dem breiten Grinsen mit dem Nachsatz „Anfänger.“ Route und Blickrichtung reagieren auf das Gespräch; danach läuft er weiter, wenn Link Platz macht. Die IDs sind `0x2F9B` und `0x2F9C`; beide Texte passen ohne Seitenwechsel in je vier Zeilen. Der Modellstand aus `3915e52`, der Raum und die Musikdaten bleiben bytegleich. [Texte, Sprachvorlage und neue Spielaufnahme](../Pyrocynical-Jabu/).

## Patrick und die Robert-Habeck-Eule

Der aktuelle Stand enthält Patricks fünf Auftritte, seine MM-Musik, den Krabbenburger in der Eispfeil-Truhe und die anschließende native Eispfeil-Übergabe. Die Überarbeitung ergänzt flüssigere Bewegungen, eine neue MM-Besetzung, den gelieferten Schrei und eine sichtbare Bananen-Szene mit mehr Abstand. Patrick steht am Loch im tatsächlichen Gyorg-Raum. Die aktuelle Patrick-Musik rekonstruiert Glocken-Ausklänge, den perkussiven Bass und den Wah-Rhythmus des DS-Originals mit MM-Samples. Die Eule sitzt am Strand auf einem Sonnenschirm; bei beiden neuen Auftritten spielt ihre originale Musik. Gekkos Schleim zieht sie sichtbar hinein, anschließend folgen eine schnelle originale Schlagserie und ein kameraverfolgter Rauswurf auf den Steinboden. Thaddäus und Knofensa-Link reagieren auf das Raumlicht. [Aufnahmen, Musik, Modellquellen und Prüfung](../Patrick/).

Die Eule erscheint zusätzlich als blaue, durchscheinende Geistereule im Ikana Canyon mit einer neu besetzten Fassung ihres ursprünglichen Themas bei originalen Tempi. Strand und Canyon bieten weiterhin eine Ja/Nein-Abschlussfrage; nach Ja bleiben die Auftritte auch beim Zeitrücklauf abgeschlossen. Vor Gekkos Angriff folgt ohne Verständnisfrage direkt die Unterbrechung; auch dieser Auftritt bleibt danach abgeschlossen. Die Sumpf-Begrüßung verwendet den neuen Dialog; der Flamingo-Absatz folgt nach Erwerb des Lieds. [Neue Aufnahme und bearbeitbare Dialoge mit Text-IDs](../Patrick/Eule/).

## Klavierzugabe und Reiterpose

Die Song-of-Healing-Lehrszene enthält eine gut einminütige Klavierzugabe mit stufenlos schnellerer Animation und zwei exakten Notensystemen. Danach erscheinen der schwere Anfang für Link, das originale rote Fehlerkreuz, Tajas Kommentar und die Antwort des Händlers. Erst danach muss der Spieler die einfache Originalfassung selbst nachspielen, um das Lied regulär zu lernen. Die Kutschen-Visitors sitzen mit gebeugten Knien auf den Tieren.

Die neue vollständige Spielaufnahme, Quellen und Prüfungen liegen unter [Song-of-Healing-Zugabe](../Song-of-Healing-Zugabe/). Die ältere Übersicht darunter zeigt den Stand vor dieser Zugabe.

Das gelieferte Krabbenburger-Quellarchiv bleibt als Reserve erhalten. Sein Modell wird jetzt außerdem als natives Fundstück für Patricks Truhen-Gag verwendet. Quellen und Reserve-Offset stehen unter [Reserve/Krabbenburger](../Reserve/Krabbenburger/).

## Milchbar und Sumpf-Spinnenhaus

Am zweiten Abend übernimmt Wawario den Barkeeper. Milch kostet dann 10, Chateau Romani 100 Rubine. Die vier Begrüßungsseiten sind getrennt. An den anderen Tagen bleiben der bisherige Barkeeper und die normalen Preise erhalten. Wawarios Originalmodell verwendet seine eigenen Gelenke; Materialwechsel, Zähne, Haarflächen und die Matrix-Übersetzungen wurden korrigiert.

Die gelieferte Mario-Kappe ist am animierten Kopf des bisherigen Barkeepers befestigt. Ihr unterer Rand sitzt oberhalb der Stirn; sie wird mit dem Kopf bewegt. Der Hund im Sumpf-Spinnenhaus sagt beim Hochheben mit dem Wahrheits-Zylinder: „Wuff Wuff! Ich muss den Pinken fangen Wuff!“ Die bisherige Masken- und Aufhebe-Bedingung bleibt erhalten.

## Farm und Lotterie

Die Farmer sind Waluigi und Wario. Warios Modell stammt aus der bereitgestellten Mario-Party-PAL-Kopie: 202 Originaldreiecke, Originaltexturen und 13 eigene Gelenke. Die deutschen Notizbuchtexte und das 32×32-Porträt nennen und zeigen das neue Paar. Wawaluigi steht separat in der Lotterie und sagt: „Wawaluigi, wa-woah-wa-woah waahhh!“ Der ursprüngliche Verkäufer und die Lotteriefunktion bleiben bestehen.

Bei Cremias Verfolgung sitzen die vorhandenen Visitors auf den nativen Pferden. Das originale Banditen-Flag unterscheidet diese Reiter von den normalen Farmern und Renngegnern. Pferde, Wege, Angriffe, Milchkrüge und Questlogik bleiben nativ. Nur die Gorman-Ausrufe dieser Angreifer werden mit Tonhöhenfaktor 0,60 abgespielt; bei den Farmern werden diese Ausrufe unterdrückt. Die gemeinsam von anderen Figuren benutzten Audiodaten werden nicht verändert.

## Pikmin

| Tempel | Helfer |
| --- | --- |
| Dämmerwald | Rot, dickes Lila, Weiß |
| Pic Hibernia | Stein, Eis, Rot |
| Schädelbucht | Blau, Gelb, Rot |
| Felsenturm, beide Ausrichtungen | geflügeltes Pink, hellgrünes Leucht-Pikmin, Rot |

Die winzigen Helfer bewegen ihre Beine und tragen gelegentlich native Items, darunter Herzen, Rubine, Magie und Pfeile. Im Dämmerwald kommen zusätzlich zwei feindliche Pilz-Pikmin vor: Sie verfolgen Link, verursachen Berührungsschaden und können besiegt werden. Insgesamt gibt es 62 Instanzen; nur die zum Tempel passende Modellbank wird geladen. Der größte gemeinsame Modellpuffer ist 118.272 Byte groß.

Das separat gelieferte Pastell-Pikmin ist 26,25 Einheiten hoch. Es steht zunächst im Eingangsraum des Gibdo-Brunnens. Nach dem vollständigen Gespräch erscheint es unten am Felsenturm, vor dem Aufstieg. Die beiden vom Nutzer vorgegebenen Dialoge bleiben wortgetreu; Seitenumbrüche berücksichtigen Satzgrenzen. Kopf und Stiel sind animiert. Der Zustand benutzt den bisher unbenutzten Wochenwert `99_40`, getrennt von den vorhandenen Questwerten `99_10` und `99_20`.

## Prüfung

Die aktuelle Farm-/Lotterie-Erweiterung erhält 1.575 DMA-Einträge bytegleich zum vorherigen kumulativen Stand. Im vorhandenen deutschen Textbestand ändern sich genau drei Farmer-/Notizbuchtexte; zwei Lotterie-Meldungen kommen hinzu. Der restliche Core bleibt abgesehen von den vorgesehenen Tabellen- und Textbank-Verweisen bytegleich. Die beiden bisherigen Helfer-Overlays im gemeinsamen Container bleiben vollständig erhalten.

Wawaluigis vollständiger Satz, die beiden Farmer und die native Kutschenverfolgung wurden im Emulator aufgenommen. Die Stimmenfilter bestehen zusätzlich 32 Stimmenprüfungen und zehn Rollenprüfungen mit dem tatsächlich kompilierten MIPS-Code; normale SFX-Aufrufe bleiben unverändert. Vier Rufe wurden zusätzlich in der nativen Audio-Warteschlange mit Faktor 0,60 und ohne abweichende Tonhöhe beobachtet. In der Kutschenprobe blieben mindestens 1.024.992 Byte Arena-Speicher frei, ohne Allokationsfehler. Die Testaufnahmen benutzen isolierte Startstände und ersetzen keinen vollständigen Quest- oder Drei-Tage-Durchlauf.


- Ausgeführter MIPS-Code: Wawario-Rabatt für Tag, Uhrzeit/Schedule und Sprache; unveränderte Bytecode-Opcodes und ausgerichtete Speicherzugriffe.
- Native Käufe: 250 → 240 Rubine für Milch, 250 → 150 für Chateau, jeweils das richtige Flaschen-Item.
- Native Tempelaufnahmen: alle fünf Tempelvarianten mit drei bewegten, animierten Helfern. Magie und Rubine wurden tatsächlich eingesammelt. Die Schädelbucht-Gruppe aus der Wasserrad-Nische wurde auf eine trockene Plattform in Raum 9 versetzt. Dort sind Bewegung, Animation und natives Einsammeln erneut geprüft; die Tempelgeometrie bleibt erhalten. Im umgedrehten Felsenturm ist weiterhin nur Bewegung und Tragen geprüft.
- Pilz-Pikmin: echter Berührungsschaden und anschließender Abschuss mit dem Bogen, Herz-Drop.
- Pastell-Pikmin: beide Dialoge im Emulator; erster Dialog schaltet die zweite Begegnung frei. Zusätzliche MIPS-Prüfung aller vier Kombinationen aus Standort und Begegnungszustand, bestehende Flags bleiben erhalten.
- Der gemeinsame DMA-Container wurde mit den bisherigen Helfern erneut im Emulator geladen: alle drei Farben animieren sich und ein getragener Rubin wurde eingesammelt.
- Keine beobachteten Arena-Allokationsfehler oder Objektüberläufe in den beschriebenen Proben. Dies sind gezielte Prüfungen, kein vollständiger Drei-Tage-Spieldurchlauf.
- 1.549 bisherige DMA-Dateien blieben unverändert. Von den vorhandenen deutschen Meldungen wurden ausschließlich die beiden vorgesehenen Hundetexte geändert; die übrigen 4.715 blieben erhalten.
- Der BPS wird nach dem Erzeugen erneut auf die saubere ROM angewendet und muss exakt dem gebauten Ziel entsprechen.

## Quellen und Werkzeuge

Die bereitgestellten Modellquellen liegen unter `Quellen/`. Die Skripte sind unter `tools/wawario`, `tools/mario-cap`, `tools/pikmin`, `tools/pastel-pikmin` und `tools/farmers-lottery` abgelegt. Die Idle-Pose des DynOS-Modells benutzt die SM64-Animation `anim_C5.inc.c` aus `n64decomp/sm64` (`assets/anims/anim_C5.inc.c`).

Reihenfolge der hier geänderten Module: bisheriger `Pikmin-Items`-Build → Wawario-Modell und Overlay → Mario-Kappe → Hundetext → erweiterte Pikmin-Bänke → Pastell-Pikmin → Lotterie-NPC → Farmer-/Reiter-Overlay → Schädelbucht-Platzierung → Farmertexte → Notizbuchporträt. Die Blender-Rigs werden vor dem jeweiligen ROM-Build exportiert. Benötigt werden Blender 4.3, Python mit Pillow/NumPy, die vorhandenen Projektwerkzeuge und der MIPS-Compiler aus Zig. `test_discount.py` und `test_progress.py` führen den tatsächlich kompilierten MIPS-Code mit Unicorn aus. Die nativen Testtreiber verwenden Mupen64Plus Next; ihre Startpositionen dienen der isolierten Prüfung und verändern die Produktions-Spawnpunkte von Link nicht.


Für die letzte Erweiterung:

```sh
python tools/farmers-lottery/lottery.py vorher.z64 media/Spielstand-Aktuell/Quellen/Farmer-Lotterie/Wawaluigi build/lotterie
python tools/farmers-lottery/farmers.py build/lotterie/final.z64 media/Spielstand-Aktuell/Quellen/Farmer-Lotterie/Wario build/farmer
python tools/farmers-lottery/relocate_bay.py build/farmer/final.z64 build/plattform
python tools/farmers-lottery/names.py build/plattform/final.z64 build/namen
python tools/farmers-lottery/portrait.py build/namen/final.z64 media/Spielstand-Aktuell/Quellen/Farmer-Lotterie/Waluigi-Wario-Notizbuch.png build/final
python tools/farmers-lottery/test_voices.py build/farmer
```

`vorher.z64` ist der vorherige kumulative Zielstand mit SHA256 `1cc29bd2af09663781daecae40e429b08b9af6000e6ffafe74d3134318864232`. Die vorübersetzten Modellbänke und die entsprechenden Konverter sind mit abgelegt. Wie bei den bestehenden Projektwerkzeugen müssen Python-Abhängigkeiten und der Zig-MIPS-Compiler verfügbar sein; lokale Compilerpfade stehen im Buildskript.

Die überarbeiteten Fassungen gelten getrennt für Tag 1 (`0x2F9B`), Tag 2 (`0x2F9C`) und Tag 3 (`0x2F9D`). Die längeren Texte haben jetzt Seitenumbrüche an Satzgrenzen. Die älteren Dialogaufnahmen zeigen den vorherigen Wortlaut.
