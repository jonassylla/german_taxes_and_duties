"""Tests fuer Sozialversicherungs-Berechnung 2026."""

import pytest
from app.berechnung.sozialversicherung import (
    berechne_krankenversicherung,
    berechne_pflegeversicherung,
    berechne_rentenversicherung,
    berechne_arbeitslosenversicherung,
    berechne_sozialversicherung,
    BBG_KV_PV,
    BBG_RV_ALV,
)


class TestKrankenversicherung:

    def test_normal(self):
        kv = berechne_krankenversicherung(50_000, zusatzbeitrag=0.029)
        # (7,3% + 1,45%) * 50000 = 4375
        expected = round(50_000 * (0.073 + 0.0145), 2)
        assert kv == expected

    def test_bbg_cap(self):
        """Ueber BBG wird gedeckelt."""
        kv_unterhalb = berechne_krankenversicherung(BBG_KV_PV)
        kv_oberhalb = berechne_krankenversicherung(BBG_KV_PV + 10_000)
        assert kv_unterhalb == kv_oberhalb

    def test_pkv(self):
        """PKV -> KV-Beitrag = 0."""
        assert berechne_krankenversicherung(50_000, pkv=True) == 0.0

    def test_unterschiedlicher_zusatzbeitrag(self):
        kv1 = berechne_krankenversicherung(50_000, zusatzbeitrag=0.02)
        kv2 = berechne_krankenversicherung(50_000, zusatzbeitrag=0.03)
        assert kv2 > kv1


class TestPflegeversicherung:

    def test_mit_kindern(self):
        """Mit Kindern -> Basis-Satz."""
        pv = berechne_pflegeversicherung(50_000, alter=30, kinder=1)
        expected = round(50_000 * 0.018, 2)
        assert pv == expected

    def test_kinderlos_unter_23(self):
        """Kinderlos unter 23 -> kein Zuschlag."""
        pv = berechne_pflegeversicherung(50_000, alter=22, kinder=0)
        expected = round(50_000 * 0.018, 2)
        assert pv == expected

    def test_kinderlos_ab_23(self):
        """Kinderlos ab 23 -> Zuschlag 0,6%."""
        pv = berechne_pflegeversicherung(50_000, alter=30, kinder=0)
        expected = round(50_000 * (0.018 + 0.006), 2)
        assert pv == expected

    def test_2_kinder_abschlag(self):
        """2 Kinder -> Abschlag 0,25% (1 Kind ab dem 2.)."""
        pv = berechne_pflegeversicherung(50_000, alter=30, kinder=2)
        expected = round(50_000 * (0.018 - 0.0025), 2)
        assert pv == expected

    def test_5_kinder_max_abschlag(self):
        """5 Kinder -> max Abschlag 1,0% (4 Kinder ab dem 2.)."""
        pv = berechne_pflegeversicherung(50_000, alter=30, kinder=5)
        expected = round(50_000 * (0.018 - 4 * 0.0025), 2)
        assert pv == expected

    def test_6_kinder_cap(self):
        """6 Kinder -> Abschlag gedeckelt bei 4 Kindern."""
        pv5 = berechne_pflegeversicherung(50_000, alter=30, kinder=5)
        pv6 = berechne_pflegeversicherung(50_000, alter=30, kinder=6)
        # ab 5 Kindern gleicher Abschlag (max 4 * 0.25%)
        assert pv5 == pv6

    def test_sachsen_zuschlag(self):
        """Sachsen: +0,5% AN-Anteil."""
        pv_normal = berechne_pflegeversicherung(
            50_000, alter=30, kinder=1, bundesland="Berlin"
        )
        pv_sachsen = berechne_pflegeversicherung(
            50_000, alter=30, kinder=1, bundesland="Sachsen"
        )
        diff = pv_sachsen - pv_normal
        expected_diff = round(50_000 * 0.005, 2)
        assert abs(diff - expected_diff) < 0.01

    def test_bbg_cap(self):
        pv1 = berechne_pflegeversicherung(BBG_KV_PV, alter=30, kinder=1)
        pv2 = berechne_pflegeversicherung(BBG_KV_PV + 10_000, alter=30, kinder=1)
        assert pv1 == pv2


class TestRentenversicherung:

    def test_normal(self):
        rv = berechne_rentenversicherung(50_000)
        expected = round(50_000 * 0.093, 2)
        assert rv == expected

    def test_bbg_cap(self):
        rv1 = berechne_rentenversicherung(BBG_RV_ALV)
        rv2 = berechne_rentenversicherung(BBG_RV_ALV + 20_000)
        assert rv1 == rv2


class TestArbeitslosenversicherung:

    def test_normal(self):
        alv = berechne_arbeitslosenversicherung(50_000)
        expected = round(50_000 * 0.013, 2)
        assert alv == expected

    def test_bbg_cap(self):
        alv1 = berechne_arbeitslosenversicherung(BBG_RV_ALV)
        alv2 = berechne_arbeitslosenversicherung(BBG_RV_ALV + 20_000)
        assert alv1 == alv2


class TestSozialversicherungGesamt:

    def test_summe(self):
        sv = berechne_sozialversicherung(50_000, alter=30, kinder=0)
        assert sv.gesamt == (
            sv.krankenversicherung
            + sv.pflegeversicherung
            + sv.rentenversicherung
            + sv.arbeitslosenversicherung
        )

    def test_alle_positiv(self):
        sv = berechne_sozialversicherung(50_000)
        assert sv.krankenversicherung > 0
        assert sv.pflegeversicherung > 0
        assert sv.rentenversicherung > 0
        assert sv.arbeitslosenversicherung > 0
