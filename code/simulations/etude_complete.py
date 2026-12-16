"""Etude de simulation complète : (A) estimateur de tau, (B) test d'existence, (C) mauvaise spécification (saut)."""
import sys, json, time, os
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rapide as r

SORTIE = sys.argv[1]
TAU0 = 0.5
GROSSE = np.linspace(0.15, 0.85, 13)
GROSSE_TEST = np.linspace(0.15, 0.85, 11)


def une_rep_est(args):
    n, b1, b2, kappa, saut, graine = args
    gen = np.random.default_rng(graine)
    t, y = r.simuler(n, 0.8, b1, b2, TAU0, kappa, gen, saut=saut)
    f = r.profil_raffine(y, t, GROSSE)
    lo, hi = r.ic_profil(f["grille"], f["ll_prof"])
    return dict(tau=float(f["tau"]), lr=float(f["lr"]), lo=float(lo), hi=float(hi), b2=float(f["b2"]))


def une_rep_test(args):
    n, b2, B, graine = args
    ss = np.random.SeedSequence(graine)
    gen = np.random.default_rng(ss)
    t, y = r.simuler(n, 0.8, 0.5, b2, TAU0, 5.0, gen)
    f = r.ajuster_profil(y, t, GROSSE_TEST)
    stat = f["lr"]
    m0, b10, lk = f["h0"][0], f["h0"][1], f["h0"][2]
    k0 = np.exp(lk)
    sup = 0
    for _ in range(B):
        mu = m0 + 2 * np.arctan(b10 * t)
        yb = np.mod(gen.vonmises(mu, k0), r.DEUX_PI)
        sb = r.ajuster_profil(yb, t, GROSSE_TEST)["lr"]
        sup += sb >= stat
    return dict(stat=float(stat), p=(1 + sup) / (B + 1))


def etude_est(pool, nom, n, b1, b2, kappa, saut, R, graine0):
    t0 = time.time()
    args = [(n, b1, b2, kappa, saut, graine0 + i) for i in range(R)]
    res = pool.map(une_rep_est, args, chunksize=10)
    tau = np.array([x["tau"] for x in res]); lo = np.array([x["lo"] for x in res]); hi = np.array([x["hi"] for x in res])
    lr = np.array([x["lr"] for x in res])
    out = dict(nom=nom, n=n, b1=b1, b2=b2, kappa=kappa, saut=saut, R=R,
               biais=float(np.mean(tau - TAU0)), rmse=float(np.sqrt(np.mean((tau - TAU0) ** 2))),
               mad=float(np.median(np.abs(tau - TAU0))),
               couverture=float(np.mean((lo <= TAU0) & (TAU0 <= hi))), long_ic=float(np.mean(hi - lo)),
               lr_med=float(np.median(lr)), part_bord=float(np.mean((tau <= 0.16) | (tau >= 0.84))),
               secondes=round(time.time() - t0, 1))
    return out


def main():
    res = dict(A=[], B=[], C=[])
    def sauve():
        json.dump(res, open(SORTIE, "w"), indent=1)
    with Pool(2) as pool:
        # A : estimateur (rupture continue, kappa=5)
        g = 1000
        for b2 in (2.0, 4.0):
            for n in (100, 200, 400, 800):
                res["A"].append(etude_est(pool, "A", n, 0.0, b2, 5.0, 0.0, 1000, g)); g += 5000; sauve(); print(res["A"][-1], flush=True)
        for kappa in (1.0, 2.0):
            res["A"].append(etude_est(pool, "A", 400, 0.0, 4.0, kappa, 0.0, 1000, g)); g += 5000; sauve(); print(res["A"][-1], flush=True)
        # C : saut de pi (mauvaise specification : regime qui bascule)
        for n in (100, 400):
            res["C"].append(etude_est(pool, "C", n, 0.0, 0.0, 5.0, np.pi, 500, g)); g += 5000; sauve(); print(res["C"][-1], flush=True)
        # B : taille et puissance, bootstrap parametrique
        for n, b2 in ((100, 0.0), (200, 0.0), (200, 1.0), (200, 2.0), (200, 4.0)):
            t0 = time.time(); R = 200; B = 99
            args = [(n, b2, B, g + i) for i in range(R)]; g += 5000
            o = pool.map(une_rep_test, args, chunksize=2)
            p = np.array([x["p"] for x in o])
            d = dict(n=n, b2=b2, R=R, B=B, rej5=float(np.mean(p <= 0.05)), rej10=float(np.mean(p <= 0.10)),
                     se_mc=float(np.sqrt(np.mean(p <= 0.05) * (1 - np.mean(p <= 0.05)) / R)),
                     stat_med=float(np.median([x["stat"] for x in o])), secondes=round(time.time() - t0, 1))
            res["B"].append(d); sauve(); print(d, flush=True)


if __name__ == "__main__":
    main()
