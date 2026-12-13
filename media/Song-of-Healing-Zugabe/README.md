# Die Klavierzugabe

Nach seiner normalen kurzen Vorführung wartet der Maskenverkäufer nur einen
Moment auf Link, holt sich die Kamera zurück und spielt eine gut einminütige
Klavierzugabe. Die originalen blauen A- und gelben C-Grafiken erscheinen auf
zwei roten Notensystemen. Akkorde, schnelle Läufe, Tonhöhen, Vorzeichen und
aktive Notenlängen kommen aus denselben Ereignissen wie die native Musik.
Der überladene Charakter der Anzeige ist beabsichtigt.

- [Klavierausschnitt als MP4, 720p, 1:38](Maskenverkaeufer-Klavier-720p.mp4): von vor der Originalvorführung bis nach der Rückverwandlung. Nur Anfang und Ende sind gekürzt, im Ablauf gibt es keinen Schnitt. Die Zugabe beginnt ungefähr bei 0:17.
- [Vollständige Spielaufnahme als MP4, 720p, 5:08](Maskenverkaeufer-Komplett-720p.mp4): einschließlich sämtlicher originaler Erklärszenen bis zur zurückgegebenen Steuerung. Die Zugabe beginnt ungefähr bei 0:27.
- [Native Klavieraufnahme als MP3](Song-of-Healing-Klavier-Nativ.mp3).
- [Korrigierte Sitzpose der Visitors als MP4, 720p](Visitors-Sitzpose-720p.mp4): normale Spielkamera der Kutschenverfolgung.
- [Aktueller kumulativer BPS-Patch](../Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps).

Der Patch benötigt die unveränderte europäische Majora’s-Mask-ROM, Revision 1.
SHA256 der Ausgangs-ROM:
`f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`.
Die ROM selbst wird nicht mitgeliefert. Der bisherige kumulative Stand bleibt
erhalten.

## Geprüft

Die echte native Audio-Engine hat alle **1.368 Anschläge** interpretiert und
jedem eine aktive Synthesestimme zugewiesen. Kanal, Tonhöhe, Dauer und Anfangstick
stimmen ohne Toleranz mit den Anzeigeereignissen überein, auch bei gleichzeitig
gespielten Akkorden. Es fehlen keine Ereignisse und es kommen keine hinzu.
Das bedeutet nicht, dass man jede Stimme im Stereomix einzeln heraushören muss.

Die originale Lehrszene wurde mit null C-Tasteneingaben durchlaufen. Danach
erfolgten Liedvergabe, Rückverwandlung, Deku-Masken-Erhalt und sämtliche
originalen Erklärszenen. Abschließend war Link nach 60 stabilen Bildern ohne
Cutscene/Textbox wieder frei beweglich und lief 21,245 Einheiten. Ein gesonderter
Test mit A/B/C-Dauerfeuer konnte die Zugabe weder vorzeitig beenden noch die
Liedvergabe vorziehen.

Es gab keine beobachteten Allokationsfehler; mindestens **1.150.080 Byte**
Arena-Speicher blieben frei. Die Notenanzeige benötigte nativ höchstens
957 ihrer 2.048 reservierten Grafikbefehle pro Puffer. Der originale
Sequenzeintrag wurde anschließend wiederhergestellt und die temporäre Sequenz
aus dem Cache entfernt. 1.583 bisherige DMA-Dateien blieben bytegleich.
Die BPS-Anwendung auf die saubere ROM erzeugt exakt das gebaute Ziel.
Dies sind gezielte native Prüfungen, kein vollständiger Drei-Tage-Spieldurchlauf.

Die Videos enthalten Bild und Ton des nativen Emulators. Beim Zusammenfügen
wurden ein gemessener globaler Audio-Aufnahmeversatz und eine geringe lineare
Aufnahmedrift ausgeglichen. Die Tonhöhe bleibt erhalten. Die Notenuhr im Spiel
folgt unverändert dem tatsächlichen Sequenzspieler; die Musikdaten und der
Cutscene-Ablauf wurden für die Aufnahme nicht beschleunigt oder übersprungen.

Quellen liegen unter `Quellen/`, die zugehörigen Berichte unter `Pruefung/`.
Werkzeuge und Erläuterungen zum MM-/OoT-Freispielsystem stehen unter
[`tools/healing-encore`](../../tools/healing-encore/).

![Originale Notensymbole während der nativen Zugabe](Klavier-Notenanzeige.png)
