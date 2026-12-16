import sys, json, time, numpy as np
from multiprocessing import Pool
import etude_complete as e
if __name__ == "__main__":
    out = []
    with Pool(2) as pool:
        for n, b2 in ((200, 0.0), (200, 1.0), (200, 2.0), (200, 4.0)):
            t0 = time.time(); R, B = 100, 99
            o = pool.map(e.une_rep_test, [(n, b2, B, 900000 + int(b2 * 10) * 1000 + i) for i in range(R)], chunksize=2)
            p = np.array([x["p"] for x in o]); r5 = float(np.mean(p <= .05))
            d = dict(n=n, b2=b2, R=R, B=B, rej5=r5, rej10=float(np.mean(p <= .1)), se_mc=float(np.sqrt(r5 * (1 - r5) / R)),
                     stat_med=float(np.median([x["stat"] for x in o])), secondes=round(time.time() - t0, 1))
            out.append(d); json.dump(out, open(sys.argv[1], "w")); print(d, flush=True)
