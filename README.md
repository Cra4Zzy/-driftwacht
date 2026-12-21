# Driftwacht

## 01 · Heimat wählen

Mars, Erde oder Venus anklicken, um das Funksignal zu starten oder zu stoppen. Der Bestätigungsknopf öffnet A-01 für alle drei Fraktionen. Escape beendet den Flug und führt zur Auswahl zurück.

## 02 · Orion Frontier

Klick oder Tippen setzt ein festes Ziel. Gedrückt halten aktualisiert nach 150 ms fortlaufend das Ziel. Beim Loslassen fliegt der Pilot zum letzten Ziel weiter. Mausrad zoomt von 75 bis 150 %, 0 setzt den Zoom zurück. K blendet Position und Maßstab ein. Ein roter Rand markiert die Sektorgrenze.

### Referenz und Abstimmung

- [Community-FAQ](https://w.atwiki.jp/ndarkorbit/pages/22.html) beschreibt normale Karten von 0/0 oben links bis 210/130 unten rechts. Die [deutsche FAQ zur Steuerung](https://board-de.darkorbit.com/threads/faq-steuerung-und-angriff.2731/) beschreibt Klick und Halten. Beides sind spätere Quellen. Eine exakte Kalibrierung für 2009 ist offen.
- Aus den Spielaufnahmen abgeleitet sind eine flache, achsenparallele Ansicht und ein mittiger Flugpunkt. Die Kamera blickt senkrecht auf die Flugfläche. Der sichtbare Winkel des künftigen Schiffs lässt sich beim Rendern separat bestimmen.
- Driftwacht setzt pro Rastereinheit 100 Welteinheiten an. Start 105/65, Tempo 320 Welteinheiten/s, Sichtfeld bei 100 % vertikal 650 Einheiten, horizontal nach Seitenverhältnis. Bei 820 × 650 entspricht ein CSS-Pixel einer Welteinheit. Zoom, Randstopp und Tiefenstaffelung sind eigene Entscheidungen.
- flight.js enthält Maßstab, Richtung und Bewegung. orion.js zeichnet den Hintergrund aus assets/orion und die drei Sternschichten. Die Blickrichtung des Piloten wird in Radiant ab rechts im Uhrzeigersinn gemessen. Die Archive in assets/classic und assets/backgrounds bleiben erhalten.

Test mit Node 24 über `node tests/flight.mjs`. Der frühere Spielstand liegt im Branch archiv/v0.9.19-vor-neustart.

## 03 · Goliath

Das Modell ist anhand der bereitgestellten klassischen Spielbilder neu aufgebaut. Alle Fraktionen fliegen in A-01 vorerst dasselbe Schiff. Die Flugwerte bleiben unverändert.

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/render.sh` ausführen. Die Kamera blickt aus (0, −6, 9) orthografisch auf das Modell. 64 Ansichten mit fester Beleuchtung werden in einem transparenten WebP mit 8 × 8 Feldern zusammengefasst. Feld 0 zeigt nach oben. ship.js gleicht die perspektivische Verkürzung bei der Richtungswahl aus und zeichnet den Schub am Düsenende. Tests über `node tests/ship.mjs`.
