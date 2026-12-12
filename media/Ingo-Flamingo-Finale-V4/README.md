# Ingo-Finale V4

Der Strahl zerlegt Majora vor dem regulären Todesablauf demonstrativ billig in 16 einzeln rotierende Körperteile. Die originalen Boss-Teilmodelle fliegen auseinander, fallen und schrumpfen weg. Danach erscheint der vollständige Boss wieder und die bisherige reguläre Todesanimation läuft weiter. Das ist der beabsichtigte Bruch des Gags.

Die Zerlegung verändert ausschließlich vorübergehende Zeichenmatrizen. Die dabei verwendeten starren Kopien der originalen Displaylisten entfernen deren verbindende Matrixwechsel, damit keine Hautdreiecke zwischen auseinanderfliegenden Körperteilen langgezogen werden. Die originalen Teilmodell-Zeiger, Peitschenlänge und Schatteneinstellung werden direkt nach dem Zeichnen wiederhergestellt. Es werden keine zusätzlichen Gegner oder dauerhaft vorhandenen Trümmer angelegt.

Ingos Notizbuchporträt zeigt jetzt Kopf, Auge und Schnabel aus dem gelieferten 3D-Modell. Das Bild benutzt die Originaltextur mit ihren tatsächlichen UV-Koordinaten und ist für die native 32×32-RGBA16-Personenzeile gerendert. Kein Ersatzmodell. Das komplette native Notizbuch mit dem ausgewählten Ingo-Eintrag ist in `Ingo-Notizbuch.png` zu sehen.

Musik, Rede, Soundeffekte und die Tür aus V3 bleiben erhalten. Die Musikdaten und Dialogdateien sind gegenüber V3 bytegleich. Die Notizbuchregistrierung geschieht weiterhin beim Strahlbeginn. Der originale Boss-Code einschließlich Todesaktion und Animation ist gegenüber V3 unverändert; nur der Zeiger auf die Zeichentransformation führt durch den zusätzlichen, außerhalb der Zerlegung transparenten Wrapper. Siehe `preservation.json`.

## Dateien

- `Ingo-Finale-V4-720p.mp4`: ungeschnittene 960×720-Spielaufnahme mit echtem Emulator-Ton, einschließlich Zerplatzen und anschließendem regulären Todesablauf. Vorbereiteter Stand der letzten Bossphase; kein erneuter vollständiger Durchlauf aller drei Kampfphasen.
- `Ingo-Notizbuch.png`: tatsächliche native Notizbuchansicht mit neuem Gesichtsporträt.
- `Ingo-Finale-V4-PAL11.bps`: kumulativer Patch für die saubere europäische Rev.1-ROM. Nicht auf eine bereits gepatchte ROM anwenden.

Der BPS wurde erneut angewendet und ergibt bytegenau den Release-Build. Der zusätzliche Boss des Aufnahme-Teststands ist nicht im Release-Patch enthalten. Die früheren Quests, B und B2 sowie sämtliche bisherigen Musikfassungen bleiben erhalten. Native Aufnahme, Speicherprüfung, Weiterlauf der Endszene und Notizbuchtests sind in den beigefügten JSON-Dateien dokumentiert.
