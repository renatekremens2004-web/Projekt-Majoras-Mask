# Sitzende Visitors bei Cremias Verfolgung

`build.py` ändert ausschließlich die zwanzig vorberechneten Posen der vorhandenen Visitor-Knochen im bereits installierten Farmer-Overlay. Die Geometrie, Texturen, ausführbaren Routinen und Daten der nativen Tiere bleiben erhalten. Die Beckenposition wird auf den nativen Sattelanker ausgerichtet; die Oberschenkel liegen gespreizt über dem Rücken, die Knie sind gebeugt und die Unterschenkel hängen seitlich. Die Ellenbogen sind zu den Zügeln hin angewinkelt. Eine kleine Oberkörper- und Kopfbewegung bleibt erhalten.

```sh
python tools/visitor-riders/build.py aktueller-stand.z64 build/visitor-riders
```

Ausgangslayout ist die Farmer-Erweiterung aus Commit `099c230`; der Patch ist datenbasiert und kann auch nach weiteren Änderungen an anderen Overlays angewendet werden. Die ROM selbst wird nicht mitgeliefert.

`native_probe.c` führt die originale Kutschenverfolgung mit beiden Angreifern aus. `native_side_probe.c` zeigt zusätzlich eine ausdrücklich pausierte Inspektionsansicht: Nach dem normalen Start der Verfolgung werden die Schauspieler für die Seitenansicht angehalten und die Testkamera versetzt. Links Ego-Arme und der Karren werden nur in dieser Inspektionsansicht ausgeblendet, damit sie die seitliche Kamera nicht verdecken. Diese Inspektionskamera und das Anhalten werden nicht in die Produktions-ROM eingebaut. Die Videoaufnahme aus Spielersicht kommt aus dem normalen Testtreiber.
