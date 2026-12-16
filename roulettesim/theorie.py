"""Exakte Erwartungswerte: die Theorie, gegen die die Simulation läuft."""

from fractions import Fraction
from .rad import Rad


def erwartung_pro_einsatz(wette, rad: Rad) -> Fraction:
    """Erwarteter Saldo pro eingesetztem Euro bei einem Spin, als exakter Bruch."""
    summe = Fraction(0)
    for n in range(rad.fächer):
        if n in wette.zahlen:
            summe += wette.gewinn
        elif n == 0 and rad.la_partage and wette.einfache_chance:
            summe -= Fraction(1, 2)
        else:
            summe -= 1
    return summe / rad.fächer


def hausvorteil(wette, rad: Rad) -> Fraction:
    """Hausvorteil: 1/37 (2,70 %), bei einfachen Chancen mit La Partage 1/74 (1,35 %)."""
    return -erwartung_pro_einsatz(wette, rad)


def hausvorteil_plan(plan, rad: Rad) -> Fraction:
    """Mittlerer Hausvorteil eines Wettplans bei gleichen Einsätzen auf allen Wetten.

    Exakt für Pläne, deren Wetten denselben Hausvorteil haben. Bei gemischten
    Plänen ist es der Durchschnitt, der mit der tatsächlichen Einsatzverteilung
    abweichen kann.
    """
    wetten = [w for spin in plan for w in spin]
    return sum(hausvorteil(w, rad) for w in wetten) / len(wetten)
