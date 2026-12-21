# Streuner auf A-01

[Fliegen](https://cra4zzy.github.io/-driftwacht/) · [Drehen und in Spielgröße prüfen](streuner.html)

![Streuner aus drei Richtungen](streuner.png?v=3)

Der Streuner ist nach der Fraktionswahl automatisch bei 105/65 unterwegs. Ein Klick auf das Schiff oder T wählt das Ziel. Der rote Ring, die grüne Hülle und der blaue Schild erscheinen zusammen. Laserangriff und Strg schalten das Feuer ein und aus. Esc löst zuerst die Auswahl. Ohne Ziel geht es mit Esc zurück zur Fraktionswahl.

## Belege und Grenzen

Die drei Spielbilder bestimmen die kompakte Silhouette, die helle Panzerung, den blauen Schub, den Namen und die Zielmarkierung. Die Modellaufnahme und die große Farbansicht ergänzen verdeckte Teile. Die spätere offizielle [NPC-FAQ](https://board-de.darkorbit.com/threads/faq-npc-daten-mit-bildern.2812/) nennt 800 Trefferpunkte, 400 Schild, 10–20 Schaden und die Abschusswerte. Die [Steuerungs-FAQ](https://board-de.darkorbit.com/threads/faq-steuerung-und-angriff.2731/) beschreibt die Zielwahl und den Laser als umschaltbaren Angriff. Die Quellen belegen keine exakten Renderparameter von 2009. Der Code ist eine eigene Umsetzung.

Für den aktuellen Flug gelten 60 Laserschaden pro Treffer, 0,65 Sekunden Abstand, 470 Einheiten Reichweite, 50 Prozent Schildanteil bis zur Entleerung und sechs Sekunden bis zum neuen Streuner. Flugroute und Werte des K2 im Kampf sind vorläufig. Der Streuner reagiert auf Beschuss. Credits, Erfahrung, Ehre und Iridium zählen bis zum Verlassen des Flugs. Es gibt noch keine dauerhafte Speicherung, Frachtbox oder Raketenfunktion.

## Darstellung

Orthografische Kamera mit Projektionsfaktor 0,78 und etwa 51,3° über der Flugfläche. Die Funktion npcPose korrigiert die Flugrichtung vor der Auswahl einer der 64 Ansichten. Die Düse sitzt bei −3,62 / 0 / 1,07 im Modell. Der K2 behält seine eigene Projektion. Bei 650 Pixeln Fensterhöhe, ausreichender Breite und Standardzoom ist das Bildfeld 127 Pixel breit, der Zielring hat 122 Pixel Durchmesser. Der sichtbare Umriss variiert mit der Richtung.

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/streuner.sh` aufrufen. Optional BLEND_OUT auf den absoluten Zielpfad einer neuen .blend-Datei setzen. Cycles berechnet 864 × 864 Pixel mit 18 Samples. Die HD-Bilder sind 768 × 768 Pixel groß, die kompakte Variante 256 × 256 Pixel.

`node tests/streuner.mjs` prüft Flug, Darstellung und Kampf. `node tests/ship.mjs` prüft den K2 unabhängig davon.
