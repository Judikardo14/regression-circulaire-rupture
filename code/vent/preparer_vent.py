"""Prépare une série journalière de direction du vent (angle circulaire) à partir de composantes u10 / v10.

Convention météorologique (celle de NASA POWER, page « wind methodology ») : direction D'OÙ vient le vent,
en degrés dans le sens horaire depuis le nord. Formule : direction = arctan2(-u, -v).
Usage : python -I donnees/preparer_vent.py entree.csv sortie.csv
 entree.csv : colonnes  temps (ISO 8601), u10, v10  (pas horaire ou autre ; m/s)
 sortie.csv : colonnes  date, direction_rad, direction_deg, longueur_resultante (concentration du jour, entre 0 et 1), vitesse_moy
"""
import sys
import numpy as np
import pandas as pd


def direction_depuis_uv(u, v):
    """Angle en radians dans [0, 2pi[ ; 0 = vent du nord, pi/2 = vent de l'est."""
    return np.mod(np.arctan2(-np.asarray(u, float), -np.asarray(v, float)), 2 * np.pi)


def resume_journalier(df):
    df = df.copy()
    df["temps"] = pd.to_datetime(df["temps"])
    df["theta"] = direction_depuis_uv(df["u10"], df["v10"])
    df["vitesse"] = np.hypot(df["u10"], df["v10"])
    df["c"], df["s"] = np.cos(df["theta"]), np.sin(df["theta"])
    g = df.groupby(df["temps"].dt.date)
    c, s = g["c"].mean(), g["s"].mean()
    out = pd.DataFrame({"direction_rad": np.mod(np.arctan2(s, c), 2 * np.pi),
                        "longueur_resultante": np.hypot(c, s),
                        "vitesse_moy": g["vitesse"].mean()})
    out["direction_deg"] = np.degrees(out["direction_rad"])
    out.index.name = "date"
    return out.reset_index()


if __name__ == "__main__":
    resume_journalier(pd.read_csv(sys.argv[1])).to_csv(sys.argv[2], index=False)
