# Patrick im Schädelbucht-Tempel – Überarbeitung

Patrick wartet im ersten Innenraum auf Thaddäus. Andere Formen erhalten nur seinen kurzen Wartesatz. Als Thaddäus startet die jeweilige Szene samt Musik. Die Bewegungen verwenden 64 Posen pro Animation, weichere Laufkurven und Übergänge zwischen den Bewegungsarten. Am Strudel stehen Link, Patrick und die Bananenschale mit Abstand auf der größeren Eingangsplattform. Das störende Fass ist entfernt. Eine Nahaufnahme zeigt den Kontakt mit der Schale vor dem Sturz. Der gelieferte Patrick-Schrei wird bei beiden Stürzen als Mono-VADPCM-Stimme direkt im Spiel abgespielt. Beim Boss steht Patrick im tatsächlichen Gyorg-Raum am oberen Einstiegsloch und springt dort hinunter.

Die ursprüngliche Eispfeil-Truhe bleibt die Belohnung nach Wart. Sie zeigt jetzt den gelieferten Krabbenburger und die Meldung „Du hast den Krabbenburger erhalten. Moment mal.“ Anschließend erscheint Patrick. Im Gespräch übergibt er die echten Eispfeile über das native Fundstück-System. Diese Übergabe funktioniert unabhängig davon, ob frühere Patrick-Begegnungen ausgelassen wurden. Nach Gyorg erscheint Patrick bei Links Rückkehr am Kap Zora und bedankt sich für den geteilten Teleporter.

Die Robert-Habeck-Eule hat einen neuen Strandauftritt und unterbricht den Gekko-Kampf. Für Einziehen, Schläge und Herausschleudern werden die vorhandene Eule, der native Schleim, Gekkos Originalanimationen und MM-Effekte verwendet. Beim Strandabflug dreht sie sich zuerst in Flugrichtung. Im Gekko-Kampf spielt die originale Eulen-Fanfare auf dem dafür vorgesehenen Musikkanal; danach läuft die Kampfmusik weiter. Die Prügelsequenz verwendet eine feste Sitz-Skelettform, einzelne native Schlaganimationen, begrenzten Rückstoß und eine seitliche Kameraperspektive. Danach wird der vorherige Kampfzustand wiederhergestellt. Die Begegnungswerte liegen in den freien Wochenwerten 97/98 und werden beim normalen Zeitrücklauf gelöscht.

## Downloads

- [Neue MP4 mit Spielton, 720p – Direktdownload](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Patrick/Patrick-und-Habeck-V2-720p.mp4)
- [Neue Patrick-Musik als MP3 – Direktdownload](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Patrick/Patrick-MM-V2.mp3)
- [Aktueller kumulativer PAL11-BPS – Direktdownload](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps)
- [Bearbeitbares Patrick-Rig](Patrick-Rig.blend)

Die MP4 zeigt durchgängige native Szenen mit Schnitten zwischen den einzelnen Teststarts. Sie enthält auch Tag-/Nacht-Vergleiche der Spielerformen. Für die Gekko-Unterbrechung wird im Testaufbau ein einzelner Treffer ausgelöst. Die Wart-Truhenprüfung startet nach dem Kampf. Die Aufnahme ist kein vollständiger Tempel-Durchlauf. Musik und Schrei stammen aus dem Emulator. Ausgabeformat: H.264 Constrained Baseline, 960×720, 30 fps, yuv420p, AAC-LC und faststart.

![Bananenschale mit Abstand zwischen den Figuren](Bananenschale-V2.jpg)

![Eule und Gekko](Eule-im-Schleim-V2.jpg)

## Musik und Modelle

Die DS-Sequenz `SEQ_Space_action_minigame_theme` hat acht Stimmen und 450 Noten bei ungefähr 121 BPM. Ein Loop dauert 31,735552 Sekunden. Ihre Melodie, Gegenstimmen und der bewegte Basslauf bilden die Grundlage. Die neue Besetzung ersetzt die langsamen Streicher-Akkorde durch kurz ansprechende gezupfte Klänge und Mallets. Der Zweitakt-Percussionklang der DS-Bank wird anhand seines Rhythmus mit MM-Percussion nachgebildet. Kick und Snare sind getrennt besetzt; die geschriebene Echo-Stimme behält ihren geringeren Pegel. Die neue Mischung verwendet keinen Limiter und keine abschnittsweise Lautstärkeangleichung. Die Besetzung verwendet originale MM-Samples; der zusätzliche Subbass folgt den vorhandenen Bassnoten. Der Mix wird als zwei VADPCM-Stimmen vom Modul gestreamt. Die MP3 zeigt denselben Mix vor der N64-Kompression.

Das gelieferte Patrick-OBJ besitzt jetzt ein eigenes Rig mit sechs Gelenken sowie Idle-, Lauf-, Sprech-, Stolper- und Sprungposen mit jeweils 64 Frames. UV-Wiederholungen der Originaltexturen werden vor dem N64-Export aufgeteilt. Die Bananenschale und der Krabbenburger stammen aus den gelieferten Archiven. Der native Krabbenburger benötigt 3.824 der fest reservierten 8.192 Byte des Fundstück-Puffers. Das ursprüngliche Reservearchiv bleibt ebenfalls erhalten.

## Beleuchtung der Spielerformen

Thaddäus und Knofensa-Link schalteten in ihren eigenen Displaylisten die Beleuchtung ab. Die vorhandenen Meshes erhalten jetzt aus ihrer Geometrie berechnete Normalen und verwenden das Raumlicht. Positionen, UVs, Texturen, Alpha und Skelette bleiben unverändert. Die Tag-/Nacht-Aufnahmen zeigen die entsprechende Abdunklung und Farbänderung.

![Thaddäus nachts](Thaddaeus-Nacht.jpg)

![Knofensa tagsüber](Knofensa-Tag.jpg)

## Prüfung und Wiederaufbau

Die gezielten Spieltests prüfen die Warteantwort ohne Patrick-Musik, die Eispfeil-Übergabe, Abgänge, Rückkehr zur Tempelmusik, zwei aufeinanderfolgende Musikstarts im selben Prozess sowie beide Eulen-Szenen mit anschließender Steuerung. Auch der Wiederholungsfall mit bereits vorhandenen Eispfeilen wird geprüft: Er überspringt die erneute Fundstück-Übergabe und läuft bis zu Patricks Abschied durch. Beobachtet wurden keine Arena-Allokationsfehler oder Objektpuffer-Überläufe. Die aktuelle Prüfung steht in `Pruefung/V2/`; ältere Protokolle bleiben daneben erhalten. In den aktuellen Aufnahmen wurden mindestens etwa 461 KB freie Arena beobachtet. Der unveränderte Objektpuffer wird eingehalten.

1.568 bisherige DMA-Dateien sind unverändert. Die zwei zusätzlichen Spieler-Objektbanken ändern ausschließlich Normalen und die Beleuchtungsbits der betroffenen Displaylisten. Die bisherigen Helfer-Overlays im gemeinsamen Container bleiben bytegleich. Am vorhandenen Player-Overlay ändert sich ausschließlich der unbenutzte Fundstück-Eintrag `GI_2C`. Vorhandene Musik-Sequenzzeilen und Font-11-Programme bleiben erhalten; die bisher freien Programme 5/6/7 enthalten Musik und Schrei. Der kumulative BPS wurde auf die saubere PAL-Rev1-ROM angewendet und ergibt exakt das gebaute Ziel.

```sh
python tools/patrick/build.py bisher.z64 build/patrick
python tools/patrick/validate.py bisher.z64 build/patrick/final.z64 build/patrick/Erhaltung.json
```

`bisher.z64` ist der bisherige Zielstand mit SHA256 `4feb798d81f56f07526fa80dfb043d632392725af20e0fbea26974eae2af1960`. `Build-Inputs.zip` enthält die exakten vorbereiteten Geometrien, Posen, Texturen und den Loop. Benötigt werden Python mit Pillow/NumPy, FFmpeg, der vorhandene Zig-MIPS-Compiler, `sampleconv` und `seq64`; die lokalen Werkzeugpfade stehen in den Skripten. Die gelieferten Originalarchive und das gepackte Blender-Rig liegen daneben.
