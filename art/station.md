# Startstation A-01

Die Station hat drei gestaffelte Ringdecks, einen axialen Versorgungsturm und zwei lange Andockarme. Die Vorlage für die Form war die zweite Benutzerreferenz. Die Ansicht ist orthografisch und bleibt beim Flug fest zur Karte ausgerichtet.

![Station](../assets/orion/station-768.webp)

Alle Fraktionen starten auf A-01. Das Zentrum der Station liegt bei (9545, 6476) Welteinheiten. Die Textur hat einschließlich transparenter Ränder eine Kantenlänge von 1754 Welteinheiten. Beim Start und nach einer Zerstörung erscheint das Schiff unter dem linken Andockarm bei (9000, 6680). Die Minimap rundet diese Position auf 90/67.

Die kreisrunde Schutzzone hat einen Radius von 1000 Welteinheiten einschließlich der Grenze. Sie sperrt den Laser und stoppt einen laufenden Kampf beim Einflug. Der gelbe Ring auf der Minimap bildet die Grenze im Maßstab der Karte ab. Ein Klick auf das gelbe Quadrat führt zur Stationsmitte. Handel ist noch nicht angebunden.

Der Streuner erscheint östlich der Station bei (10745, 6476), zwei Kartenkästchen außerhalb der Schutzzone. Seine gesamte Patrouille hält diesen Mindestabstand von 200 Welteinheiten ein.

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/station.sh` aufrufen. Optional vor dem Aufruf BLEND_OUT auf einen absoluten Ausgabepfad setzen. Die Station wird mit 2560 Pixeln Kantenlänge berechnet. Für die Karte werden zwei transparente WebP-Dateien mit 768 und 2304 Pixeln erzeugt. Die Positionslichter liegen auf einer eigenen Ebene unter den Schiffen.

`node tests/station.mjs`, `node tests/streuner.mjs` und `node tests/ship.mjs` prüfen die Koordinaten, die Schutzzone, den Bildwechsel, den Kampf und die Schiffsprojektion.
