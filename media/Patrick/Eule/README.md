# Eulen-Auftritte und Dialoge

## Aktuelle Musik V7

[MP3 direkt herunterladen: Geistereule V7](https://raw.githubusercontent.com/renatekremens2004-web/Projekt-Majoras-Mask/main/media/Patrick/Eule/Geistereule-V7-Spielton.mp3)

Der frühe Abschnitt erhält MM-Orgel und String/Synth statt der chorartigen Flächen. Bass und bereits passende hohe Synth-Stimme bleiben aus V6 erhalten; der gelobte spätere Einsatz behält seine Besetzung. Originale Noten und Tempi bleiben erhalten. [Native Audio- und Partiturprüfung](Pruefung/V7/).


Die neuen Auftritte an der Schädelküste, im Gekko-Kampf und im Ikana Canyon werden unabhängig voneinander gespeichert. An Küste und Canyon hat die Abschlussfrage die Text-ID `0x2F99`: Nein beginnt den jeweiligen Dialog erneut, Ja bestätigt den Abschluss und startet den Abflug. Im Gekko-Kampf wird diese Frage übersprungen; die Rede geht direkt in den Angriff über. Alle drei Abschlüsse bleiben beim Lied der Zeit erhalten. Patricks eigene Begegnungen werden wie bisher pro Zyklus verwaltet.

Im Canyon verwendet die Eule eine private Kopie ihrer ursprünglichen MM-Objektbank mit durchscheinenden blauen Materialien. Alle anderen Eulen behalten ihre ursprüngliche Bank. Die Kopie liegt im bereits geladenen Helfer-Overlay; sie vergrößert den Raum-Objektpuffer nicht. Die Kamera, Musik und Steuerung werden nach dem Abflug freigegeben.

## Text-IDs

- `0x0BF6` bis `0x0BFD`: neue Sumpf-Begrüßung und Erklärung des Lieds.
- `0x0BFE`: ursprünglicher Abschluss der Erklärung.
- `0x2F96`: Strand-Dialog.
- `0x2F97`: Gekko-Unterbrechung.
- `0x2F98`: Geistereule im Canyon.
- `0x2F99`: Hast du alles verstanden? Ja / Nein.
- `0x2F9A`: Flamingo-Absatz nach dem tatsächlichen Erwerb des Lieds der Schwingen.

`Sumpf-Dialoge.json` und `Neue-Dialoge.json` enthalten die bearbeitbaren Texte mit ihren IDs. Sprachliche Grundlage und Quellen: [Stilnotizen](../../../tools/patrick/owl-style.md).

## Geistermusik und erhöhter Sitz, Version 2

Die Tonmischung dieser älteren Aufnahme ist fehlerhaft; die Korrektur folgt im Abschnitt Version 3.

Die Geistereule sitzt auf dem Kopf der vorhandenen Eulenstatue im Canyon: Position (-852, 256, 2598), statt am früheren Standort neben der Felswand. Die Statue steht auf ungefähr Y=200, ihr geschlossener Kopf reicht bis Y=255,83. Die Eule spricht von oben zu Link hinunter. Ihr Sitz benötigt kein zusätzliches Objekt; die native Statuebefehls- und Aktivierungslogik bleibt unverändert. Die Kamera blickt von der tatsächlichen Spielerseite zur Eule und fasst Eule und erhöhten Sitz gemeinsam ein.

Die Musik verwendet jetzt die originale Ikana-Instrumentenbank 30 aus Sequenz 0x11. Die sechs Stimmen der Eulenfassung werden den nativen Programmen 6, 5, 7, 1, 0 und 3 zugewiesen. Die Bassstimme liegt eine Oktave tiefer; die Hallwerte und die Balance sind je Stimme abgestimmt. Melodie und Rhythmus der bisherigen Eulenfassung bleiben erhalten. `Geistereule-Ikana.mid` ist die exportierte Hörvorlage, `tools/patrick/ghost-owl.mus` die genaue native Partitur und `ghost-owl.aseq` die Spielsequenz. Die frühere MIDI-Fassung bleibt daneben erhalten. Der Fanfarenkanal beendet die Sondermusik nach dem Abflug und gibt die Canyon-Musik wieder frei.

Die Zusatzbegegnung im Sumpf wartet auf das echte Questbit des erlernten Lieds. Eine bereits gelernte Melodie löst den Absatz beim späteren Betreten nicht erneut aus. Die ursprüngliche Eule und das Erlernen am Stein bleiben erhalten.

## Spielprüfung

Die nativen Tests zeigen die ursprüngliche Sumpf-Begrüßung an den IDs 0x0BF6 bis 0x0BFE, den zusätzlichen Absatz 0x2F9A, die drei neuen Eulen-Szenen sowie Musikende und Steuerungsrückgabe. Für den Nachsatz-Test wurde nach dem Ende der Begrüßung das echte Questbit gesetzt; das Okarina-Nachspielen selbst wurde dabei nicht automatisiert. Im Nein-Test wird die native Auswahl gezielt auf Nein gestellt: Der volle Canyon-Dialog beginnt erneut, während das Abschlussbit null bleibt; erst die spätere Ja-Auswahl setzt es.

Der Canyon-Auftritt hält die Gegner mit der dafür vorgesehenen Player-Cutscene-Funktion an. Ohne diese Unterbrechung konnten sich bei Gibdos während des langen Gesprächs ungültige Kollisionsverschiebungen aufbauen. Der Nachlauf prüft deshalb zusätzlich echte Spielframes und eine anschließende Bewegung Links. Die MP4 zeigt die native Szene ab ihrem Beginn, einschließlich Dialog, Ja-Auswahl, Abflug und anschließender Steuerung. Sie verwendet einen isolierten Teststart; während der Szene gibt es keinen Schnitt und keine nachträglich hinzugefügte Musik oder Animation.

Die Prüfungen melden keine Arena-Allokationsfehler oder Raum-Objektpuffer-Überläufe. Der kleinste beobachtete freie Arena-Bereich beträgt 384.880 Byte am Strand. Die Reset-Maske 0x0FF0 erhält die vier Eulen-Dialogbits und lässt die beiden Patrick-Zyklusbits unverändert rücksetzbar. Die native Reset-Regel wurde für alle 256 Werte dieses Bytes geprüft. Ein vollständiger Lied-der-Zeit- und SRAM-Neulade-Durchlauf war kein Bestandteil dieser gezielten Tests.

Die V2-Aufnahme `Geistereule-Ikana-Statue-720p.mp4` enthält den vollständigen nativen Dialog, die Ja-Auswahl, den Abflug und die anschließende Bewegung Links. Die Eule fliegt zum offenen Tal hinaus. `Geistereule-Statue.png` zeigt den erhöhten Sitz unmittelbar vor dem Abflug ohne Textbox. Die normale und geöffnete Statue haben dieselbe Kopfhöhe; ihre originalen Funktionen werden durch den Sitz nicht ersetzt.


## Tonkorrektur, Version 3

Die bisherige Prüfung hatte einen Fehler übersehen: Neben dem Hauptmusikkanal konnte die Kampfmusik auf dem Sub-BGM-Kanal weiterlaufen. Die Geistermusik war außerdem zu leise und nutzte einen temporären Sequenzplatz, der zusammen mit Gebiets- und Kampfmusik die Canyon-Sequenz verdrängen konnte.

Die unabhängigen Eulenauftritte setzen jetzt das native Audio-Cutscene-Flag, halten Haupt- und Sub-BGM während Gespräch und Animation stumm und stoppen den Sub-BGM-Kanal. Beim Abschluss oder Entladen wird das vorherige Flag wiederhergestellt und die normale Musiksteuerung freigegeben. Die Geisterfassung verwendet den originalen Eulen-Fanfarenplatz 0x45 mit dessen persistentem Sequenzcache. Seine ursprüngliche Sequenz- und Fontzeile werden nach dem Abflug wiederhergestellt. Die Ikana-Instrumente und sämtliche Noten bleiben erhalten; Lautstärke und Hall wurden angepasst.

`Geistereule-Tonkorrektur-720p.mp4` enthält den nativen Spielton des korrigierten Builds. Der Kontrolllauf verwendet dieselbe ROM und dieselben Eingaben, schaltet aber im Testprogramm ausschließlich den Eulen-Fanfarenkanal stumm. Die ersten zehn PCM-Sekunden beider Läufe sind identisch. Im Vergleichsfenster von Sekunde 13 bis 26 liegt die Aufnahme mit Eulenmusik bei -18,61 dBFS RMS, die stumme Kontrolle mit verbleibenden Spieleffekten bei -31,31 dBFS RMS. Während Gespräch und Abflug sind Haupt- und Kampfmusik im Laufzeitprotokoll stumm; die Spitze des nativen Tons liegt bei -0,82 dBFS ohne abgeschnittene Samples. Danach läuft die Canyon-Musik wieder, und Kampfmusik darf wieder auf nahe Gegner reagieren.

Die Aufzeichnung verwendet einen isolierten Start neben dem Sitz; während der Szene gibt es keinen Schnitt. Es wurden weder Musik unterlegt noch Pegel nachträglich angehoben. Nur Aufnahmetakt und feste Audiolatenz wurden abgeglichen. Der ausgelieferte BPS enthält diese Test-Startänderung nicht. Erhaltung der bisherigen Änderungen und exakter BPS-Rücklauf gegen die saubere PAL-Rev1-ROM sind geprüft. Details: [Tonprüfung](Pruefung/V3/Tonpruefung.json).

Reproduktion: `qa_fixtures.py production.z64 fixture.z64 canyon`, dann `owl_probe.c` mit `fixture.z64 0 13 2000 -650 200 2785 3850 4` und `QA_WALK_AFTER=1`. Für die stumme Kontrolle dieselben Argumente mit 1800 Frames und `QA_MUTE_OWL=1`; `owl_audio_audit.py` vergleicht beide PCM-Dateien und prüft die Musikkanäle und wiederhergestellten Tabellen.


## Eulenmelodie und Dialogseiten, Version 4

Die bisherige reine Ikana-Besetzung verdeckte die Identität des Eulenthemas. V4 verwendet wieder die vollständige originale Sequenz 0x45: alle Noten, Notenlängen, Stimmen und Tempowechsel bleiben unverändert, einschließlich des Grundtempos 80 statt der früher verlangsamten Fassung. Die originalen Eulenprogramme 1, 3 und 10 aus Font 16 spielen die Melodie und prägenden Akzente. Die Begleitung verwendet die Ikana-Programme 1, 0 und 3 aus Font 30, deutlich unterhalb der Melodie. Hall auf den Führungsstimmen ist reduziert. Eine dreibytegroße Fontliste nutzt nachweislich freie Bytes vor dem Sequenzheader; Instrumentenbanken und Samples werden nicht dupliziert.

Die sechs Dialogseiten werden in `tools/patrick/ghost-dialogue-pages.json` ausdrücklich festgelegt. Sie erhalten sämtliche Wörter des bisherigen Dialogs, verbinden das isolierte „Ja.“ mit dem folgenden Satz und trennen längere Sätze an Teilsatzgrenzen. Der Build prüft Wortlaut, maximal vier Zeilen pro Seite und verhindert zusätzliche automatische Seitenumbrüche innerhalb dieser Seiten.

`Geistereule-V4-720p.mp4` zeigt die durchgehende native Szene mit echtem Spielton. `Geistereule-V4-Spielton.mp3` ist ein Ausschnitt dieses nativen Tons einschließlich Spieleffekten, ohne nachträgliche Pegelanhebung. Die frühere Aufzeichnung bleibt als Zwischenstand erhalten. Der Canyon-Test startet isoliert neben der Eule; die Szene selbst enthält keine Sprünge oder nachträglich eingesetzte Musik. Musikkanäle, PCM gegen stumme Kontrolle, Speicher und Wiederherstellung werden unter `Pruefung/V4` protokolliert.


## Neue Besetzung, Version 5

Die Originalinstrumente des Eulenthemas sind vollständig ersetzt. Die Melodie auf Kanal 3 verwendet Bank 3, Programm 8: einen sofort ansprechenden, metallischen Anschlag mit deutlich inharmonischen Obertönen. Kanal 1 trägt die schwebenden Ikana-Streicher aus Bank 30, Programm 3. Gezupfte Akzente auf Kanal 10 verwenden Bank 3, Programm 12; der Bass Bank 30, Programm 1. Die langsamen Texturen aus Ikana-Programmen 0 und 5 liegen deutlich dahinter. Der Chor auf Kanal 12 ist auf 38/127 begrenzt. Die Auswahl der Führungsstimme berücksichtigt ihren sofortigen Anschlag; die langsamen Samples übernehmen die gehaltene Begleitung. Einzelne Sample-Hüllkurven und frühe Pegel sind in `Pruefung/V5/Sample-Analyse.json` dokumentiert.

Alle Noten, Notenlängen, Stimmen und Tempowechsel der originalen Eulensequenz bleiben erhalten. Die Fontliste enthält jetzt ausschließlich 3 und 30, keine originale Eulenbank 16. Die feste Dialogaufteilung und der natürliche Textfluss aus V4 bleiben erhalten. Die neue MP3 und MP4 verwenden den nativen Spielton ohne nachträgliche Musik oder Pegelanhebung. Die MP4 zeigt die durchgehende Szene ab einem isolierten Teststart. Der kumulative Patch erhält die bisherigen Projektänderungen.
