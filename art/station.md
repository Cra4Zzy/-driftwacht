# A-01 · Meridian V6

Die offene Ringwerft mit geteilten Auslegern, gebogenen Kielspanten und zwei Lastkränen besitzt zwei beleuchtete Hangars, drei Verbindungsbrücken, einen zentralen Leitstand und einen nach unten verjüngten Reaktorkiel. Die Funkbrücke sitzt hinter der freien Kommandokuppel. Die beiden Hallen sind Teil der Grafik. Die Anfluglichter zeigen den Weg zur jeweiligen Einfahrt.

![Station](../assets/orion/station-1536.webp)

Alle Fraktionen starten auf A-01. Das Zentrum der Station liegt bei (9545, 6476) Welteinheiten. Die Textur hat einschließlich transparenter Ränder eine Kantenlänge von 2280,2 Welteinheiten. Beim Start und nach einer Zerstörung erscheint das Schiff vor dem linken Ringarm bei (8945, 7056). Die Minimap rundet diese Position auf 89/71.

Die kreisrunde Schutzzone hat einen Radius von 1690 Welteinheiten einschließlich der Grenze. Sie sperrt den Laser und stoppt einen laufenden Kampf beim Einflug. Der gelbe Ring auf der Minimap bildet die Grenze im Maßstab der Karte ab. Ein Klick auf das gelbe Quadrat führt zur Stationsmitte. Handel ist noch nicht angebunden.

[Streuner](streuner.md) bewegen sich über die ganze A-01. Alle Flugstrecken, auch beim Folgen und nach einem Respawn, halten mindestens 1600 Welteinheiten Abstand zur Schutzgrenze. Das entspricht einem Abstand von mindestens 3290 Einheiten zur Stationsmitte.

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/station.sh` aufrufen. Optional vor dem Aufruf BLEND_OUT auf einen absoluten Ausgabepfad setzen. Die Station wird mit 4608 Pixeln Kantenlänge berechnet. Für die Karte werden zwei transparente WebP-Dateien mit 1536 und 4096 Pixeln erzeugt. Die hochauflösende Version wird nachgeladen, wenn die Projektion mehr als 1536 Gerätepixel erfordert. Die orthografische Kamera befindet sich bei (1,06 | −25,978 | 11,46) mit einer Bildbreite von 24 Einheiten. Nach Änderungen die drei Koordinatenlisten aus der Ausgabe ANCHORS von art/check-station.py in station.js übernehmen.

`node tests/station.mjs`, `node tests/streuner.mjs` und `node tests/ship.mjs` prüfen die Koordinaten, die Schutzzone, den Bildwechsel, den Kampf und die Schiffsprojektion.

## Geometrie prüfen

Die in Blender 4.3.2 ausgewertete Szene umfasst 38.062.768 Dreiecke inklusive der instanzierten Baugruppen. Jedes ausgewertete Mesh nur einmal gezählt ergibt 7.233.460 Dreiecke. Die Ringsegmente, Druckschotts, Querfugen, Kabeltrassen und Brückenkupplungen sind als verknüpfte Sammlungen angelegt. Änderungen an einer Quelle wirken sich auf alle zugehörigen Instanzen aus.

Mit `blender -b Driftwacht-A01-Meridian-V6.blend --python-exit-code 1 -P art/check-station.py` werden die Dreiecke der Szene gezählt und die Bildpositionen der Referenzlichter für den Test in `tests/station.mjs` ausgegeben. Im Browser werden nur die vorberechneten WebP-Grafiken und die animierten Lichter verwendet.
