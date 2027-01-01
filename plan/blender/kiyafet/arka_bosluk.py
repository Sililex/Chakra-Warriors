"""Etek / haori arka ucu kalçadan ne kadar uzak: her setin modelinde (düz duruş) arka ve ön boşluk.
python arka_bosluk.py [set_g ...] → _tmp/kiyafet_bl/arka_bosluk.json"""
import sys, os, json, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, ham
from concurrent.futures import ProcessPoolExecutor
IC = {"ten", "ic", "pant", "yan", "icbiye", "hakama", "corap", "cizme", "sort"}
_B = {}


def beden(g):
    if g not in _B: import kit; _B[g] = kit
    return _B[g]


def olc(ad):
    try:
        o = ham.oku(ad, "ozgun"); v = o["v"].astype(float); P = json.load(open(ham.R + "ozgun/" + ad + ".parca.json", encoding="utf8")); J = {k: np.array(x) for k, x in json.load(open(ham.R + "kemik_yeri.json"))[ad[-1]].items()}; H = J["Hips"]; i = 0; R = []
        n = np.concatenate([[q[0]] * q[1] for q in P]); n = np.r_[n, ["?"] * (len(v) - len(n))]; y1, y0 = H[1] + .02, J["LeftLowerLeg"][1]; ic = np.isin(n, list(IC))
        for q in dict.fromkeys(n):
            m = n == q; w = v[m]
            if q in IC or m.sum() < 250: continue
            p = w[(w[:, 1] < H[1] + .06) & (np.abs(w[:, 0]) < .10)]; ar = p[p[:, 2] < H[2] - .04]; on = p[p[:, 2] > H[2] + .04]
            if len(ar) < 25 or np.ptp(w[:, 0]) < .20: continue
            uc = max(ar[:, 1].min(), y0)
            if H[1] - uc < .02: continue
            L = []
            for y in np.arange(uc + .008, H[1] + .03, .02):
                c = ar[np.abs(ar[:, 1] - y) < .012]; d = v[ic & (np.abs(v[:, 1] - y) < .012) & (np.abs(v[:, 0]) < .10) & (v[:, 2] < H[2])]
                if len(c) and len(d): L.append((round(float(y - H[1]), 3), round(float(np.percentile(d[:, 2], 3) - np.median(c[:, 2])), 3)))
            if L: R.append((str(q), L))
        return ad, R
    except Exception as e: return ad, str(e)


if __name__ == "__main__":
    A = sys.argv[1:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(ham.R + "ozgun/*.bin") if not os.path.basename(p).startswith("s_") and os.path.exists(p[:-4] + ".parca.json"))
    with ProcessPoolExecutor(6) as X: S = dict(X.map(olc, A, chunksize=8))
    json.dump(S, open(ham.R + "arka_bosluk.json", "w")); h = {k: s for k, s in S.items() if isinstance(s, str)}; print(len(A), "model, okunamayan", len(h), list(h.items())[:3])
    U = [(L[0][1], k, q, L[0][0]) for k, s in S.items() if not isinstance(s, str) for q, L in s]; print("parça", len(U)); print("uç boşluğu dağılımı cm", np.round(np.percentile([u[0] * 100 for u in U], [5, 25, 50, 75, 90, 97]), 1))
    for u in sorted(U, reverse=True)[:25]: print(u)
