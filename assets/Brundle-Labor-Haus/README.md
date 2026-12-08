# Kakariko-Haus als Grundlage für Brundles Labor

Aus der vom Nutzer gelieferten **Ocarina-of-Time-Europe-PAL-1.0-ROM** extrahiertes kleines Wohnhaus mit Ziegeldach. Es werden ausschließlich originale Geometrie und Texturen verwendet. Kein Ersatzhaus wurde modelliert oder generiert.

Die Datei enthält die **Außenhülle**, eine separate originale Holztür und die ausgewählten originalen Kollisionspolygone. Der Laborinnenraum, eine Platzierung in Majora's Mask und ein funktionierender Szenenwechsel sind spätere Schritte. Die gezeigten Bilder sind Blender-Modellvorschauen.

## Dateien

- `Modell/Brundle-Labor-Haus.blend`: bearbeitbare Hausgeometrie, separate Tür mit Drehpunkt am Scharnier, gepackte Originaltexturen und ausgeblendete originale Kollisionsgeometrie.
- `Modell/Kakariko-Haus-5.obj` und `.mtl`: Außenmodell und Tür mit zugehörigen Texturen.
- `Modell/houses.json`: ausschließlich das ausgewählte Haus, mit ursprünglichen N64-Weltkoordinaten, Vertex-/Display-List-Adressen, UVs, Türdatensatz und Kollisionspolygonen.
- `Modell/provenance.json` und `verification.json`: Herkunft und Überprüfung der extrahierten Daten.
- `Modell/Native-Quellbloecke.zip`: unveränderte Vertex-, Textur-, Paletten- und Zeichenbefehlsbytes der ausgewählten Teile, mit ursprünglichen Segmentadressen und SHA256-Index.

## Herkunft

ROM-MD5: `e040de91a74b61e3201db0e2323f768a`.

ROM-SHA256: `f29d21e10f77c44d933f07ff6d0f593d4267925f1e6834ce55e239b6037549e7`.

Die originale Kakariko-Szene ist `spot01_scene`, DMA-Datei 1028; der zugehörige Raum ist `spot01_room_0`, Datei 1029. Das Haus stammt aus Zeichengruppe 5. Seine vier Dachflächen liegen im Original getrennt in Zeichengruppe 9 und werden über ihre ursprünglichen räumlichen Grenzen zugeordnet. Sämtliche Hausvertices bleiben unverändert. Die Tür stammt aus `gameplay_field_keep`, DMA-Datei 500, Display Lists `0x050047A0` und `0x05004978`.

Das Haus hat **21 sichtbare Dreiecke**, die beidseitige Tür nach Entfernung identischer, doppelt aufgerufener Rahmenflächen **44 Dreiecke**. Zusammen sind das **65 sichtbare Dreiecke**. Die separaten **35 Kollisionspolygone** stammen ebenfalls aus der ursprünglichen Szene; ihre Surface-Wörter und Flags bleiben im JSON erhalten.

Bei der Texturkonvertierung werden die originalen CI-Paletten und RGBA-/I-Texturen dekodiert. Originale Wiederholung, Spiegelung und Farbmodulation werden für die Vorschau übernommen. Es werden keine neuen Wand- oder Dachtexturen erzeugt.

## Koordinaten und Tür

Das native Haus liegt zwischen `(-700, 80, 720)` und `(-300, 380, 1120)`. Der Bezugspunkt des exportierten Hauses ist `(-500, 80, 920)`. Für Blender gilt:

```text
Blender X = (N64 X + 500) × 0,02
Blender Y = -(N64 Z - 920) × 0,02
Blender Z = (N64 Y - 80) × 0,02
```

Damit steht das Haus auf Z = 0. Die Skalierung ist eine Arbeitskonvention für die spätere Einrichtung; der spätere native Einbau kann die gespeicherten Originalkoordinaten verwenden.

Die originale Türgeometrie wird in geschlossener Stellung übertragen. Ihr Drehpunkt folgt dem ursprünglichen Versatz von -2700 Modell-Einheiten vor der Actor-Skalierung 0,01. Der native Transition-Actor liegt 20 Szeneneinheiten hinter der sichtbaren Außenwand. Für dieses eigenständige Asset wird die separate Tür um diese 20 Einheiten bündig an den vorhandenen Türausschnitt gesetzt. Der unveränderte Quell-Actor-Datensatz und dieser Montageversatz werden separat gespeichert. Eine Türanimation oder Spiellogik ist noch nicht implementiert.

## Reproduktion

Vom Repository-Hauptverzeichnis aus, mit der vom Nutzer gelieferten und entpackten ROM sowie Python/Pillow/NumPy und Blender:

```bash
python3 tools/brundle-labor/extract.py /pfad/zur/originalen-oot-pal.z64 /tmp/kakariko-extrakt
blender --background --python tools/brundle-labor/blender.py -- /tmp/kakariko-extrakt /tmp/kakariko-haus 5
```

Die Dateinamen und Strukturen wurden gegen die PAL-1.0-Metadaten des öffentlichen [OoT-Decomp-Projekts](https://github.com/zeldaret/oot) geprüft. Modell- und Texturdaten werden ausschließlich aus der gelieferten ROM gelesen.
