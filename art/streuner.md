# Streuner · Flugvorschau V2

[Auf A-01 ansehen](https://cra4zzy.github.io/-driftwacht/?npc=1&v=2). Nach der Fraktionswahl fliegt der Streuner in 19 Sekunden einmal um den Startpunkt 105/65. Die Route bleibt dort, wenn der Pilot wegfliegt. Ohne den URL-Parameter npc=1 bleiben Vorschau und Bilddateien deaktiviert.

![Streuner aus drei Richtungen](streuner.png?v=2)

## Abgleich mit den Vorlagen

Die Seitenansicht der Drehaufnahme bei etwa 17,65 Sekunden zeigt die beiden Gondelachsen in verschiedenen Höhen. Ihr sichtbarer Höhenabstand beträgt grob 1,5 Gondeldurchmesser. Der Abstand im Modell ist jetzt 3,10 Einheiten bei 2,26 Einheiten Gehäusedurchmesser. Der Achsabstand in Längsrichtung beträgt 4,89 Einheiten. Die große Farbansicht bestimmt die Metalltöne, den Bug und die Einlassgitter. Die kleine Spielansicht liefert die ungefähre Breite bei seitlichem Flug.

Die orthografische Kamera steht 23,58° über der Flugfläche. Der Projektionsfaktor 0,4 entspricht dem Sinus dieses Winkels. Die Funktion npcPose rechnet die Bildschirmrichtung vor der Bildauswahl in die Modelldrehung zurück. Der K2 behält seine eigene Kamera. Die 64 Ansichten, die Kamerawerte und der Größenfaktor 0,68 sind Einstellungen für Driftwacht. Historische Renderparameter von 2009 sind nicht belegt.

Bei 650 Pixeln Fensterhöhe, ausreichender Breite und Standardzoom ist das Bildfeld 151 Pixel breit. Der sichtbare Rumpf mit Gondeln nimmt seitlich ungefähr 98 Pixel ein. Die vier Triebwerksöffnungen gehören zum gerenderten Modell. Der Sektor zeichnet den NPC über den Sternen und unter dem Spielerschiff. Kampf und Beute gehören nicht zur Grafikvorschau.

## Reproduktion

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/streuner.sh` aufrufen. Optional vor dem Aufruf BLEND_OUT auf den absoluten Zielpfad einer neuen .blend-Datei setzen. Cycles berechnet 864 × 864 Pixel mit 18 Samples. Die HD-Bilder sind 768 × 768 Pixel groß, die kompakte Variante 256 × 256 Pixel.

`node tests/streuner.mjs` prüft den Kurs, die Projektion, die Bildausschnitte, den Wechsel auf HD und das Ausblenden außerhalb der Route. `node tests/ship.mjs` prüft den K2 unabhängig davon.
