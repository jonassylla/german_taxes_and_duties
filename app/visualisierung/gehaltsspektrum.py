"""Visualisierung Gehaltsspektrum: Datenaufbereitung für ECharts."""

import csv
import os

from ..berechnung.gesamt import berechne_gesamtabzuege
from ..berechnung.sozialversicherung import BBG_KV_PV, BBG_RV_ALV

# Modul-Level-Cache: CSV-Rohdaten (Monatsmitte → Anteil) einmal einlesen
_verteilungsdaten_cache: list[tuple[float, float]] | None = None


def _lade_verteilungsdaten_roh() -> list[tuple[float, float]]:
    """Lädt CSV-Rohdaten einmalig und cached auf Modul-Ebene."""
    global _verteilungsdaten_cache
    if _verteilungsdaten_cache is not None:
        return _verteilungsdaten_cache

    csv_pfad = os.path.join(
        os.path.dirname(__file__), '..', '..', 'daten',
        'verteilung-bruttomonatsverdienste-vollzeitbeschaeftigung.csv',
    )

    daten: list[tuple[float, float]] = []
    with open(csv_pfad, encoding='utf-8-sig') as f:
        reader = csv.reader(f, delimiter=';')
        next(reader)  # Header überspringen
        for row in reader:
            bereich = row[0].strip()
            anteil = float(row[1].strip().replace(',', '.'))

            if bereich.startswith('unter'):
                obergrenze = int(bereich.split()[-1].replace('\u00a0', '').replace(' ', ''))
                mitte = obergrenze / 2
            elif '\u2013' in bereich:
                teile = bereich.split('\u2013')
                untergrenze = int(teile[0].strip().replace('\u00a0', '').replace(' ', ''))
                obergrenze = int(teile[1].strip().replace('\u00a0', '').replace(' ', ''))
                mitte = (untergrenze + obergrenze) / 2
            else:
                continue

            daten.append((mitte * 12, anteil))

    _verteilungsdaten_cache = daten
    return daten


def _lade_einkommensverteilung(gehaelter: list[int]) -> list[float]:
    """Mappt die gecachten Verteilungsdaten auf das Gehälter-Raster."""
    verteilung = [0.0] * len(gehaelter)
    schritt = gehaelter[1] - gehaelter[0] if len(gehaelter) > 1 else 1000

    for jahresgehalt, anteil in _lade_verteilungsdaten_roh():
        idx = round(jahresgehalt / schritt)
        idx = max(0, min(idx, len(gehaelter) - 1))
        verteilung[idx] += anteil

    return [round(v, 2) for v in verteilung]


def _berechne_spektrum(
    steuerklasse_nr: int = 1,
    bundesland: str = "Berlin",
    alter: int = 30,
    kinder: int = 0,
    kirchensteuer_aktiv: bool = False,
    zusatzbeitrag_kv: float = 0.029,
    pkv: bool = False,
    max_gehalt: int = 150_000,
    schritt: int = 1_000,
) -> dict[str, list]:
    """Berechnet Ergebnisse für das gesamte Gehaltsspektrum."""
    gehaelter = list(range(0, max_gehalt + 1, schritt))
    ergebnisse = []
    for g in gehaelter:
        erg = berechne_gesamtabzuege(
            bruttojahresgehalt=g,
            steuerklasse_nr=steuerklasse_nr,
            bundesland=bundesland,
            alter=alter,
            kinder=kinder,
            kirchensteuer_aktiv=kirchensteuer_aktiv,
            zusatzbeitrag_kv=zusatzbeitrag_kv,
            pkv=pkv,
        )
        ergebnisse.append(erg)

    return {"gehaelter": gehaelter, "ergebnisse": ergebnisse}


def erstelle_kombiniertes_diagramm(
    bruttojahresgehalt: float,
    steuerklasse_nr: int = 1,
    bundesland: str = "Berlin",
    alter: int = 30,
    kinder: int = 0,
    kirchensteuer_aktiv: bool = False,
    zusatzbeitrag_kv: float = 0.029,
    pkv: bool = False,
) -> dict:
    """Berechnet alle Chart-Daten und gibt ein JSON-serialisierbares Dict zurück."""
    max_gehalt = max(150_000, int(bruttojahresgehalt) + 50_000)
    daten = _berechne_spektrum(
        steuerklasse_nr, bundesland, alter, kinder,
        kirchensteuer_aktiv, zusatzbeitrag_kv, pkv, max_gehalt,
    )
    gehaelter = daten["gehaelter"]
    ergebnisse = daten["ergebnisse"]

    netto = [e.nettojahresgehalt for e in ergebnisse]
    est = [e.einkommensteuer for e in ergebnisse]
    soli = [e.solidaritaetszuschlag for e in ergebnisse]
    kist = [e.kirchensteuer for e in ergebnisse]
    kv = [e.sozialversicherung.krankenversicherung for e in ergebnisse]
    pv = [e.sozialversicherung.pflegeversicherung for e in ergebnisse]
    rv = [e.sozialversicherung.rentenversicherung for e in ergebnisse]
    alv = [e.sozialversicherung.arbeitslosenversicherung for e in ergebnisse]

    # Grenz- und Durchschnittsbelastung
    durchschnitt = [e.abgabenquote for e in ergebnisse]
    grenz = [0.0]
    for i in range(1, len(ergebnisse)):
        delta_abzuege = ergebnisse[i].abzuege_gesamt - ergebnisse[i - 1].abzuege_gesamt
        delta_gehalt = gehaelter[i] - gehaelter[i - 1]
        grenz.append(delta_abzuege / delta_gehalt * 100 if delta_gehalt > 0 else 0)

    # Grenz-Komponenten (marginale Raten pro Abgabe in %)
    komponenten_roh = {
        "ALV": alv, "RV": rv, "PV": pv, "KV": kv,
        "Kirchensteuer": kist, "Soli": soli, "Einkommensteuer": est,
    }
    grenz_komponenten = {}
    for name, werte in komponenten_roh.items():
        g = [0.0]
        for i in range(1, len(gehaelter)):
            delta = werte[i] - werte[i - 1]
            delta_g = gehaelter[i] - gehaelter[i - 1]
            g.append(delta / delta_g * 100 if delta_g > 0 else 0)
        grenz_komponenten[name] = g

    einkommensverteilung = _lade_einkommensverteilung(gehaelter)

    return {
        "gehaelter": gehaelter,
        "netto": netto,
        "alv": alv,
        "rv": rv,
        "pv": pv,
        "kv": kv,
        "kist": kist,
        "soli": soli,
        "est": est,
        "grenz": [round(v, 2) for v in grenz],
        "durchschnitt": [round(v, 2) for v in durchschnitt],
        "grenz_komponenten": {k: [round(v, 2) for v in vals] for k, vals in grenz_komponenten.items()},
        "einkommensverteilung": einkommensverteilung,
        "bruttojahresgehalt": bruttojahresgehalt,
        "bbg_kv_pv": BBG_KV_PV,
        "bbg_rv_alv": BBG_RV_ALV,
    }
