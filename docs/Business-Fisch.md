# Business-Fisch im Kuriositätengeschäft

Der Business-Fisch ersetzt das Modell des Kuriositätenhändlers. Die ROM enthält für den „salesman“ einen Datensatz mit 19 Skelettknoten und einer Animation über 330 Frames. Für den stationären Händler werden daraus angepasste Kopfbewegungen verwendet. Der Oberkörper bewegt sich leicht mit. Eine vollständige Übertragung des DS-Skeletts samt Laufanimation steht noch aus.

Die beiden 32×32-Texturen werden als RGBA16 verwendet. Transparente Bereiche erhalten Farbränder aus ihren benachbarten Pixeln, damit die Texturfilterung saubere Konturen ausgibt. Der Alpha-Test ist für das opake Modell ausgeschaltet, damit GLideN64 es korrekt zeichnet. Die importierten Flächen werden beidseitig dargestellt. Modell und Bewegung benötigen ungefähr 15 KiB zusätzlichen Platz im Actor-Overlay.

[Neue Spielaufnahmen am Tresen und im Notizbuch mit 1280×960 als MP4 im ZIP](../media/Business-Fisch-HD-MP4.zip)

Die Geometrie dieser Aufnahmen wurde mit GLideN64 in vierfacher interner Auflösung gerendert. Der Aufnahmeweg übernimmt die 1280×960-Bilddaten direkt aus dem OpenGL-Framebuffer. H.264 mit CRF 18 erhält die Details. Die beiden 32×32-Texturen des DS-Modells behalten ihre ursprüngliche Auflösung. Die normale Spielkamera ist aktiv. Die Clips verwenden vorbereitete Teststände.

Frühere Clips wurden auf 320×240 reduziert und danach vergrößert. Diese Aufnahmeeinstellung ist ersetzt. Ein OpenGL-Aufnahmeprogramm muss die Standardwerte des Libretro-Cores aus dessen Optionsdefinitionen übernehmen, damit der Texturcache korrekt initialisiert wird.

Im Bomber-Notizbuch verwendet sein bestehender Eintrag das Porträt des Business-Fischs. Sein bisheriger Name und die vorhandenen Eintragstexte werden übernommen. Die Bilddatei wurde im bestehenden komprimierten Porträtarchiv ersetzt.

## Passenden Patch anwenden

Auf die bisherige fertige Business-Fisch-Version aus dem vorigen Download passt [Business-Fisch-GLideN64-Fix.bps](../patches/Business-Fisch-GLideN64-Fix.bps). Dieser kleine Update-Patch korrigiert ausschließlich die Materialbefehle. Die folgenden vollständigen Zusatzpatches enthalten die Korrektur ebenfalls.

- Auf die Fortschritt-Debug-V2-ROM mit bereits angewendetem Podracer-Animationspatch gehört [Business-Fisch-Podracer-Debug.bps](../patches/Business-Fisch-Podracer-Debug.bps). Der SHA-256 der Eingabedatei ist `8b8a56ea633789637bd0577b7b2139401e2cf8575da18ddcc206d6c131b746e2`.
- Auf die unveränderte Fortschritt-Debug-V2-ROM gehört [Business-Fisch-und-Podracer-DEBUG-V2.bps](../patches/Business-Fisch-und-Podracer-DEBUG-V2.bps). Diese Variante enthält auch die Podracer-Bewegungen. Der SHA-256 der Eingabedatei ist `1df253b87991875470f061fe99ab56304454aa0e59c4c619fe1a1457be405ec3`.

Beide Varianten erzeugen dieselbe ROM. Das Anwenden der BPS-Dateien wurde bytegenau überprüft. Im Emulator wurden der Weg zum Tresen, das Gespräch und das Handelsmenü geprüft. Ein zusätzlicher Test lud die Waren am dritten Tag. Das neue Porträt wurde im geöffneten Notizbuch kontrolliert. Für die Notizbuchaufnahme wurde der Bekanntschaftsstatus in einem vorbereiteten Teststand gesetzt. Der vollständige Kaufabschluss und das Hinterzimmer wurden noch nicht durchgespielt.
