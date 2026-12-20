# Driftwacht 0.9.18 · Sternwerft

Lokales 2.5D-Spiel mit Babylon.js und orthografischer Kamera. Das Spiel startet direkt aus dem Hauptverzeichnis dieses Branches.

## Flotte und Handel

**H** zeigt acht Schiffe in zwei Reihen. Ein Stern kennzeichnet den eigenen Bestand. Die Freigabe erfordert einen Rang, der Kauf zusätzlich Credits. Lastkahn ist ab Stufe 4 verfügbar, Manta ab 28, Leviathan ab 40 und Ragnar ab 50. Mit **F** stehen alle sieben Rohstoffe nebeneinander. Jede Kachel zeigt Menge im Schiff, Menge im Lager und den Verkaufspreis pro Stück. Im Hangar führen **H**, **W**, **F** und **M** direkt zur gewünschten Ansicht.

## Start

Unter Windows mit installiertem Python 3 auf **START.bat** doppelklicken. Alternativ im Projektordner `python launch.py` oder `python3 launch.py` ausführen. Der Starter öffnet den Browser. Die Dateien werden über einen lokalen Webserver geladen. Für ein bestehendes Profil dieselbe Adresse und denselben Port verwenden, standardmäßig **localhost:8080**.

Der Browser speichert Inventar, Material, Ausrüstung, Guthaben und Fraktion lokal. Der Speicherplatz aus 0.8.8 wird weiterverwendet. Bestehende Piloten behalten ihr Schiff. Im Dock unter **Schiffe** steht die Kestrel kostenlos bereit. Neue Piloten starten mit der Kestrel, einem Pulslaser, einem Schild, zwei Antrieben, 100 CR, 500 Laserzellen und dem Reparaturroboter Niet R1.

Mit `?pilot=rookie` am Spiel-Link startet Pilot Echo mit getrenntem Spielstand und eigener Fraktion. Ohne den Parameter bleibt Nova aktiv.

## Fortschritt

Die Kestrel fliegt mit zwei Antrieben 14 u/s vor Fraktionsbonus. Ihr Pulslaser trifft für 10 bis 20 Schaden. Die Randgebiete enthalten Elitegegner mit höheren Belohnungen. Eine Hüllenreparatur von 0 bis 100 % dauert je nach Roboter 5 bis 60 Sekunden. Bewegung und Kampf unterbrechen die Arbeit.

Die EP-Kurve wird ab Stufe 28 steiler. Für 40 auf 41 sind 432.000 EP nötig. Bei 18.000 EP pro Stunde dauert das 24 Spielstunden. Die Modellrechnung pro Stunde umfasst 60 Abschüsse zu durchschnittlich 180 EP, 150 Bergungen zu 36 EP mit Spektral und 30 Iridium-Rezepte zu 60 EP. Das tatsächliche Tempo hängt von der Spielweise ab. Auf Stufe 50 endet der Stufenaufstieg.

## Flug

| Eingabe | Aktion |
| --- | --- |
| Klick / gedrückt halten | Ziel setzen / laufend steuern |
| Erz oder Beute anklicken | Ein Stück anfliegen und 1,45 Sekunden bergen |
| Erz in der unteren Leiste anklicken | Handel für diese Sorte öffnen |
| Shift ab Antrieb 4 | Nachbrenner im Flug für 1,5 bis 5 Sekunden, danach 12 Sekunden Ladezeit |
| D | Drohnen und Formationen |
| Mausrad / R | Zoom ändern / zurücksetzen |
| Klick auf Gegner / Doppelklick | Anvisieren / automatisches Feuer |
| 1 oder Leertaste / 2 / 3 | Laser / Rakete / Reparatur |
| E oder Station | Hangarübersicht öffnen, Flug pausieren |
| H / W | Schiffe / Waffenshop |
| F / M | Fracht und Handel / Sternenkarte |
| J | Portal in Reichweite aktivieren |
| Esc | Bergung abbrechen, Dock verlassen oder Ziel abwählen |
| F2 / F8 | Telemetrie / Modell umdrehen |

Ein Vorbeiflug sammelt nichts ein. Ein Klick genügt zum Anflug und zur Bergung des gewählten Stücks. Ein neuer Flugauftrag oder Esc bricht sie ab. Das Logbuch zeigt Menge und EP. Die untere Leiste zeigt die Fracht ohne Stationslager. Erz im Feld kehrt nach 90 Sekunden zurück, Beute von Gegnern bleibt einmalig. Iridium und Sternlegierung lassen sich im Handel veredeln.

Über die Symbole oben links lassen sich die verschiebbaren Fenster für Schiff, Scanner, Ziel und Log einblenden. Die Fraktionswahl ist dort erneut erreichbar. Ein Wechsel versetzt das Schiff in den Heimatsektor.

## Dock und Spielstand

- **Vantar** startet in Crimson Expanse und erzielt 10 % mehr beim Verkauf, abgerundet auf ganze Credits pro Stück. **Aegis** startet in Orion Frontier mit 15 % mehr Schild. **Nexus** startet in Viridian Rift mit 10 % mehr Tempo. Die bisherigen drei Fraktionsplätze werden in dieser Reihenfolge übernommen.
- **Ausrüstung** zeigt die verbauten Module und den freien Bestand. Platz wählen und ein freies Modul anklicken oder direkt auf den Platz ziehen. Mit Taste 3 beginnt die Reparatur im Stand je nach Roboter 1,5 bis 5 Sekunden nach dem letzten Treffer. Das Schild regeneriert sich automatisch. Änderungen werden sofort gespeichert. Ältere Ausrüstungen mit zwei Schildmodulen und größeren Drohnenverbänden bleiben erhalten.
- **Handel** kauft in den Laderaum und verkauft zuerst vom Schiff, dann aus dem Stationslager. Das Lager fasst 180 Stück. Baupläne, Raffinerie und Waffenhandel greifen auf das Schiff zu. Die ersten vier Materialplätze heißen jetzt Platin, Gold, Iridium und Schrott. Mengen werden beim Umstieg übernommen.
- **Drohnen** gibt es in zwölf Ausführungen. Die ersten drei kann man ab ihrer jeweiligen Stufe aus 6 Schrott und 3 Iridium fertigen. Meißel bringt bei jedem fünften Fund ein zusätzliches Erz, falls Platz ist. Sieb verdoppelt den Sammelradius. Spektral gibt 3 % mehr Bergungs-EP, Bruchteile werden gespeichert.
- **Verband** erweitert das aktive Modell auf bis zu acht Einheiten. Ab Stufe 12 gibt es mit der Wespe den ersten Jäger. Bewaffnete Modelle feuern mit dem Laserbefehl auf dasselbe Ziel innerhalb ihrer eigenen Reichweite, solange Laserzellen vorhanden sind. Support-Effekte gelten einmal pro Verband. Hüllen- und Schildboni steigen pro zusätzlicher Einheit um 15 % ihres Grundwerts. Die Pfeilformation gibt 25 % mehr Drohnenschaden, Eskorte fünf Prozentpunkte mehr Absorption bis maximal 96 %.
- **Schilde** lassen sich im Shop direkt auf zwei Plätze einbauen. Kapazitäten addieren sich. Bei zwei Generatoren gilt der Durchschnitt der Absorptionswerte und der Ladezeiten. Fünf Sekunden nach dem letzten Treffer beginnt die Regeneration. Beim Wechsel von Schiff, Schild oder Drohne bleibt der prozentuale Zustand erhalten.
- **Waffen** umfasst zwölf Lasermodelle. Beide Plätze feuern unabhängig und verbrauchen je eine Zelle pro Schuss. Die Schadensrate im Shop gilt ohne situative Boni. Spalter und Sturmkranz treffen geschützte Ziele mit 35 % Zusatzschaden, das Lanzenpaar trifft ungeschützte Ziele mit 35 % Zusatzschaden. Korona benötigt Stufe 12 und 6 Schrott, Polarlicht Stufe 20 und 10 Glazion, Umbra Stufe 32 und 5 Sternlegierungen.
- **Karte** zeigt die drei spielbaren Sektoren. Ein Kurs führt zum passenden Sprungportal oder im eigenen Sektor zur Station. Ein neuer Flugklick bricht den Kurs ab.

- **Antriebe** werden nacheinander gekauft. Stufen 2 bis 10 haben jeweils eigene Düsen, erhöhen Endgeschwindigkeit und Beschleunigung und gelten für die gesamte Flotte. Der Shop zeigt das Tempo mit dem aktuellen Schiff und Fraktionsbonus.
- **Roboter** sind dauerhafte Upgrades. Beim Laden älterer Spielstände werden Argon und Helix auf die gleiche Reparaturleistung der neuen Reihe übertragen.

## Entwicklung

Die Schiffe im Flug sind GLB-Modelle. Alle Ansichten des Hangars verwenden pro Objekt denselben Render. Die Fraktionswahl und einzelne Effekte greifen weiterhin auf die gelieferten Illustrationen unter `assets/art/` zu. Station und Erze verwenden eigene transparente Render ohne Glühen. Nur Abgasstrahlen und Laserpulse nehmen am Glow-Pass teil.

Mit Blender 4.3 lassen sich die Vorschaubilder und die Ringstation aus dem Projektverzeichnis neu erstellen. Die Skripte für die Modelle zuerst ausführen, falls die GLB-Dateien fehlen.

```sh
blender -b -P build-fleet.py
blender -b -P build-catalog.py
blender -b -P build-workshop.py
blender -b -P build-minerals.py
blender -b -P build-station.py
```

Die Simulationstests laufen mit Node 24 ohne Installation zusätzlicher Pakete.

```sh
node tests/smoke.cjs
node tests/smoke.cjs --legacy
node tests/balance.cjs
```

Sie verwenden Babylons NullEngine und den glTF-Importer mit einem vereinfachten DOM. Layout, Beleuchtung und WebGL-Ausgabe müssen im Browser beurteilt werden.

## Werkstattgrafiken

Nach dem Grundkatalog erzeugt `blender -b -P build-escorts.py` die Studio- und Flugansichten der Drohnen und die Schildgeneratoren. `blender -b -P build-panel.py` rendert die Seitenkonsole. `python build-type.py` baut mit FontTools die Werft-Versalien und den Schriftzug. Barlow Condensed Bold ist lokal eingebunden, Lizenz in `assets/Barlow-OFL.txt`.

## Modellarchiv und Bergung

Über **G** oder **Modelle** im Hangar öffnet sich die Vorschau aller 36 Modelle. `?ansicht=modelle` führt beim Start direkt dorthin. Ein neuer Pilot wählt vorher seine Heimat. Die Ansicht kauft und aktiviert nichts.

Nach einem Abschuss bleiben Credits und Kampf-EP sofort beim Piloten. Für ein Stück Schrott den Behälter am Abschussort anklicken. Ein abgebrochener Anflug lässt den Behälter liegen. Es gibt keine zusätzlichen Bergungs-EP für Schrott. Pro Sektor bleiben bis zu zwölf Behälter bis zum Kartenwechsel im All.

Die Spielerflotte nutzt die montierbaren Waffen und die laufenden GLB-Modelle mit individuellen Lackierungen. Für die orthografische Kamera sind Gegner und Portale als freigestellte Ansichten gerendert. Die Neonringe und das Sprungfeld animiert Babylon.js zur Laufzeit. Die Schiffsvorschauen basieren auf den vorhandenen GLBs. Für die Atelieransicht und den Flug gelten dieselben Farbwerte aus `assets/livery.json` und `fleet3d.js`.

```sh
blender -b -P build-foundry.py
blender -b -P build-foundry.py -- --parts gates supply hunter frontier dock
node tests/smoke.cjs --test-flight
```
