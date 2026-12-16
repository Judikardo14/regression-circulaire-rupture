# Régression circulaire avec point de rupture inconnu

Projet de recherche de **Judicaël Karol DOBOEVI** (ENSGMM, UNSTIM, Abomey, Bénin), encadré par le **Dr Nicodème ATCHADÉ**.

## La question

On observe des couples $(t, y)$ : le temps $t$ et une direction $y$, par exemple la direction d’où vient le vent chaque jour. La direction typique $\mu(t)$ évolue avec le temps. À un instant inconnu $\tau$, son rythme d’évolution change : avant $\tau$, elle suit une pente ; après $\tau$, elle en suit une autre, sans saut.

Le projet cherche à :

1. estimer le point de rupture $\tau$ ;
2. quantifier la précision de cette estimation ;
3. tester si la rupture existe réellement ;
4. appliquer la méthode à la bascule saisonnière des vents au Bénin ;
5. préparer un package R, équivalent circulaire du package `segmented`.

## Le modèle compact

La direction observée suit une loi de von Mises, décrite par une direction typique $\mu$ et une concentration $\kappa$. Ici, $\mu$ n’est pas fixe : elle dépend du temps par le lien arctan de Fisher et Lee, avec rupture continue en $\tau$ :

$$
\mu(t) = \mu_0 + 2\arctan\left[\beta_1 t + \beta_2 \max(t-\tau, 0)\right].
$$

En remplaçant $\mu$ par $\mu(t)$ dans la loi de von Mises, on obtient un modèle compact à cinq paramètres :

- $\mu_0$ : niveau de départ de la direction typique ;
- $\beta_1$ : pente avant la rupture ;
- $\beta_2$ : changement de pente après la rupture ;
- $\tau$ : moment de la rupture ;
- $\kappa$ : concentration des directions observées autour de $\mu(t)$.

Si $\beta_2 = 0$, il n’y a pas de rupture et $\tau$ disparaît du modèle. C’est le problème de non-identifiabilité sous l’hypothèse nulle, associé au problème de Davies.

## Méthode

L’estimation repose sur le **maximum de vraisemblance profilé** :

1. on essaie une grille de valeurs candidates pour $\tau$ ;
2. pour chaque candidat, on optimise les autres paramètres ;
3. on retient le $\tau$ qui donne la plus grande vraisemblance profilée ;
4. la courbure du profil autour du maximum fournit un intervalle de confiance profilé.

L’existence de la rupture est testée par une procédure de type Davies, mise en œuvre par bootstrap paramétrique, car la loi usuelle du rapport de vraisemblance ne s’applique pas directement lorsque $\tau$ est non identifiable sous l’hypothèse nulle.

## Résultats clés

### Simulations

- L’erreur d’estimation de $\tau$ diminue lorsque la taille d’échantillon augmente et lorsque la rupture est plus forte.
- À $\kappa = 5$, la couverture empirique des intervalles profilés à 95 % se situe entre 0,926 et 0,942 selon la configuration : une légère sous-couverture, visible dans les résultats.
- Le test d’existence rejette dans 4 % des cas au seuil nominal de 5 % sous l’hypothèse nulle, avec une puissance de 0,95 dès $\beta_2 = 1$ dans le dispositif étudié.
- La comparaison de modèles par BIC distingue la rupture continue, l’absence de rupture et le modèle à deux régimes dans les scénarios simulés.

### Direction du vent au Bénin

Les données sont issues de la réanalyse ERA5, sur la période 1981–2025. Les directions horaires sont résumées chaque jour par leur moyenne circulaire.

- **Cotonou, sur le littoral** : l’harmattan est épisodique. Il n’y a pas de bascule saisonnière dominante de la direction moyenne.
- **Parakou, dans l’intérieur** : la bascule est nette. La direction moyenne vaut environ **75° en décembre–février**, pendant l’harmattan, et environ **210° en juillet–août**, pendant la mousson atlantique. En fenêtre janvier–avril, le point de rupture moyen est estimé au **jour 51**, fin février. Il marque le retrait de l’harmattan et le changement de régime de direction, distinct du début de la saison des pluies.

## Structure du dépôt

```text
.
├── document/       Étude de faisabilité en LaTeX et script des figures
├── presentation/   Présentation Marp
├── code/           Modèle, inférence, simulations, tests et préparation des données de vent
└── resultats/      Résultats agrégés des simulations et de l’application à Parakou
```

Les figures binaires ne sont pas versionnées. Elles se régénèrent avec `document/figures/make_figures.py`, qui écrit les PDF attendus par le document LaTeX et les PNG attendus par la présentation Marp. Les logos institutionnels `unstim.png` et `ensgmm.png` ne sont pas versionnés non plus : pour présenter, les placer à côté de `presentation.md`, dans le dossier `presentation/`.

## Reproduire les calculs

Installer les dépendances Python :

```bash
python -m pip install -r code/requirements.txt
```

Lancer les tests :

```bash
PYTHONPATH=code/src python -m pytest -q code/tests
```

Régénérer les figures :

```bash
python document/figures/make_figures.py
```

Compiler le document, après génération des figures :

```bash
cd document
pdflatex etude_faisabilite.tex
pdflatex etude_faisabilite.tex
```

Les scripts de simulation se trouvent dans `code/simulations/`. Les scripts de préparation et d’analyse du vent se trouvent dans `code/vent/`. Les fichiers ERA5 horaires bruts ne sont pas inclus dans le dépôt : ils doivent être téléchargés depuis le Copernicus Climate Data Store, puis traités avec les scripts fournis.

## Données et références ERA5

- Hersbach, H. et al. (2020). “The ERA5 global reanalysis.” *Quarterly Journal of the Royal Meteorological Society*. DOI : [10.1002/qj.3803](https://doi.org/10.1002/qj.3803).
- Copernicus Climate Change Service (2023). *ERA5 hourly data on single levels from 1940 to present*. DOI : [10.24381/cds.adbb2d47](https://doi.org/10.24381/cds.adbb2d47).

## Contribution visée

Le projet de recherche vise une inférence complète du point de rupture en régression circulaire de von Mises : estimation, vitesse de convergence, loi asymptotique, intervalle de confiance, test d’existence, simulations, application climatique et package R.
