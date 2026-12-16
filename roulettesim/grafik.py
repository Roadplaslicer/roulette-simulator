"""Matplotlib-Grafiken: Bankroll-Verlauf und Konvergenz gegen den Hausvorteil."""

from .format import zahl


def _plt():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as fehler:  # pragma: no cover
        raise SystemExit("Für Grafiken wird Matplotlib gebraucht: pip install matplotlib") from fehler
    return plt


def bankroll_grafik(sitzungen, datei: str, titel: str) -> None:
    """Zeichnet den Bankroll-Verlauf aller Sitzungen in eine PNG-Datei."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(9, 5), dpi=140)
    for s in sitzungen:
        ax.plot(s.verlauf_spins, s.verlauf, linewidth=0.9, alpha=0.8)
    ax.axhline(sitzungen[0].start, color="grey", linestyle="--", linewidth=0.8, label="Startkapital")
    ax.set_xlabel("Spins")
    ax.set_ylabel("Bankroll in Euro")
    ax.set_title(titel)
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(datei)
    plt.close(fig)


def konvergenz_grafik(sitzungen, theorie: float, datei: str, titel: str) -> None:
    """Verlustquote über der Spin-Zahl (logarithmisch) mit der Theorielinie."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(9, 5), dpi=140)
    for s in sitzungen:
        if s.kontrollpunkte:
            ax.plot([p[0] for p in s.kontrollpunkte], [p[1] * 100 for p in s.kontrollpunkte],
                    linewidth=0.9, alpha=0.7)
    ax.axhline(theorie * 100, color="black", linewidth=1.4, label=f"Hausvorteil {zahl(theorie * 100)} %")
    ax.set_xscale("log")
    ax.set_xlabel("Spins (logarithmisch)")
    ax.set_ylabel("Verlust pro Einsatz in %")
    ax.set_title(titel)
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(datei)
    plt.close(fig)
