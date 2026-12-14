"""Tableau de sensibilité du prix de la convertible."""

import pandas as pd

from .parametres import CALENDRIERS, RATIOS_CONVERSION, VOLATILITES_ACTION


def _calendrier(dates):
    return " et ".join(map(str, dates)) + " ans"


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
