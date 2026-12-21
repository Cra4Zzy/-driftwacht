# Streuner · Flugvorschau

[Auf A-01 ansehen](https://cra4zzy.github.io/-driftwacht/?npc=1). Nach der Fraktionswahl fliegt ein Streuner in 19 Sekunden einmal um den Startpunkt 105/65. Die Route bleibt dort, wenn der Pilot wegfliegt. Ohne den URL-Parameter npc=1 sind die Vorschau und ihre Bilddateien deaktiviert.

![Streuner aus drei Richtungen](streuner.png)

Das Modell wurde anhand der zwei Ansichten und der Drehaufnahme konstruiert. Die höher liegenden Heckgondeln, die tieferen vorderen Einläufe, der rote Bug und die Querstrebe sind getrennte Bauteile. Die vier Schubstrahlen werden im Flug hinter dem Rumpf gezeichnet. Der Prototyp hat keine Trefferbox, Kampfwerte oder Beute.

## Reproduktion

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/streuner.sh` aufrufen. Optional vor dem Aufruf BLEND_OUT auf den absoluten Zielpfad einer neuen .blend-Datei setzen. `node tests/streuner.mjs` prüft die Richtung, den geschlossenen Kurs, die Positionen aller vier Düsen und die Bildausschnitte.

Wie beim K2 werden 64 Ansichten mit orthografischer Kamera und Projektionsfaktor 0,7 gerendert. Cycles berechnet 864 × 864 Pixel mit 18 Samples, gespeichert werden 768 × 768 Pixel pro HD-Bild. Für die Spielgröße sind 61 % des K2-Bildfelds angesetzt. Die Größe ist aus den Vorlagen geschätzt.
