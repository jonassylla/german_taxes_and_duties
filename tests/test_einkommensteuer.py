"""Tests fuer Einkommensteuer-Berechnung nach § 32a EStG 2026."""

import pytest
from app.berechnung.einkommensteuer import (
    berechne_einkommensteuer_tarif,
    berechne_zu_versteuerndes_einkommen,
    berechne_lohnsteuer,
    berechne_grenzsteuersatz,
)
from app.berechnung.steuerklassen import get_steuerklasse


class TestEinkommensteuerTarif:
    """Tests fuer die Tarifberechnung nach § 32a EStG."""

    def test_zone0_null(self):
        """Kein Einkommen -> keine Steuer."""
        assert berechne_einkommensteuer_tarif(0) == 0

    def test_zone0_grundfreibetrag(self):
        """Einkommen bis Grundfreibetrag -> keine Steuer."""
        assert berechne_einkommensteuer_tarif(12_348) == 0

    def test_zone1_einstieg(self):
        """Knapp ueber Grundfreibetrag -> minimale Steuer."""
        est = berechne_einkommensteuer_tarif(12_349)
        assert est == 0  # floor(sehr kleiner Wert)

    def test_zone1_mitte(self):
        """Mitte der Zone 1 (ca. 15.000 EUR)."""
        est = berechne_einkommensteuer_tarif(15_000)
        assert est > 0
        assert est < 1_000

    def test_zone1_obergrenze(self):
        """Obergrenze Zone 1 (17.799 EUR)."""
        est = berechne_einkommensteuer_tarif(17_799)
        assert est > 0

    def test_zone2_einstieg(self):
        """Einstieg Zone 2 (17.800 EUR)."""
        est = berechne_einkommensteuer_tarif(17_800)
        assert est > 0

    def test_zone2_mitte(self):
        """Mitte Zone 2 (40.000 EUR)."""
        est = berechne_einkommensteuer_tarif(40_000)
        assert est > 5_000

    def test_zone2_obergrenze(self):
        """Obergrenze Zone 2 (69.878 EUR)."""
        est = berechne_einkommensteuer_tarif(69_878)
        assert est > 15_000

    def test_zone3_einstieg(self):
        """Einstieg Zone 3 / Spitzensteuersatz (69.879 EUR)."""
        est = berechne_einkommensteuer_tarif(69_879)
        assert est > 15_000

    def test_zone3_mitte(self):
        """Mitte Zone 3 (150.000 EUR)."""
        est = berechne_einkommensteuer_tarif(150_000)
        # 0.42 * 150000 - 11135.63 = 51864.37 -> floor = 51864
        assert est == 51_864

    def test_zone4_reichensteuer(self):
        """Reichensteuersatz ab 277.826 EUR."""
        est = berechne_einkommensteuer_tarif(300_000)
        # 0.45 * 300000 - 19470.38 = 115529.62 -> floor = 115529
        assert est == 115_529

    def test_stetigkeit_zone0_zu_zone1(self):
        """Stetigkeit an der Grenze Zone 0/1."""
        est_darunter = berechne_einkommensteuer_tarif(12_348)
        est_darueber = berechne_einkommensteuer_tarif(12_349)
        assert est_darunter == 0
        assert est_darueber >= 0

    def test_stetigkeit_zone1_zu_zone2(self):
        """Stetigkeit an der Grenze Zone 1/2."""
        est1 = berechne_einkommensteuer_tarif(17_799)
        est2 = berechne_einkommensteuer_tarif(17_800)
        # Differenz sollte klein sein (max 1 EUR durch Rundung)
        assert abs(est2 - est1) <= 2

    def test_stetigkeit_zone2_zu_zone3(self):
        """Stetigkeit an der Grenze Zone 2/3."""
        est2 = berechne_einkommensteuer_tarif(69_878)
        est3 = berechne_einkommensteuer_tarif(69_879)
        assert abs(est3 - est2) <= 2

    def test_stetigkeit_zone3_zu_zone4(self):
        """Stetigkeit an der Grenze Zone 3/4."""
        est3 = berechne_einkommensteuer_tarif(277_825)
        est4 = berechne_einkommensteuer_tarif(277_826)
        assert abs(est4 - est3) <= 2

    def test_monoton_steigend(self):
        """Steuer steigt monoton mit Einkommen."""
        werte = [0, 10_000, 12_348, 15_000, 20_000, 50_000,
                 70_000, 100_000, 200_000, 300_000]
        steuern = [berechne_einkommensteuer_tarif(w) for w in werte]
        for i in range(1, len(steuern)):
            assert steuern[i] >= steuern[i - 1]

    def test_negatives_einkommen(self):
        """Negatives Einkommen -> keine Steuer."""
        assert berechne_einkommensteuer_tarif(-1000) == 0

    def test_floor_rundung(self):
        """Ergebnis ist immer ganzzahlig (floor)."""
        for zve in [15_000, 30_000, 50_000, 80_000, 200_000]:
            est = berechne_einkommensteuer_tarif(zve)
            assert est == int(est)


class TestZuVersteuerndesEinkommen:
    """Tests fuer ZVE-Berechnung."""

    def test_klasse1(self):
        sk = get_steuerklasse(1)
        zve = berechne_zu_versteuerndes_einkommen(50_000, sk, 0)
        expected = 50_000 - 1_230 - 36
        assert zve == expected

    def test_klasse2_mit_entlastung(self):
        sk = get_steuerklasse(2)
        zve = berechne_zu_versteuerndes_einkommen(50_000, sk, 0)
        expected = 50_000 - 1_230 - 36 - 4_260
        assert zve == expected

    def test_klasse6_keine_pauschbetraege(self):
        sk = get_steuerklasse(6)
        zve = berechne_zu_versteuerndes_einkommen(50_000, sk, 0)
        assert zve == 50_000

    def test_klasse5_kein_grundfreibetrag(self):
        sk = get_steuerklasse(5)
        zve = berechne_zu_versteuerndes_einkommen(50_000, sk, 0)
        expected = 50_000 - 1_230 - 36
        assert zve == expected

    def test_zve_nicht_negativ(self):
        sk = get_steuerklasse(1)
        zve = berechne_zu_versteuerndes_einkommen(500, sk, 0)
        assert zve == 0


class TestLohnsteuer:
    """Tests fuer Lohnsteuer inkl. Splitting."""

    def test_klasse1_50k(self):
        est = berechne_lohnsteuer(50_000, 1)
        assert est > 0

    def test_klasse3_splitting(self):
        """Klasse III (Splitting) sollte weniger Steuer ergeben als Klasse I."""
        est1 = berechne_lohnsteuer(80_000, 1)
        est3 = berechne_lohnsteuer(80_000, 3)
        assert est3 < est1

    def test_klasse5_hoeher_als_klasse1(self):
        """Klasse V (kein Grundfreibetrag) -> hoehere Steuer als Klasse I."""
        est1 = berechne_lohnsteuer(50_000, 1)
        est5 = berechne_lohnsteuer(50_000, 5)
        assert est5 > est1


class TestGrenzsteuersatz:
    """Tests fuer Grenzsteuersatz."""

    def test_zone0(self):
        assert berechne_grenzsteuersatz(10_000) == 0.0

    def test_zone1_einstieg(self):
        satz = berechne_grenzsteuersatz(12_349)
        assert satz > 0
        assert satz < 25

    def test_zone3_42_prozent(self):
        assert berechne_grenzsteuersatz(100_000) == 42.0

    def test_zone4_45_prozent(self):
        assert berechne_grenzsteuersatz(300_000) == 45.0
