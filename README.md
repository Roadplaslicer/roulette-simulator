# Roulette Simulator

![Roulette Simulator in Python: Rad mit Bankroll-Kurven](assets/banner.webp)

Dieser Roulette Simulator läuft auf der Kommandozeile und als Python-Bibliothek. Er spielt jede Wettfolge und jedes Einsatzsystem über Millionen Spins durch und zeigt, dass die Verlustquote beim Hausvorteil landet, also bei 2,70 % am europäischen Rad und bei 1,35 % auf den einfachen Chancen mit La Partage.
Ausgabe, Dokumentation und Docstrings sind deutsch. Einsatzsysteme (Flat, Martingale, Fibonacci, D'Alembert, Paroli), Tischlimit, Bankroll und Matplotlib-Grafiken sind eingebaut. Der Code braucht keine Fremdpakete, nur für die Grafiken wird Matplotlib benötigt.

*Stand: 17. Dezember 2026. Nur ab 18 Jahren gedacht, und nur als Rechenwerkzeug: Es gibt kein Roulette-System, das den Hausvorteil schlägt.*

## Installation

```bash
git clone https://github.com/Roadplaslicer/roulette-simulator.git
cd roulette-simulator
python -m venv venv && source venv/bin/activate
pip install -e ".[grafik,test]"
python -m pytest -q
```

Verlangt wird Python ab 3.9. Ohne `[grafik]` läuft alles außer den PNG-Dateien. Die Tests vergleichen Theorie und Simulation (siehe unten) und brauchen etwa eine halbe Minute.

## Einsätze und Strategien simulieren

Ein erster Lauf mit Flat auf Rot, europäischem Rad, großem Startkapital und fünf Sitzungen mit je einer Million Spins:

```bash
python -m roulettesim --wette rot --spins 1000000 --bankroll 1000000
```

Alle Optionen auf einen Blick:

| Option | Bedeutung | Standard |
|---|---|---|
| `--wette` | Wette oder Wettplan (Schreibweise unten) | `rot` |
| `--system` | `flat`, `martingale`, `fibonacci`, `dalembert`, `paroli` | `flat` |
| `--rad` | `europaeisch` oder `franzoesisch` (La Partage) | `europaeisch` |
| `--spins` | Spins pro Sitzung | 1.000.000 |
| `--sitzungen` | Anzahl unabhängiger Sitzungen | 5 |
| `--einsatz` | Grundeinsatz in Euro | 1 |
| `--bankroll` | Startkapital in Euro | 1.000 |
| `--tisch-min`, `--tisch-max` | Limits des Tisches in Euro | 1 und 500 |
| `--gewinnziel` | Sitzung endet bei diesem Kapital | aus |
| `--seed` | Startwert, gleiche Zahl ergibt gleichen Lauf | 1 |
| `--grafik`, `--konvergenz` | PNG mit Bankroll-Verlauf oder Konvergenzkurve | aus |

Die Wettangaben im Überblick:

| Schreibweise | Setzt auf | Auszahlung |
|---|---|---|
| `rot`, `schwarz`, `gerade`, `ungerade`, `manque`, `passe` | einfache Chancen | 1:1 |
| `dutzend:2`, `kolonne:3` | Dutzend, Kolonne | 2:1 |
| `strasse:7`, `ecke:1`, `linie:1` | 3, 4 oder 6 Zahlen (Startzahl angeben) | 11:1, 8:1, 5:1 |
| `split:8-9` | zwei benachbarte Zahlen | 17:1 |
| `plein:17` | eine Zahl | 35:1 |

Ein Komma wechselt die Wette von Spin zu Spin (`rot,schwarz` setzt abwechselnd), ein Plus setzt mehrere Wetten im selben Spin (`rot+plein:17`). So lässt sich jede Wettfolge nachbauen. Das System bestimmt dabei nur die Höhe des Einsatzes. Ein Spin zählt als Gewinn, wenn sein Saldo positiv ist; die halbe Rückgabe bei La Partage gilt als Verlust.

Die fünf Systeme in Kürze:

| System | Nach Verlust | Nach Gewinn |
|---|---|---|
| Flat | gleicher Einsatz | gleicher Einsatz |
| Martingale | Einsatz verdoppeln | zurück auf eine Einheit |
| Fibonacci | eine Stelle vor in 1, 1, 2, 3, 5, 8 ... | zwei Stellen zurück |
| D'Alembert | eine Einheit mehr | eine Einheit weniger |
| Paroli | zurück auf eine Einheit | verdoppeln, nach drei Gewinnen in Folge zurück |

Als Bibliothek sieht derselbe Lauf so aus (vollständiges Beispiel: `examples/beispiel.py`):

```python
from roulettesim import Einstellungen, FRANZOESISCH, Martingale, plan_aus_text, simuliere

e = Einstellungen(plan_aus_text("rot"), Martingale(), FRANZOESISCH,
                  bankroll=1000, spins=1_000_000, tisch_max=500)
s = simuliere(e, seed=1)
print(s.spins, s.ende, s.ruin, s.verlustquote)
```

## Ergebnisse lesen

Martingale auf Rot am französischen Rad mit 1.000 Euro Kapital und 500 Euro Tischlimit, fünf Sitzungen, bis zu einer Million Spins:

```bash
python -m roulettesim --system martingale --wette rot --rad franzoesisch --spins 1000000
```

```text
Nr.       Spins    Ende (Euro)    Tief (Euro)  Hoch (Euro)  Verlustquote  Status
  1       8.565           0,00           0,00     3.513,00        1,91 %  Ruin
  2       7.509           0,00           0,00     3.817,00        2,56 %  Ruin
  3       5.006           0,00           0,00     2.798,00        2,90 %  Ruin
  4         520           0,00           0,00     1.262,50       30,66 %  Ruin
  5       4.913           0,00           0,00     2.586,00        3,38 %  Ruin

Gesamt: 26.513 Spins, eingesetzt 158.827 Euro, Saldo -5.000,00 Euro
Hausvorteil laut Theorie: 1,351 %
Sitzungen im Plus: 0 % | Ruin: 100 %
```

Keine der fünf Sitzungen kommt auch nur in die Nähe einer Million Spins. Die Bankroll ist weg, lange bevor sich die Quote einpendeln kann. Die Spalte "Hoch" zeigt, wie hoch das Kapital zwischendurch stand, "Tief" den tiefsten Punkt.

Der Verlauf ist typisch für Martingale. Die Grafik entsteht mit `--grafik`, hier acht Sitzungen mit je 20.000 Spins:

![Roulette Simulator: Bankroll-Verlauf der Martingale auf Rot, acht Sitzungen](assets/bankroll.png)

Kleine Gewinne ergeben eine Gerade nach oben, dann reißt eine Verlustserie den Aufbau ein. Mit 1.000 Euro, einem Euro Grundeinsatz und 500 Euro Tischlimit reicht das Kapital für neun Verdopplungen am Stück (1 + 2 + ... + 256 = 511 Euro). Die Chance auf neun Nichtgewinne hintereinander beträgt bei Rot (19/37)^9, rund 0,25 % pro Runde. Bei tausend Runden ist das mit über 90 % Wahrscheinlichkeit mindestens einmal der Fall. Mit `examples/beispiel.py` (200 Sitzungen mit je 20.000 Spins, 1.000 Euro) kommt dieselbe Rechnung für alle Systeme heraus:

```text
System            Spins  Verlustquote  Ruin (1.000 Euro, 20.000 Spins)
flat          5.000.000        1,36 %                              0 %
martingale    5.000.000        1,06 %                             88 %
fibonacci     5.000.000        1,11 %                             83 %
dalembert       771.323        1,39 %                            100 %
paroli        5.000.000        1,36 %                              6 %
```

Die Verlustquote stammt aus fünf Sitzungen mit einer Million Euro Startkapital, die Ruin-Rate aus 200 Sitzungen mit 1.000 Euro. Bei Martingale und Fibonacci streuen die Quoten wegen der großen Einsätze stark (der Standardfehler liegt bei rund 0,2 Prozentpunkten), 1,06 % und 1,11 % sind also keine Vorteile. D'Alembert schiebt den Einsatz bei Verlusten Stufe für Stufe nach oben, bis das Tischlimit greift, und verliert dann pro Spin entsprechend viel, daher ist selbst die Million im Schnitt nach rund 150.000 Spins aufgebraucht.

## Hausvorteil auf lange Sicht

Das Rad hat 37 Fächer (0 bis 36), ausgezahlt wird aber, als gäbe es nur 36. Eine Zahl zahlt 35:1, gewinnt aber nur in 1 von 37 Spins. Jeder Euro Einsatz verliert daher im Mittel 1/37, also 2,70 %. Das gilt für jede Wette am europäischen Rad, auch für Rot, Dutzend und Split. Mit La Partage bekommt man bei Rot, Schwarz, Gerade, Ungerade, Manque und Passe nach einer Null die Hälfte zurück, der Verlust halbiert sich auf 1/74, also 1,35 %. Die [deutsche Wikipedia zum Roulette](https://de.wikipedia.org/wiki/Roulette) nennt dieselben Werte (2,70 % auf den mehrfachen Chancen, 1,35 % auf den einfachen bei französischen Regeln), und `roulettesim.theorie` rechnet sie als exakten Bruch nach.

Wie schnell sich die Simulation dem annähert, zeigt `examples/konvergenz.py` (Flat auf Rot, Mittel aus 10 Sitzungen):

```text
     Spins   europäisch   französisch
       100       7,00 %        5,60 %
     1.000       2,12 %        0,71 %
    10.000       2,67 %        1,34 %
   100.000       2,76 %        1,40 %
 1.000.000       2,74 %        1,39 %
   Theorie       2,70 %        1,35 %
```

Der Weg dorthin ist holprig. Bei 1.000 Spins kann jede einzelne Sitzung noch im Plus liegen, die Streuung schrumpft nur mit der Wurzel der Spin-Zahl. Die Grafik dazu (`--konvergenz`, zehn Sitzungen mit einer Million Spins, europäisch):

![Roulette Simulator: Verlustquote pro Einsatz nähert sich dem Hausvorteil](assets/konvergenz.png)

Zehn Sitzungen ergeben 2,715 % bei einem Standardfehler von 0,034 Prozentpunkten, der Hausvorteil von 2,703 % liegt dicht daneben. Das Ergebnis gilt für jedes der fünf Systeme, nur ihr Risiko unterscheidet sich. Martingale tauscht viele kleine Gewinne gegen seltene große Verluste, Paroli macht es umgekehrt. Wenn sich ein System in einer Simulation "besser" anfühlt, ist meist die Stichprobe zu klein oder das Kapital zu früh aufgebraucht.

Darauf bauen die Tests in `tests/test_theorie.py` auf:

- Jede Wette am europäischen Rad hat exakt 1/37 Hausvorteil, jede einfache Chance mit La Partage 1/74.
- Die Auszahlungen (35:1, 17:1, 11:1, 8:1, 5:1, 2:1, 1:1) und die Wettschreibweisen stimmen.
- Flat auf Rot, Plein und Dutzend liegt nach 20 Sitzungen mit je 500.000 Spins innerhalb von vier Standardfehlern um die Theorie.
- Das gilt auch für alle fünf Systeme bei 20 Sitzungen mit je 400.000 Spins.
- Die Einsatzfolgen jedes Systems, das Tischlimit, Ruin, Gewinnziel, La Partage bei einer erzwungenen Null und die Reproduzierbarkeit über den Seed.

Alle 53 Tests laufen durch (`python -m pytest -q`).

## Grenzen der Simulation

- **Zufall.** Gedreht wird mit dem Mersenne-Twister aus Pythons `random`. Das reicht für Statistik. Ein echter Kessel hat so wenig Gedächtnis wie der Zufallsgenerator, eine Zahl oder Farbe ist nach einer Serie also nicht "fällig".
- **Tischlimits.** Die Standardwerte (1 und 500 Euro) sind nur Beispiele. Echte Limits unterscheiden sich je nach Spielbank und Tisch und stehen am Tisch oder in der Hausordnung.
- **Regeln.** Simuliert werden das europäische Rad mit 37 Fächern und La Partage. Amerikanisches Roulette mit Doppelnull und die Prison-Regel sind nicht enthalten.
- **Mischpläne.** Für Pläne, deren Wetten verschiedenen Hausvorteil haben (`rot+plein:17`), gibt die Kommandozeile den Mittelwert bei gleichen Einsätzen aus. Mit einem Einsatzsystem kann die tatsächliche Verteilung der Einsätze davon abweichen, dann ist der Wert nur eine Näherung.
- **Keine Wirklichkeit.** Steuern, Trinkgeld, Zeit am Tisch und Psychologie kommen nicht vor. Ein Verlauf im Simulator sagt nichts über den nächsten echten Abend.

## FAQ

### Wie funktioniert ein Roulette Simulator?

Er dreht per Zufallszahl ein Fach von 0 bis 36, wertet jede Wette nach ihrer Auszahlung und führt die Bankroll mit. Nach Millionen Wiederholungen entspricht die durchschnittliche Verlustquote dem Hausvorteil. Dieser Simulator macht das Spin für Spin und lässt dabei das gewählte Einsatzsystem, das Tischlimit und das Startkapital mitwirken.

### Kann man mit der Martingale-Strategie gewinnen?

Als Rechenspiel führt sie oft zu kleinen Gewinnen, doch am Tischlimit oder wenn das Kapital aufgebraucht ist, reißt eine Verlustserie alles ein. Der Erwartungswert pro Euro Einsatz bleibt negativ, wie oben der Lauf mit 100 % Ruin zeigt. Ein Gewinn ist nie garantiert.

### Wie hoch ist der Hausvorteil beim Roulette?

Am europäischen Rad 1/37, also 2,70 %. Mit La Partage auf den einfachen Chancen die Hälfte, 1,35 %. Zahlen, Dutzende und Kolonnen bleiben bei 2,70 %.

### Was ist La Partage?

Eine Regel des französischen Roulettes: Fällt die Null, bekommt man bei den einfachen Chancen die Hälfte des Einsatzes zurück. Der Simulator wählt sie mit `--rad franzoesisch`.

### Wie viele Spins braucht eine aussagekräftige Simulation?

Für ein Prozent Genauigkeit auf einer einfachen Chance reichen etwa 10.000 Spins pro Sitzung, für einen Wert auf wenige Hundertstel Prozentpunkte sind es mehrere Millionen und mehrere Sitzungen. Der Standardfehler in der Ausgabe zeigt die Genauigkeit.

Hintergrund zu Gewinnchancen und Strategien steht auf der Seite [Roulette Simulator mit Strategien und Hausvorteil](https://roadplaslicer.github.io/slot-rtp-data/de/roulette-simulator/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer), die Aufteilung der Felder erklärt der [Roulette-Tisch im Überblick](https://roadplaslicer.github.io/slot-rtp-data/de/roulette-tisch/?utm_source=github&utm_medium=readme&utm_campaign=Roadplaslicer).

## Verantwortungsvoll spielen

Glücksspiel ist ab 18 Jahren erlaubt und kann süchtig machen. Wenn Spielen zum Problem wird, hilft die kostenlose und anonyme Telefonberatung der BZgA unter 0800 1 37 27 00, Informationen gibt es auf [check-dein-spiel.de](https://www.check-dein-spiel.de/).

## Lizenz

MIT, siehe [LICENSE](LICENSE). Der Code verwendet keine fremden Datensätze.
