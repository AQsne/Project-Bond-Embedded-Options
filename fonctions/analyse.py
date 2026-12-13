"""Tableaux de sensibilité et poids d’exercice pour les notebooks."""

import pandas as pd

from .parametres import (
    CALENDRIERS,
    RATIOS_CONVERSION,
    STRIKES,
    TYPES,
    VOLATILITES_ACTION,
    VOLATILITES_TAUX,
)


def _calendrier(dates):
    return " et ".join(map(str, dates)) + " ans"


def _poids_par_date(poids, dates):
    """Conserve les poids non conditionnels fournis par le pricer."""
    return {
        "À 3 ans": poids.get(3, 0.0) if 3 in dates else None,
        "À 4 ans": poids.get(4, 0.0) if 4 in dates else None,
        "Sans exercice": max(0.0, 1.0 - sum(poids.values())),
    }


def probabilites_exercice_ho_lee(resultats):
    """Une ligne par type, calendrier, volatilité du taux court et strike."""
    return pd.DataFrame(
        [
            {
                "Option": type_option.capitalize(),
                "Calendrier": _calendrier(dates),
                "Volatilité (pb)": vol,
                "Strike (€)": strike,
                **_poids_par_date(resultats[type_option, dates, vol, strike][1], dates),
            }
            for type_option in TYPES
            for dates in CALENDRIERS
            for vol in VOLATILITES_TAUX
            for strike in STRIKES
        ]
    )


def probabilites_conversion_crr(resultats):
    """Une ligne par calendrier, volatilité de l’action et ratio de conversion."""
    return pd.DataFrame(
        [
            {
                "Calendrier": _calendrier(dates),
                "Volatilité": vol,
                "Actions reçues (q)": q,
                **_poids_par_date(resultats[vol, q, dates][1], dates),
            }
            for dates in CALENDRIERS
            for vol in VOLATILITES_ACTION
            for q in RATIOS_CONVERSION
        ]
    ).rename(columns={"Sans exercice": "Sans conversion"})


def sensibilite_convertible(resultats, prix_reference):
    """Compare un seul paramètre à la fois, au prix initial."""
    vol_ref, q_ref, dates_ref = 0.20, 1.0, (3, 4)
    prix_central = resultats[vol_ref, q_ref, dates_ref][0]
    scenarios = (
        [
            ("Volatilité de l’action", f"{vol:.0%}", (vol, q_ref, dates_ref))
            for vol in VOLATILITES_ACTION
        ]
        + [
            ("Ratio de conversion", f"q = {q:g}", (vol_ref, q, dates_ref))
            for q in RATIOS_CONVERSION
        ]
        + [
            ("Calendrier", _calendrier(dates), (vol_ref, q_ref, dates))
            for dates in CALENDRIERS
        ]
    )
    lignes = []
    for parametre, valeur, cle in scenarios:
        prix = resultats[cle][0]
        lignes.append(
            {
                "Paramètre": parametre,
                "Valeur testée": valeur,
                "Prix initial (€)": prix,
                "Prime vs classique (€)": prix - prix_reference,
                "Écart au cas central (€)": prix - prix_central,
            }
        )
    return pd.DataFrame(lignes)
