# Driftwacht

## Aufbau

- `daten.js` enthält alle Namen und Spielwerte, `daten.md` ihre Herkunft. Andere Module wiederholen keine Zahl.
- `equipment.js` und `hangar/profile.js` verwalten Schiff, Ausrüstung und Konto. Spielstände liegen unter `driftwacht.v4.*`. Ältere Stände werden einmal übernommen und bleiben unverändert liegen. Wer schon gespielt hat, behält die Goliath K2.
- `encounter.js`, `traffic.js` und `loot.js` rechnen Kampf, Flugverkehr und Fracht. `orion.js` zeichnet und steuert den Flug, `gates.js` die Sprungtore.
- `hud.js` und `deck.js` bilden das Cockpit auf der gezeichneten Leiste `assets/hud/deck.webp`. `trayOf()` in `hud.js` legt fest, was in den Feldern unter Laserwahl, Raketenwahl und Extras liegt. Die Taste Torsprung klappt nur am Sprungtor auf.
- `hangar.js`, `hangar/views.js`, `hangar.css` und `watch.css` bilden den Hangar auf den Bildern in `assets/watch`.
- `sync()` in `orion.js` übergibt den Spielzustand ans Cockpit, `act()` nimmt jeden Knopf und jede Taste entgegen. Die Tastenbelegung steht in `hud.js` unter `keys`.
- Schiffe, Module, Munition, Drohnen, Booster und das Sprungtor sind eigene Modelle. `python3 art/modelle.py [id ...]` baut sie aus `art/teile1.py`, `art/teile2.py`, `art/munition.py`, `art/antriebe.py` und `art/schiffe.py` nach `assets/modelle` (braucht `pip install bpy numpy`).
- `hangar/modell.js` zeichnet diese Modelle mit WebGL 2, `hangar/preview.js` dreht sie im Hangar. `node art/bild.cjs` druckt mit demselben Zeichner die Flugbilder (`ships`), Produktbilder (`items`) und Sprungtore (`gate`).
- Alle Teile im Shop und die Drohnen rendern `art/laden.py` und `art/regal.py` mit `drehen <id ...>` (Blender Cycles, `pip install bpy`) aus den Bausteinen in `art/haut.py`, `art/werft.py` und `art/entwurf.py`: 64 Drehansichten nach `assets/dreh`, Produktbild nach `assets/module`.py` (weiches Drehen). `python3 art/halle.py` rendert die Stahlhalle hinter Teilen und Schiffen. `art/schmiede.py` und `art/entwurf.py` enthalten Schiffsentwürfe, die noch nicht im Spiel sind.

Neuer Look für den Shop: `art/guss.py` (echte Rundungen, dunkles Metall, Glas, Studiolicht aus weichen Lampen) und `art/muster.py` (Munition, Antriebe, Entwürfe für den Rest). Im Spiel sind daraus Munition und Antriebe, gedruckt mit `python3 art/muster.py drehen <id ...>` und `python3 art/dreh-weg.py <id ...>`. Die vier Laser bleiben aus `art/laden.py`.
- Schiffe: `art/bau.py` ist der Baukasten (Rumpfblöcke, Cockpits, Gondeln, Tanks, Kühler, Geschütze), `art/flotte10.py` baut die Flotte vom schwächsten zum stärksten Schiff. `python3 art/flotte10.py bild.png 760 phoenix@25@alle` zeigt einen Entwurf, `python3 art/flotte10.py druck <id>` druckt Rumpf, Waffenteile und Kartenbild, `python3 art/dreh-weg.py schiff <id>` rechnet das weiche Drehen. In `daten.js` bekommt das Schiff `printed:true`. Fertig sind Phoenix, Yamato und Defcom.

Schiff 1 (Phoenix) kommt aus der neuen Werkstatt `art/hart.py`: Jede Platte, Lamelle, Schraube und Leitung ist ein eigenes Teil mit gefaster Kante, Schmutz und Abrieb rechnet der Renderer pro Bildpunkt. Der Bauplan steht in `art/schiff1.py`. Einzelne Waffenteile nachdrucken: `python3 art/flotte10.py druck phoenix@m`.

Laser und Drohnen (je sechs Stufen) stehen in `art/laden.py`, ebenfalls aus `art/hart.py`. `python3 art/laden.py drehen lf1 flax-3` druckt einzelne neu, danach für Laser `python3 art/dreh-weg.py lf1`. Im Flug nimmt `schwarm.js` dieselben Bögen und skaliert sie einmal auf Bildschirmgröße.

Die übrigen Shop-Teile (Antriebe, Schilde, Booster, Extras, Munition, Raketen) stehen in `art/regal.py`, gedruckt mit `python3 art/regal.py drehen <id ...>`, danach `python3 art/dreh-weg.py <id ...>`. Leuchtende Teile bekommen in `art/ware.py` einen zweiten Druck ohne Lampen, aus dem der Lichtschein entsteht. Schiff 2 (Yamato) steht in `art/schiff2.py`.
- `python3 art/tafel.py` rendert die Hangarbucht und die Stahlkonsolen hinter Start, Übersicht, Aufträgen, Hilfe, Konto und Clan.
- Laserschüsse (`effects.js`): `color` und `full` je Munition in `daten.js`. `full` gilt, sobald jeder Laserplatz des Schiffs ein LF-3 trägt.
- Drohnen (`drohnen.js`, Werte in `daten.js`): sechs Stufen mit eigenem Aussehen, 2 % Laserschaden und 4 % Schild je Stufe für das, was in der Drohne steckt. Verliert man das Schiff, nehmen sie Schaden, bei 100 % sind sie weg. Eine Reparatur kostet eine Stufe. Apis und Zeus sind die neunte und zehnte Drohne. `schwarm.js` zeichnet die Formation im Flug.
- Waffen am Rumpf zeigen, was wirklich eingebaut ist (`loadout` in `fittings.js`): ohne Laser leere Halterungen, mit dem ersten Laser zwei Seitenrohre, ab der Hälfte der Plätze (mindestens drei Laser) vier, ab der Hälfte der Plätze mit LF-3 die Mittelkanone, mit Raketen an Bord der Werfer. Die Grenzen sind eigene Werte und stehen als `armament` in `daten.js`. Schüsse und Raketen starten an diesen Teilen.
- `art/waffen.py` baut Halterung, Rohr, Mittelkanone und Werfer als eigene Gruppen in die Schiffsmodelle. `node art/bild.cjs waffen [id ...]` druckt sie passend zu den 64 Ansichten nach `assets/ships/<id>-waffen.webp` und schreibt `waffenplan.js`.
- Es gibt drei Sprungtore. `gateStyle` in `daten.js` wählt `ring`, `klaue` oder `bahn`. Der Ring wird fast senkrecht von oben gezeigt (`proj` in `gates.js` und `art/bild.cjs`). `dock.js` ist die Stationskonsole im Flug.
- Station, Sternenkarte und Erzbörse bestehen aus gerenderten Stahlteilen: `python3 art/konsole.py [teil ...]` baut Rahmen, Kammern, Tasten und Schilder nach `assets/konsole`, `konsole.css` setzt sie zusammen, `kammer.js` liefert die Erzkammer.
- Der Goliath K2 liegt nur als 64 fertige Ansichten vor. `python3 art/goliath-drehung.py` berechnet, wohin jeder Punkt von Ansicht zu Ansicht wandert, `hangar/drehbild.js` dreht ihn damit scharf.
- `art/buehne.py` malt den blauen Projektionsraum hinter den Modellen, `python3 art/konsole.py raffinerie veredeln` die Hallen des Labors, `python3 art/erz.py hoehle` die Erze in ihrer Höhle.
- Erze sind gerenderte Mineralien: `python3 art/erz.py bilder` für Station, Börse und Labor, `python3 art/erz.py flug <Arbeitsordner>` für die drehenden Brocken im Flug.
- Nur die Lordakia kommt noch aus `art/flotte.py` (Blender) und `art/flotte-pack.sh`, der Himmel von A-02 aus `art/himmel.py`.
- Vor jeder Veröffentlichung `node werkzeug/stempel.mjs <Nummer>` ausführen, damit Browser alle Module gemeinsam erneuern.
- Tests: `node --test tests/*.mjs`

Ein Schiff ohne `sprite` in `daten.js` erscheint im Shop als „In Entwicklung“ und ist nicht kaufbar.

## Gestaltung und Qualität im Spiel

Für weitere Arbeiten an Driftwacht dienen Goliath K2, Streuner und die Station Meridian mit überarbeitetem Reaktorkiel als visueller Maßstab. Prüfe neue Grafik im Spielmaßstab neben diesen Objekten, besonders in Full HD und 4K sowie bei 75, 100 und 150 Prozent Zoom. Prüfe auch die Übergänge zwischen den Auflösungsstufen. Für Nahaufnahmen müssen Materialkanten, Fugen und Lichtquellen als eigene Details erkennbar bleiben.

- Perspektive, Maßstab und Beleuchtung an der vorhandenen Flugansicht ausrichten. Dunkles Metall, gerichtete Reflexe und sparsame Lichtakzente erhalten die Lesbarkeit vor dem Sternenfeld.
- Bewegte Effekte am jeweiligen Bauteil verankern. Verdeckung durch den Rumpf, Drehrichtung, Kamerazoom und Pixeldichte berücksichtigen. Übergänge in Bewegung und aus mehreren Flugrichtungen prüfen.
- Simulation und Animation nach verstrichener Zeit steuern. Bei neuen Effekten auch Abbruch, reduzierte Bewegung und unterschiedliche Bildraten testen. Änderungen an Spielwerten und Platzierung dokumentieren.

## 01 · Heimat wählen

Mars, Erde oder Venus anklicken, um das Funksignal zu starten oder zu stoppen. Der Bestätigungsknopf öffnet A-01 für alle drei Fraktionen. Escape beendet den Flug und führt zur Auswahl zurück.

## 02 · Orion Frontier

Klick oder Tippen setzt ein festes Ziel. Gedrückt halten aktualisiert nach 150 ms fortlaufend das Ziel. Beim Loslassen fliegt der Pilot zum letzten Ziel weiter. Mausrad zoomt von 75 bis 150 %, 0 setzt den Zoom zurück. K blendet Position und Maßstab ein. Ein roter Rand markiert die Sektorgrenze.

### Erde auf A-01

Die Startkarte A-01 ist noch für alle Fraktionen gemeinsam. Das Bild `assets/orion/earth-a01.webp` liegt als einzelne Ebene im Sektor. Die Erde ist bei 53/70 zentriert. Die Position auf der Minimap und die Darstellung im Flug folgen derselben Projektion aus `sky.js`. Die dunklen Randgebiete bestehen aus dem auslaufenden Motiv und einem weiterhin bewegten Sternenfeld. Das alte Bild bleibt unter `assets/orion/a01.png` im Archiv.

Bei 100 Prozent Zoom bewegt sich die Fernebene um 7,6 Prozent der zurückgelegten Strecke. Die drei näheren Sternschichten folgen mit 18, 48 und 86 Prozent. Der erste Wert ist eine visuelle Annäherung anhand der Aufnahme von Karte 1-1 zwischen 00:09 und 02:05 (rund 580 Bildpunkte bei 84 Kartenkästchen horizontaler Bewegung und ungefähr 610 Bildpunkten Spielfeldhöhe). Die Sternwerte sind für Driftwacht abgestimmt. Historische Engine-Parameter sind nicht belegt.

### Traktorstrahl

Erz oder NPC-Fracht anklicken. Das Schiff hält bis zu 124 Welteinheiten oberhalb des Fundes. Das Material steigt innerhalb einer Sekunde zur Unterseite des Schiffs auf und verschwindet hinter der Hülle. Ein neuer Kurs bricht den Vorgang ab. Der Laderaum erhält erst nach erfolgreichem Einzug eine Einheit Erz oder die Fracht des NPCs aus `daten.js`.

Die Bewegung beider Fundtypen und die Dauer sind in `tractor.js` definiert. `orion.js` zeichnet den Strahl und die Fracht vor dem Schiff, damit der Rumpf beides verdeckt. Die Tests laufen mit `node --test tests/*.mjs`.

### Referenz und Abstimmung

- [Community-FAQ](https://w.atwiki.jp/ndarkorbit/pages/22.html) beschreibt normale Karten von 0/0 oben links bis 210/130 unten rechts. Die [deutsche FAQ zur Steuerung](https://board-de.darkorbit.com/threads/faq-steuerung-und-angriff.2731/) beschreibt Klick und Halten. Beides sind spätere Quellen. Eine exakte Kalibrierung für 2009 ist offen.
- Aus den Spielaufnahmen abgeleitet sind eine flache, achsenparallele Ansicht und ein mittiger Flugpunkt. Die Kamera blickt senkrecht auf die Flugfläche. Der sichtbare Winkel des künftigen Schiffs lässt sich beim Rendern separat bestimmen.
- Driftwacht setzt pro Rastereinheit 100 Welteinheiten an. Start unter dem linken Stationsarm bei 90/67 (gerundet), Tempo nach Schiff und Antrieb, Sichtfeld bei 100 % vertikal 650 Einheiten, horizontal nach Seitenverhältnis. Bei 820 × 650 entspricht ein CSS-Pixel einer Welteinheit. Zoom, Randstopp und Tiefenstaffelung sind eigene Entscheidungen.
- flight.js enthält Maßstab, Richtung und Bewegung. orion.js zeichnet den Hintergrund aus assets/orion und die drei Sternschichten. Die Blickrichtung des Piloten wird in Radiant ab rechts im Uhrzeigersinn gemessen. Die Archive in assets/classic und assets/backgrounds bleiben erhalten.

Test mit Node 24 über `node tests/flight.mjs`. Der frühere Spielstand liegt im Branch archiv/v0.9.19-vor-neustart.

## 03 · Goliath K2 im Stil von 2009

![K2 in drei Flugrichtungen](art/k2.png)

Die Vorlage ist das bereitgestellte Modell Goliath_Detailed_Merged.stl mit 1.468.406 Dreiecken. Das Renderprogramm passt die Form der Flügel, des Bugs, des Hecks und der Mittelkanone an das historische Spielbild an. Es ergänzt die vier Geschützläufe, die Antriebe, die segmentierte Panzerung und die olivgraue Lackierung. Die ursprüngliche STL bleibt unverändert außerhalb des Repositorys. Alle drei Fraktionen verwenden dasselbe Schiff mit unveränderten Flugwerten.

Am Heck liegen zwei versetzte Verkleidungen über dem Motorblock. Die offenen Streben enden an den Triebwerken. Die Mittelkanone besteht aus einer erhöhten Abdeckung, seitlichen Führungen und einem schmalen Lauf. Die Projektion und die Düsenpositionen bleiben gegenüber der ersten 2009-Fassung gleich.

### Rendern und prüfen

Blender 4.3 mit NumPy, ImageMagick und Node 24 verwenden. Aus dem Projektverzeichnis ausführen.

```sh
GOLIATH_STL=/absoluter/Pfad/Goliath_Detailed_Merged.stl sh art/render.sh
node tests/flight.mjs
node tests/ship.mjs
```

Die orthografische Kamera steht bei (0, −√51, 7). Eine Drehung umfasst 64 Ansichten mit fester Beleuchtung. Feld 0 zeigt nach oben, Feld 16 nach rechts. Cycles rendert je 864 × 864 Pixel mit 18 Samples. Vier WebP-Dateien enthalten je 16 Felder à 768 × 768 Pixel. Eine kompakte Vorschau mit 64 Feldern à 256 × 256 Pixel übernimmt während des Ladens oder bei Netzfehlern. Bei Änderungen die Versionsparameter der Bilddateien und der importierenden Skripte gemeinsam aktualisieren.

### Größe und Projektion

Das Vergleichsbild zeigt ein seitlich fliegendes Schiff von rund 188 × 96 Pixeln auf einer etwa 650 Pixel hohen Spielfläche. Dafür verwendet Driftwacht bei 100 % Zoom ein Bildfeld von 222 × 222 Pixeln mit transparentem Rand. Die Breite des Bildfelds ist auf 256 CSS-Pixel bei 100 % und 384 bei 150 % begrenzt. Die Größe richtet sich auch nach der Fensterbreite und der Pixeldichte.

Der Faktor 0,7 verkürzt die Längsachse beim Flug nach oben oder unten. Die Richtungswahl und die Projektion der zwei Triebwerke verwenden denselben Faktor. Die Einstellungen sind aus der Vorlage abgeleitet. Originaltexturen und die vollständige historische Bildfolge lagen für den Vergleich nicht vor.
