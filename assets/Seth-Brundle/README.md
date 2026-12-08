# Seth Brundle — erste Modellfassung

Vorhandener GoldenEye-Smokingkörper in Grau, mit einem an das gelieferte Foto angepaßten Kopf. Es wurden keine Ersatzmodelle oder neuen Bildinhalte generiert. Die Ansichten sind Blender-Modellvorschauen. Der Charakter ist noch nicht in die ROM eingebaut und hat noch keinen Standort oder Tagesablauf.

## Dateien

- `Modell/Seth-Brundle.blend`: bearbeitbarer Charakter, gepackte Texturen, hierarchisches Rig und zwei wählbare Aktionen: „GoldenEye — ruhig stehen“ und „GoldenEye — laufen“.
- `Modell/Seth-Brundle.obj` und `.mtl`: statisches Modell mit Texturen. OBJ enthält technisch kein Rig; zum Animieren die Blend-Datei öffnen.
- `Modell/Brundle-Fotovorlage.png`: unveränderte, vom Nutzer als ZIP gelieferte Vorlage.
- `Modell/provenance.json`: Quellen, Prüfsummen und Umfang der Änderungen.
- `Modell/rig-verification.json`: sechs Prüfposen; maximale Abweichung des Blender-Rigs von den übernommenen GoldenEye-Matrizen etwa 0,0083 mm.

## Herkunft und Anpassung

Das Modell stammt aus `assets/Joko-Klaas-Modellprobe/Quellen/Bond/N64-GoldenEye007-Bond-Tuxedo.obj`. Es behält seine 377 Vertices und 712 Dreiecke. Die Körpergeometrie und ihre UVs bleiben erhalten; nur die vorhandenen Kopfvertices werden für Haarvolumen und Hinterkopf angepaßt. Die dunklen Stofftexel des Originals werden grau getönt. Hemd, Schuhe und Hände behalten die ursprünglichen Texturen.

Das Gesicht wird über manuell gesetzte Augen-/Nasen-/Mund-/Kinnzuordnungen auf die vorhandene Kopfgeometrie projiziert. Ein manuell gesetzter Ausschnitt entfernt Hemd und Jacke aus der Fototextur. Randpadding kopiert benachbarte Pixel des gelieferten Kopfes; Seiten und Hinterkopf verwenden einen Ausschnitt seines sichtbaren Haares. Es gibt keine generierten Rückansichten. Die begrenzte Dreiviertel-Fotovorlage und die ursprüngliche Kopfgeometrie begrenzen die Genauigkeit des Profils.

Die Kopftextur mißt 64 × 128 Pixel. Die Vorschau verwendet diese Textur direkt. Das Rig übernimmt die Hierarchie und Bewegungen aus der bereits gelieferten GoldenEye-USA-ROM; 15 räumliche Gelenke und fünf zusätzliche Nahthelfer sind als 20 deformierende Blender-Bones angelegt. Die Root-Translation ist in den Bewegungsmatrizen enthalten.

## Erneut bauen

Vom Repository-Hauptverzeichnis aus, mit Python/Pillow/NumPy/SciPy und Blender:

```bash
python3 tools/seth-brundle/build.py assets/Seth-Brundle/Modell/Brundle-Fotovorlage.png
blender --background --python tools/seth-brundle/blender.py -- "$PWD/assets/Seth-Brundle/Modell" /tmp/seth-brundle-ansichten
```

Die bereits konvertierten Bind- und Bewegungsdaten liegen bei. Die ursprüngliche ROM-Extraktion liegt unter `tools/joko-klaas/extract_goldeneye.py` und erwartet die vom Nutzer gelieferte GoldenEye-USA-ROM, keine heruntergeladene ROM.
