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

La classique vaut **104,21 €** à l’émission. Les prix et écarts ci-dessous sont exprimés pour **100 € de nominal**. Chaque sensibilité fait varier un paramètre à la fois.

- **Prime ou décote.** L’écart de prix avec la classique à 4 %. Une prime est un écart positif, une décote un écart négatif.
- **Probabilité d’exercice ou de conversion.** La part pondérée des trajectoires initiales où la décision est prise. Les poids sont ceux utilisés pour valoriser les titres et sont dits **risque-neutres**. Les trajectoires sans exercice vont jusqu’à l’échéance.
- **Coupon équivalent.** Le taux annuel que la **classique** devrait verser pour égaler le prix du titre avec option. Le titre avec option conserve son coupon de **4 %**.

### 1. Callable

#### Prix et sensibilités

Au strike de **100 €** et à **100 pb** de volatilité du taux court, la callable vaut **102,03 €** avec une seule date à 3 ans et **101,99 €** avec deux dates, soit une décote de **2,22 €** dans le second cas.

- **Strike.** À 100 pb et avec deux dates, passer de 95 à 105 € fait monter le prix de **97,85 € à 103,91 €**. La sortie anticipée devient plus coûteuse pour l’émetteur et la décote se réduit.
- **Volatilité du taux court.** Au strike de 100 € avec deux dates, passer de 50 à 150 pb creuse la décote de **1,70 € à 2,82 €**. Une forte baisse des taux peut rendre particulièrement avantageux pour l’émetteur le remboursement d’une obligation qui verse 4 %.
- **Calendrier.** Au strike de 100 € et à 100 pb, ajouter une date à 4 ans à celle de 3 ans réduit le prix de **0,04 €**. L’émetteur dispose d’une seconde occasion de rembourser si les conditions lui sont favorables.

#### Probabilités d’exercice au strike de 100 €

| Calendrier autorisé | Volatilité | Exercice à 3 ans | Exercice à 4 ans | Aucun exercice |
| --- | ---: | ---: | ---: | ---: |
| 3 ans seulement | 50 pb | 82,03 % | — | 17,97 % |
| 3 ans seulement | 100 pb | 66,15 % | — | 33,85 % |
| 3 ans seulement | 150 pb | 59,87 % | — | 40,13 % |
| 3 et 4 ans | 50 pb | 82,03 % | 4,16 % | 13,80 % |
| 3 et 4 ans | 100 pb | 59,87 % | 10,18 % | 29,95 % |
| 3 et 4 ans | 150 pb | 53,32 % | 11,07 % | 35,61 % |

Avec deux dates, l’exercice se concentre à 3 ans. Quand la volatilité augmente, il devient moins fréquent dans ces scénarios alors que la décote s’accentue. Le coût de la clause dépend à la fois de la fréquence des remboursements et du gain qu’ils procurent à l’émetteur.

#### Coupon annuel de la classique pour égaler la callable à 4 %

| Calendrier autorisé | Volatilité | Strike 95 € | Strike 100 € | Strike 105 € |
| --- | ---: | ---: | ---: | ---: |
| 3 ans seulement | 50 pb | 2,66 % | 3,63 % | 4,00 % |
| 3 ans seulement | 100 pb | 2,66 % | 3,52 % | 3,93 % |
| 3 ans seulement | 150 pb | 2,62 % | 3,40 % | 3,83 % |
| 3 et 4 ans | 50 pb | 2,65 % | 3,63 % | 4,00 % |
| 3 et 4 ans | 100 pb | 2,61 % | 3,51 % | 3,93 % |
| 3 et 4 ans | 150 pb | 2,55 % | 3,38 % | 3,83 % |

Au strike de 100 € et à 100 pb, la classique doit verser **3,52 %** pour égaler la callable avec une date et **3,51 %** avec deux dates. Le droit accordé à l’émetteur réduit la valeur du titre pour l’investisseur.

### 2. Puttable

#### Prix et sensibilités

Au strike de **100 €** et à **100 pb** de volatilité du taux court, la puttable vaut **104,84 €** avec une seule date à 3 ans et **104,90 €** avec deux dates, soit une prime de **0,69 €** dans le second cas.

- **Strike.** À 100 pb et avec deux dates, passer de 95 à 105 € fait monter le prix de **104,24 € à 108,31 €**. L’investisseur peut obtenir un remboursement plus élevé.
- **Volatilité du taux court.** Au strike de 100 € avec deux dates, passer de 50 à 150 pb augmente la prime de **0,16 € à 1,30 €**. Une forte hausse des taux fait baisser la valeur de l’obligation à taux fixe et rend le droit au remboursement plus précieux.
- **Calendrier.** Au strike de 100 € et à 100 pb, la seconde date augmente le prix de **0,06 €**. L’investisseur dispose d’une occasion supplémentaire de demander le remboursement.

#### Probabilités d’exercice au strike de 100 €

| Calendrier autorisé | Volatilité | Exercice à 3 ans | Exercice à 4 ans | Aucun exercice |
| --- | ---: | ---: | ---: | ---: |
| 3 ans seulement | 50 pb | 17,97 % | — | 82,03 % |
| 3 ans seulement | 100 pb | 33,85 % | — | 66,15 % |
| 3 ans seulement | 150 pb | 40,13 % | — | 59,87 % |
| 3 et 4 ans | 50 pb | 13,93 % | 9,81 % | 76,26 % |
| 3 et 4 ans | 100 pb | 27,99 % | 12,01 % | 60,00 % |
| 3 et 4 ans | 150 pb | 33,85 % | 12,22 % | 53,92 % |

Avec deux dates, à 100 pb, **40,00 %** des trajectoires mènent à un remboursement anticipé, dont **12,01 %** à 4 ans sur l’ensemble des trajectoires initiales.

#### Coupon annuel de la classique pour égaler la puttable à 4 %

| Calendrier autorisé | Volatilité | Strike 95 € | Strike 100 € | Strike 105 € |
| --- | ---: | ---: | ---: | ---: |
| 3 ans seulement | 50 pb | 4,00 % | 4,03 % | 4,66 % |
| 3 ans seulement | 100 pb | 4,01 % | 4,14 % | 4,72 % |
| 3 ans seulement | 150 pb | 4,04 % | 4,26 % | 4,83 % |
| 3 et 4 ans | 50 pb | 4,00 % | 4,03 % | 4,83 % |
| 3 et 4 ans | 100 pb | 4,01 % | 4,15 % | 4,90 % |
| 3 et 4 ans | 150 pb | 4,04 % | 4,28 % | 4,99 % |

Au strike de 100 € et à 100 pb, la classique doit verser **4,14 %** pour égaler la puttable avec une date et **4,15 %** avec deux dates. Ce supplément de coupon rémunère l’abandon du droit au remboursement anticipé.

### 3. Convertible

#### Prix et sensibilités

Avec **une action par obligation** et **20 %** de volatilité de l’action, la convertible vaut **121,33 €** avec une seule date à 3 ans et **125,12 €** avec deux dates, soit une prime de **20,91 €** dans le second cas.

- **Ratio de conversion.** À 20 % de volatilité et avec deux dates, passer de 0,8 à 1,2 action par obligation augmente le prix de **113,44 € à 140,33 €**. Pour un même cours de l’action, le portefeuille reçu lors de la conversion vaut davantage.
- **Volatilité de l’action.** Avec une action par obligation et deux dates, passer de 15 % à 30 % augmente le prix de **121,60 € à 132,23 €**. Le porteur peut profiter d’un cours élevé en convertissant et conserve la protection de l’obligation si le cours baisse.
- **Calendrier.** Avec une action par obligation et 20 % de volatilité, ajouter une date à 4 ans à celle de 3 ans augmente le prix de **3,79 €**. Le porteur gagne la possibilité d’attendre avant de décider.

#### Probabilités de conversion

| Calendrier autorisé | Date de conversion mesurée | Volatilité de l’action | 0,8 action | 1 action | 1,2 action |
| --- | --- | ---: | ---: | ---: | ---: |
| 3 ans seulement | 3 ans | 15 % | 24,26 % | 55,38 % | 78,86 % |
| 3 ans seulement | 3 ans | 20 % | 25,40 % | 50,19 % | 69,30 % |
| 3 ans seulement | 3 ans | 30 % | 30,77 % | 43,28 % | 56,51 % |
| 3 et 4 ans | 4 ans | 15 % | 29,41 % | 57,15 % | 81,64 % |
| 3 et 4 ans | 4 ans | 20 % | 29,19 % | 51,18 % | 72,79 % |
| 3 et 4 ans | 4 ans | 30 % | 32,28 % | 43,20 % | 60,32 % |

Avec deux dates autorisées, la conversion à 3 ans a un poids de **0 %** dans les scénarios testés. Attendre permet de toucher le coupon suivant et de conserver le droit de convertir, tandis que l’action ne verse aucun dividende. À 20 % de volatilité et avec une action par obligation, **50,19 %** des trajectoires convertissent à 3 ans si c’est l’unique date autorisée, et **51,18 %** convertissent à 4 ans si les deux dates sont autorisées. Le complément à 100 % correspond aux trajectoires sans conversion.

#### Coupon annuel de la classique pour égaler la convertible à 4 %

| Calendrier autorisé | Volatilité de l’action | 0,8 action | 1 action | 1,2 action |
| --- | ---: | ---: | ---: | ---: |
| 3 ans seulement | 15 % | 4,86 % | 7,05 % | 10,44 % |
| 3 ans seulement | 20 % | 5,42 % | 7,74 % | 10,99 % |
| 3 ans seulement | 30 % | 6,62 % | 9,14 % | 12,28 % |
| 3 et 4 ans | 15 % | 5,33 % | 7,80 % | 11,28 % |
| 3 et 4 ans | 20 % | 6,02 % | 8,57 % | 11,90 % |
| 3 et 4 ans | 30 % | 7,42 % | 10,13 % | 13,36 % |

Avec une action par obligation et 20 % de volatilité, la classique doit verser **7,74 %** pour égaler la convertible avec une date et **8,57 %** avec deux dates. Ce dernier taux représente **4,57 points de pourcentage de plus** que le coupon de référence.

## Reproduire les résultats

Les notebooks [Callable et puttable](notebooks/01_callable_puttable.ipynb) et [Convertible](notebooks/02_convertible.ipynb) utilisent les fonctions Python du dossier [fonctions](fonctions/) et la courbe fournie dans le dépôt. Leurs graphiques suivent la valeur moyenne du portefeuille, qui comprend le titre encore détenu, les coupons et remboursements réinvestis au taux sans risque et, après conversion, les actions reçues.

Depuis la racine du dépôt, avec Python installé, lancer les commandes suivantes puis ouvrir le notebook voulu dans Jupyter.

```bash
python -m pip install -r requirements.txt
python -m notebook
```
