"""Kıyafetin KENDİ dosyasında baldır sargısı var mı bulur, eskisini çıkarır. Sargı yoksa hiçbir şey eklenmez (kullanıcı kuralı 2026-12-24).
bul(parcalar) → dict(halka=[parça no], ust=sargının üstü (m) | None, renk)   ayikla(parcalar, b) → eski sargısız parçalar
python ayak_tak.py tara <i> <n> : ham/ içindeki bütün kıyafetleri tarar → _tmp/kiyafet_bl/ayak/tara_<i>.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, glob, numpy as np, kit as K, ham
from kit import nrm, ss
from ayir import parcala
AY, DIZ = {"m": .106, "f": .100}, {"m": .562, "f": .530}


def oku(ad, kl): o = ham.oku(ad, kl); o["vd"], o["nd"] = o["v"], o["n"]; return parcala(o)


def bul(L, g):
    ay, diz = AY[g], DIZ[g]; H = []; alt = []
    for i, p in enumerate(L):
        v = p["v"]; lo, hi = v.min(0), v.max(0); m = (lo + hi) / 2; b = hi - lo; c = np.median(p["c"][:, :3], 0)
        if lo[1] < ay - .02 and b[1] < .20: alt.append(i)                                              # ayakta zaten model var
        if b[1] < .085 and ay + .02 < m[1] < diz - .01 and .03 < abs(m[0]) < .15 and .05 < b[0] < .22 and .05 < b[2] < .24: H.append((i, m[0] > 0, hi[1], c))
    s = [[h for h in H if h[1] == y] for y in (True, False)]; acik = [h for h in H if h[3].mean() > .45 and np.ptp(h[3]) < .25]
    var = min(len(s[0]), len(s[1])) >= 4; return dict(halka=[h[0] for h in H] if var else [], ust=float(np.median([max(h[2] for h in t) for t in s])) if var else None, renk=np.median([h[3] for h in H], 0).round(3).tolist() if var else None, acik=len(acik), ayak=alt)


def paca_mi(v, y0):
    """parça bu yükseklikte bacağı saran paça mı (pelerin, etek, cübbe değil)"""
    u = v[np.abs(v[:, 1] - y0) < .035]
    if len(u) < 8: return False
    d = np.hypot(np.abs(u[:, 0]) - .085, u[:, 2] + .02); return bool((d < .135).mean() > .97 and np.median(d) < .112)


def astar_mi(p, b):
    """sargının altına konmuş düz boru: tek renk, seyrek, sargı boyunda. Çıplak baldır ve kaval plakası değil"""
    v, c = p["v"], p["c"][:, :3]; m = np.median(c, 0); ten = np.abs(m - [.9, .72, .58]).max() < .10
    return len(v) < 480 and not ten and np.ptp(np.percentile(c, [15, 85], axis=0), axis=0).max() < .32 and v[:, 1].max() < b["ust"] + .06 and np.ptp(v[:, 1]) > .10 and paca_mi(v, (v[:, 1].min() + v[:, 1].max()) / 2)


def ayikla(L, b, in_=.022):
    """halkalar gider; paçanın sargı rengine boyanmış alt ucu sargının hemen altından kesilir"""
    if not b["halka"]: return L
    O = []; r = np.array(b["renk"]); at = set(b["halka"])
    for i, p in enumerate(L):
        if i in at or astar_mi(p, b): continue
        v = p["v"]; c = p["c"][:, :3]; k = (v[:, 1] < b["ust"] - .02) & (np.abs(v[:, 0]) < .19)
        if v[:, 1].min() < b["ust"] - .06 and v[:, 1].max() > b["ust"] + .08 and k.sum() > 12 and paca_mi(v, b["ust"] - in_):
            p = dict(p); v2, f2, c2, W2, n2 = K.kes(p["v"], p["f"], p["v"][:, 1] - (b["ust"] - in_), p["c"], p["W"], p["n"]); v2, f2, c2, W2, n2 = K.ayikla(v2, f2, c2, W2, n2) if len(f2) else (v2, f2, c2, W2, n2); p.update(v=v2, f=f2, c=c2, W=W2, n=n2)
        O.append(p)
    return O


def paca_agzi(p, A, y0):
    """kesilen paçanın ucu içeri toplanır, sargıya oturur (boş ince kenar kalmaz)"""
    v, f = p["v"], p["f"]; V, F, C, W, N = [v], [f], [p["c"]], [p["W"]], [p["n"]]; nv = len(v)
    for D in K.donguler(f):
        P = v[D]
        if len(D) < 10 or abs(P[:, 1].mean() - y0) > .012: continue
        sd = "Left" if P[:, 0].mean() > 0 else "Right"; a, b = A.j[sd + "LowerLeg"], A.j[sd + "Foot"]; m = b + (a - b) * (y0 - b[1]) / (a[1] - b[1]); d = P - m; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); d = nrm(d); t, _, _ = A.T.Y.isin(np.tile(m, (len(D), 1)), d, .16); t = np.where(np.isfinite(t), t, np.nanmedian(np.where(np.isfinite(t), t, np.nan))) + .0082; sat = [D]
        for k, dy, ton in ((.10, -.0045, 1.0), (.38, -.0085, .97), (.72, -.0080, .88), (1.0, -.0040, .74), (1.0, .0060, .55)): V.append(np.c_[m[0] + d[:, 0] * (r * (1 - k) + np.minimum(t, r) * k), P[:, 1] + dy, m[2] + d[:, 2] * (r * (1 - k) + np.minimum(t, r) * k)]); c = p["c"][D].copy(); c[:, :3] *= ton; C.append(c); w = p["W"][D].astype(float) * (1 - .6 * k); w[:, A.bi(sd + "LowerLeg")] += .6 * k; W.append(w); N.append(np.zeros((len(D), 3))); sat.append(np.arange(len(D)) + nv); nv += len(D)
        for x, y in zip(sat[:-1], sat[1:]): x2, y2 = np.roll(x, -1), np.roll(y, -1); F += [np.stack([x2, x, y], 1), np.stack([x2, y, y2], 1)]
    v, f = np.concatenate(V), np.concatenate(F); n = K.normaller(v, f); n0 = np.concatenate(N); bos = np.linalg.norm(n0, axis=1) < .5; bd = np.zeros(len(v), bool); bd[len(p["v"]):] = True; q = dict(p); q.update(v=v, f=f, c=np.concatenate(C), W=np.concatenate(W), n=np.where((bos | bd)[:, None], n, n0)); return q


def bol_mu(L, A, b):
    """paça sargının üstüne kabarıyor mu (ninja pantolonu); dar paça + yüksek dolak ayrı bir tasarımdır, boyu değişmez"""
    y0 = b["ust"] - .022; O = []
    for sd, y_ in (("Left", 1), ("Right", -1)):
        h, an, d, M, R = A.bacak(sd, y0, y0 + .06); m, r0 = M[5], R[5].mean()
        for p in L:
            v = p["v"]; u = v[(np.abs(v[:, 1] - h[5]) < .012) & (v[:, 0] * y_ > .012)]
            if len(u) > 8 and paca_mi(v, y0): O.append(np.percentile(np.hypot(u[:, 0] - m[0], u[:, 2] - m[2]), 70) - r0)
    return bool(O and max(O) > .013)


def uzat(L, A, b, oran=.40):
    """FORMÜL (kullanıcı 2026-12-24): paça bileğin üstüne iner, sargı kısalır. Diz altı bacak ekseni boyunca uzar, bolluğu korunur"""
    ay, diz = A.ay, A.diz; y0 = b["ust"] - .022; yh = ay + oran * (diz - ay)
    if yh > y0 - .015: return L, b
    ust = diz - .02; k = (ust - yh) / (ust - y0)
    for p in L:
        v = p["v"]
        if (np.abs(v[:, 1] - y0) < 1e-4).sum() < 10: continue
        q = v.copy()
        for sd, y_ in (("Left", 1), ("Right", -1)):
            a_, c_ = A.j[sd + "LowerLeg"], A.j[sd + "Foot"]; m = (v[:, 0] * y_ > 0) & (v[:, 1] < ust); y = v[m, 1]; yn = ust - (ust - y) * k; e = lambda t: c_ + (a_ - c_) * ((t - c_[1]) / (a_[1] - c_[1]))[:, None]; f = 1 - .16 * ss(ust, yh, yn); d = (v[m] - e(y)) * [1, 0, 1]; q[m] = e(yn) * [1, 0, 1] + d * f[:, None] + np.outer(yn, [0, 1, 0])
        n = K.normaller(q, p["f"]); g_ = np.linalg.norm(q - v, axis=1) > 1e-6; p["n"] = np.where(g_[:, None], np.where(((n * p["n"]).sum(1) < 0)[:, None], -n, n), p["n"]); p["v"] = q
    return L, dict(b, ust=yh + .022)


def pay_ver(L, A, b, bol, y0):
    """bol paça sargıdan dışarı açılır, dar paça sargının altına girer (katların sırası korunur)"""
    ust, o = b["ust"], A.o; H = {}
    for sd in ("Left", "Right"): h, an, d, M, R = A.bacak(sd, A.ay + .03, ust + .13); H[sd] = (h, M, R)
    def ic(v, sd):
        h, M, R = H[sd]; i = np.clip((v[:, 1] - h[0]) / (h[1] - h[0]), 0, len(h) - 1.001); i0 = i.astype(int); t = i - i0; m = M[i0] * (1 - t)[:, None] + M[i0 + 1] * t[:, None]; d = v - m; d[:, 1] = 0; r = np.linalg.norm(d, axis=1); q = (np.arctan2(d[:, 0], d[:, 2]) % (2 * np.pi)) / (2 * np.pi) * R.shape[1]; q0 = q.astype(int) % R.shape[1]; w = q - np.floor(q); q1 = (q0 + 1) % R.shape[1]
        return m, d / (r[:, None] + 1e-9), r, (R[i0, q0] * (1 - w) + R[i0, q1] * w) * (1 - t) + (R[i0 + 1, q0] * (1 - w) + R[i0 + 1, q1] * w) * t
    for p in L:
        v = p["v"]
        if (np.abs(v[:, 1] - y0) < 1e-4).sum() < 10:
            # sargının üstündeki plaka / bilek bandı: yeni sargıya yaslanır, ne havada kalır ne gömülür
            if ((v[:, 1] > A.ay + .04) & (v[:, 1] < ust + .06)).mean() > .85 and np.ptp(v[:, 1]) > .03 and np.abs(np.median(p["c"][:, :3], 0) - [.9, .72, .58]).max() > .10 and np.hypot(np.abs(v[:, 0]) - .085, v[:, 2] + .02).max() < .135:
                sd = "Left" if v[:, 0].mean() > 0 else "Right"; m, d, r, R = ic(v, sd); gap = np.percentile(r - R - .0070 * o, 8); r = r - gap + .0015 if abs(gap - .0015) > .002 else r; p["v"] = m * [1, 0, 1] + [0, 1, 0] * v + d * r[:, None]
            continue
        for sd, y_ in (("Left", 1), ("Right", -1)):
            k = (v[:, 0] * y_ > .012) & (v[:, 1] < y0 + .10) & (v[:, 1] > y0 - .01); u = v[k]
            if len(u) < 10: continue
            m, d, r, R = ic(u, sd); dis = R + .0086 * o; yk = r < .15; pass
            if bol: hed = dis + .0034; s_ = ss(y0 + .085, y0 + .035, u[:, 1]); rn = np.where(r < hed, hed - (hed - r) * .12, r)
            else: hed = R + .0024 * o; s_ = ss(ust + .030, ust + .002, u[:, 1]); rn = np.where(r > hed, hed + (r - hed) * .12, r)
            rn = np.where(yk, r + (rn - r) * s_, r); u = m * [1, 0, 1] + [0, 1, 0] * u + d * rn[:, None]; v = v.copy(); v[k] = u
        n = K.normaller(v, p["f"]); g_ = np.linalg.norm(v - p["v"], axis=1) > 1e-5; p["n"] = np.where(g_[:, None], np.where(((n * p["n"]).sum(1) < 0)[:, None], -n, n), p["n"]); p["v"] = v
    return L


def yap(ad, kl, cikis="yenile2"):
    """kıyafetin kendi dosyası → yeni sargılı hâli (yalnız sargısı olan); asıl dosyaya dokunmaz"""
    import ayakkabi as AY_
    g = ad[-1]; L = oku(ad, kl); b = bul(L, g)
    if not b["halka"]: return None
    r = np.percentile(np.concatenate([L[i]["c"][:, :3] for i in b["halka"]]), 88, axis=0); A = AY_.Ayak(g, sargi=r); M = ayikla(L, b); bol = bol_mu(M, A, b); M = M if bol else ayikla(L, b, .05); kesik = any((np.abs(p['v'][:, 1] - (b['ust'] - .022)) < 1e-4).sum() >= 10 for p in M); M, b = uzat(M, A, b) if bol and kesik else (M, b); y0 = b["ust"] - (.022 if bol else .05); M = pay_ver(M, A, b, bol, y0); b = dict(b, bol=bol); O = [paca_agzi(p, A, y0) if bol and (np.abs(p["v"][:, 1] - y0) < 1e-4).sum() > 10 else p for p in M]
    for sd in ("Left", "Right"): A.sargi(sd, y0 + .014 if bol and kesik else b["ust"] + .010)
    # sargı düz bacak duruşunda kuruldu: dinlenme duruşuyla baldırda aynı (bacak=0)
    for q in A.T.parca: O.append(dict(v=q["v"], f=q["f"], c=q["c"], W=q["W"], n=K.normaller(q["v"], q["f"])))
    V, N, C, W, F, n = [], [], [], [], [], 0
    for q in O: V.append(q["v"]); N.append(nrm(np.asarray(q["n"], float))); C.append(q["c"][:, :3]); W.append(q["W"]); F.append(q["f"] + n); n += len(q["v"])
    ham.yaz(ad, *(np.concatenate(x) for x in (V, N, C, W, F)), klasor=cikis); return dict(b, kose=n, ucgen=int(sum(len(x) for x in F)))


def kaynak(ad):
    """yenilenmiş hâli varsa ondan, yoksa oyundaki asıl dosyadan"""
    return next((k for k in ("yenile", "cik", "ham") if os.path.exists(ham.R + k + "/" + ad + ".bin")), "ham")


if __name__ == "__main__" and sys.argv[1] == "hepsi":
    i, n = int(sys.argv[2]), int(sys.argv[3]); T_ = {}; O = {}
    for q in glob.glob(ham.R + "ayak/tara_*.json"): T_.update(json.load(open(q)))
    for ad in sorted(a for a, b in T_.items() if b.get("halka"))[i::n]:
        try: k = kaynak(ad); R = yap(ad, k); O[ad] = dict(kaynak=k, **({"ust": R["ust"], "ucgen": R["ucgen"], "bol": R["bol"], "renk": R["renk"]} if R else {"sargi": "yok"}))
        except Exception as e: O[ad] = {"hata": repr(e)[:160]}
    json.dump(O, open(ham.R + "ayak/yap_%d.json" % i, "w"), default=float)
if __name__ == "__main__" and sys.argv[1] == "yap":
    for x in sys.argv[2:]: kl, ad = x.split(":"); R = yap(ad, kl); print("YAP", ad, None if R is None else (len(R["halka"]), round(R["ust"], 3), "bol" if R["bol"] else "dar", R["ucgen"]))
if __name__ == "__main__" and sys.argv[1] == "tara":
    i, n = int(sys.argv[2]), int(sys.argv[3]); A = sorted(os.path.basename(x)[:-4] for x in glob.glob(ham.R + "ham/*.bin"))[i::n]; O = {}
    for ad in A:
        try: O[ad] = bul(oku(ad, "ham"), ad[-1])
        except Exception as e: O[ad] = {"hata": repr(e)[:120]}
    json.dump(O, open(ham.R + "ayak/tara_%d.json" % i, "w"))
