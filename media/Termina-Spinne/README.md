# Riesenspinne in der Termina-Ebene

Aktuell: [V2 mit schnellem Wandabstieg, Rückzügen, doppelten Lebenspunkten, Herzcontainer und neuer Musik](V2/README.md).

Kumulativer PAL-Rev-1-Patch auf dem bisherigen Spielstand `2e36160`.

Die Tarantel sitzt an der südöstlichen Außenmauer von Unruh-Stadt. Die Begegnung wird pro Betreten mit 1/12 Wahrscheinlichkeit ausgelöst, spätestens beim achten Besuch. Nach dem ersten Auftreten bleibt sie bis zum Sieg vorgemerkt. Näherkommen löst den Wandabstieg und anschließend die Verfolgung aus. Bisse verursachen Schaden; Schwert, Pfeile und weitere normale Waffen treffen den Körper. Die importierte Vorwärtsbewegung des Wurzelknochens wird nicht zusätzlich zur KI-Bewegung angewendet. Die fünf importierten Clips steuern Warten, Krabbeln, Aufrichten, Beißen und Sterben.

Verlassen setzt Gesundheit und Ablauf beim nächsten Betreten zurück. Ein Sieg setzt `WEEKEVENTREG_99_08`; dieser Eintrag übersteht die Hymne der Zeit. Die drei ebenfalls unbenutzten unteren Bits zählen erfolglose Begegnungswürfe. Bestehende obere Bits bleiben erhalten.

Die Hintergrundmusik und Natursequenz der Ebene sind abgeschaltet. Der Kampf verwendet `SEQ_Laboratory_Boss_Battle_theme`: acht Originalstimmen, 1.400 Noten, gleiche Tonhöhen und Einsätze, ausschließlich Klänge aus Majora's Mask. Die aus diesen Klängen gerenderte Stereomischung wird über zwei native Cartridge-ADPCM-Instrumente abgespielt. Laufzeit pro Loop: 54,872 Sekunden. Der frühere Inhalt von Sequenzslot 99 wird beim Verlassen und beim Sieg wiederhergestellt.

Die Ebene hatte mit den vorhandenen Gegnern nur etwa 41 KB freien Actor-Speicher. Deshalb werden ausschließlich bei einer aktiven Begegnung andere Gegner und deren Spawner entfernt. Das Modell wird danach in getrennten Blöcken nachgeladen. Ohne Begegnung und nach einem Sieg bleiben die normalen Gegner vorhanden. Andere Szenen, Texte, Modelle und bestehende Musikdaten sind bytegleich erhalten; die zehn Actor-Listen der Ebene behalten alle bisherigen Einträge.

Die MP4 enthält einen neuen Durchlauf aus dem Emulator mit der normalen Spielkamera und dem tatsächlich aufgenommenen Spielton. Der private Teststart erzwingt die seltene Begegnung und stellt die Kampfausrüstung bereit; diese Testeingriffe sind nicht im veröffentlichten Patch enthalten.

Die aktuelle Musik verwendet die gelobte V7-Orchesterbesetzung mit dem hohen V8-Chor und der freigegebenen tiefen V9-Chorstimme. [Details und Vergleich](V9-Tiefer-Chor/README.md). Die Kampfaufnahme zeigt den unveränderten Kampfablauf mit Musik V6. Für V9 sind sämtliche Spielanweisungen, Figurenmodelle und Szenen bytegleich zu diesem Kampftest; nur die beiden privaten Musik-Samples samt Codec-Daten ändern sich. Die aktuelle Chorfassung wurde separat im nativen Spiel über die Loopgrenze geprüft.
