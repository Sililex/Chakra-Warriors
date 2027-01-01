"""Elle hazırlanan setlerin motoru: ham/<set>_<m|f>.bin → cik/<set>_<m|f>.bin (oyunun kendi ağı düzeltilir; kesim, renk, parça aynı).
elle.py <ad> [ad...] [ayrinti]   ·   sete özel adımlar: elle_ozel.py"""
import os, sys, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(k, "2")
import numpy as np, kit as K, ham, osahne as OS, gecme as GC, duzen as DZ, parca as PR
from kit import nrm, ss
from ayir import bilesen
_B = {}


def beden(g):
    if g not in _B: P = OS.Kisi("set_chunin", g); _B[g] = (P, GC.pozlar(P))
    return _B[g]


def kaynak(v, tol=2e-5): return np.unique(np.round(v / tol).astype(np.int64), axis=0, return_inverse=True)[1].ravel()


def ort(a, inv, n): r = np.zeros((n,) + a.shape[1:]); np.add.at(r, inv, a); return r / np.maximum(np.bincount(inv, minlength=n), 1).reshape((-1,) + (1,) * (a.ndim - 1))


class Parca(dict):
    """ham: hv,hc,hn,hW,hf (renk dikişleri ayrı) + kaynatılmış: r,W,f ; inv: ham → kaynak"""
    def kur(p):
        p["inv"] = kaynak(p["hv"]); n = p["inv"].max() + 1; p["r"] = ort(p["hv"].astype(float), p["inv"], n); p["W"] = ort(p["hW"], p["inv"], n); f = p["inv"][p["hf"]]; p["ok"] = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); p["f"] = f[p["ok"]]; p["_L"] = None; return p
    def L(p):
        if p.get("_L") is None: p["_L"] = K.komsu(p["f"], len(p["r"]))
        return p["_L"]


def oku(ad):
    o = ham.oku(ad); v, f = o["v"].astype(float), o["f"]; inv = kaynak(v); n, l = bilesen(np.zeros((inv.max() + 1, 3)), inv[f]); lt = l[inv[f[:, 0]]]; dyn = o["meta"].get("dyn") or []; dm = np.zeros(len(v), int) - 1
    for i, d in enumerate(dyn): dm[int(d[0]):int(d[1]) + 1] = i
    L = []; sira = np.argsort(lt, kind="stable"); sin = np.r_[0, np.nonzero(np.diff(lt[sira]))[0] + 1, len(lt)]
    for a, b in zip(sin[:-1], sin[1:]): F = f[sira[a:b]]; u, F2 = np.unique(F, return_inverse=True); L.append(Parca(u=u, hv=v[u], hc=o["c"][u], hn=o["n"][u], hW=o["W"][u], hf=F2.reshape(-1, 3), dyn=int(dm[u].max())).kur())
    L.sort(key=lambda p: -len(p["r"]))
    for i in range(len(dyn)):
        a, b = int(dyn[i][0]), int(dyn[i][1]); u = np.arange(a, b + 1); m = (dm[f] == i).all(1)
        if any(p["dyn"] == i and not np.isin(p["u"], u).all() for p in L): raise ValueError("sallanan kumaş başka parçaya kaynaklı")
        L = [p for p in L if p["dyn"] != i] + [Parca(u=u, hv=v[u], hc=o["c"][u], hn=o["n"][u], hW=o["W"][u], hf=f[m] - a, dyn=i).kur()]
    for i, p in enumerate(L):
        p["ad"] = "p%d" % i; p["r0"] = p["r"].copy(); p["alan"] = alan(p); m = K.normaller(p["r"], p["f"]); p["yon"] = 1 if (m[p["inv"]] * p["hn"]).sum() >= 0 else -1; q = p["r"][p["f"]] - p["r"].mean(0); hc = float((np.cross(q[:, 0], q[:, 1]) * q[:, 2]).sum() / 6); kt = float(np.prod(np.maximum(np.ptp(p["r"], axis=0), 1e-4)))
        if len(p["f"]) < 420 and abs(hc) > .4 * kt: p["yon"] = 1 if hc > 0 else -1          # kapalı kutu (kese, toka): dışı hacminden bellidir; dosyada normali içe bakıyor olabilir, yoksa "içeride kalmış" sanılıp silinir (yazılan normal yine oyundaki)
    return o, L


def alan(p): q = p["r"][p["f"]]; return float(np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1).sum() / 2) + 1e-9


def poz(p, M): v = K.lbs(p["r"], p["W"], M); return v, K.normaller(v, p["f"]) * p["yon"]


YON = nrm(np.array([[np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)] for e, n in ((0, 10), (.6, 8), (-.6, 6), (1.35, 1), (-1.35, 1)) for a in np.arange(n) * 2 * np.pi / n + e]))


def ornek(L, ara=.0042, tohum=3):
    rs = np.random.RandomState(tohum); R = []
    for i, p in enumerate(L): q = p["r"][p["f"]]; A = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) / 2; say = np.maximum(1, np.ceil(A / ara ** 2)).astype(int); fi = np.repeat(np.arange(len(A)), say); w = rs.rand(len(fi), 2); s = w.sum(1) > 1; w[s] = 1 - w[s]; R.append((np.full(len(fi), i), fi, np.c_[1 - w.sum(1), w]))
    return tuple(np.concatenate([r[k] for r in R]) for k in range(3))


def nokta(L, V, S): return np.concatenate([(V[i][p["f"][S[1][S[0] == i]]] * S[2][S[0] == i][..., None]).sum(1) for i, p in enumerate(L)])


def tampon(X, px=.006, YN=YON):
    for d in YN:
        r = nrm(np.cross([0, 1, 0] if abs(d[1]) < .95 else [0, 0, 1], d)); u = np.cross(d, r); a = np.floor((np.stack([X @ r, X @ u], 1) + 2.0) / px).astype(np.int64); k = a[:, 0] * 100000 + a[:, 1]; z = X @ d; s = np.lexsort((-z, k)); ks = k[s]; ilk = np.r_[True, ks[1:] != ks[:-1]]; g = np.cumsum(ilk) - 1; on = np.empty(len(z)); on[s] = z[s][ilk][g]; yield d, k, z, on, s[ilk], ks[ilk]


def sira_bul(L, PZ, hv=()):
    """çift çift hangi parça dışta: oyunun kendi ağında çoğunluk ne diyorsa o. Kararsız çift (dikiş) atlanır"""
    M = PZ["durus"]; Q = [poz(p, M) for p in L]; R = {}; rs = np.random.RandomState(1); Y = {}; kut = [(q[0].min(0) - .012, q[0].max(0) + .012) for q in Q]
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            if (i, j) in hv or (j, i) in hv or (kut[i][0] > kut[j][1]).any() or (kut[j][0] > kut[i][1]).any(): continue
            H = []
            for a, b, y in ((i, j, 1), (j, i, -1)):
                v, n = Q[a]; m = np.nonzero(((v > kut[b][0]) & (v < kut[b][1])).all(1))[0]
                if not len(m) or len(L[b]["f"]) < 4: continue
                m = m if len(m) < 500 else rs.choice(m, 500, False); S = Y.setdefault(b, K.Yuzey(Q[b][0], L[b]["f"], Q[b][1])); q, fi, w, _ = S.yakin(v[m], 6); nn = nrm(S.al(S.n, fi, w)); u = v[m] - q; h = (u * nn).sum(1); t = (np.linalg.norm(u - nn * h[:, None], axis=1) < .002) & ((n[m] * nn).sum(1) > .4) & (np.abs(h) < .025); H.append(h[t] * y)
            H = np.concatenate(H) if H else np.zeros(0)
            if len(H) < 8: continue
            s = (H > 0).mean()
            if s >= .68: R[(j, i)] = float(np.median(H))
            elif s <= .32: R[(i, j)] = float(-np.median(H))
    return R


def giren(L, sira, M, pay, gorunur=True):
    """görünen geçmeler: (alt, üst, x, köşe, yön, giriş, yer, yüz)"""
    Q = [poz(p, M) for p in L]; Y = {}; kut = [(q[0].min(0) - .015, q[0].max(0) + .015) for q in Q]; R = []
    for a, b in sira:
        if (kut[a][0] > kut[b][1]).any() or (kut[b][0] > kut[a][1]).any(): continue
        for x, y, isr in ((a, b, 1), (b, a, -1)):
            v, n = Q[x]; m = np.nonzero(((v > kut[y][0]) & (v < kut[y][1])).all(1))[0]
            if not len(m): continue
            S = Y.setdefault(y, K.Yuzey(Q[y][0], L[y]["f"], Q[y][1])); q, fi, w, _ = S.yakin(v[m], 7); nn = nrm(S.al(S.n, fi, w)); u = v[m] - q; h = (u * nn).sum(1); k = (h * isr > -pay) & (h * isr < .015) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .0015) & ((n[m] * nn).sum(1) > .4)
            if k.any(): R.append((a, b, x, m[k], nn[k], h[k] * isr, q[k] + nn[k] * np.maximum(h[k], 0)[:, None], fi[k]))
    if gorunur and R:
        T = K.Yuzey(*PR.birlestir(*[(Q[i][0], p["f"]) for i, p in enumerate(L)])); t = T.isin(np.concatenate([r[6] + r[4] * .003 for r in R]), np.concatenate([r[4] for r in R]), .09)[0]; ac = ~np.isfinite(t); R2 = []; s = 0
        for r in R:
            g = ac[s:s + len(r[3])]; s += len(r[3])
            if g.any(): R2.append(tuple(z[g] if isinstance(z, np.ndarray) else z for z in r))
        R = R2
    return R


def olc(L, sira, PZ, esik=.001):
    en, say, D = 0., 0, {}
    for pz in ("durus", "kosu"):
        for a, b, x, m, nn, h, q, fi in giren(L, sira, PZ[pz], -esik): en = max(en, float(h.max())); say += len(m); e = D.get((a, b), (0, 0, None)); D[(a, b)] = (max(e[0], float(h.max())), e[1] + len(m), q[h.argmax()] if h.max() > e[0] else e[2])
    return en * 1000, say, D


def coz(P, L, sira, PZ, tur=4, pay=.0018, sabit=(), en=.009):
    """küçük parça dışarı çıkar; büyük örtünün altındaki kumaş içeri iner. Kayma yayılır, kumaş yırtılmaz"""
    ilk = [p["r"].copy() for p in L]
    for t in range(tur):
        top = 0
        for M in PZ.values():
            D = {}
            for a, b, x, m, nn, h, q, fi in giren(L, sira, M, pay if t < tur - 1 else pay * .6):
                iste = np.minimum(h + pay, .012); ust = L[b]["alan"] < .6 * L[a]["alan"] or L[a]["dyn"] >= 0
                if L[b if ust else a]["dyn"] >= 0 > L[a if ust else b]["dyn"]: ust = not ust
                ust = ust if L[b if ust else a]["ad"] not in sabit else not ust; hed = b if ust else a; yon = nn if ust else -nn
                if x == hed: I, d = m, yon * iste[:, None]
                else: I = L[hed]["f"][fi].ravel(); d = np.repeat(yon * iste[:, None], 3, 0)
                E, G = D.setdefault(hed, (np.zeros_like(L[hed]["r"]), np.zeros(len(L[hed]["r"])))); g = np.linalg.norm(d, axis=1); s = np.argsort(g); u = g[s] > G[I[s]]; E[I[s][u]] = d[s][u]; G[I[s][u]] = g[s][u]; top += len(m)
            for i, (E, G) in D.items():
                p = L[i]; m = G > 0; A = np.einsum("nb,bij->nij", p["W"][m], M[:, :3, :3]); X = np.zeros_like(E); X[m] = np.linalg.solve(A, E[m][..., None])[..., 0]; N = p.L()
                for _ in range(6): X2 = .86 * (N @ X); X = np.where((np.linalg.norm(X2, axis=1) > np.linalg.norm(X, axis=1))[:, None], X2, X)
                X = np.where(m[:, None], X, .5 * X + .5 * (N @ X)); p["r"] = p["r"] + X
        for i, p in enumerate(L):
            d = p["r"] - ilk[i]; g = np.linalg.norm(d, axis=1)
            if g.max() < 1e-5: continue
            d = d * np.minimum(1, en / np.maximum(g, 1e-9))[:, None]; N = p.L(); d = .5 * d + .5 * (N @ d) if len(d) > 200 and t < tur - 1 else d; p["r"] = ilk[i] + d
        if not top: break


def bedenden(P, L, PZ, pay=.0025, haric=(), en=.008):
    """oyunda bedenin dışında duran kumaş dışında kalır: ten kumaştan çıkmaz (3 poz)"""
    b = P.bod; say = 0; B = {k: K.Yuzey(K.lbs(b["vd"].astype(float), b["W"], M), b["f"]) for k, M in PZ.items()}
    for p in L:
        if p["ad"] in haric or len(p["r"]) < 60: continue
        ilk = p["r"].copy()
        for k, M in PZ.items():
            if k == "kol": continue
            v0, v = K.lbs(p["r0"], p["W"], M), K.lbs(p["r"], p["W"], M); h0, h = B[k].isaretli(v0)[0], B[k].isaretli(v)[0]; iste = np.where(np.abs(h) < .03, np.clip(np.minimum(pay, np.maximum(h0, 0)) - h, 0, .012), 0); m = iste > 1e-4
            if not m.any(): continue
            q, fi, w, _ = B[k].yakin(v[m]); nn = nrm(B[k].al(B[k].n, fi, w)); A = np.einsum("nb,bij->nij", p["W"][m], M[:, :3, :3]); X = np.zeros_like(v); X[m] = np.linalg.solve(A, (nn * iste[m][:, None])[..., None])[..., 0]; N = p.L()
            for _ in range(4): X2 = .85 * (N @ X); X = np.where((np.linalg.norm(X2, axis=1) > np.linalg.norm(X, axis=1))[:, None], X2, X)
            p["r"] = p["r"] + X; say += int(m.sum())
        d = p["r"] - ilk; g = np.linalg.norm(d, axis=1); p["r"] = ilk + d * np.minimum(1, en / np.maximum(g, 1e-9))[:, None]
    return say


def ayir_yuz(p, at):
    """at işaretli yüzleri siler; hiç yüz kalmazsa False"""
    hf = p["hf"][p["ok"]][~at]
    if not len(hf): return False
    u = np.unique(hf); mp = -np.ones(len(p["hv"]), int); mp[u] = np.arange(len(u)); r, r0 = p["r"][p["inv"]][u], p["r0"][p["inv"]][u]
    for k in ("hc", "hn", "hW"): p[k] = p[k][u]
    p["hv"], p["hf"] = r, mp[hf]; p.kur(); p["r0"] = ort(r0, p["inv"], len(p["r"])); return True


def sil(L, PZ, sira, haric=()):
    """hiçbir pozda hiçbir yönden görünmeyen, ya da üstteki kumaşa yapışık duran yüzler; kenarda pay bırakılır"""
    S = ornek(L, .005); gor = np.zeros(len(S[0]), bool)
    for M in PZ.values():
        X = nokta(L, [K.lbs(p["r"], p["W"], M) for p in L], S)
        for d, k, z, on, _, _ in tampon(X): gor |= z > on - .012
    ofs = np.r_[0, np.cumsum([len(p["f"]) for p in L])]; fg = np.zeros(ofs[-1], bool); np.logical_or.at(fg, ofs[S[0]] + S[1], gor); yap = [np.ones(len(p["r"]), bool) for p in L]
    for M in PZ.values():
        Q = [poz(p, M) for p in L]; kut = [(q[0].min(0), q[0].max(0)) for q in Q]; buu = [np.zeros(len(p["r"]), bool) for p in L]
        for (a, b), h0 in sira.items():
            if L[a]["dyn"] >= 0 or h0 > .012 or (kut[a][0] > kut[b][1]).any() or (kut[b][0] > kut[a][1]).any(): continue
            v, n = Q[a]; m = np.nonzero(((v > kut[b][0] - .01) & (v < kut[b][1] + .01)).all(1))[0]
            if len(m): Y = K.Yuzey(Q[b][0], L[b]["f"], Q[b][1]); q, fi, w, _ = Y.yakin(v[m], 7); nn = nrm(Y.al(Y.n, fi, w)); u = v[m] - q; h = (u * nn).sum(1); buu[a][m[(h < .004) & (h > -.012) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .0012) & ((n[m] * nn).sum(1) > .5)]] = True
        yap = [x & y for x, y in zip(yap, buu)]
    say = 0; kal = []
    for i, p in enumerate(L):
        kal.append(p)
        if p["dyn"] >= 0 or len(p["f"]) < 40 or p["ad"] in haric: continue
        A = (p.L() > 0).astype(float); e = max(float(np.linalg.norm(p["r"][p["f"][:, 0]] - p["r"][p["f"][:, 1]], axis=1).mean()), .003); tut = np.zeros(len(p["r"]), bool); tut[p["f"][fg[ofs[i]:ofs[i + 1]]].ravel()] = True; y = yap[i].copy()
        for _ in range(int(np.ceil(.020 / e))): tut |= (A @ tut.astype(float)) > 0
        for _ in range(int(np.ceil(.012 / e))): y &= ~((A @ (~y).astype(float)) > 0)
        at = ((~tut) | y)[p["f"]].all(1); say += int(at.sum())
        if at.any() and not ayir_yuz(p, at): kal.pop()
    return kal, say


def bol(p):
    """parçayı bir kat böler; yeni köşe ait olduğu kenarın ilk köşesinin rengini aynen alır"""
    r = p["r"][p["inv"]]; r0 = p["r0"][p["inv"]]; f = p["hf"][p["ok"]]; u = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); p["hv"], p["hf"], r0, p["hW"], p["hn"] = K.bol(r, f, r0, p["hW"], p["hn"]); p["hc"] = np.concatenate([p["hc"], p["hc"][u[:, 0]]]); p.kur(); p["r0"] = ort(r0, p["inv"], len(p["r"])); p["bol"] = p.get("bol", 0) + 1


def sert(p): return (nrm(ort(p["hn"], p["inv"], len(p["r"])))[p["inv"]] * nrm(p["hn"])).sum(1).min() < .8


def yumusat(L, butce, en=.004, tur=3, dokunma=(), once=()):
    """iri çokgenli kumaş bölünür (bütçe kadar), sonra hafif yumuşatılır; köşe başına en çok 4 mm oynar"""
    aday = [p for p in L if p["dyn"] < 0 and len(p["f"]) >= 90 and p["alan"] > .006 and p["ad"] not in dokunma]; kb = lambda p: float(np.sqrt(alan(p) / len(p["f"])))
    for p in sorted(aday, key=lambda p: (p["ad"] not in once, -kb(p))):
        if kb(p) > .004 and 3 * len(p["f"]) <= butce and (p["ad"] in once or not sert(p)): butce -= 3 * len(p["f"]); bol(p); print("bölündü", p["ad"], len(p["r"]))
    for p in aday:
        q = p["r"]; y = K.duzle(q, p["f"], tur + p.get("bol", 0))
        if any(len(d) >= 24 for d in K.donguler(p["f"])):
            try: y = K.kenar_duz(y, p["f"], .006)
            except Exception as e: print("kenar_duz", p["ad"], e)
        d = y - q; g = np.linalg.norm(d, axis=1, keepdims=True); p["r"] = q + d * np.minimum(1, en / np.maximum(g, 1e-9))


def kesisim(L, PZ, ciftler, tur=10, en=.007):
    """iki kumaşın birbirine girdiği çizgi (kol oyuğu gibi) düzleşir: ince olanın köşeleri, ötekine uzaklığı komşularıyla uyumlu olacak kadar kayar"""
    M = PZ["durus"]; no = {p["ad"]: i for i, p in enumerate(L)}
    for a, b in ciftler:
        if a not in no or b not in no: continue
        p, h_ = L[no[a]], L[no[b]]; v, n = poz(p, M); vb, nb = poz(h_, M); Y = K.Yuzey(vb, h_["f"], nb); m = np.nonzero(((v > vb.min(0) - .03) & (v < vb.max(0) + .03)).all(1))[0]; h, fi, w = Y.isaretli(v[m]); H = np.full(len(v), np.nan); H[m] = h; y_ = np.abs(np.nan_to_num(H, nan=9)) < .03; H = np.where(y_, np.nan_to_num(H), 0); A = (p.L() > 0).astype(float); s = H.copy(); pay = y_.astype(float)
        for _ in range(tur): d = np.maximum(A @ pay, 1e-9); s = np.where(y_ & (A @ pay > 2), .4 * s + .6 * (A @ (s * pay)) / d, s)
        N = np.zeros_like(v); N[m] = nrm(Y.al(Y.n, fi, w)); d = np.clip(s - H, -en, en) * ss(.03, .015, np.abs(H)) * y_; X = np.linalg.solve(np.einsum("nb,bij->nij", p["W"], M[:, :3, :3]), (N * d[:, None])[..., None])[..., 0]; p["r"] = p["r"] + .5 * X + .5 * (p.L() @ X)


def kirp(L, sira, PZ, derin=.001):
    """üstteki parçanın duruşta da koşuda da alttaki kumaşın içinde kalan yüzleri silinir (görünmez); sınır yüzleri kalır"""
    say = 0; N = [np.zeros(len(p["r"]), int) for p in L]
    for pz in ("durus", "kosu"):
        ic = [np.zeros(len(p["r"]), bool) for p in L]
        for a, b, x, m, nn, h, q, fi in giren(L, sira, PZ[pz], -derin):
            if x == b and L[b]["dyn"] < 0: ic[b][m] = True
        N = [n + i for n, i in zip(N, ic)]
    for i, p in enumerate(L):
        at = (N[i] == 2)[p["f"]].all(1)
        if at.any() and at.mean() < .5: ayir_yuz(p, at); say += int(at.sum())
    return say


def ic_al(P, L, ic, ust, pay=.004):
    """üstteki kumaş (yaka, yelek) içeri inince altındaki iç kumaş da arkada onun altında kalır; bedene girmez"""
    if not ic or not ust: return
    v, f = PR.birlestir(*[(L[i]["r"], L[i]["f"]) for i in ust]); b = P.bod
    for i in ic:
        p = L[i]; r = p["r"]; X = np.arange(r[:, 0].min() - .01, r[:, 0].max() + .011, .008); Y = np.arange(r[:, 1].min() - .01, r[:, 1].max() + .011, .008); A = np.stack([DZ.arka(v, f, x, Y) for x in X]); B = np.stack([DZ.arka(b["vd"].astype(float), b["f"], x, Y) for x in X]); fr = np.isfinite(A); A = np.where(fr, A, -9.); B = np.where(np.isfinite(B), B, 9.)
        z = np.minimum(DZ.alan(A, X, Y, r) + pay, DZ.alan(np.clip(B, -1, 1), X, Y, r) - .0015); ot = np.median(b["vd"][(np.abs(b["vd"][:, 1] - r[:, 1].mean()) < .04) & (np.abs(b["vd"][:, 0]) < .08), 2]); d = np.where((r[:, 2] < ot) & (z > -.9), np.clip(z - r[:, 2], 0, .06), 0); N = p.L()
        for _ in range(5): d = np.maximum(d, .9 * (N @ d))
        p["r"] = r + np.c_[d * 0, d * 0, d]


def kanat(L, ad, sinir, ust_y):
    """omuzdan taşan sivri köşe içeri toplanır: |x| sınırı yumuşakça sıkışır"""
    for p in L:
        if p["ad"] in ad:
            x = p["r"][:, 0]; a = np.abs(x); t = np.maximum(a - .72 * sinir, 0); g = .28 * sinir; y_ = .72 * sinir + g * np.tanh(t / g); k = ss(ust_y + .03, ust_y - .01, p["r"][:, 1]); p["r"] = p["r"] + np.c_[(np.sign(x) * y_ - x) * k * (t > 0), x * 0, x * 0]


def halka_kes(L, ad, halka):
    """halkanın yüksekliğinde kalan şerit ucu silinir (halkanın altında kalması gerekirken üstüne çıkıyor)"""
    h = [p for p in L if p["ad"] == halka]
    for p in L:
        if h and p["ad"] in ad: yc = p["r"][p["f"]].max(1)[:, 1]; at = yc < h[0]["r"][:, 1].max() - .004; at.any() and not at.all() and ayir_yuz(p, at)


def bagla(L, PZ, sus):
    """süs parçası (arma, şerit) altındaki kumaşa bağlanır: → her süs için (ev, yüz, ağırlık)"""
    M = PZ["durus"]; B = {}; Q = [poz(p, M) for p in L]
    for i, p in enumerate(L):
        if p["ad"] not in sus: continue
        en = (9, None)
        for j, e in enumerate(L):
            if j == i or e["ad"] in sus or e["dyn"] >= 0 or len(e["r"]) < 200: continue
            v = Q[i][0]
            if (Q[j][0].min(0) - .02 > v.max(0)).any() or (Q[j][0].max(0) + .02 < v.min(0)).any(): continue
            Y = K.Yuzey(Q[j][0], e["f"], Q[j][1]); q, fi, w, d = Y.yakin(v)
            if np.median(np.abs(Y.al(e["W"], fi, w) - p["W"]).sum(1)) > .9: continue                          # başka kemikle hareket eden kumaş ev olamaz (kol süsü duruşta gövdeye yakın durur)
            if np.median(d) < en[0]: en = (float(np.median(d)), (e["ad"], K.Yuzey(e["r"], e["f"]).yakin(p["r"])))
        if en[1] and en[0] < .02: B[p["ad"]] = (en[1][0], en[1][1][0], p["r"].copy())
    return B


def agirlik(L, ciftler, tur=6):
    """üstte duran parça (omuz kapağı), altındaki kumaşların ağırlığını alır: koşuda ve kol kalkınca onlardan ayrı hareket etmez"""
    no = {p["ad"]: i for i, p in enumerate(L)}
    for ust, alt in ciftler:
        for a in ust:
            if a not in no: continue
            p = L[no[a]]; en = np.full(len(p["r"]), 9.); Wn = p["W"].copy()
            for b in alt:
                if b in no: e = L[no[b]]; Y = K.Yuzey(e["r"], e["f"]); q, fi, w, d = Y.yakin(p["r"]); m = d < en; Wn[m] = Y.al(e["W"], fi, w)[m]; en[m] = d[m]
            N = p.L()
            for _ in range(tur): Wn = .5 * Wn + .5 * (N @ Wn)
            p["W"] = Wn / Wn.sum(1, keepdims=True); p["hW"] = p["W"][p["inv"]]


def uc_kes(L, PZ, ad, boy=.034):
    """omuz parçasının koltuk altına sarkan sivri dibi: yalnız arka yarıda 'boy' kadar kesilir, kenarı sonra kenar() temiz eğriye çevirir (çekmek kumaşı buruşturuyordu)"""
    no = {p["ad"]: p for p in L}
    for ust, a in ad:                                                               # a, üstteki omuz parçasının çizgisinden kesilir (altındaki siyah dolgu da aynı yerden)
        p = no[a]; v = K.lbs(p["r"], p["W"], PZ["durus"])
        if a == ust: al, zo = v[:, 1].min(), np.median(v[:, 2])
        t = np.clip((zo + .01 - v[:, 2]) / .035, 0, 1); lim = al + boy * t * t * (3 - 2 * t); at = (v[:, 1] < lim)[p["f"]].all(1) & (t[p["f"]].mean(1) > .05)
        if at.any(): ayir_yuz(p, at); print("sivri uç", p["ad"], int(at.sum()), "yüz kesildi")


def kenar(L, ad, sig=.011):
    """parçanın açık kenarı tek temiz eğri olur (tırtık, sarkan sivri uç gider)"""
    for p in L:
        if p["ad"] in ad:
            try: y = K.kenar_duz(p["r"], p["f"], sig, gev=8); d = y - p["r"]; g = np.linalg.norm(d, axis=1, keepdims=True); p["r"] = p["r"] + d * np.minimum(1, .010 / np.maximum(g, 1e-9))
            except Exception as e: print("kenar", p["ad"], e)


def oturt(L, PZ, ciftler, pay=.0025):
    """üst parça (omuz parçası) altındaki kumaşın pay kadar dışına oturur; kayma yayılır, kenarı tek temiz eğri olur"""
    M = PZ["durus"]; no = {p["ad"]: i for i, p in enumerate(L)}
    for a, b, *ek in ciftler:
        if a not in no or b not in no: continue
        p, e = L[no[a]], L[no[b]]; vb, nb = poz(e, M); Y = K.Yuzey(vb, e["f"], nb); N = p.L(); pay_ = ek[0] if ek else pay
        for t in range(3):
            v, n = poz(p, M); q, fi, w, _ = Y.yakin(v); nn = nrm(Y.al(Y.n, fi, w)); u = v - q; h = (u * nn).sum(1); d = np.where((np.abs(h) < .025) & (np.linalg.norm(u - nn * h[:, None], axis=1) < .004) & ((n * nn).sum(1) > .2), np.clip(pay_ - h, 0, .012), 0)
            for _ in range(6): d = np.maximum(d, .92 * (N @ d))
            for _ in range(3): d = .4 * d + .6 * (N @ d)
            for _ in range(4): nn = nrm(.5 * nn + .5 * (N @ nn))
            p["r"] = p["r"] + np.linalg.solve(np.einsum("nb,bij->nij", p["W"], M[:, :3, :3]), (nn * d[:, None])[..., None])[..., 0]


def yapis(L, ciftler, pay=.0008):
    """havada duran kutu (kese, toka) bütün olarak evinin yüzeyine oturur; şekli değişmez"""
    no = {p["ad"]: i for i, p in enumerate(L)}
    for a, b in ciftler:
        if a not in no or b not in no: continue
        p, e = L[no[a]], L[no[b]]; Y = K.Yuzey(e["r"], e["f"], K.normaller(e["r"], e["f"]) * e["yon"]); h, fi, w = Y.isaretli(p["r"]); i = h.argmin(); n = nrm(Y.al(Y.n, fi, w))[i]; d = float(h[i] - pay)
        if abs(d) < .05: p["r"] = p["r"] - n * d; print("oturdu", a, "%.1f mm" % (d * 1000))


def tasi(L, PZ, B, eski, pay=.0016):
    """süs, evinin kayma alanını yumuşatılmış hâliyle alır (şekli bozulmaz), sonra bütün olarak kumaşın üstüne oturur"""
    from scipy.spatial import cKDTree
    no = {p["ad"]: i for i, p in enumerate(L)}; XK = {}
    for a, (ev, q, r0) in B.items():
        if a not in no or ev not in no: continue
        p, e = L[no[a]], L[no[ev]]; v0, d0 = eski[ev]; ye = K.Yuzey(e["r"], e["f"], K.normaller(e["r"], e["f"]) * e["yon"]); t = cKDTree(v0); _, j = t.query(r0, 1); y0 = K.Yuzey(v0, d0, K.normaller(v0, d0) * e["yon"]); h0 = y0.isaretli(r0)[0]
        g, fi, w = ye.isaretli(r0); n = nrm(ye.al(ye.n, fi, w)); r = r0 + n * (h0 - g)[:, None]; X = r - r0; es = [k for k, z in B.items() if z[0] == ev and k in no]; hr = np.concatenate([B[k][2] for k in es])
        for k in es:                                                                                    # aynı evin süsleri tek alan gibi kayar: iki yarının dikişi açılmaz
            if k != a: g2, f2, w2 = ye.isaretli(B[k][2]); XK[(ev, k)] = nrm(ye.al(ye.n, f2, w2)) * (y0.isaretli(B[k][2])[0] - g2)[:, None]
        XK[(ev, a)] = X; hx = np.concatenate([XK[(ev, k)] for k in es]); dd, jj = cKDTree(hr).query(r0, min(60, len(hr))); gw = np.exp(-(dd / .012) ** 2)[..., None] + 1e-9; X = (hx[jj] * gw).sum(1) / gw.sum(1)
        p["r"] = r0 + X; h = ye.isaretli(p["r"])[0]; k = float(np.percentile(h, 2)); p["r"] = p["r"] + n * np.clip(pay - h, 0, .006)[:, None] if k < pay else p["r"]
        q_, fi, w, _ = ye.yakin(p["r"]); p["W"] = ye.al(e["W"], fi, w)                                       # koşuda da kumaşla birlikte hareket eder
        p["hW"] = p["W"][p["inv"]]


def goruntu(L, M, P, YN, px=.008, ara=.0045):
    S = ornek(L, ara, 5); X = nokta(L, [K.lbs(p["r"], p["W"], M) for p in L], S); c = np.concatenate([p["hc"][p["hf"][p["ok"]][S[1][S[0] == i]][:, 0]][:, :3] for i, p in enumerate(L)]); b = P.bod; d_ = b["vd"]; ky, ka, kx = P.kutu; giz = (d_[:, 1] < ky) & (d_[:, 1] > ka) & (np.abs(d_[:, 0]) < kx); bp = dict(r=K.lbs(d_.astype(float), b["W"], M), f=b["f"][~giz[b["f"]].all(1)]); Xb = nokta([bp], [bp["r"]], ornek([bp], ara, 6)); X = np.concatenate([X, Xb]); c = np.concatenate([c, np.full((len(Xb), 3), -1.)]); return [(ks, c[i], X[i]) for d, k, z, on, i, ks in tampon(X, YN=YN, px=px)]


YER = []


def karsilastir(A, B):
    """delik (kumaşken ten görünen) ve renk değişen piksel oranı"""
    dl = rn = top = 0; YER.clear()
    for (ka, ca, xa), (kb, cb, xb) in zip(A, B): o, i, j = np.intersect1d(ka, kb, return_indices=True); kum = ca[i][:, 0] >= 0; ten = cb[j][:, 0] < 0; YER.append(xb[j][kum & ten]); dl += int((kum & ten).sum()); rn += int((kum & ~ten & (np.abs(ca[i] - cb[j]).max(1) > .16)).sum()); top += int((ca[:, 0] >= 0).sum())
    return dl / max(top, 1), rn / max(top, 1)


def govde_bul(P, L):
    y0, y1 = P.bas[P.i("Spine")][1], P.bas[P.i("Neck")][1] - .06; Y = np.arange(y0, y1, .02); b = P.bod; B = DZ.arka(b["vd"].astype(float), b["f"], 0, Y); en = (-1, None)
    for i, p in enumerate(L):
        if len(p["r"]) < 120 or DZ.govde_payi(P, p) < .6 or p["dyn"] >= 0: continue
        a, o = DZ.arka(p["r"], p["f"], 0, Y), DZ.arka(p["r"], p["f"], .05, Y, 1); m = np.isfinite(a) & np.isfinite(o) & (o > a + .1)
        if m.mean() > .55: en = max(en, (float(np.median((B - a)[m])), i))
    return en[1]


def sirt_olc(P, L, i):
    """esas gövde kumaşında, dinlenmede: 3 cm'de en çok değişim, en açık, kürek boşluğu (cm)"""
    if i is None: return None
    yb = P.bas[P.i("Neck")][1]; Y = np.arange(max(P.bas[P.i("Hips")][1] - .02, L[i]["r"][:, 1].min() + .01), yb - .03, .01); b = P.bod; G = DZ.arka(b["vd"].astype(float), b["f"], 0, Y) - DZ.arka(L[i]["r"], L[i]["f"], 0, Y); d = np.abs(G[3:] - G[:-3]); return float(np.nanmax(d) * 100), float(np.nanmax(G) * 100), float(np.interp(yb - .12 * abs(P.bas[P.i("LeftUpperArm")][0]) / .149, Y, G) * 100)


def yaka_olc(P, L, ana, yaka):
    """yaka alt kenarı gövde kumaşının kaç cm dışında (orta çizgi)"""
    if not yaka or ana is None: return None
    v, f = PR.birlestir(*[(L[i]["r"], L[i]["f"]) for i in yaka]); Y = np.arange(v[:, 1].min(), v[:, 1].max(), .004); a = DZ.arka(v, f, 0, Y); b = DZ.arka(L[ana]["r"], L[ana]["f"], 0, Y); m = np.nonzero(np.isfinite(a) & np.isfinite(b))[0]; return float((b - a)[m[:5]].max() * 100) if len(m) else None


def satir(ad, s0, s1, y0, y1, g0, g1, dl, rn, faz, oran, sn):
    sf = lambda s: "yok" if s is None else "%.1f/%.1f/%.1f" % s; yf = lambda s: "yok" if s is None else "%.1f" % s; k = []
    if s1 and s1[0] > 1.05: k.append("sırt sıçraması %.1f cm" % s1[0])
    if y1 is not None and y1 > 1.05: k.append("yaka alt kenarı %.1f cm" % y1)
    if g1[0] > 1.0: k.append("geçme %.1f mm (%d köşe)" % (g1[0], g1[1]))
    if dl > .003: k.append("delik %.2f%%" % (dl * 100))
    if faz: k.append("fazla renk %d" % faz)
    if rn > .06: k.append("renk kayması %.1f%% (parça gömülmüş olabilir)" % (rn * 100))
    if oran > 1.3: k.append("üçgen %.2f" % oran)
    print("%s | sırt sıçrama/en açık/kürek cm %s → %s | yaka alt kenarı cm %s → %s | görünen geçme mm(köşe) %.1f(%d) → %.1f(%d) | delik %.2f%% renk kayması %.1f%% fazla renk %d | üçgen %.2f | %.0f sn | %s" % (ad, sf(s0), sf(s1), yf(y0), yf(y1), g0[0], g0[1], g1[0], g1[1], dl * 100, rn * 100, faz, oran, sn, "GECTI" if not k else "KALDI " + "; ".join(k)), flush=True); return not k


def isle(ad, yaz=True):
    import elle_ozel as OZ
    t0 = time.time(); P, PZ = beden(ad[-1]); o, L = oku(ad); T0 = len(o["f"]); A = OZ.AYAR.get(ad[:-2], {}); A = A[ad[-1]] if "m" in A else A; no = lambda S: [i for i, p in enumerate(L) if p["ad"] in S]
    A = {**A, **eval("dict(%s)" % os.environ.get("DENE", ""), {"S": OZ.S})}; ana = A.get("ana") or (lambda i: None if i is None else L[i]["ad"])(govde_bul(P, L)); yaka = A.get("yaka", []); sira = sira_bul(L, PZ, {(a, b) for x, y in A.get("haric", []) for a in no(x) for b in no(y)}); g0 = olc(L, sira, PZ); ims = {k: goruntu(L, PZ[k], P, YON[::2]) for k in ("durus", "kosu")}; i0 = (no([ana]) or [None])[0]; s0, y0 = sirt_olc(P, L, i0), yaka_olc(P, L, i0, no(yaka)); isim = [p["ad"] for p in L]
    if ana:
        hr = [i for i, p in enumerate(L) if p["dyn"] >= 0] + no(A.get("sirt_haric", [])); DZ.sirt(P, L, [i0], haric=hr + no(yaka), uzun=A.get("uzun", False)); DZ.sirt(P, L, [i0], no(yaka), no(A.get("kese", [])), no(A.get("kese_ev", [])), haric=[i for i, p in enumerate(L) if p["dyn"] >= 0] + no(A.get("sirt_haric", [])), uzun=A.get("uzun", False), **A.get("sirt", {}))
    if "kanat" in A: kanat(L, *A["kanat"][ad[-1]])
    ic_al(P, L, no(A.get("ic", [])), no(yaka + [ana]))
    if "halka" in A: halka_kes(L, *A["halka"])
    ADIM = lambda a: print("   ", a, "delik/renk %", [np.round(np.array(karsilastir(ims[k], goruntu(L, PZ[k], P, YON[::2]))) * 100, 2).tolist() for k in ims]) if "adim" in sys.argv else None
    ADIM("sirt")
    if "once" in A: A["once"](L, P, PZ)
    L, sl = sil(L, PZ, sira, A.get("sil_haric", ())); ADIM("sil"); BAG = bagla(L, PZ, A.get("sus", [])); ESKI = {p["ad"]: (p["r"].copy(), p["f"].copy()) for p in L if p["ad"] in {b[0] for b in BAG.values()}}; yeni = {p["ad"]: i for i, p in enumerate(L)}; sira = {(yeni[isim[a]], yeni[isim[b]]): h for (a, b), h in sira.items() if isim[a] in yeni and isim[b] in yeni}; yumusat(L, A.get("butce", 1.27) * T0 - sum(len(p["hf"]) for p in L), dokunma=A.get("sus", []) + A.get("aynen", []), once=A.get("bol", []))
    if "sonra" in A: A["sonra"](L, P, PZ)
    ADIM("yumusat"); bedenden(P, L, PZ, haric=A.get("sus", []) + A.get("aynen", []) + A.get("beden_haric", [])); kesisim(L, PZ, A.get("kesisim", [])); ADIM("beden"); agirlik(L, A.get("agirlik", []), A.get("agirlik_tur", 6)); oturt(L, PZ, A.get("oturt", [])); uc_kes(L, PZ, A.get("uc", []), A.get("uc_boy", .034)); kenar(L, A.get("kenar", []), A.get("kenar_sig", .011)); PC = {k: PZ[k] for k in ("durus", "kosu")}; no_ = {p["ad"] for p in L} & set(BAG); sc = {(a, b): h for (a, b), h in sira.items() if L[a]["ad"] not in no_ and L[b]["ad"] not in no_}; coz(P, L, sc, PC, sabit=list(A.get("sabit", ())) + A.get("aynen", []), en=A.get("itme", .006)); tasi(L, PZ, BAG, ESKI); yapis(L, A.get("yapis", [])); [p.update(r=p["r0"].copy()) for p in L if p["ad"] in A.get("aynen", [])]; print("kolun / kumaşın içinde kalan yüz silindi:", kirp(L, sira, PZ)); ADIM("coz"); i1 = (no([ana]) or [None])[0]; s1, y1 = sirt_olc(P, L, i1), yaka_olc(P, L, i1, no(yaka)); g1 = olc(L, sira, PZ); dl, rn = [max(x) for x in zip(*[karsilastir(ims[k], goruntu(L, PZ[k], P, YON[::2])) for k in ims])]
    L.sort(key=lambda p: p["dyn"]); V, N, C, W, F, dyn, nv = [], [], [], [], [], [], 0
    for p in L:
        r = p["r"][p["inv"]]; n = K.normaller(p["r"], p["f"])[p["inv"]] * p["yon"]; n = np.where(((n * nrm(p["hn"])).sum(1) < .55)[:, None] & (not p.get("bol")), nrm(p["hn"]), n)
        for k, x in zip((V, N, C, W, F), (r, n, p["hc"], p["hW"], p["hf"] + nv)): k.append(x)
        if p["dyn"] >= 0: dyn.append([nv, nv + len(r) - 1] + list(o["meta"]["dyn"][p["dyn"]][2:]))
        nv += len(r)
    V, N, C, W, F = (np.concatenate(x) for x in (V, N, C, W, F)); es = {tuple(x) for x in np.unique(np.round(o["c"], 4), axis=0).tolist()}; faz = sum(tuple(x) not in es for x in np.unique(np.round(C, 4), axis=0).tolist()); ok = satir(ad, s0, s1, y0, y1, g0, g1, dl, rn, faz, len(F) / T0, time.time() - t0)
    if yaz: ham.yaz(ad, V, N, C, W, F, dyn or None)
    if "ayrinti" in sys.argv:
        yer = np.concatenate(YER) if YER else np.zeros((0, 3)); u, c_ = np.unique(np.round(yer / .06).astype(int), axis=0, return_counts=True) if len(yer) else (yer, np.zeros(0, int)); print("    delik yeri (koşu)", [(np.round(u[i] * .06, 2).tolist(), int(c_[i])) for i in np.argsort(-c_)[:8]])
        for (a, b), (h, n, q) in sorted(g1[2].items(), key=lambda t: -t[1][0])[:10]: r = lambda i: "%s[%d %02x%02x%02x]" % (L[i]["ad"], len(L[i]["r"]), *(np.median(L[i]["hc"], 0)[:3] * 255).astype(int)); print("    alt", r(a), "üst", r(b), "%.1f mm %d köşe" % (h * 1000, n), np.round(q, 2))
    return ok


if __name__ == "__main__":
    for a in [a for a in sys.argv[1:] if a not in ("ayrinti", "adim")]: isle(a)
