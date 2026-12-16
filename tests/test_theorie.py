"""Theorie gegen Simulation: Hausvorteil, Auszahlungen, Systeme, Limits."""

from fractions import Fraction

import pytest

from roulettesim import (
    EUROPAEISCH, FRANZOESISCH, SYSTEME, Einstellungen, Flat, Martingale,
    hausvorteil, plan_aus_text, simuliere, simuliere_viele, wette_aus_text,
)
from roulettesim.simulation import zusammenfassung
from roulettesim.systeme import Fibonacci, DAlembert, Paroli
from roulettesim.cli import main

ALLE_WETTEN = ["rot", "schwarz", "gerade", "ungerade", "manque", "passe", "plein:0", "plein:17",
               "split:8-9", "split:8-11", "strasse:7", "ecke:1", "linie:1", "dutzend:2", "kolonne:3"]


@pytest.mark.parametrize("text", ALLE_WETTEN)
def test_europaeisch_alle_wetten_ein_siebenunddreissigstel(text):
    assert hausvorteil(wette_aus_text(text), EUROPAEISCH) == Fraction(1, 37)


def test_zwei_komma_siebzig_prozent():
    assert round(float(hausvorteil(wette_aus_text("plein:7"), EUROPAEISCH)) * 100, 2) == 2.70


@pytest.mark.parametrize("text", ["rot", "schwarz", "gerade", "ungerade", "manque", "passe"])
def test_la_partage_halbiert_einfache_chancen(text):
    h = hausvorteil(wette_aus_text(text), FRANZOESISCH)
    assert h == Fraction(1, 74)
    assert round(float(h) * 100, 2) == 1.35


def test_la_partage_aendert_mehrfache_chancen_nicht():
    assert hausvorteil(wette_aus_text("dutzend:1"), FRANZOESISCH) == Fraction(1, 37)
    assert hausvorteil(wette_aus_text("plein:17"), FRANZOESISCH) == Fraction(1, 37)


def test_auszahlungen():
    assert wette_aus_text("plein:17").gewinn == 35
    assert wette_aus_text("split:8-9").gewinn == 17
    assert wette_aus_text("strasse:7").gewinn == 11
    assert wette_aus_text("ecke:1").gewinn == 8
    assert wette_aus_text("linie:1").gewinn == 5
    assert wette_aus_text("dutzend:1").gewinn == 2
    assert wette_aus_text("rot").gewinn == 1


def test_rot_hat_18_zahlen():
    assert len(wette_aus_text("rot").zahlen) == 18
    assert len(wette_aus_text("schwarz").zahlen) == 18


@pytest.mark.parametrize("falsch", ["plein:37", "split:1-3", "strasse:2", "dutzend:4", "blau", "ecke:3"])
def test_ungueltige_wetten(falsch):
    with pytest.raises(ValueError):
        wette_aus_text(falsch)


def test_plan_parser():
    assert len(plan_aus_text("rot")) == 1
    assert [len(s) for s in plan_aus_text("rot+plein:17,schwarz")] == [2, 1]


@pytest.mark.parametrize("rad,wette", [
    (EUROPAEISCH, "rot"), (FRANZOESISCH, "rot"), (EUROPAEISCH, "plein:17"), (EUROPAEISCH, "dutzend:1"),
])
def test_flat_simulation_trifft_theorie(rad, wette):
    e = Einstellungen(plan_aus_text(wette), Flat(), rad, spins=500_000, bankroll=1e12, tisch_max=1e9)
    z = zusammenfassung(simuliere_viele(e, 20, seed=100))
    theorie = float(hausvorteil(wette_aus_text(wette), rad))
    assert abs(z["verlustquote"] - theorie) < 4 * z["standardfehler"]


@pytest.mark.parametrize("name", sorted(SYSTEME))
def test_kein_system_aendert_den_hausvorteil(name):
    e = Einstellungen(plan_aus_text("rot"), SYSTEME[name](), FRANZOESISCH, spins=400_000,
                      bankroll=1e12, tisch_max=500)
    z = zusammenfassung(simuliere_viele(e, 20, seed=7))
    assert abs(z["verlustquote"] - float(Fraction(1, 74))) < 4 * z["standardfehler"]


def test_millionen_spins_konvergieren():
    e = Einstellungen(plan_aus_text("rot"), Flat(), EUROPAEISCH, spins=3_000_000, bankroll=1e12)
    s = simuliere(e, seed=42)
    assert s.spins == 3_000_000
    assert abs(s.verlustquote - 1 / 37) < 0.005
    assert s.kontrollpunkte[-1][0] == 2_000_000


def test_gleicher_seed_gleiches_ergebnis():
    e = Einstellungen(plan_aus_text("rot"), Martingale(), EUROPAEISCH, spins=20_000)
    assert simuliere(e, 5).ende == simuliere(e, 5).ende


def test_martingale_folge():
    m = Martingale()
    folge = []
    for gewonnen in (False, False, False, True, False):
        folge.append(m.einheiten())
        m.ergebnis(gewonnen)
    assert folge == [1, 2, 4, 8, 1]


def test_fibonacci_folge():
    f = Fibonacci()
    folge = []
    for gewonnen in (False, False, False, False, False, True, True):
        folge.append(f.einheiten())
        f.ergebnis(gewonnen)
    assert folge == [1, 1, 2, 3, 5, 8, 3]


def test_dalembert_folge():
    d = DAlembert()
    folge = []
    for gewonnen in (False, False, True, True, True):
        folge.append(d.einheiten())
        d.ergebnis(gewonnen)
    assert folge == [1, 2, 3, 2, 1]


def test_paroli_serie_von_drei():
    p = Paroli()
    folge = []
    for gewonnen in (True, True, True, True, False):
        folge.append(p.einheiten())
        p.ergebnis(gewonnen)
    assert folge == [1, 2, 4, 1, 2]


def test_tischlimit_deckelt_den_einsatz():
    e = Einstellungen(plan_aus_text("rot"), Martingale(), EUROPAEISCH, spins=50_000,
                      bankroll=1e9, tisch_max=100)
    s = simuliere(e, 3)
    assert s.hoechster_einsatz <= 100
    assert s.limit_treffer > 0


def test_ruin_stoppt_die_sitzung():
    e = Einstellungen(plan_aus_text("plein:17"), Martingale(), EUROPAEISCH, spins=1_000_000,
                      bankroll=50, tisch_max=500)
    s = simuliere(e, 1)
    assert s.ruin and s.spins < 1_000_000 and s.ende < 1


def test_gewinnziel_beendet_sitzung():
    e = Einstellungen(plan_aus_text("rot"), Flat(), FRANZOESISCH, spins=1_000_000,
                      bankroll=100, gewinnziel=110)
    s = simuliere(e, 11)
    assert s.ziel_erreicht and s.ende >= 110


class _NurNull:
    """Zufallsquelle, die immer die Null dreht."""

    def __init__(self, seed=None):
        pass

    def random(self):
        return 0.0


def test_null_kostet_bei_la_partage_den_halben_einsatz(monkeypatch):
    monkeypatch.setattr("roulettesim.simulation.random.Random", _NurNull)
    plan = plan_aus_text("rot")
    voll = simuliere(Einstellungen(plan, Flat(), EUROPAEISCH, einsatz=10, bankroll=100, spins=4), 1)
    halb = simuliere(Einstellungen(plan, Flat(), FRANZOESISCH, einsatz=10, bankroll=100, spins=4), 1)
    assert voll.ende == 60
    assert halb.ende == 80


def test_cli_ausgabe_auf_deutsch(capsys, tmp_path):
    code = main(["--spins", "20000", "--sitzungen", "2", "--wette", "rot", "--rad", "franzoesisch",
                 "--grafik", str(tmp_path / "b.png"), "--konvergenz", str(tmp_path / "k.png")])
    ausgabe = capsys.readouterr().out
    assert code == 0
    assert "Hausvorteil laut Theorie: 1,351 %" in ausgabe
    assert (tmp_path / "b.png").stat().st_size > 1000
    assert (tmp_path / "k.png").stat().st_size > 1000


def test_cli_fehler_bei_falscher_wette(capsys):
    assert main(["--wette", "blau"]) == 2
    assert "Fehler" in capsys.readouterr().err
