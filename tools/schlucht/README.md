# Unter Null für PAL 1.1

[Spielaufnahme, Testzugang und Modellnachweis](../../media/Unter-Null/README.md)

## Eingaben und Werkzeuge

Als Ausgangspunkt dient der kumulative Zielstand aus Commit `79a8eef`. Die ROM und die privaten Quelldateien liegen außerhalb des Checkouts. Die Werkzeuge brauchen Python 3 mit NumPy, SciPy und Mido, Blender 4.3, FFmpeg, die MIPS-Unterstützung von Zig, SEQ64 und sampleconv. Die Pfade für die Audio-Werkzeuge stehen in `place.py` und `../ultimate-spider/stream.py`. Für Zig kann die Umgebungsvariable `ZIG` gesetzt werden.

- `../pal.z64` ist die unveränderte europäische Revision 1.
- `../chasm/final.z64` ist das Ergebnis des alten Gesamtpatches auf dieser PAL-ROM. Der Installer prüft beide SHA-256-Werte.
- `../eye.glb`, `../hand/source/Master Hand.fbx` und `../place.mid` sind die lokal bereitgestellten Originaldateien.

## Bauen und prüfen

Aus dem Repository-Stamm mit den im Projekt verwendeten Abhängigkeiten ausführen.

```bash
U=tools/schlucht
mkdir -p ../chasm
git show 79a8eef:media/Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps > ../chasm/patch.bps
PYTHONPATH="$U" python3 -c 'from install import Path,romio; Path("../chasm/final.z64").write_bytes(romio.apply_bps(Path("../pal.z64").read_bytes(),Path("../chasm/patch.bps").read_bytes()))'
blender -b -t 2 -P "$U/glove.py" -- "$PWD/../hand/source/Master Hand.fbx" "$PWD/../hand.json"
python3 tools/plankton-music/mm_samples.py ../pal.z64 ../samples4 --fonts 3,8,10,11,19,21,29,32
python3 "$U/place.py" ../place.mid ../samples4 ../place.wav
ffmpeg -v error -y -i ../place.wav -b:a 256k ../The-Place-MM.mp3
python3 "$U/encounter.py" ../chasm/final.z64 ../pal.z64 ../eye.glb ../hand.json ../place.wav ../chorus
python3 "$U/encounter.py" ../chasm/final.z64 ../pal.z64 ../eye.glb ../hand.json ../place.wav ../chorus-test --preview
for d in ../chorus ../chorus-test
do
  python3 tools/layton/patch.py ../pal.z64 ../chasm/patch.bps ../chasm/final.z64 "$d/final.z64" "$d/patch.bps"
done
python3 "$U/check_encounter.py" ../pal.z64 ../chasm/final.z64 ../chorus ../chorus-test
```

Der ursprüngliche Raum aus `install.py` liegt in Szenenplatz `0x06`. Beide Varianten benutzen dieselbe Geometrie, denselben Actor `0x58` und dieselbe Musik. Die Testfassung leitet zusätzlich Eingang `0x5460` um. Im regulären Patch bleibt Eingang `0x1A00` für einen späteren Zugang reserviert.

`figures.py` berechnet die Gelenkmatrizen der sieben PAL-Modelle und zweier Projektmodelle vorab. Die Figuren bleiben reglos und haben keine eigene KI oder Kollision. Der Actor aktualisiert die Augen, Taya und den Flug der Hand. Beide alten Ausgangsflächen sind deaktiviert. Die Begegnung beginnt vor den vier Formen, beim Umkehren oder nach 720 Spielupdates. Der deutsche Text `0x2FA4` wartet auf die Bestätigung. In den anderen Sprachfassungen entfällt der Text.

`place.py` verwendet die Instrumente 21/12 und 8/13 aus der PAL-ROM. Zwei zusätzliche VADPCM-Instrumente belegen freie Plätze in Font 26. Der Actor belegt Sequenz 99 nur während der Szene und stellt die Einträge beim Schlag oder beim Entladen wieder her. Beim Treffer erreicht die Gesundheit null. Die Rückkehr an Eingang `0xD810` stellt beim Entladen den vorherigen Wert wieder her. Die Blutflächen gehören zum Raum und verändern keine gespeicherten Daten.

## Aufnahme

`MUPEN` zeigt auf das lokale Build-Verzeichnis von Mupen64Plus Next mit libretro-common und der gebauten Bibliothek. Der Testspielstand verwendet Deutsch, den ersten Tag und Link als Menschen mit Schwert. Der Recorder protokolliert Kamera, Eingaben, Gesundheit, Szenenwechsel und die Spielupdates der Begegnung. Er zeichnet auch die Schwarzblende und die Rückkehr auf.

```bash
gcc -O2 -rdynamic -I"$MUPEN/libretro-common/include" -Itools/native-preview \
  tools/schlucht/capture.c "$MUPEN/mupen64plus_next_libretro.so" \
  -l:libEGL.so.1 -l:libGL.so.1 -lm -ldl -o ../enc-record
ROOT=$PWD
mkdir -p ../full-run
(
  cd ../full-run
  EXPECT_EXIT=0x6f ../enc-record ../chorus/final.z64 0x1a00 6 2670 1 - "$ROOT/tools/schlucht/encounter.pad" 45 >log 2>&1
)
python3 tools/schlucht/mux.py ../full-run ../published
```

`mux.py` prüft die zeitliche Reihenfolge von Dialog, Anflug, Treffer und Rückkehr. Die Bildfrequenz wird aus dem aufgezeichneten Stereo-Ton und der Bildzahl berechnet. Die Eingabezeiten in den Pad-Dateien zählen PAL-Videointerrupts seit der Freigabe der Spielszene.

## Wegtests

Jeder Test benutzt ein eigenes Ausgabeverzeichnis, `ROUTE_ONLY=1`, den angegebenen Wert für `EXPECT_EXIT`, Aufnahme 0 und Bildintervall 0. Beim letzten Durchlauf aktiviert `GATE_LOOP=1` die zweite Zielprüfung in derselben Emulatorsitzung.

| Version | Eingang | Szene | VI-Limit | Eingaben | Erwartetes Ziel |
|---|---|---|---|---|---|
| Test | 0xD810 | 0x6F | 990 | return.pad | 6 |
| Normal | 0xD810 | 0x6F | 990 | return.pad | 0x2D |
| Test | 0x5460 | 6 | 1500 | backhand.pad | 0x6F |
| Normal | 0x1A00 | 6 | 3400 | stayhand.pad | 0x6F |
| Test | 0xD810 | 0x6F | 1950 | roundtrip.pad | 6, danach 0x6F |

```bash
mkdir -p ../test-roundtrip
(
  cd ../test-roundtrip
  GATE_LOOP=1 ROUTE_ONLY=1 EXPECT_EXIT=6 ../enc-record ../chorus-test/final.z64 0xd810 0x6f 1950 0 - "$ROOT/tools/schlucht/roundtrip.pad" 0 >log 2>&1
)
```

Die Durchläufe stehen in [Wege.json](../../media/Unter-Null/Wege.json).
