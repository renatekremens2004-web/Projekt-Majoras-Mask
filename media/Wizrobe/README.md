# Wizrobes fünf Auftritte

Alle fünf ursprünglichen Begegnungen haben die vorgegebenen Ansagen, passende schnelle Bewegungen und native Wizrobe-Laute. Nach dem Dialog läuft die normale Kampfeinleitung weiter. Seine Größe, das Modell und die Knochen bleiben original; die gelieferten Tänze sind darauf übertragen. Die Kamera zeigt während der Ansage mehr vom Körper.

[720p-MP4 direkt herunterladen](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Wizrobe/Wizrobe-Fuenf-Auftritte-720p.mp4) · [Dialoge mit Text-IDs](Dialoge.json) · [Quellen und Werkzeuge](../../tools/wizrobe/)

| Reihenfolge | Ort | Text-ID | Tanz |
| --- | --- | --- | --- |
| 1 | Pic Hibernia, erster Kampf | 0x2F9F | Hype |
| 2 | Pic Hibernia, zweiter Kampf | 0x2FA0 | Floss |
| 3 | Burg Ikana | 0x2FA1 | Riverdance |
| 4 | Felsenturmtempel | 0x2FA2 | Wizrobes Originaltanz, beschleunigt |
| 5 | Verborgener Schrein | 0x2FA3 | wechselnde gelieferte Tänze |

Die MP4 enthält fünf frisch aufgenommene native Sequenzen ohne Titeltafeln. Alle Dialogseiten und die anschließende Rückkehr zum Kampf sind enthalten. Die privaten Teststarts laden die echten Arenen; danach werden nur normale Controller-Eingaben benutzt. Die Kamera ist die in den Patch integrierte Cutscene-Kamera, keine Debugkamera. Bild: 960×720, H.264 Baseline/yuv420p; Ton: originaler Spielton, AAC. Die ursprüngliche N64-Bildrate wird durch eine 30-fps-Datei abgebildet. Abschnittszeiten stehen unter `Pruefung/Aufnahme-Abschnitte.json`.

Alle fünf Einleitungen beginnen und enden im nativen Test; anschließend erreicht der Gegner wieder den normalen Kampfzustand. Die Gelenktabellen ändern sich sichtbar. Der kleinste gemessene freie Arena-Bereich beträgt 757.824 Byte, ohne Allokationsfehler. Dies sind gezielte Einleitungs-/Übergangsproben, keine fünf vollständig durchgespielten Bosskämpfe.

1.582 bestehende DMA-Dateien sind bytegleich zum Basisstand. Insbesondere bleiben alle vorhandenen Räume, Modelle, Musikstücke und NPC-Overlays erhalten. Am ursprünglichen Wizrobe-Overlay bleiben der Kampfcode und seine 121 Relokationseinträge erhalten. Der Zusatz braucht 28.704 Byte im Overlay und 320 Byte pro Instanz. Der BPS wurde erneut auf die saubere europäische Rev-1-ROM angewendet und ergibt exakt den gebauten Zielstand.

## Technische Musikprüfung

Der Felsenturm-Wizrobe ist die originale Variante `EN_WIZ_TYPE_FIRE_NO_BGM` (Typ 2). Sie fordert bewusst keine Miniboss-Sequenz an. Der Raum setzt Sequenz 7 (Felsenturm, umgedreht); in Gegnernähe läuft die normale Gegnersequenz 26 auf dem zweiten BGM-Player. Die private Testeingangs-Konfiguration wurde von `0x4102` auf `0x0102` korrigiert und die Musiksteuerung ohne neue Veröffentlichung einer Aufnahme geprüft. Der Produktionspatch, seine Musikdaten und Wizrobes Laufzeitcode sind unverändert. Die ältere MP4 enthält weiterhin den ursprünglichen Teststart.
