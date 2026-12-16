"""Test d'existence de la rupture : statistique sup-LR sur tau, valeurs critiques par bootstrap paramétrique sous H0."""
import numpy as np
from .modele import ajuster_profil, ajuster_tau_fixe


def stat_sup_lr(y, t, grille=None):
    """sup_tau 2 * (ll(tau) - ll_H0). Renvoie (statistique, tau_chapeau, parametres_H0)."""
    p0, ll0 = ajuster_tau_fixe(y, t, 0.5, avec_rupture=False)
    tau_chapeau, _, ll_max, _, _ = ajuster_profil(y, t, grille)
    return max(0.0, 2.0 * (ll_max - ll0)), tau_chapeau, p0


def test_existence_bootstrap(y, t, B=200, grille=None, graine=0):
    """p-valeur par bootstrap paramétrique sous H0 (beta2 = 0), avec t conservés."""
    stat, tau_chapeau, p0 = stat_sup_lr(y, t, grille)
    gen = np.random.default_rng(graine)
    stats = np.empty(B)
    for b in range(B):
        # on garde les mêmes t : on retire les angles sous H0
        mu = p0["mu0"] + 2.0 * np.arctan(p0["beta1"] * t)
        yb = np.mod(gen.vonmises(mu, p0["kappa"]), 2 * np.pi)
        stats[b] = stat_sup_lr(yb, t, grille)[0]
    p_valeur = (1 + np.sum(stats >= stat)) / (B + 1)
    return dict(statistique=stat, tau_chapeau=tau_chapeau, p_valeur=p_valeur, stats_bootstrap=stats)
