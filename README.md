# Valorisation des options intégrées aux obligations

Ce projet Python étudie l’effet de trois clauses sur le prix d’une obligation pour son investisseur. Une **callable** peut être remboursée à l’initiative de l’émetteur, une **puttable** à la demande de l’investisseur et une **convertible** peut être échangée contre des actions de l’émetteur.

## Cadre de comparaison

L’obligation de référence est une **obligation classique à taux fixe, sans option**, de **100 € de nominal**, qui verse un **coupon annuel de 4 €** (4 %) et arrive à échéance au bout de **5 ans**. S’il n’y a pas d’exercice, chaque titre verse 4 € par an pendant quatre ans, puis 104 € à la fin de la cinquième année. La comparaison garde ces caractéristiques communes et mesure l’effet de la clause sur le prix à l’émission.

Deux calendriers sont testés pour chaque clause.

- **3 ans seulement.** Une seule occasion d’exercer ou de convertir, à la fin de la troisième année.
- **3 et 4 ans.** Deux occasions, à la fin de la troisième année puis à la fin de la quatrième si l’obligation existe encore.

À chaque date d’exercice, le coupon du jour est versé avant la décision. Les coupons futurs cessent dès que l’obligation est remboursée ou convertie. Les calculs supposent que l’émetteur honore ses paiements.

## Méthodes de valorisation

La même [courbe de taux zéro-coupon de la Bundesbank du 30 novembre 2026](donnees/courbe_bundesbank_2026-11-30.csv) sert de point de départ aux deux méthodes. Elle permet de calculer la valeur aujourd’hui d’un montant payable à une date future. La classique est évaluée en additionnant les valeurs actualisées de ses coupons et du nominal. Pour les trois clauses, le calcul sur l’arbre part de l’échéance et remonte jusqu’à l’émission en **240 pas**.

### Callable et puttable · Arbre de taux Ho–Lee

Ho–Lee représente les évolutions possibles du **taux court**, qui sert à actualiser les flux d’un pas au suivant. L’arbre est calibré pour reproduire les prix zéro-coupon de la courbe initiale. À une date d’exercice, on compare la valeur du titre s’il continue, hors coupon du jour, au montant de remboursement anticipé, appelé **strike**.

- Pour la **callable**, l’émetteur rembourse si le strike est inférieur à la valeur de continuation. Du point de vue de l’investisseur, on retient donc le minimum des deux.
- Pour la **puttable**, l’investisseur demande le remboursement si le strike est supérieur à la valeur de continuation. On retient donc le maximum des deux.

On teste des strikes de **95, 100 et 105 €** et des volatilités annualisées du taux court de **50, 100 et 150 points de base (pb)**. La volatilité mesure l’ampleur des mouvements du taux et 100 pb valent 1 point de pourcentage.

### Convertible · Arbre d’action Cox–Ross–Rubinstein

Le modèle de Cox–Ross–Rubinstein (CRR) représente les hausses et baisses possibles d’une **action qui vaut 100 € à l’émission** et qui ne verse pas de dividende. Les taux utilisés pour chaque pas sont déduits de la courbe initiale. Ils varient selon la date et sont communs aux branches d’une même date.

À une date de conversion, l’investisseur compare la valeur du titre s’il le conserve, hors coupon du jour, à la valeur des actions qu’il recevrait. Cette dernière vaut **q × S**, où **q** est le nombre d’actions reçues par obligation et **S** est le cours de l’action à cette date. On retient la valeur la plus élevée. On teste **0,8, 1 et 1,2 action par obligation** et des volatilités annualisées de **15 %, 20 % et 30 %**.

## Résultats

La classique vaut **104,21 €** à l’émission pour 100 € de nominal. La **prime** ou la **décote** est l’écart de prix avec cette référence. Les probabilités sont des poids **risque-neutres** utilisés pour la valorisation et rapportés à l’ensemble des trajectoires initiales. Le **coupon équivalent** est le taux annuel que la classique devrait verser pour égaler le prix du titre avec option, qui conserve son coupon de 4 %.

### 1. Callable et puttable

#### Prix à l’émission

Avec un **strike de 100 €**, une **volatilité du taux court de 100 pb** et deux dates autorisées, la **callable vaut 101,99 €** (décote de **2,22 €**) et la **puttable vaut 104,90 €** (prime de **0,69 €**). Avec exercice autorisé seulement à 3 ans, elles valent respectivement **102,03 €** et **104,84 €**.

#### Sensibilité aux paramètres

Comme dans le notebook, on fait varier un paramètre à la fois autour du cas à 100 €, 100 pb et deux dates.

- **Strike.** Passer de 95 à 105 € fait monter la callable de **97,85 € à 103,91 €** et la puttable de **104,24 € à 108,31 €**. Le remboursement anticipé coûte plus cher à l’émetteur et rapporte davantage à l’investisseur qui le demande.
- **Volatilité du taux court.** Passer de 50 à 150 pb creuse la décote de la callable de **1,70 € à 2,82 €** et augmente la prime de la puttable de **0,16 € à 1,30 €**. Des mouvements de taux plus marqués rendent le droit de remboursement plus précieux pour celui qui le détient.
- **Calendrier d’exercice.** Ajouter une date à 4 ans à celle de 3 ans **réduit le prix de la callable de 0,04 €** et **augmente celui de la puttable de 0,06 €**. La date supplémentaire profite à celui qui décide du remboursement.

#### Probabilités d’exercice

Au strike de 100 € et à 100 pb de volatilité.

| Calendrier autorisé | Callable à 3 ans | Callable à 4 ans | Puttable à 3 ans | Puttable à 4 ans |
| --- | ---: | ---: | ---: | ---: |
| 3 ans seulement | 66,15 % | — | 33,85 % | — |
| 3 et 4 ans | 59,87 % | 10,18 % | 27,99 % | 12,01 % |

Avec deux dates, le remboursement anticipé se produit surtout à 3 ans, particulièrement pour la callable. Le poids à 4 ans porte sur les titres encore en circulation à cette date, tout en étant exprimé en pourcentage des trajectoires de départ.

#### Coupons équivalents de la classique

Pour égaler la **callable** à 4 %, la classique devrait verser **3,52 %** avec exercice autorisé seulement à 3 ans, ou **3,51 %** avec deux dates. Pour égaler la **puttable** à 4 %, elle devrait verser respectivement **4,14 %** ou **4,15 %**. Avec deux dates, cela représente **49 pb de moins** que 4 % pour la callable et **15 pb de plus** pour la puttable.

### 2. Convertible

#### Prix à l’émission

Avec **une action par obligation** et **20 % de volatilité de l’action**, la convertible vaut **125,12 €** si la conversion est autorisée à 3 et 4 ans, soit une **prime de 20,91 €**. Elle vaut **121,33 €** si la conversion est autorisée seulement à 3 ans.

#### Sensibilité aux paramètres

Le cas de référence est celui d’une action par obligation, d’une volatilité de 20 % et de deux dates. Un seul paramètre varie à la fois.

- **Ratio de conversion.** Passer de 0,8 à 1,2 action par obligation fait monter le prix de **113,44 € à 140,33 €**. Recevoir plus d’actions donne plus de valeur au droit de conversion.
- **Volatilité de l’action.** Passer de 15 % à 30 % fait monter le prix de **121,60 € à 132,23 €**. L’investisseur peut profiter des fortes hausses de l’action en convertissant et conserver l’obligation si l’action baisse.
- **Calendrier de conversion.** Ajouter une date à 4 ans fait passer le prix de **121,33 € à 125,12 €**. La possibilité d’attendre ajoute **3,79 €**.

#### Probabilités de conversion

Avec une action par obligation et 20 % de volatilité.

| Calendrier autorisé | Conversion à 3 ans | Conversion à 4 ans |
| --- | ---: | ---: |
| 3 ans seulement | 50,19 % | — |
| 3 et 4 ans | 0 % | 51,18 % |

Avec deux dates, le modèle choisit d’attendre à 3 ans. Le porteur peut ainsi toucher le coupon suivant tout en gardant son droit de convertir. L’action ne verse aucun dividende pendant cette attente.

#### Coupon équivalent de la classique

Pour égaler la **convertible** à 4 %, la classique devrait verser **7,74 %** avec conversion autorisée seulement à 3 ans, ou **8,57 %** avec deux dates. Dans ce dernier cas, le droit de conversion représente l’équivalent de **4,57 points de pourcentage de coupon annuel** sur la classique.

## Reproduire les résultats

Les notebooks [Callable et puttable](notebooks/01_callable_puttable.ipynb) et [Convertible](notebooks/02_convertible.ipynb) utilisent les fonctions Python du dossier [fonctions](fonctions/) et la courbe fournie dans le dépôt. Leurs graphiques suivent la valeur moyenne du portefeuille, qui comprend le titre encore détenu, les coupons et remboursements réinvestis au taux sans risque et, après conversion, les actions reçues.

Depuis la racine du dépôt, avec Python installé, lancer les commandes suivantes puis ouvrir le notebook voulu dans Jupyter.

```bash
python -m pip install -r requirements.txt
python -m notebook
```
