# A-01 · Meridian V8

Die offene Ringwerft mit geteilten Auslegern, gebogenen Kielspanten und zwei Lastkränen besitzt zwei beleuchtete Hangars, drei Verbindungsbrücken, einen zentralen Leitstand und einen nach unten verjüngten Reaktorkiel. Die Funkbrücke sitzt hinter der freien Kommandokuppel. Die beiden Hallen sind Teil der Grafik. Die Anfluglichter zeigen den Weg zur jeweiligen Einfahrt.

![Station](../assets/orion/v8/1536.webp)

Alle Fraktionen starten auf A-01. Das Zentrum der Station liegt bei (9545, 6476) Welteinheiten. Der quadratische Darstellungsbereich hat eine Kantenlänge von 2280,2 Welteinheiten. Beim Start und nach einer Zerstörung erscheint das Schiff vor dem linken Ringarm bei (8945, 7056). Die Minimap rundet diese Position auf 89/71.

Die kreisrunde Schutzzone hat einen Radius von 1690 Welteinheiten einschließlich der Grenze. Sie sperrt den Laser und stoppt einen laufenden Kampf beim Einflug. Der gelbe Ring auf der Minimap bildet die Grenze im Maßstab der Karte ab. Ein Klick auf das gelbe Quadrat führt zur Stationsmitte. Handel ist noch nicht angebunden.

[Streuner](streuner.md) bewegen sich über die ganze A-01. Alle Flugstrecken, auch beim Folgen und nach einem Respawn, halten mindestens 1600 Welteinheiten Abstand zur Schutzgrenze. Das entspricht einem Abstand von mindestens 3290 Einheiten zur Stationsmitte.

## Stationsgrafik

V8 kombiniert acht neu generierte Teilansichten mit der vorhandenen Silhouette. Der Reaktorkiel ist in beiden Übersichten und in tile-11.webp enthalten. Die Teilbilder wurden für den Export skaliert und an den Übergängen eingeblendet. Kein nativer 9K-Blender-Render. Die Auslieferung besteht aus 1536 und 4096 Pixel breiten Übersichten sowie sechs Kacheln zu 3072 × 3072 Pixeln (zusammen 9216 × 6144). Oberhalb von 4096 projizierten Gerätepixeln lädt station.js die sichtbaren Kacheln und hält sie für weitere Besuche im Speicher. Bis sie eintreffen, zeigt die Station den passenden Ausschnitt der Übersicht. Die Lichtkoordinaten bleiben im Bezugssystem der ursprünglichen Grafik. art/meridian.cpp gehört zur alten V7.

## Archiv der Blender-Version V6

Die Blender-Dateien und station-*.webp gehören zu V6. Das Skript art/station.sh erzeugt ausschließlich die alte Ansicht. Die aktuelle Grafik und ihre Lichtpositionen sind davon unabhängig.
