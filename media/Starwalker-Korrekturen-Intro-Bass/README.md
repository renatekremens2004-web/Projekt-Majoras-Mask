# Starwalker-Korrekturen und Bull Worm: Intro/Bass

[Neue Hörprobe als MP3](Bull-Worm-MM-Intro-Bass.mp3) ·
[Musik aus dem Spiel als MP3](Bull-Worm-MM-Intro-Bass-Spielaufnahme.mp3) ·
[Sechs korrigierte Begegnungen als MP4, 720p](Starwalker-Korrekturen-720p.mp4) ·
[Spielbilder als ZIP](Starwalker-Korrekturen-Bilder-720p.zip) ·
[Kumulativer PAL-Rev.-1-Patch](Starwalker-Korrekturen-Intro-Bass-PAL11.bps)

## Musik

Ausgangspunkt ist die vom Nutzer bevorzugte Synthlead/Federbass-Fassung in
Commit c51e638. Diese bleibt separat in `media/Jabu-Bull-Worm-Synthlead-Bass`
erhalten. Es gibt keinen erneuten Austausch der gesamten Besetzung.

Nur in der Einleitung ersetzt der bereits verwendete MM-String-/Synthklang
(3:11) die noch vorhandene Tuba-Melodiestimme (3:7). Zwischen 8,95 und 9,333
Sekunden wird zurückgeblendet; danach ist genau diese Tuba-Stimme vor dem
Mastering identisch zur bevorzugten Fassung. Die führende Rifflinie, die hohe
Antwort ab etwa 0:42, Orgel und die übrigen Stimmen bleiben erhalten.

Der vorhandene Bass bekommt mehr Bassgitarren-Anschlag auf seinen bisherigen
Noteneinsätzen, etwas stärkeren Tubakörper und etwas mehr tiefen MM-Sub.
Keine neuen Noten, kein Oktavsprung in der Melodie, keine Klarinette, keine
DS- oder Banjo-Kazooie-Samples. Sieben Begleitstimmen sind vor dem Mastering
bytegenau gleich; Hashes und die Intro-Grenze stehen in `arrangement.json`.

Die externe Hörprobe hat denselben Gesamt-RMS von 0,175 wie die bevorzugte
externe Hörprobe. Die separat angebotene Spielaufnahme ist ein vollständiger
nativer Loop ohne zusätzliche Lautstärkeanhebung. Im Spiel bleibt der eigene
Pegel erhalten; Peak und RMS stehen in `audio-audit.json`. Der 53,333-s-Loop
wird weiterhin als 32-kHz-ADPCM mit einer Streaming-Musikstimme abgespielt.
Instrumente 0–16 einschließlich des Laborthemas bleiben bytegenau erhalten.

## Starwalker

- Dämmerwald: Raum 5 mit Giftwasser und den vier fleischfressenden Seerosen
  (En_Raf, 0x13A), die Deku-Link verschonen. Er steht auf dem trockenen Rand.
- Pic Hibernia: weiterhin vor der Wizrobe-Tür, jetzt mit genügend Abstand für
  das ganze drehende Modell. Der nächste Türwechsel und Kampfraum sind geprüft.
- Schädelbucht: weiter innen auf der oberen Gitterfläche des Rohrraums 12.
- Umgedrehter Felsenturm: Raum 8, mit den Füßen an der echten Stegunterseite
  bei Y=190, oberhalb des begehbaren Bodens bei Y=60. Kein Schweben. Für dieses
  Gespräch wird die private native Kamerainstanz auf ihn gerahmt (45° Sichtfeld);
  andere Gespräche und globale Kameraeinstellungen sind unverändert.
- Strandspinnenhaus: freier Platz in der Bibliothek, außerhalb beider vollständiger
  Spinnen-Laufbereiche einschließlich großzügiger Beinreserve. Er sagt exakt:
  “those spiders are still pissing me off”.
- Sumpfspinnenhaus: Raum 2 bleibt der frühere Hinweis auf die Riesenspinne in
  Raum 5. Er sagt: “That giant spider that hides in this place is pissing me off”.

Alle Sprüche enden weiterhin mit “I'm the original      Starwalker” und der
24-Frame-Pause vor seinem Namen. Originalmodell, Proportionen, sieben Knochen,
Beleuchtung, Nebel und Schatten bleiben. Alle Gegner, Wege, Rätsel und Tokens
bleiben erhalten. Die fünf anderen Platzierungsräume sind bytegenau gleich
zur vorherigen Veröffentlichung. Es werden keine neuen Save-Flags geschrieben.

## Prüfung und Aufnahme

Alle sechs geänderten Begegnungen wurden mit nativer 8-MiB-Emulation geprüft:
Gespräch erfolgreich, keine fehlgeschlagene Zuweisung und kein Objektpuffer-
Überlauf. Mindestreserve 628128 Bytes. Die sechs Plätze haben zusätzlich eine
geometrische Prüfung mit 22 Einheiten Modellradius und voller Körperhöhe
bestanden, einschließlich Wandabstand und echtem Boden-/Deckenkontakt.
In der Bibliothek bleiben auch bei maximalem Patrouillenweg mehr als 95
Einheiten konservativer Abstand zwischen Spinnenbeinen und Starwalker.

Die MP4 enthält sechs jeweils ununterbrochene Begegnungen. Nur zwischen Orten
wird geschnitten; Ortsschilder sind hinzugefügt. Der Ton ist der native Spielton.
Initialer Teststand und Einstieg pro Ort sind vorbereitet; danach erfolgt die
Bedienung per Controller. Die Schädelbucht-Testkopie überspringt ausschließlich
für die Aufnahme die Schildkröten-Ankunft. Die Produktionsdatei behält alle
ursprünglichen Eingänge, Spielerspawns und Ankunftsskripte.

Der BPS-Patch enthält den bisherigen Projektstand und wird auf die saubere
europäische MM-ROM, Revision 1, angewandt. Er wurde vollständig angewandt und
mit dem Ziel verglichen. 4699 bestehende Texte, 141 Guide-Seiten und die übrigen
Quest-Overlays sind gegenüber der Basis geprüft; der Musikschritt verändert
nur die bisherigen Jabu-Audiodaten und ihre Referenzen. ROMs werden nicht
veröffentlicht. Quellen, Prüfskripte und Protokolle liegen im Quellen-ZIP.

## Video-Reihenfolge

- 00:00 – Daemmerwald - Giftwasser und Seerosen
- 00:11 – Vor dem Wizrobe-Raum
- 00:46 – Schaedelbucht - innerer Rohrraum
- 00:58 – Felsenturm - an der Decke
- 01:10 – Spinnenhaus - Warnung vor der Riesenspinne
- 01:22 – Strandspinnenhaus - Bibliothek
