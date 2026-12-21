# Streuner auf A-01

[Fliegen](https://cra4zzy.github.io/-driftwacht/) · [Drehen und in Spielgröße prüfen](streuner.html)

![Streuner aus drei Richtungen](streuner.png?v=4)

Auf A-01 verteilen sich zu Flugbeginn 120 Streuner. Fliege in eine beliebige Richtung aus der Schutzzone heraus. Die ersten 16 Kartenkästchen hinter der Grenze bleiben frei. Klicke ein Schiff an oder wähle mit T zunächst den nächsten sichtbaren Gegner. Erneutes Drücken wechselt das Ziel. Der rote Ring, die grüne Hülle und der blaue Schild erscheinen zusammen. Laserangriff und Strg schalten das Feuer ein und aus. Esc löst zuerst die Auswahl. Ohne Ziel geht es mit Esc zurück zur Fraktionswahl.

## Belege und Grenzen

Die drei Spielbilder bestimmen die kompakte Silhouette, die helle Panzerung, den blauen Schub, den Namen und die Zielmarkierung. Die Modellaufnahme und die große Farbansicht ergänzen verdeckte Teile. Die spätere offizielle [NPC-FAQ](https://board-de.darkorbit.com/threads/faq-npc-daten-mit-bildern.2812/) nennt 800 Trefferpunkte, 400 Schild, 10–20 Schaden und die Abschusswerte. Die [Steuerungs-FAQ](https://board-de.darkorbit.com/threads/faq-steuerung-und-angriff.2731/) beschreibt die Zielwahl und den Laser als umschaltbaren Angriff. Die Quellen belegen keine exakten Renderparameter von 2009. Der Code ist eine eigene Umsetzung.

Die [englische NPC-Tabelle](https://board-en.darkorbit.com/threads/npc-standard-aliens.1005/) nennt Tempo 270. Für A-01 gilt eine eigene Umrechnung anhand des sichtbaren Flugs. In Teil 2 der Aufnahme bei 02:56–02:57,5 bewegt sich der linke Streuner bei ruhender Kamera rund 90 Pixel über ein etwa 445 Pixel hohes Spielfeld. Bei 650 Einheiten Sichthöhe und Standardzoom verwenden wir deshalb 96 Einheiten pro Sekunde für freien Flug und Kampf. Das ist eine visuelle Annäherung. Die deutsche FAQ beschreibt friedliche Streuner, die Spielern folgen. Die Anzahl von 120 und die Entfernungen sind Einstellungen für Driftwacht. Eine feste Anzahl für die Startkarte von 2009 ist nicht belegt.

## Verhalten auf A-01

Die Verteilung ist ein Spieltest für Driftwacht. Die Aufnahme zeigt wechselnde Dichte und mehrere stehende Schiffe. Aus ihr lassen sich keine historischen Anteile ableiten.

- 72 Einzelgänger suchen Ziele im Umkreis von 300 bis 550 Einheiten um ihren jeweiligen Spawn.
- 36 Streuner teilen sich zwölf Gebiete mit je zwei, drei oder vier Schiffen. Jedes wählt eigene Ziele bis zu 260 Einheiten vom Mittelpunkt entfernt.
- 12 Fernflieger erkunden die Karte auf langen Strecken ohne festen Mittelpunkt.
- Ortsgebundene Streuner pausieren zwischen den Flügen für ein bis sechs Sekunden. Ein Angriff unterbricht die Pause. Danach suchen sie wieder Ziele im eigenen Gebiet.

Beim Einflug in einen Radius von 360 Einheiten hat ein bewegter Pilot eine Chance von 58 Prozent, die Aufmerksamkeit eines Streuners zu wecken. Höchstens einer nähert sich friedlich für 1,2 bis 2,3 Sekunden. Bei Stillstand, mehr als 590 Einheiten Abstand, Schutzzone oder Kampf endet die Neugier. Zwischen zwei Reaktionen liegen mindestens sieben Sekunden. Die Zielwahl allein startet keinen Angriff. Es gibt keine feste Grenze für gleichzeitig sichtbare Streuner. Erst ein abgefeuerter Laser löst beim beschossenen Schiff Gegenfeuer und einen Anflug aus. Es fliegt an einem festen Punkt vorbei und plant danach den nächsten Anflug. Vier Sekunden nach dem letzten Schuss, bei über 900 Einheiten Abstand oder beim Eintritt in die Schutzzone endet die Verfolgung. Diese Werte dienen der Abstimmung für Driftwacht. Die Schiffe teilen sich die Bilddateien. Nur die sichtbaren Schiffe benötigen eigene Zeichenpuffer.

Jeder Abschuss löst genau einen Respawn nach sechs Sekunden aus. Die Ersatzposition liegt mindestens 1300 Einheiten vom Piloten entfernt. Ein Wechsel des Ziels beendet den Angriff. Schon abgefeuerte Laserschüsse treffen weiterhin ihr ursprüngliches Ziel.

Für den aktuellen Flug gelten 60 Laserschaden pro Treffer, 0,65 Sekunden Abstand, 470 Einheiten Reichweite, 50 Prozent Schildanteil bis zur Entleerung und sechs Sekunden bis zum neuen Streuner. Die Kampfwerte des K2 sind vorläufig. Der Streuner reagiert auf Beschuss. Credits, Erfahrung, Ehre und Iridium zählen bis zum Verlassen des Flugs. Es gibt noch keine dauerhafte Speicherung, Frachtbox oder Raketenfunktion.

## Größe und historische Einordnung

Bei Sekunde 7 der Aufnahme vom 21. Dezember um 15.54 Uhr waren die sichtbaren Schiffe etwa 174 und 245 Pixel breit. Das einzelne Bild zeigt zwei unterschiedliche Ausrichtungen bei vergrößerter Ansicht. Es ist kein allgemeiner Skalierungsfaktor.

Die offiziellen [Ankündigungen zum Grafikwechsel](https://board-en.darkorbit.com/threads/news-on-the-new-3d-graphics-engine-update-public-testing-tuesday-16-june-2015.102258/) dokumentieren für 2015 die bis dahin vorhandene 2D-Darstellung und den neuen optionalen 3D-Modus. Weder dort noch im [Eintrag zum Streuner](https://board-de.darkorbit.com/threads/faq-npc-daten-mit-bildern.2812/) ist die Produktionsgeometrie oder das Größenverhältnis zum Goliath K2 von 2009 dokumentiert. Die hier verwendeten Werte sind Driftwacht-Einstellungen.

Bei 650 Pixeln Fensterhöhe, ausreichender Breite und Standardzoom hat der K2 ein Bildfeld von 222 Pixeln. Das Sichtmaß der 64 Richtungen beträgt im Mittel etwa 171 Pixel Breite. Der Streuner erhält 36 Prozent des K2-Bildfelds, also 80 Pixel gegenüber zuvor 127. Für den Vergleich werden die transparenten Ränder bei 25 Prozent Alpha abgeschnitten. Zielring und Name sind davon unabhängig. Die Kamera des Streuners bleibt bei einer orthografischen Projektion mit dem Faktor 0,78.

## Flug und Renderverfahren

Der Streuner hat 146.898 Mesh-Dreiecke im Blender-Modell, zusätzlich Bézier-Leitungen. Die Kamerawinkel sind in 128 Schritten zu 2,8125 Grad gerendert. Der Client interpoliert die beiden benachbarten Ansichten mit vormultipliziertem Alpha in einem transparenten Puffer. Er führt die Düse kontinuierlich mit und behält Nachkommastellen der Schiffsposition bis zur Anzeige. Die Drehung bei Zielwechsel läuft über den kürzesten Winkel. Im leeren, ruhenden Sichtfeld genügt eine Aktualisierung etwa alle 100 Millisekunden. Der unbewegte Hintergrund kann wiederverwendet werden.

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/streuner.sh` aufrufen. Optional BLEND_OUT auf den absoluten Zielpfad einer neuen .blend-Datei setzen. Cycles berechnet 512 × 512 Pixel mit 16 Samples. Vier HD-Dateien enthalten je 32 Ansichten, die kompakte Version alle 128 mit je 160 × 160 Pixeln. Das neue HD-Format bleibt größer als die maximale Anzeige von 276 Gerätepixeln.

`node tests/traffic.mjs` prüft die Verteilung, Abstände und zeitversetzten Respawns. `node tests/streuner.mjs` prüft Flug, Darstellung und Kampf mit simulierten Bildraten von 30 bis 144 Hz. `node tests/ship.mjs` prüft den unveränderten K2.
