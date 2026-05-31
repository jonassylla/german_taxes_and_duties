"""Solidaritätszuschlag-Berechnung 2026.

5,5% der Einkommensteuer mit Freigrenze und Milderungszone.
"""


def berechne_solidaritaetszuschlag(
    einkommensteuer: float,
    freigrenze: float = 20_350,
) -> float:
    """Berechnet den Solidaritätszuschlag.

    - Freigrenze: 20.350 EUR (Kl. I/II/IV/V/VI) bzw. 40.700 EUR (Kl. III)
    - Milderungszone: 11,9% des Betrags über der Freigrenze
    - Regulär: 5,5% der ESt

    Der Soli ist der kleinere Wert aus regulärem Soli und Milderungszone.
    """
    if einkommensteuer <= freigrenze:
        return 0.0

    soli_regulaer = einkommensteuer * 0.055
    soli_milderung = (einkommensteuer - freigrenze) * 0.119

    return round(min(soli_regulaer, soli_milderung), 2)
