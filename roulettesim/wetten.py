"""Wetten auf Zahlenmengen und ihre Auszahlung."""

from dataclasses import dataclass
from .rad import ROT, SCHWARZ

_EINFACH = {
    "rot": ROT,
    "schwarz": SCHWARZ,
    "gerade": frozenset(range(2, 37, 2)),
    "ungerade": frozenset(range(1, 37, 2)),
    "manque": frozenset(range(1, 19)),
    "passe": frozenset(range(19, 37)),
}


@dataclass(frozen=True)
class Wette:
    """Eine Setzart: gedeckte Zahlen und Auszahlung (Gewinn pro Einsatzeinheit)."""

    name: str
    zahlen: frozenset
    einfache_chance: bool = False

    @property
    def gewinn(self) -> int:
        """Reingewinn pro Einsatz: 35:1 auf Plein, 1:1 auf Rot und so weiter."""
        return 36 // len(self.zahlen) - 1


def wette_aus_text(text: str) -> Wette:
    """Liest eine Wette aus Text.

    Beispiele: rot, schwarz, gerade, ungerade, manque, passe, plein:17,
    dutzend:2, kolonne:3, split:8-9, strasse:7, ecke:1, linie:1.
    """
    t = text.strip().lower().replace("ß", "ss")
    if t in _EINFACH:
        return Wette(t, _EINFACH[t], einfache_chance=True)
    art, _, wert = t.partition(":")
    try:
        if art == "plein":
            n = int(wert)
            if not 0 <= n <= 36:
                raise ValueError
            return Wette(f"plein:{n}", frozenset({n}))
        if art == "dutzend":
            d = int(wert)
            if d not in (1, 2, 3):
                raise ValueError
            return Wette(t, frozenset(range(12 * (d - 1) + 1, 12 * d + 1)))
        if art == "kolonne":
            k = int(wert)
            if k not in (1, 2, 3):
                raise ValueError
            return Wette(t, frozenset(range(k, 37, 3)))
        if art == "split":
            a, b = (int(x) for x in wert.split("-"))
            if not (0 <= a < b <= 36) or not (
                (b - a == 3 and a >= 1) or (b - a == 1 and a % 3 != 0 and a >= 1) or (a == 0 and b in (1, 2, 3))
            ):
                raise ValueError
            return Wette(t, frozenset({a, b}))
        if art == "strasse":
            s = int(wert)
            if s % 3 != 1 or not 1 <= s <= 34:
                raise ValueError
            return Wette(t, frozenset({s, s + 1, s + 2}))
        if art == "ecke":
            e = int(wert)
            if e % 3 == 0 or not 1 <= e <= 32:
                raise ValueError
            return Wette(t, frozenset({e, e + 1, e + 3, e + 4}))
        if art == "linie":
            s = int(wert)
            if s % 3 != 1 or not 1 <= s <= 31:
                raise ValueError
            return Wette(t, frozenset(range(s, s + 6)))
    except ValueError:
        pass
    raise ValueError(f"Unbekannte oder ungültige Wette: {text!r}")


def plan_aus_text(text: str) -> list:
    """Liest einen Wettplan: Komma wechselt die Wette von Spin zu Spin,
    Plus setzt mehrere Wetten im selben Spin.

    "rot" ergibt immer Rot. "rot,schwarz" wechselt ab. "rot+plein:17" setzt
    beides gleichzeitig. Rückgabe: Liste von Spins, jeder Spin eine Liste von Wetten.
    """
    plan = []
    for spin in text.split(","):
        plan.append([wette_aus_text(w) for w in spin.split("+") if w.strip()])
    if not plan or any(not s for s in plan):
        raise ValueError("Leerer Wettplan")
    return plan
