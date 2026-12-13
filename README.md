# Valorisation des options intégrées aux obligations

Quelle prime ou décote une clause de remboursement ou de conversion apporte-t-elle par rapport à une obligation classique ? Le projet compare une **callable**, une **puttable** et une **convertible** à une référence commune : **100 € de nominal, un coupon annuel de 4 % et une maturité de 5 ans**.

## Résultats principaux

| Obligation à coupon de 4 % | Prix aujourd’hui | Écart à la classique | Coupon équivalent de la classique |
| --- | ---: | ---: | ---: |
| Classique | 104,21 € | 0,00 € | 4,00 % |
| Callable | 101,99 € | −2,22 € | 3,51 % |
| Puttable | 104,90 € | +0,69 € | 4,15 % |
| Convertible | 125,12 € | +20,91 € | 8,57 % |

Cas centraux avec exercice à **3 et 4 ans** : strike de 100 € et volatilité du taux court de 100 points de base pour la callable et la puttable ; une action par obligation et volatilité de l’action de 20 % pour la convertible. Les écarts sont calculés avant arrondi.

La **callable** vaut moins parce que le droit de remboursement appartient à l’émetteur. La **puttable** et la **convertible** valent plus parce que le droit appartient à l’investisseur. Le **coupon équivalent** est celui que devrait verser la **classique** pour atteindre le même prix aujourd’hui. Par exemple, un coupon de **8,57 %** sur la classique égalise le prix de la convertible à **4 %**.

## Ce qui fait varier les prix

- **Montant du remboursement.** À 100 pb de volatilité et avec deux dates d’exercice, passer d’un strike de 95 € à 105 € fait passer le prix de la callable de **97,85 € à 103,91 €** et celui de la puttable de **104,24 € à 108,31 €**. Le remboursement devient plus coûteux pour l’émetteur et plus avantageux pour l’investisseur.
- **Ratio de conversion.** À 20 % de volatilité et avec deux dates, passer de **0,8 à 1,2 action par obligation** fait monter le prix de la convertible de **113,44 € à 140,33 €**.
- **Volatilité.** Au strike 100, entre **50 et 150 pb**, la décote de la callable passe de **1,70 € à 2,82 €** et la prime de la puttable de **0,16 € à 1,30 €**. Dans le scénario convertible à une action, passer de **15 % à 30 %** de volatilité d’action porte le prix de **121,60 € à 132,23 €**.
- **Date supplémentaire.** Dans les cas centraux, ajouter l’exercice à 4 ans réduit le prix de la callable de **0,04 €** et augmente celui de la puttable de **0,06 €**. Pour la convertible, la possibilité d’attendre 4 ans ajoute **3,79 €**.

## Quand les options sont-elles exercées ?

| Cas central avec deux dates | À 3 ans | À 4 ans |
| --- | ---: | ---: |
| Callable | 59,9 % | 10,2 % |
| Puttable | 28,0 % | 12,0 % |
| Convertible | 0,0 % | 51,2 % |

Ces pourcentages sont des **poids risque-neutres rapportés à l’ensemble des scénarios initiaux**. Ils ne constituent pas des prévisions de fréquence réelle. Dans le modèle de la convertible, l’action ne verse pas de dividende. Garder l’obligation à 3 ans permet de conserver le coupon à venir et le droit de convertir à 4 ans.

Les notebooks contiennent le détail pour **les 36 scénarios callable et puttable** et **les 18 scénarios convertibles**, avec la part sans exercice. Le notebook CRR présente également la sensibilité du prix initial à chaque paramètre, les deux autres étant maintenus fixes.

## Modèles et notebooks

- [**Callable et puttable — Ho–Lee**](notebooks/01_callable_puttable.ipynb) : un arbre de taux permet de décider du remboursement à chaque nœud. Les 36 scénarios font varier le strike, la volatilité du taux court et le calendrier.
- [**Convertible — CRR**](notebooks/02_convertible.ipynb) : un arbre d’action permet de comparer la valeur de continuation au nombre d’actions reçues à la conversion. Les 18 scénarios font varier le ratio de conversion, la volatilité de l’action et le calendrier.

Les deux modèles utilisent la [courbe zéro-coupon Bundesbank du 30 novembre 2026](donnees/courbe_bundesbank_2026-11-30.csv) et supposent l’absence de défaut. Les graphiques de portefeuille incluent les coupons réinvestis. Comme les portefeuilles partent de prix différents, leurs courbes montrent l’évolution des montants en euros. La prime ou décote de la clause se lit dans l’écart de prix initial.
