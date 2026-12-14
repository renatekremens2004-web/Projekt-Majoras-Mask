# Wizrobe: fünf überdrehte Ansagen

Die Erweiterung hängt an der vorhandenen Wizrobe-Einleitung. Der Gegner behält `OBJECT_WIZ`, seine 19 nativen Gliedmaßen, 20 Gelenkvektoren einschließlich Wurzeltranslation sowie seinen unveränderten Maßstab. Die drei vom Nutzer gelieferten FBX-Archive unter `assets/` liefern ausschließlich Bewegung. Ihre Personenmodelle werden nicht ins Spiel eingebaut.

`prepare.py` extrahiert die Originalhierarchie und Idle-/Tanz-/Laufdaten aus dem PAL-Objekt. `retarget.py` kalibriert die gelieferten Bewegungen gegen die erste Pose und überträgt Weltrotationsdifferenzen auf die native Ruhepose. Danach werden wieder die lokalen Eulerwinkel der originalen Eltern-Kind-Hierarchie gespeichert. Gliedmaßenlängen und Gelenkpositionen bleiben unverändert. 16 Gliedmaßen sind zugeordnet; der Stab bleibt mit dem ursprünglichen Versatz an der rechten Hand, Kiefer und Lendenschurz behalten ihre nativen Beziehungen. Der Kiefer bekommt während der Ansage eine kleine zusätzliche Bewegung.

Die Wurzelbewegung ist auf ±250 Modelleinheiten seitlich und −250 bis +450 vertikal begrenzt (bei Maßstab 0,015 maximal 3,75 seitlich bzw. 6,75 nach oben). Damit wird keine große menschliche Tanzstrecke auf eine kleine Plattform kopiert. Ein- und Ausstieg blenden acht Spielticks. Die Wiedergabe ist absichtlich schneller für den hyperaktiven Gag.

Zuordnung:

| Begegnung | Bewegung | Text |
| --- | --- | --- |
| Pic Hibernia, Raum 6 | Hype | 0x2F9F |
| Pic Hibernia, Raum 12 | Floss | 0x2FA0 |
| Burg Ikana, Raum 5 | Riverdance | 0x2FA1 |
| Felsenturm, Raum 4 | beschleunigter Originaltanz | 0x2FA2 |
| Verborgener Schrein, Raum 3 | Wechsel der drei gelieferten Tänze | 0x2FA3 |

Die nativen Daten enthalten außerdem Tänze von Tingle, Odolwa, Majoras Inkarnation und den tanzenden Gibdos. Hier wird Wizrobes eigener Tanz ergänzt, weil dieser bereits auf sein Skelett und seinen Zauberstab abgestimmt ist.

Die ursprüngliche Cutscene wird im Wartezustand vor dem Herumrennen gehalten. Das Skript benutzt normale deutsche Textboxen. Nur während des Gesprächs erhält der Gegner das Update-Ausnahmeflag für Textboxen; anschließend wird sein ursprünglicher Flagwert wiederhergestellt. Die bestehende Subkamera fährt zurück und danach wieder in die native Einstellung. Es wird keine freie Kamera verwendet. Nach dem Gespräch läuft unverändert die ursprüngliche Kampfeinleitung weiter.

Das Original-Overlay wird erweitert; sein Kampfcode und alle 121 Relokationseinträge bleiben erhalten. Die Actorinstanz wächst um 320 Byte. Keine neue Objektbank, keine neuen Questflags, keine Änderung an Plattformen oder Belohnungen. Die fünf ursprünglichen Gegner werden anhand Szene und Raum unterschieden, nicht anhand eines globalen Besuchszählers.

```sh
python tools/wizrobe/prepare.py vorher.z64 build/wizrobe-inputs
blender -b --factory-startup --disable-autoexec --python tools/wizrobe/retarget.py -- build/wizrobe-inputs build/wizrobe-motion
python tools/wizrobe/build.py vorher.z64 build/wizrobe-motion/clips.json build/wizrobe
python tools/wizrobe/validate.py vorher.z64 build/wizrobe/final.z64 build/wizrobe/erhalt.json
```

Für einen Build ohne erneuten FBX-Import liegt `clips.json` bei. Der dokumentierte Basisstand hat SHA256 `941af38cbc550f126ad9eba6eb23546842bb8d034e75ca7e20cd1f864cd7018e`. Die vorhandenen Projektwerkzeuge und Python-Abhängigkeiten sowie Blender 4.3 und der im Buildskript angegebene Zig-MIPS-Compiler werden benötigt.

`fixture.py` erzeugt ausschließlich private Teststarts in den fünf echten Arenen; diese Starts werden nicht veröffentlicht oder in den Produktionspatch übernommen. `native_test.c` verwendet Mupen64Plus Next, normale A-Tasten-Eingaben und die native Cutscene. Die Proben prüfen Textbeginn, Textabschluss, bewegte Gelenktabellen, Rückkehr zur Kampfsteuerung und Arena-Speicher.
