"""Etek / haori / tunik arkası kalçaya oturur, kalçanın en çıkık yerinden aşağı düşer (çan gibi havada kalmaz). 2026-12-28 kullanıcı: "arka göt kısmı havada".
Kaynak: govde_boru kürekten aşağı neredeyse dik indiği ve etek payı arkada da açıldığı için kumaş kalçaya değmiyordu.
otur(ad): ozgun/<ad>.bin yerinde düzelir (bir kez; <ad>.arka.json iz bırakır, ilk hâli ozgun_ham/ içinde). Bütün katlar aynı kadar içeri gelir, sıra bozulmaz."""
import sys, os, json, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, ham
from scipy.ndimage import gaussian_filter, maximum_filter1d
IC = ("ten", "ic", "pant", "yan", "icbiye", "hakama", "corap", "cizme", "sort", "bant", "kilif", "sargi", "ayak", "kav", "kayis", "omuz", "kolluk", "plaka", "eldiven")
UST = ("pelerin", "pelkenar", "mino", "atki", "sark")                                     # omuzdan / boyundan asılı: dokunulmaz
ALT = {"ten", "ic", "pant", "hakama", "corap", "sort", "yan"}
NA, DY = 72, .01
_B = {}


def beden(g):
    if g not in _B:
        y = ham.R + "beden_%s.npz" % g
        if not os.path.exists(y):
            from kanon_k import Kn
            T = Kn("ss_kimono_etek", g).T; np.savez(y, v=T.v, k=T.kolW)
        z = np.load(y); _B[g] = z["v"][z["k"] < .3]
    return _B[g]


def tur(q): return "ust" if q.startswith(UST) else "ic" if q.startswith(IC) and q != "icoglu" else "dis"


def alan(v, n, g, pay=.010):
    """arka yarıda (açı, y) başına içeri kayma; kumaş yoksa 0"""
    J = {k: np.array(x) for k, x in json.load(open(ham.R + "kemik_yeri.json"))[g].items()}; H = J["Hips"]; cz = H[2]; y1 = H[1] + .10; y0 = v[:, 1].min(); Y = np.arange(y1, y0, -DY); A = (np.arange(NA) + .5) / NA * 2 * np.pi - np.pi      # 0 = arka
    pol = lambda p: (np.arctan2(-p[:, 0], -(p[:, 2] - cz)), np.hypot(p[:, 0], p[:, 2] - cz)); t = np.array([tur(q) for q in n]); say = {q: ((n == q).sum(), np.ptp(v[n == q, 0])) for q in set(n)}; ana = np.array([tur(q) == "dis" and say[q][0] > 250 and say[q][1] > .20 for q in n])
    def izgara(p, fn, bos):
        M = np.full((NA, len(Y)), bos); a, r = pol(p); i = ((a + np.pi) / (2 * np.pi) * NA).astype(int) % NA; k = np.round((y1 - p[:, 1]) / DY).astype(int); m = (k >= 0) & (k < len(Y)); fn.at(M, (i[m], k[m]), r[m]); return M
    ic = np.concatenate([beden(g), v[np.isin(n, list(ALT))]]); I = izgara(ic, np.maximum, 0.0); D = izgara(v[ana], np.minimum, 9.0); I = maximum_filter1d(maximum_filter1d(I, 3, axis=1), 3, axis=0, mode="wrap")
    E = I.copy(); kal = int(round((y1 - H[1] + .02) / DY))
    for k in range(1, len(Y)): E[:, k] = np.maximum(E[:, k], E[:, k - 1] - (.10 if k <= kal + 6 else .02) * DY)                                 # kalçanın en çıkık yerinden dik düşüş
    bol = .17 * np.clip(H[1] - .10 - Y, 0, .60)[None]; S = np.where(D < 8, D - E - pay - bol, np.nan)      # uzun etek aşağı indikçe doğal bolluk
    dolu = np.isfinite(S); S = np.clip(np.where(dolu, S, 0), 0, .20); w = gaussian_filter(dolu.astype(float), (2, 2.5), mode=("wrap", "nearest")); S = gaussian_filter(S, (2, 2.5), mode=("wrap", "nearest")) / np.maximum(w, 1e-3) * (w > .02)
    ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); S *= ss(1.75, .75, np.abs(A))[:, None] * ss(H[1] + .085, H[1] + .015, Y)[None]; return S, Y, y1, pol


def otur(ad, yaz=True):
    p = ham.R + "ozgun/" + ad; iz = p + ".arka.json"
    if os.path.exists(iz) and os.path.getmtime(iz) >= os.path.getmtime(p + ".bin"): return ad + " zaten"
    o = ham.oku(ad, "ozgun"); v = o["v"].astype(float); P = json.load(open(p + ".parca.json", encoding="utf8")); n = np.concatenate([[q[0]] * q[1] for q in P]); n = np.r_[n, ["sargi"] * (len(v) - len(n))]; assert len(n) == len(v), ad; g = ad[-1]; S, Y, y1, pol = alan(v, n, g)
    k = np.array([tur(q) == "dis" for q in n]) & (v[:, 1] < y1); a, r = pol(v); ai = (a + np.pi) / (2 * np.pi) * NA - .5; a0 = np.floor(ai).astype(int); fa = ai - a0; yi = np.clip((y1 - v[:, 1]) / DY, 0, len(Y) - 1.001); y_ = yi.astype(int); fy = yi - y_
    s = ((S[a0 % NA, y_] * (1 - fa) + S[(a0 + 1) % NA, y_] * fa) * (1 - fy) + (S[a0 % NA, y_ + 1] * (1 - fa) + S[(a0 + 1) % NA, y_ + 1] * fa) * fy) * k; d = np.maximum(r - s, .02) / np.maximum(r, 1e-6); cz = json.load(open(ham.R + "kemik_yeri.json"))[g]["Hips"][2]; v2 = v.copy(); v2[:, 0] = v[:, 0] * d; v2[:, 2] = cz + (v[:, 2] - cz) * d
    if s.max() < .006: json.dump(dict(en=float(s.max())), open(iz, "w")); return "%s gerek yok" % ad
    import kit as K; n0, n1 = K.normaller(v, o["f"]), K.normaller(v2, o["f"]); nn = o["n"] + (n1 - n0) * (s > 0)[:, None]; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    if yaz:
        os.makedirs(ham.R + "ozgun_ham", exist_ok=True); shutil.copy2(p + ".bin", ham.R + "ozgun_ham/" + ad + ".bin"); ham.yaz(ad, v2, nn, o["c"], o["W"], o["f"], klasor="ozgun"); json.dump(dict(en=round(float(s.max()), 4)), open(iz, "w"))
    return "%s en çok %.1f cm içeri" % (ad, s.max() * 100)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    [beden(g) for g in "mf"]
    with ProcessPoolExecutor(6) as X:
        for r in X.map(otur, sys.argv[1:], chunksize=4): print(r, flush=True)
