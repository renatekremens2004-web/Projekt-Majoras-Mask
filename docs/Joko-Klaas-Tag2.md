# Joko und Klaas: Tag 2

Der bestehende Explosionszweig aus Tag 1 gilt für den restlichen Dreitageszyklus. Tag 2 ergänzt vier Begegnungen:

| Zustand | Zeit | Ort |
|---|---|---|
| Explodiert | Tag 2, 06:00–18:00 | Wälder der Mysterien, innerer mittlerer Teilraum (Raum 4); nicht der Eingangsraum |
| Explodiert | Nacht 2, 18:00–06:00 | Vor dem Deku-Palast auf dem äußeren Zugangsweg |
| Nicht explodiert | Tag 2, 06:00–18:00 | Im Hof der Piratenfestung, an der westlichen Seite |
| Nicht explodiert | Nacht 2, 18:00–06:00 | Termina-Ebene, am westlichen Weg zur Schädelküste |

Joko und Klaas können beide das gemeinsame Gespräch beginnen. Name und Gesprächsfokus wechseln zum jeweiligen Sprecher. Der Piratenhof benutzt normalerweise eine feste Übersichtskamera; während dieses Gesprächs wird über Nintendos Kamera-API die normale Gesprächskamera aktiviert. Danach werden die vorige Kameraeinstellung und ihr Gebietskameraindex wiederhergestellt.

Klaas holt den bereitgestellten Katamari-Golfball beim Satz über sein angeblich gestohlenes Ei hervor. Er hebt dazu den Arm. Der Ball folgt dem Handgelenk, bleibt während Jokos Reaktion sichtbar und verschwindet beim Schließen des Gesprächs. Dies ist eine NPC-Requisite; Link erhält kein Ei und keinen Golfball als Inventargegenstand.

Die ursprünglichen Stand- und Laufanimationen und die kleinere Körpergröße von Klaas bleiben erhalten. Der Golfball ergänzt 44 Dreiecke und eine kleine Textur. Die acht Übergangsposen und 48 gehaltenen Posen benötigen gemeinsam rund 74 KiB zusätzliche Animationsdaten. Die ROM bleibt 64 MiB groß; das gemeinsame Actor-Overlay liegt bei rund 281 KiB.

Tag 1 einschließlich der geöffneten Hoteltür bleibt erhalten. Die neuen Auftritte liegen im Freien und benötigen keine neuen Gebäudeeintritte. Lied der Zeit setzt weiterhin den vorhandenen Explosionszustand zurück. Tag 3 erhält hier noch keine neuen Auftritte.

Sämtliche 4.583 bisherigen deutschen Bildschirmtexte bleiben bytegenau erhalten. Hinzu kommen 19 Texte; Rechtschreibung und Zeichensetzung wurden leicht angepaßt, einschließlich „daß“ und „mußt“. Die improvisierten Formulierungen bleiben bestehen.

Prüfungen: 5.400 Kombinationen aus Ort, Tageszeit, Tag, Sprache, Figur und Explosionszustand im kompilierten MIPS-Code; beide Gesprächsführer; tatsächliche Skriptzeiger für die vier neuen Begegnungen; Golfball-Zeitpunkt und Aufräumen beim Gesprächsende; Kamerawechsel und Wiederherstellung im Piratenhof. Die alten Actor-Listen, Objektbanken und Texte werden separat verglichen. Die normalen Halbtagwechsel des Spiels laden und entfernen die passenden Actor-Einträge auch beim Wechsel von Tag zu Nacht.

Die MP4s stammen aus Mupen64Plus-Next mit 8 MiB Arbeitsspeicher und zeigen 1280×960 Pixel mit der Spielkamera. Für die Aufnahme startet Link durch einen separaten Aufnahmebuild in der Nähe der jeweiligen Begegnung; im Wald wird dafür direkt der innere Teilraum geladen. Der ausgelieferte Patch behält die normalen Spielereinstiege und Raumübergänge bei. Es wird keine freie Kamera verwendet.

Der kleine Update-Patch erwartet die zuletzt veröffentlichte Tag-1-Fassung aus Commit 7b8f994. Der Komplettpatch erwartet die unveränderte europäische Majora's-Mask-Revision 1 und enthält den gesamten bisherigen Projektstand.
