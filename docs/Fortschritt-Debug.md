# Fortschritt-Debug für Majora’s Merz

Einen eigenen Debug-Spielstand öffnen. Während des Spiels die Schultertasten halten und eine Richtung auf dem N64-Steuerkreuz antippen. Jeder Debug-Sprung ersetzt Inventar, Herzen, Munition und Liederauswahl durch das Profil des Ziels. Normale Türen und Raumwechsel behalten das erspielte Inventar bei.

| Steuerkreuz | L | L + R | L + Z |
|---|---|---|---|
| Oben | Dämmerwaldtempel | Odolwa | Süd-Unruhstadt |
| Rechts | Pic-Hibernia-Tempel | Goht | Romani-Ranch |
| Unten | Schädelbuchttempel | Gyorg | Tiefenkammer |
| Links | Felsenturmtempel | Twinmold | Majora |

Die Tempelprofile entsprechen der Ankunft. Das jeweilige Bossspiel setzt den Tempelgegenstand voraus. Die Herzanzahl ist ein Richtwert für einen normalen Spielverlauf. Die Debug-Sprünge lassen den laufenden Dreitageszyklus und seine Questereignisse bestehen.

## Uhrzeit und Ausrüstung in V2

Für die Uhrzeit **L + R + Z** halten und das Steuerkreuz einmal antippen. Rechts stellt die Uhr eine Stunde vor, links eine Stunde zurück. Oben stellt sie sechs Stunden vor, unten sechs Stunden zurück. Das funktioniert im Spiel außerhalb des Pausenmenüs.

| Ziel | Herzen | Besonderheit beim Debug-Sprung |
|---|---:|---|
| Süd-Unruhstadt | 3 | Frühes Stadtprofil |
| Dämmerwaldtempel / Odolwa | 4 | Bogen beim Boss |
| Pic-Hibernia-Tempel / Goht | 7 | Feuerpfeile beim Boss |
| Schädelbuchttempel / Gyorg | 10 | Thaddäus-Form, Eispfeile beim Boss |
| Romani-Ranch / Tiefenkammer | 10 | Ausrüstung der Schädelbucht-Phase |
| Felsenturmtempel / Twinmold | 14 | Lichtpfeile und Riesenmaske beim Boss |
| Majora | 20 | Alle 24 Masken einschließlich Ark, sechs Flaschen |

Die Profile enthalten auch Nebenquest-Belohnungen. Bei Tauschgegenständen, die sich einen Inventarplatz teilen, wählt das Profil einen zum Fortschritt passenden Gegenstand.

[Fortschritt-Debug V2 für die europäische Rev 1 (BPS)](../patches/Majoras-Merz-Fortschritt-DEBUG-V2.bps)

[Odolwas Explosion mit Spielton (MP4 im ZIP)](../media/Odolwa-Debug-V2-MP4.zip). Für diese kurze Emulatoraufnahme wurde die Todessequenz im laufenden Kampf ausgelöst.

## Bewegungen für die Podracer

[Podracer-Animationen für Fortschritt-Debug V2 (BPS)](../patches/Podracer-Animationen-DEBUG-V2.bps) wird auf die **bereits gepatchte Fortschritt-Debug-V2-ROM** angewendet. Deren SHA-256 lautet `1df253b87991875470f061fe99ab56304454aa0e59c4c619fe1a1457be405ec3`.

Die drei Fahrer haben eigene Stand- und Gesprächsbewegungen. Aldar Beedo bewegt Kopf und Hals, Mawhonic nickt, und Gasgano gestikuliert mit seinen Armen. Bei knappem Platz im Grafikpuffer verwendet das Spiel die normale Standpose.
