---
marp: true
theme: default
size: 16:9
paginate: true
math: katex
title: Régression circulaire avec point de rupture — étude de faisabilité et résultats
author: Judicaël Karol DOBOEVI
style: |
  section {
    font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
    font-size: 29px;
    line-height: 1.35;
    color: #1c2b36;
    background: #fdfcfa;
    padding: 48px 64px;
  }
  h1 {
    color: #174a6e;
    font-size: 46px;
    line-height: 1.15;
    margin-bottom: 0.45em;
  }
  h2 {
    color: #174a6e;
    font-size: 40px;
    line-height: 1.15;
    border-bottom: 4px solid #b3542e;
    padding-bottom: 0.18em;
    margin-bottom: 0.55em;
  }
  strong { color: #174a6e; }
  .accent { color: #b3542e; font-weight: 700; }
  .grand { font-size: 36px; line-height: 1.4; }
  .centre { text-align: center; }
  .plan {
    display: flex;
    gap: 18px;
    margin-top: 0.8em;
  }
  .plan div {
    flex: 1;
    background: #eaf1f6;
    border-top: 6px solid #174a6e;
    padding: 18px 14px;
    text-align: center;
    font-weight: 700;
    color: #174a6e;
  }
  .chiffres {
    display: flex;
    gap: 20px;
    margin-top: 0.6em;
  }
  .chiffres div {
    flex: 1;
    background: #f7ece5;
    border-top: 6px solid #b3542e;
    padding: 16px;
    text-align: center;
  }
  .chiffres b {
    display: block;
    font-size: 40px;
    color: #b3542e;
  }
  img { display: block; margin: 0 auto; }
  footer { color: #6b7a85; font-size: 17px; }
  section::after { color: #6b7a85; font-size: 18px; }
footer: "Régression circulaire avec point de rupture — Judicaël Karol DOBOEVI"
---

<!-- _paginate: false -->
<!-- _footer: "" -->

# Régression circulaire avec point de rupture

## Étude de faisabilité et résultats

**Judicaël Karol DOBOEVI**
ENSGMM, UNSTIM, Abomey (Bénin)

Encadré par le **Dr Nicodème ATCHADÉ**

17 décembre 2026

<!--
Bonjour Monsieur. Je vous présente l'étude de faisabilité de mon projet de recherche : la régression circulaire avec point de rupture. L'idée centrale est de dater un changement de régime dans des données de direction, de dire avec quelle précision on le date, et de tester s'il existe vraiment. Je l'ai appliquée à la direction du vent au Bénin.
-->

---

## La question en une phrase

<div class="grand">

**À quel moment la direction typique change-t-elle de rythme, avec quelle précision peut-on le dater, et ce changement est-il réel ?**

</div>

<div class="plan">
<div>1. Théorie</div>
<div>2. Simulations</div>
<div>3. Application</div>
<div>4. Package R</div>
</div>

<!--
Voici ma question de recherche en une phrase. On a des couples temps et direction. On cherche le moment où la direction typique change de rythme : c'est le point de rupture, noté tau. Mais trouver un nombre ne suffit pas : il faut aussi sa précision, et un test qui dit si la rupture existe vraiment. Je suis l'ordre que vous m'avez indiqué : théorie, simulations, application sur données réelles, puis package R.
-->

---

## Pourquoi « circulaire » ?

- Une direction est un **angle** : $359^\circ$ et $1^\circ$ sont voisins sur le cercle.
- La moyenne naïve $(359+1)/2 = 180^\circ$ donne le sud : **fausse**.
- On résume les directions par :
  - $\mu$ : la **direction typique**, le centre du nuage ;
  - $\kappa$ : la **concentration**, à quel point les jours se ressemblent.
- La **loi de von Mises** décrit la dispersion des directions autour de $\mu$.

<!--
D'abord, pourquoi circulaire ? Parce que notre réponse n'est pas un nombre ordinaire, c'est un angle. 359 degrés et 1 degré sont presque la même direction, le nord. Mais si on fait la moyenne comme à l'école, on obtient 180 degrés, le sud : complètement faux. Il faut donc une statistique adaptée au cercle. On décrit les directions par deux choses : mu, la direction typique, le centre autour duquel les observations se regroupent ; et kappa, la concentration, qui dit si les jours se ressemblent ou si le vent vient de partout. La loi de von Mises, c'est la formule qui décrit cette dispersion autour de mu, comme la courbe en cloche pour les données ordinaires.
-->

---

## Le modèle compact

$$\mu(t)=\mu_0+2\arctan\big[\beta_1 t+\beta_2\max(t-\tau,0)\big]$$

**Cinq paramètres à estimer :** $\mu_0$, $\beta_1$, $\beta_2$, $\tau$, $\kappa$

- $\beta_1$ : pente avant la rupture ; $\beta_1+\beta_2$ : pente après.
- $\tau$ : le moment où la pente change, **sans saut**.
- Le lien $2\arctan$ de Fisher et Lee transforme la droite en angle.

![Schéma du modèle h:250](figures/fig_modele.png)

<!--
Voici le modèle. Mu de t, la direction typique au temps t, s'écrit mu zéro plus deux arctan de bêta un t plus bêta deux fois max de t moins tau et zéro. En langage simple : avant tau, la direction typique évolue à un rythme, bêta un ; après tau, elle évolue à un autre rythme, bêta un plus bêta deux. La courbe ne saute pas, c'est sa pente qui change, comme une route qui devient soudain plus raide : c'est la rupture continue, on la voit sur la figure à gauche. À droite, on voit le rôle de kappa : observations dispersées contre concentrées autour de la flèche mu. Le lien deux arctan de Fisher et Lee sert d'adaptateur : il transforme un nombre réel en angle valable. On remplace cette expression de mu de t dans la loi de von Mises, et on obtient un seul modèle compact, avec cinq paramètres à déterminer à partir des données : mu zéro, bêta un, bêta deux, tau et kappa.
-->

---

## La lacune identifiée

Chaque ingrédient existe séparément :

- régression circulaire **sans** rupture ;
- ruptures dans des suites d'angles **sans covariable** ;
- ruptures en régression **ordinaire**, réponse non circulaire.

<span class="accent">La combinaison complète n'a pas été traitée :</span> réponse de von Mises + covariable + rupture continue inconnue + inférence sur $\tau$.

**Problème de Davies :** si $\beta_2=0$, alors $\tau$ disparaît du modèle.

<!--
L'état de l'art montre que chaque ingrédient existe séparément. La régression circulaire sans rupture existe. La détection de ruptures dans des suites d'angles sans covariable existe. La théorie des ruptures en régression ordinaire existe. Mais la combinaison complète, réponse de von Mises, covariable, rupture continue inconnue et inférence complète sur tau, n'a pas été traitée : c'est l'écart méthodologique de ce projet de recherche, formulé étroitement, en régression. Le nœud théorique, c'est le problème de Davies : sous l'hypothèse nulle, pas de rupture, bêta deux vaut zéro, et alors tau disparaît du modèle, on ne peut même pas le définir. C'est pour cela que le test d'existence ne suit pas la loi habituelle et demande un traitement spécifique.
-->

---

## Estimation : vraisemblance profilée

1. On place une **grille de candidats** pour $\tau$.
2. Pour chaque $\tau$ figé, on optimise $\mu_0$, $\beta_1$, $\beta_2$, $\kappa$.
3. On garde le $\tau$ qui **maximise la vraisemblance** : c'est $\hat\tau$.
4. Les $\tau$ presque aussi bons forment l'**intervalle profilé**.

<div class="grand centre">

Courbe pointue → $\tau$ bien localisé &nbsp;·&nbsp; Courbe plate → $\tau$ mal identifié

</div>

<!--
Comment estime-t-on les paramètres ? Par le maximum de vraisemblance profilé. Concrètement, on place une grille de valeurs candidates pour tau. Pour chaque tau candidat, on le fige, et on optimise les autres paramètres pour rendre les directions observées les plus probables : c'est le profilage. On obtient une courbe de vraisemblance en fonction de tau, et le sommet de cette courbe donne notre estimation, tau chapeau. La forme de la courbe donne aussi l'intervalle de confiance : tous les tau presque aussi bons que le meilleur forment l'intervalle profilé. Si la courbe est pointue, tau est bien localisé ; si elle est plate, tau est mal identifié. La grille évite de se coincer sur une mauvaise bosse de la vraisemblance.
-->

---

## Simulations : la méthode retrouve la vérité

- Données fabriquées avec $\tau$ connu, **1 000 répétitions** par configuration.
- L'erreur sur $\hat\tau$ **décroît avec $n$** et quand la rupture est plus forte.

![Résultats de simulation h:270](figures/fig_simulations.png)

<div class="chiffres">
<div><b>0,926–0,942</b>couverture à $\kappa=5$</div>
<div><b>0,04</b>niveau du test au seuil de 5 %</div>
<div><b>0,95</b>puissance dès $\beta_2=1$</div>
</div>

<!--
Avant le vrai vent, on vérifie la méthode sur des données fabriquées où l'on connaît la vérité : on décide que tau vaut 0,5, on génère des angles avec du hasard, et on demande à la méthode de retrouver tau, mille fois par configuration. À gauche de la figure, l'erreur d'estimation diminue quand la taille d'échantillon augmente, et elle est plus petite quand la rupture est plus forte : c'est le comportement attendu d'un bon estimateur, avec une vitesse compatible avec un sur racine de n. À droite, la couverture des intervalles profilés reste légèrement sous le niveau nominal de 95 pour cent, entre 0,926 et 0,942 : c'est une sous-couverture systématique, un résultat en soi, qui motive le travail théorique sur les intervalles. Le test d'existence par bootstrap, lui, tient son niveau : 0,04 au seuil de 5 pour cent, et sa puissance atteint 0,95 dès bêta deux égal 1.
-->

---

## Comparaison de modèles et cas du saut

- **M0** : pas de rupture.
- **M1** : rupture continue, notre modèle.
- **M2** : deux régimes, directions constantes par arc.

Le critère BIC choisit le bon modèle : **M1 à 100 %** sous rupture continue, **M2 à 100 %** sous deux régimes.

<div class="chiffres">
<div><b>59 %</b>$\hat\tau$ exact sous un saut, $n=100$</div>
<div><b>99 %</b>$\hat\tau$ exact sous un saut, $n=400$</div>
</div>

<!--
On compare ensuite trois explications concurrentes des mêmes données. M zéro : pas de rupture. M un : notre rupture continue. M deux : deux régimes distincts, avec une direction constante par période. Dans les simulations, le critère BIC choisit le bon modèle : M un à 100 pour cent quand la vérité est une rupture continue, M deux à 100 pour cent quand la vérité est deux régimes. On a aussi testé le cas où la vraie rupture est un saut brutal plutôt qu'un changement de pente : notre modèle continu localise quand même le saut, exactement dans 59 pour cent des cas à n égal 100 et 99 pour cent à n égal 400. La précision apparente est gonflée par la grille de recherche, je le signale en toute transparence.
-->

---

## Application : la direction du vent au Bénin

- Données **ERA5** horaires, **1981–2025**, résumées en directions journalières.
- **Saison sèche** : harmattan, vent de nord-est, sec et poussiéreux.
- **Saison des pluies** : mousson atlantique, vent de sud-ouest.
- Deux sites contrastés : **Cotonou**, sur le littoral ; **Parakou**, dans l'intérieur.

<div class="grand centre">

La bascule harmattan–mousson est-elle datable par $\tau$ ?

</div>

<!--
Passons à l'application. Les données sont les réanalyses ERA5 horaires, de 1981 à 2025 : chaque journée, les 24 directions horaires sont résumées en une direction journalière, notre y du jour. Le phénomène, vous le connaissez : en saison sèche, l'harmattan souffle du nord-est, sec et poussiéreux ; en saison des pluies, la mousson atlantique souffle du sud-ouest. La question est de savoir si la bascule entre les deux régimes est datable par notre point de rupture tau. On regarde deux sites contrastés : Cotonou sur le littoral, et Parakou dans l'intérieur du pays.
-->

---

## Cotonou : pas de bascule dominante

- Sur le littoral, l'harmattan est **épisodique**.
- Environ **7 % de jours de nord-est en janvier** au point retenu.
- Le vent reste dominé par l'océan toute l'année.

<div class="grand centre">

<span class="accent">Aucune bascule saisonnière dominante</span> de la direction moyenne sur le littoral.

</div>

<!--
À Cotonou, le résultat est négatif, et c'est un résultat en soi. Sur le littoral, l'harmattan n'arrive qu'épisodiquement : environ 7 pour cent de jours de nord-est en janvier au point de grille retenu, et encore moins les autres mois. Le vent reste dominé par l'océan toute l'année. Il n'y a donc pas de bascule saisonnière dominante de la direction moyenne sur le littoral : la méthode dit où le phénomène n'est pas, ce qui est aussi une information de faisabilité.
-->

---

## Parakou : une bascule nette et datée

![Climatologie de Parakou h:320](figures/fig_parakou.png)

- **75°** en décembre–février, harmattan ; **210°** en juillet–août, mousson atlantique.
- Rupture continue retenue **24 années sur 45** en fenêtre janvier–avril.
- $\hat\tau$ moyen au **jour 51, fin février** : le retrait de l'harmattan, distinct du début des pluies fin avril.

<!--
À Parakou, dans l'intérieur, le contraste est franc, on le voit sur la figure : la direction moyenne vaut environ 75 degrés en décembre-février, l'harmattan de nord-est, puis elle grimpe fin février, et elle atteint environ 210 degrés en juillet-août, la mousson atlantique de sud-ouest. La rupture continue est retenue 24 années sur 45 en fenêtre janvier-avril, et le tau moyen tombe au jour 51, fin février, là où la courbe change de rythme, au trait vertical. Point important : ce n'est pas le début de la saison des pluies, qui arrive fin avril à Parakou ; c'est le retrait de l'harmattan, le changement de régime de direction, qui précède les pluies. Sur le cycle annuel complet, le modèle à deux régimes est retenu chaque année.
-->

---

## Package R, contribution et conclusion

**Le livrable logiciel :** l'équivalent circulaire du package R `segmented`.

**La contribution scientifique, en quatre points :**

1. **Méthodologique** : première inférence complète sur $\tau$ en régression circulaire de von Mises.
2. **Théorique** : atténuation par l'arctan et régime de faible concentration $\kappa$.
3. **Logicielle** : un package R qui rend la méthode utilisable par d'autres.
4. **Empirique** : la bascule des vents datée à Parakou, son absence montrée à Cotonou.

<div class="grand centre">

**Merci. Je réponds à vos questions.**

</div>

<!--
Pour conclure : le livrable logiciel du projet de recherche est un package R, l'équivalent circulaire du package segmented, qui permettra d'estimer tau, son intervalle et le test d'existence sur des données angulaires. La contribution scientifique tient en quatre points. Méthodologique : la première inférence complète sur le point de rupture en régression circulaire de von Mises, estimation, précision et test. Théorique : la caractérisation de l'atténuation de la rupture par le lien arctan et du régime de faible concentration, quand kappa est petit et que l'information sur tau s'effondre. Logicielle : le package R, qui transforme le résultat en outil pour la communauté. Empirique : la bascule saisonnière des vents datée fin février à Parakou, et son absence démontrée sur le littoral de Cotonou. La faisabilité est donc établie sur les trois plans : méthodologique, numérique et applicative. Merci Monsieur, je réponds à vos questions.
-->
