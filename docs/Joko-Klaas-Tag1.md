# Joko und Klaas: Tag 1

Joko und Klaas stehen morgens auf dem südlichen Hauptplatz. Beide können das gemeinsame Gespräch beginnen. Der normale Gesprächsfokus wechselt wie bei den Jongleuren zum jeweiligen Sprecher; die Textbox nennt zusätzlich seinen Namen. Klaas ist bei gleicher Körperproportion rund neun Prozent kleiner als Joko.

| Bedingung | Zeit und Ort |
|---|---|
| Noch nicht explodiert | Tag 1, 06:00 bis 12:00: Süd-Unruhstadt |
| Noch nicht explodiert | Tag 1, 12:00 bis 18:00: Hotel-Lobby |
| Noch nicht explodiert | Nacht 1: Milchbar; der normale Zugang öffnet weiterhin erst um 22:00 |
| Gespräch am Hauptplatz abgeschlossen | Tag und Nacht 1: Beide liegen vor dem südlichen Stadttor auf der Termina-Ebene; keine Hotel-/Bar-Auftritte |

Während Klaas seine Maske erwähnt, erscheint die ursprüngliche N64-Bombenmaske auf seinem Kopf. Die normale Maske ist eine eigene Kopie des ursprünglichen Objekts; die Alte Damen Maske des Spielers wird nicht verändert. Die Texturanimation für den Spieler wird für diese statische NPC-Maske nicht benötigt. Der Knall nutzt EnBom und seinen normalen Ton, Lichtblitz und Explosions-Effekt. Sein Angriffskollider ist für diesen Gag ausgeschaltet. Die beiden Figuren fliegen nach oben und verschwinden.

Die Entscheidung liegt in Wochevent-Byte 99, Bit 0x20. Die übrigen Quest-Bits bleiben erhalten. Nintendos Zyklus-Persistenztabelle setzt Byte 99 beim Lied der Zeit zurück. Für Tag 2 und 3 sind noch keine neuen Auftritte vorgesehen. Die neuen Auftritte und Dialoge sind für Deutsch implementiert.

Die leicht korrigierten [Dialoge](Joko-Klaas-Tag1-Dialoge.txt) behalten den improvisierten Ton. Neue Texte verwenden die Rechtschreibung vor 1996, insbesondere „daß“.

Die vier ursprünglichen NPC-Listen und Objektbanken bleiben erhalten. Sämtliche 4.567 bestehenden deutschen Text-IDs bleiben bytegenau erhalten; hinzu kommen 16 neue IDs. Der native Actor teilt Körper- und Maskendaten zwischen beiden Figuren. Die ROM bleibt 64 MiB groß.

Der Komplettpatch ist für die unveränderte europäische Majora’s-Mask-Revision 1. Er enthält den bisherigen Projektstand einschließlich Fortschritt-Debug und Bernds Sumpf-Fix. Der kleine Update-Patch erwartet die letzte Bernd-ROM mit diesem Fix. Der zusätzliche DEBUG-V2-Patch erwartet die ursprüngliche Fortschritt-DEBUG-V2-ROM.

Die MP4-Dateien zeigen echte Emulatorbilder mit 1280×960 Pixeln und normaler Spielkamera. Die Bar-Aufnahme startet mit Link unten im Raum; nur der Aufnahmebuild ändert dafür seinen Einstieg. Der ausgelieferte Patch behält den regulären Eingang bei.
