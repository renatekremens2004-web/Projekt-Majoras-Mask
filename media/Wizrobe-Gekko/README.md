# Wizrobe mischt sich ein

[Gesamtpatch für PAL 1.1](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/downloads/wizrobe-gekko/media/Wizrobe-Gekko/Projekt-Aktuell-Wizrobe-Gekko-PAL11.bps) · [Testpatch ab Südtor](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/downloads/wizrobe-gekko/media/Wizrobe-Gekko/Wizrobe-Gekko-Suedtor-PAL11.bps) · [Spielaufnahme](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/downloads/wizrobe-gekko/media/Wizrobe-Gekko/Wizrobe-Gekko.mp4)

Beide Patches enthalten den bisherigen Stand mit Unter Null aus `5d3faf2`. Einen der beiden BPS-Patches auf die unveränderte europäische Z64-ROM, Revision 1, anwenden. Das Spiel auf Deutsch starten.

## Schnell zum Kampf

Im Testpatch führt das Südtor von Unruh-Stadt direkt in Gekkos Raum im Schädelbucht-Tempel. Verwende einen Spielstand, in dem Gekko noch lebt. Triff ihn einmal, damit er den großen Schleim bildet. Für beide Auftritte muss auch die Eulenszene noch offen sein. Im Gesamtpatch bleibt der Weg zur Termina-Ebene erhalten.

Nach dem Rauswurf der Eule kannst du wieder kämpfen. Das Spiel lost 100 bis 167 Spielschritte aus, bei PAL etwa sechs bis zehn Sekunden. Während anderer Kameraszenen, Dialoge und Griffe wartet der Zähler. Sobald die Zeit abgelaufen ist, erscheint Wizrobe bei der nächsten sicheren Gelegenheit, während Gekko an der Decke ist. Sein Auftritt läuft einmal pro Kampf. Ein Spielstand mit bereits gesehener Eule kann Wizrobe weiterhin auslösen.

> Haha, und ich bin auch mit von der Partie. Bereite dich davor, vernichtet zu werden.

Mit A geht es weiter. Gekko packt Wizrobe, schlägt 14-mal zu und spuckt ihn aus. Die Drehung und die Flammen stammen aus Wizrobes eigener Todesanimation. Die abschließende Suche nach Zauberplattformen entfällt, da es im Raum keine gibt. Gekko behält seine Lebenspunkte und der Kampf geht weiter.

## Technik und Test

- Der [Gastauftritt](../../tools/patrick/wizrobe_guest.c) teilt sich die [Schlagfolge](../../tools/patrick/gekko.h) mit der Eule. Die fünf bisherigen Wizrobe-Auftritte, die reguläre Gekko-KI und die Objekte beider Gegner bleiben im Patch bytegleich.
- Der PAL-Aufruf am Ende der Eulenszene entfernt die Eule jetzt korrekt. Beim Entfernen von Wizrobe bleibt die Raumfreigabe Gekko überlassen.
- Die [Aufnahme](../../tools/patrick/wizrobe_probe.c) verwendet den Südtor-Eingang in Mupen64Plus Next. Der Test setzt den ersten Treffer vor dem Eulendialog. Danach steuern ausschließlich Controllereingaben den Ablauf. Das Video zeigt einen zusammenhängenden Ausschnitt mit Spielton.
- [BPS-Prüfung](BPS.json) und [Emulatortests](Emulator.json) dokumentieren beide Patchvarianten und die Durchläufe mit und ohne vorher gesehene Eule.

### Nachbauen

`stand.z64` ist die mit [dem Stand 5d3faf2](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/5d3faf22b252d8bc26ea852b426326d38e272ae5/media/Unter-Null-Atmosphaere/Projekt-Aktuell-Unter-Null-PAL11.bps) gepatchte ROM. `pal.z64` ist das unveränderte Original. Für den MIPS-Build wurde Zig 0.14.1 verwendet. Die Variable `ZIG` kann auf die lokale ausführbare Datei zeigen.

```sh
python3 tools/patrick/wizrobe_guest.py stand.z64 build/gekko --test-gate
python3 tools/patrick/wizrobe_release.py pal.z64 media/Unter-Null-Atmosphaere/Projekt-Aktuell-Unter-Null-PAL11.bps build/gekko build/ausgabe
```
