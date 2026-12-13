# Native Musik und Notenanzeige

Die Zugabe verwendet das unveränderte MM-Klavier aus Soundfont 19, Programm 6.
`music.py` erzeugt die native Sequenz und den Anzeigestrom aus denselben
Notenereignissen. Ein Rückexport der assemblierten Sequenz wird auf Tonhöhen,
Anschläge, Notenenden, Kanäle und Anschlagstärken geprüft.

## Was die originale Freispielanzeige tatsächlich speichert

MM und OoT zeichnen beim langen Vogelscheuchenlied eine fortlaufende Historie
der letzten acht gespielten **Tasten**. Die Aufnahme enthält mehr Informationen
als diese Anzeige: In MM besitzt `OcarinaNote` Tonhöhe, Länge, Lautstärke,
Vibrato und Pitchbend. `OcarinaStaff` enthält dagegen nur Tastenindex, Zustand
und Position. Die Anzeige erhält fünf feste Y-Positionen und keine Akkordliste.
Sie ist eine monophone Tastenhistorie, keine vollständige Klaviernotation.

Die Originalbelegung ist A = D4, C-unten = F4, C-rechts = A4,
C-links = H4 (englisch B4) und C-oben = D5; C4 bezeichnet das mittlere C.
R erhöht die Tonhöhe um einen Halbton, Z senkt sie um einen Halbton.
Der vertikale Analogstick beugt den Ton um bis zu zwei Halbtöne;
der horizontale Stick steuert Vibrato. Die native Anzeige verwirft diese
Zusatzinformationen beim Übertragen in ihre fünf Tastensymbole.

Die Erweiterung verwendet deshalb folgende exakten Griffzuordnungen:

| Ton | Originalsymbol | Zusatz |
| --- | --- | --- |
| C4 | A | Stick ganz nach unten: −2 Halbtöne |
| Des4 | A | Z |
| D4 | A | — |
| Es4 | A | R |
| E4 | C-unten | Z |
| F4 | C-unten | — |
| Ges4 | C-unten | R |
| G4 | C-rechts | Stick ganz nach unten: −2 Halbtöne |
| As4 | C-rechts | Z |
| A4 | C-rechts | — |
| B4 (englisch B-flat) | C-links | Z |
| H4 (englisch B) | C-links | — |
| C5 | C-links | R |
| Des5 | C-oben | Z |
| D5 | C-oben | — |
| Es5 | C-oben | R |

Für Töne außerhalb dieses Bereichs wird ausschließlich der **Griff** um ganze
Oktaven versetzt. Die wirkliche Tonhöhe bleibt im Ereignis erhalten und wird
durch Notenposition, Vorzeichen und Hilfslinien angegeben.
Kein Klavierton wird auf den nächstgelegenen Okarinaton gerundet.

## Erweiterung für das Klavier

`score.c` benutzt die originalen MM-Texturen für A/C-Symbole, Violinschlüssel,
Tastenhinweise, Schrift und Notenfeld. Der zusätzliche Bassschlüssel stammt aus
der Schrift Noto Music (U+1D122). Die zwei Systeme erweitern diese
Bildsprache um die tatsächlichen Klaviertöne und gleichzeitig gespielten
Stimmen. R/Z/Stick-Zusätze erklären die chromatische Griffzuordnung; die
Notenposition wird unabhängig davon aus der tatsächlichen MIDI-Tonhöhe berechnet.
Das bedeutet nicht, dass die fünf Okarinatasten einen Klavierakkord spielen könnten.

Jeder Anzeigeeintrag enthält Anschlagszeit, Dauer, MIDI-Tonhöhe und Hand.
Gemeinsame Anschlagszeiten bleiben gemeinsam erhalten. Notenenden bestimmen
die aktive Hervorhebung; sie werden nicht aus einer angenommenen Rhythmusfolge
erraten. Der Anzeigestrom rechnet die nativen 48 Ticks pro Viertelnote bei
112 BPM auf Millisekunden um, mit höchstens 0,5 ms Rundung pro Zeitwert.
Bildausgabe und Hervorhebung unterliegen zusätzlich der Bildrate des Spiels.

Der aktuelle Strom enthält 1.368 Anschläge von C2 bis C7, bei höchstens neun
gleichzeitig gehaltenen Noten. `verify_notation.py` prüft den tatsächlich in
`score.c` verwendeten Griffcode für alle 128 MIDI-Tonhöhen sowie jeden
Anzeigeeintrag gegen die erzeugten Musikereignisse:

```sh
python tools/healing-encore/verify_notation.py /pfad/zur/musikausgabe \
  --output tools/healing-encore/notation-proof.json
```

Diese Prüfung belegt Datenübereinstimmung. Sie allein belegt weder, dass jeder
Anschlag im fertigen Stereomix einzeln hörbar ist, noch dass sich beim Rendern
keine Symbole überdecken. Dafür werden die native Wiedergabe und die tatsächliche
Anzeige im Emulator getrennt geprüft.

## Quellen

- [MM: OcarinaNote und OcarinaStaff](https://github.com/zeldaret/mm/blob/c632c7afa7c1501e44cff42e5f45f8ef14d40b69/include/z64ocarina.h)
- [MM: AudioOcarina_PlayControllerInput, BendPitchTwoSemitones, MapPitchToButton und UpdatePlaybackStaff](https://github.com/zeldaret/mm/blob/c632c7afa7c1501e44cff42e5f45f8ef14d40b69/src/audio/code_8019AF00.c)
- [MM: Message_ResetOcarinaButtonState, Message_DrawOcarinaButtons und Scarecrow-Modi](https://github.com/zeldaret/mm/blob/c632c7afa7c1501e44cff42e5f45f8ef14d40b69/src/code/z_message.c)
- [MM: originale Okarina- und Notenschlüsseltexturen](https://github.com/zeldaret/mm/blob/c632c7afa7c1501e44cff42e5f45f8ef14d40b69/assets/xml/interface/parameter_static.xml)
- [OoT: MSGMODE_SCARECROW_LONG_RECORDING_ONGOING und die Historie mit acht Tasten](https://github.com/zeldaret/oot/blob/main/src/code/z_message.c)
