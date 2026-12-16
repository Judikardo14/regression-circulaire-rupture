"""Niveau du test d'existence (bootstrap parametrique, B=199) sous H0, par blocs reprenables."""
import sys, json, os, time
import numpy as np
from multiprocessing import Pool
sys.argv_saved = sys.argv; sys.argv = [sys.argv[0], "/dev/null"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etude_complete as e
if __name__ == "__main__":
    fich, n, deb, fin = sys.argv_saved[1], int(sys.argv_saved[2]), int(sys.argv_saved[3]), int(sys.argv_saved[4])
    res = json.load(open(fich)) if os.path.exists(fich) else {}
    t0 = time.time()
    with Pool(2) as pool:
        o = pool.map(e.une_rep_test, [(n, 0.0, 199, 7_000_000 + i) for i in range(deb, fin)], chunksize=2)
    for i, x in zip(range(deb, fin), o): res[str(i)] = x["p"]
    json.dump(res, open(fich, "w"))
    p = np.array(list(res.values())); print(len(p), "reps; rej5 =", float(np.mean(p <= .05)), "rej10 =", float(np.mean(p <= .10)), "sec", round(time.time() - t0))
