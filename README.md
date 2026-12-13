# Valorisation des options intégrées aux obligations

**Combien paierait-on pour une obligation si elle pouvait être remboursée avant terme ou échangée contre des actions ?** Ce projet Python mesure l’effet de trois clauses sur le prix payé par l’investisseur.

| Obligation | Ce que permet la clause | Prix illustratif | Écart face à la classique |
| --- | --- | ---: | ---: |
| Classique | L’investisseur reçoit les coupons et le nominal selon l’échéancier prévu. | 104,21 € | — |
| Callable | L’émetteur peut rembourser l’obligation par anticipation. | 101,99 € | −2,22 € |
| Puttable | L’investisseur peut demander le remboursement anticipé. | 104,90 € | +0,69 € |
| Convertible | L’investisseur peut échanger l’obligation contre des actions de l’émetteur. | 125,12 € | +20,91 € |

Ces prix sont calculés à l’émission, pour 100 € de nominal. Le tableau utilise deux dates possibles, à 3 et 4 ans. Le remboursement anticipé est fixé à 100 €, avec une volatilité du taux court de **1 point de pourcentage (100 points de base)**. La conversion donne une action par obligation, avec une volatilité de l’action de 20 %.

## Base de comparaison

Chaque obligation a un **nominal de 100 €**, un **coupon annuel de 4 €** (4 % du nominal) et une **échéance de 5 ans**. Sans exercice, l’investisseur reçoit 4 € aux anniversaires 1 à 4, puis 104 € au cinquième anniversaire. On utilise les mêmes caractéristiques pour isoler l’effet de chaque clause sur le prix.

- **3 ans seulement.** Une seule occasion d’exercer ou de convertir, à la fin de la troisième année.
- **3 et 4 ans.** Deux occasions, à la fin de la troisième année puis à la fin de la quatrième si l’obligation existe encore. À chaque date d’exercice, le coupon du jour est versé avant la décision. Dès que le titre est remboursé ou converti, les coupons futurs cessent.

La [courbe de taux zéro-coupon de la Bundesbank du 30 novembre 2026](donnees/courbe_bundesbank_2026-11-30.csv) sert à ramener les flux futurs à leur valeur à l’émission. Pour évaluer les clauses, un arbre binomial représente une hausse et une baisse possibles à chaque pas. **Ho–Lee** modélise le taux à court terme pour les clauses de remboursement. **Cox–Ross–Rubinstein (CRR)** modélise le cours de l’action pour la conversion, avec des taux déduits de la courbe initiale. Les calculs supposent que l’émetteur honore ses paiements et que l’action ne verse pas de dividende.

### Comment lire les résultats

- **Prime ou décote.** C’est l’écart de prix avec la classique à 4 %. Une prime correspond à un prix plus élevé, une décote à un prix plus bas.
- **Probabilité d’exercice.** C’est la part pondérée des trajectoires où l’option est exercée, parmi toutes les trajectoires de départ. Les poids, dits *risque-neutres*, sont ceux du modèle de valorisation.
- **Coupon équivalent.** C’est le taux de coupon annuel qu’il faudrait appliquer à la classique pour atteindre le prix de l’obligation avec option. L’obligation avec option garde son coupon de 4 %.

## 1. Callable et puttable

### Sensibilité aux paramètres

- **Prix de remboursement (strike).** C’est le montant versé en cas de remboursement anticipé, hors coupon du jour. Il vaut 95, 100 ou 105 €. Avec deux dates et une volatilité de 100 pb, passer de 95 à 105 € fait monter la callable de **97,85 € à 103,91 €** et la puttable de **104,24 € à 108,31 €**. Rembourser coûte plus cher à l’émetteur et rapporte davantage au porteur qui demande le remboursement.
- **Volatilité du taux court.** Elle mesure l’ampleur des mouvements du taux à court terme. On teste 50, 100 et 150 points de base (pb) annualisés. Avec un remboursement à 100 € et deux dates, passer de 50 à 150 pb creuse la décote de la callable de **1,70 € à 2,82 €** et augmente la prime de la puttable de **0,16 € à 1,30 €**.
- **Calendrier.** Pour un remboursement à 100 € et une volatilité de 100 pb, ajouter une date à 4 ans à celle de 3 ans fait **baisser la callable de 0,04 €** et **monter la puttable de 0,06 €**. La date supplémentaire profite à celui qui décide du remboursement.

### Probabilités d’exercice

Prix de remboursement de 100 €, avec **deux dates autorisées, à 3 et 4 ans**.

| Volatilité du taux court | Callable à 3 ans | Callable à 4 ans | Puttable à 3 ans | Puttable à 4 ans |
| ---: | ---: | ---: | ---: | ---: |
| 50 pb | 82,0 % | 4,2 % | 13,9 % | 9,8 % |
| 100 pb | 59,9 % | 10,2 % | 28,0 % | 12,0 % |
| 150 pb | 53,3 % | 11,1 % | 33,9 % | 12,2 % |

À 100 pb, lorsque l’exercice est autorisé **à 3 ans seulement**, le modèle donne **66,1 %** pour la callable et **33,9 %** pour la puttable à cette date. Avec deux dates, la part d’exercice à 4 ans compte uniquement les trajectoires qui se poursuivent après 3 ans. Pour chaque titre, la part restante correspond aux trajectoires qui vont jusqu’à l’échéance.

### Coupons équivalents de la classique

Pour un remboursement à 100 € et une volatilité de 100 pb, voici le taux que la classique devrait verser pour égaler chaque prix.

| Calendrier autorisé | Pour égaler la callable à 4 % | Pour égaler la puttable à 4 % |
| --- | ---: | ---: |
| Une date — 3 ans seulement | 3,52 % | 4,14 % |
| Deux dates — 3 et 4 ans | 3,51 % | 4,15 % |

Avec deux dates, un coupon de **3,51 %** sur la classique suffit pour égaler la callable. Il faut monter à **4,15 %** pour égaler la puttable, dont le droit de remboursement bénéficie à l’investisseur.

## 2. Convertible

### Sensibilité aux paramètres

- **Ratio de conversion.** C’est le nombre d’actions reçues pour une obligation. Le modèle teste 0,8, 1 et 1,2 action, avec un cours initial de 100 €. À 20 % de volatilité et avec deux dates, passer de 0,8 à 1,2 action fait monter le prix de **113,44 € à 140,33 €**.
- **Volatilité de l’action.** Elle mesure l’ampleur des variations de son cours. On teste 15 %, 20 % et 30 % par an. Avec une action par obligation et deux dates, passer de 15 % à 30 % fait monter le prix de **121,60 € à 132,23 €**. Le porteur peut convertir si l’action monte suffisamment ou conserver l’obligation si elle baisse.
- **Calendrier.** Avec une action par obligation et 20 % de volatilité, la convertible vaut **121,33 €** si la conversion est autorisée **à 3 ans seulement** et **125,12 €** si elle est autorisée **à 3 et 4 ans**. La seconde date ajoute **3,79 €** de valeur.

### Probabilités de conversion

Avec **deux dates autorisées, à 3 et 4 ans**, le modèle choisit systématiquement d’attendre à 3 ans dans les cas testés. Attendre permet de toucher le coupon suivant et de garder le droit de convertir. Le tableau donne donc la **probabilité de conversion à 4 ans**, parmi toutes les trajectoires de départ.

| Volatilité de l’action | 0,8 action | 1 action | 1,2 action |
| ---: | ---: | ---: | ---: |
| 15 % | 29,4 % | 57,1 % | 81,6 % |
| 20 % | 29,2 % | 51,2 % | 72,8 % |
| 30 % | 32,3 % | 43,2 % | 60,3 % |

Avec une action par obligation et 20 % de volatilité, **50,2 %** des trajectoires mènent à une conversion lorsque celle-ci est autorisée **à 3 ans seulement**. Dans chaque calendrier, les obligations jamais converties sont remboursées à 5 ans.

### Coupons équivalents de la classique

À 20 % de volatilité de l’action, voici le taux que la classique devrait verser pour égaler le prix de la convertible à 4 %.

| Calendrier autorisé | 0,8 action | 1 action | 1,2 action |
| --- | ---: | ---: | ---: |
| Une date — 3 ans seulement | 5,42 % | 7,74 % | 10,99 % |
| Deux dates — 3 et 4 ans | 6,02 % | 8,57 % | 11,90 % |

Avec une action par obligation et deux dates, il faudrait **8,57 %** sur la classique, soit **4,57 points de pourcentage** de plus que son taux de référence, pour égaler la convertible.

## Reproduire les résultats

Les notebooks [Callable et puttable](notebooks/01_callable_puttable.ipynb) et [Convertible](notebooks/02_convertible.ipynb) utilisent les fonctions Python du dossier [fonctions](fonctions/) et la courbe fournie dans le dépôt. Ils contiennent les scénarios complets et les graphiques de portefeuille, qui incluent les coupons et remboursements réinvestis ainsi que les actions reçues lors d’une conversion.

Depuis la racine du dépôt, avec Python installé, lancer les commandes suivantes puis ouvrir le notebook voulu dans Jupyter.

```bash
python -m pip install -r requirements.txt
python -m notebook
```
