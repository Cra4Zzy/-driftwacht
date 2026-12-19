# Driftwacht 0.9.3 · Erzflug

Lokales 2.5D-Spiel mit Babylon.js und orthografischer Kamera. Das Spiel startet direkt aus dem Hauptverzeichnis dieses Branches.

## Flotte und Handel

**H** zeigt acht Schiffe in zwei Reihen. Ein Stern kennzeichnet den eigenen Bestand. Manta kostet 8.450 CR und Ragnar 12.900 CR. Mit **F** stehen alle sieben Rohstoffe nebeneinander. Jede Kachel zeigt Menge im Schiff, Menge im Lager und den Verkaufspreis pro Stück. Im Hangar führen **H**, **W**, **F** und **M** direkt zur gewünschten Ansicht.

## Start

Unter Windows mit installiertem Python 3 auf **START.bat** doppelklicken. Alternativ im Projektordner `python launch.py` oder `python3 launch.py` ausführen. Der Starter öffnet den Browser. Die Dateien werden über einen lokalen Webserver geladen. Für ein bestehendes Profil dieselbe Adresse und denselben Port verwenden, standardmäßig **localhost:8080**.

Der Browser speichert Inventar, Material, Ausrüstung, Guthaben und Fraktion lokal. Der Speicherplatz aus 0.8.8 wird weiterverwendet. Bestehende Piloten behalten ihr Schiff. Im Dock unter **Schiffe** steht die Kestrel kostenlos bereit. Neue Piloten starten mit der Kestrel, einem Pulslaser, einem Schild, einem Antrieb und einem leeren Drohnenplatz.

## Flug

| Eingabe | Aktion |
| --- | --- |
| Klick / gedrückt halten | Ziel setzen / laufend steuern |
| Erz oder Beute anklicken | Ein Stück anfliegen und 1,1 Sekunden bergen |
| Erz in der unteren Leiste anklicken | Handel für diese Sorte öffnen |
| D | Drohnen und Formationen |
| Mausrad / R | Zoom ändern / zurücksetzen |
| Klick auf Gegner / Doppelklick | Anvisieren / automatisches Feuer |
| 1 oder Leertaste / 2 / 3 | Laser / Rakete / Reparatur |
| E oder Station | Ausrüstung direkt öffnen, Flug pausieren |
| H / W | Schiffe / Waffenshop |
| F / M | Fracht und Handel / Sternenkarte |
| J | Portal in Reichweite aktivieren |
| Esc | Bergung abbrechen, Dock verlassen oder Ziel abwählen |
| F2 / F8 | Telemetrie / Modell umdrehen |

Ein Vorbeiflug sammelt nichts ein. Ein Klick genügt zum Anflug und zur Bergung des gewählten Stücks. Ein neuer Flugauftrag oder Esc bricht sie ab. Das Logbuch zeigt Menge und EP. Die untere Leiste zeigt die Fracht ohne Stationslager. Erz im Feld kehrt nach 55 Sekunden zurück, Beute von Gegnern bleibt einmalig. Iridium und Sternlegierung lassen sich im Handel veredeln.

Über die Symbole oben links lassen sich die verschiebbaren Fenster für Schiff, Scanner, Ziel und Log einblenden. Die Fraktionswahl ist dort erneut erreichbar. Ein Wechsel versetzt das Schiff in den Heimatsektor.

## Dock und Spielstand

- **Vantar** startet in Crimson Expanse und erzielt 10 % mehr beim Verkauf, abgerundet auf ganze Credits pro Stück. **Aegis** startet in Orion Frontier mit 15 % mehr Schild. **Nexus** startet in Viridian Rift mit 10 % mehr Tempo. Die bisherigen drei Fraktionsplätze werden in dieser Reihenfolge übernommen.
- **Ausrüstung** zeigt die verbauten Module und den freien Bestand. Platz wählen und ein freies Modul anklicken oder direkt auf den Platz ziehen. Reparatur und Schildladung stehen unter den Schiffswerten. Änderungen werden sofort gespeichert. Ältere Ausrüstungen mit zwei Schildmodulen und größeren Drohnenverbänden bleiben erhalten.
- **Handel** kauft in den Laderaum und verkauft zuerst vom Schiff, dann aus dem Stationslager. Das Lager fasst 180 Stück. Baupläne, Raffinerie und Waffenhandel greifen auf das Schiff zu. Die ersten vier Materialplätze heißen jetzt Platin, Gold, Iridium und Schrott. Mengen werden beim Umstieg übernommen.
- **Drohnen** kosten je 6 Schrott und 3 Iridium. Meißel erhöht die Fundmenge, Sieb verdoppelt den Sammelradius und Spektral erhöht die Erfahrung durch Bergung.
- **Waffen** enthält sechs Laserstufen. Korona benötigt Stufe 3 und 4 Schrott, Polarlicht Stufe 5 und 6 Glazion, Umbra Stufe 7 und 2 Sternlegierungen.
- **Karte** zeigt die drei spielbaren Sektoren. Ein Kurs führt zum passenden Sprungportal oder im eigenen Sektor zur Station. Ein neuer Flugklick bricht den Kurs ab.

## Entwicklung

Die Schiffe im Flug sind GLB-Modelle. Alle Ansichten des Hangars verwenden pro Objekt denselben Render. Die Fraktionswahl und einzelne Effekte greifen weiterhin auf die gelieferten Illustrationen unter `assets/art/` zu. Station und Erze verwenden eigene transparente Render ohne Glühen. Nur Abgasstrahlen und Laserpulse nehmen am Glow-Pass teil.

Mit Blender 4.3 lassen sich die Vorschaubilder und die Ringstation aus dem Projektverzeichnis neu erstellen. Die Skripte für die Modelle zuerst ausführen, falls die GLB-Dateien fehlen.

```sh
blender -b -P build-fleet.py
blender -b -P build-catalog.py
blender -b -P build-minerals.py
blender -b -P build-station.py
```

Die Simulationstests laufen mit Node 24 ohne Installation zusätzlicher Pakete.

```sh
node tests/smoke.cjs
node tests/smoke.cjs --legacy
```

Sie verwenden Babylons NullEngine und den glTF-Importer mit einem vereinfachten DOM. Layout, Beleuchtung und WebGL-Ausgabe müssen im Browser beurteilt werden.
