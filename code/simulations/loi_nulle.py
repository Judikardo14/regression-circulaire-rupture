"""Loi du supremum du rapport de vraisemblance sous H0 (beta2=0), pour plusieurs (n, kappa, beta1).
Sert à voir si la loi nulle dépend des paramètres de nuisance et à la comparer au chi2(1) usuel."""
import sys, json, time, os
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rapide as r
GROSSE_TEST = np.linspace(0.15, 0.85, 11)

def une_stat(args):
    n, kappa, b1, graine = args
    gen = np.random.default_rng(np.random.SeedSequence(graine))
    t, y = r.simuler(n, 0.8, b1, 0.0, 0.5, kappa, gen)
    return float(r.ajuster_profil(y, t, GROSSE_TEST)["lr"])

if __name__ == "__main__":
    sortie = sys.argv[1]; R = int(sys.argv[2]); out = []
    with Pool(2) as pool:
        for k, (n, kappa, b1) in enumerate([(100, 5, .5), (200, 5, .5), (400, 5, .5), (200, 5, 0.), (200, 2, .5), (200, 1, .5)]):
            t0 = time.time()
            s = np.array(pool.map(une_stat, [(n, kappa, b1, 5_000_000 + 100000 * k + i) for i in range(R)], chunksize=10))
            q = np.quantile(s, [.5, .9, .95, .99])
            d = dict(n=n, kappa=kappa, b1=b1, R=R, med=q[0], q90=q[1], q95=q[2], q99=q[3], min=float(s.min()), secondes=round(time.time() - t0, 1))
            out.append({k_: (float(v) if not isinstance(v, (int, float)) else v) for k_, v in d.items()}); json.dump(out, open(sortie, "w"), indent=1); print(out[-1], flush=True)
