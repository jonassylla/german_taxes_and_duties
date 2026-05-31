"""Steuerklassen I-VI mit allen relevanten Parametern für 2026."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Steuerklasse:
    nummer: int
    grundfreibetrag: float
    arbeitnehmer_pauschbetrag: float
    sonderausgaben_pauschbetrag: float
    vorsorgepauschale: bool  # ob Vorsorgepauschale berücksichtigt wird
    entlastungsbetrag_alleinerziehende: float
    soli_freigrenze: float  # Jahres-Freigrenze für Soli
    splitting: bool  # Splittingverfahren (Klasse III)


STEUERKLASSEN = {
    1: Steuerklasse(
        nummer=1,
        grundfreibetrag=12_348,
        arbeitnehmer_pauschbetrag=1_230,
        sonderausgaben_pauschbetrag=36,
        vorsorgepauschale=True,
        entlastungsbetrag_alleinerziehende=0,
        soli_freigrenze=20_350,
        splitting=False,
    ),
    2: Steuerklasse(
        nummer=2,
        grundfreibetrag=12_348,
        arbeitnehmer_pauschbetrag=1_230,
        sonderausgaben_pauschbetrag=36,
        vorsorgepauschale=True,
        entlastungsbetrag_alleinerziehende=4_260,
        soli_freigrenze=20_350,
        splitting=False,
    ),
    3: Steuerklasse(
        nummer=3,
        grundfreibetrag=24_696,
        arbeitnehmer_pauschbetrag=1_230,
        sonderausgaben_pauschbetrag=36,
        vorsorgepauschale=True,
        entlastungsbetrag_alleinerziehende=0,
        soli_freigrenze=40_700,
        splitting=True,
    ),
    4: Steuerklasse(
        nummer=4,
        grundfreibetrag=12_348,
        arbeitnehmer_pauschbetrag=1_230,
        sonderausgaben_pauschbetrag=36,
        vorsorgepauschale=True,
        entlastungsbetrag_alleinerziehende=0,
        soli_freigrenze=20_350,
        splitting=False,
    ),
    5: Steuerklasse(
        nummer=5,
        grundfreibetrag=0,
        arbeitnehmer_pauschbetrag=1_230,
        sonderausgaben_pauschbetrag=36,
        vorsorgepauschale=True,
        entlastungsbetrag_alleinerziehende=0,
        soli_freigrenze=20_350,
        splitting=False,
    ),
    6: Steuerklasse(
        nummer=6,
        grundfreibetrag=0,
        arbeitnehmer_pauschbetrag=0,
        sonderausgaben_pauschbetrag=0,
        vorsorgepauschale=False,
        entlastungsbetrag_alleinerziehende=0,
        soli_freigrenze=20_350,
        splitting=False,
    ),
}


def get_steuerklasse(nummer: int) -> Steuerklasse:
    if nummer not in STEUERKLASSEN:
        raise ValueError(f"Ungültige Steuerklasse: {nummer}. Erlaubt: 1-6")
    return STEUERKLASSEN[nummer]
