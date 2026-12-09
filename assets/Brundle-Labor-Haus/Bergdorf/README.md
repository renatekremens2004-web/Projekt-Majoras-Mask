# Brundles Haus im Bergdorf

Das Haus steht im spielbaren Quest-Build auf der ebenen Fläche westlich im Bergdorf. Der Hausursprung liegt bei `(-680, 10, 20)` in MM-Szeneneinheiten. Die Tür liegt bei `(-750, 10, 160)` und zeigt in Richtung `+Z`. In beiden Bergdorf-Versionen liegt der Boden unter dem Haus und im unmittelbaren Zugang auf Höhe 8. Die Außenhülle misst 70 Prozent des Ausgangsmodells und paßt auf die ebene Fläche.

Die Blender-Datei und `Platzierung.json` halten die frühere Platzierungsstudie fest. Der Quest-Build verschiebt und skaliert daraus das Haus und seine Winterauflage. Die Dachauflage wird nur im Winter gezeichnet und hat keine eigene Kollision.

## Spielbare Fassung

Die Haustür öffnet mit **A**. Außen wird das Haus mit dem jeweiligen Bergdorf-Raum geladen. Beide Laborinstanzen verwenden dieselbe Raumdatei. Beim Verlassen steht Link bei `(-750, 8, 205)` vor dem Haus im Bergdorf-Zustand, aus dem er gekommen ist.

Im Labor läuft der Synth-Lead im 32-Sekunden-Loop. Das Terminal ist zwölf Prozent kleiner als im vorherigen Build. Seth mißt 62 Welteinheiten. Damit liegt er zwischen Joko mit 65 und Klaas mit rund 59. Beide Telepods sind um 20 Prozent geschrumpft, einschließlich ihrer Kollision. Sie teilen sich ein vereinfachtes Modell und 23 Türposen. Die lebende Fliege hat jetzt rund 17 Welteinheiten Spannweite.

Seth eröffnet das Gespräch beim Betreten. Lehnt Link ab, kann er ihn später erneut ansprechen. Nach der Zustimmung hat Link Zeit, die Fliege zu treffen, bevor Seth Pod A betritt. Sobald die Tür geschlossen ist, startet **A** am Terminal den Versuch. Pod B öffnet sich in der Zwischensequenz und zeigt Seth oder die tote Brundlefliege. Link bekommt beim erfolgreichen Versuch einmalig 200 Rubine. Wie bei anderen Rubinquellen gilt die Kapazität seines Geldbeutels. Taja reagiert beim Fehlschlag. Beide Ausgänge bleiben bis zum nächsten Zyklus gespeichert.

Beim Start hört man, wie sich Pod A auflädt. Die Kamera folgt den originalen Blitz- und Funkenpartikeln zu Pod B. Bei der Entladung gibt es zwei kurze Lichtimpulse. Beim Fehlschlag ist die Entladung violett getönt.

Der überarbeitete Komplettpatch ist für die unveränderte europäische Revision 1 (PAL). Die resultierende 64-MiB-ROM hat den SHA-256 `0f3f3571e9d6e2c74d2b76e800586a6ade2c23f9bd10684f3787d7ead01dcf13`. Der Kuriositätenladen verwendet weiterhin seinen wiederhergestellten Raum und den Business-Fisch.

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

Die Raumdatei belegt unkomprimiert 332.160 Bytes. Beide Quest-Ausgänge wurden bei 8 MiB RDRAM geprüft. [Emulator-Prüfnachweis](../../../tools/brundle-labor/native-test.txt)
