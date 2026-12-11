> Neuer Stand: [runde Gänge, Bodenkorrektur und neue MM-Stimmen](../Jabu-Rund-MM-Stimmen/README.md).

> Archivierter Zwischenstand. [Aktuelle klarere Musik und überarbeitete Raumanschlüsse](../Jabu-Naehte-MM-Neubesetzung/README.md).

# Jabu: bewegte Mägen, Spinnenkampf und Bull Worm

Aktueller Musikstand: **[Bull Worm – kräftige MM-Besetzung, Spielaufnahme](Bull-Worm-MM-Biss-Spielaufnahme.mp3)**.

Diese Fassung verwendet ausschließlich Samples aus der originalen Majora’s-Mask-Sounddatenbank – auch für Subbass und Schlagzeug. Die DS-Datei liefert nur die Partitur und dient als Groove-Referenz. Die Orgel bleibt erhalten; Mikau-Gitarre, zwei Bassfarben, schärfere Tasten-/Antwortstimmen und das MM-Schlagzeug treten kräftiger hervor. Die tiefe Basslage verwendet denselben MM-Bass eine Oktave tiefer. Tonhöhen, Einsätze und Notenlängen der 1.385 Originalnoten bleiben erhalten; es wurden keine zusätzlichen Melodie-, Akkord- oder Schlagzeuglinien komponiert.

Die MP3 stammt aus der Spiel-Engine, ohne nachträgliche Lautstärkeanhebung. **Das Spiel spielt momentan einen vorher gerenderten ADPCM-Musikloop ab, nicht die MIDI selbst.** Die ursprünglichen MM-Samples wurden dafür außerhalb des Spiels arrangiert und gemischt. Diese Umsetzung ist keine neu importierte, frei nutzbare DS-Instrumentenbank.

Die native Aufnahme hat 16.742 als höchsten PCM-Pegel bei 32.767 als Grenze; eine Looprunde dauert rund 53,342 Sekunden. Der Mix hat mehr mittleren Pegel als die erste weiche MM-Besetzung, bei niedrigerem Spitzenpegel. Die früheren MM- und DS-Druck-Hörproben bleiben als verworfene Zwischenstände erhalten; die DS-Sample-Fassung entspricht nicht der MM-only-Vorgabe und ist nicht der aktuelle Stand.

## Spielbarer Stand

- Mund, erste, zweite und dritte Magenkammer liegen weiterhin gerade hintereinander. Die Engstellen sind für Link passierbar; die Bögen und ihre Texturkoordinaten wurden überarbeitet.
- Sechzehn Wandposen lassen die originale Magenhaut wieder organisch pulsieren. Boden, Türöffnungen und Gegenstände bleiben fest. Statische Dreiecke teilen sich ihre Vertexdaten; es werden keine neuen Puffer pro Frame angelegt.
- Tag 1: Raab und Squid in Kammer 1. Tag 2: das gelieferte Skelett in Kammer 2. Tag 3: Knochenreste in Kammer 3. Fernseher, Woody und ihre Taja-Hinweise bleiben erhalten. Vader bleibt zurückgestellt.
- Die große Sumpfspinne und alle Küstenspinnen sind feindliche Gegner. Sie laufen an, holen kurz aus, schnellen nach vorn und verursachen mit dem normalen Kollisionssystem einen halben Herzpunkt Schaden. Link kann blocken und ausweichen.
- Ein normaler Pfeil oder zwei Schwerttreffer töten eine Spinne. Der Sumpfgegner gibt weiterhin genau fünf Tokens, jede ersetzte Küstenskulltula genau einen. Die ursprüngliche Gesamtsumme von 30 pro Haus bleibt bestehen.
- Der Deckensprung wird beim tatsächlichen Betreten des Sumpfraums ausgelöst. Laytons NPC-Verhalten und Belohnung sind vom feindlichen Spinnenverhalten getrennt.

## Downloads

- [Kumulativer BPS-Patch für unverändertes MM Europa Rev. 1](Jabu-Innenraum-Kampf-MM-PAL11.bps)
- [Jabu: Mund, alle drei Kammern und Rückweg – 720p](Jabu-Drei-Maegen-720p.mp4)
- [Sumpf: normaler Raumeintritt, Deckensprung und Kampf – 720p](Sumpfspinne-Eintritt-Kampf-720p.mp4)
- [Sumpf: Schwertkampf und fünf Tokens – 720p](Sumpfspinne-Schwertkampf-720p.mp4)
- [Küste: Kampf gegen die Anaconda-Spinne – 720p](Kuestenspinne-Kampf-720p.mp4)

Die Filme sind fortlaufende native 960×720-Aufnahmen mit Spielton und normaler PAL-Geschwindigkeit. Der jeweilige Testspielstand (Tag, Inventar beziehungsweise Position vor dem Raumeintritt) wird vor der Aufnahme vorbereitet. Während der Aufnahme erfolgen normale Controllereingaben. Im Jabu-Film steht Link ab ungefähr 0:17 kurz still, damit die Wandbewegung zu sehen ist.

## Prüfung und bekannte Einschränkung

Der Gang durch alle drei Räume und zurück funktioniert an allen drei Tagen. Die Speicherprüfung im 8-MB-Emulator meldet keine fehlgeschlagenen Allokationen; im geprüften Durchlauf bleiben mindestens 667.984 Bytes im Spiel-Heap frei. Native Gegenproben bestätigen Herzverlust, Blocken ohne Herzverlust, den zweiten Schwerttreffer und die Tokenbelohnungen. Die drei Küstenmodelle verwenden dieselbe geprüfte Angriffsroutine.

**Noch offen:** Im oberen linken Bildbereich sind stellenweise schwarze Grafikdreiecke sichtbar. Die Raumhülle und die Texturierung sind überarbeitet, dieser Darstellungsfehler ist aber noch nicht abschließend behoben. Die Aufnahmen zeigen ihn unverändert. Diese Version ist deshalb ein spielbarer Arbeitsstand, kein vollständig bereinigter Grafikabschluss.

Der BPS-Patch wurde auf die saubere europäische Rev.-1-ROM angewandt und anschließend vollständig mit der Test-ROM verglichen. Die bestätigte Labormusik einschließlich Programm 16, B/B2-Quellen, die bisherige Spider-Dance-Sequenz und alle 141 Guide-Seiten bleiben erhalten. Der ursprüngliche Arbeitscheckout mit lokalen Änderungen wurde nicht zurückgesetzt.

Technische Nachweise: [ROM-/Patch-Prüfung](validation.json), [native Tests](Spieltests.json), [MM-Arrangement](MM-Biss-Arrangement.json), [Spielaufnahme](MM-Biss-Spielaufnahme-Pruefung.json), [Originalstimmen](DS-Stimmenanalyse.json).
