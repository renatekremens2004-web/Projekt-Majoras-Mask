# Native Prüfung, 9. Dezember 2026

Mupen64Plus-Next / GLideN64, PAL Rev. 1, 8 MiB RDRAM.
Native Renderausgabe 960 × 720, keine Blender-Aufnahme und kein Hochskalieren
eines kleineren Videos. Die MP4 enthält aufgezeichneten Spielton.

Geprüft wurden Stehen im Gasthof am zweiten Tag mittags (Raum 0,
Schedule 1, Animation 0) und Sitzen im Schlafzimmer am zweiten Tag abends
(Raum 2, Schedule 3, Animation 4), jeweils etwa 18 Sekunden.
Gesicht, Jacke, Arme und Sitzhaltung wurden anhand der gerenderten Bilder geprüft.

Die Aufnahme verwendet eine feste **Testkamera** und vorbereitete Spielstände.
Der Sitztest startet über eine separate Test-ROM direkt in Raum 2. Diese
Startänderung ist **nicht** im ausgelieferten Patch enthalten. Die MP4 zeigt die
beiden Prüfungen hintereinander, keinen durchgehenden Spielerweg zwischen ihnen.

| Prüfung | Ergebnis |
|---|---|
| Freier Szenenheap, Stehen | mindestens 997.680 Bytes |
| Freier Szenenheap, Sitzen | mindestens 1.052.336 Bytes |
| Erkannte fehlgeschlagene Allokationen | 0 |
| BPS auf saubere PAL-Rev1-ROM angewandt | bytegleich zur geprüften ROM |
| Erneuter Build aus extrahierten Originaldateien | bytegleich |
| Native NPC-Logik außerhalb des Draw-Einstiegs | bytegleich |

Gegenüber dem vorherigen Jabu-Mund-Stand ändern sich ausschließlich DMA-Dateien
2 (Dateitabelle), 41 (deutsche Texte), 46 (Textindex), 49 (Code/Tabellen),
571 (En_Ah-Overlay) und 1047 (object_ah). Alle anderen entpackten DMA-Dateien
sind bytegleich. Die übrigen Quests und Musikdaten wurden nicht neu durchgespielt;
ihr Dateibestand ist unverändert.

ROM-SHA256:
`11fb0e245f73349061f9d05a4b9dc1943a050d0f77caafcdb699816903f4e56b`

BPS-SHA256:
`cba01bf677ec737637029890f9975e62f574f1da6827bac1afdd909290747dd0`
