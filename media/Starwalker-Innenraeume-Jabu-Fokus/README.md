# Starwalker im Inneren und Jabu Bull Worm: Fokus

[Alle Starwalker-Momente als MP4 (720p)](Starwalker-Alle-Momente-720p.mp4) ·
[Spielbilder als ZIP](Starwalker-Bilder-720p.zip) ·
[Neue Musik als MP3](Bull-Worm-MM-Fokus-Spielaufnahme.mp3) ·
[Kumulativer PAL-Rev.-1-Patch](Starwalker-Innenraeume-Jabu-Fokus-PAL11.bps)

## Starwalker

Elf Platzierungen an zehn Orten. Die Tempelbegegnungen liegen im Inneren:
Dämmerwald bei den fleischfressenden Pflanzen, Pic Hibernia auf der Plattform
vor der Wizrobe-Tür, Schädelbucht bei Wasserrad und Rohren und Felsenturm im
Raum mit den drei Spiegeln. Im umgedrehten Tempel schwebt er kopfüber über
einer inneren Plattform und sagt den anderen Satz. Auch die beiden Spinnenhäuser
haben ihre Begegnung weiter innen. Brunnen, innerer Bereich des Verborgenen
Schreins, Mondwiese und Piratenhof sind enthalten. Die vollständigen exakten
Sätze und Koordinaten stehen in `tools/starwalker/README.md` und im Quellen-ZIP.
In der Piratenfestung heißt es ausdrücklich “Those pirates are turning me on.”

Das Originalmodell mit sieben Knochen, seine Proportionen, Kontur und Palette
bleiben erhalten. Die Beleuchtung verwendet MMs native Umgebungs-, Richtungs-
und nahe Punktlichter sowie Nebel und Schatten. Keine Bildaufhellung.
Der Gast dreht sich zu Link; kopfüber stimmt auch sein Kollisionszylinder.

Ein vorhandener fehlerhafter Objektpuffer-Hook wurde korrigiert: nur die drei
betroffenen schweren Tempelszenen bekommen 1600 statt 1380 KiB. Originalgegner
und Objekte bleiben erhalten. Alle elf Gespräche wurden nativ mit 8 MiB RAM
getestet, ohne fehlgeschlagene Zuweisung und ohne Objektpuffer-Überlauf. Bei Pic
Hibernia wurde nach dem Gespräch die Tür geöffnet und der Wizrobe-Raum betreten;
beide Räume wurden beobachtet. Minimum über alle Tests: 628240 freie Bytes.

## Bull Worm: Fokus

Der hohe originale MM-Klang der vorherigen Fassung bei etwa 0:42 (Bank 3,
Instrument 11) trägt jetzt die Hauptmelodie durchgehend. Die Hauptstimme wird
eine Oktave höher gespielt. Die unpassende Einleitungsbläserstimme ist durch
leiseren Orgelsupport ersetzt, konkurrierende Begleitstimmen sind zurückgenommen.
Rockorgel, Bass und Schlagzeug bleiben. Verbundene Melodiephrasen erhalten
längere Gates und Ausklänge; echte Pausen bleiben. Die vorhandenen 1385 Noten
und ihre Einsätze werden verwendet, es wurden keine Noten hinzu komponiert.
Die MIDI-Quelldatei bleibt unverändert. Ausschließlich originale MM-Samples,
keine DS-Klänge oder neu erzeugten Synthesizerwellen.

Die vorher veröffentlichte Legato-Fassung bleibt separat erhalten. Die neue MP3
ist ein vollständiger, sauber ausgerichteter Loop aus dem nativen Spielton,
kein nachträglich lauter gemachtes Beispiel. RMS rund 3980/32767 und Peak 15647,
entsprechend praktisch gleicher Gesamtlautstärke wie zuvor. Der Spiel-Loop ist
53,333 Sekunden lang und wird als 32-kHz-ADPCM-Stream mit einer Musikstimme
abgespielt. Originalinstrumente 0–16 einschließlich Labormusik bleiben identisch.
Artikulation, Pegel pro Sekunde und Installation sind in den JSON-Berichten.

## Video, Patch und Reproduktion

Die 960×720-MP4 zeigt elf jeweils ununterbrochene Begegnungen mit nativem Ton.
Nur zwischen Orten wird geschnitten; oben steht der jeweilige Ortsname. Der
Pic-Hibernia-Ausschnitt zeigt zusätzlich das anschließende Betreten des Kampfraums.
Für jede Aufnahme sind Teststand und Einstieg vorbereitet. Beim privaten
Schädelbucht-Test wird die Schildkröten-Ankunft übersprungen; Produktions-
Eingänge, Ankunftsskripte und Spielerspawns werden dadurch nicht verändert.
Ein durchgehender Spielweg zwischen allen Orten wird nicht behauptet.

Der kumulative BPS-Patch wird auf eine saubere europäische MM-ROM, Revision 1,
angewandt (SHA256 in `validation.json`). Vollständig angewandt und bytegenau
mit dem gebauten Ziel verglichen. 4699 bestehende Texte, alle 141 Guide-Seiten
und die bisherigen übrigen Quest-Overlays wurden gegenüber der Ausgangsbasis
geprüft. Der anschließende Musikschritt verändert nur den Jabu-Stream, seine
Fontreferenz und zwei Audiopointer; sämtliche Starwalker-Räume bleiben gleich.
ROMs werden nicht veröffentlicht. Der Patch enthält den bisherigen Projektstand.

Quellen und native Prüfskripte sind in `Starwalker-Jabu-Fokus-Quellen.zip`.
Musik-Reproduktion: zuerst die Legato-Version erzeugen, dann
`bull_worm_focus.py OUT ORIGINAL.mid MM.sf2 PATCHES.json V9_STEMS LEGATO_STEMS`
und schließlich `update_synth_stream.py STARWALKER.z64 FOKUS.wav BANK_OUT FINAL.z64`.

## Reihenfolge in der MP4

- 00:00 – Daemmerwald-Tempel
- 00:11 – Vor dem Wizrobe-Raum
- 00:46 – Schaedelbucht-Tempel
- 00:58 – Felsenturm-Tempel
- 01:10 – Felsenturm - umgedreht
- 01:22 – Brunnen
- 01:34 – Spinnenhaus im Sumpf
- 01:45 – Spinnenhaus an der Kueste
- 01:57 – Geheimer Schrein
- 02:09 – Mondwiese
- 02:21 – Piratenfestung
