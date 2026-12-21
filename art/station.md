# Startstation A-01

Die Station besitzt beleuchtete Frachtbuchten mit Landebahnen, Kontrolltürme, Kühlrippen und einen Versorgungsmast mit Kühlleitungen. Sie hat drei gestaffelte Ringdecks, einen axialen Versorgungsturm und zwei lange Andockarme. Die Vorlage für die Form war die zweite Benutzerreferenz. Die Ansicht ist orthografisch und bleibt beim Flug fest zur Karte ausgerichtet.

![Station](../assets/orion/station-1536.webp)

Alle Fraktionen starten auf A-01. Das Zentrum der Station liegt bei (9545, 6476) Welteinheiten. Die Textur hat einschließlich transparenter Ränder eine Kantenlänge von 1754 Welteinheiten. Beim Start und nach einer Zerstörung erscheint das Schiff unter dem linken Andockarm bei (9000, 6680). Die Minimap rundet diese Position auf 90/67.

Die kreisrunde Schutzzone hat einen Radius von 1300 Welteinheiten einschließlich der Grenze. Sie sperrt den Laser und stoppt einen laufenden Kampf beim Einflug. Der gelbe Ring auf der Minimap bildet die Grenze im Maßstab der Karte ab. Ein Klick auf das gelbe Quadrat führt zur Stationsmitte. Handel ist noch nicht angebunden.

[Streuner](streuner.md) bewegen sich über die ganze A-01. Alle Flugstrecken, auch beim Folgen und nach einem Respawn, halten mindestens 1600 Welteinheiten Abstand zur Schutzgrenze. Das entspricht einem Abstand von mindestens 2900 Einheiten zur Stationsmitte.

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/station.sh` aufrufen. Optional vor dem Aufruf BLEND_OUT auf einen absoluten Ausgabepfad setzen. Die Station wird mit 4608 Pixeln Kantenlänge berechnet. Für die Karte werden zwei transparente WebP-Dateien mit 1536 und 4096 Pixeln erzeugt. Die hochauflösende Version wird nachgeladen, wenn die Projektion mehr als 1536 Gerätepixel erfordert. Die Andockarme bestehen aus elliptischen Querschnitten mit separaten Panzersegmenten und geschwungenen Leitschienen. Sechs offene Rippen umfassen den Kern und laufen am runden unteren Modul zusammen. Die Decks tragen gerundete Metallprofile. Die Kontrolltürme besitzen verjüngte Schäfte und umlaufende Fenster. Die Geometrie umfasst Wartungsluken und Radarantennen, Schleusentore und die Kennzeichnung der Andockarme. Die Positionslichter liegen auf einer eigenen Ebene unter den Schiffen.

`node tests/station.mjs`, `node tests/streuner.mjs` und `node tests/ship.mjs` prüfen die Koordinaten, die Schutzzone, den Bildwechsel, den Kampf und die Schiffsprojektion.
