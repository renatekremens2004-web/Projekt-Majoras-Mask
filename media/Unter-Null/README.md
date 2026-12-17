# Unter Null

Der Boden verschwindet im Schwarz. An den Wänden sieht man nur noch die roten Kanten der Felsplatten. Wenn Link stehen bleibt, verstummen seine Schritte. Über ihm bewegen sich die Augen weiter.

[Spielaufnahme herunterladen](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Unter-Null/Unter-Null-720p.mp4) · [Testpatch mit Südtor-Zugang](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Unter-Null/Unter-Null-Suedtor-PAL11.bps) · [Regulärer Gesamtpatch](../Spielstand-Aktuell/README.md)

![Link läuft auf dem Schachbrett zwischen roten Felskanten](Schlucht.png)

## Selbst erkunden

**Genau einen der beiden BPS-Patches** auf eine unveränderte europäische Majora’s-Mask-ROM in Revision 1 anwenden. Beide enthalten den bisherigen Projektstand einschließlich der Vogelspinne und ihrer Brut.

| Fassung | Wohin führt das Südtor von Unruh-Stadt? |
|---|---|
| [Testpatch](Unter-Null-Suedtor-PAL11.bps) | In die Schlucht. Als Mensch mit Schwert durch das Südtor gehen. Falls die Wache den Weg versperrt, zuerst mit ihr sprechen. |
| [Gesamtpatch](../Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps) | Wie bisher in die Termina-Ebene. Die Schlucht liegt bereits im Spiel. Der versteckte Noclip-Zugang kommt später. |

Zum Umschauen stehen bleiben, **C‑Oben** drücken und den Stick nach hinten ziehen. Die Augen schweben auf verschiedenen Höhen und folgen Link mit leichter Verzögerung. Wer umkehrt oder bis ans andere Ende läuft, kommt wieder in Unruh-Stadt an.

![Fünf Irisfarben in der normalen C-Oben-Kamera](Augen.png)

## Aufnahme und Tests

Die [MP4](Unter-Null-720p.mp4) zeigt einen durchgehenden Durchlauf in Mupen64Plus Next mit GLideN64. Der Teststart wählt den internen Eingang der Schlucht direkt im Gesamtpatch. Anschließend steuert ein Skript Link über reguläre Controller-Eingaben. Bild und Spielton stammen aus derselben Aufnahme. Ab Sekunde 5,4 wechselt die Kamera in die Egoperspektive. Es gibt keine zusätzliche Musikspur.

- [Blick in die Tiefe](Drahtgitter.png) · [Aufnahmeprotokoll](Rundgang.json) · [Geometrie und Augen](Szene.json)
- [Fünf Wegtests](Wege.json) mit beiden Varianten des Südtors, beiden Rückwegen und der seitlichen Wandkollision
- BPS-Prüfungen für den [Gesamtpatch](Pruefung-Gesamtpatch.json) und den [Südtor-Testpatch](Pruefung-Suedtor.json) · [Werkzeuge](../../tools/schlucht/README.md)

## Modellnachweis

[Low Poly Eyeball](https://sketchfab.com/3d-models/low-poly-eyeball-82ce133e9b8b4c26a11b48aea473299b) von [BurritoDog](https://sketchfab.com/burritodog), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Aus dem bereitgestellten GLB wurden die Vertexringe für zwei Detailstufen übernommen. Für die N64-Fassung wurden Achsen und Maßstab angepasst, Dreiecke reduziert, Glanzlichter und Schattierung ergänzt sowie Irisfarben, Schweben und Blickbewegungen animiert. Die Quelldatei bleibt privat.
