"""Deutsche Zahlenformate: 1.234,50 und 2,70 %."""


def zahl(x: float, nachkomma: int = 2) -> str:
    s = f"{x:,.{nachkomma}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def ganz(x: int) -> str:
    return zahl(x, 0)


def prozent(x: float, nachkomma: int = 2) -> str:
    return zahl(x * 100, nachkomma) + " %"
