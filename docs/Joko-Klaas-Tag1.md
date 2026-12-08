# Joko und Klaas: Tag 1

Joko und Klaas stehen morgens auf dem südlichen Hauptplatz. Beide können das gemeinsame Gespräch beginnen. Der normale Gesprächsfokus wechselt wie bei den Jongleuren zum jeweiligen Sprecher; die Textbox nennt zusätzlich seinen Namen. Klaas ist bei gleicher Körperproportion rund neun Prozent kleiner als Joko.

| Bedingung | Zeit und Ort |
|---|---|
| Noch nicht explodiert | Tag 1, ab 06:00: südlicher Hauptplatz; Joko geht ab 10:30 los, Klaas folgt ab 10:31 |
| Noch nicht explodiert | Anschließend zu Fuß über die Treppe nach Ost-Unruhstadt und zum Hotel; beide stehen um 12:00 in der Lobby |
| Noch nicht explodiert | Tag 1, 12:00 bis 18:00: Hotel-Lobby |
| Noch nicht explodiert | Nacht 1: Milchbar; der normale Zugang öffnet weiterhin erst um 22:00 |
| Gespräch am Hauptplatz abgeschlossen | Tag und Nacht 1: Beide liegen vor dem südlichen Stadttor auf der Termina-Ebene; keine Hotel-/Bar-Auftritte |

Während Klaas seine Maske erwähnt, erscheint die ursprüngliche N64-Bombenmaske auf seinem Kopf. Die normale Maske ist eine eigene Kopie des ursprünglichen Objekts; die Alte Damen Maske des Spielers wird nicht verändert. Die Texturanimation für den Spieler wird für diese statische NPC-Maske nicht benötigt. Der Knall nutzt EnBom und seinen normalen Ton, Lichtblitz und Explosions-Effekt. Sein Angriffskollider ist für diesen Gag ausgeschaltet. Die beiden Figuren fliegen nach oben und verschwinden.

Die Entscheidung liegt in Wochevent-Byte 99, Bit 0x20. Die übrigen Quest-Bits bleiben erhalten. Nintendos Zyklus-Persistenztabelle setzt Byte 99 beim Lied der Zeit zurück. Tag 2 ist inzwischen ergänzt; siehe [Tag 2](Joko-Klaas-Tag2.md). Für Tag 3 sind noch keine neuen Auftritte vorgesehen. Die neuen Auftritte und Dialoge sind für Deutsch implementiert.

Die leicht korrigierten [Dialoge](Joko-Klaas-Tag1-Dialoge.txt) behalten den improvisierten Ton. Neue Texte verwenden die Rechtschreibung vor 1996, insbesondere „daß“.

Die fünf ursprünglichen NPC-Listen und Objektbanken bleiben erhalten. Sämtliche 4.567 bestehenden deutschen Text-IDs bleiben bytegenau erhalten; hinzu kommen 16 neue IDs. Der native Actor teilt Körper- und Maskendaten zwischen beiden Figuren. Die ROM bleibt 64 MiB groß.

Der Komplettpatch ist für die unveränderte europäische Majora’s-Mask-Revision 1. Er enthält den bisherigen Projektstand einschließlich Fortschritt-Debug und Bernds Sumpf-Fix. Der kleine Update-Patch erwartet die letzte Bernd-ROM mit diesem Fix. Der zusätzliche DEBUG-V2-Patch erwartet die ursprüngliche Fortschritt-DEBUG-V2-ROM.

Die MP4-Dateien zeigen echte Emulatorbilder mit 1280×960 Pixeln und normaler Spielkamera. Die Bar-Aufnahme startet mit Link unten im Raum; nur der Aufnahmebuild ändert dafür seinen Einstieg. Der ausgelieferte Patch behält den regulären Eingang bei.

## Animationen und Hotelweg

Die Figuren benutzen die originale GoldenEye-Wachmann-Hierarchie: 16 Gelenke einschließlich Wurzel, 21 Matrizen einschließlich der zusätzlichen Matrizen an Gelenkübergängen. Die authentischen unbewaffneten Stand- und Laufbewegungen wurden aus der vom Nutzer bereitgestellten USA-ROM ausgelesen. Die ursprüngliche Zuordnung der Körpervertices zu den Matrizen wurde aus den GoldenEye-Displaylisten rekonstruiert und auf das bereitgestellte OBJ übertragen. Der größte Abstand bei der Körperzuordnung beträgt rund 4,3 mm im OBJ-Maßstab. Beide individuellen Köpfe und Klaas’ Bombenmaske folgen dem Kopfgelenk. Klaas bleibt proportional kleiner.

Die gemeinsamen 48 Stand- und 24 Laufposen brauchen 96.768 Bytes. Die RSP verarbeitet die Gelenkmatrizen; es gibt keine großen pro Figur kopierten Animations-Vertexpuffer. Der gesamte gemeinsame Overlay einschließlich beider Gesichter und Maskenkopie umfaßt rund 202 KiB.

Süd- und Ost-Unruhstadt teilen sich Teile ihrer sichtbaren Stadtgeometrie. Deshalb verwenden beide Actor-Auftritte denselben zeitabhängigen Weg in denselben Weltkoordinaten. Beim normalen Szenenwechsel an der Treppe bleibt die Position nachvollziehbar. Im südlichen Bereich werden die Figuren nach der östlichen Ecke verborgen; der östliche Bereich führt die Strecke zum Hoteleingang fort. Die vorhandene Hoteltür wird mit ihrem normalen NPC-Öffnungstimer geöffnet. Joko betritt die Lobby ab 11:59, Klaas ab 11:59:30; um 12:00 sind beide an ihren Gesprächsplätzen. Nach der Explosion unterbleibt dieser Weg vollständig. Der Barauftritt bleibt unverändert an den bisherigen Zweig gebunden.

Der Kamerafehler kam von einem fehlenden Text-Steuerzeichen: Die neuen Texte endeten zunächst als abschließende Einzeltexte. Jetzt enthalten sie wie die Jongleur-Dialoge das Event-Steuerzeichen 0x19. Dadurch bleibt Link im Gesprächsmodus, und der native Fokuswechsel führt die Kamera zum aktuellen Sprecher. Für die Gespräche an Tag 1 ist kein zusätzlicher Kameraeingriff erforderlich. Die Sonderbehandlung des Piratenhofs an Tag 2 ist dort separat beschrieben.

Prüfungen: 3.000 Kombinationen aus Tag, Uhrzeit, Sprache, Figur, Ort und Explosionszustand im kompilierten MIPS-Code; beide möglichen Gesprächsführer; Maskenzeitpunkt und genau eine native Bombe. Die erhaltenen Texte, fünf NPC-Listen und Objektbanken sowie der Update-BPS werden separat geprüft. Der portable Neubau ist bytegleich mit der Test-ROM. Die Extraktion der GoldenEye-Bewegungen ist mit `extract_goldeneye.py` ebenfalls reproduzierbar; dafür wird die lokale Original-ROM benötigt. Die Videos zeigen normale Emulatorbilder und die normale Kamera, mit vorbereitetem Spielstand und einmalig positioniertem Link zu Beginn des Tests.
