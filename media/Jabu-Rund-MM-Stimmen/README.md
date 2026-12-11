# Jabu: runde Gänge, Bodenkorrektur und neue MM-Besetzung

## Downloads

- [Bull Worm – neue Stimmen, MP3 direkt aus dem Spiel](Bull-Worm-MM-Neue-Stimmen-Spielaufnahme.mp3)
- [Mund, drei Kammern und Rückweg – ungeschnittene 720p-MP4](Jabu-Runde-Gaenge-720p.mp4)
- [Kumulativer BPS-Patch für unverändertes MM Europa Rev. 1](Jabu-Rund-MM-Stimmen-PAL11.bps)
- Bilder: [Mund](Mund-Rachen-720p.png), [Kammer 1](Kammer-1-720p.png), [runder Gang](Runder-Gang-720p.png), [Kammer 3](Kammer-3-720p.png)

## Musik

Sechs melodische Parts erhalten eine andere MM-Besetzung: oberes Riff 29:5, Hauptmelodie 3:7 (derselbe native Klang wie die Hauptstimme von Labor-B), Tastenbegleitung 19:1, spätere Gegenmelodie 3:8, hohe Antwort 3:11 und Bass mit stärkerem Anteil von 29:5. Die bisherige als Orgel wahrgenommene Stimme 4 mit 3:13 bleibt erhalten und ist stärker gewichtet. Die MM-Schlagzeugklänge bleiben bestehen.

Die vorher leise Streicherbegleitung ist durch eine prägnantere Tastenstimme ersetzt. Die hohe Antwort wurde unter acht MM-Kandidaten auf ihren nutzbaren Präsenzbereich geprüft. Eine kleine, bandabhängige Pegelabsenkung konkurrierender Stimmen ersetzt das pauschale Zurücknehmen ganzer Begleitparts. Der Subbass folgt weiterhin ausschließlich der Originalbasslinie. Es gibt keine zusätzlichen komponierten Noten, DS-Samples oder erzeugten Oszillatoren.

Die Diagnostik der isolierten Stimmen zeigt eine ausgewogenere Verteilung im jeweiligen Präsenzbereich; sie ist ausdrücklich kein Ersatz für ein Hörurteil. [Stimmen-/Maskierungsprüfung](voice-audit.json), [Besetzung und Mix](arrangement.json).

Die 1.385 Originalnoten behalten Tonhöhe, Einsatz und Länge. Das Spiel spielt einen vorher gerenderten, vom Cartridge-Speicher gestreamten ADPCM-Loop mit 32 kHz und einer Stimme ab; es wurde keine live nutzbare neue MIDI-Instrumentenbank installiert. Die MP3 ist eine native Spielaufnahme ohne nachträgliche Pegelanhebung. Spitze: 17.229 von 32.767; RMS: ungefähr 3.989. Der mittlere Pegel entspricht annähernd der vorherigen klaren Fassung. [Audio-Nachweis](audio-audit.json).

Labor B, B2 und der akzeptierte Labor-Synth-Stand bleiben unverändert.

## Geometrie und Spielbarkeit

Die bisher rechteckig angeschnittenen Rückwände erhalten ovale Durchbrüche. Ihre sichtbare Haut und ihre Kollisionsdaten verwenden dasselbe Profil. Die Gänge haben 32 Punkte pro Querschnitt, gebogene Dächer und Seiten sowie einen schmalen ebenen Laufstreifen. Die originalen Raum- und Mundanschlüsse bleiben angebunden; Mund und alle drei Kammern liegen weiterhin in einer Linie.

Der Bodenfehler hatte eine konkrete Ursache: Auch unter den Boden reichende Wandhaut wurde pauschal auf die Bodenhöhe gezogen. Diese Wandteile bleiben jetzt unter dem Boden. Nur tatsächliche Bodenpunkte werden auf ihre gemeinsame Höhe gesetzt. Dadurch entstehen diese zusätzlichen deckungsgleichen Bodenflächen nicht mehr. Die Ganggrafik und ihre begehbaren Dreiecke stammen aus denselben gerundeten Querschnitten.

Die schwarze rechteckige Ladeblende wurde durch eine runde Hautblende aus dem vorhandenen Fleischmaterial ersetzt. Ihr Alpha folgt unverändert dem nativen En_Holl-Raumwechsel; beim Näherkommen blendet sie aus. Sie fügt keine neue Kollision oder Questbedingung hinzu. Die Raumhaut pulsiert weiterhin mit acht interpolierten Posen und drei wiederverwendeten Vertexpuffern. Boden, Anschlüsse und Gegenstände bleiben fest.

Raab/Squid an Tag 1, Skelett in Kammer 2 an Tag 2, Knochen in Kammer 3 an Tag 3, Fernseher, Woody und ihre Taja-Hinweise bleiben erhalten. Vader bleibt zurückgestellt. Die bisherigen Spinnenkämpfe, Tokens und Belohnungen wurden nicht geändert.

Der Film enthält native 960×720-Bilder mit Spielton bei normaler PAL-Geschwindigkeit, ohne Schnitte, Beschleunigung oder Laufzeit-Teleports. Der Startspielstand wird vor der Aufnahme vorbereitet; danach bewegt sich Link mit normalen Controllereingaben. In der ersten Kammer steht Link kurz still, damit das Pulsieren sichtbar ist.

**Noch offen:** Feine schwarze Linien beziehungsweise Dreiecke an einzelnen Rändern der Raumhaut und kameranahe Darstellungsartefakte sind weiterhin sichtbar. Diese Fassung ist deshalb kein vollständig bereinigter Grafikabschluss.

## Validierung

Alle drei Tagesvarianten wurden mit derselben finalen ROM nativ durch alle Räume und zurück geprüft. Keine fehlgeschlagenen Speicherzuweisungen im 8-MB-Test; mindestens 676.416 Bytes bleiben im geprüften Spiel-Heap frei. Die ovale Flächenausschneidung ist auf Flächenerhaltung geprüft, und die schmalste ebene Laufbreite liegt bei ungefähr 38,5 Welteinheiten.

Der BPS-Patch wurde auf die saubere europäische Rev.-1-ROM angewandt und mit der Test-ROM byteweise verglichen. Originale MM-Audiodaten, das Laborprogramm 16, Player/Guide und alle 141 Guide-Seiten sowie Spider Dance und die zuvor geprüften Spinnenkampf-Overlays bleiben erhalten. Der ursprüngliche Arbeitscheckout mit lokalen Änderungen wurde nicht zurückgesetzt.

[ROM-/Patch-Prüfung](validation.json) · [Native Spieltests](Spieltests.json)
