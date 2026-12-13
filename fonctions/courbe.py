"""Données zéro-coupon et interpolation en capitalisation continue."""

from datetime import date
from math import exp, isfinite, log1p
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

from .parametres import DATE, MATURITE, N_PAS, PAS_PAR_AN


def lire_taux_bundesbank(jour=DATE):
    """Lit les cinq taux annuels publiés par la Bundesbank, en décimal."""
    jour = date.fromisoformat(jour).isoformat()
    codes = [f"R{an:02d}XX" for an in range(1, MATURITE + 1)]
    cle = f"D.I.ZST.ZI.EUR.S1311.B.A604.{'+'.join(codes)}.R.A.A._Z._Z.A"
    query = urlencode({"startPeriod": jour, "endPeriod": jour, "format": "sdmx_csv"})
    url = f"https://api.statistiken.bundesbank.de/rest/data/BBSIS/{cle}?{query}"
    with urlopen(url, timeout=20) as reponse:
        donnees = pd.read_csv(reponse, sep=";", encoding="utf-8-sig")

    lignes = donnees[donnees["TIME_PERIOD"] == jour]
    taux = lignes.set_index("BBK_SEIS_MATURITY")["OBS_VALUE"].reindex(codes)
    if taux.isna().any():
        raise ValueError(f"Courbe Bundesbank incomplète le {jour}.")
    return (taux / 100).tolist()


def lire_taux_reference():
    """Charge l’instantané publié avec le projet, sans accès réseau."""
    chemin = (
        Path(__file__).resolve().parents[1]
        / "donnees"
        / f"courbe_bundesbank_{DATE}.csv"
    )
    donnees = pd.read_csv(chemin).set_index("maturite_ans")
    taux = donnees["taux_annuel_pct"].reindex(range(1, MATURITE + 1))
    if taux.isna().any():
        raise ValueError("Instantané de référence incomplet.")
    return (taux / 100).tolist()


def construire_courbe(taux_annuels):
    """Prolonge le taux à un an, interpole, puis calcule les B(0,t)."""
    if len(taux_annuels) != MATURITE or any(
        not isfinite(taux) or taux <= -1 for taux in taux_annuels
    ):
        raise ValueError(
            "La courbe doit contenir cinq taux annuels valides en décimal."
        )

    taux_continus = [log1p(taux) for taux in taux_annuels]
    facteurs_zero = []
    for i in range(N_PAS + 1):
        t = i / PAS_PAR_AN
        if t <= 1:
            taux = taux_continus[0]
        else:
            annee = min(int(t), MATURITE - 1)
            bas, haut = taux_continus[annee - 1], taux_continus[annee]
            taux = bas + (t - annee) * (haut - bas)
        facteurs_zero.append(exp(-t * taux))
    return facteurs_zero
