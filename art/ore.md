# A-01 · Erze und Frachtraum

Die [Rohstoff-FAQ](https://board-es.darkorbit.com/threads/faqs-recursos.135689/) und die [Kartenübersicht](https://darkorbitwiki.com/maps/x-1-map/) stützen Prometium und Endurium auf X-1. Ein [Spielerbericht von 2014](https://board-en.darkorbit.com/threads/prometium.66329/) beschreibt verstreute Funde und Häufungen nahe Portalen. Für die damalige Stückzahl, Abstände und Respawnzeiten fehlt eine belastbare Angabe.

In Driftwacht startet das Feld mit zwei Funden westlich der Station und bis zu 360 zufälligen Brocken. Einzelne Stücke und Paare, kein drittes Stück innerhalb von 320 Einheiten. Nach 28 bis 50 Sekunden wird ein neuer Ort außerhalb der direkten Umgebung gewählt. Diese Einstellungen dienen dem Spieltest.

Klick oder Tippen setzt das Anflugziel. Pro Ankunft kommt eine Einheit in den Laderaum. Ein neuer Kurs bricht die Abholung ab. Über Aufträge lässt sich die Rohstoffansicht öffnen. Erze gelten für den laufenden Flug und gehen bei Zerstörung oder Verlassen verloren. Verkauf und Lager an der Station sind offen.

Die [Schiffstabelle](https://board-en.darkorbit.com/threads/ships-faq.114154/) führt 100 für die Phoenix und 1.500 für den Goliath auf. A-01 nutzt aktuell den K2.

## Animation

Mit `python3 art/erz.py flug <Arbeitsordner>` neu rendern (braucht `pip install bpy numpy pillow`). Drei Formen pro Erzart mit je 48 Blickwinkeln ergeben 288 Bilder in einem WebP-Atlas. Die Kamera blickt orthografisch auf die rotierenden Modelle. Festes Licht und wechselnde Flächennormalen erzeugen wandernde Reflexe. Das Spiel überblendet benachbarte Ansichten und zeichnet den kurzen Glanzstern und das farbige Unterlicht separat. Die Renderparameter sind eine Annäherung an die bereitgestellten Bilder und die Aufnahme. Die [Engine-FAQ](https://board-de.darkorbit.com/threads/faq-3d-grafikengine-update.101254/) belegt den Wechsel vom 2D-Client zur optionalen 3D-Engine im Jahr 2015.
