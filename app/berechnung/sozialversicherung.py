"""Sozialversicherungsbeiträge 2026.

Krankenversicherung (KV), Pflegeversicherung (PV),
Rentenversicherung (RV), Arbeitslosenversicherung (ALV).
"""

from dataclasses import dataclass

# Beitragsbemessungsgrenzen 2026 (jährlich)
BBG_KV_PV = 69_750  # Kranken- und Pflegeversicherung
BBG_RV_ALV = 101_400  # Renten- und Arbeitslosenversicherung

# Beitragssätze (AN-Anteil)
KV_ALLGEMEIN_AN = 0.073  # 7,3% allgemeiner Beitragssatz AN-Anteil
KV_ERMAESSIGT_AN = 0.07  # 7,0% ermäßigter Beitragssatz AN-Anteil (für Vorsorgepauschale)
PV_BASIS = 0.018  # 1,8% Basis-Beitragssatz AN-Anteil
PV_ZUSCHLAG_KINDERLOS = 0.006  # +0,6% für Kinderlose ab 23
PV_ABSCHLAG_PRO_KIND = 0.0025  # -0,25% pro Kind ab dem 2. Kind (max 5 Kinder)
PV_SACHSEN_ZUSCHLAG = 0.005  # +0,5% AN-Anteil in Sachsen
RV_AN = 0.093  # 9,3% AN-Anteil
ALV_AN = 0.013  # 1,3% AN-Anteil


@dataclass
class SozialversicherungErgebnis:
    krankenversicherung: float
    pflegeversicherung: float
    rentenversicherung: float
    arbeitslosenversicherung: float

    @property
    def gesamt(self) -> float:
        return (
            self.krankenversicherung
            + self.pflegeversicherung
            + self.rentenversicherung
            + self.arbeitslosenversicherung
        )


def berechne_krankenversicherung(
    bruttojahresgehalt: float,
    zusatzbeitrag: float = 0.029,  # durchschn. Zusatzbeitrag 2026: 2,9%
    pkv: bool = False,
) -> float:
    """Berechnet den AN-Anteil Krankenversicherung.

    GKV: 7,3% + halber Zusatzbeitrag, gedeckelt an BBG.
    PKV: 0 (individuelle Prämie, nicht hier berechnet).
    """
    if pkv:
        return 0.0

    beitragspflichtiges_gehalt = min(bruttojahresgehalt, BBG_KV_PV)
    satz = KV_ALLGEMEIN_AN + zusatzbeitrag / 2
    return round(beitragspflichtiges_gehalt * satz, 2)


def berechne_pflegeversicherung(
    bruttojahresgehalt: float,
    alter: int = 30,
    kinder: int = 0,
    bundesland: str = "Berlin",
    pkv: bool = False,
) -> float:
    """Berechnet den AN-Anteil Pflegeversicherung.

    Basis: 1,8%
    + 0,6% Zuschlag für Kinderlose ab 23 Jahren
    - 0,25% Abschlag pro Kind ab dem 2. Kind (max bei 5 Kindern)
    + 0,5% Zuschlag in Sachsen
    """
    if pkv:
        # PV gilt auch bei PKV, aber hier vereinfacht
        # In der Praxis zahlen PKV-Versicherte den vollen PV-Beitrag
        pass

    beitragspflichtiges_gehalt = min(bruttojahresgehalt, BBG_KV_PV)

    satz = PV_BASIS

    # Zuschlag für Kinderlose ab 23
    if kinder == 0 and alter >= 23:
        satz += PV_ZUSCHLAG_KINDERLOS

    # Abschlag für Kinder ab dem 2. Kind
    if kinder >= 2:
        abschlag_kinder = min(kinder - 1, 4) * PV_ABSCHLAG_PRO_KIND
        satz -= abschlag_kinder

    # Sachsen-Zuschlag
    if bundesland == "Sachsen":
        satz += PV_SACHSEN_ZUSCHLAG

    satz = max(satz, 0)

    return round(beitragspflichtiges_gehalt * satz, 2)


def berechne_rentenversicherung(bruttojahresgehalt: float) -> float:
    """Berechnet den AN-Anteil Rentenversicherung (9,3%, BBG 101.400)."""
    beitragspflichtiges_gehalt = min(bruttojahresgehalt, BBG_RV_ALV)
    return round(beitragspflichtiges_gehalt * RV_AN, 2)


def berechne_arbeitslosenversicherung(bruttojahresgehalt: float) -> float:
    """Berechnet den AN-Anteil Arbeitslosenversicherung (1,3%, BBG 101.400)."""
    beitragspflichtiges_gehalt = min(bruttojahresgehalt, BBG_RV_ALV)
    return round(beitragspflichtiges_gehalt * ALV_AN, 2)


def berechne_vorsorgepauschale(
    bruttojahresgehalt: float,
    alter: int = 30,
    kinder: int = 0,
    bundesland: str = "Berlin",
    zusatzbeitrag: float = 0.029,
    pkv: bool = False,
) -> float:
    """Berechnet die Vorsorgepauschale nach § 39b Abs. 2 Satz 5 Nr. 3 EStG.

    Die Vorsorgepauschale ist ein steuerlicher Abzug und unterscheidet sich
    von den tatsächlichen SV-Beiträgen:
    - RV: AN-Anteil (identisch mit tatsächlichem Beitrag)
    - KV: Ermäßigter Beitragssatz (14,0%/2 = 7,0%) statt allgemeiner (14,6%/2 = 7,3%)
    - PV: Tatsächlicher PV-Satz (identisch mit tatsächlichem Beitrag)
    - ALV: Nicht enthalten (Kappungsgrenze 1.900 EUR wird bei üblichen
      Gehältern immer überschritten)
    """
    # Teilbetrag Rentenversicherung
    rv = RV_AN * min(bruttojahresgehalt, BBG_RV_ALV)

    # Teilbetrag Krankenversicherung (ermäßigter Beitragssatz)
    if pkv:
        kv = 0.0
    else:
        kv_satz = KV_ERMAESSIGT_AN + zusatzbeitrag / 2
        kv = kv_satz * min(bruttojahresgehalt, BBG_KV_PV)

    # Teilbetrag Pflegeversicherung (identisch mit tatsächlichem Beitrag)
    pv = berechne_pflegeversicherung(bruttojahresgehalt, alter, kinder, bundesland, pkv)

    return rv + kv + pv


def berechne_sozialversicherung(
    bruttojahresgehalt: float,
    alter: int = 30,
    kinder: int = 0,
    bundesland: str = "Berlin",
    zusatzbeitrag: float = 0.029,
    pkv: bool = False,
) -> SozialversicherungErgebnis:
    """Berechnet alle Sozialversicherungsbeiträge (AN-Anteil)."""
    return SozialversicherungErgebnis(
        krankenversicherung=berechne_krankenversicherung(
            bruttojahresgehalt, zusatzbeitrag, pkv
        ),
        pflegeversicherung=berechne_pflegeversicherung(
            bruttojahresgehalt, alter, kinder, bundesland, pkv
        ),
        rentenversicherung=berechne_rentenversicherung(bruttojahresgehalt),
        arbeitslosenversicherung=berechne_arbeitslosenversicherung(
            bruttojahresgehalt
        ),
    )
