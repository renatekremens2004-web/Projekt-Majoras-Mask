# Joko und Klaas, Tag 1

`actor.c` ist der neue native Actor 0x2B. `actor.o` wurde mit Zig 0.14.1 / Clang 19.1.7 für MIPS2, O32 und Hardware-Gleitkomma mit 32-Bit-FPU-Registern erzeugt. Das entspricht dem hier verwendeten R4300-Aufrufschema. Lokale Sprünge werden beim Bau in relative Sprünge umgesetzt; die vier Profilzeiger werden durch den normalen Overlay-Lader umgesetzt.

Bauen: `python3 build.py AUSGANGSROM.z64 ORIGINAL-PAL-REV1.z64 AUSGABEORDNER`. Die Ausgangs-ROM ist die letzte Bernd-Fassung einschließlich Sumpf-Abstand-Fix. Die Original-ROM liefert ausschließlich die ursprüngliche Bombenmaske. Die vorhandenen Bond- und Kopftexturen werden relativ aus `assets/Joko-Klaas-Modellprobe` gelesen. Pillow und NumPy werden benötigt. Zum Neukompilieren `ZIG` auf Zig 0.14.1 setzen und `compile.sh` ausführen.

`test_schedule.py AUSGABEORDNER` benötigt Unicorn. `integrity.py AUSGANGSROM.z64 AUSGABEORDNER` prüft die erhaltenen NPC-Listen, Objektbanken, deutschen Texte und den Update-BPS. `font_widths.h` enthält die verwendeten originalen Textbreiten. Der vollständige portable Neubau wurde bytegenau mit der getesteten ROM verglichen.

`demo.c`, `walk.c` und `bar_spawn.py` dokumentieren die Aufnahmewerkzeuge dieser Sitzung. Sie hängen von den lokalen Libretro-/EGL-Dateien ab. Die endgültige Baraufnahme verwendet einen separaten Aufnahmebuild: Link startet auf dem Boden der unteren Ebene mit der normalen Idle-Startaktion (B), nahe den Gesprächspartnern. Die veröffentlichte ROM behält sämtliche ursprünglichen Link-Einstiege bei. Die Dialoge und Kameras stammen aus dem Spiel; es wird keine freie Kamera benutzt. Die anderen Aufnahmen laden die veröffentlichte ROM und bereiten nur den Testspielstand beziehungsweise Links Position vor.

Der Testspielstand braucht eine gültige Datei-Nummer und bereits gesehene Einführungen. Der ungültige Dateiplatz aus der Titelvorführung führte bei frühen Aufnahmeversuchen zum Flash-Schreibfehler `sys_flashrom.c:275`. Diese Versuche gehören nicht zu den veröffentlichten Videos.
