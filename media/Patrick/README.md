# Patrick im Schädelbucht-Tempel

Patrick wartet im ersten Innenraum auf Thaddäus. Andere Formen erhalten nur seinen kurzen Wartesatz. Als Thaddäus startet die jeweilige Szene samt Musik. Danach läuft Patrick aus dem festen Kamerabild, stürzt in den Strudel oder springt am oberen Bosszugang weiter.

Die ursprüngliche Eispfeil-Truhe bleibt die Belohnung nach Wart. Sie zeigt jetzt den gelieferten Krabbenburger und die Meldung „Du hast den Krabbenburger erhalten. Moment mal.“ Anschließend erscheint Patrick. Im Gespräch übergibt er die echten Eispfeile über das native Fundstück-System. Diese Übergabe funktioniert unabhängig davon, ob frühere Patrick-Begegnungen ausgelassen wurden. Nach Gyorg erscheint Patrick bei Links Rückkehr am Kap Zora und bedankt sich für den geteilten Teleporter.

Die Robert-Habeck-Eule hat einen neuen Strandauftritt und unterbricht den Gekko-Kampf. Für Einziehen, Schläge und Herausschleudern werden die vorhandene Eule, der native Schleim, Gekkos Originalanimationen und MM-Effekte verwendet. Danach wird der vorherige Kampfzustand wiederhergestellt. Die Begegnungswerte liegen in den freien Wochenwerten 97/98 und werden beim normalen Zeitrücklauf gelöscht.

## Downloads

- [MP4 mit den Auftritten, 720p – Direktdownload](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/cada48f60d3673af29e4976439311b1036c548a0/media/Patrick/Patrick-und-Habeck-720p.mp4)
- [Patrick-Musik als MP3, zwei Loops – Direktdownload](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/cada48f60d3673af29e4976439311b1036c548a0/media/Patrick/Patrick-MM.mp3)
- [Aktueller kumulativer PAL11-BPS – Direktdownload](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/cada48f60d3673af29e4976439311b1036c548a0/media/Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps)
- [Bearbeitbares Patrick-Rig](Patrick-Rig.blend)

Die MP4 ist ein Überblick aus einzelnen nativen Spieltests mit Schnitten zwischen den Schauplätzen. Die Prüftreiber verwenden isolierte Startstände; für die Gekko-Unterbrechung wird ein einzelner Treffer im Testaufbau ausgelöst. Die Aufnahme ist kein vollständiger Tempel-Durchlauf. Der Ton stammt aus dem Emulator. Ausgabeformat: H.264 Constrained Baseline, 960×720, 30 fps, yuv420p, AAC-LC und faststart.

![Patrick im Gespräch](Erstes-Treffen.jpg)

![Krabbenburger als natives Fundstück](Krabbenburger.jpg)

## Musik und Modelle

Die DS-Sequenz `SEQ_Space_action_minigame_theme` hat acht Stimmen und 450 Noten bei ungefähr 121 BPM. Ein Loop dauert 31,735552 Sekunden. Ihre Melodie, Gegenstimmen und der bewegte Basslauf bilden die Grundlage. Die Besetzung verwendet originale MM-Samples; der zusätzliche Subbass folgt den vorhandenen Bassnoten. Der Mix wird als zwei VADPCM-Stimmen vom Modul gestreamt. Die MP3 zeigt denselben Mix vor der N64-Kompression.

Das gelieferte Patrick-OBJ besitzt jetzt ein eigenes Rig mit sechs Gelenken sowie Idle-, Lauf-, Sprech-, Stolper- und Sprungposen. UV-Wiederholungen der Originaltexturen werden vor dem N64-Export aufgeteilt. Die Bananenschale und der Krabbenburger stammen aus den gelieferten Archiven. Der native Krabbenburger benötigt 3.824 der fest reservierten 8.192 Byte des Fundstück-Puffers. Das ursprüngliche Reservearchiv bleibt ebenfalls erhalten.

## Prüfung und Wiederaufbau

Die gezielten Spieltests prüfen die Warteantwort ohne Patrick-Musik, die Eispfeil-Übergabe, Abgänge, Rückkehr zur Tempelmusik, zwei aufeinanderfolgende Musikstarts im selben Prozess sowie beide Eulen-Szenen mit anschließender Steuerung. Auch der Wiederholungsfall mit bereits vorhandenen Eispfeilen wird geprüft: Er überspringt die erneute Fundstück-Übergabe und läuft bis zu Patricks Abschied durch. Beobachtet wurden keine Arena-Allokationsfehler oder Objektpuffer-Überläufe. Messwerte und Erhaltungsprüfung stehen in `Pruefung/`.

1.571 bisherige DMA-Dateien sind unverändert. Die bisherigen Helfer-Overlays im gemeinsamen Container bleiben bytegleich. Am vorhandenen Player-Overlay ändert sich ausschließlich der unbenutzte Fundstück-Eintrag `GI_2C`. Vorhandene Musik-Sequenzzeilen und Font-11-Programme bleiben erhalten. Der kumulative BPS wurde auf die saubere PAL-Rev1-ROM angewendet und ergibt exakt das gebaute Ziel.

```sh
python tools/patrick/build.py bisher.z64 build/patrick
python tools/patrick/validate.py bisher.z64 build/patrick/final.z64 build/patrick/Erhaltung.json
```

`bisher.z64` ist der bisherige Zielstand mit SHA256 `4feb798d81f56f07526fa80dfb043d632392725af20e0fbea26974eae2af1960`. `Build-Inputs.zip` enthält die exakten vorbereiteten Geometrien, Posen, Texturen und den Loop. Benötigt werden Python mit Pillow/NumPy, FFmpeg, der vorhandene Zig-MIPS-Compiler, `sampleconv` und `seq64`; die lokalen Werkzeugpfade stehen in den Skripten. Die gelieferten Originalarchive und das gepackte Blender-Rig liegen daneben.
