"""Début et fin de l'harmattan à Parakou, année par année : modèle à deux régimes sur l'année entière (temps périodique)."""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comparaison_modeles as cm

d = pd.read_csv(sys.argv[1], parse_dates=["date"])
res = []
for an, p in d.groupby("annee"):
    p = p.sort_values("doy")
    if len(p) < 330:
        continue
    t = (p["doy"].values - 0.5) / 365.0
    y = np.mod(np.radians(p["dir_deg"].values), 2 * np.pi)
    ll, (a, b) = cm.ajuster_m2(y, t, pas=0.01)
    ins = (t >= a) & (t < b)
    def mc(z):
        return np.degrees(np.mod(np.arctan2(np.sin(z).mean(), np.cos(z).mean()), 2 * np.pi))
    m_in, m_out = mc(y[ins]), mc(y[~ins])
    def ecart(x, ref): return abs((x - ref + 180) % 360 - 180)
    if ecart(m_in, 55) < ecart(m_out, 55):   # l'arc intérieur est l'harmattan
        debut, fin, dir_h, dir_m = a, b, m_in, m_out
    else:                                    # l'harmattan est à l'extérieur, il enjambe le 1er janvier
        debut, fin, dir_h, dir_m = b, a, m_out, m_in
    D, F = debut * 365, fin * 365
    duree = (F - D) % 365
    res.append(dict(annee=int(an), debut_harmattan_doy=D, fin_harmattan_doy=F, duree_jours=duree,
                    dir_harmattan=dir_h, dir_mousson=dir_m, n_jours=len(p)))
t = pd.DataFrame(res)
t.to_csv(sys.argv[2], index=False)
pd.set_option("display.width", 200)
print(t.round(0).to_string(index=False))
for c in ("debut_harmattan_doy", "fin_harmattan_doy", "duree_jours"):
    x = t["annee"].values.astype(float); yv = t[c].values
    if c == "debut_harmattan_doy":
        yv = yv  # jour de l'année, entre ~250 et ~365
    b, a = np.polyfit(x, yv, 1); rr = yv - (a + b * x); se = np.sqrt(rr.var(ddof=2) / ((x - x.mean()) ** 2).sum())
    print(f"{c}: moyenne {t[c].mean():.0f}, ecart-type {t[c].std():.0f}, min {t[c].min():.0f}, max {t[c].max():.0f}; tendance {b:+.3f} jour/an (± {se:.3f})")
print("dir harmattan moyenne : %.0f, dir mousson moyenne : %.0f" % (t.dir_harmattan.mean(), t.dir_mousson.mean()))
