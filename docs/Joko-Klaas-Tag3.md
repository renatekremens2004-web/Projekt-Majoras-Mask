# Joko und Klaas: Tag 3

Tag 3 ergänzt beide bisherigen Zweige. Die Entscheidung aus dem Gespräch auf dem Hauptplatz an Tag 1 gilt für den gesamten Dreitageszyklus. Lied der Zeit setzt sie weiterhin zurück.

| Zweig | Zeit | Auftritt |
|---|---|---|
| Explodiert | Tag 3, 06:00–18:00 | Im Bergdorf vor der Schwertschmiede; auch in der aufgetauten Bergdorf-Fassung vorhanden |
| Explodiert | Nacht 3 | Auf dem Friedhof von Ikana, bei den Gräbern und Skeletten |
| Nicht explodiert | Tag 3 vor 14:00 | Ost-Unruhstadt, auf der freien Fläche südlich der Rampe zum Bomber-Eingang |
| Nicht explodiert | Ab 14:00 | Sie laufen die Rampe hinauf und durch den vorhandenen Bomber-Tunnel |
| Nicht explodiert | Ab etwa 14:35 | Hinter der Leiter im letzten Zugang zur Sternwarte; anschließend durch den offenen Durchgang und die Wendeltreppe hinauf |
| Nicht explodiert | Ab 15:10 bzw. 15:10:30 | Oben beim Astronomen; gemeinsames Gespräch mit drei Sprechern |
| Nicht explodiert | Nacht 3 | In der Milchbar; der reguläre nächtliche Zugang verlangt weiterhin die Romani-Maske |

Die lange Kanalisation wird von den beiden übersprungen. Hinter der Leiter setzt ihr sichtbarer Weg wieder ein. Die beiden gehen zeitlich leicht versetzt, benutzen dieselben Weltpositionen an den Raumgrenzen und bleiben anschließend oben stehen. Ein Gespräch mit dem Astronomen wird erst dort angeboten. Wer später eintrifft oder den Bereich neu lädt, findet sie an der zur Uhrzeit passenden Stelle.

Der Bomber-Wächter macht während ihres Durchgangs vorübergehend Platz, falls der Spieler ihm den Code noch nicht genannt hat. Er benutzt seine vorhandene Laufanimation und kehrt danach zurück. Der Code und die übrigen Quest-Flags werden dabei nicht verändert. Steht er bereits zur Seite, bleibt sein Zustand bestehen. Die Eingänge zum Bomber-Versteck und zur inneren Sternwarte sind offene Durchgänge, für die keine zusätzliche Tür erfunden wird. Die bestehende Tag-1-Hoteltür wird weiterhin regulär geöffnet.

Der vorhandene Astronom, Professor Shikashi, übernimmt die dritte Stimme. Es wird kein zweiter Astronom ergänzt. Der Gesprächsfokus wechselt zwischen den beiden und ihm. Während des Gesprächs benutzt er seine vorhandene Standanimation und wendet sich um; danach wird seine ursprüngliche Beobachtungsanimation wiederhergestellt. Seine automatische Begrüßung wird während dieses Auftritts auf manuelles Ansprechen umgestellt, damit sie den gemeinsamen Weg nicht unterbricht. Die Rückkehr vom Teleskop behält ihren eigenen Ablauf.

Die 32 neuen Bildschirmtexte stehen in [der Dialogliste](Joko-Klaas-Tag3-Dialoge.txt). Grammatik und Zeichensetzung wurden leicht korrigiert, beispielsweise „bitterkalt“, „unsere Zeit“ und „Abenteuer“. Die Formulierungen und der improvisierte Ton bleiben erhalten. Die Dialoge verwenden die Rechtschreibung vor 1996, insbesondere „daß“.

## Speicher und Prüfung

Die ROM bleibt 64 MiB groß und läuft im Emulator mit den 8 MiB des Expansion Paks. Eine bereits vorhandene Raumdatei wird ohne Änderung ihres entpackten Inhalts von 741.232 auf 319.456 Bytes komprimiert. Ihr bisheriger physischer Platz nimmt den gewachsenen deutschen Textblock auf. Das Textverzeichnis erhält einen neuen virtuellen Bereich; Startadresse, Endadresse und die daraus berechnete Größe im nativen Lader werden gemeinsam angepaßt. Diese Umordnung entfernt keine Inhalte und verkleinert den entpackten Raum nicht.

Joko und Klaas teilen weiterhin Geometrie und Animationsdaten. Das gemeinsame Overlay benötigt jetzt rund 287 KiB; pro Instanz kommen 360 Bytes hinzu. Die Komprimierung der Raumdatei schafft ROM-Platz und ist keine Vergrößerung des Arbeitsspeichers.

Geprüft wurden 13.320 Kombinationen aus Tag, Uhrzeit, Sprache, Zweig, Rolle und Auftritt im tatsächlich kompilierten MIPS-Code. Hinzu kommen Tests für die Ankunft oben, beide Gesprächsführer, den Fokus zum vorhandenen Astronomen, den temporären Wächterdurchgang und die bisherigen Tag-1/Tag-2-Funktionen. Die Kollisionsflächen und Wände wurden für die Treppenroute ausgewertet; Link folgt ihr zusätzlich mit normalen Controller-Eingaben im Emulator.

Alle 4.602 Texte der veröffentlichten Tag-2-Version bleiben erhalten. Beide Modelle, Masken, Golfball und sämtliche bisherigen Rig-Posen stimmen mit Tag 2 überein. Alle bestehenden Actor-Einträge und Objektbanken der ergänzten Räume sowie 1.541 andere DMA-Dateien werden auf unveränderten Inhalt geprüft. Beide ausgelieferten BPS-Patches wurden angewendet und erzeugen bytegenau denselben Zielstand.

## Downloads und Aufnahmen

- [Komplettpatch für die unveränderte europäische Revision 1](../patches/Joko-Klaas-Tag3-Komplettpatch.bps)
- [Update für die zuletzt veröffentlichte Tag-2-Version](../patches/Joko-Klaas-Tag3-Update.bps)
- [Sieben MP4-Dateien als ZIP zum Herunterladen](../media/Joko-Klaas-Tag3-MP4.zip)

Die Aufnahmen stammen aus Mupen64Plus-Next, mit 1280×960 Pixeln und der Spielkamera. Link bewegt sich durch Controller-Eingaben. Separate Aufnahme-Einstiege setzen Tag, Uhrzeit, Zweig und Links Startpunkt; die ausgelieferte ROM behält ihre regulären Einstiege. Die Texte werden mit der normalen Einblendung und Lesepausen weitergeschaltet. Das ZIP enthält einzelne MP4s zum Abspielen auf dem PC.

Die zusätzlichen Prüfungen decken diese Änderung ab; sie ersetzen keinen vollständigen Durchlauf aller anderen Projekt-Quests.
