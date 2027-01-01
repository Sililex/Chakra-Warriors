"""tarak.py <klasor> <ad|liste.txt> [i/n] : ince kaçak denetimi. Oyundaki ve yeni ağ 3 mm'lik noktalarla çizilir; çevresinden ayrı renkte ince parçalar
(kumaşın altından çıkan tarak, kırpık kenar) yerel olarak artmış mı → _tmp/kiyafet_bl/tarak_<klasor>/<ad>.json  {"art": en kötü yerel artış (diş sayısı), "yer": ...}"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, ham, toplu as T
from scipy.ndimage import median_filter as mf, uniform_filter as uf, gaussian_filter as gf, binary_erosion as be, label, center_of_mass, maximum_filter as xf
PX = .003; G = (int(1.5 / PX), int(1.75 / PX))


def renk(v, f, c, R):
    w = v @ R.T; t = w[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); m = n[:, 2] > 0; q = T._nokta(None, None, PX, t[m]); r = T._nokta(None, None, PX, t[m], c[f[m]].mean(1)[:, :3])
    ix = ((q[:, 0] + .75) / PX).astype(int); iy = ((q[:, 1] + .02) / PX).astype(int); o = (ix >= 0) & (iy >= 0) & (ix < G[0]) & (iy < G[1]); no = np.flatnonzero(o)
    Z = np.zeros(G[0] * G[1], np.int64); np.maximum.at(Z, ix[o] * G[1] + iy[o], ((q[o, 2] + 3) * 1e5).astype(np.int64) * (1 << 24) + no); a = (Z > 0).reshape(G); C = r[Z % (1 << 24)].reshape(*G, 3) * a[..., None]
    return C, a


def ince(C, a):
    """çevresinin ortancasından ayrılan ince parçalar (siluet kenarı hariç)"""
    d = np.zeros(G); x, y = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]; s = (slice(x[0], x[-1] + 1), slice(y[0], y[-1] + 1))
    for k in range(3): d[s] = np.maximum(d[s], np.abs(C[s][..., k] - mf(C[s][..., k], 9)))
    lb, n = label((d > .2) & be(a, iterations=4), np.ones((3, 3))); al = np.bincount(lb.ravel(), minlength=n + 1); al[0] = 0
    k = np.flatnonzero((al >= 3) & (al <= 90)); m = np.zeros(G, np.float32)          # tarak dişi: küçük, kopuk, belirgin renkli parça; fermuar / şerit tek uzun parçadır, sayılmaz
    if len(k): q = np.round(np.array(center_of_mass(d, lb, k))).astype(int); np.add.at(m, (q[:, 0], q[:, 1]), 1)
    return m


def olc(ad, kl, resim=None):
    P = T.kisi(ad[-1]); O = [ham.oku(ad, "ham"), ham.oku(ad, kl)]; b = P.bod; en = (0., None); top = [0, 0]
    for poz, A in (("durus", (0, 60, 120, 180, 240, 300)), ("kosu", (30, 150, 210, 330))):
        M = P.poz3[poz]; S = []
        for o in O:
            v = K.lbs(o["v"].astype(float), o["W"].astype(float), M); bv = K.lbs(b["vd"].astype(float), b["W"], M[:b["W"].shape[1]]); S.append((np.concatenate([bv, v]), np.concatenate([b["f"], o["f"] + len(bv)]), np.concatenate([np.tile([.98, .80, .66], (len(bv), 1)), o["c"][:, :3]])))
        for a in A:
            R = K.rot([0, 1, 0], a); I = [ince(*renk(*q, R)) for q in S]; top[0] += int(I[0].sum()); top[1] += int(I[1].sum()); sg = int(.07 / PX)          # 7 cm'lik pencerede kaç diş
            D = [uf(i, sg) * sg * sg for i in I]; F = D[1] - xf(D[0], 9); j = np.unravel_index(F.argmax(), G)
            if F[j] > en[0]: en = (float(F[j]), [poz, a, round(j[0] * PX - .75, 2), round(j[1] * PX - .02, 2)])
    return dict(ad=ad, art=round(en[0], 2), yer=en[1], top=top)


if __name__ == "__main__":
    kl = sys.argv[1]; L = [x.strip() for x in open(sys.argv[2], encoding="utf8") if x.strip()] if sys.argv[2].endswith(".txt") else sys.argv[2].split(","); i, n = map(int, sys.argv[3].split("/")) if len(sys.argv) > 3 else (0, 1); D = os.path.join(K.TMP, "tarak_" + kl); os.makedirs(D, exist_ok=True)
    for ad in L[i::n]:
        if not os.path.exists(os.path.join(K.TMP, kl, ad + ".bin")): continue
        t = time.time(); r = olc(ad, kl); json.dump(r, open(os.path.join(D, ad + ".json"), "w")); print(ad, r["art"], r["yer"], r["top"], "%.1f sn" % (time.time() - t), flush=True)
