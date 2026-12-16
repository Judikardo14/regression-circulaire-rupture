"""Régression circulaire avec une rupture continue (kink) : modèle de départ, à discuter.

Modèle (hypothèses de travail, NON validées par l'enseignant) :
    y_i ~ von Mises( mu(t_i), kappa ),   t_i dans [0, 1]
    mu(t) = mu0 + 2 * arctan( eta(t) ),  eta(t) = beta1 * t + beta2 * max(t - tau, 0)
Rupture continue en tau : la pente de eta change de beta1 à beta1 + beta2.
H0 (pas de rupture) : beta2 = 0, auquel cas tau n'est pas identifiable (problème de Davies).
Paramètres : mu0, beta1, beta2, tau, kappa.
"""
import numpy as np
from scipy.optimize import minimize
from scipy.special import i0e

DEUX_PI = 2 * np.pi


def direction_moyenne(t, mu0, beta1, beta2, tau):
    eta = beta1 * t + beta2 * np.maximum(t - tau, 0.0)
    return mu0 + 2.0 * np.arctan(eta)


def simuler(n, mu0, beta1, beta2, tau, kappa, graine=None):
    """Tire n couples (t, y) ; t uniforme sur [0, 1], y angle dans [0, 2 pi[."""
    gen = np.random.default_rng(graine)
    t = np.sort(gen.uniform(0.0, 1.0, n))
    mu = direction_moyenne(t, mu0, beta1, beta2, tau)
    y = np.mod(gen.vonmises(mu, kappa), DEUX_PI)
    return t, y


def log_vraisemblance(y, t, mu0, beta1, beta2, tau, kappa):
    mu = direction_moyenne(t, mu0, beta1, beta2, tau)
    return float(np.sum(kappa * (np.cos(y - mu) - 1.0) - np.log(DEUX_PI * i0e(kappa))))


def _moins_ll(theta, y, t, tau, avec_rupture):
    if avec_rupture:
        mu0, beta1, beta2, log_kappa = theta
    else:
        mu0, beta1, log_kappa = theta
        beta2 = 0.0
    kappa = np.exp(np.clip(log_kappa, -8.0, 8.0))
    return -log_vraisemblance(y, t, mu0, beta1, beta2, tau, kappa)


def ajuster_tau_fixe(y, t, tau, departs=None, avec_rupture=True):
    """Maximum de vraisemblance pour tau fixé. Renvoie (parametres, log-vraisemblance).
    parametres = dict(mu0, beta1, beta2, kappa)."""
    mu_depart = np.arctan2(np.sin(y).mean(), np.cos(y).mean())
    if departs is None:
        departs = [(mu_depart, b1, b2) for b1 in (-1.0, 0.0, 1.0) for b2 in (-2.0, 0.0, 2.0)]
    meilleur = (None, -np.inf)
    for mu0, b1, b2 in departs:
        x0 = [mu0, b1, b2, np.log(2.0)] if avec_rupture else [mu0, b1, np.log(2.0)]
        res = minimize(_moins_ll, x0, args=(y, t, tau, avec_rupture), method="Nelder-Mead",
                       options={"maxiter": 3000, "xatol": 1e-6, "fatol": 1e-9})
        if -res.fun > meilleur[1]:
            meilleur = (res.x, -res.fun)
        if not avec_rupture:
            break
    th, ll = meilleur
    if avec_rupture:
        p = dict(mu0=th[0] % DEUX_PI, beta1=th[1], beta2=th[2], kappa=float(np.exp(th[3])))
    else:
        p = dict(mu0=th[0] % DEUX_PI, beta1=th[1], beta2=0.0, kappa=float(np.exp(th[2])))
    return p, ll


def ajuster_profil(y, t, grille=None):
    """Vraisemblance profilée en tau sur une grille. Renvoie (tau_chapeau, parametres, ll_max, grille, ll_profil)."""
    if grille is None:
        grille = np.linspace(0.1, 0.9, 41)
    ll_profil = np.empty(len(grille))
    params = []
    for k, tau in enumerate(grille):
        p, ll = ajuster_tau_fixe(y, t, tau)
        ll_profil[k] = ll
        params.append(p)
    k_max = int(np.argmax(ll_profil))
    return grille[k_max], params[k_max], ll_profil[k_max], grille, ll_profil
