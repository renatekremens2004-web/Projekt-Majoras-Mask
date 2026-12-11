# Vier SpongeBob-Stücke mit originalen MM-Klängen

Direktdownloads (MP3, 320 kbit/s):

- [BMovie Level Theme](BMovie-Level-MM.mp3) – ca. 1:29, zwei Loops.
- [Level Completed](Level-Completed-MM.mp3) – ca. 0:04, einmal mit Ausklang.
- [BMovie Chase Theme](BMovie-Chase-MM.mp3) – ca. 0:48, zwei Loops.
- [Invincible](Invincible-MM.mp3) – ca. 0:32, zwei Loops.

[Alle vier MP3s und Quellen als ZIP](SpongeBob-MM-Vier-Themen.zip)

Die Noten stammen direkt aus den vier angefragten SSEQ-Sequenzen der
bereitgestellten DS-ROM. Verarbeitet werden sämtliche 1.731 / 114 / 856 / 720
ursprünglichen Noteneinsätze, mit Originaltempo, Tonklassen und Timing.
Bass-/Registerdopplungen und verlängerte Bindungen sind dokumentiert. Es
wurden keine neuen Melodien, Akkordfolgen oder Schlagzeugrhythmen komponiert.

Alle hörbaren Instrumente und Trommeln stammen aus MM (Fonts 3, 8, 19, 32).
Keine DS-Samples. Die drei ursprünglichen DS-Drumprogramme wurden anhand
ihrer tatsächlichen Samples zugeordnet: Programm 5 enthält drei Toms,
Programm 10 Kick/Snare, Programm 19 Hi-Hat. Melodische Stimmen werden
unabhängig gerendert, damit keine andere Stimme ihre Noten abschneidet.

Das Level-Thema verbindet MM-Strings/Synth mit Cembalo, Marimba und Horn.
Die Keyboardfigur übernimmt im Mittelteil die melodische Führung; die
vorhandene schnelle Riffstimme bekommt dort und im ersten Teil eine tiefe
MM-Bassdopplung, bis die ursprüngliche tiefe Bassstimme einsetzt. Die Chase-
Version betont ihren vorhandenen bewegten Bass mit MM-Tuba, Bassgitarre und
Sub; darüber stehen String-Führung und die rhythmische Cembalo/Orgel-Farbe.
Invincible ist heller mit Glockenspiel, Marimba und kurzen Brass-Antworten.
Level Completed verwendet eine kompakte Trompeten-Fanfare mit String-Antwort,
Glockenspiel sowie den original seitlich angelegten Harfen-/Marimbafiguren.

Geprüft: alle ursprünglichen Noteneinsätze abgedeckt, keine ausgeschöpfte
Synth-Polyphonie, keine Übersteuerung und vollständige MP3-Decodierung.
Die Loop-Hörproben spielen jeweils zwei komplette Durchläufe und blenden
nur die letzten 180 ms aus. Ihre einzelnen WAV-Loops bleiben unverändert
wiederholbar. Beim Jingle endet die Musik bei ca. 3,2 s; der vorhandene
anschließende Sequenz-Leerlauf wird in der Hörprobe durch einen einsekündigen
natürlichen Ausklang ersetzt. Das originale MIDI bleibt vollständig erhalten.

Dies sind externe Stereo-Hörproben mit der extrahierten MM-Samplebank.
Die vier Stücke sind noch keinem Spielort zugewiesen. Der aktuelle Spielstand
mit dem akzeptierten Spider Dance V12 bleibt erhalten. Die Hüllkurven dienen
der Hörprobe; DS-LFO-Befehle sind als MIDI-Text erhalten und werden hier nicht
als exakte Nitro-Modulation nachgebildet. Details in `arrangements.json`.

Reproduktion: `tools/plankton-music/extract_four_themes.py` und
`tools/plankton-music/spongebob_four_mm.py`. Das ZIP enthält Original-MIDIs,
SSEQ-Quellen, MM-Samplebank, Instrumentzuordnung, Berichte und die Skripte.
Keine vollständige ROM im Download.
