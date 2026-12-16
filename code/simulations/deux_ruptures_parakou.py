"""Deux ruptures par an (début et fin de l'harmattan) à Parakou : deux régimes sur le cercle du temps, contre un cycle lisse et contre l'absence de structure."""
import sys, os
import numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.special import i0e
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comparaison_modeles as cm

DP = 2 * np.pi


def ll_vm(y, mu, k):
    return float(np.sum(k * (np.cos(y - mu) - 1) - np.log(DP * i0e(k))))


def ajuster_lisse(y, t):
    """Cycle lisse sans rupture : mu = mu0 + 2 arctan(a cos 2pi t + b sin 2pi t)."""
    m = np.arctan2(np.sin(y).mean(), np.cos(y).mean())
    def f(th):
        mu0, a, b, lk = th
        mu = mu0 + 2 * np.arctan(a * np.cos(DP * t) + b * np.sin(DP * t))
        return -ll_vm(y, mu, np.exp(np.clip(lk, -6, 6)))
    best = (None, -np.inf)
    for a0, b0 in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for mu0 in (m, m + np.pi):
            r = minimize(f, [mu0, a0, b0, np.log(2)], method="Nelder-Mead", options={"maxiter": 2000, "xatol": 1e-5, "fatol": 1e-8})
            if -r.fun > best[1]:
                best = (r.x, -r.fun)
    return best


def m2_complet(y, t, pas=0.01):
    ll, (a, b) = cm.ajuster_m2(y, t, pas=pas)
    # moyennes des arcs
    dans = (t >= a) & (t < b)
    def mc(z): return np.degrees(np.mod(np.arctan2(np.sin(z).mean(), np.cos(z).mean()), DP))
    return ll, a, b, mc(y[dans]), mc(y[~dans])


d = pd.read_csv(sys.argv[1], parse_dates=["date"])
res = []
for an, p in d.groupby("annee"):
    p = p.sort_values("doy")
    if len(p) < 330:
        continue
    t = (p["doy"].values - 1) / 365.0
    y = np.mod(np.radians(p["dir_deg"].values), DP)
    n = len(y)
    ll2, a, b, m_in, m_out = m2_complet(y, t)
    x3, ll3 = ajuster_lisse(y, t)
    m0 = np.arctan2(np.sin(y).mean(), np.cos(y).mean())
    R = np.hypot(np.sin(y).mean(), np.cos(y).mean())
    from scipy.optimize import minimize_scalar
    k0 = minimize_scalar(lambda lk: -ll_vm(y, m0, np.exp(lk)), bounds=(-3, 5), method="bounded").x
    ll0 = ll_vm(y, m0, np.exp(k0))
    bic = {"sans": -2 * ll0 + 2 * np.log(n), "lisse": -2 * ll3 + 4 * np.log(n), "deux_regimes": -2 * ll2 + 5 * np.log(n)}
    # quelle arc est l'harmattan ? celui dont la direction moyenne est la plus proche de 55 degres
    def dist(z): return abs((z - 55 + 180) % 360 - 180)
    harm_dedans = dist(m_in) < dist(m_out)
    if harm_dedans:   # harmattan = [a,b) : debut = a, fin = b
        debut, fin, dh, dm = a, b, m_in, m_out
    else:             # harmattan = dehors : fin = a, debut = b
        fin, debut, dh, dm = a, b, m_out, m_in
    res.append(dict(annee=int(an), fin_harm_doy=1 + fin * 365, debut_harm_doy=1 + debut * 365,
                    dir_harm=dh, dir_mousson=dm, choix=min(bic, key=bic.get),
                    dbic_2reg_vs_lisse=bic["deux_regimes"] - bic["lisse"], dbic_2reg_vs_sans=bic["deux_regimes"] - bic["sans"]))
t = pd.DataFrame(res)
t.to_csv(sys.argv[2], index=False)
pd.set_option("display.width", 220)
print(t.round(1).to_string(index=False))
print("\nChoix BIC par année :", t["choix"].value_counts().to_dict())
for c in ("fin_harm_doy", "debut_harm_doy"):
    print(f"{c}: moyenne {t[c].mean():.1f}, écart-type {t[c].std():.1f}, min {t[c].min():.0f}, max {t[c].max():.0f}")
dur = (t["debut_harm_doy"] - t["fin_harm_doy"]) % 365
print("durée de la saison de mousson (jours, fin -> début) : moyenne %.0f, ecart-type %.0f" % (dur.mean(), dur.std()))
print("corrélation fin vs début : %.2f" % t[["fin_harm_doy", "debut_harm_doy"]].corr().iloc[0, 1])
x = t["annee"].values.astype(float)
for c in ("fin_harm_doy", "debut_harm_doy"):
    b, a = np.polyfit(x, t[c].values, 1); rr = t[c].values - (a + b * x)
    se = np.sqrt(rr.var(ddof=2) / ((x - x.mean()) ** 2).sum())
    print(f"tendance {c} : {b:.3f} jour/an (± {se:.3f})")
