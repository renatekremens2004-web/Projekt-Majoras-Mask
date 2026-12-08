# Doctor in Termina

Verbindliches Konzept: [ODT](../../docs/Doctor-in-Termina-Konzept.odt), [extrahierter Text](../../docs/Doctor-in-Termina-Konzept.txt).

Die Eingabe ist die letzte Joko/Klaas-Tag-3-ROM (SHA-256 `3c2bb2e54f7bd57cde2f6ffdd0533c7877b3e835643ab6119457938a2088ebb1`). Sie läßt sich mit dem vorhandenen Tag-3-Komplettpatch aus der unveränderten PAL-Revision 1 erzeugen.

```sh
ZIG=/pfad/zu/zig sh tools/doctor/compile.sh
python tools/doctor/build.py /pfad/zur/tag3.z64 assets/Doctor-in-Termina /tmp/doctor-build
python tools/doctor/test_runtime.py /tmp/doctor-build
python tools/doctor/test_facing.py /tmp/doctor-build
python tools/doctor/test_render.py /tmp/doctor-build
python tools/doctor/test_surface.py
python tools/doctor/integrity.py /tmp/doctor-build /pfad/zur/tag3.z64 .
```

Python benötigt Pillow und NumPy; der MIPS-Test benötigt Unicorn. Der Compiler verwendet Zig/Clang, MIPS II, O32, Big Endian, harte FPU und keine ABI-Aufruftabellen. Die Objektdateien sind mit enthalten. `object_text` akzeptiert ausschließlich die geprüften lokalen Sprungrelokationen; absolute Konstantenpools werden nicht stillschweigend übernommen.

## Aufbau

* `make_schedule.py`: zentrale Uhrabschnitte, tatsächliche Kollisionsböden, Streckenlängen und Wegpunkte. Mitternacht wird als fortgesetzter Spieltag behandelt. Ein neu geladenes Gebiet erhält die aktuelle Position, ohne versäumte Wege nachzuspielen.
* `director.c`: kleiner Zusatz in Links bereits bestehendem Overlay. Initialisierung und Update rufen zuerst die bisherigen Funktionen auf. Nur das aktuelle Zielgebiet erhält einen Doctor-Actor; spätere Ankünfte im Kamerablick werden aufgeschoben. Der normale Raumaufbau setzt ihn bereits hinter der Einblendung ein.
* `actor.c`: ein Doctor, Stand-/Lauf-/Blickposen, interpolierte Knochenmatrizen, normale Textboxen, Bodenkontakt, Schatten, Türen und NPC-Kollision. Der Bomber-Junge tritt kurz zur Seite; eine zusätzliche Kollisionsform am alten Standort erhält währenddessen Links Passwortsperre. Die ursprüngliche Figur und ihr Zustand werden anschließend wiederhergestellt.
* `tardis.c`: unabhängiges statisches Modell. Seine Kollision liegt in der vorhandenen Termina-Feld-Szene. Die Box bleibt auch ohne anwesenden Doctor erhalten.
* `dialogue.py`: alle ODT-Texte mit den geforderten Varianten und Rechtschreibung vor 1996. Vorhandene Texte werden nicht neu umgebrochen.
* `mesh.py`: RGBA16, höchstens 32×32 Pixel pro TMEM-Kachel, F3DEX2-Vertexbatches und gemeinsame Knochen. Die violetten Farbfelder des gelieferten TARDIS-Materials werden bei der Konvertierung dunkelblau; Fenster und Beschriftung bleiben erhalten.

Der Doctor verwendet Actor `002C`, DMA `1569`; die TARDIS Actor `002E`, DMA `1570`. Es werden weder zusätzliche dauerhafte Save-Bits noch Notizbuchplätze belegt. Texte sind deutsch. Die ROM bleibt 64 MiB groß. Komprimierter Code und unkomprimierte, gestreamte Nachrichtendaten teilen sich eine vorherige Code-Allokation; jeder Eintrag bleibt physisch und virtuell getrennt.

Korrektur 1 berücksichtigt sämtliche zehn Fassungen der Termina-Feld-Actorliste. Der bisherige allgemeine Header-Leser erfaßte nur drei Alternativen. Die statische TARDIS benötigt keinen Zeitplan und verwendet einen Atlas mit 64 × 64 Pixeln. Nach dem Entfernen entarteter Dreiecke und Verschweißen bereits gleich quantisierter Vertices bleiben alle 806 Quelldreiecke erhalten. Ihr Overlay liegt unter 40.000 statt etwa 86.000 Byte und paßt damit auch in den freien Speicherblock der vollen Tag-1-Ebene.

Die Texte erscheinen ohne „Doctor:“, „Joko:“, „Klaas:“ und „Astronom:“. Für die 67 bestehenden Joko/Klaas/Astronom-Nachrichten werden nur die Präfixbytes entfernt; IDs, Textboxköpfe, Steuerzeichen und Kameraskripte bleiben erhalten. Die Sternwartenszene behält die zum Astronomen gerichtete Körperdrehung beider Figuren. Der bestehende Actor erhält dafür einen kleinen, korrekt relozierten MIPS-Zusatz am bisherigen Zielwinkel-Ladevorgang; der übrige Actor samt Modellen und Skripten bleibt erhalten. Der gleiche Sonderfall steht auch in der C-Quelle für spätere vollständige Neubauten.

## Modell und Animation

Korrektur 2: Beide Draw-Funktionen beginnen mit dem nativen PAL-`Gfx_SetupDL25_Opa` (`8012C73C`). Das Modell übernimmt dadurch keine fremden Renderzustände. Beim Doctor werden ähnliche Normalen an deckungsgleichen UV-Seam-Positionen innerhalb derselben Materialfläche gemittelt (30-Grad-Grenze). Joint-Auswahl an durch Texturkacheln erzeugten Schnittpunkten erhält eine deterministische Rundung.

Die physisch weiterhin 32 × 32 großen RGBA16-Kacheln überdecken logisch je 31 Pixel und teilen eine Randzeile/-spalte. Die Ausgangstexturen werden passend auf 124/62/31 Pixel skaliert; Zahl und TMEM-Größe der Kacheln steigen nicht. `test_surface.py` vergleicht die RGBA16-Ränder über sämtliche Grenzen einer synthetischen Fläche.

Aus der TARDIS werden acht geometrisch doppelte Dreiecke entfernt. 16 sich deckende Teilflächen erhalten einen maximalen Versatz von 1/8 Spieleinheit entlang ihrer Normalen. Rückseiten werden ausgeblendet; die nach außen gerichtete Wicklung aller 798 verbleibenden Dreiecke und das Fehlen flächiger Überlappungen auf achsenparallelen Ebenen werden am serialisierten N64-Mesh geprüft. Die Kollision bleibt unverändert. Das TARDIS-Overlay bleibt unter 40 KB.

Das gelieferte FBX besitzt ein Skelett, aber nur eine zweibildrige Stand-/Referenzaktion. Der neue Gang verwendet dieses Skelett; es werden keine angeblich vorhandenen Gehzyklen vorgespiegelt.

10.740 Quelldreiecke werden auf 1.684 reduziert. Das Gesicht erhält 650 Dreiecke. Nach dem Aufteilen an den N64-Texturkacheln entstanden in Korrektur 2 insgesamt 2.694 Renderdreiecke. Verwendet werden 20 Knochen und 128 Posen: 48 ruhig, 32 gehend, 48 mit angehobenem Blick. Die Schrittphase folgt der zurückgelegten Strecke. Die affine Speicherung benötigt 61.440 statt 163.840 Byte; die homogene Matrixzeile wird beim Zeichnen rekonstruiert. Zwei vollständige Matrixpuffer verhindern das Überschreiben gerade gezeichneter Posen.

Die [reduzierte Blender-Datei](../../assets/Doctor-in-Termina/doctor-reduced.blend) dient der Bearbeitung. Für ein erneutes Bake aus dem unveränderten Quellarchiv:

```sh
DOCTOR_WORK=/tmp/doctor-bake blender -b --python tools/doctor/bake_model.py
```

Der reguläre ROM-Build verwendet die eingecheckte Geometrie, Diffustexturen und Matrizen, damit ein erneutes Bake nicht Voraussetzung für einen identischen Build ist.

## Prüfungen und Aufnahmen

`runtime-test.txt` enthält die Ergebnisse des tatsächlich kompilierten MIPS-Codes. `integrity-test.txt` prüft alle unveränderten DMA-Nutzdaten, bisherigen deutschen Nachrichten, Referenzen, Dateigrenzen, die CIC-Prüfsumme sowie beide BPS-Pfade.

`preview.c` steuert Mupen64Plus-Next mit echtem 1280×960-OpenGL-Rendering. Es benutzt Controller-Eingaben, normale Kameras und echte Textboxen. `fixture.py` versetzt ausschließlich den anfänglichen Spielerspawn einer privaten Test-ROM; die ausgelieferten Patches enthalten diese Aufnahmespawns nicht. Tageszeit, Gestalt und Bestandsvarianten werden als Testzustand gesetzt. Während des Ladens darf die Uhr angehalten werden, ab Aufnahmebeginn läuft sie regulär. Die Videos zeigen diese Zustände und keine nachträglich gerenderten Spielszenen.


## Korrektur 3: gemeinsame Kopfkanten

`mesh.py` quantisiert die Ausgangspositionen vor dem UV-Clipping auf N64-Vertexpräzision. Es vereinigt die Schnittparameter beider Seiten gemeinsamer geometrischer Kanten und setzt die gleichen Zwischenpunkte auf beiden UV-Inseln ein. Ear-Clipping erhält eingefügte kollineare Randpunkte. Anschließend entfallen flächenlose Dreiecke; identische Positionen erhalten identische Knochen. Drei Kopfkanten werden geschlossen, 65 flächenlose Dreiecke entfernt. Ergebnis: 2.632 Renderdreiecke, 38 Kacheln, 152.712 Byte Mesh. TARDIS-Overlay und Kollision werden nicht verändert.

`python3 tools/doctor/test_cracks.py BUILD VORHERIGER_BUILD` prüft die serialisierten Vertex-/Matrix-/Dreiecksbefehle und optional die bytegleiche TARDIS. Der Test untersucht alle Renderdreiecke und die drei zuvor unpaarigen Kopfkanten. Die flächenlosen Dreiecke aus Korrektur 2 blieben in allen gespeicherten Posen flächenlos; ihre Entfernung ist Bereinigung, keine nachgewiesene Erklärung sichtbarer Splitter.

`MM_PREVIEW_TALK_DELAY` erlaubt in `preview.c` eine längere Standprobe vor dem ersten Gesprächsknopf. Es verändert keine Kamera und ist kein Bestandteil des ausgelieferten Spiels.
