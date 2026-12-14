# Graggle beim Hexenhaus

Graggle steht auf der trockenen Plattform unterhalb des Hexenhauses im Südlichen Sumpf, mit Abstand zu den vorhandenen Figuren. Sein Modell stammt aus dem bereitgestellten Archiv von **Hell Inspector & Hawkodile**, bearbeitet von **BoyOHBoy**. Quelle, bearbeitbares Blender-Rig und Buildwerkzeuge liegen unter [tools/graggle](../../tools/graggle/).

Das Original mit 7.948 Dreiecken ist auf 1.214 native Dreiecke reduziert. Das eigene Sechs-Knochen-Rig bewegt Kopf, Oberkörper und Arme im Leerlauf und beim Reden. Das Modell nutzt Raumlicht, einen nativen Schatten und einen Kollisionszylinder. Das vollständige Actor-Overlay benötigt 49.904 Byte, eine Instanz 1.248 Byte.

[720p-MP4 direkt laden](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Graggle/Graggle-Im-Spiel-720p.mp4) · [Dialogbild](Graggle-Dialog.png) · [Standort](Graggle-Standort.png) · [Text mit ID](Dialog.json)

Die Aufnahme zeigt einen frischen nativen Lauf aus dem vorhandenen Waldeingang zum Hexenhaus, das komplette Gespräch mit vier Seiten und anschließend wieder freie Steuerung. Sie benutzt die normale Spielkamera und Controller-Eingaben. Bild: 960×720, H.264 Baseline/yuv420p, Ton: originaler Spielton als AAC. Keine freie Kamera und keine nachträglich hinzugefügte Musik. Die separate Modellkontrolle ist ausdrücklich ein Blender-Vorschaubild.

Die Text-ID ist `0x2F9E`. „Graggle“, „Graggle-Zeit“ und „gragglen“ verwenden die korrigierte Schreibweise. Er ist in beiden Sumpfzuständen platziert; der vorgegebene Dialog ist derselbe.

In der nativen Gesprächsprobe blieben mindestens 870.512 Byte Arena-Speicher frei; keine Allokationsfehler. Die Kollision verwendete höchstens 6.326 von 28.459 Knoten. Der Produktionsstand behält alle alten NPC-Profile, Musikdaten und Meldungen. 1.578 bestehende DMA-Dateien sind bytegleich; die ursprünglichen Actorlisten beider Sumpfzustände bleiben in der Erweiterung vollständig enthalten. Der neue BPS wurde auf die saubere PAL-Rev-1-ROM angewendet und ergibt exakt die gebaute ROM. Die gezielte Probe ersetzt keinen vollständigen Drei-Tage-Spieldurchlauf.

Aktualisierung: gesenkte Unterarme statt A-Pose. Die bisherige Spielaufnahme zeigt noch die frühere Haltung; die Modellkontrolle zeigt die neue Pose.
