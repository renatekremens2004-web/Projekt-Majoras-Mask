# Brundles Labor: kräftigere MM-Instrumentierung A/B

Beide Varianten verwenden ausschließlich dieselben originalen MM-Klangdaten aus der PAL-ROM wie die vorherige Fassung. Alle sieben Stimmen erhalten andere Instrumente. Gegenüber der ersten MM-Fassung bleiben alle 635 Noten, Notenlängen, Anschlagsstärken, Pausen, Transpositionen und die vorhandene Echofigur erhalten. Geändert werden Programmnummern und die Lautstärke der einzelnen Stimmen.

## Besetzungen

| Stimme | Vorher (MM-Programm) | A: heller und direkter | B: dunkler, härtere Akzente |
|---|---:|---:|---:|
| Hauptmelodie | 15 | 3 | 7 |
| Akkorde | 8 | 6 | 5 |
| Baßlinie | 1 | 13 | 14 |
| Hohe Gegenstimme | 2 | 7 | 4 |
| Akzente | 0 | 1 | 8 |
| Begleitfigur | 10 | 0 | 6 |
| Vorhandene Echostimme | 15 | 3 | 7 |

Die Nummern sind nullbasierte Programme der nativen MM-Musikbank 3, keine General-MIDI-Instrumentnamen. In A wird besonders die vorher zurückgenommene Akkordstimme hervorgeholt (Tracklautstärke 55 → 95), zusammen mit einer helleren Melodiebesetzung und einem anderen Baßklang. B setzt auf eine andere Haupt-/Akkordfarbe, einen lang gehaltenen Baßklang und Anschlagsakzente mit MM-Programm 8. Alle Einstellungen stehen in `Kraftvoll-Instrumentzuordnung.json`.

## Hörproben und Prüfung

Beide MP3s enthalten zwei vollständige Loops mit zwei Sekunden Ausklang (66 Sekunden). Die Abhörlautstärke ist aufeinander abgestimmt: gemessen nach MP3-Kodierung A −17,66 LUFS und B −17,67 LUFS. Der Vergleich beruht damit auf der Besetzung und Stimmenbalance. Die Endkodierung verwendet lediglich lineare Pegelanpassung, keine Klangregelung oder Kompression. True Peak bleibt unter −0,5 dBTP; beide MP3s wurden vollständig dekodiert. `Abhoerlautstaerke.json` enthält die Messungen.

Die MIDI-Dateien ohne `Zwei-Loops` enthalten einen 32-Sekunden-Loop bei 120 BPM. `loopStart`/`loopEnd` bleiben erhalten. Die `Zwei-Loops`-Dateien dienen der Vorschau. Die SoundFont ist unverändert `../Majoras-Mask-Musikbank-3.sf2`; im Downloadpaket liegt eine Kopie davon.

`revoice_strong.py` vergleicht sämtliche Note-on-/Note-off-Ereignisse einschließlich Kanal, Zeitpunkt, Tonhöhe und Velocity vor/nach der Umrüstung. Für A und B bestehen jeweils 635 Note-on- und 635 Note-off-Ereignisse. Es werden keine Stimmen oder Oktaven verdoppelt, keine neuen Schlagzeugnoten und keine zusätzlichen Samples ergänzt.

Nach der Auswahl des Nutzers ist B als aktuelle Arbeitsfassung in `assets/Brundle-Labor-Innenraum/Musik.json` hinterlegt, A als Alternative. Die separate B2-Hörprobe unter `../B2` ersetzt B nicht. Die vorige Fassung bleibt erhalten. Diese Hörproben sind weiterhin externe FluidSynth-Aufnahmen mit den Originalsamples; der native Raum-/Sequenzport und die exakten MM-Hüllkurven stehen noch aus.

## Reproduktion

```sh
python3 tools/plankton-music/revoice_strong.py assets/Planktons-Labor-Musik/Planktons-Labor-DS.mid /tmp/labor-kraftvoll
python3 tools/plankton-music/render_preview.py /tmp/labor-kraftvoll/Brundle-Labor-MM-Kraftvoll-A-Zwei-Loops.mid assets/Planktons-Labor-Musik/MM-Fassung/Majoras-Mask-Musikbank-3.sf2 /tmp/labor-kraftvoll/Brundle-Labor-MM-Kraftvoll-A.wav
python3 tools/plankton-music/render_preview.py /tmp/labor-kraftvoll/Brundle-Labor-MM-Kraftvoll-B-Zwei-Loops.mid assets/Planktons-Labor-Musik/MM-Fassung/Majoras-Mask-Musikbank-3.sf2 /tmp/labor-kraftvoll/Brundle-Labor-MM-Kraftvoll-B.wav
python3 tools/plankton-music/match_audition_levels.py /tmp/labor-kraftvoll
```
