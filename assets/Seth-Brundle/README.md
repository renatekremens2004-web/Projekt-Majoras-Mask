# Seth Brundle — überarbeitete Modellfassung

Vorhandener GoldenEye-Smokingkörper in Grau, mit einem an das gelieferte Foto angepaßten Kopf. Die zweite Fassung rundet die bisher kantige Haarsilhouette ab, verfeinert Kiefer und Nase und beseitigt die getrennte Gesichts-/Haarmaterialkante. Es wurden keine Ersatzmodelle oder neuen Bildinhalte generiert. Die Ansichten sind Blender-Modellvorschauen. Der Charakter ist noch nicht in die ROM eingebaut und hat noch keinen Standort oder Tagesablauf.

## Dateien

- `Modell/Seth-Brundle.blend`: bearbeitbarer Charakter, gepackte Texturen, hierarchisches Rig und zwei wählbare Aktionen: „GoldenEye — ruhig stehen“ und „GoldenEye — laufen“.
- `Modell/Seth-Brundle.obj` und `.mtl`: statisches Modell mit Texturen. OBJ enthält technisch kein Rig; zum Animieren die Blend-Datei öffnen.
- `Modell/Brundle-Fotovorlage.png`: unveränderte, vom Nutzer als ZIP gelieferte Vorlage.
- `Modell/provenance.json`: Quellen, Prüfsummen und Umfang der Änderungen.
- `Modell/rig-verification.json`: sechs Prüfposen; maximale Abweichung des Blender-Rigs von den übernommenen GoldenEye-Matrizen etwa 0,0083 mm.

## Herkunft und Anpassung

Das Modell stammt aus `assets/Joko-Klaas-Modellprobe/Quellen/Bond/N64-GoldenEye007-Bond-Tuxedo.obj`. Die Quelle hat 377 Vertices und 712 Dreiecke. Nur ihre 209 Kopfdreiecke werden durch einen Loop-Unterteilungsschritt verfeinert. Die 320 zusätzlichen Punkte stammen aus den vorhandenen Kopfkanten und benachbarten Flächen; ein neues Kopfmodell oder eine Ersatzform wird nicht eingesetzt. Die zweite Fassung hat insgesamt **697 Vertices und 1339 Dreiecke**. Die Körpergeometrie und ihre UVs bleiben erhalten. Die dunklen Stofftexel des Originals werden grau getönt. Hemd, Schuhe und Hände behalten die ursprünglichen Texturen.

Das Gesicht wird über manuell gesetzte Augen-/Nasen-/Mund-/Kinnzuordnungen auf die angepaßte Kopfgeometrie projiziert. Die obere Haarkontur wird teilweise an die gemessene Silhouette des Fotos angepaßt; die gerundete unterteilte Oberfläche bleibt dabei erhalten. Ein manuell gesetzter Ausschnitt entfernt Hemd und Jacke aus der Fototextur. Vier Pixel Randbeschnitt vor dem Padding entfernen den dünnen hellen Freistellsaum. Seiten und Hinterkopf verwenden einen inneren Ausschnitt seines sichtbaren Haares, ohne das im Foto enthaltene blaue Randlicht auf den ganzen Hinterkopf zu ziehen. Diese Fotopixel werden mit weichen Übergängen in einen gemeinsamen zylindrischen Kopfatlas gebacken. Randpadding kopiert benachbarte belegte Pixel. Eine weich auslaufende Helligkeitskorrektur dämpft das im Foto bereits enthaltene helle Licht auf den Haaren. Es gibt keine generierten Rückansichten. Die begrenzte Dreiviertel-Fotovorlage und die ursprüngliche Kopfgeometrie begrenzen die Genauigkeit des Profils.

Der gemeinsame Kopfatlas mißt **256 × 256 Pixel**. Die Vorschau verwendet diesen Atlas direkt mit linearer Texturfilterung und geglätteten Kopfnormalen; die Rundung der Silhouette stammt aus der geänderten Geometrie. Die ursprünglichen, getrennten Bildausschnitte liegen zur Nachvollziehbarkeit ebenfalls bei, werden im Modell aber nicht mehr als getrennte Kopfmaterialien eingesetzt. Der native N64-Materialexport und dessen Texturaufteilung sind noch nicht Bestandteil dieser Modellprobe.

Das Rig übernimmt die Hierarchie und Bewegungen aus der bereits gelieferten GoldenEye-USA-ROM; 15 räumliche Gelenke und fünf zusätzliche Nahthelfer sind als 20 deformierende Blender-Bones angelegt. Die Root-Translation ist in den Bewegungsmatrizen enthalten. Alle verfeinerten Kopfpunkte gehören weiterhin zum ursprünglichen Kopf-Bone.

## Erneut bauen

Vom Repository-Hauptverzeichnis aus, mit Python/Pillow/NumPy/SciPy und Blender:

```bash
python3 tools/seth-brundle/build.py assets/Seth-Brundle/Modell/Brundle-Fotovorlage.png
blender --background --python tools/seth-brundle/blender.py -- "$PWD/assets/Seth-Brundle/Modell" /tmp/seth-brundle-ansichten
```

Die bereits konvertierten Bind- und Bewegungsdaten liegen bei. Die ursprüngliche ROM-Extraktion liegt unter `tools/joko-klaas/extract_goldeneye.py` und erwartet die vom Nutzer gelieferte GoldenEye-USA-ROM, keine heruntergeladene ROM.
