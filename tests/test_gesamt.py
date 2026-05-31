"""Integrationstests fuer Gesamtberechnung."""

import pytest
from app.berechnung.gesamt import berechne_gesamtabzuege


class TestGesamtberechnung:

    def test_50k_klasse1_berlin(self):
        """Standardfall: 50k, Klasse I, Berlin, 30J, 0 Kinder."""
        erg = berechne_gesamtabzuege(
            bruttojahresgehalt=50_000,
            steuerklasse_nr=1,
            bundesland="Berlin",
            alter=30,
            kinder=0,
        )
        assert erg.bruttojahresgehalt == 50_000
        assert erg.einkommensteuer > 0
        assert erg.nettojahresgehalt > 0
        assert erg.nettojahresgehalt < 50_000
        assert erg.abgabenquote > 0
        assert erg.abgabenquote < 100

    def test_100k_klasse3_sachsen_2kinder(self):
        """100k, Klasse III, Sachsen, 35J, 2 Kinder."""
        erg = berechne_gesamtabzuege(
            bruttojahresgehalt=100_000,
            steuerklasse_nr=3,
            bundesland="Sachsen",
            alter=35,
            kinder=2,
        )
        assert erg.steuerklasse == 3
        assert erg.einkommensteuer > 0
        assert erg.sozialversicherung.pflegeversicherung > 0
        assert erg.nettojahresgehalt > 0

    def test_null_gehalt(self):
        """0 EUR Gehalt -> keine Abzuege."""
        erg = berechne_gesamtabzuege(bruttojahresgehalt=0)
        assert erg.einkommensteuer == 0
        assert erg.nettojahresgehalt == 0
        assert erg.abgabenquote == 0

    def test_netto_plus_abzuege_gleich_brutto(self):
        """Netto + Abzuege = Brutto."""
        for gehalt in [30_000, 50_000, 80_000, 120_000]:
            erg = berechne_gesamtabzuege(bruttojahresgehalt=gehalt)
            summe = erg.nettojahresgehalt + erg.abzuege_gesamt
            assert abs(summe - gehalt) < 1  # Rundungstoleranzen

    def test_klasse5_hoehere_steuer(self):
        """Klasse V hat hoehere Steuer als Klasse I."""
        erg1 = berechne_gesamtabzuege(50_000, steuerklasse_nr=1)
        erg5 = berechne_gesamtabzuege(50_000, steuerklasse_nr=5)
        assert erg5.einkommensteuer > erg1.einkommensteuer

    def test_klasse3_niedrigere_steuer(self):
        """Klasse III (Splitting) hat niedrigere Steuer als Klasse I."""
        erg1 = berechne_gesamtabzuege(80_000, steuerklasse_nr=1)
        erg3 = berechne_gesamtabzuege(80_000, steuerklasse_nr=3)
        assert erg3.einkommensteuer < erg1.einkommensteuer

    def test_kirchensteuer_optional(self):
        """Kirchensteuer nur wenn aktiviert."""
        erg_ohne = berechne_gesamtabzuege(50_000, kirchensteuer_aktiv=False)
        erg_mit = berechne_gesamtabzuege(50_000, kirchensteuer_aktiv=True)
        assert erg_ohne.kirchensteuer == 0
        assert erg_mit.kirchensteuer > 0

    def test_monatsgehalt(self):
        """Monatsgehalt = Jahresgehalt / 12."""
        erg = berechne_gesamtabzuege(60_000)
        assert abs(erg.bruttomonatsgehalt - 5_000) < 0.01
        assert abs(erg.nettomonatsgehalt - erg.nettojahresgehalt / 12) < 0.01

    def test_pkv(self):
        """PKV: KV-Beitrag = 0."""
        erg = berechne_gesamtabzuege(80_000, pkv=True)
        assert erg.sozialversicherung.krankenversicherung == 0

    def test_quoten_summe(self):
        """Steuerquote + SV-Quote = Abgabenquote."""
        erg = berechne_gesamtabzuege(60_000)
        assert abs(erg.steuerquote + erg.sv_quote - erg.abgabenquote) < 0.01
