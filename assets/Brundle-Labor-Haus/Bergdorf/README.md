# Brundles Haus im Bergdorf

Das Haus steht auf einer ebenen, trockenen Fläche im östlichen Teil der Bergsiedlung abseits des Brückenzugangs. Der Hausursprung liegt bei `(180, 19, -120)` in MM-Szeneneinheiten. Die Tür liegt bei `(110, 19, 20)` und zeigt in Richtung `+Z`.

Die Blender-Datei und `Platzierung.json` halten die frühere Platzierungsstudie fest. Der Quest-Build verschiebt und skaliert daraus das Haus und seine Winterauflage. Die Dachauflage wird nur im Winter gezeichnet und hat keine eigene Kollision.

## Spielbare Fassung

Die Haustür öffnet mit **A**. Außen wird das Haus mit dem jeweiligen Bergdorf-Raum geladen. Beide Laborinstanzen verwenden dieselbe Raumdatei. Beim Verlassen steht Link bei `(110, 22, 65)` vor dem Haus im Bergdorf-Zustand, aus dem er gekommen ist.

Im Labor läuft der Synth-Lead im 32-Sekunden-Loop. Das Terminal ist zwölf Prozent kleiner als im vorherigen Build. Seth mißt 62 Welteinheiten. Damit liegt er zwischen Joko mit 65 und Klaas mit rund 59. Beide Telepods messen einschließlich ihrer Kollision 75 Prozent der ursprünglichen Größe. Sie teilen sich ein Modell mit bereinigten Nähten und 23 Türposen. Die lebende Fliege hat rund 17 Welteinheiten Spannweite.

Seth eröffnet das Gespräch beim Betreten. Lehnt Link ab, kann er ihn später erneut ansprechen. Nach der Zustimmung hat Link Zeit, die Fliege zu treffen, bevor Seth Pod A betritt. Sobald die Tür geschlossen ist, startet **A** am Terminal den Versuch. Pod B öffnet sich in der Zwischensequenz und zeigt Seth oder die tote Brundlefliege. Link bekommt beim erfolgreichen Versuch einmalig 200 Rubine. Wie bei anderen Rubinquellen gilt die Kapazität seines Geldbeutels. Taja reagiert beim Fehlschlag. Beide Ausgänge bleiben bis zum nächsten Zyklus gespeichert.

Die Türen geben beim Fahren ein Metallgeräusch von sich und rasten am Ende hörbar ein. Nach der Bestätigung am Terminal steigt der Ton der Aufladung in Pod A an. Die Kamera folgt den originalen Blitz- und Funkenpartikeln zu Pod B. Dort hört man je nach Ausgang ein Warp-Geräusch oder einen Kurzschluß. Beim Fehlschlag ist die Entladung violett getönt.

Der überarbeitete Komplettpatch ist für die unveränderte europäische Revision 1 (PAL). Die resultierende 64-MiB-ROM hat den SHA-256 `baf2d30bcf87b863285099f5f9971bc62a7898c569cc6809f32310068058e95a`. Der Kuriositätenladen verwendet weiterhin seinen wiederhergestellten Raum und den Business-Fisch.

### Build

Der Quest-Build verwendet die Testfassung **Brundle-Labor-Synth-Lead-Laden** und **Telepod-Originalmodell** als Quelle für das ursprüngliche Bergdorf-Gelände. Blender bäckt die Ausgangsmodelle und Zig kompiliert den PAL-Actor.

```sh
blender -b --disable-autoexec --python-exit-code 1 --python tools/brundle-labor/bake_native.py -- /tmp/brundle-bake
blender -b --disable-autoexec --python-exit-code 1 --python tools/brundle-labor/bake_quest.py -- /tmp/brundle-bake
sh tools/brundle-labor/compile_quest.sh /tmp/brundle-bake/quest_actor.o
python tools/brundle-labor/build_quest.py LABOR_MIT_MUSIK.z64 TELEPOD_ORIGINALMODELL.z64 \
  /tmp/brundle-bake /tmp/brundle-bake/quest.json /tmp/brundle-bake/quest_actor.o /tmp/brundle-build \
  --clean-rom PAL_REVISION_1.z64 --previous-bps Brundle-Labor-Synth-Lead-Laden.bps
```

Die Raumdatei belegt unkomprimiert 335.712 Bytes. Beide Quest-Ausgänge wurden bei 8 MiB RDRAM geprüft. [Emulator-Prüfnachweis](../../../tools/brundle-labor/native-test.txt)
