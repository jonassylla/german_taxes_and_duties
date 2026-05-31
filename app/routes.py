"""Flask Routes: Formular, Ergebnisseite und Methodik."""

import json

from flask import Blueprint, render_template, request, flash, redirect, url_for
from werkzeug.datastructures import MultiDict

from .berechnung.gesamt import berechne_gesamtabzuege
from .berechnung import sozialversicherung as sv_modul
from .berechnung.steuerklassen import STEUERKLASSEN
from .visualisierung.gehaltsspektrum import erstelle_kombiniertes_diagramm

main = Blueprint("main", __name__)

STEUERKLASSE_LABELS = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI"}


def _parse_formular(form: MultiDict) -> dict:
    """Extrahiert und validiert Formulardaten."""
    gehalt = float(form.get("gehalt", "50000").replace(".", ""))
    zeitraum = form.get("gehalt_zeitraum", "jahr")
    if zeitraum == "monat":
        gehalt *= 12

    steuerklasse_nr = int(form.get("steuerklasse", 1))
    bundesland = form.get("bundesland", "Berlin")
    alter = int(form.get("alter", 30))
    kinder = int(form.get("kinder", 0))
    kv_typ = form.get("kv_typ", "gkv")
    zusatzbeitrag = float(form.get("zusatzbeitrag", 2.9)) / 100
    kirchensteuer = form.get("kirchensteuer") == "on"
    pkv = kv_typ == "pkv"

    return {
        "bruttojahresgehalt": gehalt,
        "steuerklasse_nr": steuerklasse_nr,
        "bundesland": bundesland,
        "alter": alter,
        "kinder": kinder,
        "kirchensteuer_aktiv": kirchensteuer,
        "zusatzbeitrag_kv": zusatzbeitrag,
        "pkv": pkv,
    }


@main.route("/")
def index():
    return render_template("index.html")


@main.route("/ergebnis", methods=["POST"])
def ergebnis():
    try:
        params = _parse_formular(request.form)
    except (ValueError, TypeError) as e:
        flash(f"Ungültige Eingabe: {e}", "danger")
        return redirect(url_for("main.index"))

    erg = berechne_gesamtabzuege(**params)

    # Chart-Daten als JSON
    chart_data = erstelle_kombiniertes_diagramm(**params)

    # Formular-Parameter für Pre-Fill auf Ergebnisseite
    form_params = {
        "gehalt": params["bruttojahresgehalt"],
        "steuerklasse": params["steuerklasse_nr"],
        "steuerklasse_label": STEUERKLASSE_LABELS[params["steuerklasse_nr"]],
        "bundesland": params["bundesland"],
        "alter": params["alter"],
        "kinder": params["kinder"],
        "kv_typ": "pkv" if params["pkv"] else "gkv",
        "zusatzbeitrag": round(params["zusatzbeitrag_kv"] * 100, 1),
        "kirchensteuer": params["kirchensteuer_aktiv"],
    }

    return render_template(
        "ergebnis.html",
        erg=erg,
        chart_data=json.dumps(chart_data),
        params=form_params,
    )


@main.route("/methodik")
def methodik():
    sv_konstanten = {
        "bbg_kv_pv": sv_modul.BBG_KV_PV,
        "bbg_rv_alv": sv_modul.BBG_RV_ALV,
        "kv_allgemein_an": sv_modul.KV_ALLGEMEIN_AN,
        "kv_ermaessigt_an": sv_modul.KV_ERMAESSIGT_AN,
        "pv_basis": sv_modul.PV_BASIS,
        "pv_zuschlag_kinderlos": sv_modul.PV_ZUSCHLAG_KINDERLOS,
        "pv_abschlag_pro_kind": sv_modul.PV_ABSCHLAG_PRO_KIND,
        "pv_sachsen_zuschlag": sv_modul.PV_SACHSEN_ZUSCHLAG,
        "rv_an": sv_modul.RV_AN,
        "alv_an": sv_modul.ALV_AN,
    }
    return render_template(
        "methodik.html",
        sv=sv_konstanten,
        steuerklassen=STEUERKLASSEN,
    )
