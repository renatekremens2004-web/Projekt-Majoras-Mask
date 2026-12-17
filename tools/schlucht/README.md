# Unter Null für PAL 1.1

Die [Bilder, Spielaufnahme und Lizenzangaben](../../media/Unter-Null/README.md) gehören zum Stand mit der Slot-ID `0x06`. Für die Reproduktion werden Python 3 mit NumPy und den vorhandenen Projektabhängigkeiten, Zig mit Clang-Frontend und die privaten Quelldateien benötigt. `ZIG` kann auf die Zig-Binärdatei gesetzt werden.

## Bauen

Aus dem Repository-Stamm. Die unveränderte PAL-Revision 1 liegt lokal als `../pal.z64`, das bereitgestellte Originalmodell von BurritoDog als `../eye.glb`. Die ROM in `../brood2/final.z64` entsteht durch Anwenden des Patches aus Commit `19c88d4` auf die saubere ROM. Der Installer prüft beide Eingabedateien per SHA-256. Die Ausgaben mit ROM-Daten bleiben außerhalb des Repositorys.

```bash
U=tools/schlucht
git show 19c88d4:media/Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps > ../brood2/Projekt-Aktuell-PAL11.bps
python3 "$U/install.py" ../brood2/final.z64 ../eye.glb ../chasm
python3 "$U/install.py" ../brood2/final.z64 ../eye.glb ../chasm-test --preview
for d in ../chasm ../chasm-test
do
  python3 tools/layton/patch.py ../pal.z64 ../brood2/Projekt-Aktuell-PAL11.bps ../brood2/final.z64 "$d/final.z64" "$d/patch.bps"
done
python3 "$U/verify.py" ../pal.z64 ../brood2/final.z64 ../chasm ../chasm-test
```

Der Szenenplatz `0x06`, die Eingangsgruppe `0x0D` und der Actor `0x58` waren frei. Der Eingang `0x1A00` ist für den späteren Übergang vorgesehen. Die Gruppe benutzt acht Bytes des ungenutzten PAL-Debugnamens `Z2_TENMON_DAI`. Beide Fassungen enthalten die gleichen Szenen-, Raum- und Actor-Daten. Nur die Testfassung leitet zusätzlich Eingang `0x5460` um. Die beiden Endflächen führen zu `0xD810`. Die alte DMA-Tabelle bleibt gleich groß. Der bisherige Inhalt von Eintrag 418 bleibt unverändert an derselben Stelle. Seine unkomprimierte Abbildung wurde um drei ausgerichtete Teilbereiche erweitert.

Die Wandflächen tragen eine I8-Textur mit roten Kanten im selben Dreieck. So liegen keine zwei Oberflächen übereinander. Die UVs des Bodens richten sich nach den Weltkoordinaten. Das untere Wandprofil und der Boden liefern die Kollisionsflächen. Der Actor nutzt die Originalringe von Augapfel, Iris und Pupille in zwei Detailstufen sowie ein eigenes Paar Matrizen pro Auge. Die Rotationen richten sich nach Links Position, mit zeitversetztem Nachziehen und kleinen unabhängigen Abweichungen. Die Farben werden pro Instanz gewählt.

## Aufnahme

`capture.c` verwendet dieselbe Mupen64Plus-Next-Bibliothek und den EGL-Helfer wie die übrigen nativen Projektaufnahmen. `MUPEN` zeigt auf das lokale Build-Verzeichnis mit libretro-common und der gebauten Bibliothek. Für die Kopplung von Bild und Spielton werden FFmpeg und ffprobe benötigt.

```bash
gcc -O2 -rdynamic -I"$MUPEN/libretro-common/include" -Itools/native-preview \
  tools/schlucht/capture.c "$MUPEN/mupen64plus_next_libretro.so" \
  -l:libEGL.so.1 -l:libGL.so.1 -lm -ldl -o ../chasm-pad
ROOT=$PWD
mkdir -p ../walk
(
  cd ../walk
  ../chasm-pad ../chasm/final.z64 0x1a00 6 1485 1 - "$ROOT/tools/schlucht/walk.pad" 45
)
python3 tools/schlucht/mux.py ../walk media/Unter-Null
```

Die private Initialisierung stellt vor dem Laden Link als Menschen mit Schwert am ersten Tag ein. Alle weiteren Eingaben stehen in den Pad-Dateien. Die Zeitwerte zählen PAL-Videointerrupts seit der Freigabe der Spielszene. Die Bildfrequenz der MP4 wird aus der tatsächlichen Zahl der Stereoabtastungen und Bilder berechnet.

## Wegtests

Mit `ROUTE_ONLY=1` laufen die Tests in 320 × 240, ohne Aufnahme. Der Testspielstand hat das Stadtintro gesehen und der Wache das Schwert gezeigt. `EXPECT_EXIT` prüft die Ankunft über 60 aufeinanderfolgende Videointerrupts. Pro Lauf ein eigenes Arbeitsverzeichnis benutzen.

| Fassung | Eingang | Szene | Maximale Dauer | Pad | EXPECT_EXIT |
|---|---|---|---|---|---|
| Test | 0xD810 | 0x6F | 990 | return.pad | 6 |
| Normal | 0xD810 | 0x6F | 990 | return.pad | 0x2D |
| Test | 0x5460 | 6 | 950 | return.pad | 0x6F |
| Normal | 0x1A00 | 6 | 5050 | forward.pad | 0x6F |
| Normal | 0x1A00 | 6 | 840 | wall.pad | nicht gesetzt |

```bash
mkdir -p ../test-gate
(
  cd ../test-gate
  ROUTE_ONLY=1 EXPECT_EXIT=6 ../chasm-pad ../chasm-test/final.z64 0xd810 0x6f 990 0 - "$ROOT/tools/schlucht/return.pad" 0
)
```

Die Tests erzeugen `route.csv` und `proof.json`. [Wege.json](../../media/Unter-Null/Wege.json) fasst die fünf Durchläufe zusammen.
