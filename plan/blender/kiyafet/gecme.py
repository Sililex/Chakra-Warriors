"""Parça çiftleri arasında geçme, üç pozda: üstte olması gereken parçanın altından çıkan / içine batan köşe.
gecme.py <set> <m|f> : OYUN ağı ile BLENDER çıktısı yan yana (mm)"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, osahne as OS
from kit import nrm


def ata(P, i):
    while i >= 0: yield i; i = int(P.eb[i])


def pozlar(P):
    """duruş, koşu (oyunun pozları) + kol yukarıda (duruştan omuz 25°, üst kol 105° kaldırılır)"""
    D = {"durus": P.M("durus"), "kosu": P.M("kosu")}; M = D["durus"].copy()
    for sd, y in (("Left", 1), ("Right", -1)):
        for b, a in ((sd + "Shoulder", 25), (sd + "UpperArm", 105)):
            k = P.i(b); o = (M[k] @ np.r_[P.bas[k], 1])[:3]; R = np.eye(4); R[:3, :3] = K.rot([0, 0, 1], y * a); R[:3, 3] = o - R[:3, :3] @ o
            for i in range(len(P.ad)):
                if k in ata(P, i): M[i] = R @ M[i]
    D["kol"] = M; return D


def olc_cift(a, b):
    """a altta, b üstte (dict v,f,n). Döner: en derin (m), 1 mm'den derin köşe sayısı, yeri"""
    en, say, yer = 0.0, 0, None
    for alt, ust, isr in ((a, b, 1), (b, a, -1)):
        lo, hi = ust["v"].min(0) - .015, ust["v"].max(0) + .015; m = np.nonzero(((alt["v"] > lo) & (alt["v"] < hi)).all(1))[0]
        if not len(m): continue
        Y = ust.setdefault("Y", K.Yuzey(ust["v"], ust["f"], ust["n"])); q, fi, w, d = Y.yakin(alt["v"][m]); nn = nrm(Y.al(Y.n, fi, w)); r = alt["v"][m] - q; h = (r * nn).sum(1); yan = np.linalg.norm(r - nn * h[:, None], axis=1); h = h * isr; k = (h > .001) & (h < .015) & (yan < .0015) & ((alt["n"][m] * nn).sum(1) > .35)
        if k.any():
            say += int(k.sum()); j = np.argmax(np.where(k, h, 0))
            if h[j] > en: en, yer = float(h[j]), alt["v"][m][j]
    return en, say, yer


def tablo(par, kat, haric, pozl):
    R = {}
    for pz, Mp in pozl.items():
        Q = {}
        for a, p in par.items(): v = K.lbs(p["v"], p["W"], Mp); Q[a] = dict(v=v, f=p["f"], n=K.normaller(v, p["f"]))
        L = sorted(par, key=kat)
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                if kat(a) == kat(b) or haric(a, b) or (Q[a]["v"].min(0) > Q[b]["v"].max(0)).any() or (Q[b]["v"].min(0) > Q[a]["v"].max(0)).any(): continue
                e, s, y = olc_cift(Q[a], Q[b])
                if s: R[(a, b, pz)] = (e * 1000, s, y)
    return R


def yukle(sid, g):
    T = np.load(os.path.join(K.TMP, "o_%s_%s_son.npz" % (sid, g)), allow_pickle=False); par = {}
    for i, a in enumerate(T["pad"]): m = T["pn"] == i; k = -np.ones(len(m), int); k[m] = np.arange(m.sum()); f = T["f"]; par[str(a)] = dict(v=T["v"][m], f=k[f[m[f[:, 0]]]], W=T["W"][m])
    return T, par


def ham(sid, g, T):
    """oyunun ağı, aynı parça adlarıyla"""
    from ayir import parcala, kaynat
    P = OS.Kisi(sid, g); L = parcala(P.ana); par = {}
    for i, a in json.loads(str(T["oyun_ad"])).items(): p = L[int(i)]; v, f, W, n = kaynat(p["v"], p["f"], p["W"].astype(float), p["n"].astype(float)); f = f if (K.normaller(v, f) * n).sum() > 0 else f[:, ::-1]; par[a] = dict(v=v, f=f, W=W)
    return P, par


def kis(a):
    a = a.rstrip("0123456789"); return a[:-2] if a.endswith(("_r", "_l")) else a


def rapor(sid, g):
    T, par = yukle(sid, g); P, eski = ham(sid, g, T); kd = json.loads(str(T["kat"])); hr = json.loads(str(T["haric"])); kat = lambda a: max(((len(k), v) for k, v in kd.items() if a.startswith(k)), default=(0, 50))[1]; ha = lambda a, b: any((a.startswith(x) and b.startswith(y)) or (a.startswith(y) and b.startswith(x)) for x, y in hr); pz = pozlar(P); A, B = tablo(eski, kat, ha, pz), tablo(par, kat, ha, pz); C = {}
    for k in set(A) | set(B): c = C.setdefault((kis(k[0]), kis(k[1]), k[2]), [0, 0, 0, 0, None]); a, b = A.get(k, (0, 0, None)), B.get(k, (0, 0, None)); c[4] = b[2] if b[0] > c[2] else c[4]; c[0], c[1], c[2], c[3] = max(c[0], a[0]), c[1] + a[1], max(c[2], b[0]), c[3] + b[1]
    for k, c in sorted(C.items(), key=lambda t: (-t[1][2], -t[1][0])): print("  %-10s altta %-10s üstte %-6s oyun %5.1f mm (%4d) → blender %5.1f mm (%4d) %s" % (*k, c[0], c[1], c[2], c[3], "" if c[4] is None else np.round(c[4], 3)))
    print("ÖZET", sid, g, "oyunda en derin %.1f mm, %d köşe | blender'da en derin %.1f mm, %d köşe" % (max([c[0] for c in C.values()] + [0]), sum(c[1] for c in C.values()), max([c[2] for c in C.values()] + [0]), sum(c[3] for c in C.values()))); return C


if __name__ == "__main__":
    for g in sys.argv[2]: rapor(sys.argv[1], g)
