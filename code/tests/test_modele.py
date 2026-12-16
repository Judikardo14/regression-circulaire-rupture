import numpy as np
from circ_rupture import simuler, ajuster_profil, stat_sup_lr


def test_recuperation_parametres_avec_rupture():
    t, y = simuler(400, mu0=0.8, beta1=0.0, beta2=4.0, tau=0.5, kappa=5.0, graine=1)
    tau_chapeau, p, ll, _, _ = ajuster_profil(y, t, grille=np.linspace(0.2, 0.8, 25))
    assert abs(tau_chapeau - 0.5) < 0.12
    assert p["kappa"] > 2.0


def test_stat_sup_lr_grande_avec_rupture_petite_sans():
    t, y = simuler(400, 0.8, 0.0, 4.0, 0.5, 5.0, graine=2)
    t0, y0 = simuler(400, 0.8, 0.5, 0.0, 0.5, 5.0, graine=3)
    g = np.linspace(0.2, 0.8, 13)
    assert stat_sup_lr(y, t, g)[0] > stat_sup_lr(y0, t0, g)[0]
