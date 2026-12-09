# Brundles Labor: behutsame B2 auf Basis der bevorzugten Fassung B

B ist die vom Nutzer bevorzugte Ausgangsfassung und bleibt bytegleich erhalten. Das Labor verweist in `Musik.json` jetzt auf B als aktuelle Besetzung. B2 liegt daneben als separate Hörprobe und ersetzt B nicht.

## Die beiden gezielten Änderungen

- Hohe Gegenstimme: MM-Musikbank 3, Programm 4 → 2; Tracklautstärke 76 → 85.
- Begleitfigur: MM-Musikbank 3, Programm 6 → 3; Tracklautstärke 100 → 110.

Alle Programmnummern sind nullbasiert. Die neuen Klangfarben sollen diese beiden Figuren schärfer und präsenter machen und dadurch mehr Labor-Charakter geben. Hauptmelodie, dunkler Baß, Akkorde, Auftaktakkord und vorhandene Echostimme behalten die Besetzung und Einstellungen von B. Der zunächst erwogene stärkere Umbau des Auftakts und zusätzliche Tonrutscher wurden nach dem Hinweis des Nutzers zurückgestellt.

`refine_b2.py` prüft alle 635 Note-on- und 635 Note-off-Ereignisse einschließlich Tonhöhe, Velocity, Kanal und absolutem Zeitpunkt gegen B. Außerdem vergleicht es jedes übrige MIDI-Ereignis, mit Ausnahme der ausdrücklich geänderten Programmnummern und Lautstärken. Auch Tonrutscher, neue Modulationen, verkürzte Noten, zusätzliche Noten oder Samples sind in dieser B2 nicht enthalten. 120 BPM und der 32-Sekunden-Loop bleiben bestehen.

## Hörprobe

Die MP3 spielt zwei vollständige Loops mit zwei Sekunden Ausklang (66 Sekunden). Die Lautheit nach Kodierung ist für B und B2 gleich gemessen: −17,67 LUFS. B2 hat −3,32 dBTP True Peak. Dafür wird ausschließlich lineare Pegelanpassung verwendet; es gibt keine zusätzliche Verzerrung, Kompression oder Klangregelung. Die vollständige MP3 wurde mit FFmpeg dekodiert.

`B2-Aenderungen-und-Pruefung.json` dokumentiert jede Änderung und den MIDI-Vergleich; `Brundle-Labor-MM-B2.levels.json` dokumentiert den Pegelabgleich. `B-Referenz-unveraendert.json` bestätigt die unveränderten B-MIDI-, B-MP3- und MM-Soundfont-Dateien gegenüber dem vorherigen Repository-Stand.

Die SoundFont ist unverändert dieselbe aus der ursprünglichen MM-PAL-ROM extrahierte Musikbank 3. Die Hörprobe ist weiterhin extern mit FluidSynth gerendert. Der native Raum-/Sequenzport steht aus.

## Dateien und Reproduktion

`Brundle-Labor-MM-B2.mid` enthält einen Loop; `Brundle-Labor-MM-B2-Zwei-Loops.mid` dient nur der Hörprobe. Das Downloadpaket enthält zusätzlich die unveränderte B-Referenz und die gemeinsame SF2.

```sh
python3 tools/plankton-music/refine_b2.py assets/Planktons-Labor-Musik/MM-Fassung/Kraftvoll/Brundle-Labor-MM-Kraftvoll-B.mid /tmp/labor-b2
python3 tools/plankton-music/render_preview.py /tmp/labor-b2/Brundle-Labor-MM-B2-Zwei-Loops.mid assets/Planktons-Labor-Musik/MM-Fassung/Majoras-Mask-Musikbank-3.sf2 /tmp/labor-b2/Brundle-Labor-MM-B2.wav
python3 tools/plankton-music/encode_b2.py /tmp/labor-b2/Brundle-Labor-MM-B2.wav media/Brundle-Labor-MM-Kraftvoll-B.mp3 /tmp/labor-b2/Brundle-Labor-MM-B2.mp3
```
