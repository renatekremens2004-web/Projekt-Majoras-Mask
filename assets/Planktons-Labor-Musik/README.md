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
