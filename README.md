# Valorisation des options intégrées aux obligations

## Problématique

Quelle est la prime ou la décote associée à une option intégrée à une obligation, à coupon, nominal et maturité identiques ?

Le projet compare une callable, une puttable et une convertible à une obligation classique. Les prix sont exprimés en euros pour 100 € de nominal. Le **coupon équivalent** désigne toujours le coupon de la classique qui égalise le prix du titre optionnel à 4 %.

| Cas central avec exercice à 3 et 4 ans | Prix aujourd’hui | Coupon équivalent de la classique |
|---|---:|---:|
| Classique | 104,21 € | 4,00 % |
| Callable | 101,99 € | 3,51 % |
| Puttable | 104,90 € | 4,15 % |
| Convertible | 125,12 € | 8,57 % |

Cas centraux : strike 100 et volatilité de taux de 100 pb pour Ho–Lee ; une action par obligation et volatilité d’action de 20 % pour CRR.


## Organisation et exécution

- [`notebooks/01_callable_puttable.ipynb`](notebooks/01_callable_puttable.ipynb) — arbre de taux Ho–Lee, 36 scénarios.
- [`notebooks/02_convertible.ipynb`](notebooks/02_convertible.ipynb) — arbre d’action CRR, 18 scénarios.
- [`fonctions/`](fonctions/) — paramètres, courbe, valorisation et graphiques.
- [`donnees/`](donnees/) — instantané de la courbe zéro-coupon pour reproduire les résultats.

Depuis la racine du dépôt, avec Python 3.10 ou supérieur :

```bash
python -m pip install -r requirements.txt
python -m notebook
```

Les deux notebooks s’exécutent indépendamment. Par défaut, ils lisent les cinq observations Bundesbank du **30 novembre 2026** incluses dans le dépôt. La source est la [courbe des titres fédéraux allemands de la Bundesbank](https://www.bundesbank.de/en/statistics/money-and-capital-markets/interest-rates-and-yields/daily-term-structure-on-listed-federal-securities-651570). Pour interroger l’API, règle `CHARGER_API = True` et indique une date de publication valide. Le CSV et l’API expriment les taux publiés en pourcentage annuel ; le code les convertit en taux continus avant l’interpolation.


## Paramètres choisis pour toutes les obligations du projet

- **Nominal** : 100
- **Taux de coupon** : 4 %
- **Fréquence de coupon** : annuelle
- **Maturité** : 5 ans
- **Convention de taux retenue** : capitalisation continue

## Prix de l’obligation de référence

En capitalisation continue, le facteur d’actualisation d’un paiement à la date $t$ est

$$
B(0,t) = e^{-r(0,t)t},
$$

où $r(0,t)$ est le taux zéro-coupon à l’échéance $t$, observé aujourd’hui et exprimé en capitalisation continue.

Le prix de l’obligation sans option est la somme des coupons actualisés et du nominal actualisé. Avec un coupon annuel de **4 €**, un nominal de **100 €** et une maturité de **5 ans** :

$$
P_0 = \sum_{k=1}^{5} 4\,B(0,k) + 100\,B(0,5).
$$

À 5 ans, le dernier coupon et le nominal sont payés ensemble. On peut donc aussi écrire

$$
P_0 = \sum_{k=1}^{4} 4\,B(0,k) + 104\,B(0,5).
$$

## Valorisation d’obligations avec option embedded à l’aide d’arbres

Pour toutes les options embedded, on choisit **deux scénarios** :

1. **Une date d’exercice**, à 3 ans de l’émission.
2. **Deux dates d’exercice**, une à 3 ans et une à 4 ans.

Pour les arbres, on choisit **240 pas**, afin d’avoir un arbre suffisamment grand et donc un nombre important de scénarios. Cela donne $2^{240}$ chemins complets, regroupés grâce à la recombinaison des arbres.

Sur une maturité de 5 ans, chaque pas représente $dt = 5/240 = 1/48$ d’année. Dans Ho–Lee, on note ce pas $h = 1/48$.

La première date d’exercice, à **3 ans**, a donc lieu au bout de la **144ᵉ période**.

On choisit comme convention **d'ajouter les coupons versés à la valeur du portefeuille après qu'ils soient versés**. Ils sont investis au taux en vigueur sur chaque branche des arbres jusqu'à maturité.

## Valorisation d'obligations callables et puttables sur la base d'un arbre de taux

Une obligation est dite "callable" quand l'émetteur peut rembourser par anticipation, à un prix fixé K à son émission, et à certaines dates. Elle est dite "putable" quand c'est l'investisseur qui peut exiger le remboursement anticipé de l'obligation. On choisit ici K = 95, 100 et 105. 

### Modèle de Ho–Lee

#### 1. Paramètres choisis

- **Volatilité annualisée du taux court** : 50, 100 et 150 points de base.
- **Strikes** : 95, 100 et 105.
- **Nombre de scénarios** : 3 strikes × 3 volatilités = 9 scénarios par type d’obligation et par calendrier d’exercice.
- **Courbe des taux zéro-coupon à $t=0$** : extraite de l’API de la Bundesbank.

Dans l’arbre de Ho–Lee, le taux court au nœud $(i,j)$ est

$$
r_{i,j} = a_i + (2j-i)\sigma\sqrt{h},
\qquad j=0,\ldots,i.
$$

- $j$ = nbre de chocs vers le haut du taux depuis le début de l'arbre
- $\sigma$ = paramètre qui contrôle l'amplitude de la variation du taux si on a un choc 
- $h$ = temps entre deux pas de l'arbre
- $a_i$ est le niveau central des taux à la i-ème étape, déterminé par calibration.

Chaque nœud a deux enfants. Le choc bas mène à $(i+1,j)$ et le choc haut à $(i+1,j+1)$, chacun avec une probabilité risque-neutre de $1/2$. L’arbre est **recombinant** car un choc bas suivi d’un choc haut mène au même nœud que les deux chocs dans l’ordre inverse.

En posant $s=\sigma\sqrt{h}$, voici les trois premières lignes de l’arbre :

```text
t₀                       a₀
                        /  \
t₁                a₁ − s    a₁ + s
                    /   \  /   \
t₂            a₂ − 2s    a₂    a₂ + 2s
```

Avec $\sigma=100$ points de base et $h=1/48$, un choc vaut environ **14,4 points de base**. Le taux $r_{i,j}$ s’applique de $t_i$ à $t_{i+1}$. Le facteur d’actualisation sur ce seul pas vaut donc

$$
D_{i,j} = e^{-r_{i,j}h}.
$$

#### 2. Calibration des niveaux centraux $a_i$

À partir de la courbe zéro-coupon de la Bundesbank, convertie en taux continus puis interpolée, on calcule les facteurs d’actualisation cibles :

$$
B(0,t_i) = e^{-t_i r(0,t_i)}.
$$

On note $q_{i,j}$ le prix aujourd’hui d’un paiement de 1 € à $t_i$, versé uniquement si le nœud $(i,j)$ est atteint. Au départ, $q_{0,0}=1$.

Pour reproduire le prix d’un zéro-coupon qui paie 1 € au pas suivant, on impose

$$
B(0,t_{i+1})
= \sum_{j=0}^{i} q_{i,j}D_{i,j}
= e^{-a_i h}\sum_{j=0}^{i} q_{i,j}e^{-(2j-i)\sigma\sqrt{h}\,h}.
$$

On isole alors le centre de la ligne :

$$
\boxed{
a_i = \frac{1}{h}\ln\!\left(
\frac{\displaystyle\sum_{j=0}^{i} q_{i,j}e^{-(2j-i)\sigma\sqrt{h}\,h}}
     {B(0,t_{i+1})}
\right).
}
$$

Une fois $a_i$ trouvé, on calcule les $D_{i,j}$. Chaque parent transmet la moitié de $q_{i,j}D_{i,j}$ à chacun de ses deux enfants :

$$
q_{i+1,k}
= \frac12 q_{i,k-1}D_{i,k-1}
+ \frac12 q_{i,k}D_{i,k},
$$

où la contribution d’un parent absent est nulle. C’est le rôle de `repartir()` dans le code. Les nouveaux poids servent à calibrer la ligne suivante.

#### 3. Remontée de l’arbre

Pour valoriser l’obligation, on part de la maturité. Une obligation encore en vie verse le nominal et le dernier coupon, soit $V_{240,j}=104$ € à chaque nœud terminal.

Au nœud $(i,j)$, la **valeur de continuation après le coupon du jour** est

$$
H_{i,j}
= D_{i,j}\left(\frac{V_{i+1,j}+V_{i+1,j+1}}{2}\right).
$$

On fait la moyenne des deux valeurs au pas suivant, puis on l’actualise d’un pas au taux court du nœud actuel. On note $C_i$ le coupon dû à la date $t_i$. Il vaut 4 € aux dates de coupon et zéro aux autres pas. Hors date d’exercice, la valeur avant paiement du coupon est

$$
V_{i,j} = C_i + H_{i,j}.
$$

#### 4. Valeur de la callable et de la puttable

Le jour de l’exercice, le coupon est versé dans les deux cas. On compare donc le strike $K$ à la **continuation après coupon** $H_{i,j}$, puis on ajoute le coupon du jour.

Pour la **callable**, l’émetteur choisit la solution qui lui coûte le moins cher. Il rembourse lorsque $H_{i,j}>K$ :

$$
\boxed{V_{i,j}^{\mathrm{callable}} = C_i + \min(H_{i,j}, K).}
$$

Pour la **putable**, l’investisseur choisit la solution qui lui rapporte le plus. Il demande le remboursement lorsque $H_{i,j}<K$ :

$$
\boxed{V_{i,j}^{\mathrm{putable}} = C_i + \max(H_{i,j}, K).}
$$

On applique la règle à chaque nœud concerné et on remonte jusqu’au nœud initial. **Le prix de l’obligation aujourd’hui est $V_{0,0}$.**

#### 5. Comparaison avec l’obligation classique

La callable, la puttable et l’obligation classique ont les mêmes flux prévus : un nominal de 100 €, un coupon annuel de 4 € et une maturité de 5 ans. La comparaison des prix aujourd’hui mesure l’effet de la clause de remboursement anticipé :

$$
\Delta P = P_{\mathrm{optionnelle\ à\ 4\,\%}}
         - P_{\mathrm{classique\ à\ 4\,\%}}.
$$

- **Callable** : $\Delta P \leq 0$. Le droit de remboursement appartient à l’émetteur, ce qui réduit la valeur du titre pour l’investisseur.
- **Puttable** : $\Delta P \geq 0$. Le droit de demander le remboursement appartient à l’investisseur, ce qui augmente la valeur du titre.

On peut aussi exprimer cet écart en calculant **le coupon annuel que devrait verser la classique** pour atteindre le prix de l’obligation avec option à 4 % :

$$
C_{\mathrm{classique,\ équiv.}}
=
4+\frac{\Delta P}{\sum_{k=1}^{5}B(0,k)}.
$$

### Principaux résultats

#### Effet des paramètres

- **Strike.** Quand le strike augmente, la callable se rapproche de la classique : le remboursement anticipé coûte plus cher à l’émetteur. La putable prend de la valeur, car l’investisseur peut demander un remboursement plus élevé.
- **Calendrier d’exercice.** Ajouter une date à 4 ans donne plus de flexibilité à celui qui détient l’option. Au strike 100 et à 100 pb de volatilité, cela réduit le prix de la callable d’environ **0,04 €** et augmente celui de la putable d’environ **0,06 €**, pour 100 € de nominal.
- **Volatilité du taux court.** Au strike 100 avec deux dates d’exercice, passer de 50 à 150 pb fait passer la décote de la callable de **1,70 € à 2,82 €** et la prime de la putable de **0,16 € à 1,30 €**. Dans les deux cas, les mouvements de taux plus marqués rendent le droit d’exercice plus précieux pour celui qui le détient.

#### Poids d’exercice à 3 et 4 ans

Strike 100, coupon de 4 % et exercice possible aux deux dates.

| Volatilité | Callable à 3 ans | Callable à 4 ans | Putable à 3 ans | Putable à 4 ans |
|---:|---:|---:|---:|---:|
| 50 pb | 82,0 % | 4,2 % | 13,9 % | 9,8 % |
| 100 pb | 59,9 % | 10,2 % | 28,0 % | 12,0 % |
| 150 pb | 53,3 % | 11,1 % | 33,9 % | 12,2 % |

Ces pourcentages sont les poids risque-neutres rapportés à l’ensemble des scénarios initiaux. La callable s’exerce surtout à 3 ans. Quand la volatilité augmente, elle s’exerce moins souvent au total dans les cas testés, mais sa décote augmente : la valeur de l’option dépend aussi du gain qu’elle procure lorsqu’elle est exercée.

#### Coupon de la classique équivalent au prix de l’obligation avec option

Au strike 100 et à 100 pb de volatilité, quel coupon annuel la **classique** devrait-elle verser pour avoir le même prix aujourd’hui que la **callable** ou la **putable**, chacune avec un coupon de **4 %** ?

| Calendrier d’exercice | Coupon de la classique pour égaler la callable | Coupon de la classique pour égaler la putable |
|---|---:|---:|
| 3 ans seulement | 3,52 % | 4,14 % |
| 3 et 4 ans | 3,51 % | 4,15 % |

Avec deux dates d’exercice, la classique peut verser **49 points de base de moins** que 4 % pour égaler la callable. Le droit de remboursement anticipé accordé à l’émetteur réduit la valeur du titre pour l’investisseur.

Pour égaler la putable, la classique doit verser **15 points de base de plus** que 4 %. Ce supplément de coupon compense l’absence du droit de remboursement accordé à l’investisseur.

## Valorisation d’une obligation convertible avec l’arbre CRR

Une obligation **convertible** donne à son détenteur le droit d’échanger son obligation contre un nombre fixé $q$ d’actions de l’émetteur. À une date de conversion, les actions reçues valent $qS_t$, où $S_t$ est le cours d’une action à cette date.

### Paramètres 

- **Action** : cours initial $S_0=100$, sans dividende dans le modèle.
- **Ratio de conversion** : $q=0{,}8$, $1$ ou $1{,}2$ action par obligation.
- **Volatilité de l’action** : 15 %, 20 % ou 30 % par an.

On obtient **9 scénarios par calendrier**, soit **18 scénarios**. Le modèle suppose que l’émetteur ne fait pas défaut, comme pour l’obligation de référence.

### Taux forward et actualisation

On réutilise la courbe zéro-coupon de la Bundesbank, convertie en taux continus puis interpolée sur les dates $t_i=ih$ :

$$
B(0,t_i)=e^{-t_i r(0,t_i)}.
$$

Le facteur d’actualisation **du pas $i+1$ au pas $i$** et le taux forward continu correspondant sont :

$$
D_i=\frac{B(0,t_{i+1})}{B(0,t_i)},
\qquad
f_i=-\frac{\ln D_i}{h}.
$$

Dans cette version du CRR, le taux forward est commun à tous les nœuds d’un même pas. L’incertitude de l’arbre vient du cours de l’action.

### 3. Construction de l’arbre de Cox–Ross–Rubinstein

À chaque pas, le cours de l’action est multiplié par $u$ en cas de hausse ou par $d$ en cas de baisse :

$$
u=e^{\sigma\sqrt h},
\qquad
d=e^{-\sigma\sqrt h}=\frac1u.
$$

Au nœud $(i,j)$, où $j$ est le nombre de hausses depuis le départ, le cours vaut :

$$
S_{i,j}=S_0u^jd^{i-j}.
$$

L’arbre est recombinant : une hausse suivie d’une baisse donne le même cours qu’une baisse suivie d’une hausse, puisque $ud=1$.

```text
t₀                  S₀
                   /  \
t₁              S₀d    S₀u
                / \    / \
t₂           S₀d²   S₀   S₀u²
```

Sans dividende, la probabilité risque-neutre de hausse au pas $i$ est :

$$
p_i=\frac{e^{f_i h}-d}{u-d}
   =\frac{1/D_i-d}{u-d}.
$$

La probabilité de baisse vaut $1-p_i$. Les forwards peuvent varier d’un pas à l’autre, donc $p_i$ peut varier aussi. Les multiplicateurs $u$ et $d$ restent fixes pour une volatilité donnée.

### 4. Remontée de l’arbre et décision de conversion

Dans les deux calendriers retenus, la dernière date de conversion est **avant** l’échéance. À 5 ans, une obligation encore en vie verse le dernier coupon et le nominal :

$$
V_{240,j}=4+100=104\ \text{€}.
$$

On remonte ensuite l’arbre. Au nœud $(i,j)$, la **valeur de continuation après le coupon du jour** est :

$$
H_{i,j}
=D_i\big[(1-p_i)V_{i+1,j}+p_iV_{i+1,j+1}\big].
$$

$C_i$ désigne le coupon dû à la date $t_i$. Il vaut 4 € aux dates de coupon et zéro aux autres pas. Le coupon du jour est versé avant la décision. La valeur de la convertible **juste avant ce paiement** est donc :

$$
V_{i,j}=
\begin{cases}
C_i+\max(H_{i,j},\,qS_{i,j}) & \text{si la conversion est autorisée},\\
C_i+H_{i,j} & \text{sinon}.
\end{cases}
$$

Par exemple, à une date de conversion, si $q=1$, $S_{i,j}=120$ € et $H_{i,j}=115$ €, l’investisseur choisit de convertir. Il encaisse **4 € de coupon** et reçoit **une action qui vaut 120 €**. La valeur juste avant paiement est donc **124 €**.

On répète le calcul jusqu’à la racine. **Le prix aujourd’hui est $V_{0,0}$.**

### 5. Suivi du portefeuille après conversion

Le passage vers l’avant réutilise les décisions calculées pendant la remontée. À chaque pas, le cash déjà placé est multiplié par $1/D_i$. Les coupons sont ajoutés au cash au moment où ils sont reçus.

Lors d’une conversion, l’obligation est remplacée par **$q$ actions**, conservées jusqu’à l’horizon de 5 ans. Les coupons déjà encaissés restent placés. Sur ce chemin, il n’y a plus de nouveaux coupons ni de remboursement du nominal.

La valeur totale du portefeuille est donc :

$$
\text{Valeur du portefeuille}
=
\text{valeur de l’obligation restante}
+
\text{cash réinvesti}
+
\text{valeur des actions détenues}.
$$

Les courbes affichent la moyenne de cette valeur sous les poids risque-neutres du modèle. La conversion transfère de la valeur de l’obligation vers les actions, ce qui explique pourquoi elle ne crée pas de chute dans la valeur du portefeuille total au moment de l’échange.

### 6. Comparaison avec l’obligation classique

La **prime de conversion** est la différence entre le prix de la convertible à 4 % et celui de la classique à 4 %. Le tableau traduit cet écart en **coupon annuel à verser sur la classique** pour qu’elle atteigne le prix de la convertible :

$$
C_{\mathrm{classique,\ équiv.}}
=
4+
\frac{P_{\mathrm{convertible\ à\ 4\,\%}}-P_{\mathrm{classique\ à\ 4\,\%}}}
{\sum_{k=1}^{5}B(0,k)}.
$$

Dans le cas central, avec $q=1$, une volatilité de 20 % et une conversion possible à 3 et 4 ans, la convertible vaut **125,12 €**, contre **104,21 €** pour la classique. La classique devrait verser un coupon de **8,57 %** pour atteindre ce même prix.

Les barres indiquent les **poids de conversion à 3 ans, à 4 ans et sans conversion**, pour le coupon initial de 4 %. Avec deux dates et une action sans dividende, attendre permet de garder le coupon à venir et le droit de convertir plus tard. Cela explique l’absence de conversion à 3 ans dans les scénarios à deux dates du projet.

### Principaux résultats de la convertible

#### Effet des paramètres

- **Ratio de conversion $q$.** À 20 % de volatilité et avec deux dates de conversion, passer de $q=0{,}8$ à $q=1{,}2$ fait monter le prix de **113,44 € à 140,33 €**. Le détenteur reçoit davantage d’actions s’il convertit, ce qui augmente la valeur de son droit.
- **Calendrier de conversion.** Pour $q=1$ et une volatilité de 20 %, ajouter une date à 4 ans fait passer le prix de **121,33 € à 125,12 €**, soit **3,79 € de plus**. L’investisseur gagne la possibilité d’attendre avant de décider.
- **Volatilité de l’action.** Pour $q=1$ et deux dates de conversion, passer de 15 % à 30 % de volatilité fait monter le prix de **121,60 € à 132,23 €**. L’investisseur profite des fortes hausses de l’action en convertissant et peut conserver l’obligation si l’action baisse.

#### Poids de conversion à 3 et 4 ans

Avec le coupon initial de **4 %** et le calendrier à deux dates, le modèle ne déclenche aucune conversion à 3 ans. Le tableau donne les poids de conversion **à 4 ans**, arrondis au point de pourcentage.

| Volatilité de l’action | $q=0{,}8$ | $q=1$ | $q=1{,}2$ |
|---:|---:|---:|---:|
| 15 % | 29 % | 57 % | 82 % |
| 20 % | 29 % | 51 % | 73 % |
| 30 % | 32 % | 43 % | 60 % |

Les pourcentages sont des **poids risque-neutres rapportés à l’ensemble des scénarios initiaux**. Comme l’action ne verse pas de dividende, attendre jusqu’à 4 ans permet de conserver le prochain coupon et le droit de convertir. À $q=1$, le poids de conversion diminue avec la volatilité, alors que le prix augmente. Les scénarios de forte hausse peuvent rendre la conversion plus avantageuse même si elle est moins fréquente.

#### Coupon de la classique équivalent au prix de la convertible

À **20 % de volatilité**, quel coupon annuel la **classique** devrait-elle verser pour avoir le même prix aujourd’hui que la **convertible à 4 %** ?

| Calendrier de conversion | $q=0{,}8$ | $q=1$ | $q=1{,}2$ |
|---|---:|---:|---:|
| 3 ans seulement | 5,42 % | 7,74 % | 10,99 % |
| 3 et 4 ans | 6,02 % | 8,57 % | 11,90 % |

Avec $q=1$ et deux dates de conversion, la classique doit verser **8,57 %**, soit **4,57 points de pourcentage de plus** que 4 %, pour égaler le prix de la convertible. Ce supplément de coupon compense l’absence du droit de conversion.

## Périmètre du modèle

- Les modèles écartent le risque de défaut et comparent les trois clauses sur la même courbe initiale.
- L’interpolation est linéaire en taux zéro continus. Avant un an, le taux à un an est prolongé.
- Le CRR utilise des forwards déterministes et une action sans dividende. Les conversions sont limitées aux dates indiquées dans chaque scénario.
- Les poids d’exercice sont risque-neutres. Les courbes de portefeuille incluent les coupons réinvestis et partent de prix différents ; elles ne constituent pas une comparaison à mise initiale identique.
