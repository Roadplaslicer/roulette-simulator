"""Kommandozeile: python -m roulettesim --help"""

import argparse
import sys

from .rad import rad_aus_text
from .wetten import plan_aus_text
from .systeme import SYSTEME
from .simulation import Einstellungen, simuliere_viele, zusammenfassung
from .theorie import hausvorteil_plan
from .format import zahl, ganz, prozent


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="roulettesim",
        description="Roulette-Simulator: Einsatzsysteme, Tischlimit und Bankroll über viele Spins.",
        epilog="Beispiel: python -m roulettesim --system martingale --wette rot --rad franzoesisch --spins 1000000",
    )
    p.add_argument("--wette", default="rot", help="Wette oder Plan, z. B. rot, plein:17, rot+plein:17, rot,schwarz (Standard: rot)")
    p.add_argument("--system", default="flat", choices=sorted(SYSTEME), help="Einsatzsystem (Standard: flat)")
    p.add_argument("--rad", default="europaeisch", help="europaeisch oder franzoesisch (La Partage)")
    p.add_argument("--spins", type=int, default=1_000_000, help="Spins pro Sitzung (Standard: 1.000.000)")
    p.add_argument("--sitzungen", type=int, default=5, help="Anzahl unabhängiger Sitzungen (Standard: 5)")
    p.add_argument("--einsatz", type=float, default=1.0, help="Grundeinsatz in Euro (Standard: 1)")
    p.add_argument("--bankroll", type=float, default=1000.0, help="Startkapital in Euro (Standard: 1000)")
    p.add_argument("--tisch-min", type=float, default=1.0, help="Mindesteinsatz des Tisches in Euro")
    p.add_argument("--tisch-max", type=float, default=500.0, help="Höchsteinsatz des Tisches in Euro")
    p.add_argument("--gewinnziel", type=float, default=None, help="Sitzung endet, sobald die Bankroll dieses Ziel erreicht")
    p.add_argument("--seed", type=int, default=1, help="Startwert für reproduzierbare Läufe (Standard: 1)")
    p.add_argument("--grafik", metavar="DATEI.png", help="Bankroll-Verlauf als Grafik speichern (braucht Matplotlib)")
    p.add_argument("--konvergenz", metavar="DATEI.png", help="Konvergenz der Verlustquote als Grafik speichern")
    return p


def main(argv=None) -> int:
    a = parser().parse_args(argv)
    try:
        plan = plan_aus_text(a.wette)
        rad = rad_aus_text(a.rad)
    except ValueError as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 2
    if a.spins < 1 or a.sitzungen < 1 or a.einsatz <= 0 or a.tisch_min > a.tisch_max:
        print("Fehler: Spins, Sitzungen und Einsatz müssen positiv sein, tisch-min höchstens tisch-max.", file=sys.stderr)
        return 2

    e = Einstellungen(plan=plan, system=SYSTEME[a.system](), rad=rad, einsatz=a.einsatz,
                      bankroll=a.bankroll, spins=a.spins, tisch_min=a.tisch_min,
                      tisch_max=a.tisch_max, gewinnziel=a.gewinnziel)
    sitzungen = simuliere_viele(e, a.sitzungen, a.seed)
    z = zusammenfassung(sitzungen)
    theorie = float(hausvorteil_plan(plan, rad))

    print(f"Roulette-Simulation: {a.wette} | System {a.system} | Rad {rad}")
    print(f"{ganz(a.sitzungen)} Sitzungen mit je bis zu {ganz(a.spins)} Spins, Grundeinsatz {zahl(a.einsatz)} Euro, "
          f"Bankroll {zahl(a.bankroll)} Euro, Tischlimit {zahl(a.tisch_min)} bis {zahl(a.tisch_max)} Euro")
    print()
    print(f"{'Nr.':>3} {'Spins':>11} {'Ende (Euro)':>14} {'Tief (Euro)':>14} {'Hoch (Euro)':>12} {'Verlustquote':>13}  Status")
    for k, s in enumerate(sitzungen, 1):
        status = "Ruin" if s.ruin else ("Ziel erreicht" if s.ziel_erreicht else "durchgespielt")
        print(f"{k:>3} {ganz(s.spins):>11} {zahl(s.ende):>14} {zahl(s.minimum):>14} {zahl(s.maximum):>12} {prozent(s.verlustquote):>13}  {status}")
    print()
    print(f"Gesamt: {ganz(z['spins'])} Spins, eingesetzt {zahl(z['einsatz'], 0)} Euro, Saldo {zahl(z['saldo'])} Euro")
    print(f"Gemessene Verlustquote: {prozent(z['verlustquote'], 3)} (Standardfehler {prozent(z['standardfehler'], 3)})")
    print(f"Hausvorteil laut Theorie: {prozent(theorie, 3)}")
    print(f"Sitzungen im Plus: {prozent(z['im_plus'], 0)} | Ruin: {prozent(z['ruin_rate'], 0)}")
    if any(s.limit_treffer for s in sitzungen):
        print(f"Tischlimit erreicht: {ganz(sum(s.limit_treffer for s in sitzungen))} Mal, "
              f"längste Verlustserie {ganz(max(s.laengste_verlustserie for s in sitzungen))} Spins")
    print("Ein System ändert die Streuung, nicht die Verlustquote pro Einsatz.")

    titel = f"{a.system} auf {a.wette}, {rad}, {ganz(a.spins)} Spins"
    if a.grafik:
        from .grafik import bankroll_grafik
        bankroll_grafik(sitzungen, a.grafik, titel)
        print(f"Grafik gespeichert: {a.grafik}")
    if a.konvergenz:
        from .grafik import konvergenz_grafik
        konvergenz_grafik(sitzungen, theorie, a.konvergenz, titel)
        print(f"Grafik gespeichert: {a.konvergenz}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
