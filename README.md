# Valorisation des options intégrées aux obligations

Le projet mesure la prime ou la décote d’une obligation avec option face à une classique de même nominal (**100 €**), coupon (**4 % par an**) et maturité (**5 ans**). La référence vaut **104,21 €** avec la [courbe zéro-coupon Bundesbank du 30 novembre 2026](donnees/courbe_bundesbank_2026-11-30.csv).

Le **coupon équivalent** est le coupon que devrait verser la **classique** pour atteindre le prix du titre optionnel. Le titre optionnel conserve son coupon de 4 %. Les probabilités des tableaux sont **risque-neutres** : elles servent à la valorisation et sont rapportées à l’ensemble des chemins initiaux.

Les deux modèles supposent l’absence de défaut. Ho–Lee fait varier le taux court ; le CRR utilise des taux forwards déterministes et une action sans dividende. Les courbes de portefeuille incluent les coupons réinvestis. La prime ou décote de la clause se lit dans **l’écart de prix initial**.

On compare exactement deux calendriers, mesurés depuis l’émission :

- **Une date — 3 ans seulement.** L’option peut être exercée uniquement à la fin de la troisième année.
- **Deux dates — 3 et 4 ans.** L’option peut être exercée à la fin de la troisième année, puis à la fin de la quatrième si le titre est encore en circulation.

## 1. Callable et puttable — Ho–Lee

Le [notebook Ho–Lee](notebooks/01_callable_puttable.ipynb) présente les 36 scénarios et les graphiques. Le droit de remboursement appartient à l’émetteur pour la callable et à l’investisseur pour la puttable.

Le **strike** est le montant du remboursement anticipé pour 100 € de nominal, hors coupon du jour. On teste **95, 100 et 105 €**. La **volatilité du taux court** mesure l’ampleur de ses variations dans l’arbre. Elle est annualisée et vaut **50, 100 ou 150 pb**.

Dans le cas central à **deux dates (3 et 4 ans)**, avec un strike de 100 € et une volatilité de 100 pb, la **callable vaut 101,99 €** (**−2,22 €** face à la classique) et la **puttable vaut 104,90 €** (**+0,69 €**).

### Sensibilité aux paramètres

- **Strike.** À 100 pb, avec exercice possible à 3 et 4 ans, passer de 95 € à 105 € fait monter la callable de **97,85 € à 103,91 €** et la puttable de **104,24 € à 108,31 €**. Le remboursement coûte davantage à l’émetteur et rapporte davantage à l’investisseur.
- **Volatilité du taux court.** Au strike de 100 €, avec exercice possible à 3 et 4 ans, passer de 50 à 150 pb fait passer la décote de la callable de **1,70 € à 2,82 €** et la prime de la puttable de **0,16 € à 1,30 €**. Les mouvements de taux plus marqués augmentent la valeur du droit d’exercice dans les scénarios testés.
- **Calendrier.** Au strike de 100 € et à 100 pb, passer de **3 ans seulement** à **deux dates, 3 et 4 ans**, baisse le prix de la callable de **0,04 €** et augmente celui de la puttable de **0,06 €**. La date supplémentaire profite au détenteur du droit.

### Probabilités d’exercice

Au strike de 100 €, avec exercice autorisé à 3 et 4 ans :

| Volatilité du taux court | Callable à 3 ans | Callable à 4 ans | Puttable à 3 ans | Puttable à 4 ans |
| ---: | ---: | ---: | ---: | ---: |
| 50 pb | 82,0 % | 4,2 % | 13,9 % | 9,8 % |
| 100 pb | 59,9 % | 10,2 % | 28,0 % | 12,0 % |
| 150 pb | 53,3 % | 11,1 % | 33,9 % | 12,2 % |

Dans le calendrier **3 ans seulement**, à 100 pb de volatilité, **66,1 %** des callables et **33,9 %** des puttables sont exercées à 3 ans. Dans le calendrier **3 et 4 ans**, la colonne « à 4 ans » exclut les titres déjà remboursés à 3 ans. Le notebook donne également la part sans exercice pour chaque scénario.

Même si la callable s’exerce moins souvent quand la volatilité augmente dans ces cas, sa décote s’accentue. La valeur de la clause dépend aussi de l’avantage qu’elle procure lorsqu’elle est exercée.

### Coupons équivalents de la classique

Au strike de 100 € et à 100 pb de volatilité :

| Calendrier d’exercice | Pour égaler la callable à 4 % | Pour égaler la puttable à 4 % |
| --- | ---: | ---: |
| Une date : 3 ans seulement | 3,52 % | 4,14 % |
| Deux dates : 3 et 4 ans | 3,51 % | 4,15 % |

Avec deux dates, la classique peut verser **49 pb de moins** que 4 % pour égaler la callable. Elle doit verser **15 pb de plus** pour égaler la puttable.

## 2. Convertible — CRR

Le [notebook CRR](notebooks/02_convertible.ipynb) présente les 18 scénarios et les graphiques. Le **ratio de conversion q** est le nombre d’actions reçues pour une obligation convertie : **0,8, 1 ou 1,2**. La **volatilité de l’action** mesure l’ampleur des variations de son cours, qui part de 100 € dans le modèle. On teste **15 %, 20 % et 30 %** par an.

Dans le cas central à **deux dates de conversion (3 et 4 ans)**, avec une action par obligation et une volatilité d’action de 20 %, la **convertible vaut 125,12 €**, soit **20,91 €** de plus que la classique.

### Sensibilité aux paramètres

- **Ratio de conversion.** À 20 % de volatilité, avec conversion possible à 3 et 4 ans, passer de 0,8 à 1,2 action par obligation fait monter le prix de **113,44 € à 140,33 €**.
- **Volatilité de l’action.** Avec une action par obligation et conversion possible à 3 et 4 ans, passer de 15 % à 30 % de volatilité fait monter le prix de **121,60 € à 132,23 €**. Le détenteur bénéficie des cours très élevés tout en pouvant conserver l’obligation si l’action baisse.
- **Calendrier.** Avec une action par obligation et une volatilité de 20 %, passer de **3 ans seulement** à **deux dates, 3 et 4 ans**, fait monter le prix de **121,33 € à 125,12 €**. La possibilité d’attendre vaut **3,79 €**.

### Probabilités de conversion

Dans le calendrier **3 et 4 ans**, le modèle ne déclenche aucune conversion à 3 ans dans les scénarios testés. Les poids ci-dessous correspondent donc à la conversion **à 4 ans**, bien que la conversion soit autorisée aux deux dates :

| Volatilité de l’action | 0,8 action | 1 action | 1,2 action |
| ---: | ---: | ---: | ---: |
| 15 % | 29,4 % | 57,1 % | 81,6 % |
| 20 % | 29,2 % | 51,2 % | 72,8 % |
| 30 % | 32,3 % | 43,2 % | 60,3 % |

Dans le cas central, si la conversion est autorisée **uniquement à 3 ans**, **50,2 %** des chemins convertissent à cette date. Avec deux dates, attendre permet de garder le coupon à venir et le droit de convertir, puisque l’action ne verse pas de dividende. Le notebook donne le détail des deux calendriers, y compris les scénarios sans conversion.

### Coupons équivalents de la classique

À 20 % de volatilité d’action :

| Calendrier de conversion | 0,8 action | 1 action | 1,2 action |
| --- | ---: | ---: | ---: |
| Une date : 3 ans seulement | 5,42 % | 7,74 % | 10,99 % |
| Deux dates : 3 et 4 ans | 6,02 % | 8,57 % | 11,90 % |

Avec une action par obligation et deux dates, il faudrait **4,57 points de pourcentage de coupon annuel en plus** sur la classique pour égaler la convertible à 4 %.
