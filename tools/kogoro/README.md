# Kogoro Mori: Originalmodell im nativen MM-Actor

Quelle ist `npc102_std.upl` mit `102_t01.tm2` aus der bereitgestellten PS2-Fassung
von **Meitantei Conan – Daiei Teikoku no Isan (Japan)**. Kein Ersatzmodell.

## Bauen

Python 3 mit NumPy, Pillow und SciPy. Die vorhandenen Build-Werkzeuge im Repository
werden mitverwendet. Das komplette Spielarchiv/ISO wird nicht in Git gespeichert.

```sh
python3 tools/kogoro/extract.py /pfad/Conan.iso /tmp/kogoro-source
python3 tools/kogoro/build.py \
  /pfad/Jabu-Jabu-Mund-und-Magen.z64 \
  /tmp/kogoro-source \
  /pfad/MM-PAL-Rev1.z64 \
  patches/Jabu-Jabu-Mund-und-Magen-PAL11.bps \
  /tmp/kogoro-build
```

Die Eingabe-ROM ist der vorherige kumulative Stand mit restauriertem Jabu-Mund
(SHA256 `07046bfc6ef465aa8f59b113a18471675237d1cfc87db3093c8c917bdce68f6a`).
Der neue BPS-Patch gilt wieder für die **saubere europäische MM-ROM, Revision 1**.

Optional kann `upl.py <npc102_std.upl> <Ausgabeordner>` ein prüfbares OBJ mit
Originaltextur ausgeben. Blender wird für den nativen Build nicht benötigt.

## Reparatur

- Alle 3.697 Originaldreiecke werden eingelesen; keine Decimation des Gesichts.
  Die vorherige Reduktion hatte Augen- und Mundflächen beschädigt.
- Die UV-Koordinaten stehen am Ende der variabel langen PS2-Vertexrecords.
  Die dazwischenliegenden Werte sind Gelenkgewichte. Die V-Achse wird korrekt
  in Bildkoordinaten umgesetzt.
- Unbenutztes Grün im Texturatlas wird vor dem Downsampling mit angrenzenden
  Originaltexeln aufgefüllt. Dadurch entstehen keine grünen Filterränder.
- Quellgewichte werden auf passende MM-Gelenke übertragen und für das native
  FlexSkeleton auf ein Gelenk pro Vertex reduziert. Schultern, Hüfte und
  Segmentlängen stammen aus Kogoros Quellskelett, einheitlich auf 68 Spieleinheiten
  Standhöhe skaliert. Armachsen sind gegenüber Rumpf/Kopf entsprechend gedreht.
- Die Bewegungen stammen weiterhin aus dem nativen Actor. Sitzwinkel und
  Wurzelhöhe werden an Kogoros Beinlängen angepasst. Blickverfolgung bleibt erhalten.
- Geometrie und Texturen liegen im Actor-Overlay, nicht im begrenzten Raum-
  Objektpuffer. Der kleine Objektblock enthält Skelett und Animationen.

Die Texturaufteilung erzeugt 4.719 native Dreiecke, einschließlich notwendiger
Schnitte an Kachelgrenzen. Das Modellpaket belegt 160.984 Bytes; der Objektblock
42.436 Bytes. Die verworfene reduzierte Fassung belegte mehr Speicher.

En_Ah (Actor `0x253`) behält Tagesplan, Interaktion und Nachrichtenlogik.
Die deutsche Textbank ersetzt die drei kontextbezogenen Mutter-Verweise
(`0x28A6`, `0x28F3`, `0x28F6`) durch „Kogoro Mori“.

Siehe [native-validation.md](native-validation.md) für Prüfumfang und Aufnahme.
