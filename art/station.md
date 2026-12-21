# Startstation A-01

Die Station hat drei gestaffelte Ringdecks, einen axialen Versorgungsturm und zwei lange Andockarme. Die Vorlage für die Form war die zweite Benutzerreferenz. Die Ansicht ist orthografisch und bleibt beim Flug fest zur Karte ausgerichtet.

![Station](../assets/orion/station-768.webp)

In station.js liegt das Bildzentrum 325 Welteinheiten links und 24 oberhalb des bisherigen Startpunkts. Alle Fraktionen nutzen vorerst A-01. Gelbe Markierung auf der Minimap anklicken, um zur Station zurückzufliegen. Die Schutzzone sperrt den Laser und stoppt einen laufenden Kampf beim Einflug. Nach rechts gelangt der Pilot auf den Patrouillenkurs des Streuners. Handel ist noch nicht angebunden.

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/station.sh` aufrufen. Optional vor dem Aufruf BLEND_OUT auf einen absoluten Ausgabepfad setzen. Die Station wird mit 2560 Pixeln Kantenlänge berechnet. Für die Karte werden zwei transparente WebP-Dateien mit 768 und 2304 Pixeln erzeugt. Die Positionslichter liegen auf einer eigenen Ebene unter den Schiffen.

`node tests/station.mjs`, `node tests/streuner.mjs` und `node tests/ship.mjs` prüfen die Koordinaten, die Schutzzone, den Bildwechsel, den Kampf und die Schiffsprojektion.
