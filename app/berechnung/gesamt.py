"""Orchestrator: Gesamtberechnung aller Abzüge vom Bruttoeinkommen."""

from dataclasses import dataclass

from .steuerklassen import get_steuerklasse
from .einkommensteuer import (
    berechne_zu_versteuerndes_einkommen,
    berechne_lohnsteuer,
)
from .solidaritaetszuschlag import berechne_solidaritaetszuschlag
from .kirchensteuer import berechne_kirchensteuer
from .sozialversicherung import (
    berechne_sozialversicherung,
    berechne_vorsorgepauschale,
    SozialversicherungErgebnis,
)


@dataclass
class Gesamtergebnis:
    bruttojahresgehalt: float
    steuerklasse: int
    zu_versteuerndes_einkommen: float
    einkommensteuer: float
    solidaritaetszuschlag: float
    kirchensteuer: float
    sozialversicherung: SozialversicherungErgebnis

    @property
    def steuern_gesamt(self) -> float:
        return self.einkommensteuer + self.solidaritaetszuschlag + self.kirchensteuer

    @property
    def abzuege_gesamt(self) -> float:
        return self.steuern_gesamt + self.sozialversicherung.gesamt

    @property
    def nettojahresgehalt(self) -> float:
        return self.bruttojahresgehalt - self.abzuege_gesamt

    @property
    def nettomonatsgehalt(self) -> float:
        return self.nettojahresgehalt / 12

    @property
    def bruttomonatsgehalt(self) -> float:
        return self.bruttojahresgehalt / 12

    @property
    def abgabenquote(self) -> float:
        """Gesamtabgabenquote in Prozent."""
        if self.bruttojahresgehalt == 0:
            return 0.0
        return self.abzuege_gesamt / self.bruttojahresgehalt * 100

    @property
    def steuerquote(self) -> float:
        """Steuerquote in Prozent."""
        if self.bruttojahresgehalt == 0:
            return 0.0
        return self.steuern_gesamt / self.bruttojahresgehalt * 100

    @property
    def sv_quote(self) -> float:
        """Sozialversicherungsquote in Prozent."""
        if self.bruttojahresgehalt == 0:
            return 0.0
        return self.sozialversicherung.gesamt / self.bruttojahresgehalt * 100


def berechne_gesamtabzuege(
    bruttojahresgehalt: float,
    steuerklasse_nr: int = 1,
    bundesland: str = "Berlin",
    alter: int = 30,
    kinder: int = 0,
    kirchensteuer_aktiv: bool = False,
    zusatzbeitrag_kv: float = 0.029,
    pkv: bool = False,
) -> Gesamtergebnis:
    """Berechnet alle Abzüge und erstellt ein Gesamtergebnis."""
    sk = get_steuerklasse(steuerklasse_nr)

    # 1. Sozialversicherung berechnen (wird auch für Vorsorgepauschale benötigt)
    sv = berechne_sozialversicherung(
        bruttojahresgehalt=bruttojahresgehalt,
        alter=alter,
        kinder=kinder,
        bundesland=bundesland,
        zusatzbeitrag=zusatzbeitrag_kv,
        pkv=pkv,
    )

    # 2. Vorsorgepauschale nach § 39b Abs. 2 Satz 5 Nr. 3 EStG
    vorsorgepauschale = berechne_vorsorgepauschale(
        bruttojahresgehalt, alter, kinder, bundesland, zusatzbeitrag_kv, pkv,
    ) if sk.vorsorgepauschale else 0

    # 3. Zu versteuerndes Einkommen
    zve = berechne_zu_versteuerndes_einkommen(
        bruttojahresgehalt, sk, vorsorgepauschale
    )

    # 4. Einkommensteuer / Lohnsteuer
    est = berechne_lohnsteuer(bruttojahresgehalt, steuerklasse_nr, vorsorgepauschale)

    # 5. Solidaritätszuschlag
    soli = berechne_solidaritaetszuschlag(est, sk.soli_freigrenze)

    # 6. Kirchensteuer
    kist = berechne_kirchensteuer(est, bundesland, kirchensteuer_aktiv)

    return Gesamtergebnis(
        bruttojahresgehalt=bruttojahresgehalt,
        steuerklasse=steuerklasse_nr,
        zu_versteuerndes_einkommen=zve,
        einkommensteuer=est,
        solidaritaetszuschlag=soli,
        kirchensteuer=kist,
        sozialversicherung=sv,
    )
