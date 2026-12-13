"""Arbre de taux Ho–Lee pour les obligations classiques, callable et puttable."""

from math import exp, log, sqrt

from .commun import construire_flux, repartir
from .parametres import (
    CALENDRIERS,
    COUPON,
    N_PAS,
    PAS_PAR_AN,
    STRIKES,
    TYPES,
    VOLATILITES_TAUX,
    h,
)


def construire_ho_lee(facteurs_zero, sigma):
    """Construit D[i][j] = exp(-r[i][j] * h), calibré sur les B(0,t)."""
    arbre = []
    prix_etats = [1.0]
    choc = sigma * sqrt(h)

    for i, cible in enumerate(facteurs_zero[1:]):
        ecarts = [(2 * j - i) * choc for j in range(i + 1)]
        total = sum(p * exp(-ecart * h) for p, ecart in zip(prix_etats, ecarts))
        centre = log(total / cible) / h
        facteurs = [exp(-(centre + ecart) * h) for ecart in ecarts]
        arbre.append(facteurs)
        prix_etats = repartir([p * d for p, d in zip(prix_etats, facteurs)])
    return arbre


def valoriser(
    arbre,
    type_option="classique",
    strike=100,
    calendrier=(),
    coupon=COUPON,
    prix_seul=False,
):
    """Renvoie le prix, les poids d’exercice et la courbe obligation + cash."""
    flux = construire_flux(coupon)

    dates_exercice = {an * PAS_PAR_AN for an in calendrier}
    decisions = {}
    valeurs = [flux[-1]] * (N_PAS + 1)

    if not prix_seul:
        valeurs_par_pas = [None] * (N_PAS + 1)
        valeurs_par_pas[-1] = valeurs

    for i in range(N_PAS - 1, -1, -1):
        continuations = [
            d * (valeurs[j] + valeurs[j + 1]) / 2 for j, d in enumerate(arbre[i])
        ]

        if i in dates_exercice:
            if type_option == "callable":
                exercice = [valeur > strike for valeur in continuations]
            else:
                exercice = [valeur < strike for valeur in continuations]

            if not prix_seul:
                decisions[i] = exercice
            continuations = [
                strike if exercer else valeur
                for exercer, valeur in zip(exercice, continuations)
            ]

        valeurs = [flux[i] + valeur for valeur in continuations]
        if not prix_seul:
            valeurs_par_pas[i] = valeurs
    prix = valeurs[0]
    if prix_seul:
        return prix

    actif = [1.0]
    cash = [0.0]
    poids_exercice = {}
    courbe_prix = [(0.0, prix)]

    for i in range(1, N_PAS + 1):
        cash = repartir([solde / d for solde, d in zip(cash, arbre[i - 1])])
        actif = repartir(actif)

        temps = i * h
        valeurs_du_pas = valeurs_par_pas[i]

        for j, poids in enumerate(actif):
            cash[j] += poids * flux[i]

        if i in decisions:
            annee = i // PAS_PAR_AN
            poids_exercice[annee] = 0.0
            for j, exercer in enumerate(decisions[i]):
                if exercer:
                    poids_exercice[annee] += actif[j]
                    cash[j] += actif[j] * strike
                    actif[j] = 0.0

        apres = sum(p * (v - flux[i]) for p, v in zip(actif, valeurs_du_pas))
        cash_total = sum(cash)
        courbe_prix.append((temps, apres + cash_total))

    return prix, poids_exercice, courbe_prix


def calculer_scenarios_ho_lee(facteurs_zero):
    """Calibre un arbre par volatilité et calcule les 36 scénarios."""
    references, resultats = {}, {}
    for vol in VOLATILITES_TAUX:
        arbre = construire_ho_lee(facteurs_zero, vol / 10_000)
        references[vol] = valoriser(arbre)[-1]
        for type_option in TYPES:
            for calendrier in CALENDRIERS:
                for strike in STRIKES:
                    cle = type_option, calendrier, vol, strike
                    resultats[cle] = valoriser(arbre, type_option, strike, calendrier)
    return references, resultats
