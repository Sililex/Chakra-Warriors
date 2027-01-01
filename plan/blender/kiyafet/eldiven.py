"""Eldivenler (2026-12-24): eski iki kaba boru (el + başparmak) ve düz plaka atılır; yenisi bedenin KENDİ elinden kesilir: ağırlık elin ağırlığı, ele birebir oturur.
tak(ad, klasor)  : dosyadaki eldiveni bulur (parmaksız / tam / sargı), rengini alır, yenisini takar. python eldiven.py <i> <n> [set_g,...]   ayakli → ayakli
Çıkarılan köşeler sallanan parça köşelerinden (salla/<ad>.json) sonra gelir: sıra bozulmaz (denetlenir)."""
import sys, os, json, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, ham
from kit import ss, nrm
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
A = json.load(open(ham.R + "kemik.json")); PAR = ("Thumb", "Index", "Middle", "Ring", "Little"); _T = {}
el_k = lambda sd: [i for i, a in enumerate(A) if a.startswith(sd) and (a.endswith("Hand") or any(q in a for q in PAR))]


def adalar(v, f):
    _, g = np.unique(np.round(v, 5), axis=0, return_inverse=True); g = g.ravel(); E = np.concatenate([g[f[:, [0, 1]]], g[f[:, [1, 2]]]]); _, l = connected_components(coo_matrix((np.ones(len(E)), E.T), shape=(g.max() + 1,) * 2), directed=False); return l[g]


def bul(o):
    """eldiven parçaları → tür, renk, plaka rengi, silinecek köşeler. Kol yeni / kol sargısı (köşelerinin çoğu elde olmayan) eldiven değildir"""
    v, f, W, c = o["v"].astype(float), o["f"], o["W"], o["c"][:, :3].astype(float); l = adalar(v, f); sil = np.zeros(len(v), bool); R = {}
    for sd in ("Left", "Right"):
        w = W[:, el_k(sd)].sum(1) > .5; el, plaka, bor = [], [], []
        for k in np.unique(l[w]):
            i = l == k; n, m = i.sum(), (i & w).sum(); r = np.median(c[i], 0)
            if n > 400 or m < .3 * n and n > 80 or r[0] > .85 and r[2] < .7: continue                                                   # kol, ten rengi kol parçası
            ince = np.linalg.svd(v[i] - v[i].mean(0), compute_uv=False)[2] / np.sqrt(n) < .0035; p = W[i][:, el_k(sd)[1:]].sum()
            (plaka if ince and p < .05 * n and n in (73, 96) else bor if n == 72 else el).append(k)
        if el or len(bor) > 3: R[sd] = dict(tur="tam" if len(el) >= 6 else "sargi" if len(bor) > 3 and not el else "parmaksiz", renk=np.median(c[np.isin(l, el or bor)], 0), plaka=np.median(c[np.isin(l, plaka)], 0) if plaka else None); sil |= np.isin(l, el + plaka + (bor if not el else []))
    return R, sil


def terzi(g):
    if g not in _T: _T[g] = Y.Terzi("eld", g)
    return _T[g]


def kur(g, sd, tur, renk, plaka):
    """bir elin eldiveni → [(v, f, n, c, W)]"""
    T = terzi(g); y = Y.YON[sd]; ad = T.P.ad; t, d = T.kol_t(T.v, sd); pw = T.W[:, [i for i, a in enumerate(ad) if "Intermediate" in a or "Distal" in a]].sum(1); bas = T.W[:, [i for i, a in enumerate(ad) if "Thumb" in a]].sum(1); L = []
    agz = 1.84 if tur != "tam" else 1.76; s = np.where((T.v[:, 0] * y > .1) & (T.kolW > .5), (t - agz) * .2, -1)
    if tur != "tam": s = np.minimum(s, (.45 - np.where(bas > .5, pw * .9, pw)) * .03)
    v, f, W, n = K.kes(T.v, T.f, s, T.W, T.n); n = nrm(n); kal = .0030 if tur != "tam" else .0024; v2 = v + n * kal
    if tur == "tam": v2 = v2 + n * (.0006 * ss(1.92, 1.80, T.kol_t(v, sd)[0]))[:, None]
    V, F, src, ast = K.kenarla(v2, f, .0022, .005); tt = T.kol_t(V, sd)[0]; c = np.tile(np.asarray(renk, float), (len(V), 1)); nn = K.normaller(V, F)
    if tur == "sargi": e = T.kol_t(v, sd)[0][src]; k = np.mod(e * 26 + .35 * np.sin(np.arctan2(n[src][:, 1], n[src][:, 2])), 1); c = c * (.80 + .24 * ss(0, .22, k))[:, None]; V = V + nn * (.0012 * ss(0, .5, k) * (1 - ast))[:, None]
    else: c = c * (1 - .28 * ss(.2, .8, ast))[:, None]
    L.append((V, F, K.normaller(V, F), np.clip(c, 0, 1), W[src]))
    J = T.j; a, h = np.array(J[sd + "LowerArm"], float), np.array(J[sd + "Hand"], float); u = nrm((h - a)[None])[0]; Yz = K.Yuzey(v2, f)
    if tur != "sargi":                                                                                                                 # bilek bandı: eldivenin üstünde ince kayış
        b = h - u * .006; P = []
        r = nrm(np.cross(u, [0, 0, 1.0])[None])[0]; q = np.cross(u, r)
        for x in np.linspace(0, 2 * np.pi, 40, endpoint=False):
            yo = r * np.cos(x) + q * np.sin(x); m = b + yo * np.linspace(0, .07, 57)[:, None]; dd = Yz.isaretli(m, 8)[0]; i = np.flatnonzero(dd > 0); P.append(m[i[0]] if len(i) else m[20])
        P = Y.yumusat(np.array(P), 1.6, True); N = nrm(P - P.mean(0)); vv, ff, _ = Y.supur(P, N, np.tile(u, (len(P), 1)), Y.yuvar(.0034, .0120, .0012) - [.0014, .006], True); L.append((vv, ff, K.normaller(vv, ff), np.tile(np.clip(np.asarray(renk) * .62 + .012, 0, 1), (len(vv), 1)), Y.agirlik_kop(T, vv, T.v, T.W)))
    if plaka is not None:                                                                                                              # el sırtı plakası: köşesi yuvarlak, ele oturur
        o1, o2 = np.array(J[sd + "IndexProximal"], float), np.array(J[sd + "LittleProximal"], float); mk = np.array(J[sd + "MiddleProximal"], float); u2 = nrm((mk - h)[None])[0]; yan = o1 - o2; yan = nrm((yan - u2 * (yan @ u2))[None])[0]; dis = np.cross(u2, yan); dis = dis if dis[1] * 1.0 + dis[0] * y > 0 else -dis; mer = h + ((o1 + o2) * .5 * .5 + mk * .5 - h) * .64
        m = 13; x, z = np.meshgrid(np.linspace(-1, 1, m), np.linspace(-1, 1, m), indexing="ij"); kx = x * np.sqrt(1 - z * z * .16); kz = z * np.sqrt(1 - x * x * .16); p0 = mer + yan * (kx * .0175).reshape(-1, 1) + u2 * (kz * .0185).reshape(-1, 1); yu = []
        for p in p0: q = p + dis * np.linspace(-.02, .05, 141)[:, None]; dd = Yz.isaretli(q, 8)[0]; i = np.flatnonzero(dd < 0); yu.append((i[-1] + 1) * .0005 - .02 if len(i) else 0)
        yu = np.array(yu).reshape(m, m); from scipy.ndimage import gaussian_filter as gf; yu = gf(yu, 1.6, mode="nearest"); ke = np.maximum(np.abs(x), np.abs(z)); kab = .0040 * (1 - ss(.80, 1.0, ke)) - .0012 * ss(.90, 1.0, ke) + .0006 * (1 - ss(.55, .62, ke))
        vv = p0 + dis * (yu + kab).reshape(-1, 1); i = np.arange(m * m).reshape(m, m); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); ff = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); nn = K.normaller(vv, ff)
        if (nn @ dis).mean() < 0: ff = ff[:, ::-1]; nn = -nn
        c = np.asarray(plaka) * (1.0 - .30 * ss(.70, .95, ke) - .14 * ((ke > .52) & (ke < .66))).reshape(-1, 1); W_ = np.zeros((len(vv), len(A))); W_[:, A.index(sd + "Hand")] = 1; L.append((vv, ff, nn, np.clip(c, 0, 1), W_))
    for i, (vv, ff, nn, cc, WW) in enumerate(L):                                                                                       # Terzi kolu inik durur, dosya kolu açık: Terzi.yaz ile aynı geri dönüşüm
        w = K.dort(WW); w = w / w.sum(1, keepdims=True); M = np.linalg.inv(np.einsum("ij,jkl->ikl", w, T.MA)); r = np.einsum("ikl,il->ik", M[:, :3, :3], vv) + M[:, :3, 3]; nr = nrm(np.einsum("ikl,il->ik", M[:, :3, :3], nn)); L[i] = (r, ff, nr, cc, w)
    return L


def tak(ad, kl="ayakli", yaz="ayakli"):
    p = ham.R + kl + "/" + ad + ".bin"; o = ham.oku(ad, kl); R, sil = bul(o)
    if not R: return None
    y = ham.R + "salla/" + ad + ".json"
    kal = ~sil
    if os.path.exists(y): kal |= np.arange(len(sil)) <= max(json.load(open(y))["idx"])      # sallanan parçanın sırası bozulmasın: ondan önceki köşe durur, yalnız yüzü silinir
    no = np.cumsum(kal) - 1
    f = o["f"][~sil[o["f"]].any(1)]; X = [(o["v"][kal].astype(float), no[f], o["n"][kal].astype(float), o["c"][kal].astype(float), o["W"][kal].astype(float))]
    for sd, r in R.items():
        for vv, ff, nn, cc, WW in kur(ad[-1], sd, r["tur"], r["renk"], r["plaka"]): X.append((vv, ff, nn, np.c_[cc[:, :3], np.full(len(vv), .88)], WW))
    k = np.cumsum([0] + [len(x[0]) for x in X]); d = open(p, "rb").read(); B0 = json.loads(d[:d.index(b"\n")])
    ham.yaz(ad, *(np.concatenate([x[i] for x in X]) for i in (0, 2, 3, 4)), np.concatenate([x[1] + a for x, a in zip(X, k)]), klasor=yaz); q = ham.R + yaz + "/" + ad + ".bin"; d = open(q, "rb").read(); i = d.index(b"\n"); B = json.loads(d[:i])
    for a in ("ayak_y", "tam"):
        if a in B0: B[a] = B0[a]
    open(q, "wb").write(json.dumps(B).encode() + d[i:]); return {s: (r["tur"], r["plaka"] is not None) for s, r in R.items()}, int(sil.sum()), int(k[-1] - k[1])


if __name__ == "__main__":
    i, n = int(sys.argv[1]), int(sys.argv[2]); S = sys.argv[3].split(",") if len(sys.argv) > 3 else [os.path.basename(p)[:-4] for p in sorted(glob.glob(ham.R + "ayakli_eldiven_once/*.bin"))]; yz = sys.argv[4] if len(sys.argv) > 4 else "ayakli"; kl = sys.argv[5] if len(sys.argv) > 5 else "ayakli_eldiven_once"
    for ad in S[i::n]:
        try: r = tak(ad, kl, yz); r and print("ELD", ad, *r, flush=True)
        except Exception as e: print("ELD HATA", ad, repr(e)[:200], __import__("traceback").format_exc()[-500:], flush=True)
