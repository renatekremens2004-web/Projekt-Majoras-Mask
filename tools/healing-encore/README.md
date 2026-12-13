# Klavierzugabe des Maskenverkäufers

Die originale Lehrszene läuft bis zum ersten Nachspielmoment. Link ist kurz im
Bild, dann geht die Kamera zum Verkäufer zurück. Er spielt eine endliche,
64,286 Sekunden lange Klavierzugabe; Link kann währenddessen keine Okarinanoten
eingeben. Danach sieht Link den schweren Anfang ausgegraut und scheitert mit dem originalen
roten Kreuz. Nach Tajas Kommentar und der Antwort des Händlers muss der Spieler
die einfache Originalfassung selbst nachspielen. Erst deren native Prüfung vergibt
das Lied; Rückverwandlung, Deku-Maske und weitere Gespräche bleiben nativ.

Die Zugabe benutzt ausschließlich das vorhandene MM-Klavier (Font 19,
Instrument 6). Alle 1.368 Notenereignisse der Sequenz stehen zugleich in der
Anzeigequelle. Tonhöhen, Akkorde und Einsatzzeiten werden nicht aus einer
erfundenen Tastenfolge abgeleitet. Einzelheiten zur ursprünglichen Okarina- und
Vogelscheuchenanzeige stehen in [NATIVE-MUSIC.md](NATIVE-MUSIC.md).

## Bau

Der Ausgangsstand ist der kumulative Zielstand von `099c230` mit SHA256
`5ea716b92bbeae358c393338656f5b94bf9b0fd9f18bcbd5e5ffc3221374ead0`.
Zunächst wird die Sitzpose der Kutschenreiter korrigiert, dann die Verkäufer-
Erweiterung eingebaut. Die Produktions-Spawnpunkte werden nicht geändert.

```sh
python tools/visitor-riders/build.py vorher.z64 build/reiter
python tools/healing-encore/music.py vorher.z64 build/musik
python tools/healing-encore/extract_ui.py vorher.z64 build/ui
python tools/healing-encore/retry_dialogue.py build/reiter/final.z64 build/dialogue.z64
python tools/healing-encore/build.py build/dialogue.z64 build/musik build/ui/icons.bin build/zugabe
python tools/healing-encore/verify.py vorher.z64 build/zugabe
python tools/healing-encore/verify_notation.py build/musik
```

Alternativ enthalten `media/Song-of-Healing-Zugabe/Quellen` die bereits
erzeugte Sequenz, Notenereignisse und UI-Daten. Erforderlich sind die vorhandenen
Projektwerkzeuge, Python mit NumPy/Pillow/mido, seq64 und der MIPS-Compiler aus
Zig. Lokale Compilerpfade stehen im Buildskript.

## Laufzeit und Prüfung

Die Erweiterung hängt am vorhandenen `EnOsn`-Overlay. Sie pausiert den nativen
Cutscene-Zeitablauf und bewegt die aktive Kamera, ohne eine Ersatzszene zu
laden. Die Notenanzeige folgt dem tatsächlichen Delay-Zähler des nativen
Sequenzspielers. Nach dem Sequenzende bleibt ein kurzer Ausklang.

Nur während der Zugabe verweist Sequenz 0x63 auf die eingebettete endliche
Sequenz. Der ursprüngliche Tabelleneintrag und der betroffene temporäre
Sequenzcache werden vor dem normalen Fortgang wiederhergestellt. Originale
Soundfonts, Samples, Musikbanken und Szenendaten bleiben unverändert. Zwei neue
Dialoge kommen hinzu; sämtliche bisherigen Meldungen bleiben erhalten.
Es gibt keine neue DMA-Zeile. Die Anzeige besitzt zwei feste Grafikpuffer von
je 16 KiB; sie allokiert nicht pro Bild.

`native_probe.c` führt die echte Lehrszene mit einem isolierten Startstand im
nativen Emulator aus. Seine Startvorgaben sind ausschließlich Testdaten. Die
Aufnahme enthält die vollständige Zugabe ohne beschleunigte Musik oder
übersprungene Takte. Zusätzlich werden Speicherfehler, Ablauf, Rückkehr zur
Steuerung, ursprünglicher Sequenzeintrag und Cachezustand geprüft. Der BPS wird
erneut auf die saubere PAL-Rev1-ROM angewendet und muss exakt dem Ziel entsprechen.

Die ergänzende Sitzpose-Aufnahme zeigt die normale Kutschenkamera. Die separate
Seitenkamera im Reiter-Testtreiber dient ausschließlich der Inspektion und wird
nicht in die Produktions-ROM eingebaut.
