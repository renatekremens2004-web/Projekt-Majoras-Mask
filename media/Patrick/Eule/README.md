# Eulen-Auftritte und Dialoge

Die neuen Auftritte an der Schädelküste, im Gekko-Kampf und im Ikana Canyon werden unabhängig voneinander gespeichert. Die Abschlussfrage hat die Text-ID `0x2F99`: Nein beginnt den gesamten jeweiligen Dialog erneut, Ja bestätigt den Abschluss und startet die folgende Animation. Die drei Bestätigungen bleiben beim Lied der Zeit erhalten. Patricks eigene Begegnungen werden wie bisher pro Zyklus verwaltet.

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

## Geistermusik

Grundlage ist die originale MM-Eulensequenz `0x45` mit ihrer ursprünglichen Instrumentenbank. Die Sonderfassung senkt die Tonklassen C, D, G und A jeweils um einen Halbton, verlängert die Tempoabschnitte um den Faktor 1,18 und gibt den Kanälen mehr Hall (MIDI CC91 = 78). Stimmen, Rhythmus und Anschläge stammen aus der ursprünglichen Eulenmusik. `Geistereule.mid` ist die bearbeitbare Vorlage; `tools/patrick/ghost-owl.aseq` ist die daraus mit seq64/Zelda-ABI importierte Spielsequenz. Die Musik spielt auf dem Fanfarenkanal wie der ursprüngliche Eulenauftritt, anschließend ist wieder die Canyon-Musik aktiv.

Die Zusatzbegegnung im Sumpf wartet auf das echte Questbit des erlernten Lieds. Eine bereits gelernte Melodie löst den Absatz beim späteren Betreten nicht erneut aus. Die ursprüngliche Eule und das Erlernen am Stein bleiben erhalten.

## Spielprüfung

Die nativen Tests zeigen die ursprüngliche Sumpf-Begrüßung an den IDs 0x0BF6 bis 0x0BFE, den zusätzlichen Absatz 0x2F9A, die drei neuen Eulen-Szenen sowie Musikende und Steuerungsrückgabe. Für den Nachsatz-Test wurde nach dem Ende der Begrüßung das echte Questbit gesetzt; das Okarina-Nachspielen selbst wurde dabei nicht automatisiert. Im Nein-Test wird die native Auswahl gezielt auf Nein gestellt: Der volle Canyon-Dialog beginnt erneut, während das Abschlussbit null bleibt; erst die spätere Ja-Auswahl setzt es.

Der Canyon-Auftritt hält die Gegner mit der dafür vorgesehenen Player-Cutscene-Funktion an. Ohne diese Unterbrechung konnten sich bei Gibdos während des langen Gesprächs ungültige Kollisionsverschiebungen aufbauen. Der Nachlauf prüft deshalb zusätzlich echte Spielframes und eine anschließende Bewegung Links. Die MP4 zeigt die native Szene ab ihrem Beginn, einschließlich Dialog, Ja-Auswahl, Abflug und anschließender Steuerung. Sie verwendet einen isolierten Teststart; während der Szene gibt es keinen Schnitt und keine nachträglich hinzugefügte Musik oder Animation.

Die Prüfungen melden keine Arena-Allokationsfehler oder Raum-Objektpuffer-Überläufe. Der kleinste beobachtete freie Arena-Bereich beträgt 384.880 Byte am Strand. Die Reset-Maske 0x0FF0 erhält die vier Eulen-Dialogbits und lässt die beiden Patrick-Zyklusbits unverändert rücksetzbar. Die native Reset-Regel wurde für alle 256 Werte dieses Bytes geprüft. Ein vollständiger Lied-der-Zeit- und SRAM-Neulade-Durchlauf war kein Bestandteil dieser gezielten Tests.
