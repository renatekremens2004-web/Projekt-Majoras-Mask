# Die Klavierzugabe und die unmögliche Nachspielübung

Der Maskenverkäufer spielt seine komplette Klavierzugabe und wird dabei
stufenlos schneller animiert: von normalem Tempo bis zur achtfachen Geschwindigkeit.
Die Musik bleibt unverändert. Danach geht die Kamera zu Link und der Anfang
der schweren Fassung erscheint vollständig ausgegraut zum Nachspielen.
Es folgt das originale rote Fehlerkreuz mit dem originalen Fehlerton.

Taja sagt:
> Junge, wie sollen wir das auf diesem scheiß Saxofon spielen??

Die Kamera geht zum Händler, der mit seiner originalen Gesprächsanimation antwortet:
> Na gut, dann probier es doch mal mit der simplen Version.

Jetzt muss der Spieler die ganz normale einfache Fassung tatsächlich nachspielen.
Die Erweiterung setzt weder das Lied-Flag noch einen künstlichen Erfolgszustand.
Die originale Okarinaprüfung vergibt das Lied erst nach der richtigen Eingabe.
Anschließend bleiben Rückverwandlung, Deku-Maske und die Erklärszenen nativ.

- [Klavierausschnitt als MP4, 720p](Maskenverkaeufer-Klavier-720p.mp4): Originalvorführung, komplette Zugabe, Fehlversuch, beide Dialoge, echte einfache Übung und Rückverwandlung; keine Schnitte innerhalb des Ablaufs.
- [Vollständige Spielaufnahme als MP4, 720p](Maskenverkaeufer-Komplett-720p.mp4): durchgehend einschließlich der Erklärszenen bis zur zurückgegebenen Steuerung.
- [Unveränderte native Klaviermusik als MP3](Song-of-Healing-Klavier-Nativ.mp3).
- [Sitzende Visitors als MP4, 720p](Visitors-Sitzpose-720p.mp4).
- [Aktueller kumulativer BPS-Patch](../Spielstand-Aktuell/Projekt-Aktuell-PAL11.bps).

Der Patch benötigt die unveränderte europäische Majora’s-Mask-ROM, Revision 1.
Ausgangs-SHA256:
`f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297`.
Die ROM selbst wird nicht mitgeliefert. Sämtliche bisherigen Meldungen bleiben
bytegleich erhalten; nur die beiden neuen Dialoge kommen hinzu. Musikbanken,
Samples, Szenen und die anderen Erweiterungen bleiben erhalten.

Die native Audio-Engine spielt weiterhin alle 1.368 Anschläge der Zugabe mit
exakt passenden Tonhöhen, Dauern und Anfangsticks, einschließlich der Akkorde.
Die zwei Notensysteme verwenden weiterhin die Originalsymbole und dieselben
Notenereignisse wie die Musik. Das überladene Aussehen ist beabsichtigt.

Der BPS wird erneut auf die saubere ROM angewendet und muss exakt das Ziel
liefern. Native Ablauf-, Speicher-, Eingabe- und Notenprüfungen liegen unter
`Pruefung/`. Ein zusätzlicher Test ohne C-Eingaben bleibt an der einfachen Übung
stehen, ohne das Lied oder die Rückverwandlung auszulösen. Dieser separate,
nicht aufgenommene Kontrolltest überspringt nur die lange Musikwartezeit;
die veröffentlichte Hauptaufnahme enthält die gesamte Zugabe unverändert.
Die Tests ersetzen keinen vollständigen Drei-Tage-Spieldurchlauf.

Die Videos enthalten Bild und Ton des nativen Emulators. Beim Zusammenfügen
werden der gemessene globale Audio-Aufnahmeversatz und die geringe Aufnahmedrift
ausgeglichen. Die Tonhöhe bleibt erhalten. Die Notenuhr im Spiel folgt dem
wirklichen Sequenzspieler; die Musik wird für die Aufnahme nicht beschleunigt.

Quellen liegen unter `Quellen/`, Werkzeuge und Erläuterungen zum MM-/OoT-
Freispielsystem unter [`tools/healing-encore`](../../tools/healing-encore/).

Die zusätzliche [Krabbenburger-Reserve](../Reserve/Krabbenburger/) liegt ausschließlich im ROM-Archivbereich und wird nicht in den RAM geladen.
