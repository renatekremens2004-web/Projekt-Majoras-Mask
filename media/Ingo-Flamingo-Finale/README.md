**Überholt durch [V2 mit Spielton](../Ingo-Flamingo-Finale-V2/README.md).**

# Ingo: Finale und Bombernotizbuch – Teststand

Ingo unterbricht den letzten Todesstoß gegen Majoras Inkarnation des Zorns. Das gelieferte Flamingo-Modell verwendet seine 18 Knochen für Laufbewegungen, Gestik und Aufladen. Die Tür und der Strahl verwenden originale MM-Geometrie. Die 14 Gerüchte sind enthalten.

Beim Strahl wird Ingo als 22. Person eingetragen. Die bisherigen 21 Personen einschließlich des dritten Jongleurs bleiben erhalten. Die Registrierung nutzt die native Ereigniswarteschlange und den Schreibton. Der Bekanntschaftsstatus übersteht die Hymne der Zeit.

Getestet: echte Notizbuchanzeige mit Porträt und Beschreibung; native Warteschlange, wiederholte Registrierung, Cursorgrenzen. Ein vorbereiteter Finalphasen-Teststand durchlief den Auftritt ungeschnitten und erreichte danach die native Endszene 0x2D. Keine fehlgeschlagene Arena-Allokation, keine Objektpufferüberschreitung; mindestens 841328 Bytes frei, einschließlich des zusätzlichen Actors der Testszene. Der vollständige Kampf wurde nicht erneut durchgespielt.

**Offen:** Der native Ton des Finales ist noch nicht ausreichend geprüft. Die MP4 ist deshalb ausdrücklich ein Bildtest ohne Tonspur. Der Versuch einer gleichzeitigen Tonaufnahme lieferte nur einen kurzen Audioblock; das ist noch zu untersuchen. Die separat gelieferte Hypnotic-Highway-MP3 ist vollständig, aus originalen MM-Samples gerendert. Den Build deshalb noch nicht als fertig abgenommen betrachten.

Der BPS ist kumulativ für die europäische Rev.1-ROM. Die bisherigen Labor-, Jabu-, Spinnenhaus-, Starwalker- und Guide-Änderungen bleiben erhalten. B und B2 werden nicht verändert.
