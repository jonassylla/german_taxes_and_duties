"""Kirchensteuer-Berechnung 2026.

8% in Bayern und Baden-Württemberg, 9% in allen anderen Bundesländern.
"""

KIRCHENSTEUER_8_PROZENT = {"Bayern", "Baden-Württemberg"}


def berechne_kirchensteuer(
    einkommensteuer: float,
    bundesland: str,
    kirchensteuer_aktiv: bool = False,
) -> float:
    """Berechnet die Kirchensteuer als Prozentsatz der Einkommensteuer."""
    if not kirchensteuer_aktiv:
        return 0.0

    if bundesland in KIRCHENSTEUER_8_PROZENT:
        satz = 0.08
    else:
        satz = 0.09

    return round(einkommensteuer * satz, 2)
