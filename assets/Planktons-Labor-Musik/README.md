# Planktons Labor: Musik aus Creature from the Krusty Krab (Nintendo DS)

Direkter Sequenzexport aus der vom Nutzer gelieferten DS-ROM. Keine automatische Transkription einer Audioaufnahme. Die ebenfalls gelieferte GBA-ROM ist eine andere Fassung und wurde für diesen Export nicht verwendet.

## Dateien

- `Planktons-Labor-DS.mid`: normales Laborthema, sieben Stimmen plus Tempospur, 120 BPM, 48 Ticks pro Viertelnote. Ein vollständiger Loop läuft 32 Sekunden, 3072 Ticks. MIDI-Marker `loopStart`/`loopEnd` markieren die Grenzen.
- `Labor-Boss-DS.mid`: zusätzlich gefundenes Labor-Bossstück, acht Stimmen, 140 BPM, 6144 Ticks; etwa 54,86 Sekunden.
- `Krusty-Krab-DS.sf2`: originale DS-Samples und Instrumentzuordnungen als SoundFont für die Hörprobe und die Wiedergabe in einer DAW.
- `Originalsequenzen/*.sseq`, `BANK_MUSIC.sbnk`, `WAVE_MUSIC.swar`: ursprüngliche DS-Musikdaten. Die vollständige ROM wird nicht mitgeliefert.
- `extraction.json`: ROM-Prüfsumme, Quellname, Archivposition, Stimmen, Notenanzahlen und Looppunkte.
- Die MP3-Hörprobe in `media` verwendet diese MIDI und SoundFont; sie ist keine Emulatoraufnahme.

## Nutzung und Grenzen

Die MIDI im Sequencer öffnen und die mitgelieferte SF2 als Instrumentbank laden. Die Programmnummern entsprechen der eigenen DS-Bank. Eine Wiedergabe allein mit General-MIDI-Instrumenten verwendet andere Klänge.

Die Noten, Notenlängen, Pausen, Transpositionen, Programmwechsel, Lautstärke, Expression, Pan und Tempo sind aus den Spielbefehlen übernommen. Ein unabhängiger Leser vergleicht sämtliche Note-on-/Note-off-Ereignisse mit den Rohdaten: 1270 Ereignisse beim Laborthema (635 Noten) und 2800 beim Bossstück (1400 Noten).

DS-spezifische Modulationsbefehle und Stimmenprioritäten bleiben zeitgestempelt als MIDI-Text erhalten. Ein Standard-MIDI-Player setzt diese Texte nicht als Nitro-LFO um. Die SF2 behält Originalsamples, Instrumentnummern, Tonhöhen, Tastaturbereiche und Sample-Looppunkte; ihre Hüllkurven sind für die Hörprobe vereinfacht. Die Hörprobe ist deshalb keine klanglich identische Emulation. Die unveränderten nativen Instrumentparameter liegen zusätzlich in SBNK/SWAR vor. Die Hörprobe wurde auf einen Spitzenpegel von 0,92 angepaßt; MIDI-Dynamikwerte bleiben unverändert.

Die Aufnahme läuft einen vollständigen Loop und läßt anschließend zwei Sekunden ausklingen. Sie wurde mit libfluidsynth 3 gerendert. Ein Einbau in Majoras Mask wurde hier noch nicht vorgenommen.

## Reproduktion

Abhängigkeiten: Python 3, ndspy, mido, NumPy; libfluidsynth und FFmpeg für die optionale Hörprobe.

```sh
python3 tools/plankton-music/extract_ds.py EIGENE_ROM.nds AUSGABE
python3 tools/plankton-music/verify_notes.py AUSGABE/Planktons-Labor-DS.sseq AUSGABE/Planktons-Labor-DS.mid
python3 tools/plankton-music/render_preview.py AUSGABE/Planktons-Labor-DS.mid AUSGABE/Krusty-Krab-DS.sf2 AUSGABE/Hoerprobe.wav
```

Der Export korrigiert lokal die Befehlslänge von Nitro `E0` (16-Bit-Modulationsverzögerung), welche ndspy 4.2.0 mit einem Byte einliest. Die verwendeten IMA-ADPCM-Rundungen, Begrenzungen und Looppunktberechnung folgen dem DS-Format, dokumentiert in GBATEK und nachgeprüft an VGMTrans (`src/main/formats/NDS/NDSInstrSet.cpp`). Es werden keine Bibliotheksdateien im Projekt verändert.

## Majora’s-Mask-Fassung für Brundles Labor

`MM-Fassung/Brundle-Labor-MM.mid` ersetzt die sechs verwendeten DS-Programme durch Instrumente aus der originalen MM-Musikbank 3, welche unter anderem bei Termina-Feld und dem Haus-Thema verwendet wird. Die sieben Stimmen einschließlich der vorhandenen Echo-Stimme bleiben erhalten. Alle 1270 Notenanfangs-/Notenend-Ereignisse und ihre Zeitabstände sind unverändert; die gesetzten Noten benötigen maximal zwölf gleichzeitige Stimmen, ohne zusätzliche Ausklangstimmen zu zählen. Das ist keine Messung der nativen N64-Leistung.

Die beigefügte SF2 enthält ausschließlich aus `basis/mm-pal-rev1.z64` extrahierte MM-Samples. Originale Predictor-Books, Sample-Loops, Stimmregionen und Tunings werden übernommen. Die SF2-Hüllkurven und die Wiedergabe durch FluidSynth sind eine externe Hörprobe, keine bitgenaue MM-Soundengine-Emulation. Verwendete MM-Programme (nullbasiert): DS 13 → MM 15, DS 1 → MM 8, DS 12 → MM 1, DS 37 → MM 2, DS 35 → MM 0, DS 4 → MM 10. Das normale Stück wird für die MP3 zweimal gespielt, insgesamt 66 Sekunden einschließlich Ausklang.

Das Labor verweist in `assets/Brundle-Labor-Innenraum/Musik.json` auf diese Fassung. Native Raum-/Sequenzintegration steht noch aus.

Reproduktion:

```sh
python3 tools/plankton-music/mm_samples.py basis/mm-pal-rev1.z64 /tmp/mm-labor-samples
python3 tools/plankton-music/arrange_mm.py /tmp/mm-labor-samples assets/Planktons-Labor-Musik/Planktons-Labor-DS.mid /tmp/mm-labor-musik
python3 tools/plankton-music/render_preview.py /tmp/mm-labor-musik/Brundle-Labor-MM.mid /tmp/mm-labor-musik/Majoras-Mask-Musikbank-3.sf2 /tmp/mm-labor-musik/Hoerprobe.wav
```

## Kräftigere Instrumentbesetzung

Die anschließend angelegten Fassungen A/B unter `MM-Fassung/Kraftvoll` ersetzen die Instrumente sämtlicher sieben Stimmen und passen deren Balance an. B ist nach der Auswahl des Nutzers die aktuelle Labor-Arbeitsfassung; A bleibt als Vergleichsfassung erhalten. Die erste MM-Fassung bleibt erhalten. Die dortige README beschreibt Programme, Lautstärken, unveränderte Noten und die aufeinander abgestimmten MP3-Pegel.

Die vom Nutzer bevorzugte Fassung ist inzwischen **B**. Sie ist als Labor-Arbeitsfassung eingetragen. Die separate, behutsam überarbeitete **B2** ändert nur zwei MM-Programme und deren Tracklautstärken; Noten, Notenlängen, Baß und Melodie bleiben erhalten. Siehe `assets/Planktons-Labor-Musik/MM-Fassung/B2/README.md`. B wird durch diese Hörprobe nicht ersetzt.
