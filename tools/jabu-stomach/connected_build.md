# Verbundener Innenraum

`connected_build.py BASE ACTOR.o INPUT_DIRECTORY OUTPUT` baut auf dem kumulativen PAL11-Stand auf. Der aktuelle Controller wird aus `three_actor.c` für MIPS2/O32 ohne ABI calls und ohne Laufzeitbibliothek kompiliert. Der Inputordner enthält die bereits extrahierten Originaldateien `mouth-room.bin`, `mouth-scene.bin`, `oot-room9.bin`, `oot-scene.bin`, `props-original.json` und `props.json`. Die gelieferte Tintenfischtextur liegt unter `assets/squid-original.png`.

Die Raumhülle und die Gänge benutzen gemeinsame Ringe. Ein Restvertexsatz und drei veränderliche RSP-Puffer ersetzen die alten acht vollständigen Posen. Die Kollisionshülle benutzt jede zweite Längs- und Wandunterteilung, einen stabilen gemeinsamen Boden und einen Abstand zur maximal eingeatmeten Haut, damit die Kamera innen bleibt. Sie bleibt unter der nativen SSNode-Kapazität.

Die ursprüngliche Mundwasser-Geometrie wird als transparenter Durchlauf übernommen. Die zusätzlichen Wasserflächen verwenden dasselbe Originalmaterial, echte Wasserboxen und drei getrennte Displaylisten für die Texturbewegung.

`qa_capture.c` setzt nur den isolierten Anfangsspielstand; danach läuft der Rundgang über normale Controller-Eingaben. Während des Rundgangs schreibt der Treiber keine Kamerapositionen. Er prüft die SSNode-Kapazität, native Arena-Fehler, Wasserkontakt, veränderte Hautvertices und den Rückwechsel zur Küste. Die 720p-Einstellung hat `EnableNativeResFactor=0`.

Vor dem Gekko-Angriff wird im Patrick-Controller ausschließlich Rolle 6 von der Abschlussfrage ausgenommen. Die anderen Eulenrollen behalten ihre Auswahl und ihre bisherigen Abschlussflags.
