# A-01 · Meridian V7

Die offene Ringwerft mit geteilten Auslegern, gebogenen Kielspanten und zwei Lastkränen besitzt zwei beleuchtete Hangars, drei Verbindungsbrücken, einen zentralen Leitstand und einen nach unten verjüngten Reaktorkiel. Die Funkbrücke sitzt hinter der freien Kommandokuppel. Die beiden Hallen sind Teil der Grafik. Die Anfluglichter zeigen den Weg zur jeweiligen Einfahrt.

![Station](../assets/orion/meridian-1536.webp)

Alle Fraktionen starten auf A-01. Das Zentrum der Station liegt bei (9545, 6476) Welteinheiten. Der quadratische Darstellungsbereich hat eine Kantenlänge von 2280,2 Welteinheiten. Beim Start und nach einer Zerstörung erscheint das Schiff vor dem linken Ringarm bei (8945, 7056). Die Minimap rundet diese Position auf 89/71.

Die kreisrunde Schutzzone hat einen Radius von 1690 Welteinheiten einschließlich der Grenze. Sie sperrt den Laser und stoppt einen laufenden Kampf beim Einflug. Der gelbe Ring auf der Minimap bildet die Grenze im Maßstab der Karte ab. Ein Klick auf das gelbe Quadrat führt zur Stationsmitte. Handel ist noch nicht angebunden.

[Streuner](streuner.md) bewegen sich über die ganze A-01. Alle Flugstrecken, auch beim Folgen und nach einem Respawn, halten mindestens 1600 Welteinheiten Abstand zur Schutzgrenze. Das entspricht einem Abstand von mindestens 3290 Einheiten zur Stationsmitte.

## Stationsgrafik

Die Vorlage hat 1536 × 1024 Pixel. Maßgeblich ist die projizierte Bildbreite in Gerätepixeln (2280,2 × 1536 / 1650 × Fensterhöhe / 650 × Zoom × Pixeldichte). Über 1536 Pixeln wird die 4096er Textur geladen, über 3000 direkt die 6144er. Bei Ladefehlern der großen Variante bleibt die 4096er als Ersatz. art/meridian.cpp berechnet den 6144 × 4096 großen WebP-Export mit richtungsabhängiger Interpolation aus der Vorlage. Die zusätzliche Geometrie an den Kränen, Toren und Fenstern zeichnet station.js in Bildschirmauflösung. Ursprung der Textur im virtuellen Quadrat von 1650 Einheiten ist (57, 286).

## Archiv der Blender-Version V6

Die Blender-Dateien und station-*.webp gehören zu V6. Das Skript art/station.sh erzeugt ausschließlich die alte Ansicht. Die aktuelle Grafik und ihre Lichtpositionen sind davon unabhängig.
