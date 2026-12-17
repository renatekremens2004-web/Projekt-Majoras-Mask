# Unter Null für PAL 1.1

[Spielaufnahme, Testzugang und Modellnachweis](../../media/Unter-Null/README.md)

## Aktuelle Überarbeitung

`atmosphere.py` setzt auf dem kumulativen PAL-Patch von Commit `93d6244` auf.
Das Werkzeug übernimmt Augen, Figuren, Geometrie, Handanimation und „The Place“
aus dem veröffentlichten Build. Die Texturpaletten von Ran und Mr. Incredible
sind für ihre jeweiligen Kopien in der Schlucht abgedunkelt und rötlich eingefärbt.
Ran bekommt weniger neutrales Fülllicht und behält einen schwachen violetten Anteil,
damit das Gesicht auch aus der Nähe lesbar bleibt. Die eingebrannten Vertexfarben
ihrer untexturierten Arme und Ärmel sind ebenfalls an das Rotlicht angepasst.
Für die Überarbeitung werden keine privaten
Modell- oder MIDI-Quelldateien benötigt.

Beim Anvisieren von Links regungslosem Abbild erscheint auf Deutsch:

> [Spielername] was ist das?? Warum stehst da du? Warum stehst du da?!

Nach dem Schließen des ersten Fensters kann man sich gut zehn Sekunden
umschauen, bevor sich Taja meldet. C-Oben öffnet „Renn!“. Danach läuft Link
normal weiter. Das Bassdröhnen setzt zuerst leise ein und erst danach taucht
Master Hand auf, ungefähr tausend Welteinheiten entfernt. Sie folgt Links
Position durch die Schlucht, gewinnt allmählich an Tempo und setzt nach knapp
17 Sekunden zum Einholen an. Die Steuerung wird erst bei Kontakt
unterbrochen. Die Hand richtet sich nach Links Position, hebt die Faust über
ihn und schlägt zügig senkrecht auf diese Stelle. Die Kamera übernimmt die
normale Perspektive. Bei der Rückkehr nach Süd-Unruh-Stadt werden die Herzen
wiederhergestellt. In anderen Spielsprachen hat diese
Begegnung weiterhin keinen eigenen Dialog.

Wawario aus der Bar am zweiten Tag und Wawaluigi stehen am Eingang. Der
Grey Visitor steht bei Ran, Cremia vor Joko und Klaas und der Postbote im
letzten Teil der Schlucht. Sie stehen mit waagerechten Ober- und Unterarmen
und parallelen Beinen in einer statischen T-Pose. Wawario und Wawaluigi
verwenden die Gelenkachsen ihrer DynOS-Rigs. Ihre eingebrannte Idle-Haltung
wird aus den Matrizen herausgerechnet. Beim Visitor richtet die neutrale
Rumpfmatrix Kopf und Beine auf. Die Figuren besitzen
keine Kollision.

In der Termina-Ebene legt der erste Besuch nach dem Prolog eine Wartezeit von
einem bis drei Zeitresets fest. Im ersten fälligen Zyklus hat jeder geeignete
Besuch eine Chance von eins zu drei. Einen Zyklus später löst der nächste
geeignete Fußweg den Sturz sicher aus. Das Ereignis wartet auf einen längeren
normalen Fußweg ohne Dialog, Zwischensequenz oder anvisiertes Ziel. Der
Sturz hält zuerst Links Pose und das Kamerabild kurz fest und kappt den Ton.
Dann sinken Bild und Spielfigur für rund zwei Sekunden unter die Karte.
Boden und Randgeometrie ziehen über Link vorbei. Die Tonkanäle werden beim
Laden der Schlucht wieder freigegeben.
Der Wechsel nach Unter Null erfolgt erst am Ende der Fallstrecke. Die
Kollisionsposition bleibt während der Inszenierung auf dem Boden, damit die
normale Absturzroutine keinen konkurrierenden Szenenwechsel auslöst. Die erste tatsächliche Wartezeit
wird verdoppelt und bestimmt dann die Mindestpause zwischen allen weiteren
Begegnungen. Der Zeitplan wird in einem unbenutzten Szenenflag von Szene
`0x0F` gespeichert und über das Lied der Zeit erhalten.

Aus dem Repository-Stamm mit NumPy, SciPy, Zig und dem aus dem MM-Quellbaum gebauten
`sampleconv` ausführen. Die Pfade zu den Programmen lassen sich über
`ZIG` und `SAMPLECONV` setzen.

```bash
git show 93d6244:media/Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps > vorher.bps
python3 tools/schlucht/atmosphere.py pal.z64 vorher.bps build/unter-null
```

Der normale Build behält den regulären Ausgang aus Unruh-Stadt. Die Fassung
`suedtor` führt zum direkten Test durch dasselbe Tor in die Schlucht.

## Historischer Build aus den Quelldateien

Die Abschnitte ab hier dokumentieren den ursprünglichen Build und seine Tests
im Checkout von `93d6244`.

### Eingaben und Werkzeuge

Der Szenen-Installer baut auf dem kumulativen Zielstand aus Commit `79a8eef` auf. Die vorige Begegnung aus `dde1445` wird dabei mit allen bisherigen Dialog- und Audiodaten erneut erzeugt. Die ROM und die privaten Quelldateien liegen außerhalb des Checkouts. Die Werkzeuge brauchen Python 3 mit NumPy, SciPy und Mido, Blender 4.3, FFmpeg, die MIPS-Unterstützung von Zig, SEQ64 und sampleconv. Die Pfade für die Audio-Werkzeuge stehen in `place.py` und `../ultimate-spider/stream.py`. Für Zig kann die Umgebungsvariable `ZIG` gesetzt werden.

- `../pal.z64` ist die unveränderte europäische Revision 1.
- `../chasm/final.z64` ist das Ergebnis des alten Gesamtpatches auf dieser PAL-ROM. Der Installer prüft beide SHA-256-Werte.
- `../eye.glb`, `../hand/source/Master Hand.fbx` und `../place.mid` sind die lokal bereitgestellten Originaldateien.

## Bauen und prüfen

Aus dem Repository-Stamm mit den im Projekt verwendeten Abhängigkeiten ausführen.

```bash
U=tools/schlucht
mkdir -p ../chasm ../chorus
git show 79a8eef:media/Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps > ../chasm/patch.bps
PYTHONPATH="$U" python3 -c 'from install import Path,romio; Path("../chasm/final.z64").write_bytes(romio.apply_bps(Path("../pal.z64").read_bytes(),Path("../chasm/patch.bps").read_bytes()))'
blender -b -t 2 -P "$U/glove.py" -- "$PWD/../hand/source/Master Hand.fbx" "$PWD/../hand-rig.json"
python3 tools/plankton-music/mm_samples.py ../pal.z64 ../samples4 --fonts 3,8,10,11,19,21,29,32
python3 "$U/place.py" ../place.mid ../samples4 ../place.wav
ffmpeg -v error -y -i ../place.wav -b:a 256k ../The-Place-MM.mp3
python3 "$U/encounter.py" ../chasm/final.z64 ../pal.z64 ../eye.glb ../hand-rig.json ../place.wav ../rush
python3 "$U/encounter.py" ../chasm/final.z64 ../pal.z64 ../eye.glb ../hand-rig.json ../place.wav ../rush-test --preview
git show dde1445:media/Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps > ../chorus/patch.bps
PYTHONPATH="$U" python3 -c 'from install import Path,romio; Path("../chorus/final.z64").write_bytes(romio.apply_bps(Path("../pal.z64").read_bytes(),Path("../chorus/patch.bps").read_bytes()))'
for d in ../rush ../rush-test
do
  python3 tools/layton/patch.py ../pal.z64 ../chorus/patch.bps ../chorus/final.z64 "$d/final.z64" "$d/patch.bps"
done
python3 "$U/check_encounter.py" ../pal.z64 ../chasm/final.z64 ../rush ../rush-test
```

Der ursprüngliche Raum aus `install.py` liegt in Szenenplatz `0x06`. Beide Varianten benutzen dieselbe Geometrie, denselben Actor `0x58` und dieselbe Musik. Die Testfassung leitet zusätzlich Eingang `0x5460` um. Im regulären Patch bleibt Eingang `0x1A00` für einen späteren Zugang reserviert.

`figures.py` berechnet die Gelenkmatrizen der neun Figuren vorab. Ran, Mr. Incredible, Knofensa und Thaddäus kommen aus den Objektdateien des Hacks. Die verketteten Displaylisten werden bis zu den tatsächlich verwendeten Vertices verfolgt. `check_encounter.py` vergleicht alle vier Objekte byteweise mit den Projektmodellen. Die Figuren bleiben reglos und haben keine eigene KI oder Kollision. Der Actor aktualisiert die Augen, Taya und den Flug der Hand. Beide alten Ausgangsflächen sind deaktiviert. Die Begegnung beginnt vor den vier Formen, beim Umkehren oder nach 720 Spielupdates. Der deutsche Text `0x2FA4` wartet auf die Bestätigung. In den anderen Sprachfassungen entfällt der Text.

`glove.py` exportiert 241 gewichtete Vertices und 22 Gelenke aus dem gelieferten FBX-Modell. Das zusätzliche lose Teil ohne Gelenkbindung bleibt außen vor. `lunge.py` berechnet 73 Posen für die PAL-Spielupdates. Die Flugbahn verwendet getrennte Kurven vor und nach dem Aufprall. Die Finger folgen versetzten Beugekurven und die Beleuchtung wird pro Pose neu berechnet. Die ROM enthält eine gemeinsame Dreiecksliste und acht Bytes pro Vertex und Pose. Der Actor entpackt nur die aktuelle Pose in einen von zwei Puffern.

| Update nach dem Dialog | Ereignis |
|---|---|
| 0–12 | Vorbeiflug von rechts nach links, Abbruch der Musik |
| 13–23 | Hand außerhalb des Bildes, der erste Klang klingt aus |
| 24–35 | Griff nach der Kamera und kurzes Beben |
| 36–47 | Ausholen, Drehen und Abwärtsschlag |
| 48–72 | Aufprall, zweites Beben, Nachfedern und Rückzug |

`place.py` verwendet die Instrumente 21/12 und 8/13 aus der PAL-ROM. Zwei zusätzliche VADPCM-Instrumente belegen freie Plätze in Font 26. Der Actor belegt Sequenz 99 nur während der Szene und stellt die Einträge nach dem ersten Vorbeiflug oder beim Entladen wieder her. Beim Treffer erreicht die Gesundheit null. Die Rückkehr an Eingang `0xD810` stellt beim Entladen den vorherigen Wert wieder her. Die Blutflächen gehören zum Raum und verändern keine gespeicherten Daten.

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
  EXPECT_EXIT=0x6f ../enc-record ../rush/final.z64 0x1a00 6 2670 1 - "$ROOT/tools/schlucht/encounter.pad" 45 >log 2>&1
)
python3 tools/schlucht/mux.py ../full-run ../published
```

`mux.py` prüft die zeitliche Reihenfolge von Dialog, Anflug, Treffer und Rückkehr. Die Bildfrequenz wird aus dem aufgezeichneten Stereo-Ton und der Bildzahl berechnet. Das kurze Finale ist ein durchgehender Ausschnitt aus derselben Aufnahme. Die Eingabezeiten in den Pad-Dateien zählen PAL-Videointerrupts seit der Freigabe der Spielszene.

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
  GATE_LOOP=1 ROUTE_ONLY=1 EXPECT_EXIT=6 ../enc-record ../rush-test/final.z64 0xd810 0x6f 1950 0 - "$ROOT/tools/schlucht/roundtrip.pad" 0 >log 2>&1
)
```

Die Durchläufe stehen in [Wege.json](../../media/Unter-Null/Wege.json).
