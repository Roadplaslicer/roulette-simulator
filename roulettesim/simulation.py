"""Die Simulation: Spin für Spin mit Einsatzsystem, Tischlimit und Bankroll."""

import random
from array import array
from dataclasses import dataclass, field
from typing import List, Optional

from .rad import Rad, EUROPAEISCH
from .wetten import Wette
from .systeme import System, Flat


@dataclass
class Einstellungen:
    """Alle Stellschrauben einer Sitzung."""

    plan: List[List[Wette]]
    system: System = field(default_factory=Flat)
    rad: Rad = EUROPAEISCH
    einsatz: float = 1.0          # Grundeinsatz in Euro
    bankroll: float = 1000.0      # Startkapital in Euro
    spins: int = 100_000
    tisch_min: float = 1.0
    tisch_max: float = 500.0
    gewinnziel: Optional[float] = None   # Bankroll, bei der die Sitzung endet


@dataclass
class Sitzung:
    """Ergebnis einer Sitzung."""

    spins: int
    start: float
    ende: float
    gesamt_einsatz: float
    saldo: float
    minimum: float
    maximum: float
    hoechster_einsatz: float
    limit_treffer: int
    laengste_verlustserie: int
    ruin: bool
    ziel_erreicht: bool
    kontrollpunkte: list      # (Spins, Verlustquote bis dahin)
    verlauf: array            # Bankroll in etwa gleichen Abständen
    verlauf_spins: array      # Spin-Nummer zu jedem Wert in verlauf

    @property
    def verlustquote(self) -> float:
        """Verlust pro eingesetztem Euro. Konvergiert gegen den Hausvorteil."""
        return -self.saldo / self.gesamt_einsatz if self.gesamt_einsatz else 0.0


def _kontrollpunkte(n: int) -> list:
    """Spin-Zahlen 10, 20, 50, 100, 200, 500 ... bis n, für die Konvergenzkurve."""
    punkte, basis = [], 10
    while basis <= n:
        for m in (1, 2, 5):
            if basis * m <= n:
                punkte.append(basis * m)
        basis *= 10
    return punkte


def simuliere(e: Einstellungen, seed: Optional[int] = None) -> Sitzung:
    """Spielt eine Sitzung durch. Mit festem seed ist das Ergebnis reproduzierbar."""
    rng = random.Random(seed)
    rnd = rng.random
    n_faecher = e.rad.fächer
    partage = e.rad.la_partage
    plan = [[(w.zahlen, w.gewinn, partage and w.einfache_chance) for w in spin] for spin in e.plan]
    laenge = len(plan)
    system = e.system
    system.zuruecksetzen()

    bank = e.bankroll
    minimum = maximum = bank
    einsatz_summe = 0.0
    hoechster = 0.0
    limit_treffer = 0
    serie = laengste = 0
    ruin = ziel = False
    schritt = max(1, e.spins // 1000)
    verlauf = array("d", [bank])
    verlauf_spins = array("q", [0])
    kontroll = []
    punkte = _kontrollpunkte(e.spins)
    pi = 0
    gespielt = 0

    for i in range(1, e.spins + 1):
        einheiten = system.einheiten()
        stk = einheiten * e.einsatz
        if stk > e.tisch_max:
            stk = e.tisch_max
            limit_treffer += 1
        elif stk < e.tisch_min:
            stk = e.tisch_min
        spin = plan[(i - 1) % laenge]
        gesamt = stk * len(spin)
        if bank < e.tisch_min:
            ruin = True
            break
        faktor = 1.0
        if gesamt > bank:         # nicht genug Kapital: alles auf den Tisch
            faktor = bank / gesamt
            gesamt = bank
            stk *= faktor
        zahl = int(rnd() * n_faecher)
        saldo = 0.0
        for zahlen, gewinn, teilrueckgabe in spin:
            if zahl in zahlen:
                saldo += stk * gewinn
            elif zahl == 0 and teilrueckgabe:
                saldo -= stk * 0.5
            else:
                saldo -= stk
        bank += saldo
        einsatz_summe += gesamt
        if gesamt > hoechster:
            hoechster = gesamt
        gewonnen = saldo > 0
        system.ergebnis(gewonnen)
        if gewonnen:
            serie = 0
        else:
            serie += 1
            if serie > laengste:
                laengste = serie
        if bank < minimum:
            minimum = bank
        elif bank > maximum:
            maximum = bank
        gespielt = i
        if i % schritt == 0:
            verlauf.append(bank)
            verlauf_spins.append(i)
        if pi < len(punkte) and i == punkte[pi]:
            kontroll.append((i, -(bank - e.bankroll) / einsatz_summe))
            pi += 1
        if e.gewinnziel is not None and bank >= e.gewinnziel:
            ziel = True
            break

    if verlauf_spins[-1] != gespielt:
        verlauf.append(bank)
        verlauf_spins.append(gespielt)
    return Sitzung(
        spins=gespielt, start=e.bankroll, ende=bank, gesamt_einsatz=einsatz_summe,
        saldo=bank - e.bankroll, minimum=minimum, maximum=maximum,
        hoechster_einsatz=hoechster, limit_treffer=limit_treffer,
        laengste_verlustserie=laengste, ruin=ruin, ziel_erreicht=ziel,
        kontrollpunkte=kontroll, verlauf=verlauf, verlauf_spins=verlauf_spins,
    )


def simuliere_viele(e: Einstellungen, sitzungen: int, seed: int = 1) -> List[Sitzung]:
    """Mehrere unabhängige Sitzungen mit den Seeds seed, seed+1, ..."""
    return [simuliere(e, seed + k) for k in range(sitzungen)]


def zusammenfassung(liste: List[Sitzung]) -> dict:
    """Gepoolte Verlustquote und Ruin-Rate über mehrere Sitzungen."""
    einsatz = sum(s.gesamt_einsatz for s in liste)
    saldo = sum(s.saldo for s in liste)
    quoten = [s.verlustquote for s in liste]
    mittel = sum(quoten) / len(quoten)
    var = sum((q - mittel) ** 2 for q in quoten) / max(1, len(quoten) - 1)
    return {
        "sitzungen": len(liste),
        "spins": sum(s.spins for s in liste),
        "einsatz": einsatz,
        "saldo": saldo,
        "verlustquote": -saldo / einsatz if einsatz else 0.0,
        "standardfehler": (var / len(quoten)) ** 0.5,
        "ruin_rate": sum(s.ruin for s in liste) / len(liste),
        "ziel_rate": sum(s.ziel_erreicht for s in liste) / len(liste),
        "im_plus": sum(s.saldo > 0 for s in liste) / len(liste),
    }
