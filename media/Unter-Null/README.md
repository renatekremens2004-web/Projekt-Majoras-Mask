# Unter Null

Ran und Romani stehen am Rand des Wegs. Hinter ihnen wartet der Maskenhändler. Joko und Klaas strecken die Arme aus. Niemand bewegt sich. Erst hinter den beiden sieht Link, wer da noch steht.

[Spielaufnahme herunterladen](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Unter-Null/Unter-Null-720p.mp4) · [Nur das Finale](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Unter-Null/Unter-Null-Finale-720p.mp4) · [„The Place“ als MP3](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Unter-Null/The-Place-MM.mp3) · [Testpatch mit Südtor-Zugang](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Unter-Null/Unter-Null-Suedtor-PAL11.bps) · [Regulärer Gesamtpatch](../Spielstand-Aktuell/README.md)

![Link läuft auf dem Schachbrett zwischen roten Felskanten](Schlucht.png)

## Selbst erkunden

**Genau einen der beiden BPS-Patches** auf eine unveränderte europäische Majora’s-Mask-ROM in Revision 1 anwenden. Beide enthalten den bisherigen Projektstand einschließlich der Vogelspinne und ihrer Brut.

| Fassung | Wohin führt das Südtor von Unruh-Stadt? |
|---|---|
| [Testpatch](Unter-Null-Suedtor-PAL11.bps) | In die Schlucht. Als Mensch mit Schwert durch das Südtor gehen. Falls die Wache den Weg versperrt, zuerst mit ihr sprechen. |
| [Gesamtpatch](../Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps) | Wie bisher in die Termina-Ebene. Die Schlucht liegt bereits im Spiel. Der versteckte Noclip-Zugang kommt später. |

Die Spielsprache für Tayas Dialog auf **Deutsch** stellen. Zum Umschauen stehen bleiben, **C‑Oben** drücken und den Stick nach hinten ziehen. Die 30 Augen mit fünf Irisfarben folgen Link mit leichter Verzögerung.

![Augen über der Schlucht in der normalen C-Oben-Kamera](Augen.png)

Zurück in der normalen Ansicht an [Joko und Klaas](Joko-Klaas.png) vorbeigehen. Die Textfenster mit **A** bestätigen. Wer umkehrt oder länger wartet, löst die Szene ebenfalls aus.

<details>
<summary>Was am Ende passiert</summary>

Vor Link stehen [Mr. Incredible, sein eigenes Abbild, Knofensa und Thaddäus](Vier.png). Taya hört alle vier mit ihrer eigenen Stimme antworten. Nach dem letzten Textfenster streift Master Hand durchs Bild. Die Musik reißt ab. Dann [greift die Hand direkt vor die Kamera](Hand.png), zieht die Finger zur Faust und schlägt auf Link ein. Blut spritzt über den Boden und die Herzen leeren sich. Nach der Schwarzblende steht Link mit seiner vorherigen Gesundheit wieder in Süd-Unruh-Stadt. Die Szene überspringt das Game-over-Menü.

</details>

## Spielaufnahme und Musik

Die [53,5 Sekunden lange MP4](Unter-Null-720p.mp4) zeigt den Gesamtpatch in Mupen64Plus Next mit GLideN64. Der Teststart wählt den Eingang der Schlucht direkt. Ab dann steuert ein Skript Link über reguläre Controller-Eingaben. Bild und Ton stammen aus demselben Durchlauf bis zur Rückkehr in die Stadt.

Die [Hörfassung von „The Place“](The-Place-MM.mp3) aus EarthBound enthält beide Stimmen der bereitgestellten MIDI. Die 416 Noteneinsätze, die bewegte Stereoposition und die Lautstärkeverläufe wurden mit Klängen aus Majora’s Mask umgesetzt.

- [Aufnahmeprotokoll](Rundgang.json) · [Szene](Szene.json) · [Drahtgitter](Drahtgitter.png)
- [Fünf Wegtests](Wege.json) mit beiden Varianten des Südtors, Umkehren, Warten und einem vollständigen Hin- und Rückweg
- BPS-Prüfungen für den [Gesamtpatch](Pruefung-Gesamtpatch.json) und den [Südtor-Testpatch](Pruefung-Suedtor.json) · [Werkzeuge](../../tools/schlucht/README.md)

## Modellnachweis

[Low Poly Eyeball](https://sketchfab.com/3d-models/low-poly-eyeball-82ce133e9b8b4c26a11b48aea473299b) von [BurritoDog](https://sketchfab.com/burritodog), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Aus dem bereitgestellten GLB wurden die Vertexringe für zwei Detailstufen übernommen. Für die N64-Fassung wurden Achsen und Maßstab angepasst, Dreiecke reduziert, Glanzlichter und Schattierung ergänzt sowie Irisfarben, Schweben und Blickbewegungen animiert. Die Quelldatei bleibt privat.

Ran und die drei Verwandlungen verwenden dieselben Modelle wie im übrigen Hack. Die Hand nutzt die Gelenke und Gewichtungen des bereitgestellten FBX-Modells. Die Finger öffnen und schließen sich zeitversetzt. Beim Aufprall federn die Fingerkuppen einzeln nach.
