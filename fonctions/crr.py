"""Arbre d’action CRR avec taux forwards déterministes, sans dividendes."""

from math import exp, sqrt

from .commun import construire_flux, repartir as repartir_crr
from .parametres import (
    CALENDRIERS,
    N_PAS,
    PAS_PAR_AN,
    RATIOS_CONVERSION,
    S0_CONVERTIBLE,
    VOLATILITES_ACTION,
    h,
)


def construire_crr(facteurs_zero, sigma):
    """Renvoie les cours, les facteurs par pas et les poids de hausse."""
    u = exp(sigma * sqrt(h))
    d = 1 / u
    actualisations = [
        b_suivant / b for b, b_suivant in zip(facteurs_zero, facteurs_zero[1:])
    ]
    probabilites = [(1 / D - d) / (u - d) for D in actualisations]

    if not all(0 <= p <= 1 for p in probabilites):
        raise ValueError(
            "Une probabilité CRR est hors de [0, 1]. Vérifie la grille et la volatilité."
        )

    cours = [
        [S0_CONVERTIBLE * u**j * d ** (i - j) for j in range(i + 1)]
        for i in range(N_PAS + 1)
    ]
    return cours, actualisations, probabilites


def valoriser_convertible(arbre_crr, q, calendrier):
    """Renvoie le prix, les poids de conversion et les composantes du portefeuille."""
    cours, actualisations, probabilites = arbre_crr

    flux = construire_flux()

    dates_conversion = {an * PAS_PAR_AN for an in calendrier}
    decisions = {}
    valeurs_par_pas = [None] * (N_PAS + 1)
    valeurs = [flux[-1]] * (N_PAS + 1)
    valeurs_par_pas[-1] = valeurs

    # Remontée : le coupon du jour est versé avant la conversion.
    for i in range(N_PAS - 1, -1, -1):
        D, p = actualisations[i], probabilites[i]
        continuation = [
            D * ((1 - p) * valeurs[j] + p * valeurs[j + 1]) for j in range(i + 1)
        ]

        if i in dates_conversion:
            conversion = [q * s for s in cours[i]]
            decisions[i] = [c > v for c, v in zip(conversion, continuation)]
            continuation = [max(v, c) for v, c in zip(continuation, conversion)]

        valeurs = [flux[i] + v for v in continuation]
        valeurs_par_pas[i] = valeurs

    prix = valeurs[0]

    # Passage vers l’avant : poids actifs, cash et nombre d’actions pondérés.
    actif = [1.0]
    cash = [0.0]
    actions = [0.0]
    poids_conversion = {}
    courbe = [(0.0, prix, 0.0, 0.0)]  # Temps, obligation, cash, valeur des actions

    for i in range(1, N_PAS + 1):
        D, p = actualisations[i - 1], probabilites[i - 1]
        actif = repartir_crr(actif, p)
        cash = repartir_crr([solde / D for solde in cash], p)
        actions = repartir_crr(actions, p)

        if flux[i]:
            for j, poids in enumerate(actif):
                cash[j] += poids * flux[i]

        if i in decisions:
            annee = i // PAS_PAR_AN
            poids_conversion[annee] = 0.0
            for j, convertir in enumerate(decisions[i]):
                if convertir:
                    poids_conversion[annee] += actif[j]
                    actions[j] += q * actif[j]
                    actif[j] = 0.0

        valeur_oblig = sum(
            poids * (v - flux[i]) for poids, v in zip(actif, valeurs_par_pas[i])
        )
        valeur_actions = sum(quantite * s for quantite, s in zip(actions, cours[i]))
        courbe.append((i * h, valeur_oblig, sum(cash), valeur_actions))

    return prix, poids_conversion, courbe


def calculer_scenarios_crr(facteurs_zero):
    """Construit un arbre par volatilité d’action et calcule les 18 scénarios."""
    resultats = {}
    for vol in VOLATILITES_ACTION:
        arbre = construire_crr(facteurs_zero, vol)
        for calendrier in CALENDRIERS:
            for q in RATIOS_CONVERSION:
                resultats[vol, q, calendrier] = valoriser_convertible(
                    arbre, q, calendrier
                )
    return resultats
