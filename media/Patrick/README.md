# Patrick im Schädelbucht-Tempel – Überarbeitung

Patrick wartet im ersten Innenraum auf Thaddäus. Andere Formen erhalten nur seinen kurzen Wartesatz. Als Thaddäus startet die jeweilige Szene samt Musik. Die Bewegungen verwenden 64 Posen pro Animation, weichere Laufkurven und Übergänge zwischen den Bewegungsarten. Am Strudel stehen Link, Patrick und die Bananenschale mit Abstand auf der größeren Eingangsplattform. Das störende Fass ist entfernt. Eine Nahaufnahme zeigt den Kontakt mit der Schale vor dem Sturz. Der gelieferte Patrick-Schrei wird bei beiden Stürzen als Mono-VADPCM-Stimme direkt im Spiel abgespielt. Beim Boss steht Patrick im tatsächlichen Gyorg-Raum am oberen Einstiegsloch und springt dort hinunter.

Die ursprüngliche Eispfeil-Truhe bleibt die Belohnung nach Wart. Sie zeigt jetzt den gelieferten Krabbenburger und die Meldung „Du hast den Krabbenburger erhalten. Moment mal.“ Anschließend erscheint Patrick. Im Gespräch übergibt er die echten Eispfeile über das native Fundstück-System. Diese Übergabe funktioniert unabhängig davon, ob frühere Patrick-Begegnungen ausgelassen wurden. Nach Gyorg erscheint Patrick bei Links Rückkehr am Kap Zora und bedankt sich für den geteilten Teleporter.

Die Robert-Habeck-Eule sitzt am Strand auf einem originalen Sonnenschirm. Bei beiden neuen Auftritten spielt die native Eulenmusik; anschließend kehrt die jeweilige Hintergrundmusik zurück. Im Gekko-Kampf bewegt sich der Schleim zur Eule, umschließt sie und zieht sie hinein. Gekko wechselt in einer schnellen Serie von 14 Schlägen und Tritten zwischen seinen ursprünglichen Angriffspositionen. Seine originale Schleim-Verformung bereitet den Rauswurf vor. Die Eule überschlägt sich, schlägt auf dem Boden auf und rutscht aus; die Kamera verfolgt den Flug. Danach werden der vorherige Kampfzustand, die Schleim-Verformungsdaten und die Steuerung wiederhergestellt. Patricks Begegnungen verwenden die freien Wochenwerte 97/98 und werden beim Zeitrücklauf gelöscht. Die drei neuen Eulen-Auftritte bleiben nach der Ja-Bestätigung dauerhaft abgeschlossen; die Details und Text-IDs stehen unter [Eule](Eule/README.md).

## Downloads

- [Neue MP4 mit Spielton, 720p – Direktdownload](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Patrick/Habeck-Strand-und-Gekko-720p.mp4)
- [Neue Patrick-Musik als MP3 – Direktdownload](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Patrick/Patrick-MM-V6.mp3)
- [Aktueller kumulativer PAL11-BPS – Direktdownload](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps)
- [Bearbeitbares Patrick-Rig](Patrick-Rig.blend)

Die aktuelle MP4 zeigt beide Eulen-Szenen mit nativem Spielton. Jede Szene ist durchgängig; ein Schnitt kennzeichnet den getrennten Teststart. Für die Gekko-Unterbrechung wird ein einzelner nativer Treffer ausgelöst. Ausgabeformat: H.264 Constrained Baseline, 960×720, 30 fps, yuv420p, AAC-LC und faststart. Die frühere Gesamtübersicht `Patrick-und-Habeck-V3-720p.mp4` mit der damaligen Musik bleibt erhalten. Die aktuelle Musik V5 ist separat als MP3 verfügbar und im kumulativen Patch enthalten.

![Habeck auf dem Sonnenschirm](Habeck-Sonnenschirm-V3.png)

![Eule und Gekko](Eule-im-Schleim-V3.jpg)

## Musik und Modelle

Die DS-Sequenz `SEQ_Space_action_minigame_theme` hat acht Stimmen und 450 Noten bei ungefähr 121 BPM. Ein Loop dauert 31,735552 Sekunden. Die neue Besetzung wurde aus der originalen DS-Bank, ihren Hüllkurven und Modulationen sowie einer nativen Referenz mit 16 Stimmen abgeleitet. Die kurzen MIDI-Noten allein beschreiben den klingenden Nachhall nicht: Die Glockenstimme benötigt lange überlappende Ausklänge; die leise Fläche schwillt langsam an. Ein lauter Wah-Klang enthält bereits einen eigenen Rhythmus innerhalb des Samples und ist keine Hi-Hat.

Die MM-Fassung erhält den Basslauf, die Glocken-Dyaden, die wackelnde Antwortstimme und die späteren Akzente. Der Wah-Rhythmus wird mit originalen MM-Gitarren-Samples und 13 gemessenen inneren Anschlägen je Phrase rekonstruiert. Sein tiefer Grundton und die Filterbewegung sind eine Annäherung; die DS-Wellenform wird nicht importiert. Für den perkussiven Bass betont ein MM-Mallet die im Original dominante vierte Harmonische, unterstützt von einem leisen Basskörper im geschriebenen Register. Die Antwortstimme übernimmt die ursprüngliche Tonhöhenmodulation. Die ruhige Synth-Fläche erhält den langsamen Anschwellverlauf und das Tremolo. Die Ausklänge berücksichtigen die tatsächlichen Abbrüche der ursprünglichen Stimmenverwaltung.

Verwendet werden ausschließlich originale MM-Samples. Die Melodie und ihre Anschläge bleiben aus der Originalsequenz; es gibt keine neue Gegenmelodie. Ein kurzer gemeinsamer Raumanteil verbindet die Stimmen. Kein Limiter und keine abschnittsweise Lautstärkeangleichung werden verwendet. Der Mix wird als zwei VADPCM-Stimmen vom Modul gestreamt. Die MP3 zeigt denselben Mix vor der N64-Kompression. `Source-Audit-V3/` enthält die gemessenen Original-Hüllkurven, Noten-Lebenszeiten und Wah-Ereignisse; `Musik-V3.json` dokumentiert die Besetzung. `tools/patrick/arrange_from_source.py` erzeugt den Mix aus MIDI, dekodierten MM-Samples und diesen Steuerdaten.

Die Balancefassung V4 behält sämtliche V3-Instrumente. Der obere Bassanteil erhält einen frühen Anschlag und leiseren Nachklang, während der tiefe Körper stärker trägt. Die Glocken gewinnen Anschlag-Obertöne, treten aber während der geschriebenen Antwortphrasen zurück. Spätere Akzente erhalten Platz über dem oberen Bass; die Snare erhält mehr Körper und eine kurze Öffnung im Wah-Klang. Die geschriebene Echo-Stimme ist dezent angehoben. Diese Abstimmung verwendet die Präsenz-Trennung der Labor-Mischung, ohne deren Instrumentierung zu übernehmen. `--balance` wählt sie im Renderer aus; ohne die Option bleibt V3 reproduzierbar. Quellen und Abgleich stehen in `Musik-V4.json` und `Pruefung/V4/`.

Das gelieferte Patrick-OBJ besitzt jetzt ein eigenes Rig mit sechs Gelenken sowie Idle-, Lauf-, Sprech-, Stolper- und Sprungposen mit jeweils 64 Frames. UV-Wiederholungen der Originaltexturen werden vor dem N64-Export aufgeteilt. Die Bananenschale und der Krabbenburger stammen aus den gelieferten Archiven. Der native Krabbenburger benötigt 3.824 der fest reservierten 8.192 Byte des Fundstück-Puffers. Das ursprüngliche Reservearchiv bleibt ebenfalls erhalten.

## Beleuchtung der Spielerformen

Thaddäus und Knofensa-Link schalteten in ihren eigenen Displaylisten die Beleuchtung ab. Die vorhandenen Meshes erhalten jetzt aus ihrer Geometrie berechnete Normalen und verwenden das Raumlicht. Positionen, UVs, Texturen, Alpha und Skelette bleiben unverändert. Die Tag-/Nacht-Aufnahmen zeigen die entsprechende Abdunklung und Farbänderung.

![Thaddäus nachts](Thaddaeus-Nacht.jpg)

![Knofensa tagsüber](Knofensa-Tag.jpg)

## Prüfung und Wiederaufbau

Die gezielten Spieltests prüfen die Warteantwort ohne Patrick-Musik, die Eispfeil-Übergabe, Abgänge, Rückkehr zur Tempelmusik, zwei aufeinanderfolgende Musikstarts im selben Prozess sowie beide Eulen-Szenen mit anschließender Steuerung. Auch der Wiederholungsfall mit bereits vorhandenen Eispfeilen wird geprüft: Er überspringt die erneute Fundstück-Übergabe und läuft bis zu Patricks Abschied durch. Beobachtet wurden keine Arena-Allokationsfehler oder Objektpuffer-Überläufe. Die aktuelle Prüfung steht in `Pruefung/V3/`; ältere Protokolle bleiben daneben erhalten. In den neuen Szenen wurden mindestens 456.608 Byte freie Arena beobachtet. Der unveränderte Objektpuffer wird eingehalten.

1.568 bisherige DMA-Dateien sind unverändert. Die zwei zusätzlichen Spieler-Objektbanken ändern ausschließlich Normalen und die Beleuchtungsbits der betroffenen Displaylisten. Die bisherigen Helfer-Overlays im gemeinsamen Container bleiben bytegleich. Am vorhandenen Player-Overlay ändert sich ausschließlich der unbenutzte Fundstück-Eintrag `GI_2C`. Vorhandene Musik-Sequenzzeilen und Font-11-Programme bleiben erhalten; die bisher freien Programme 5/6/7 enthalten Musik und Schrei. Der kumulative BPS wurde auf die saubere PAL-Rev1-ROM angewendet und ergibt exakt das gebaute Ziel.

```sh
python tools/patrick/build.py bisher.z64 build/patrick
python tools/patrick/validate.py bisher.z64 build/patrick/final.z64 build/patrick/Erhaltung.json
```

`bisher.z64` ist der bisherige Zielstand mit SHA256 `4feb798d81f56f07526fa80dfb043d632392725af20e0fbea26974eae2af1960`. `Build-Inputs.zip` enthält die exakten vorbereiteten Geometrien, Posen, Texturen und den Loop. Benötigt werden Python mit Pillow/NumPy, FFmpeg, der vorhandene Zig-MIPS-Compiler, `sampleconv` und `seq64`; die lokalen Werkzeugpfade stehen in den Skripten. Die gelieferten Originalarchive und das gepackte Blender-Rig liegen daneben.

V5 (`--punch`): Wah-Rhythmus4dB und Fläche2dB zurückgenommen, stärkerer bestehender MM-Bass mit leiser Oktavstütze desselben Instruments. Die geschriebenen Akzente entwickeln sich über die Abschnitte; Noten und frühere Fassungen bleiben erhalten.

V6 (`--clarity`) erhält die gesamte Besetzung von V5. Nur die beiden im Vergleich noch zu dunklen Stimmen bekommen gezielt mehr Anschlag: Die Glocken verwenden zusätzlich den echten höheren Bereich ihres vorhandenen MM-Programms, kurz und im Präsenzband. Der Wah-Rhythmus bekommt einen leisen höheren Anteil desselben MM-Gitarrensamples, an den bereits gemessenen Anschlägen. Bass, Antwortstimme, späte Akzente, Fläche, Schlagzeug und Echo bleiben vor dem gemeinsamen Masterfaktor gleich. Alle 450 ursprünglichen MIDI-Noten und ihre Zeitpunkte sind unverändert. Der gemeinsame Pegel ändert sich um weniger als 0,04 dB. V5 bleibt als Vergleich erhalten. MP3: `Patrick-MM-V6.mp3`; Spiel-Inputs und kumulativer Patch enthalten V6.
