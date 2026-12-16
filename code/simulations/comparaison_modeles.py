"""Pilote : quel modèle ajuste une bascule saisonnière ? M0 sans rupture, M1 rupture continue (fenêtre), M2 deux régimes (deux ruptures sur le cercle du temps)."""
import sys, os, json, numpy as np
from multiprocessing import Pool
from scipy.special import i0e, i1e
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rapide as r

DEUX_PI = 2 * np.pi
KG = np.linspace(0.01, 200, 40000)
AG = i1e(KG) / i0e(KG)


def kappa_depuis_rbar(rb):
    return np.interp(np.clip(rb, 1e-6, AG[-1] - 1e-9), AG, KG)


def ll_resultante(n, rtot):
    k = kappa_depuis_rbar(rtot / n)
    return k * rtot - n * np.log(DEUX_PI) - n * (np.log(i0e(k)) + k)


def ajuster_m2(y, t, pas=0.02):
    """Deux régimes : direction m1 pour t dans [a, b[, m2 sinon (le temps est périodique). Grille (a, b)."""
    n = len(y)
    cs = np.concatenate([[0], np.cumsum(np.cos(y))]); ss = np.concatenate([[0], np.sin(y).cumsum()[None, :][0]]) if False else np.concatenate([[0], np.cumsum(np.sin(y))])
    gr = np.arange(0.0, 1.0, pas)
    idx = np.searchsorted(t, gr)
    ct, st = cs[-1], ss[-1]
    meil = (-np.inf, None)
    for i in range(len(gr)):
        j = np.arange(i + 1, len(gr))
        if len(j) == 0:
            continue
        c1 = cs[idx[j]] - cs[idx[i]]; s1 = ss[idx[j]] - ss[idx[i]]
        c2, s2 = ct - c1, st - s1
        n1 = idx[j] - idx[i]; n2 = n - n1
        ok = (n1 >= 10) & (n2 >= 10)
        rt = np.hypot(c1, s1) + np.hypot(c2, s2)
        ll = np.where(ok, ll_resultante(n, rt), -np.inf)
        k = int(np.argmax(ll))
        if ll[k] > meil[0]:
            meil = (ll[k], (gr[i], gr[j[k]]))
    return meil


def une_rep(args):
    scen, n, graine = args
    gen = np.random.default_rng(graine)
    t = np.sort(gen.uniform(0, 1, n))
    if scen == "kink":
        mu = 0.8 + 2 * np.arctan(4 * np.maximum(t - 0.5, 0)); verite = None
    elif scen == "saut":
        mu = 0.8 + np.pi * (t > 0.5); verite = None
    elif scen == "deux_regimes":
        mu = np.where((t >= 0.35) & (t < 0.75), np.radians(225.), np.radians(45.)); verite = (0.35, 0.75)
    elif scen == "deux_regimes_lisses":
        s = lambda x: 1 / (1 + np.exp(-x / 0.02))
        w = s(t - 0.35) - s(t - 0.75)  # poids du regime B
        x = w * np.exp(1j * np.radians(225.)) + (1 - w) * np.exp(1j * np.radians(45.))
        mu = np.angle(x); verite = (0.35, 0.75)
    elif scen == "nul":
        mu = np.full(n, 0.8) + 0.0 * t; verite = None
    y = np.mod(gen.vonmises(mu, 4.0), DEUX_PI)
    m = np.arctan2(np.sin(y).mean(), np.cos(y).mean())
    ll0 = float(np.sum(np.log(1) + 4 * 0))  # place-holder
    # M0 : constante + tendance (3 parametres) via ajuster_h0
    x0, ll_m0 = r.ajuster_h0(y, t)
    f1 = r.ajuster_profil(y, t, np.linspace(0.15, 0.85, 29))
    ll_m1 = f1["ll"]
    ll_m2, ab = ajuster_m2(y, t)
    bic = {"M0": -2 * ll_m0 + 3 * np.log(n), "M1": -2 * ll_m1 + 5 * np.log(n), "M2": -2 * ll_m2 + 5 * np.log(n)}
    ch = min(bic, key=bic.get)
    err = None
    if verite is not None:
        a, b = ab
        err = float(min(abs(a - verite[0]) + abs(b - verite[1]), abs(a - verite[1]) + abs(b - verite[0])))
    return dict(choix=ch, err=err, dbic01=bic["M1"] - bic["M0"], dbic21=bic["M2"] - bic["M1"])


if __name__ == "__main__":
    R = int(sys.argv[2]); out = {}
    with Pool(2) as p:
        for scen in ("nul", "kink", "saut", "deux_regimes", "deux_regimes_lisses"):
            for n in (200, 400):
                o = p.map(une_rep, [(scen, n, 700000 + i + 1000 * n) for i in range(R)], chunksize=5)
                ch = [x["choix"] for x in o]; errs = [x["err"] for x in o if x["err"] is not None]
                d = {k: float(np.mean([c == k for c in ch])) for k in ("M0", "M1", "M2")}
                d["err_med_ruptures"] = float(np.median(errs)) if errs else None
                out[f"{scen}_n{n}"] = d; print(scen, n, d, flush=True)
                json.dump(out, open(sys.argv[1], "w"), indent=1)
