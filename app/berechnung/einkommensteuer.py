"""Einkommensteuer-Berechnung nach § 32a EStG Tarif 2026."""

import math

from .steuerklassen import Steuerklasse, get_steuerklasse


def berechne_zu_versteuerndes_einkommen(
    bruttojahresgehalt: float,
    steuerklasse: Steuerklasse,
    vorsorgepauschale: float = 0,
) -> float:
    """Berechnet das zu versteuernde Einkommen (ZVE).

    Abzüge: AN-Pauschbetrag, Sonderausgaben-Pauschbetrag,
    Entlastungsbetrag Alleinerziehende (Kl. II), Vorsorgepauschale.
    """
    zve = bruttojahresgehalt
    zve -= steuerklasse.arbeitnehmer_pauschbetrag
    zve -= steuerklasse.sonderausgaben_pauschbetrag
    zve -= steuerklasse.entlastungsbetrag_alleinerziehende
    zve -= vorsorgepauschale
    return max(zve, 0)


def berechne_einkommensteuer_tarif(zve: float) -> float:
    """Berechnet die Einkommensteuer nach § 32a EStG 2026.

    Tarifzonen:
      Zone 0: bis 12.348 EUR -> 0
      Zone 1: 12.349 - 17.799 EUR -> (914.51*y + 1400)*y
      Zone 2: 17.800 - 69.878 EUR -> (173.10*z + 2397)*z + 1034.87
      Zone 3: 69.879 - 277.825 EUR -> 0.42*zve - 11135.63
      Zone 4: ab 277.826 EUR -> 0.45*zve - 19470.38

    Rückgabe wird auf volle EUR abgerundet (§ 32a Abs. 1 S. 6 EStG).
    """
    if zve <= 0:
        return 0

    zve_gerundet = math.floor(zve)

    if zve_gerundet <= 12_348:
        est = 0
    elif zve_gerundet <= 17_799:
        y = (zve_gerundet - 12_348) / 10_000
        est = (914.51 * y + 1_400) * y
    elif zve_gerundet <= 69_878:
        z = (zve_gerundet - 17_799) / 10_000
        est = (173.10 * z + 2_397) * z + 1_034.87
    elif zve_gerundet <= 277_825:
        est = 0.42 * zve_gerundet - 11_135.63
    else:
        est = 0.45 * zve_gerundet - 19_470.38

    return math.floor(est)


GRUNDFREIBETRAG_STANDARD = 12_348


def berechne_lohnsteuer(
    bruttojahresgehalt: float,
    steuerklasse_nr: int,
    vorsorgepauschale: float = 0,
) -> float:
    """Berechnet die jährliche Lohnsteuer inkl. Splittingverfahren (Kl. III).

    Klasse V/VI: Grundfreibetrag wird im Tarif neutralisiert, indem das ZVE
    um den Standard-Grundfreibetrag erhöht wird (der Freibetrag ist bereits
    beim Ehepartner in Klasse III berücksichtigt bzw. entfällt bei Kl. VI).
    """
    sk = get_steuerklasse(steuerklasse_nr)
    zve = berechne_zu_versteuerndes_einkommen(
        bruttojahresgehalt, sk, vorsorgepauschale
    )

    if sk.grundfreibetrag == 0 and not sk.splitting:
        # Klasse V/VI: Grundfreibetrag im Tarif neutralisieren
        zve += GRUNDFREIBETRAG_STANDARD

    if sk.splitting:
        # Splittingverfahren: ZVE halbieren, Tarif berechnen, verdoppeln
        est_halb = berechne_einkommensteuer_tarif(zve / 2)
        return est_halb * 2
    else:
        return berechne_einkommensteuer_tarif(zve)


def berechne_grenzsteuersatz(zve: float) -> float:
    """Berechnet den Grenzsteuersatz bei gegebenem ZVE (in Prozent)."""
    if zve <= 12_348:
        return 0.0
    elif zve <= 17_799:
        y = (zve - 12_348) / 10_000
        return (2 * 914.51 * y + 1_400) / 10_000 * 100
    elif zve <= 69_878:
        z = (zve - 17_799) / 10_000
        return (2 * 173.10 * z + 2_397) / 10_000 * 100
    elif zve <= 277_825:
        return 42.0
    else:
        return 45.0
