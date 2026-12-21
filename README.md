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

Mit Blender 4.3 und ImageMagick aus dem Projektverzeichnis `sh art/render.sh` ausführen. Die Kamera blickt aus (0, −6, 9) orthografisch auf das Modell. Die 64 Ansichten mit fester Beleuchtung werden je mit 832 × 832 Pixeln gerendert. Vier transparente WebP-Dateien mit je 4 × 4 Feldern speichern die Ansichten mit 768 × 768 Pixeln. Das kompakte 8 × 8-WebP dient während des Ladens und bei Netzfehlern als Vorschau. Feld 0 zeigt nach oben. ship.js gleicht die perspektivische Verkürzung bei der Richtungswahl aus und zeichnet den Schub am Düsenende. Tests über `node tests/ship.mjs`.

### Größenabgleich

Im bereitgestellten 500 × 430-Spielbild belegt der nach unten gerichtete Rumpf einschließlich Flügeln ungefähr 70 × 80 Pixel. Bei derselben Fenstergröße und 100 % Zoom ist das Bildfeld in Driftwacht 120 × 120 Pixel groß, mit transparentem Rand. Die Grenzen von 240 CSS-Pixeln bei 100 % und 360 bei 150 % sind eine Abstimmung für Driftwacht. Die internen Renderwerte des Clients von 2009 sind nicht verifiziert.

Die HD-Ansicht wird auf ganze Gerätepixel ausgerichtet. Bei 1920 × 1080 und 150 % Zoom werden auf einem Display mit doppelter Pixeldichte 720 × 720 Quellpixel als Zielgröße benötigt. Die HD-Quelle wird auch bei höheren Auflösungen höchstens in ihrer nativen Größe gezeichnet.

Beide Renderings zeigen dieselbe Richtung bei gleicher Ausgabegröße. Links die frühere Fassung, rechts die HD-Fassung. Diese Vergrößerung dient dem Detailvergleich.

![Vergleich der Renderauflösung](art/goliath-vergleich.png)
