"""Das Rad: 37 Fächer (0 bis 36), optional mit La-Partage-Regel."""

from dataclasses import dataclass

ROT = frozenset({1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36})
SCHWARZ = frozenset(set(range(1, 37)) - ROT)


@dataclass(frozen=True)
class Rad:
    """Ein Roulette-Rad mit seinen Regeln.

    Beide Räder haben 37 Fächer. Beim französischen Rad gilt La Partage:
    Fällt die Null, bekommt man bei den einfachen Chancen die Hälfte des
    Einsatzes zurück.
    """

    name: str
    la_partage: bool = False
    fächer: int = 37

    def __str__(self) -> str:
        return self.name


EUROPAEISCH = Rad("europäisch", la_partage=False)
FRANZOESISCH = Rad("französisch (La Partage)", la_partage=True)


def rad_aus_text(text: str) -> Rad:
    """Wählt ein Rad nach Name: europaeisch/europäisch oder franzoesisch/französisch."""
    t = text.strip().lower().replace("ä", "ae").replace("ö", "oe")
    if t.startswith("europ"):
        return EUROPAEISCH
    if t.startswith("franz") or t in ("la-partage", "partage"):
        return FRANZOESISCH
    raise ValueError(f"Unbekanntes Rad: {text!r} (erlaubt: europaeisch, franzoesisch)")
