# P & T nachbauen

Ausgangspunkt sind die mit dem Projekt bereitgestellten Dateien unter `assets/Joko-Klaas-Modellprobe` und `tools/joko-klaas`. Für neue 3D-Exporte reichen die vorhandenen Texturen aus. Geprüft mit Blender 4.3.2, ImageMagick 7.1.1, Python 3 und Pillow.

```sh
bash tools/p-t/outfits.sh
blender -b -t 4 --python-exit-code 1 -P tools/p-t/modelle.py
blender -b -t 1 --python-exit-code 1 -P tools/p-t/check.py
python3 tools/p-t/n64.py
bash tools/p-t/paket.sh
```

Der optionale erste Schritt für neue Freisteller setzt die [Coverdatei des Duos](https://www.tiktok.com/@pundtdascomedyduo/video/7704408315979255072) als lokales JPEG mit 540 × 960 Pixeln voraus. Das Skript arbeitet mit festen Koordinaten. SHA-256 der verwendeten Vorlage ist `6be236fd4a3e2667f0d5c6eabeadad61c214fd5594de5208b4315266eba086c6`.

```sh
mkdir -p assets/P-T-Modellprobe
arbeitsordner="$(mktemp -d)"
bash tools/p-t/foto.sh /pfad/zum/terminbild.jpg "$arbeitsordner"
```

Die manuell gesetzten Masken in `foto.sh` folgen der Bildkontur. Der Kieferrand von T wird nur für die 3D-Textur von der anderen Seite übernommen. Die Blender-Datei wird vor dem Hinzufügen der Klaas-Referenz gespeichert. Das Modell von Klaas bleibt unverändert. Die Dateien in `N64` enthalten statische Geometrie und verwenden die Zeichenzustände des vorhandenen Joko-und-Klaas-Exports.
