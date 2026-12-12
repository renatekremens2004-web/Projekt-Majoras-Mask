# Pikmin tragen Rubine und Herzen

In jeder der vier Gruppen trägt gelegentlich ein Pikmin einen kleinen originalen MM-Gegenstand: grüne oder blaue Rubine bzw. ein normales Heilherz. Die Ladung erscheint nach einer kurzen Wartezeit von etwa vier bis acht Sekunden. Der Träger hält die Arme nach vorne und läuft mit seiner Ladung weiter. Link kann sie aus der Nähe ganz normal einsammeln; danach läuft der Pikmin ohne Ladung weiter. Eine Ladung je Gruppe und Raumbesuch, ohne wiederholtes Nachspawnen im selben Besuch.

Die Gegenstände sind echte EnItem00-Actors. Der native Code übernimmt Rubinenwert, Heilung, Inventargrenzen, Abholanimation und Sound. Die Figuren bleiben klein; die Ladung ist passend verkleinert. Herzen verwenden den originalen Drop-Sprite aus dem ohnehin geladenen gameplay_keep, keine zusätzliche Herz-Objektbank. Die Ladung wird bei Raumwechseln mit ihrem Träger aufgeräumt. Höchstens ein zusätzlicher Gegenstand pro Gruppe ist aktiv.

Die Rigs enthalten jetzt zusätzlich CarryWalk-Animationen für alle drei Farben: acht Knochen und jeweils 32 Frames für normales Laufen und Tragen. Die aktualisierten Blender-/GLB-Dateien liegen unter assets/Pikmin; das GLB enthält sechs Animationen.

## Download

- [MP4 mit Spielton, 720p](Pikmin-Items-720p.mp4): drei getrennte vorbereitete Raumtests mit unveränderter Gegnerbesetzung. Das Einsammeln erfolgt über normale Controllerbewegung, ohne injizierte Belohnung.
- [Aktueller kumulativer BPS-Patch](Pikmin-Items-PAL11.bps): auf die saubere europäische Rev.1-ROM anwenden.
- [Zusätzliche isolierte Probe mit blauem Rubin](Blauer-Rubin-Isolierter-Test-720p.mp4): Im Teststand von Raum 3 wurden Gegner pausiert, weil wiederholter Rückstoß den automatischen Annäherungsversuch unterbrach. Der Release-Patch verändert diese Gegner nicht.
- `Rubin-getragen.png` und `Herz-getragen.png` sind native Spielbilder. Die Gegenstände sind ebenso wie die Pikmin absichtlich klein.

## Verifikation

Alle vier Gruppen wurden mit nativer Bewegung, Animation und einer getragenen Ladung geprüft. Echter Erhalt: grüner Rubin +1, blauer Rubin +5, Herzen jeweils +16 Gesundheitseinheiten (ein Herz). Nach dem Aufsammeln läuft der Träger weiter. Keine Arena-Fehler und keine Objektpufferüberschreitungen; mindestens 940.784 Byte freie Arena. Die normalen Figuren, Laufbereiche, übrigen Gegenstände und vorherigen Projektelemente bleiben erhalten. Die Test-Starts und die Gegnerpause von Raum 3 sind ausschließlich in den separaten Testständen enthalten.

Außerdem ist eine von mir in Layton V2 eingeführte Flag-Kollision korrigiert: Das Erstgespräch verwendete versehentlich WEEKEVENTREG_99_20, das die ältere Joko/Klaas-Quest bereits benutzt. Layton verwendet jetzt das getrennte, im Originalspiel unbenutzte Bit 99_10. Zwei geprüfte Maschinenbefehle und die entsprechenden Quellen wurden geändert. Die native Regression startet mit gesetztem Joko-Bit 0x20: Layton hält trotzdem seine Vorstellung, wechselt anschließend zur Nachfrage und belässt das alte Bit gesetzt (Ergebnis 0x30). Vorhandene Questflags werden nicht gelöscht oder zurückgesetzt.

Der kumulative BPS wurde erneut angewendet und ergibt bytegenau das Ziel. Gegenüber dem ersten Pikmin-Build ändern sich nur die sechs logischen Dateien in preservation.json; der Layton-Actor unterscheidet sich ausschließlich in zwei Flag-Befehlen. Spieler, Masken, Musik und Dialogtexte bleiben bytegleich. Die aktuelle Zusatzfunktion steckt auf main.
