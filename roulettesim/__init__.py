"""Roulette-Simulator: Monte-Carlo für Einsätze, Systeme und Bankroll.

Die Bibliothek spielt beliebige Wettfolgen auf dem europäischen oder
französischen Rad (La Partage) über Millionen Spins durch und vergleicht
das Ergebnis mit dem exakten Hausvorteil.
"""

from .rad import Rad, EUROPAEISCH, FRANZOESISCH
from .wetten import Wette, wette_aus_text, plan_aus_text
from .systeme import SYSTEME, System, Flat, Martingale, Fibonacci, DAlembert, Paroli
from .simulation import Einstellungen, Sitzung, simuliere, simuliere_viele
from .theorie import hausvorteil, erwartung_pro_einsatz

__version__ = "1.0.0"

__all__ = [
    "Rad", "EUROPAEISCH", "FRANZOESISCH",
    "Wette", "wette_aus_text", "plan_aus_text",
    "SYSTEME", "System", "Flat", "Martingale", "Fibonacci", "DAlembert", "Paroli",
    "Einstellungen", "Sitzung", "simuliere", "simuliere_viele",
    "hausvorteil", "erwartung_pro_einsatz",
]
