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
    font-size: 27px;
    line-height: 1.32;
    color: #1c2b36;
    background: #fdfcfa;
    padding: 42px 60px;
  }
  h1 { color: #174a6e; font-size: 44px; line-height: 1.15; margin-bottom: 0.4em; }
  h2 {
    color: #174a6e; font-size: 38px; line-height: 1.15;
    border-bottom: 4px solid #b3542e; padding-bottom: 0.16em; margin-bottom: 0.5em;
  }
  strong { color: #174a6e; }
  .accent { color: #b3542e; font-weight: 700; }
  .grand { font-size: 34px; line-height: 1.4; }
  .centre { text-align: center; }
  .petit { font-size: 23px; }
  .plan { display: flex; gap: 18px; margin-top: 0.8em; }
  .plan div {
    flex: 1; background: #eaf1f6; border-top: 6px solid #174a6e;
    padding: 18px 14px; text-align: center; font-weight: 700; color: #174a6e;
  }
  .chiffres { display: flex; gap: 18px; margin-top: 0.55em; }
  .chiffres div {
    flex: 1; background: #f7ece5; border-top: 6px solid #b3542e;
    padding: 14px; text-align: center; font-size: 23px;
  }
  .chiffres b { display: block; font-size: 37px; color: #b3542e; }
  .deux { display: flex; gap: 34px; }
  .deux > div { flex: 1; }
  img { display: block; margin: 0 auto; }
  footer { color: #6b7a85; font-size: 16px; }
  section::after { color: #6b7a85; font-size: 18px; }
  /* Page de garde */
  section.garde { padding: 30px 56px; text-align: center; }
  .logos {
    display: flex; justify-content: space-between; align-items: flex-start;
    margin-bottom: 6px;
  }
  .logos img { height: 118px; width: auto; margin: 0; }
  .republique { font-size: 21px; letter-spacing: 2px; color: #40525f; margin: 0; }
  .ministere { font-size: 19px; color: #40525f; margin: 2px 0 10px 0; }
  .institution { font-size: 25px; font-weight: 700; color: #174a6e; margin: 0; line-height: 1.3; }
  .ecole { font-size: 23px; color: #b3542e; font-weight: 700; margin: 2px 0 0 0; }
  .filet { border: none; border-top: 3px solid #b3542e; width: 62%; margin: 16px auto; }
  section.garde h1 { font-size: 47px; margin: 0.15em 0 0.1em 0; }
  .soustitre { font-size: 29px; color: #40525f; margin: 0 0 18px 0; }
  .auteur { font-size: 29px; margin: 0; }
  .encadrant { font-size: 25px; margin: 8px 0 0 0; }
  .date { font-size: 23px; color: #40525f; margin: 14px 0 0 0; }
footer: "Régression circulaire avec point de rupture — Judicaël Karol DOBOEVI"
---

<!-- _class: garde -->
<!-- _paginate: false -->
<!-- _footer: "" -->

<div class="logos">
<img src="unstim.png" alt="Logo UNSTIM">
<img src="ensgmm.png" alt="Logo ENSGMM">
</div>

<p class="republique">RÉPUBLIQUE DU BÉNIN</p>
<p class="ministere">Ministère de l'Enseignement Supérieur et de la Recherche Scientifique</p>
<p class="institution">Université Nationale des Sciences, Technologies,<br>Ingénierie et Mathématiques (UNSTIM)</p>
<p class="ecole">École Nationale Supérieure de Génie Mathématique et Modélisation (ENSGMM)</p>

<hr class="filet">

# Régression circulaire avec point de rupture

<p class="soustitre">Étude de faisabilité et résultats — projet de recherche</p>

<p class="auteur">Présenté par <strong>Judicaël Karol DOBOEVI</strong></p>
<p class="encadrant">Encadré par le <strong>Dr Nicodème ATCHADÉ</strong></p>
<p class="date">ENSGMM — UNSTIM, Abomey · 17 décembre 2026</p>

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

<p class="petit centre">Un seul écart méthodologique fort, traité de bout en bout : estimation, précision et test d'existence du point de rupture τ.</p>

<!--
Voici ma question de recherche en une phrase. On a des couples temps et direction. On cherche le moment où la direction typique change de rythme : c'est le point de rupture, noté tau. Mais trouver un nombre ne suffit pas : il faut aussi sa précision, et un test qui dit si la rupture existe vraiment. Je suis l'ordre que vous m'avez indiqué : théorie, simulations, application sur données réelles, puis package R, en me concentrant sur un seul écart méthodologique fort.
-->

---

## Pourquoi « circulaire » ? La loi de von Mises

- Une direction est un **angle** : $359^\circ$ et $1^\circ$ sont voisins sur le cercle.
- La moyenne naïve $(359+1)/2 = 180^\circ$ donne le sud : **fausse**.
- $\mu$ : la **direction typique**, le centre du nuage ; $\kappa$ : la **concentration**, à quel point les jours se ressemblent.

$$f(y\,;\,\mu,\kappa)=\frac{\exp\big[\kappa\cos(y-\mu)\big]}{2\pi I_0(\kappa)},\qquad y\in[0,2\pi)$$

<p class="petit centre">κ grand : directions serrées autour de μ · κ → 0 : directions presque uniformes, μ perd son sens.</p>

<!--
D'abord, pourquoi circulaire ? Parce que notre réponse n'est pas un nombre ordinaire, c'est un angle. 359 degrés et 1 degré sont presque la même direction, le nord. Mais si on fait la moyenne comme à l'école, on obtient 180 degrés, le sud : complètement faux. Il faut donc une statistique adaptée au cercle. On décrit les directions par deux choses : mu, la direction typique, le centre autour duquel les observations se regroupent ; et kappa, la concentration, qui dit si les jours se ressemblent ou si le vent vient de partout. La loi de von Mises, dont voici la densité, décrit cette dispersion autour de mu, comme la courbe en cloche pour les données ordinaires. Quand kappa tend vers zéro, les directions deviennent uniformes et mu ne veut presque plus rien dire : c'est le régime faible, important pour la suite.
-->

---

## Le modèle compact

$$\mu(t)=\mu_0+2\arctan\big[\underbrace{\beta_1 t+\beta_2\max(t-\tau,0)}_{\eta(t)}\big],
\qquad y_i\sim\text{von Mises}\big(\mu(t_i),\kappa\big)$$

**Cinq paramètres à estimer :** $\mu_0$, $\beta_1$, $\beta_2$, $\tau$, $\kappa$

- $\beta_1$ : pente de $\eta$ avant $\tau$ ; $\beta_1+\beta_2$ : pente de $\eta$ après.
- $\tau$ : le moment où la pente change, **sans saut** ; lien $2\arctan$ de Fisher et Lee.

![Schéma du modèle h:235](figures/fig_modele.png)

<!--
Voici le modèle. Mu de t, la direction typique au temps t, s'écrit mu zéro plus deux arctan de bêta un t plus bêta deux fois max de t moins tau et zéro. En langage simple : avant tau, la direction typique évolue à un rythme, bêta un ; après tau, elle évolue à un autre rythme, bêta un plus bêta deux. La courbe ne saute pas, c'est sa pente qui change, comme une route qui devient soudain plus raide : c'est la rupture continue, on la voit sur la figure à gauche. À droite, on voit le rôle de kappa : observations dispersées contre concentrées autour de la flèche mu. Le lien deux arctan de Fisher et Lee sert d'adaptateur : il transforme un nombre réel en angle valable. On remplace cette expression de mu de t dans la loi de von Mises, et on obtient un seul modèle compact, avec cinq paramètres à déterminer à partir des données : mu zéro, bêta un, bêta deux, tau et kappa.
-->

---

## Identifiabilité et atténuation par l'arctan

<div class="deux">
<div>

**Quand $\tau$ disparaît :**

- $\beta_2=0$ : plus de rupture, $\tau$ n'existe plus dans le modèle ;
- $\kappa=0$ : plus de direction typique, $\mu$ disparaît ;
- $\tau$ au bord ou hors de l'intervalle : le terme de rupture s'annule ou se confond avec la pente ;
- $\mu_0$ est défini modulo $2\pi$.

</div>
<div>

**Pentes de $\eta$ contre pentes de $\mu$ :**

$$\mu'(t)=\frac{2\eta'(t)}{1+\eta(t)^2}$$

Saut de dérivée en $\tau$ :

$$\Delta\mu'(\tau)=\frac{2\beta_2}{1+\beta_1^2\tau^2}$$

Si $|\eta(\tau)|$ est grand, l'arctan **aplatit** la rupture : $\tau$ devient difficile à localiser.

</div>
</div>

<!--
Deux subtilités théoriques. D'abord l'identifiabilité : si bêta deux vaut zéro, il n'y a pas de rupture et tau disparaît du modèle ; si kappa vaut zéro, les directions sont uniformes et la direction typique disparaît ; si tau est au bord de l'intervalle, le terme de rupture s'annule ou se confond avec la pente ordinaire. Ensuite, l'atténuation par l'arctan : bêta un et bêta un plus bêta deux sont les pentes de êta, l'argument de l'arctan, pas directement celles de mu. La dérivée de mu vaut deux êta prime sur un plus êta au carré. Donc si la rupture arrive quand êta est déjà grand, près du plafond de l'arctan, le changement de pente se voit peu sur mu, et tau devient difficile à localiser. C'est une difficulté propre au modèle circulaire, absente en régression ordinaire.
-->

---

## La lacune identifiée et le problème de Davies

Chaque ingrédient existe séparément : régression circulaire **sans** rupture ; ruptures d'angles **sans covariable** ; ruptures en régression **ordinaire**.

<span class="accent">La combinaison complète n'a pas été traitée :</span> réponse de von Mises + covariable + rupture continue inconnue + inférence sur $\tau$.

$$H_0:\ \beta_2=0\ \ (\tau\ \text{non identifiable})
\qquad\text{contre}\qquad
H_1:\ \beta_2\ne 0$$

<p class="petit centre">Sous H₀, τ disparaît : le rapport de vraisemblance ne suit pas la loi du χ² habituelle.</p>

<!--
L'état de l'art montre que chaque ingrédient existe séparément. La régression circulaire sans rupture existe. La détection de ruptures dans des suites d'angles sans covariable existe. La théorie des ruptures en régression ordinaire existe. Mais la combinaison complète, réponse de von Mises, covariable, rupture continue inconnue et inférence complète sur tau, n'a pas été traitée : c'est l'écart méthodologique de ce projet de recherche, formulé étroitement, en régression. Le nœud théorique, c'est le problème de Davies : sous l'hypothèse nulle H zéro, bêta deux vaut zéro, et alors tau disparaît du modèle, on ne peut même pas le définir. Le rapport de vraisemblance ne suit donc pas la loi du khi-deux habituelle, et le test d'existence demande un traitement spécifique, ici par bootstrap.
-->

---

## Estimation : vraisemblance profilée

1. **Grille de candidats** pour $\tau$ ; pour chaque $\tau$ figé, on optimise $\mu_0$, $\beta_1$, $\beta_2$, $\kappa$.
2. Vraisemblance profilée : $\ell_p(\tau)=\max_{\mu_0,\beta_1,\beta_2,\kappa}\ell(\mu_0,\beta_1,\beta_2,\tau,\kappa)$.
3. $\hat\tau=\arg\max_\tau \ell_p(\tau)$ : le sommet de la courbe.
4. **Intervalle profilé** à 95 % :

$$\big\{\tau:\ 2\big[\ell_p(\hat\tau)-\ell_p(\tau)\big]\le 3{,}841\big\}$$

<p class="petit centre">Courbe pointue → τ bien localisé · Courbe plate → τ mal identifié</p>

<!--
Comment estime-t-on les paramètres ? Par le maximum de vraisemblance profilé. Concrètement, on place une grille de valeurs candidates pour tau. Pour chaque tau candidat, on le fige, et on optimise les autres paramètres pour rendre les directions observées les plus probables : c'est le profilage, et la formule donne la vraisemblance profilée. On obtient une courbe en fonction de tau, et son sommet donne notre estimation, tau chapeau. La forme de la courbe donne aussi l'intervalle de confiance : tous les tau dont deux fois la chute de log-vraisemblance reste sous 3,841, le seuil du khi-deux à un degré de liberté, forment l'intervalle profilé. Si la courbe est pointue, tau est bien localisé ; si elle est plate, tau est mal identifié. La grille évite de se coincer sur une mauvaise bosse de la vraisemblance.
-->

---

## Le cadre théorique de l'inférence sur $\tau$

- **Consistance** : quand $n$ grandit, $\hat\tau$ finit par se coller à la vraie valeur $\tau_0$.
- **Vitesse** : rupture continue régulière, erreur en $O_p(n^{-1/2})$ ; saut fixe, erreur en $O_p(n^{-1})$.
- **Loi limite** : dans le cas régulier ($\beta_2\ne0$, $\kappa>0$, $\tau$ intérieur), normalité asymptotique de $\sqrt{n}\,(\hat\tau-\tau_0)$.
- **Information de Fisher** pour $\mu$ : $\kappa A(\kappa)$, avec $A(\kappa)=I_1(\kappa)/I_0(\kappa)$ ; information pour $\tau$ proportionnelle à $\beta_2^2\,\kappa A(\kappa)$.

<p class="petit centre">Régimes faibles : petit β₂ ou petit κ ⇒ l'information sur τ s'effondre.</p>

<!--
L'inférence sur tau pose trois questions. La consistance : quand le nombre de données grandit, l'estimation finit-elle par se coller à la vraie valeur ? La vitesse : à quelle allure l'erreur diminue-t-elle ? Pour une rupture continue régulière, elle est en un sur racine de n ; pour un saut brutal, plus rapide, en un sur n, parce qu'un saut est plus facile à localiser. La loi limite : quelle est la forme du hasard restant ? Dans le cas régulier, bêta deux non nul, kappa strictement positif, tau intérieur, c'est une loi normale, qui permet de construire l'intervalle de confiance. Le moteur de tout cela, c'est l'information de Fisher : pour mu, elle vaut kappa fois A de kappa, et pour tau, elle est proportionnelle à bêta deux au carré fois kappa A de kappa. Donc une rupture faible ou des directions très dispersées font s'effondrer l'information sur tau : ce sont les régimes faibles, au cœur du volet théorique.
-->

---

## Simulations : le dispositif

- Données fabriquées avec $\tau_0=0{,}5$ connu, **1 000 répétitions** par configuration.
- $n\in\{100,200,400,800\}$, $\beta_2\in\{2,4\}$, $\kappa=5$ ; plus $\kappa\in\{1,2\}$ à $n=400$, $\beta_2=4$.
- Estimateur étudié avec $\beta_1=0$, cas le plus favorable à la visibilité angulaire de la rupture.
- Test d'existence par **bootstrap** : niveau à $n=200$, puissances à $\beta_2\in\{1,2,4\}$.

<div class="grand centre">

Question : la méthode retrouve-t-elle la vérité, et à quelle précision ?

</div>

<!--
Avant le vrai vent, on vérifie la méthode sur des données fabriquées où l'on connaît la vérité : on décide que tau vaut 0,5, on génère des angles avec du hasard selon la loi de von Mises, et on demande à la méthode de retrouver tau, mille fois par configuration. On fait varier la taille d'échantillon de 100 à 800, la force de la rupture bêta deux égale 2 ou 4, et la concentration kappa, principalement 5, avec des cas plus dispersés kappa égal 1 et 2. L'estimateur est étudié avec bêta un égal zéro, le cas le plus favorable pour la visibilité de la rupture. Le test d'existence est évalué par bootstrap, en niveau et en puissance.
-->

---

## Simulations : résultats

![Résultats de simulation h:300](figures/fig_simulations.png)

<div class="chiffres">
<div><b>0,926–0,942</b>couverture à κ = 5</div>
<div><b>0,905</b>couverture à κ = 1</div>
<div><b>n⁻¹ᐟ²</b>vitesse compatible</div>
</div>

<!--
Voici les résultats. À gauche, l'erreur d'estimation de tau diminue quand la taille d'échantillon augmente, et elle est plus petite quand la rupture est plus forte : c'est le comportement attendu d'un bon estimateur, avec une pente en log-log compatible avec la vitesse en un sur racine de n, la droite pointillée. À droite, la couverture des intervalles profilés reste légèrement sous le niveau nominal de 95 pour cent : entre 0,926 et 0,942 à kappa égal 5, et 0,905 quand kappa tombe à 1, donc quand les directions sont très dispersées. C'est une sous-couverture systématique, un résultat en soi, cohérent avec la théorie des régimes faibles, et elle motive le travail théorique sur les intervalles.
-->

---

## Test d'existence, comparaison de modèles, cas du saut

<div class="deux">
<div>

**Test bootstrap de $H_0:\beta_2=0$**

- niveau empirique **0,04** au seuil de 5 %, **0,06** au seuil de 10 % ;
- puissance **0,95** dès $\beta_2=1$, **1,00** à $\beta_2\in\{2,4\}$.

**Cas du saut** (vraie rupture brutale) :

- $\hat\tau$ exact dans **59,4 %** des cas à $n=100$ ;
- **98,6 %** à $n=400$.

</div>
<div>

**Comparaison BIC**

- **M0** : pas de rupture, 3 paramètres ;
- **M1** : rupture continue, 5 paramètres ;
- **M2** : deux régimes, 5 paramètres.

M1 choisi à **100 %** sous rupture continue, M2 à **100 %** sous deux régimes, M0 à 87,7–94,0 % sous $H_0$.

</div>
</div>

<!--
Trois résultats. D'abord le test d'existence par bootstrap : il tient son niveau malgré le problème de Davies, 0,04 au seuil de 5 pour cent, et sa puissance atteint 0,95 dès bêta deux égal 1, puis 1,00 pour les ruptures plus fortes. Ensuite la comparaison de modèles par le critère BIC : M zéro sans rupture, M un notre rupture continue, M deux deux régimes distincts. Le BIC choisit le bon modèle : M un à 100 pour cent quand la vérité est une rupture continue, M deux à 100 pour cent quand la vérité est deux régimes. Enfin, le cas où la vraie rupture est un saut brutal : notre modèle continu localise quand même le saut, exactement dans 59,4 pour cent des cas à n égal 100 et 98,6 pour cent à n égal 400, la précision apparente étant gonflée par la grille de recherche.
-->

---

## Application : données et convention

- Réanalyses **ERA5** horaires, **1981–2025**, vent à 10 m ($u_{10}$, $v_{10}$).
- Direction « d'où vient le vent », degrés dans le sens horaire depuis le nord : $\theta=\operatorname{arctan2}(-u_{10},-v_{10})\bmod 2\pi$.
- Chaque journée : **moyenne circulaire des 24 directions horaires**, notre $y$ du jour, avec la longueur résultante intra-journalière comme mesure de cohérence.
- **Saison sèche** : harmattan de nord-est · **Saison des pluies** : mousson atlantique de sud-ouest.
- Deux sites : **Cotonou** sur le littoral, **Parakou** dans l'intérieur.

<!--
Passons à l'application. Les données sont les réanalyses ERA5 horaires, de 1981 à 2025, le vent à dix mètres. La direction est celle d'où vient le vent, en degrés dans le sens horaire depuis le nord, calculée par l'arctan2 de moins u et moins v. Chaque journée, les 24 directions horaires sont résumées en une direction journalière par moyenne circulaire : c'est notre y du jour, et la longueur résultante intra-journalière mesure la cohérence des directions dans la journée. Le phénomène : en saison sèche, l'harmattan souffle du nord-est, sec et poussiéreux ; en saison des pluies, la mousson atlantique souffle du sud-ouest. On regarde deux sites contrastés : Cotonou sur le littoral, et Parakou dans l'intérieur du pays.
-->

---

## Cotonou : pas de bascule dominante

- Sur le littoral, l'harmattan est **épisodique**.
- **7,1 %** de jours de nord-est en janvier au point retenu ($6{,}25^\circ$ N ; $2{,}5^\circ$ E) ; maximum de la boîte d'extraction : **10,7 %** en janvier.
- 1 à 3 % en février, moins de 0,05 % en juillet–août.
- Le vent reste dominé par l'océan toute l'année.

<div class="grand centre">

<span class="accent">Aucune bascule saisonnière dominante</span> de la direction moyenne sur le littoral.

</div>

<!--
À Cotonou, le résultat est négatif, et c'est un résultat en soi. Sur le littoral, l'harmattan n'arrive qu'épisodiquement : 7,1 pour cent de jours de nord-est en janvier au point de grille retenu, au maximum 10,7 pour cent dans toute la boîte d'extraction, 1 à 3 pour cent en février, et moins de 0,05 pour cent en juillet-août. Le vent reste dominé par l'océan toute l'année. Il n'y a donc pas de bascule saisonnière dominante de la direction moyenne sur le littoral : la méthode dit où le phénomène n'est pas, ce qui est aussi une information de faisabilité, et elle oriente l'application vers l'intérieur du pays.
-->

---

## Parakou : une bascule nette et datée

![Climatologie de Parakou h:295](figures/fig_parakou.png)

- **75°** en décembre–février, harmattan ; **210°** en juillet–août, mousson atlantique.
- Rupture continue retenue **24 années sur 45** en fenêtre janvier–avril ; $\hat\tau$ moyen au **jour 51**.
- Deux régimes retenus **45 années sur 45** sur le cycle complet ; saison de mousson d'environ **274 jours**.

<!--
À Parakou, dans l'intérieur, le contraste est franc, on le voit sur la figure : la direction moyenne vaut environ 75 degrés en décembre-février, l'harmattan de nord-est, puis elle grimpe fin février, et elle atteint environ 210 degrés en juillet-août, la mousson atlantique de sud-ouest. En fenêtre janvier-avril, la rupture continue M un est retenue 24 années sur 45, et le tau moyen tombe au jour 51, fin février, là où la courbe change de rythme, au trait vertical. Sur le cycle annuel complet, le modèle à deux régimes est retenu chaque année, 45 sur 45, avec une saison de mousson d'environ 274 jours. Les deux modèles racontent la même bascule, à deux échelles : le changement de pente au retrait de l'harmattan, et l'alternance des deux régimes sur l'année.
-->

---

## Interprétation : retrait de l'harmattan, pas début des pluies

- $\hat\tau$ au **jour 51, fin février** : le **retrait de l'harmattan**, changement de régime de direction.
- Début moyen de la saison des pluies à Parakou : **fin avril** (Djossou et al.) ; onset régional de la mousson : **fin juin** (Sultan et Janicot).
- La rupture de direction **précède** donc les pluies de deux à quatre mois : ce n'est pas l'installation de la mousson.
- Directions des arcs : harmattan $\approx 69{,}5^\circ$, mousson $\approx 195{,}7^\circ$ ; aucune tendance établie sur 1981–2025.

<!--
Point d'interprétation important : le tau daté fin février n'est pas le début de la saison des pluies, qui arrive en moyenne fin avril à Parakou selon Djossou et ses coauteurs, ni l'onset régional de la mousson, fin juin selon Sultan et Janicot. C'est le retrait de l'harmattan, le changement de régime de direction, qui précède les pluies de deux à quatre mois. La méthode distingue donc proprement le signal de direction du signal de pluie, ce qui compte pour l'agriculture et la prévision. Sur le cycle complet, les directions moyennes des deux arcs valent environ 69,5 degrés pour l'harmattan et 195,7 degrés pour la mousson, sans tendance établie sur la période.
-->

---

## Package R, contribution et conclusion

**Le livrable logiciel à construire :** l'équivalent circulaire du package R `segmented` — estimation de $\tau$, intervalle profilé, test d'existence.

**La contribution scientifique, en quatre points :**

1. **Méthodologique** : première inférence complète sur $\tau$ en régression circulaire de von Mises.
2. **Théorique** : atténuation par l'arctan, identifiabilité et régime de faible concentration $\kappa$.
3. **Logicielle** : un package R qui rend la méthode utilisable par d'autres.
4. **Empirique** : bascule des vents datée à Parakou, absence montrée à Cotonou.

<div class="grand centre">

**Merci. Je réponds à vos questions.**

</div>

<!--
Pour conclure : le livrable logiciel à construire dans le projet de recherche est un package R, l'équivalent circulaire du package segmented, qui permettra d'estimer tau, son intervalle profilé et le test d'existence sur des données angulaires. La contribution scientifique tient en quatre points. Méthodologique : la première inférence complète sur le point de rupture en régression circulaire de von Mises, estimation, précision et test. Théorique : la caractérisation de l'atténuation de la rupture par le lien arctan, des questions d'identifiabilité et du régime de faible concentration, quand kappa est petit et que l'information sur tau s'effondre. Logicielle : le package R, qui transforme le résultat en outil pour la communauté. Empirique : la bascule saisonnière des vents datée fin février à Parakou, et son absence établie empiriquement sur le littoral de Cotonou. La faisabilité est donc établie sur les trois plans : méthodologique, numérique et applicative. Merci Monsieur, je réponds à vos questions.
-->
