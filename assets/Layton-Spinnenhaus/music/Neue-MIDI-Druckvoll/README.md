# Spider Dance: neue MIDI, druckvolle MM-Fassung

Neue Grundlage ist die vom Nutzer nachgereichte `Spider_Dance_–_Toby_Fox_Spider_Dance.mid`.
Die frühere Orchesterfassung, deren MIDI, Hörprobe und Patch bleiben erhalten.

Alle 3.491 ursprünglichen Noten bleiben enthalten. Melodie und Basslinie erhalten
keine neuen Tonhöhen, Notenlängen oder Einsätze. Die vorhandene Schlagzeugspur läuft
in der Quelle nur im mittleren Abschnitt. Ihr eigenes Acht-Takt-Muster wird nach
einem achtaktigen Intro und im Schlussteil weitergeführt (792 zusätzliche
Percussion-Einsätze, kein neu komponiertes Melodie- oder Drum-Muster).

Die vorherige Hörprobe setzte Percussion teilweise auf verschieden gestimmte
Pauken desselben Samples. Diese Fassung verwendet die tatsächliche Kick, Snare und
Hi-Hats aus MM-Musikbank 32. Dazu kommen die originalen Synth-Wavetables der
MM-Audioengine: Sägezahn, Dreieck, Sinus, Rechteck und Viertelpuls. Der Bass bekommt
mehr Grundton und hörbare Obertöne; die Hauptmelodie bleibt vorn, mit wenig Hall.

Native Tempoeinstellung: 230 BPM. Höchstens 13 gleichzeitig gesetzte Noten, ohne
zusätzliche Ausklangstimmen mitzuzählen. Die MIDI besitzt 16 getrennte Kanäle,
damit ihre ursprünglich mehrfach belegten Kanäle keine Instrumentwechsel anderer
Stimmen mehr überschreiben. CC2-Artikulation wird als Expression übernommen.

Die MP3 ist eine vollständige Aufnahme der nativen MM-Audioengine, 44,1 kHz Stereo,
320 kbit/s, ca. 1:45. Der MP3-Pegel wurde statisch angepasst; 160 ms Ausblendung am
Ende. Native Aufnahme und decodierte MP3 enthalten keine übersteuerten Samples.
Andere Spielgeräusche wurden ausschließlich in der temporären Aufnahme-ROM
stummgeschaltet. Der separate Spielpatch behält sämtliche Spielgeräusche bei.

`Spider-Dance-MM-Druckvoll.mus` enthält die tatsächlichen nativen Programme
128–135. Diese Wavetable-Programme liegen außerhalb der MIDI-Programmnummern;
die MIDI dient als bearbeitbare Noten-/Controllerquelle, die MML als native
Instrumentdefinition. Zur erneuten Konvertierung SEQ64 mit Zelda-ABI verwenden.
`arrangement.json` und `render.json` enthalten Zuordnung und Prüfwerte.

Der neue kumulative PAL11-Patch tauscht nur Sequenz 0x68 und ihre Musikbank aus.
Labormusik, B/B2, sämtliche Quests, Modelle und der Guide bleiben erhalten.
