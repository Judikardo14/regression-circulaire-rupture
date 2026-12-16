import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "vent"))
from preparer_vent import direction_depuis_uv, resume_journalier


def test_conventions_cardinales():
    # v < 0 : l'air va vers le sud, donc vent du nord = 0 ; u < 0 : vers l'ouest, donc vent de l'est = 90
    d = np.degrees(direction_depuis_uv([0, -1, 0, 1], [-1, 0, 1, 0]))
    assert np.allclose(d, [0, 90, 180, 270])


def test_moyenne_circulaire_autour_de_zero():
    # 350 et 10 degres : moyenne = 0 (et pas 180)
    th = np.radians([350.0, 10.0])
    u, v = -np.sin(th), -np.cos(th)
    df = pd.DataFrame({"temps": ["2020-01-01T00:00", "2020-01-01T06:00"], "u10": u, "v10": v})
    r = resume_journalier(df).iloc[0]
    assert min(r.direction_deg, 360 - r.direction_deg) < 1e-6 and 0.98 < r.longueur_resultante < 1
