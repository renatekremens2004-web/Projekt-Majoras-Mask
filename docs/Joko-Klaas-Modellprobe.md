# Joko und Klaas im GoldenEye-Smoking

Zwei texturierte Modellproben auf Grundlage des bereitgestellten GoldenEye-Bond-OBJ. Smoking, Hände und Körpergeometrie wurden übernommen. Die Figuren wurden jeweils gleichmäßig skaliert: Arbeitsmaß 1,90 für Joko und 1,73 für Klaas. Klaas ist damit rund neun Prozent kleiner. Diese Werte beschreiben die Modellskalierung.

[Größenvergleich](../media/Joko-Klaas-Groessenvergleich.png) · [Dreiviertelansicht](../media/Joko-Klaas-Dreiviertel.png) · [Jokos Kopf](../media/Joko-Kopf-Modellprobe.png) · [Klaas' Kopf](../media/Klaas-Kopf-Modellprobe.png)

[Modelle, Bilder und MP4 direkt als ZIP](../media/Joko-Klaas-Modellprobe.zip)

Die Vorschaubilder und der kurze Kameraschwenk sind echte Blender-Renderings der enthaltenen Modelle. Sie sind keine Spielaufnahmen. Die ROM wurde für diese Modellprobe nicht verändert; es wurde noch kein Auftrittsort festgelegt.

Die Kopftexturvorlagen wurden mit Bildbearbeitung durch das Bildmodell aus den gelieferten Porträts vorbereitet, anschließend zugeschnitten, farblich reduziert und auf das vorhandene Kopfmesh projiziert. Für Joko wurde das große Brillenporträt verwendet, für Klaas das große Porträt mit Vollbart. Rückseiten verwenden Haar- und Hauttexturen. Profilansichten beruhen auf der vorhandenen Bond-Kopfform und der Projektion der Frontalbilder; echte Profilaufnahmen wurden nicht geliefert.

Jede Figur hat weiterhin 377 Modellpunkte und 712 Dreiecke. Die Kopftexturen sind 64×64 Pixel groß und auf RGB5-Farbstufen reduziert. Für den späteren N64-Import müssen diese Texturen in passende TMEM-Kacheln zerlegt oder entsprechend palettiert werden. Die N64-Texturkonvertierung, ein kompatibles Skelett und ein Ingame-Test stehen noch aus. Der originale OBJ-Export enthält kein Skelett; die Probe behält seine stehende Pose bei. Die Kopfoberflächen verwenden glatte Normalen, der Körper seine ursprüngliche Geometrie und UV-Zuordnung.

Die Blender-Datei enthält beide Figuren als getrennte Objekte mit eingebetteten Texturen. Der OBJ-Export enthält beide Objekte samt MTL und den benötigten PNGs. Für einen OBJ-Import die Dateien zusammen in einem Ordner lassen.

Geprüft wurden Polygonzahl, tatsächliche Höhen in Blender sowie die vollständigen Texturverweise des OBJ-Exports. Die Entstehungsskripte und Eingaben liegen unter `assets/Joko-Klaas-Modellprobe/Quellen`; ihre Pfade beziehen sich auf den Arbeitsbereich dieser Sitzung.
