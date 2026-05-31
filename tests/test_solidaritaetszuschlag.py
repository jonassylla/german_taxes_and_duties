"""Tests fuer Solidaritaetszuschlag-Berechnung 2026."""

import pytest
from app.berechnung.solidaritaetszuschlag import berechne_solidaritaetszuschlag


class TestSolidaritaetszuschlag:

    def test_unter_freigrenze(self):
        """ESt unter Freigrenze -> kein Soli."""
        assert berechne_solidaritaetszuschlag(15_000) == 0.0
        assert berechne_solidaritaetszuschlag(20_350) == 0.0

    def test_knapp_ueber_freigrenze_milderung(self):
        """Knapp ueber Freigrenze -> Milderungszone greift."""
        soli = berechne_solidaritaetszuschlag(20_500)
        # Milderung: (20500 - 20350) * 0.119 = 17.85
        # Regulaer: 20500 * 0.055 = 1127.50
        # Min -> 17.85
        assert soli == round(150 * 0.119, 2)

    def test_hohe_est_regulaer(self):
        """Bei hoher ESt -> regulaerer Soli (5,5%)."""
        soli = berechne_solidaritaetszuschlag(50_000)
        assert soli == round(50_000 * 0.055, 2)

    def test_klasse3_freigrenze(self):
        """Klasse III: hoehere Freigrenze (40.700)."""
        assert berechne_solidaritaetszuschlag(35_000, freigrenze=40_700) == 0.0

    def test_null_est(self):
        assert berechne_solidaritaetszuschlag(0) == 0.0

    def test_milderung_kleiner_als_regulaer(self):
        """In der Milderungszone ist der Milderungssoli kleiner als der regulaere."""
        est = 21_000
        soli = berechne_solidaritaetszuschlag(est)
        regulaer = est * 0.055
        assert soli < regulaer

    def test_uebergang_milderung_zu_regulaer(self):
        """Irgendwann wird der regulaere Soli niedriger als die Milderung."""
        # Bei est = freigrenze / (1 - 0.119/0.055) sind beide gleich
        # In der Praxis: bei hohen ESt-Werten greift regulaer
        soli_niedrig = berechne_solidaritaetszuschlag(22_000)
        soli_hoch = berechne_solidaritaetszuschlag(100_000)
        assert soli_hoch == round(100_000 * 0.055, 2)
