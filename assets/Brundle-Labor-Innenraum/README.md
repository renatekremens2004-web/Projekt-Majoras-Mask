# Brundles Labor — Innenraum aus vorhandenen Assets

Bearbeitbare Raumfassung mit **Seth Brundle, zwei Telepods, Bett, zwei Arbeitstischen, vollständigem Computerterminal und BioShock-Elektrokasten**. Verwendet werden ausschließlich bereits gelieferte Modelle beziehungsweise Originaldaten aus den bereits gelieferten Zelda-ROMs. Es gibt keine generierten Ersatzmodelle, neuen Bildinhalte oder zusätzlich modellierten Möbel.

Die Bilder zeigen die zusammengestellte **Blender-Modellszene**. Sie sind keine Emulatoraufnahmen. Ein nativer MM-Szenen-/Actor-Port, Spiellogik für die beiden Kapseln und die Verbindung zur Haustür sind noch nicht Bestandteil dieser Raumfassung.

## Aufteilung

- Innenfläche: 8 × 8 Meter, Eingang vorne links.
- Zwei Kapseln an der gegenüberliegenden Seite, jeweils 2,75 Meter hoch.
- Seth steht vor der linken Kapsel seitlich des Weges, außerhalb beider Türbewegungen.
- Das vollständige Terminal steht links an der Wand: CRT, Tastatur und beide seitlichen Gehäuse bleiben zusammen. Höhe: 1,55 Meter. Es wird kein einzelner Monitor auf einen Tisch gesetzt.
- Bett und zwei Arbeitstische aus dem MM-Gasthof stehen an der Eingangsseite.
- Der vollständige elektrische BioShock-Schrank steht auf seinem Sockel hinter den Kapseln; Höhe: 1,55 Meter.
- Die originale Holztür des Hauses steht nach innen geöffnet.
- Beide Telepods können die übernommene Türmechanik gleichzeitig vollständig durchlaufen.

Die geschlossene Stellung liegt auf Frame 1, die geöffnete auf Frame 60. Die beiden Telepods besitzen getrennte Animations-Actions; die sieben sichtbaren Teilmeshes und ihre Materialien werden gemeinsam genutzt. Seth behält sein vorhandenes GoldenEye-Rig und seine Standanimation.

## Herkunft der Raumteile

1. **Wände und Dach:** das bereits extrahierte Kakariko-Haus unter `assets/Brundle-Labor-Haus`. Die vorhandenen Flächen werden für die Innenseite umgedreht und als Raum neu ausgerichtet. Die Dachflächen bilden die Deckenunterseite. Es werden keine neuen Wand- oder Dachflächen aus Grundkörpern konstruiert.
2. **Fußboden:** die zwölf ursprünglichen Bodenpolygone des Hauptraumes im MM-Kuriositätenladen, aus der bereits vorhandenen sauberen PAL-Rev.-1-ROM. Die vorhandenen Flächen werden auf den Hausgrundriß gestreckt. Originale Fliesentextur, Palette, UVs und Spiegelung bleiben erhalten. Die Quelldaten und ihre Prüfsummen liegen unter `Quellen/Boden`.
3. **Deckenmaterial:** ein Holzbereich der bereits extrahierten Originaltürtextur wird über eine UV-Auswahl wiederverwendet. Es wird keine neue Holztextur gezeichnet oder generiert.
4. **Seth:** die zuletzt überarbeitete vorhandene Seth-Brundle-Datei mit dem vom Nutzer gelieferten Foto, grauem Smoking und Original-GoldenEye-Rig.
5. **Telepods:** ausschließlich die vorhandene angepaßte Originalkapsel aus `assets/Telepod`. Verwendet werden die 13.774 bereits exportierten Quelldreiecke und die 49 bereits gespeicherten Posen ihrer Originalmechanik. Es wird kein prozeduraler Telepod eingesetzt. Die Brundlefliege wird nicht hinzugefügt.

6. **Bett und Tische:** ursprüngliche Geometrie, UVs und Texturen aus Zimmer 3 des MM-Gasthofes. Bett: 43 Dreiecke, Tisch: 21 Dreiecke je Instanz. Stühle, Blumen und angrenzende Raumteile sind herausgefiltert. Die beiden Tische nutzen dieselben Meshdaten. Quelldaten liegen unter `Quellen/Moebel`.
7. **Terminal:** das vollständige gelieferte `computer-sgd-116-logan-thomas.zip`, mit zwei Teilmeshes und insgesamt 350 Dreiecken. Der originale Collada-Datensatz wird einschließlich seiner Node-Transformationen, UVs, Normalen und Materialzuordnungen übernommen. Originalarchiv: `Quellen/Terminal/Original.zip`; bearbeitbare Komponente: `Bauteile/Terminal.blend`.
8. **Elektrokasten:** das vollständige gelieferte BioShock-Modell, 601 Dreiecke, mit Originaltexturen. Originalarchiv: `Quellen/Elektrokasten/Original.zip`; bearbeitbare Komponente: `Bauteile/Elektrokasten.blend`. Beide Konsolen werden einheitlich skaliert und am ursprünglichen untersten Punkt auf den Boden gestellt.

Die Lampen und Kameras dienen der Modellvorschau und sind keine neu hinzugefügten Spielobjekte. Die Übersicht von oben blendet ausschließlich die Decke für das Bild aus; in der gespeicherten Ausgangsszene ist die Decke wieder sichtbar. Für die Terminal-Nahansicht wird die vorhandene Haustür geschlossen, damit sie die Konsole nicht verdeckt; in der Ausgangsszene steht sie geöffnet.

## Platzprüfung

`clearance.json` enthält die Prüfung aller 60 Blender-Frames, einschließlich der Zwischenbilder zwischen den 49 übernommenen Originalposen. Gemessen wird die tatsächlich transformierte sichtbare Geometrie, nicht nur der geschlossene Zustand.

- Kleinster Abstand zwischen den X-Hüllbereichen beider Kapseln: rund **18,7 cm**.
- Kleinster seitlicher Abstand einer Kapselbewegung zur Wand: rund **27,5 cm**.
- Vor dem vollständigen Bewegungshüllbereich bleiben rund **3,31 Meter** Raumtiefe bis zur Eingangswand frei.
- Zwei Zugangswege werden mit einem horizontalen Prüfradius von 30 cm gegen die gesamten Bewegungshüllbereiche und gegen Seth sowie alle Möbel und Konsolen geprüft.
- Kapseln, Seth und alle hinzugefügten Möbel/Konsolen stehen auf Bodenhöhe. Möbel und Konsolen werden zusätzlich gegen die Kapselgeometrie in jedem der 60 Frames geprüft. Seth liegt außerhalb der Türbewegungen.

Diese Prüfung belegt den Platz in der Modellszene. Sie ersetzt noch keinen nativen Spieltest oder den späteren Kollisionsport.

## Dateien und Bearbeitung

`Modell/Brundle-Labor-Innenraum.blend` enthält den vollständigen Raum, gepackte Texturen, Seths Rig und die Kapselmechanik. Alle Abhängigkeiten zum Öffnen der Szene sind in der Blend-Datei enthalten. `Modell/provenance.json` enthält die Prüfsummen der verwendeten Quelldateien. `Modell/verification.json` dokumentiert die erneute Prüfung nach dem Speichern.

Die Szene hat insgesamt 30.000 sichtbare Dreiecke bei zwei gezeichneten Kapselinstanzen. Das gemeinsame Mesh spart die doppelte Ablage der Kapselgeometrie; die zweimalige Darstellung bleibt weiterhin erforderlich. N64-Laufzeit und RAM-Bedarf sind für diesen neuen Raum noch nicht gemessen. Die Blender-Materialien des Terminals verwenden teilweise ursprüngliche Datenmaps bis 2048 × 2048 Pixel; Farbkarten sind auf höchstens 512 Pixel verkleinert. Das sind Vorschau-Materialien und noch keine fertigen N64-Texturen. Diese Datei ist kein Nachweis dafür, daß der Raum bereits in die 8 MB Arbeitsspeicher paßt.

## Reproduktion

Vom Repository-Hauptverzeichnis aus:

```bash
python3 tools/brundle-labor/floor.py basis/mm-pal-rev1.z64 assets/Brundle-Labor-Innenraum/Quellen/Boden
python3 tools/brundle-labor/furniture.py basis/mm-pal-rev1.z64 assets/Brundle-Labor-Innenraum/Quellen/Moebel
blender --background --python tools/brundle-labor/interior.py -- /tmp/brundle-labor
blender --background --python tools/brundle-labor/verify_interior.py -- /tmp/brundle-labor/Brundle-Labor-Innenraum.blend
```

`--assemble-only` hinter dem Ausgabeverzeichnis speichert und prüft die Szene ohne Bilder zu rendern. Die gelieferten externen Originalarchive werden über `prepare_props.py -- AUSGABE` in die beiden Komponenten konvertiert; deren `.blend`- und `.json`-Dateien liegen anschließend unter `Bauteile`. Standardmäßig werden sechs Bilder mit Eevee erzeugt. `--cycles` wählt alternativ Cycles. Die nativen Haus-/Boden-Displaylisten verwenden denselben nach diesem Schritt gemeinsam genutzten Decoder; der unveränderte Haus-Export wird gegen die bisherige Fassung verglichen.

## Festgelegte Labormusik

`Musik.json` weist dem Labor die Majora’s-Mask-Fassung von Planktons Laborthema zu. Sie benutzt die ursprünglichen Klangdaten der MM-Musikbank 3 aus der vorhandenen PAL-ROM: sieben Stimmen, 120 BPM und ein 32-Sekunden-Loop. Beim Verlassen soll die Musik des Zielortes wieder übernommen werden. MIDI, Instrumentzuordnung und Quellenbeleg liegen unter `assets/Planktons-Labor-Musik/MM-Fassung`.

Die MP3 demonstriert zwei vollständige Loops mit zwei Sekunden Ausklang. Sie wurde außerhalb des Spiels mit den extrahierten MM-Samples gerendert. Der native Raum, der N64-Sequenzexport und die Anbindung an einen freien BGM-Eintrag sind weiterhin ausstehend; die Zuordnung in `Musik.json` ist noch kein laufender ROM-Patch.

Die Instrumentierung wurde anschließend in zwei kräftigeren Besetzungen A/B überarbeitet. `Musik.json` verweist nach der Auswahl des Nutzers auf B als aktuelle Arbeitsfassung und A als Alternative; Einzelheiten und der Vergleich zur ersten Fassung stehen unter `assets/Planktons-Labor-Musik/MM-Fassung/Kraftvoll/README.md`.

Die vom Nutzer bevorzugte Fassung ist inzwischen **B**. Sie ist als Labor-Arbeitsfassung eingetragen. Die separate, behutsam überarbeitete **B2** ändert nur zwei MM-Programme und deren Tracklautstärken; Noten, Notenlängen, Baß und Melodie bleiben erhalten. Siehe `assets/Planktons-Labor-Musik/MM-Fassung/B2/README.md`. B wird durch diese Hörprobe nicht ersetzt.
