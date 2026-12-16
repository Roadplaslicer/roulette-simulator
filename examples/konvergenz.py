"""Wie schnell nähert sich die Verlustquote dem Hausvorteil? Flat auf Rot, 10 Sitzungen."""

from roulettesim import EUROPAEISCH, FRANZOESISCH, Einstellungen, plan_aus_text, simuliere_viele
from roulettesim.format import prozent, ganz

print(f"{'Spins':>10}  {'europäisch':>11}  {'französisch':>12}")
sitz = {}
for rad in (EUROPAEISCH, FRANZOESISCH):
    e = Einstellungen(plan_aus_text("rot"), bankroll=1e9, spins=1_000_000, tisch_max=1e9, rad=rad)
    sitz[rad.name] = simuliere_viele(e, 10, seed=2026)
for k in range(len(sitz["europäisch"][0].kontrollpunkte)):
    n = sitz["europäisch"][0].kontrollpunkte[k][0]
    if n in (100, 1_000, 10_000, 100_000, 1_000_000):
        werte = [sum(s.kontrollpunkte[k][1] for s in sitz[r]) / 10 for r in sitz]
        print(f"{ganz(n):>10}  {prozent(werte[0]):>11}  {prozent(werte[1]):>12}")
print(f"{'Theorie':>10}  {'2,70 %':>11}  {'1,35 %':>12}")
