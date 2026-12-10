# Gerade Magenkammern, Deckensprung und neue Synthfassung

Der kumulative BPS-Patch wird auf die **saubere europäische Majora’s-Mask-ROM, Revision 1 (PAL 1.1)** angewendet. Keine vollständige ROM enthalten.

## Änderungen

**Mund → Magen 1 → Magen 2 → Magen 3.** Alle Kammern liegen auf derselben X-Achse. Die seitlichen Abzweigungen sind entfernt. Die Rückwände der gelieferten originalen OoT-Raumgeometrie haben passende Öffnungen; kurze, niedrige Verbindungen führen jeweils zum nächsten Magen. Die instabilen Versuchsmatrizen sind entfernt und der sichtbare Boden ist an den Kollisionsboden angepasst. Die Raumübergänge laden den nächsten Raum über das normale MM-System mit einer dunklen Überblendung. Höchstens zwei Räume sind gleichzeitig geladen. Der kleine Link kann durch die Engstellen; die Zora-Maske vorher abnehmen.

Raab bleibt an Tag 1 im ersten Magen, sein bisheriges Skelett liegt an Tag 2 im zweiten und die Knochen an Tag 3 im dritten. Fernseher, Woody und die beiden gewünschten Taja-Kommentare bleiben erhalten. Vader bleibt ausdrücklich außerhalb des Spiels; seine Vorlage ist gesichert.

Die Sumpfspinne hängt an der Decke, bis Link durch die normale Tür vollständig eingetreten ist. Dann springt sie schnell nach vorn, dreht sich in die Landepose und landet mit originalen MM-Geräuschen. Anschließend verfolgt sie Link über den freien Boden zwischen den Hindernissen. Ihr ursprüngliches Modell, Rig, Laufzyklus und die Belohnung von **fünf Tokens** bleiben erhalten. Nach dem Töten gibt es bei erneutem Betreten keinen weiteren Sprung; es gelten die ursprünglichen Skulltula-Flags.

## Neue Musik

Bull Worm hat eine neue elektronische Klanggestaltung nach dem Ansatz der bereits bestätigten Laborfassung: durchgehender detuneter Synth-Lead, tiefer Subbaß, ein verzerrter Puls-Riff, FM-Tastenklänge, Synth-Akkorde und digitale Akzente. Die beiden Schlagzeugstimmen verwenden die Originalklänge aus der gelieferten DS-Fassung.

**1.385 originale Noten, keine neu komponierten Noten; Notenlängen und Rhythmus erhalten.** Die Stimmen wurden einzeln gerendert und in ihren tatsächlich aktiven Abschnitten ausgepegelt. Der fertige Mix wird wie die Laborfassung als VADPCM-Loop gestreamt: 22.050 Hz, rund 53,33 Sekunden, ein Audiokanal. Dadurch gehen keine Stimmen durch das gleichzeitige Abspielen vieler nativer Instrumente verloren. Die MP3 stammt aus der tatsächlichen Spiel-Audioengine, ohne zusätzliche Exportverstärkung. Der kurze MP3-Ausklang verändert den eingebauten Loop nicht.

Das beiliegende Synth-MIDI verwendet elektronische General-MIDI-Programme. Die Schlagzeugnoten sind auf ein GM-Kit umgesetzt. Externe MIDI-Spieler können anders klingen als der fertig berechnete DSP-Mix; die MP3 und die MP4s zeigen den verbindlichen Spielklang. Die originale Notenquelle und ihre DS-SoundFont bleiben im vorherigen Ordner `Jabu-Drei-Maegen` erhalten.

Der bestätigte Labor-Stream auf Programm 16 ist bytegleich erhalten. Die neue Jabu-Fassung nutzt ausschließlich das zusätzliche Programm 17 einer Kopie von Musikbank 3. Alle bisherigen Programme 0–16, die Original-Samples, Spider Dance V10, die Küstenspinnen, die anderen Quests und alle 141 Guide-Seiten bleiben erhalten.

## Direkte Dateien

- [Kumulativer BPS-Patch](Jabu-Linear-Synth-PAL11.bps)
- [Neue Synthfassung – MP3 aus dem Spiel](Bull-Worm-Synth-Spielpegel.mp3)
- [Überarbeitetes Synth-MIDI](Bull-Worm-Synth.mid)
- [Gerader Rundgang durch alle Mägen – 720p, Tag 1](Jabu-Gerade-Tag-1-720p.mp4)
- [Tag 2](Jabu-Gerade-Tag-2-720p.mp4) / [Tag 3](Jabu-Gerade-Tag-3-720p.mp4)
- [Sumpfspinne: normaler Türdurchgang und Deckensprung – 720p](Sumpfspinne-Deckensprung-720p.mp4)
- [Sumpfspinne: Bogentreffer nach dem Sprung – 720p](Sumpfspinne-Bogentest-720p.mp4)

Die Aufnahmen laufen in normalem Tempo und zeigen echte Emulatorbilder mit unverändertem Spielton. Testspielstände richten Tageszustand und Startposition **vor** Aufnahmebeginn ein. Während der Aufnahme erfolgen Bewegung, Türbenutzung und Treffer ausschließlich durch Controller-Eingaben. Keine gesetzten Kamerapositionen oder Positionssprünge. Der Spinnenfilm endet nach einem durchgehenden 18-Sekunden-Ausschnitt; innerhalb dieses Ausschnitts gibt es keinen Schnitt.

## Prüfung und Quellen

Alle drei Räume an allen drei Tagen gerade durchquert und bis aus dem ursprünglichen Mund zurückgegangen. Seitliche Abweichung im Kontrolllauf unter einer Welteinheit. Die Raum-Musikzuordnung wird am Ausgang zurückgesetzt. Im geraden Jabu-Rundgang mindestens rund **1,09 MB** frei, beim Spinnen-Türdurchgang rund **0,92 MB**; keine fehlgeschlagenen Reservierungen. Die neue Musik-MP3 und die drei Jabu-Aufnahmen enthalten keine geclippten Samples. Der Spinnenfilm übernimmt den unveränderten nativen Spielton einschließlich der normalen Türgeräusche. Der finale Bogentest liefert fünf Tokens mit den Flags `0x21600001`.

Der Patch wurde vollständig auf die saubere PAL-1.1-ROM angewendet und byteweise mit dem finalen Build verglichen. ROM-Größe unverändert 128 MiB. Details stehen in `validation.json`, `native-tests.json` und `audio-audit.json`.

Neue Quellen: `tools/jabu-stomach/serial_geometry.py`, `serial_build.py`, `bull_worm_synth.py`, `install_synth_stream.py`; Deckensprung: `tools/coast-spiders/swamp_ambush.h`. Die bestehenden Capture-Quellen bleiben für frühere Fassungen erhalten; neue Capture-Quellen enthalten `linear` beziehungsweise `ceiling` im Namen. Der Cloud-Workspace sichert Build und Arbeitsdateien unter `/workspace/shared/builds/Jabu-Linear-Synth/`. Bestehende lokale Arbeit wurde nicht zurückgesetzt.

Build-Reihenfolge: dokumentierte V10-Basis → `serial_build.py` mit den vorhandenen Arbeitsinputs → `refresh_swamp.py` mit dem neu kompilierten Actor und `swamp-navigation.bin` → `install_synth_stream.py` mit dem aus der originalen MIDI erzeugten Synth-WAV. Der Synth-Renderer nimmt Ausgabeverzeichnis, Original-MIDI und Original-DS-SoundFont als drei Argumente. `install_synth_stream.py` nimmt Basis-ROM, WAV, Audio-Arbeitsverzeichnis, Ziel-ROM und optional den Pfad zu `sampleconv`. Die V10-Basis hat SHA256 `1b6d862f1cff61ab1ca6b6ae1e74c1a1d69cc7b31cfb1f157402f1b8f24d5e8b`.
