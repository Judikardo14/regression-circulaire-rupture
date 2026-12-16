"""Analyse du vent ERA5 (u10, v10 horaires), version corrigée.

Usage :
    python analyse_vent_corrige.py parakou donnees_vent_parakou.csv
    python analyse_vent_corrige.py cotonou reanalysis-era5-single-levels-timeseries-sfcpu_a8u5l.csv

Corrections par rapport à analyse_vent.py :
1. Les coordonnées de référence dépendent du site demandé (l'ancien script
   gardait celles de Cotonou même pour Parakou, d'où le point 9,25/2,5).
   Pour Parakou (9,34 N ; 2,63 E), le point retenu devient 9,25/2,75.
2. Le point retenu et tous les points disponibles sont affichés et écrits
   dans resume.txt, pour traçabilité.
3. Jour de l'année aligné sur le calendrier : doy365 vaut 60 le 1er mars
   toutes les années ; le 29 février reçoit 59,5 au lieu de décaler la suite.
   L'ancien doy = min(dayofyear, 365) est conservé en colonne doy_ancien.
4. Deux agrégations journalières sont produites : dir_deg (moyenne circulaire
   des 24 directions horaires, comme avant, pour comparabilité) et
   dir_vecteur_deg (direction du vecteur moyen journalier, pondérée par la
   vitesse), pour l'analyse de sensibilité.

Convention : direction = D'OÙ vient le vent, degrés dans le sens horaire
depuis le nord (arctan2(-u, -v)).
"""
import os
import sys

import numpy as np
import pandas as pd

SITES = {
    "cotonou": (6.37, 2.42),
    "parakou": (9.34, 2.63),
}


def doy365(dates):
    """Jour de l'année aligné : 1er mars = 60 toutes les années, 29 févr. = 59,5."""
    doy = dates.dayofyear.to_numpy(dtype=float)
    bissextile = np.asarray(dates.is_leap_year)
    fev29 = bissextile & (doy == 60)
    doy[bissextile & (doy > 60)] -= 1
    doy[fev29] = 59.5
    return doy


def main():
    if len(sys.argv) != 3 or sys.argv[1].lower() not in SITES:
        raise SystemExit(__doc__)
    site = sys.argv[1].lower()
    chemin = sys.argv[2]
    lat0, lon0 = SITES[site]

    df = pd.read_csv(chemin)
    print("Site :", site, "| référence :", lat0, lon0)
    print("Colonnes trouvées :", list(df.columns))
    print("Lignes :", len(df))

    points = df[["latitude", "longitude"]].drop_duplicates().sort_values(
        ["latitude", "longitude"]
    )
    print("Points de grille disponibles :")
    print(points.to_string(index=False))
    d = (points["latitude"] - lat0) ** 2 + (points["longitude"] - lon0) ** 2
    la, lo = points.loc[d.idxmin()]
    print(f"Point de grille retenu : lat {la}, lon {lo}")
    df = df[(df["latitude"] == la) & (df["longitude"] == lo)].copy()

    df["temps"] = pd.to_datetime(df["valid_time"])
    df = df.dropna(subset=["u10", "v10"]).sort_values("temps")
    print("Période :", df["temps"].min(), "->", df["temps"].max(),
          "| pas médian :", df["temps"].diff().median())

    theta = np.mod(np.arctan2(-df["u10"].to_numpy(), -df["v10"].to_numpy()), 2 * np.pi)
    df["c"], df["s"] = np.cos(theta), np.sin(theta)
    df["vit"] = np.hypot(df["u10"], df["v10"])
    df["jour"] = df["temps"].dt.floor("D")

    g = df.groupby("jour")
    c, s = g["c"].mean(), g["s"].mean()
    u_moy, v_moy = g["u10"].mean(), g["v10"].mean()
    jours = pd.DataFrame({
        "dir_deg": np.degrees(np.mod(np.arctan2(s, c), 2 * np.pi)),
        "R_intra": np.hypot(c, s),
        "dir_vecteur_deg": np.degrees(np.mod(np.arctan2(-u_moy, -v_moy), 2 * np.pi)),
        "vitesse": g["vit"].mean(),
        "n_heures": g.size(),
    })
    jours["doy365"] = doy365(jours.index)
    jours["doy_ancien"] = np.minimum(jours.index.dayofyear.to_numpy(), 365)
    jours["annee"] = jours.index.year

    sortie = f"resultats_vent_{site}"
    os.makedirs(sortie, exist_ok=True)
    jours.to_csv(os.path.join(sortie, "jours.csv"), index_label="date")

    # Climatologie par jour aligné (le 29 février, doy365 = 59,5, est exclu ici)
    clim_data = jours[jours["doy365"] == np.floor(jours["doy365"])].copy()
    rad = np.radians(clim_data["dir_deg"])
    clim_data["cj"], clim_data["sj"] = np.cos(rad), np.sin(rad)
    k = clim_data.groupby("doy365")
    cm, sm = k["cj"].mean(), k["sj"].mean()
    clim = pd.DataFrame({
        "dir_moy_deg": np.degrees(np.mod(np.arctan2(sm, cm), 2 * np.pi)),
        "R_inter": np.hypot(cm, sm),
        "R_intra_moy": k["R_intra"].mean(),
        "vitesse_moy": k["vitesse"].mean(),
        "n_annees": k.size(),
    })
    clim.to_csv(os.path.join(sortie, "climatologie.csv"), index_label="jour_annee")

    with open(os.path.join(sortie, "resume.txt"), "w", encoding="utf-8") as f:
        f.write(f"Site : {site} (référence {lat0}, {lon0})\n")
        f.write(f"Fichier : {chemin}\nLignes du fichier : {len(points)} points, "
                f"point retenu lat {la}, lon {lo}\n")
        f.write(f"Période : {df['temps'].min()} -> {df['temps'].max()}\n")
        f.write(f"Années : {jours['annee'].nunique()} | jours : {len(jours)}\n")
        f.write(f"R_intra moyen : {jours['R_intra'].mean():.3f}\n")
        f.write("Points disponibles : "
                + "; ".join(f"{a}/{b}" for a, b in points.itertuples(index=False))
                + "\n")
    print(open(os.path.join(sortie, "resume.txt"), encoding="utf-8").read())
    print("Fichiers écrits dans", sortie + "/")


if __name__ == "__main__":
    main()
