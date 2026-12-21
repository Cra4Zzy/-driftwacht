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

## 03 · Goliath K2

![Drei Ansichten des K2](art/k2.png)

Basis ist das bereitgestellte Modell Goliath_Detailed_Merged.stl mit 1.468.406 Dreiecken. Die STL bleibt außerhalb des Repositorys. Der Import verwendet die unveränderte Geometrie, richtet den Bug nach oben aus und glättet die Flächennormalen. Die silberne Lackierung, Cockpitverglasung, Beleuchtung und der Schub sind für Driftwacht ergänzt. Alle drei Fraktionen verwenden vorerst den K2 mit gleichen Flugwerten.

### Rendern

Blender 4.3 und ImageMagick aus dem Projektverzeichnis aufrufen.

```sh
GOLIATH_STL=/absoluter/Pfad/Goliath_Detailed_Merged.stl sh art/render.sh
node tests/flight.mjs
node tests/ship.mjs
```

Die orthografische Kamera steht bei (0, −6, 9) und erfasst ein Quadrat der Breite 16. Die 64 Ansichten mit fester Beleuchtung werden in 832 × 832 Pixeln gerendert. Vier WebP-Dateien mit jeweils 16 Feldern speichern die HD-Ansichten in 768 × 768 Pixeln. Das kompakte 8 × 8-WebP dient während des Ladens oder bei Netzfehlern als Vorschau. Feld 0 zeigt nach oben. ship.js gleicht die Verkürzung bei der Richtungswahl aus, projiziert beide Düsenmittelpunkte auf die Flugfläche und zeichnet den Schub hinter dem Heck.

### Größe

Das Bildfeld ist bei 500 × 430 und 100 % Zoom 120 × 120 Pixel groß, mit transparentem Rand. Die Silhouette hängt von der Blickrichtung ab. Die Grenzen von 240 CSS-Pixeln bei 100 % und 360 bei 150 % sind eine Abstimmung für Driftwacht. Die Renderwerte des Clients von 2009 sind nicht verifiziert. Die HD-Ansicht wird auf ganze Gerätepixel ausgerichtet und höchstens in ihrer nativen Auflösung gezeichnet.
