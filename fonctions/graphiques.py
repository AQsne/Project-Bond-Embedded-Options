"""Graphiques Matplotlib. L’affichage est déclenché dans les notebooks."""

import matplotlib.pyplot as plt

from .commun import annuite_coupons, coupon_equivalent_classique
from .crr import calculer_scenarios_crr
from .parametres import (
    CALENDRIERS,
    NOMINAL,
    RATIOS_CONVERSION,
    STRIKES,
    TYPES,
    VOLATILITES_ACTION,
    VOLATILITES_TAUX,
)


def afficher_analyse(references, resultats, facteurs_zero):
    annuite = annuite_coupons(facteurs_zero)
    fig, axes = plt.subplots(3, 2, figsize=(10, 9), layout="constrained")
    fig.suptitle("Poids d’exercice et coupon équivalent de la classique")

    for col, type_option in enumerate(TYPES):
        # Rangée 1 : poids d’exercice au strike 100, avec deux dates.
        panneau = axes[0, col]
        poids = [
            resultats[type_option, (3, 4), vol, 100][1] for vol in VOLATILITES_TAUX
        ]
        an3 = [100 * p.get(3, 0) for p in poids]
        an4 = [100 * p.get(4, 0) for p in poids]
        total = [a + b for a, b in zip(an3, an4)]
        sans_exercice = [max(0.0, 100 - p) for p in total]

        panneau.bar(VOLATILITES_TAUX, an3, width=30, label="Exercice à 3 ans")
        panneau.bar(
            VOLATILITES_TAUX, an4, width=30, bottom=an3, label="Exercice à 4 ans"
        )
        panneau.bar(
            VOLATILITES_TAUX,
            sans_exercice,
            width=30,
            bottom=total,
            color="0.8",
            label="Aucun exercice",
        )
        panneau.set(
            title=f"{type_option.capitalize()} · strike 100",
            xlabel="Volatilité (pb)",
            ylabel="Poids risque-neutre (%)",
            xticks=VOLATILITES_TAUX,
            ylim=(0, 100),
        )
        if col == 0:
            panneau.legend()

        # Rangées 2 et 3 : un tableau de coupons par calendrier.
        for ligne, calendrier in enumerate(((3,), (3, 4)), start=1):
            cellules = []

            for vol in VOLATILITES_TAUX:
                cible = references[vol][0][1]
                valeurs = []
                for k in STRIKES:
                    prix_optionnelle = resultats[type_option, calendrier, vol, k][0]
                    coupon = coupon_equivalent_classique(
                        prix_optionnelle, cible, annuite
                    )
                    valeurs.append(f"{100 * coupon / NOMINAL:.2f} %")
                cellules.append(valeurs)

            panneau = axes[ligne, col]
            dates = " et ".join(map(str, calendrier))
            panneau.set_title(
                f"{type_option.capitalize()} · coupon de la classique · {dates} ans"
            )
            panneau.axis("off")
            tableau = panneau.table(
                cellText=cellules,
                rowLabels=[f"{vol} pb" for vol in VOLATILITES_TAUX],
                colLabels=[f"Strike {k}" for k in STRIKES],
                cellLoc="center",
                loc="center",
            )
            tableau.scale(0.85, 1.45)


def afficher_graphiques(references, resultats):
    vol_ref = 100
    strike_ref = 100
    calendrier_ref = (3, 4)
    lignes = [
        (
            "Effet de la volatilité",
            [
                (f"Volatilité {vol} pb", vol, strike_ref, calendrier_ref)
                for vol in VOLATILITES_TAUX
            ],
        ),
        (
            "Effet du strike",
            [(f"Strike {k}", vol_ref, k, calendrier_ref) for k in STRIKES],
        ),
        (
            "Effet du calendrier d’exercice",
            [
                (" et ".join(map(str, dates)) + " ans", vol_ref, strike_ref, dates)
                for dates in CALENDRIERS
            ],
        ),
    ]

    for titre, cas in lignes:
        fig, axes = plt.subplots(
            1,
            len(cas),
            sharey=True,
            figsize=(4.4 * len(cas), 4.3),
            layout="constrained",
        )
        fig.suptitle(titre)

        for ax, (titre_cas, sigma_pb, k, calendrier) in zip(axes, cas):
            courbe_classique = references[sigma_pb]
            courbe_callable = resultats["callable", calendrier, sigma_pb, k][-1]
            courbe_puttable = resultats["puttable", calendrier, sigma_pb, k][-1]
            courbes = [
                ("Classique", courbe_classique, "0.25", "--"),
                ("Callable", courbe_callable, "tab:red", "-"),
                ("Puttable", courbe_puttable, "tab:blue", "-"),
            ]
            for nom, courbe, couleur, style in courbes:
                temps, prix = zip(*courbe)
                ax.plot(temps, prix, style, color=couleur, label=nom)
            ax.set(title=titre_cas, xlabel="Temps (ans)")
            ax.grid(alpha=0.25)

        axes[0].set_ylabel("Valeur moyenne du portefeuille (€)")
        axes[0].legend(loc="lower left")


def afficher_convertibles(facteurs_zero, prix_classique, resultats=None):
    """Trace les poids, les coupons équivalents, puis les valeurs de portefeuille."""
    if resultats is None:
        resultats = calculer_scenarios_crr(facteurs_zero)
    annuite = annuite_coupons(facteurs_zero)
    coupons = {
        cle: coupon_equivalent_classique(scenario[0], prix_classique, annuite)
        for cle, scenario in resultats.items()
    }

    # Première figure : poids de conversion et coupons équivalents.
    fig = plt.figure(figsize=(11, 6), layout="constrained")
    grille = fig.add_gridspec(2, 6)
    fig.suptitle("Poids de conversion et coupon équivalent de la classique")

    # En haut : poids de conversion par q, pour le calendrier à deux dates.
    ratios = [f"{q:g}" for q in RATIOS_CONVERSION]

    for col, vol in enumerate(VOLATILITES_ACTION):
        ax = fig.add_subplot(grille[0, 2 * col : 2 * col + 2])
        poids = [resultats[vol, q, (3, 4)][1] for q in RATIOS_CONVERSION]
        an3 = [100 * p.get(3, 0) for p in poids]
        an4 = [100 * p.get(4, 0) for p in poids]
        total = [a + b for a, b in zip(an3, an4)]
        sans_conversion = [max(0.0, 100 - p) for p in total]

        ax.bar(ratios, an3, label="Conversion à 3 ans")
        ax.bar(ratios, an4, bottom=an3, label="Conversion à 4 ans")
        ax.bar(
            ratios,
            sans_conversion,
            bottom=total,
            color="0.8",
            label="Aucune conversion",
        )
        ax.set(
            title=f"Volatilité {vol:.0%} · deux dates", xlabel="Ratio q", ylim=(0, 100)
        )

        if col == 0:
            ax.set_ylabel("Poids risque-neutre (%)")
            ax.legend(fontsize=8, loc="upper left")

    # En bas : un tableau de coupons de la classique par calendrier.
    for col, dates in enumerate(CALENDRIERS):
        ax = fig.add_subplot(grille[1, 3 * col : 3 * col + 3])
        cellules = [
            [
                f"{100 * coupons[vol, q, dates] / NOMINAL:.2f} %"
                for q in RATIOS_CONVERSION
            ]
            for vol in VOLATILITES_ACTION
        ]

        annees = " et ".join(map(str, dates))
        ax.set_title(f"Coupon de la classique · conversion à {annees} ans")
        ax.axis("off")
        tableau = ax.table(
            cellText=cellules,
            rowLabels=[f"{vol:.0%}" for vol in VOLATILITES_ACTION],
            colLabels=[f"q = {q:g}" for q in RATIOS_CONVERSION],
            loc="center",
            cellLoc="center",
        )
        tableau.scale(0.85, 1.45)

    # Figures suivantes : comparaison de la convertible avec la classique.
    classique = [prix_classique / B for B in facteurs_zero]

    groupes = [
        (
            "Effet de la volatilité de l’action",
            [(f"Volatilité {vol:.0%}", vol, 1, (3, 4)) for vol in VOLATILITES_ACTION],
        ),
        (
            "Effet du ratio de conversion",
            [(f"q = {q:g}", 0.20, q, (3, 4)) for q in RATIOS_CONVERSION],
        ),
        (
            "Effet du calendrier de conversion",
            [
                (" et ".join(map(str, dates)) + " ans", 0.20, 1, dates)
                for dates in CALENDRIERS
            ],
        ),
    ]

    for titre, cas in groupes:
        fig, axes = plt.subplots(
            1,
            len(cas),
            sharey=True,
            figsize=(4.4 * len(cas), 4.3),
            layout="constrained",
        )
        fig.suptitle(titre)

        for ax, (titre_cas, vol, q, dates) in zip(axes, cas):
            _, _, courbe = resultats[vol, q, dates]
            temps, obligation, cash, actions = zip(*courbe)
            total = [o + c + a for o, c, a in zip(obligation, cash, actions)]

            ax.plot(temps, classique, "--", color="0.25", label="Classique")
            ax.plot(temps, total, color="tab:blue", label="Convertible")
            ax.set(title=titre_cas, xlabel="Temps (ans)")
            ax.grid(alpha=0.25)

        axes[0].set_ylabel("Valeur moyenne du portefeuille (€)")
        axes[0].legend()

    return resultats
