"""Date de la bascule de fin de saison sèche à Parakou, année par année (fenêtre 1er janvier - 30 avril)."""
import sys, os, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rapide as r
import comparaison_modeles as cm

d = pd.read_csv(sys.argv[1], parse_dates=["date"])
FEN = 120
res = []
for an, p in d.groupby("annee"):
    p = p[(p["doy"] <= FEN)].sort_values("doy")
    if len(p) < 100:
        continue
    t = (p["doy"].values - 1) / (FEN - 1.0)
    y = np.mod(np.radians(p["dir_deg"].values), 2 * np.pi)
    n = len(y)
    f = r.profil_raffine(y, t, np.linspace(0.15, 0.85, 29))
    lo, hi = r.ic_profil(f["grille"], f["ll_prof"])
    ll_m2, ab = cm.ajuster_m2(y, t)
    bic = {"M0": -2 * f["ll0"] + 3 * np.log(n), "M1": -2 * f["ll"] + 5 * np.log(n), "M2": -2 * ll_m2 + 5 * np.log(n)}
    # date de traversée de 120 degres (milieu NE -> SO), descriptive
    dr = p["dir_deg"].values; dj = p["doy"].values
    lis = pd.Series(dr).rolling(7, center=True, min_periods=3).median().values
    cross = next((int(dj[i]) for i in range(len(lis)) if lis[i] >= 120 and lis[i] <= 300), np.nan)
    res.append(dict(annee=int(an), tau_doy=1 + f["tau"] * (FEN - 1), ic_lo=1 + lo * (FEN - 1), ic_hi=1 + hi * (FEN - 1),
                    beta2=f["b2"], kappa=f["kappa"], lr=f["lr"], choix_bic=min(bic, key=bic.get), traversee_120=cross))
t = pd.DataFrame(res)
t.to_csv(sys.argv[2], index=False)
pd.set_option("display.width", 200)
print(t.round(1).to_string(index=False))
print("\nChoix BIC :", t["choix_bic"].value_counts().to_dict())
print("tau (jour de l'année) : moyenne %.1f, ecart-type %.1f, min %.0f, max %.0f" % (t.tau_doy.mean(), t.tau_doy.std(), t.tau_doy.min(), t.tau_doy.max()))
x = t["annee"].values.astype(float); yv = t["tau_doy"].values
b, a = np.polyfit(x, yv, 1)
rr = yv - (a + b * x); se = np.sqrt(rr.var(ddof=2) / ((x - x.mean()) ** 2).sum())
print("tendance de tau : %.3f jour/an (± %.3f, erreur-type MCO) soit %.1f jours/decennie" % (b, se, 10 * b))
print("longueur moyenne IC : %.1f jours" % (t.ic_hi - t.ic_lo).mean())
print("correlation tau vs traversee de 120 deg : %.2f" % t[["tau_doy", "traversee_120"]].corr().iloc[0, 1])
