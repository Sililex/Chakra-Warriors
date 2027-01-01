"""Oyundaki modelin arka eteği kalçaya oturur (arka_otur.py ile aynı kural, parça adı yerine renk kanalındaki katman işaretiyle: .96 üst, .92 pantolon).
oyun_hal/<ad>.bin → oyun_yeni/<ad>.bin (yalnız köşe, normal, zincir). python arka_oyun.py [ad ...]; boş: dokunulmazlar dışında hepsi"""
import sys, os, json, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, ham, kit as K
from scipy.ndimage import gaussian_filter, maximum_filter1d
from arka_otur import beden, NA, DY
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1))
KY = {g: {k: np.array(x) for k, x in d.items()} for g, d in json.load(open(ham.R + "kemik_yeri.json")).items()}


def oku(ad, kl="oyun_hal"):
    h = open(ham.R + kl + "/" + ad + ".bin", "rb").read(); k = h.index(b"\n"); B = json.loads(h[:k]); by = h[k + 1:]; y = B["yuz"][0]; al = lambda q, t, m: np.frombuffer(by, t, y[q][1] // 4, y[q][0]).reshape(-1, m)
    v = al("v", "<f4", 3).astype(float); return B, v, al("n", "<f4", 3).astype(float), al("c", "<f4", 4), (al("i", "<i4", 3) if "i" in y else np.arange(len(v)).reshape(-1, 3))[:, ::-1].astype(int)


def bilesen(v, f):
    """birbirine değen köşeler tek parça (aynı yerdeki köşeler birleşik sayılır)"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    w = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1].ravel(); g = w[f]; n = w.max() + 1; e = np.r_[g[:, :2], g[:, 1:]]; return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1][w]


def katman(v, f, al_, g, zincir=False):
    """köşe başına: 2 etek / haori (oturacak), 1 iç kat ya da pantolon, 0 ötekiler (kemer, şerit, ayakkabı...)"""
    H = KY[g]["Hips"]; l = bilesen(v, f); T = np.zeros(len(v), int); B = beden(g); cz = H[2]
    for k in np.unique(l):
        m = l == k; p = v[m]
        if zincir and m.sum() > 60 and p[:, 2].max() < cz + .02 and np.ptp(p[:, 1]) > .14 and H[1] - .06 < p[:, 1].max() < H[1] + .12 and p[:, 1].min() < H[1] - .12: T[m] = 2; continue      # arkadan sarkan ayrı kumaş dilimi (tüy, kuyruk)
        if m.sum() > 200 and p[:, 1].min() < H[1] - .30 and p[:, 1].max() > H[1] - .12 and (p[:, 0].min() > -.075 or p[:, 0].max() < .075) and np.ptp(p[:, 0]) > .10: T[m] = 1; continue      # tek bacak
        if m.sum() < 300 or np.ptp(p[:, 0]) < .20 or p[:, 1].min() > H[1] - .035 or p[:, 1].max() < H[1] - .03: continue
        if (np.abs(al_[m] - .92) < .01).mean() > .5: T[m] = 1; continue
        ort = p[(np.abs(p[:, 0]) < .025) & (p[:, 1] < H[1] - .26) & (p[:, 1] > H[1] - .42) & (p[:, 2] < cz - .075)]                           # uyluk hizasında arka ortayı örtmüyorsa pantolondur
        if p[:, 1].min() < H[1] - .30 and len(ort) < 2: T[m] = 1; continue
        dip = p[p[:, 1] < p[:, 1].min() + .06]
        if p[:, 1].min() < H[1] - .50 and (np.abs(dip[:, 0]) < .02).sum() == 0: T[m] = 1; continue                                          # paçalar ortada birleşmiyor
        ar = p[(np.abs(p[:, 0]) < .07) & (p[:, 2] < cz - .03) & (p[:, 1] < H[1] + .02)]
        if len(ar) < 12: continue
        uc = ar[ar[:, 1] < ar[:, 1].min() + .05]; b = B[(np.abs(B[:, 0]) < .07) & (B[:, 2] < cz)]; bz = np.array([b[np.abs(b[:, 1] - y) < .015][:, 2].min(initial=cz) for y in uc[:, 1]]); T[m] = 2 if np.median(bz - uc[:, 2]) > .015 else 1
    U = [k for k in np.unique(l[T == 2])]; arka = lambda k: v[(l == k) & (np.abs(v[:, 0]) < .07) & (np.abs(v[:, 1] - H[1] + .08) < .03)][:, 2].min(initial=9)          # çok katlıda içteki uzun parça pantolondur
    if len(U) > 1:
        A = {k: arka(k) for k in U}; dis_ = min(A.values())
        for k in U:
            if v[l == k][:, 1].min() < H[1] - .50 and dis_ < A[k] < 9 and A[k] - dis_ > .008: T[l == k] = 1
    return T


def alan(v, kt, g, pay=.009):
    H = KY[g]["Hips"]; cz = H[2]; y1 = H[1] + .10; y0 = max(v[:, 1].min(), KY[g]["LeftFoot"][1]); Y = np.arange(y1, y0, -DY); A = (np.arange(NA) + .5) / NA * 2 * np.pi - np.pi
    def pol(p): return np.arctan2(-p[:, 0], -(p[:, 2] - cz)), np.hypot(p[:, 0], p[:, 2] - cz)
    def iz(p, fn, bos):
        M = np.full((NA, len(Y)), bos); a, r = pol(p); i = ((a + np.pi) / (2 * np.pi) * NA).astype(int) % NA; k = np.round((y1 - p[:, 1]) / DY).astype(int); m = (k >= 0) & (k < len(Y)); fn.at(M, (i[m], k[m]), r[m]); return M
    I = iz(np.concatenate([beden(g), v[(kt == 1) & (v[:, 1] < y1)]]), np.maximum, 0.0); I = maximum_filter1d(maximum_filter1d(I, 3, axis=1), 3, axis=0, mode="wrap"); D = iz(v[kt == 2], np.minimum, 9.0); E = I.copy(); kal = int(round((y1 - H[1] + .02) / DY))
    for k in range(1, len(Y)): E[:, k] = np.maximum(E[:, k], E[:, k - 1] - (.10 if k <= kal + 6 else .02) * DY)
    var = D < 8; ilk = np.argmax(var, 1); r_ = np.arange(NA); asili = ~var.any(1) | (D[r_, ilk] - np.maximum(I[r_, ilk], I[:, :6].max(1) * .92) > .075)                      # üst ucunda bile uzaksa omuzdan asılı pelerindir
    bol = .17 * np.clip(H[1] - .10 - Y, 0, .60)[None]                                                                                             # uzun etek aşağı indikçe doğal bolluk
    F = np.where((D < 8) & ~asili[:, None], D - E - pay - bol, np.nan); dolu = np.isfinite(F); S = np.clip(np.where(dolu, F, 0), 0, .16); w = gaussian_filter(dolu.astype(float), (2, 2.5), mode=("wrap", "nearest")); S = gaussian_filter(S, (2, 2.5), mode=("wrap", "nearest")) / np.maximum(w, 1e-3) * ss(.02, .15, w)
    S *= ss(1.75, .75, np.abs(A))[:, None] * ss(H[1] + .085, H[1] + .015, Y)[None]; return S, D, Y, y1, cz, pol


def al_S(M, a, y, y1, ny):
    ai = (a + np.pi) / (2 * np.pi) * NA - .5; a0 = np.floor(ai).astype(int); fa = ai - a0; yi = np.clip((y1 - y) / DY, 0, ny - 1.001); k = yi.astype(int); fy = yi - k
    return (M[a0 % NA, k] * (1 - fa) + M[(a0 + 1) % NA, k] * fa) * (1 - fy) + (M[a0 % NA, k + 1] * (1 - fa) + M[(a0 + 1) % NA, k + 1] * fa) * fy


def yap(ad):
    try:
        B, v, n, c, f = oku(ad); g = ad[-1]; al_ = c[:, 3]
        kt = katman(v, f, al_, g, len(B["zincir"]) > 0)
        if (kt == 2).sum() < 100 and not B["zincir"]: return ad, "etek yok", 0
        S, D, Y, y1, cz, pol = alan(v, kt, g); a, r = pol(v); s = al_S(S, a, v[:, 1], y1, len(Y)) * (v[:, 1] < y1); Df = np.where(D < 8, D, 9); dk = al_S(Df, a, v[:, 1], y1, len(Y))
        s = s * np.where(kt == 2, 1, ss(-.016, -.006, r - dk)) * (kt != 1)                                       # kemer, şerit, kese birlikte gelir; altta kalan ten / pantolon gelmez
        l = bilesen(v, f)
        for q in np.unique(l[(kt == 0) & (s > .003)]):                                                                                            # kese, rulo, toka: eğrilmeden bütün kayar
            m = l == q
            if np.ptp(v[m, 0]) < .20 and np.ptp(v[m, 1]) < .20 and m.sum() < 1500: s[m] = s[m].mean()
        z = B["zincir"]; eski = [q["col_r"] for q in z]
        for q in z:
            p = np.array(q["pts"]); aa, rr = pol(p); t = al_S(S, aa, p[:, 1], y1, len(Y)) * (p[:, 1] < y1); k = np.maximum(rr - t, .02) / np.maximum(rr, 1e-6); p[:, 0] *= k; p[:, 2] = cz + (p[:, 2] - cz) * k; q["pts"] = p.round(5).tolist()
            if len(q["dis"]) and q["dis"][1] < -.2: q["col_r"] = min(q["col_r"], .020)                                                       # arka dilim: ayakta dururken bacak kumaşı 4-6 cm dışarı itiyordu
        en = float(s.max()); fiz = [q["col_r"] for q in z] != eski
        if en < .006 and not fiz: return ad, "gerek yok", 0
        k = np.maximum(r - s, .02) / np.maximum(r, 1e-6); v2 = v.copy(); v2[:, 0] *= k; v2[:, 2] = cz + (v[:, 2] - cz) * k
        n2 = n + (K.normaller(v2, f) - K.normaller(v, f)) * (s > 0)[:, None]; n2 /= np.linalg.norm(n2, axis=1, keepdims=True) + 1e-9; assert np.isfinite(v2).all() and np.isfinite(n2).all()
        b1, b2 = v2.astype("<f4").tobytes(), n2.astype("<f4").tobytes(); open(ham.R + "oyun_yeni/" + ad + ".bin", "wb").write(json.dumps(dict(ad=ad, yuz=[dict(v=[0, len(b1), len(v)], n=[len(b1), len(b2), len(v)])], zincir=z)).encode() + b"\n" + b1 + b2); return ad, "tamam" + (" + kumaş" if fiz else ""), round(en * 100, 1)
    except Exception as e: return ad, "HATA " + repr(e), 0


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    from collections import Counter
    A = sys.argv[1:] or [x for x in sorted(os.path.basename(p)[:-4] for p in glob.glob(ham.R + "oyun_hal/*.bin")) if x[:-2] not in set(open(ham.R + "dokunulmaz.txt").read().split()) | {"ss_tabi_manto", "ss_on_kuyruk"}]
    with ProcessPoolExecutor(6) as X: R = list(X.map(yap, A, chunksize=4))
    json.dump(R, open(ham.R + "arka_oyun.json", "w")); print(Counter(q[1] if not q[1].startswith("HATA") else "HATA" for q in R)); [print(q) for q in R if q[1].startswith("HATA") or len(A) < 12]
