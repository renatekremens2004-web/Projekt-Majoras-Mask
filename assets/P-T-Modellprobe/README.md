# P & T in Termina – Modellprobe

Die beiden Figuren tragen Trainingsanzüge mit gestreiften Ärmeln und ihrem jeweiligen Buchstaben. P ist rot, T ist blau. Als Maßstab dient die vorhandene Joko-und-Klaas-Modellprobe. Die Maße beschreiben die überzeichneten Spielfiguren.

| Modell | Höhe | Breite mit Armen | Tiefe |
|---|---:|---:|---:|
| P | 1,08 | 0,43 | 0,22 |
| Klaas als Vergleich | 1,73 | 0,63 | 0,30 |
| T | 2,06 | 1,40 | 0,69 |

P ist knapp 38 Prozent kleiner als Klaas. Die kürzeren Beine und der im Verhältnis größere Kopf lassen die Brille auch aus der Entfernung erkennen. Bei T sind Bauch, Rücken, Beine, Hände und Arme verbreitert. An den Ellbogen bleibt Platz neben der Jacke.

## Dateien

- **P-und-T.glb** enthält beide Figuren mit eingebetteten Texturen für einen 3D-Viewer.
- **P-und-T.blend** enthält die zwei getrennten Figuren, alle Texturen, die Kamera und das Licht. Die Vertex-Gruppen behalten die Zuordnung des Projektmodells.
- **P-und-T.obj** benötigt die MTL-Datei und die PNGs aus demselben Verzeichnis.
- **Freisteller** enthält die beiden separat ausgeschnittenen Köpfe als transparente PNGs. Am rechten unteren Rand von T endet das Originalfoto.
- **N64** enthält je Figur eine statische F3DEX2-Displayliste samt Geometrie und Texturen. Die Vorschau zeigt Blender-Renderings. Es gibt noch keinen Schauplatz, keinen eingebauten Dialog und keinen ROM-Patch für diese Figuren.

## Foto und Zuordnung

Als Vorlage dient das [Terminbild auf dem Kanal von P & T Das Comedy Duo](https://www.tiktok.com/@pundtdascomedyduo/video/7704408315979255072). Im eingeblendeten Logo steht das P unter dem kleineren Mann links und das T unter dem größeren rechts. Auch das [Plakat ihrer Solo-Show in Monheim](https://kinomonheim.de/film/p-t-die-erste-grosse-solo-show) zeigt diese Reihenfolge. Die Zuordnung folgt der Anordnung im Logo und auf dem Plakat. Eine ausdrückliche Einzelbeschriftung der Personen konnte ich nicht belegen.

Für beide Gesichter wurden Fotopixel verwendet. Die Vorlage war horizontal gestaucht. Nach Entzerrung, Drehung und Zuschnitt wurden die Konturen freigestellt. Nur die Textur für Ts 3D-Modell verwendet am angeschnittenen Kiefer einen gespiegelten Streifen seiner anderen Gesichtshälfte. Die Rückseiten nutzen Haar- und Hautausschnitte desselben Fotos. Die Profilformen stammen aus der angepassten Projektgeometrie. Die Gesichter wurden ohne Bildgenerator verarbeitet. Die 64 × 64 Pixel großen Texturen verwenden 32 Stufen pro Farbkanal. Das vollständige Originalbild ist nicht enthalten. Die Bildrechte liegen bei den jeweiligen Rechteinhabern. Eine Freigabe zur Weiterverwertung ist nicht dokumentiert.

## Wie P & T auftreten

Das Duo beschreibt seine Arbeit als [Stand-up-Comedy mit einem Augenzwinkern](https://www.podcast.de/podcast/3294074/p-und-t-das-comedy-duo). In [„Das neue Auto“](https://www.tiktok.com/@pundtdascomedyduo/video/7440134087270190358) hakt der Gesprächspartner sofort bei einem Namen nach. Aus dem Wort „Kiste“ wird ein Missverständnis. Im [Bühnenausschnitt über Verkehrsmittel](https://www.tiktok.com/@pundtdascomedyduo/video/7719939721925004546) wird aus einer Frage nach der Urlaubsfahrt ein langer Umweg über Bahnansagen. Die beiden sprechen umgangssprachlich, wiederholen einzelne Wörter und lassen sich Zeit mit der Pointe.

[„Kennt jeder“](https://kennt-jeder.blogs.audiorella.com/22-new-episode) nennt ihre Langsamkeit ein Markenzeichen und beschreibt die geteilten Reaktionen darauf. Im [Interview über die Kritik von Felix Lobrecht](https://www.tiktok.com/@kenntjeder.podcast/video/7597364729526504726) nehmen die beiden die Kritik gelassen und verweisen auf die Zuschauer, denen ihr Stil gefällt.

### Eigene Dialogidee für Unruhstadt

> **P**  Du, ich hab der Wache gesagt, ich komm morgen wieder.<br>
> **T**  Morgen?<br>
> **P**  Ja, morgen.<br>
> **T**  Wann haste ihr das denn gesagt?<br>
> **P**  Am dritten Tag.<br>
> **T**  Und?<br>
> **P**  Jetzt ist wieder der erste. Jetzt behauptet die, wir hätten uns noch nie gesehen.

Der Dialog ist ein neuer Entwurf für den Hack. Er ist in keiner Spieldatei hinterlegt.

## N64-Einbindung

Die Ausgangsmodelle haben je 377 Punkte und 712 Dreiecke. Für den N64-Export teilt das Werkzeug die Dreiecke an den Grenzen der 32 × 32 großen RGBA16-Kacheln. Dadurch enthalten die N64-Daten mehr Dreiecke als die Ausgangsmodelle. Die Dateien in `N64` jeweils einzeln an Segment 0x0B binden und mit geladener Modelview-Matrix und Szenenlicht aufrufen. `modelle.json` nennt die segmentierte Startadresse und den Maßstab 1/16. Joko entspricht bei dieser Umrechnung 65 Spieleinheiten. Die Konvertierung prüft Adressbereiche, Texturkoordinaten, Vertex-Cache und Höhe. Ein Test im Spiel steht aus.
