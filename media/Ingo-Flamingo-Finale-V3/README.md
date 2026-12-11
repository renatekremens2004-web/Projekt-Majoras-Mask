# Ingo-Finale V3

Hypnotic Highway ist neu besetzt: Die schnelle Hauptfigur spielt eine direkt ansprechende MM-Rock-Orgel statt des langsamen Streicherklangs. Klare Keyboard-Akzente, ein bewegter tiefer Gitarrenpart, eigenständige Antwortstimmen und der Synth-/Streicherklang ergänzen sie. Der Hauptbaß bleibt diesmal in seiner hörbaren Originallage, darunter liegt der zusätzliche MM-Subbaß. Alle 764 ursprünglichen Notenanfänge und die sieben Stimmen bleiben erhalten. Keine neu komponierten Melodien, keine DS-Samples. Die MP3 enthält zwei Loops; das Spiel verwendet denselben MM-Sample-Mix als 32-kHz-VADPCM-Stream. arrangement.json beschreibt dessen Offline-Rendering, native-proof.json die tatsächliche Spielaufnahme.

Ingo hat jetzt fünf Animationsbänke auf dem gelieferten 18-Knochen-Rig: Gehen, Reden, zunehmend aufladen, Schuß mit Rückstoß und Erholung. Die einmaligen Bewegungen springen am Ende nicht auf ihren ersten Frame zurück. Beim Treffer gibt es drei Spielupdates Trefferstopp; Majoras Skelett bewegt sich anschließend weiter und der Körper wird zurückgedrückt. Der Strahl baut sich schneller auf, pulsiert und fällt wieder zusammen. Native MM-Blitze, Partikelfunken und ein kurzer Lichtimpuls verstärken den Einschlag. Das Kamerabeben beginnt kräftig und klingt während des Strahls ab.

Die Ladung verwendet den originalen Followers-Beam-Vorlauf und den Schild-Ladeton, der Schuß den zugehörigen Beam-Sound. Elektrischer Einschlag und Lichtpfeil-Treffer markieren den Kontakt. Die Musik wird beim Aufladen kurz abgesenkt. Ladung und Strahl werden ausdrücklich beendet; nach dem Effekt bleibt kein Beam-Geräusch hängen.

Die V2-Holztür bleibt bündig in der Arenawand. Rede und Seitenumbrüche an Satzgrenzen bleiben erhalten. Ingos echte Notizbuchregistrierung und Schreibton passieren beim Strahlbeginn. Danach übernimmt wieder die reguläre Endsequenz.

## Downloads und Test

- `Ingo-Finale-V3-720p.mp4`: ungeschnittene 960×720-Aufnahme einschließlich echtem Emulator-Ton, ohne nachträglich unterlegte Musik. Beginn an der Unterbrechung der letzten Bossphase, Ende beim Übergang in die reguläre Endszene. Dafür wurde ein vorbereiteter Boss-Teststand verwendet; es ist kein neuer vollständiger Durchlauf aller drei Kampfphasen.
- `Hypnotic-Highway-MM-V3.mp3`: neue Besetzung als separate Hörprobe, zwei Loops.
- `Ingo-Finale-V3-PAL11.bps`: kumulativer Patch für die saubere europäische Rev.1-ROM. Nicht auf V1/V2 oder eine bereits gepatchte ROM anwenden.

Native Testaufnahme: reguläre Endszene 0x2D erreicht, Ingo eingetragen, 808.464 Byte minimale freie Arena, keine fehlgeschlagenen Arena-Allokationen und keine Objektpufferüberschreitungen. Die Aufnahme enthält 84,68 Sekunden echten Spielton. Die wenigen gesättigten Samples stammen aus dem nativen Gesamtmix; die Musik-Hörprobe selbst ist nicht übersteuert. Kein Test auf echter N64-Hardware.

Notizbuch: nativer Eintrag, Schreibton, gespeicherte Personenflagge, doppelte Benachrichtigung verhindert, letzte Zeile begrenzt, Rückscrollen und Zyklus-Persistenz geprüft. Der BPS wurde erneut angewendet und ergibt bytegenau das Ziel. Alle logischen DMA-Dateien außer den acht in preservation.json genannten Dateien sind gegenüber dem bestätigten Gerüchte-Build unverändert. B, B2 und die bisherigen Quests und Musikfassungen bleiben erhalten. Die Teststand-Raumänderung ist nicht im veröffentlichten Patch enthalten.

Zur Wiederholung der Aufnahme: `tools/ingo-finale/make_fixture.py RELEASE_ROM FIXTURE_ROM`; `video-probe` erwartet `FIXTURE_ROM 0 2 11000 STATE_OFFSET WRAPPER_OFFSET`. Die beiden letzten Werte stehen in build.json. Der veröffentlichte Patch enthält nur den Release-Build.
