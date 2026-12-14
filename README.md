# Valorisation des options intégrées aux obligations

Ce projet Python étudie l’effet de trois clauses sur le prix d’une obligation pour son investisseur. Une **callable** peut être remboursée à l’initiative de l’émetteur, une **puttable** à la demande de l’investisseur et une **convertible** peut être échangée contre des actions de l’émetteur.

## Cadre de comparaison

L’obligation de référence est une **obligation classique à taux fixe, sans option**, de **100 € de nominal**, qui verse un **coupon annuel de 4 €** (4 %) et arrive à échéance au bout de **5 ans**. S’il n’y a pas d’exercice, chaque titre verse 4 € par an pendant quatre ans, puis 104 € à la fin de la cinquième année. La comparaison garde ces caractéristiques communes et mesure l’effet de la clause sur le prix à l’émission.

Deux calendriers sont testés pour chaque clause.

- **3 ans seulement.** Une seule occasion d’exercer ou de convertir, à la fin de la troisième année.
- **3 et 4 ans.** Deux occasions, à la fin de la troisième année puis à la fin de la quatrième si l’obligation existe encore.

À chaque date d’exercice, le coupon du jour est versé avant la décision. Les coupons futurs cessent dès que l’obligation est remboursée ou convertie. Les calculs supposent que l’émetteur honore ses paiements.

## Méthodes de valorisation

Les deux méthodes partent de la même [courbe de référence datée du 30 novembre 2026](donnees/courbe_bundesbank_2026-11-30.csv), fournie dans le dépôt. Elle permet de calculer la valeur aujourd’hui d’un montant payable à une date future. La classique est évaluée en additionnant les valeurs actualisées de ses coupons et du nominal. Pour les trois clauses, le calcul sur l’arbre part de l’échéance et remonte jusqu’à l’émission en **240 pas**.

### Callable et puttable · Arbre de taux Ho–Lee

Ho–Lee représente les évolutions possibles du **taux court**, qui sert à actualiser les flux d’un pas au suivant. L’arbre est calibré pour reproduire les prix zéro-coupon de la courbe initiale. À une date d’exercice, on compare la valeur du titre s’il continue, hors coupon du jour, au montant de remboursement anticipé, appelé **strike**.

- Pour la **callable**, l’émetteur rembourse si le strike est inférieur à la valeur de continuation. Du point de vue de l’investisseur, on retient donc le minimum des deux.
- Pour la **puttable**, l’investisseur demande le remboursement si le strike est supérieur à la valeur de continuation. On retient donc le maximum des deux.

On teste des strikes de **95, 100 et 105 €** et des volatilités annualisées du taux court de **50, 100 et 150 points de base (pb)**. La volatilité mesure l’ampleur des mouvements du taux et 100 pb valent 1 point de pourcentage.

### Convertible · Arbre d’action Cox–Ross–Rubinstein

Le modèle de Cox–Ross–Rubinstein (CRR) représente les hausses et baisses possibles d’une **action qui vaut 100 € à l’émission** et qui ne verse pas de dividende. Les taux utilisés pour chaque pas sont déduits de la courbe initiale. Ils varient selon la date et sont communs aux branches d’une même date.

À une date de conversion, l’investisseur compare la valeur du titre s’il le conserve, hors coupon du jour, à la valeur des actions qu’il recevrait. Cette dernière vaut **q × S**, où **q** est le nombre d’actions reçues par obligation et **S** est le cours de l’action à cette date. On retient la valeur la plus élevée. On teste **0,8, 1 et 1,2 action par obligation** et des volatilités annualisées de **15 %, 20 % et 30 %**.

Les équations et les graphiques détaillés figurent dans les notebooks. [Callable et puttable](notebooks/01_callable_puttable.ipynb) · [Convertible](notebooks/02_convertible.ipynb)

## Résultats

La classique vaut **104,21 €** à l’émission pour 100 € de nominal. La **prime** ou la **décote** est l’écart de prix avec cette référence. Les probabilités sont des poids **risque-neutres** utilisés pour la valorisation et rapportés à l’ensemble des trajectoires initiales. Le **coupon équivalent** est le taux annuel que la classique devrait verser pour égaler le prix du titre avec option, qui conserve son coupon de 4 %.

### 1. Callable et puttable

#### Prix à l’émission

Strike de **100 €** et volatilité du taux court de **100 pb**. Les écarts entre parenthèses sont calculés par rapport à la classique, qui vaut **104,21 €**.

| Calendrier d’exercice | Prix de la callable | Prix de la puttable |
| --- | ---: | ---: |
| 3 ans seulement | 102,03 € (−2,18 €) | 104,84 € (+0,62 €) |
| 3 et 4 ans | 101,99 € (−2,22 €) | 104,90 € (+0,69 €) |

La **décote de la callable** vient du fait que l’émetteur peut rembourser à 100 € lorsque les taux baissent et que les coupons restants rendent l’obligation plus chère à conserver pour lui. L’investisseur perd alors ces coupons futurs. La **prime de la puttable** correspond à la valeur de la protection du porteur. Si les taux montent et que la valeur du titre passe sous 100 €, il peut demander à être remboursé à ce prix.

#### Sensibilité aux paramètres

Comme dans le notebook, on fait varier un paramètre à la fois autour du cas à 100 €, 100 pb et deux dates.

- **Strike.** Passer de 95 à 105 € fait monter la callable de **97,85 € à 103,91 €** et la puttable de **104,24 € à 108,31 €**. Le remboursement anticipé coûte plus cher à l’émetteur et rapporte davantage à l’investisseur qui le demande.
- **Volatilité du taux court.** Passer de 50 à 150 pb creuse la décote de la callable de **1,70 € à 2,82 €** et augmente la prime de la puttable de **0,16 € à 1,30 €**. Des mouvements de taux plus marqués rendent le droit de remboursement plus précieux pour celui qui le détient.
- **Calendrier d’exercice.** Ajouter une date à 4 ans à celle de 3 ans **réduit le prix de la callable de 0,04 €** et **augmente celui de la puttable de 0,06 €**. La date supplémentaire profite à celui qui décide du remboursement.

#### Probabilités d’exercice

Au strike de 100 € et à 100 pb de volatilité, l’exercice se concentre à 3 ans dans le calendrier à deux dates, surtout pour la callable. Les poids à 4 ans comptent uniquement les exercices sur les titres encore en circulation et sont rapportés à l’ensemble des trajectoires initiales.

| Calendrier autorisé | Callable à 3 ans | Callable à 4 ans | Puttable à 3 ans | Puttable à 4 ans |
| --- | ---: | ---: | ---: | ---: |
| 3 ans seulement | 66,15 % | Exercice non autorisé | 33,85 % | Exercice non autorisé |
| 3 et 4 ans | 59,87 % | 10,18 % | 27,99 % | 12,01 % |

**Exercice non autorisé à 4 ans.** Dans le calendrier à une seule date, le droit de remboursement anticipé expire après la date d’exercice à 3 ans. Une obligation encore en circulation poursuit alors son échéancier jusqu’au remboursement prévu à 5 ans.

#### Coupons équivalents de la classique

Pour égaler la **callable** à 4 %, la classique devrait verser **3,52 %** avec exercice autorisé seulement à 3 ans, ou **3,51 %** avec deux dates. Pour égaler la **puttable** à 4 %, elle devrait verser respectivement **4,14 %** ou **4,15 %**. Avec deux dates, cela représente **49 pb de moins** que 4 % pour la callable et **15 pb de plus** pour la puttable.

### 2. Convertible

#### Prix à l’émission

Avec **une action par obligation** et **20 % de volatilité de l’action**, la convertible vaut **125,12 €** si la conversion est autorisée à 3 et 4 ans, soit une **prime de 20,91 €**. Elle vaut **121,33 €** si la conversion est autorisée seulement à 3 ans.

#### Sensibilité aux paramètres

Le cas de référence est celui d’une action par obligation, d’une volatilité de 20 % et de deux dates. Un seul paramètre varie à la fois.

- **Ratio de conversion.** Passer de 0,8 à 1,2 action par obligation fait monter le prix de **113,44 € à 140,33 €**. Recevoir plus d’actions donne plus de valeur au droit de conversion.
- **Volatilité de l’action.** Passer de 15 % à 30 % fait monter le prix de **121,60 € à 132,23 €**. L’investisseur peut profiter des fortes hausses de l’action en convertissant et conserver l’obligation si l’action baisse.
- **Calendrier de conversion.** Avec une seule date, le porteur doit décider à 3 ans s’il échange son obligation contre des actions. Ajouter une date à 4 ans lui permet de différer cette décision d’un an, de toucher le coupon de la quatrième année et de décider en fonction du cours de l’action à cette date. Cette flexibilité vaut **3,79 € à l’émission** dans le cas central, où le prix passe de **121,33 € à 125,12 €**.

#### Probabilités de conversion

Avec une action par obligation et 20 % de volatilité, le modèle attribue **0 %** de conversions à 3 ans dans le calendrier à deux dates. Le calendrier permet de convertir à cette date. Dans le modèle, conserver le titre jusqu’à l’occasion suivante est plus avantageux, notamment parce que l’action ne verse pas de dividende.

| Calendrier autorisé | Conversion à 3 ans | Conversion à 4 ans |
| --- | ---: | ---: |
| 3 ans seulement | 50,19 % | Conversion non autorisée |
| 3 et 4 ans | 0 % | 51,18 % |

**Conversion non autorisée à 4 ans.** Dans le calendrier à une seule date, le droit d’échanger l’obligation contre des actions expire après la date de conversion à 3 ans.

#### Coupon équivalent de la classique

Pour égaler la **convertible** à 4 %, la classique devrait verser **7,74 %** avec conversion autorisée seulement à 3 ans, ou **8,57 %** avec deux dates. Dans ce dernier cas, le droit de conversion représente l’équivalent de **4,57 points de pourcentage de coupon annuel** sur la classique.

## Limites du projet

- **Titres fictifs.** Les prix et les coupons équivalents isolent l’effet de la clause dans le modèle. Le calcul suppose que l’émetteur honore ses paiements et ignore les écarts de crédit, la liquidité et les coûts de transaction.
- **Une seule courbe de départ.** Les résultats dépendent de la courbe au 30 novembre 2026. Les volatilités sont des hypothèses de sensibilité. L’étude ne mesure pas la stabilité des résultats à d’autres dates de valorisation.
- **Dynamique simplifiée.** Ho–Lee fait évoluer un seul facteur, le taux court. Pour la convertible, le cours de l’action évolue dans l’arbre CRR avec des taux déterministes et une action sans dividende. Les décisions sont limitées aux dates prévues dans les deux calendriers.

## Sources des taux · Deutsche Bundesbank

- **Courbe zéro-coupon.** Le code cible les séries quotidiennes de la courbe des titres fédéraux allemands. Les échéances de 1 à 5 ans correspondent aux codes de maturité `R01XX` à `R05XX` dans le flux `BBSIS`. [Catalogue officiel des séries](https://www.bundesbank.de/en/statistics/money-and-capital-markets/interest-rates-and-yields/daily-term-structure-on-listed-federal-securities-651570)

## Reproductibilité

Depuis la racine du dépôt cloné, avec Python 3.12 (version testée), lancer les commandes suivantes.

```bash
python -m pip install -r requirements.txt
python -m notebook
```

Dans Jupyter, ouvrir l’un des [notebooks](notebooks/) et exécuter toutes ses cellules. Les calculs utilisent par défaut le CSV fourni dans le dépôt et s’exécutent hors ligne une fois les dépendances installées.
