# Layton: Dialoge, Zylinder und Oma-Treffertest

Alle vier gewünschten Dialoge sind eingebaut. Die Zeitfrage lautet: „Was geschieht, wenn dir die Zeit davonläuft?“ Offensichtliche Schreibfehler sind korrigiert. Seiten enden an Satzgrenzen oder, bei einem zu langen Satz, an einer Kommagrenze. Eine abgeschlossene Vorstellung setzt die bisher unbenutzte WEEKEVENTREG_99_20; danach kommt innerhalb des Zyklus die Nachfrage. Die dreißig Token haben Vorrang und starten die normale Gegenstandsübergabe. Nach Erhalt folgt der gewünschte Zylinder-Spruch. Es wurde keine zusätzliche Flamingo-Zeile ergänzt.

Der vorhandene Hut ist um 10 Prozent verkleinert und am Ansatz 120 lokale Modelleinheiten tiefer gesetzt. Die native Bindung an Links Kopf bleibt erhalten. Das eigene Inventar-/C-Knopf-Icon wird erneut aus dem gelieferten 3D-Hut mit seiner Originaltextur gerendert, diesmal heller für die Lesbarkeit im kleinen Format, und im bestehenden Wahrheitsmasken-Slot 0x36 installiert. Wahrheitsmasken-Funktion und Guide-Hooks bleiben erhalten.

## Native Tests

Die Layton-MP4 zeigt drei getrennte vorbereitete Spielstände nacheinander: (1) Vorstellung und Nachfrage bei 25 Token, (2) Belohnung bei 30 Token, (3) Nach-Erhalt-Dialog und getragener Zylinder mit Bewegung. Bild und Ton stammen direkt aus dem Emulator. Es ist kein vollständiger Durchlauf aller dreißig Skulltulas. Die native Geschenksequenz schreibt den Gegenstand tatsächlich ins Inventar. Keine fehlgeschlagenen Arena-Allokationen; mindestens 980.592 Byte freie Arena.

Die **Alte-Damen-Maske aus Test25**, nicht die Krabbelminenfrau, steckt weiterhin im kumulativen Build. Ihre Objektbank ist gegenüber Test25 bytegleich. Der Spieler-Overlay ist gegenüber der Ingo-V4-Baseline bytegleich geblieben.

Für die Oma-Prüfung wurde ausschließlich in einer separaten Test-ROM eine originale große Skulltula (En_St) in den ersten Raum gesetzt. Die Maske wird per C-Knopf normal angelegt; danach nähert sich der Spieler. Der Schaden entsteht durch echte native Kollision, ohne injiziertes Trefferbit oder vorgegebenen Rückstoß. Ergebnis: Gesundheit 256→248 (halbes Herz), 76 Einheiten horizontaler Rückstoß, Landung, Maske weiter angelegt, anschließend 40,19 Einheiten Bewegung durch normale Steuerung. Mindestens 923.376 Byte freie Arena; keine Arena-Fehler. Die Oma bleibt als zusammenhängendes Modell sichtbar. Das große Kostüm kann beim anschließenden Zurücklaufen sehr nah in die normale Kamera geraten; das ist am Ende der vollständigen Testaufnahme sichtbar. Es wurde für diesen Test keine neue Oma-Animation erfunden oder die Kamera ersetzt.

## Download

- `Layton-Dialog-und-Zylinder-720p.mp4`: drei native Layton-Testfälle, 960×720 mit Spielton.
- `Oma-Skulltula-Treffertest-720p.mp4`: vollständige native Treffer-/Landungs-/Weiterlaufprobe, mit Spielton.
- `Zylinder-im-Spiel.png`, `Zylinder-Icon.png`, `Oma-Treffer.png`, `Oma-nach-Landung.png`.
- `Layton-Dialog-Zylinder-V2-PAL11.bps`: kumulativer Patch für die saubere europäische Rev.1-ROM, nicht auf eine bereits gepatchte ROM anwenden.

Der Patch wurde erneut angewendet und ergibt bytegenau das Ziel. Gegenüber Ingo V4 ändern sich ausschließlich die acht in preservation.json genannten DMA-Dateien. Alle anderen logischen Dateien – darunter die bisherigen Verwandlungen, Uhri, Ingo, Musik und Räume – bleiben bytegleich. Die zusätzlich gesetzte Test-Skulltula ist nicht im Release-Patch enthalten.

Reproduktion: `refine_quest.py BASE OUTPUT`, `blender -b -P render_icon.py -- HAT_SOURCE ICON_PNG`, `fit_revision.py OUTPUT/test.z64 ICON_PNG FINAL_ROM`. Die drei Programme liegen unter `tools/layton`. Native Test- und Fixture-Quellen liegen dort ebenfalls. Keine Original-ROM wird veröffentlicht.

Korrektur zur damaligen Flag-Wahl: 99_20 war bereits von Joko/Klaas belegt. Ab Pikmin-Items ist Laytons Begrüßung auf 99_10 getrennt; die bisherigen Questbits werden erhalten. Die oben beschriebenen V2-Tests stammen noch von der damaligen Fassung.
