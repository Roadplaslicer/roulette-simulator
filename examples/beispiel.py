"""Bibliotheksbeispiel: fünf Systeme auf Rot am französischen Rad.

Linke Spalten: großes Startkapital, 5 Sitzungen mit je 1 Million Spins, zeigt die Verlustquote.
Rechte Spalte: Startkapital 1.000 Euro, 200 Sitzungen mit je 20.000 Spins, zeigt die Ruin-Rate.
"""

from roulettesim import SYSTEME, FRANZOESISCH, Einstellungen, plan_aus_text, simuliere_viele
from roulettesim.simulation import zusammenfassung
from roulettesim.format import prozent, ganz

plan = plan_aus_text("rot")
print(f"{'System':<11} {'Spins':>11} {'Verlustquote':>13} {'Ruin (1.000 Euro, 20.000 Spins)':>32}")
for name, klasse in SYSTEME.items():
    gross = Einstellungen(plan, klasse(), FRANZOESISCH, bankroll=1_000_000, spins=1_000_000, tisch_max=500)
    z = zusammenfassung(simuliere_viele(gross, 5, seed=2026))
    klein = Einstellungen(plan, klasse(), FRANZOESISCH, bankroll=1000, spins=20_000, tisch_max=500)
    r = zusammenfassung(simuliere_viele(klein, 200, seed=2026))
    print(f"{name:<11} {ganz(z['spins']):>11} {prozent(z['verlustquote'], 2):>13} {prozent(r['ruin_rate'], 0):>32}")
