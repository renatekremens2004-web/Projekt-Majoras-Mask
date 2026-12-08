# Der Doctor in Termina

Der elfte Doctor und die TARDIS sind nach dem [gelieferten Konzept](Doctor-in-Termina-Konzept.txt) eingebaut. Er untersucht den drohenden Mondsturz, besucht Goronendorf, Zora-Halle und Ober-Ikana und steht zuletzt am Uhrturm. Seine Gespräche reagieren auf Gestalt, Ausrüstung, Jahreszeit, Musikbox, geöffneten Uhrturm und Zeitreset.

## Korrektur 3: offene Kopfkanten

Die Konvertierung an Texturgrenzen unterteilte drei gemeinsame Kopfkanten auf ihren beiden Seiten unterschiedlich. Durch die Rundung auf ganzzahlige N64-Vertices entstanden dabei kleine echte Lücken. Die Ausgangspositionen werden jetzt vor dem Aufteilen quantisiert; beide Seiten erhalten dieselben Zwischenpunkte und dieselbe Rundung. Das ist eine Geometriekorrektur. Die zuvor untersuchten flächenlosen Dreiecke öffneten sich in den 128 gespeicherten Posen nicht und sind kein bestätigter Auslöser des sichtbaren Flimmerns.

65 flächenlose Dreiecke werden beim Export verworfen. Das ausgelieferte Modell enthält 2.632 Renderdreiecke und weiterhin 38 Texturkacheln. `test_cracks.py` prüft die tatsächlichen serialisierten Displaylisten: keine flächenlosen oder doppelten Dreiecke, identische Knochen an deckungsgleichen Positionen und beidseitig geschlossene Teilkanten an allen drei gefundenen Nähten. Das TARDIS-Overlay bleibt gegenüber Korrektur 2 bytegleich.

[Komplettpatch für die saubere EU-ROM Rev. 1](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Doctor-in-Termina-Korrektur3-Komplettpatch.bps) · [Update für Korrektur 2](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Doctor-in-Termina-Korrektur3-Update.bps) · [Zwei MP4s direkt als ZIP](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Doctor-in-Termina-Korrektur3-MP4.zip)

Das Update benötigt die Korrektur-2-ROM (`033600b1937c931e76b0f1eb62204a7eff07e3a0419e94e6238b32cbfa4813d6`). Die Aufnahmen zeigen Stehen, Drehung zum Gespräch und einen kurzen Lauf zur Sternwartentür im Emulator, mit normaler Spielkamera und 1280 × 960 Pixeln. Anfangsort, Zeit und Gestalt sind gesetzte Testbedingungen. Die Aufnahmespawns werden nicht ausgeliefert. Nach dem Patchen die ROM neu starten; keinen alten Emulator-Savestate laden.

## Korrektur 2: TARDIS und Doctor-Oberflächen

Die TARDIS hatte zusätzlich überlappende Modellflächen, die um denselben Tiefenwert konkurrierten. Acht doppelte Dreiecke wurden entfernt, deckungsgleiche Teilflächen minimal getrennt und unsichtbare Rückseiten ausgeblendet. Ihre Größe, Position und Kollision bleiben erhalten.

Beide Modelle setzen vor dem Zeichnen einen vollständigen Grafikzustand. Beim Doctor sind außerdem die Texturkachel-Ränder und ähnliche Normalen an UV-Nähten angeglichen. Die Randpixel benachbarter Texturkacheln sind jetzt identisch; beim Filtern entstehen dadurch keine unverbundenen Kachelgrenzen. Die Anzahl der Texturkacheln steigt nicht, und die TARDIS bleibt unter 40 KB im Actor-Speicher.

[Komplettpatch für die saubere EU-ROM Rev. 1](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Doctor-in-Termina-Korrektur2-Komplettpatch.bps) · [Update für Korrektur 1](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Doctor-in-Termina-Korrektur2-Update.bps) · [Zwei MP4s direkt als ZIP](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Doctor-in-Termina-Korrektur2-MP4.zip)

Das Update benötigt die vorherige Korrektur-1-ROM (`611deb6f299b9a05dbe0617f6d002a863df194c8c4b5fe88cc2fc3695556dcc9`). Die Videos zeigen einen Vorbeilauf an der TARDIS und eine Oberflächenprobe des Doctors während eines Gesprächs, jeweils im Emulator mit normaler Spielkamera und 1280 × 960 Pixeln. Es sind Testzustände mit gesetztem Anfangsort, Uhrzeit und Gestalt; die privaten Aufnahmespawns sind nicht im Patch enthalten. Nach dem Patchen die ROM neu starten, statt einen alten Emulator-Savestate zu laden.

## Korrektur 1

* Kein vorangestelltes „Doctor:“, „Joko:“, „Klaas:“ oder „Astronom:“ im Bildschirmtext. Namen innerhalb der gesprochenen Sätze bleiben erhalten.
* Joko und Klaas behalten im Sternwartengespräch ihre Ausrichtung zum Astronomen. Die Sprecherwechsel und Kameraskripte bleiben erhalten.
* Die TARDIS steht in allen zehn Actorlisten der Termina-Ebene, mit Freigabe für alle Halbtage und ohne zugeordnete Zwischensequenz. Der alte Leser hatte nur drei alternative Header erfaßt.
* Ihr statisches Overlay benötigt nun unter 40 KB statt rund 86 KB. Entfernt wurden der unbenutzte Zeitplan, entartete Dreiecke und doppelte Vertices; der Texturatlas ist 64 × 64 Pixel groß. Alle 806 Dreiecke des Quellmodells bleiben erhalten. Dadurch lädt sie auch im zuvor fehlerhaften, dicht belegten Tag-1-Feld.
* Die Mondträne bleibt unverändert bei (3660, 254, 1427). Der Doctor steht rund 138 Einheiten entfernt; seine nächstgelegene Laufstrecke bleibt rund 75 Einheiten entfernt. NPC-Radius 18 und Aufnahmeradius 25 überschneiden sich nicht. Die TARDIS steht rund 212 Einheiten entfernt. Ihre Kollision liegt ebenfalls außerhalb des Aufnahmekreises.

[Update für die erste Doctor-Fassung](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Doctor-in-Termina-Korrektur1-Update.bps) · [Komplettpatch für die unveränderte PAL-Revision 1](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Doctor-in-Termina-Korrektur1-Komplettpatch.bps) · [Neue MP4-Prüfaufnahmen als ZIP](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Doctor-in-Termina-Korrektur1-MP4.zip)

Das Korrektur-Update benötigt als Eingabe ausschließlich die erste Doctor-ROM mit SHA-256 `1e8f3756d01354c6a6ad1f66b27db7bc6f71dcca3ffce6cdad990077ce5c14d4`. Es erzeugt dieselbe Fassung wie der Komplettpatch von Korrektur 1. Spielstände werden durch diese Änderungen nicht umgeschrieben.

Die neuen MP4s zeigen das Gespräch ohne Doctor-Präfix, das reguläre Aufheben der Mondträne, einen Ausschnitt aus dem Sternwartengespräch und die TARDIS an ihrem Standplatz. Für den Aufhebetest wurde der Zustand nach dem Fall der Mondträne gesetzt; die Teleskop-Zwischensequenz wird darin nicht durchgespielt. Danach erfolgen Annäherung, Erhaltanimation und Eintrag des Erhalts durch das Spiel. Die Sternwartenszene wurde zusätzlich mit 60 Fällen im ausgelieferten MIPS-Update geprüft: beide Figuren, verschiedene Spielerwinkel, sowie unveränderte Drehung zu Link in den übrigen Gesprächen.

## Patch herunterladen

* [Komplettpatch](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Doctor-in-Termina-Komplettpatch.bps): auf die unveränderte europäische Majora’s-Mask-ROM, Revision 1, anwenden. Alle bisherigen Hack-Inhalte sind enthalten.
* [Kleines Update](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/patches/Doctor-in-Termina-Update-nach-Joko-Klaas-Tag3.bps): ausschließlich auf die bisherige Joko/Klaas-Tag-3-Fassung anwenden.

Die Eingabe des Komplettpatches hat SHA-256 `f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`. Die Eingabe des Updates hat SHA-256 `3c2bb2e54f7bd57cde2f6ffdd0533c7877b3e835643ab6119457938a2088ebb1`. Beide erzeugen dieselbe aktuelle 64-MiB-ROM mit SHA-256 `9f41bc8e2178e907db0f63284532337c1a3dd9979c0c01c883f532e8aa5c85fc`. Die Prüfsummen der Downloads stehen in [Doctor-in-Termina-SHA256.txt](Doctor-in-Termina-SHA256.txt).

## MP4s der ersten Fassung herunterladen

Die nachstehenden Dreitage-Videos zeigen die erste Doctor-Fassung vor Korrektur 1. Neue Prüfaufnahmen stehen im Abschnitt darüber. Die Links liefern ZIP-Dateien. Nach dem Entpacken lassen sich die enthaltenen MP4s auf dem PC öffnen.

| Download | Inhalt |
|---|---|
| [Tag 1](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Doctor-in-Termina-Tag1-MP4.zip) | Erster Kontakt als Knofensa, Astronom, Uhrturm, Begrüßung nach Zeitreset, Weg zur Sternwartentür und Treppe hinauf |
| [Tag 2](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Doctor-in-Termina-Tag2-MP4.zip) | TARDIS am Morgen, Goronendorf im Winter, Zora-Halle und Rückkehr zur TARDIS |
| [Tag 3](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Doctor-in-Termina-Tag3-MP4.zip) | Ober-Ikana, letzte Nacht und Gespräch nach Öffnung des Uhrturms |

Die dreizehn Aufnahmen stammen aus Mupen64Plus-Next mit GLideN64, 1280 × 960 und Spielton. Die PAL-Ausgabe wird mit 50 Bildern/s aufgezeichnet; dadurch wird die ursprüngliche Animationsrate des Spiels nicht erhöht. Die Kameras und Textboxen sind die des Spiels. Für die einzelnen Begegnungen wurden Anfangsort, Tageszeit und Inventar als Testzustand gesetzt. Die Aufnahmen zeigen deshalb einzelne Testsituationen, keinen durchgehend gespielten Dreitagezyklus. Diese Aufnahmespawns sind nicht im ausgelieferten Patch enthalten.

## Tagesablauf

Alle Uhrzeiten sind Spielzeiten. Die TARDIS steht ständig seitlich der Außentür im eingezäunten Observatoriumsgelände. Sie hat Kollision und ist nicht betretbar.

| Tag | Zeit | Aufenthaltsort oder Weg |
|---|---|---|
| 1 | 06:00–11:45 | Neben der TARDIS, erster Kontakt |
| 1 | 11:45–12:00 | Zur Außentür, innen die Sternwartentreppe hinauf |
| 1 | 12:00–17:30 | Seitlich des Astronomen |
| 1 | 17:30–18:00 | Treppe hinunter, Leiterabkürzung, Ost- nach Süd-Unruh-Stadt |
| 1 | 18:00–22:00 | Am Rand des Uhrturmplatzes |
| 1 | 22:00–22:30 | Rückweg zur TARDIS |
| 1 | 22:30–06:00 | Neben der TARDIS |
| 2 | 06:00–07:30 | Neben der TARDIS |
| 2 | 07:30–08:00 | Über Sternwarte, Ost- und Nord-Unruh-Stadt zum Nordtor |
| 2 | 08:00–10:00 | Fernreise außerhalb des sichtbaren Geschehens |
| 2 | 10:00–10:15 | Ankunft und kurzer Weg im Goronendorf |
| 2 | 10:15–13:00 | Goronendorf, Eingangsplateau |
| 2 | 13:00–13:15 | Rückweg zum Dorfausgang |
| 2 | 13:15–16:30 | Unsichtbare Fernreise |
| 2 | 16:30–20:00 | Kurze Ankunft, dann trockener Rand der Zora-Halle |
| 2 | 20:00–20:15 | Rückweg in den Eingangskorridor |
| 2 | 20:15–23:00 | Unsichtbare Fernreise |
| 2 | 23:00–23:30 | Westtor auf der Stadtseite, über Süd und Ost zurück |
| 2 | 23:30–06:00 | Neben der TARDIS |
| 3 | 06:00–06:30 | Abreise über Sternwarte und Osttor |
| 3 | 06:30–09:00 | Unsichtbare Fernreise |
| 3 | 09:00–09:15 | Ankunft auf dem oberen Canyonweg |
| 3 | 09:15–14:00 | Ober-Ikana, abseits von Pamelas Bewegungsbereich |
| 3 | 14:00–14:15 | Rückweg zum Aufstiegsbereich |
| 3 | 14:15–17:30 | Unsichtbare Fernreise |
| 3 | 17:30–18:00 | Vom Osttor zum Uhrturmplatz |
| 3 | 18:00–00:00 | Letzter Abend am Uhrturm |
| 3 | 00:00–06:00 | Dort bleiben; anderer Dialog, sobald der Uhrturm offen ist |

Nur das gerade geladene, im Zeitplan vorgesehene Gebiet erhält einen Doctor. Fernreisegebiete erhalten keine zusätzlichen Actors. Bei Szenenwechseln und Zeitsprüngen wird seine aktuelle Sollposition bestimmt. Gespräche halten ihn an; Zwischensequenzen haben Vorrang. Der Bomber-Junge macht kurz Platz, während Links Passwortsperre erhalten bleibt. Es werden keine Tore oder Questbedingungen für Link freigeschaltet.

## Modell, Text und Prüfungen

Das Modell wurde von 10.740 auf 1.684 Dreiecke reduziert; das Gesicht behält 650. Das gelieferte Skelett wird mit neu erzeugten Stand-, Geh- und Blickbewegungen verwendet. Das Quellmodell enthielt keinen fertigen Gehzyklus. Die bearbeitbare [Blender-Datei](../assets/Doctor-in-Termina/doctor-reduced.blend) und die Originalarchive liegen im Repository.

48 neue deutsche Bildschirmtexte ergänzen die bestehenden Dialoge. Die Rechtschreibung entspricht der gewünschten Fassung vor 1996. Nach einem Zeitreset verwendet der Doctor die neutrale Time-Lord-Begrüßung aus dem Konzept; ein zusätzliches dauerhaftes Begegnungsflag wird nicht belegt. Es gibt keine neue Quest, Belohnung oder Notizbuchseite.

* Im Emulator aufgenommen: elf vollständige Gespräche sowie die zwei beigefügten Laufabschnitte. Der Emulator verwendet 8 MiB RDRAM.
* Im tatsächlich kompilierten MIPS-Code geprüft: 6.273 Kombinationen von Zeitgrenzen und Szenen, 18 Dialogvarianten, Zeitsprünge, Doppelspawn-Schutz, aufgeschobene Ankunft im Kamerablick, Türanforderung, Bomber-Kollision und Wiederherstellung des Wächters.
* Unverändert geprüft: 1.563 DMA-Dateiinhalte und 4.567 deutsche Nachrichten. Bei 67 weiteren Nachrichten wurde die exakt begrenzte Präfixentfernung geprüft. Alle drei BPS-Pfade wurden angewendet und erzeugen bytegenau denselben Zielstand. Dateigrenzen, Szenenreferenzen und ROM-Prüfsumme sind geprüft.

Die Quellberichte stehen unter [tools/doctor](../tools/doctor/README.md). Die automatischen Zustandsprüfungen ersetzen keinen vollständigen manuellen Durchlauf aller Gestalten und Quests. Auf echter N64-Hardware wurde diese Fassung noch nicht geprüft.
