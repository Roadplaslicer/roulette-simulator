"""Einsatzsysteme. Jedes System bestimmt nur die Einsatzhöhe in Grundeinheiten.

Ein Spin gilt als Gewinn, wenn der Saldo des Spins positiv ist. Alles andere,
auch die halbe Rückgabe bei La Partage, zählt als Verlust.
"""

FIB = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597, 2584, 4181, 6765]


class System:
    """Basis: Einsatz in Grundeinheiten und Rückmeldung nach jedem Spin."""

    name = "basis"

    def __init__(self):
        self.zuruecksetzen()

    def zuruecksetzen(self) -> None:
        pass

    def einheiten(self) -> int:
        return 1

    def ergebnis(self, gewonnen: bool) -> None:
        pass


class Flat(System):
    """Immer derselbe Einsatz."""

    name = "flat"


class Martingale(System):
    """Nach einem Verlust verdoppeln, nach einem Gewinn zurück auf eine Einheit."""

    name = "martingale"

    def zuruecksetzen(self):
        self.stufe = 1

    def einheiten(self):
        return self.stufe

    def ergebnis(self, gewonnen):
        self.stufe = 1 if gewonnen else self.stufe * 2


class Fibonacci(System):
    """Nach Verlust eine Stelle vor in der Folge 1, 1, 2, 3, 5, 8 ...,
    nach Gewinn zwei Stellen zurück."""

    name = "fibonacci"

    def zuruecksetzen(self):
        self.i = 0

    def einheiten(self):
        return FIB[min(self.i, len(FIB) - 1)]

    def ergebnis(self, gewonnen):
        self.i = max(0, self.i - 2) if gewonnen else self.i + 1


class DAlembert(System):
    """Nach Verlust eine Einheit mehr, nach Gewinn eine weniger (mindestens eine)."""

    name = "dalembert"

    def zuruecksetzen(self):
        self.stufe = 1

    def einheiten(self):
        return self.stufe

    def ergebnis(self, gewonnen):
        self.stufe = max(1, self.stufe - 1) if gewonnen else self.stufe + 1


class Paroli(System):
    """Nach Gewinn verdoppeln, bis die Serie (Standard: drei Gewinne) voll ist.
    Nach Verlust oder voller Serie zurück auf eine Einheit."""

    name = "paroli"

    def __init__(self, serie: int = 3):
        self.serie = serie
        super().__init__()

    def zuruecksetzen(self):
        self.gewinne = 0

    def einheiten(self):
        return 2 ** self.gewinne

    def ergebnis(self, gewonnen):
        if gewonnen and self.gewinne + 1 < self.serie:
            self.gewinne += 1
        else:
            self.gewinne = 0


SYSTEME = {c.name: c for c in (Flat, Martingale, Fibonacci, DAlembert, Paroli)}
