"""Ajustement rapide (gradient analytique, démarrage à chaud) du modèle à rupture continue."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import i0e, i1e

DEUX_PI = 2 * np.pi


def _fct(theta, y, t, tau, avec_rupture):
    if avec_rupture:
        mu0, b1, b2, lk = theta
    else:
        mu0, b1, lk = theta
        b2 = 0.0
    lk = np.clip(lk, -8.0, 8.0)
    kappa = np.exp(lk)
    ramp = np.maximum(t - tau, 0.0)
    eta = b1 * t + b2 * ramp
    mu = mu0 + 2.0 * np.arctan(eta)
    c = np.cos(y - mu)
    n = len(y)
    ll = kappa * np.sum(c - 1.0) - n * np.log(DEUX_PI * i0e(kappa))
    dmu = kappa * np.sin(y - mu)
    deta = dmu * 2.0 / (1.0 + eta ** 2)
    g_mu0 = dmu.sum()
    g_b1 = (deta * t).sum()
    g_b2 = (deta * ramp).sum()
    g_k = (np.sum(c - 1.0) - n * (i1e(kappa) / i0e(kappa) - 1.0)) * kappa
    g = [g_mu0, g_b1, g_b2, g_k] if avec_rupture else [g_mu0, g_b1, g_k]
    return -ll, -np.array(g)


def _min(x0, y, t, tau, avec):
    r = minimize(_fct, x0, args=(y, t, tau, avec), jac=True, method="L-BFGS-B")
    return r.x, -r.fun


def ajuster_h0(y, t):
    m = np.arctan2(np.sin(y).mean(), np.cos(y).mean())
    meil = (None, -np.inf)
    for b1 in (-1.0, 0.0, 1.0):
        x, ll = _min([m, b1, np.log(2.0)], y, t, 0.5, False)
        if ll > meil[1]:
            meil = (x, ll)
    return meil


def ajuster_profil(y, t, grille):
    x0h, ll0 = ajuster_h0(y, t)
    prec = np.array([x0h[0], x0h[1], 0.0, x0h[2]])
    ll_prof = np.empty(len(grille))
    sols = []
    for k, tau in enumerate(grille):
        meil = (None, -np.inf)
        for dep in (prec, np.array([x0h[0], x0h[1], 0.0, x0h[2]]),
                    np.array([x0h[0], x0h[1], 3.0, x0h[2]]), np.array([x0h[0], x0h[1], -3.0, x0h[2]])):
            x, ll = _min(dep, y, t, tau, True)
            if ll > meil[1]:
                meil = (x, ll)
        ll_prof[k] = meil[1]
        prec = meil[0]
        sols.append(meil[0])
    k = int(np.argmax(ll_prof))
    s = sols[k]
    return dict(tau=grille[k], mu0=s[0] % DEUX_PI, b1=s[1], b2=s[2], kappa=float(np.exp(s[3])),
                ll=ll_prof[k], ll0=ll0, h0=x0h, lr=2 * (ll_prof[k] - ll0), ll_prof=ll_prof)


def simuler(n, mu0, b1, b2, tau, kappa, gen, saut=0.0):
    t = np.sort(gen.uniform(0, 1, n))
    mu = mu0 + 2 * np.arctan(b1 * t + b2 * np.maximum(t - tau, 0)) + saut * (t > tau)
    return t, np.mod(gen.vonmises(mu, kappa), DEUX_PI)


def profil_raffine(y, t, grosse=None, pas_fin=0.01, demi=0.1):
    """Grille grossière, puis grille fine autour du maximum. Renvoie dict + (grille, ll) fusionnés."""
    if grosse is None:
        grosse = np.linspace(0.15, 0.85, 13)
    f = ajuster_profil(y, t, grosse)
    c = f["tau"]
    fine = np.arange(max(0.1, c - demi), min(0.9, c + demi) + 1e-9, pas_fin)
    f2 = ajuster_profil(y, t, fine)
    grille = np.concatenate([grosse, fine]); ll = np.concatenate([f["ll_prof"], f2["ll_prof"]])
    o = np.argsort(grille); grille, ll = grille[o], ll[o]
    if f2["ll"] >= f["ll"]:
        f = f2
    f = dict(f); f["grille"] = grille; f["ll_prof"] = ll
    f["lr"] = 2 * (f["ll"] - f["ll0"])
    return f


def ic_profil(grille, ll, seuil=3.841):
    """IC de rapport de vraisemblance profilé : plage de tau où 2*(ll_max - ll) <= seuil (enveloppe)."""
    ok = grille[2 * (ll.max() - ll) <= seuil]
    return ok.min(), ok.max()
