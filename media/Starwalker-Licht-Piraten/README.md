# Starwalker: alle Momente, native Beleuchtung und Piratenfestung

[Alle Begegnungen als MP4, 720p](Starwalker-Alle-Momente-720p.mp4) ·
[Alle Spielbilder als ZIP](Starwalker-Bilder-720p.zip) ·
[Kumulativer PAL-Rev.-1-Patch](Starwalker-Licht-Piraten-PAL11.bps)

Elf Platzierungen an zehn Orten; zusätzlich ein Nachtvergleich in der
Piratenfestung. Die einzelnen Clips liegen in `Szenen`, die unveränderten
960×720-Spielbilder in `Bilder`.

## Beleuchtung

Das ursprüngliche Material hatte G_LIGHTING ausgeschaltet. Der Build leitet
passende Vertexnormalen aus dem vorhandenen Modell ab und verwendet nun die
native Umgebungs-, Richtungs- und nahe Punktbeleuchtung von MM. Die umgedrehte
Felsenturm-Pose dreht ihre Normalen mit. Nebel und Bodenschatten bleiben nativ.
Es gibt keinen Leuchtfaktor oder nachträglich aufgehellte Spielszenen.
Geometrie, UVs, Farbpalette, schwarze Kontur und sieben Knochen sind erhalten.
Der Tages-/Nachtvergleich bestätigt eine sichtbare Lichtänderung bei gleicher
Kamera. Der vorhandene Vertexspeicher wird genutzt; zusätzliche Lichttexturen
oder zusätzliche Runtime-Modelldaten sind nicht nötig.

In der Piratenfestung sagt er “Those pirates are pissing me off.” Er steht bei
(650, -140, -1000) am Zugang zum Hof, abseits der Patrouillenrouten. Alle drei
nativen Raum-Actorlisten und zugehörigen Szenenreferenzen enthalten ihn.
Bestehende Piratinnen, Objekte und Pfade werden unverändert übernommen.

## Aufnahmen und Prüfung

Die MP4 besteht aus zwölf klar benannten, jeweils ununterbrochenen Begegnungen.
Nur zwischen verschiedenen Aufnahmen wird geschnitten. Die Ausschnitte haben
Ortsschilder am oberen Rand, sonst natives Bild und nativen Spielton ohne
Lautstärkeanhebung. Für den Einstieg wurden die Test-Spielstände und Spawns
vorbereitet; es wird kein zusammenhängender Laufweg durch alle Orte behauptet.
Die Produktionsdatei behält alle bisherigen Eingänge und Spielerspawns.

Alle elf Gespräche und der Nachtvergleich wurden im Emulator mit 8 MB RAM
geprüft, ohne fehlgeschlagene Speicherzuweisungen. Die genaue Speicherbelegung
steht in `validation.json`. 4.699 bestehende Texte, alle 141 Guide-Seiten,
die bisherigen Musikdaten und übrigen Quest-Overlays sind bytegenau erhalten.
Die Beleuchtungskorrektur verändert die vorhandenen Normalenbytes im Modell,
keine Proportionen oder Texturen.

Der BPS-Patch enthält den gesamten bisherigen Projektstand und wird auf eine
unveränderte europäische Majora’s-Mask-ROM, Revision 1 (PAL), angewandt. Er wurde
angewandt und vollständig mit dem gebauten Ziel verglichen. ROMs sind nicht
Bestandteil dieses Downloads. Quellen: `tools/starwalker` bzw. Quellen-ZIP.

## Reihenfolge in der MP4

- 00:00 – Daemmerwald-Tempel
- 00:11 – Pic-Hibernia-Tempel
- 00:23 – Schaedelbucht-Tempel
- 00:35 – Felsenturm-Tempel
- 00:47 – Felsenturm - umgedreht
- 00:58 – Brunnen
- 01:10 – Spinnenhaus im Sumpf
- 01:22 – Spinnenhaus an der Kueste
- 01:34 – Geheimer Schrein
- 01:46 – Mondwiese
- 01:57 – Piratenfestung
- 02:09 – Piratenfestung - Nacht, Tag 2
