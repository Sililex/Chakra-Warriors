"""Kıyafeti SIFIRDAN modelleme takımı. Oyundaki kıyafet / kaynak çizim yalnız referanstır; burada eski ağdan hiçbir köşe alınmaz.
Kollar 50° aşağıda (A duruşu) modellenir, kumaş Blender'da düşürülür, sonra kemik ağırlığıyla oyunun dinlenme duruşuna (T) geri açılır.
Uzay: +Z ön, +X karakterin solu, +Y yukarı (metre)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np, kit as K, osahne as OS, takim as TK, ham
from kit import ss, nrm, TMP
from scipy.ndimage import gaussian_filter, gaussian_filter1d as g1
from scipy.spatial import cKDTree, ConvexHull
YON = {"Left": 1, "Right": -1}


def smin(a, b, k=.02): m = np.minimum(a, b); return m - k * np.log(np.exp(-(a - m) / k) + np.exp(-(b - m) / k))


class Terzi:
    def __init__(s, sid, g, kol=50, bacak=5):
        s.sid, s.g = sid, g; s.P = P = OS.Kisi("set_chunin", g); b = P.bod; s.W = b["W"]; s.f = b["f"]; s.r = b["vd"].astype(float); s.MA = s.apoz(kol, bacak); s.v, s.n = K.lbs(s.r, s.W, s.MA, b["nd"].astype(float)); s.Y = K.Yuzey(s.v, s.f, s.n)
        s.j = {a: (s.MA[i] @ np.r_[P.bas[i], 1])[:3] for i, a in enumerate(P.ad)}; s.parca = []; ad = P.ad
        s.kolW = s.W[:, [i for i, a in enumerate(ad) if any(q in a for q in ("UpperArm", "LowerArm", "Hand", "Index", "Middle", "Ring", "Little", "Thumb"))]].sum(1); s.kafaW = s.W[:, [ad.index("Head"), ad.index("Neck")]].sum(1); s.bacW = s.W[:, [i for i, a in enumerate(ad) if "Leg" in a or "Foot" in a or "Toes" in a]].sum(1)
        s.o = s.j["Neck"][1] / 1.304                                                       # boy ölçeği (kadın gövde = 1)

    def apoz(s, kol, bacak):
        P = s.P; n = len(P.ad); M = np.tile(np.eye(4), (n, 1, 1)); ek = {}
        for sd, y in YON.items(): ek[sd + "UpperArm"] = K.rot([0, 0, 1], -y * kol); ek[sd + "LowerArm"] = K.rot([0, 1, 0], -y * 10); ek[sd + "UpperLeg"] = K.rot([0, 0, 1], y * bacak)
        for i, a in enumerate(P.ad):
            L = np.eye(4)
            if a in ek: L[:3, :3] = ek[a]; L[:3, 3] = P.bas[i] - ek[a] @ P.bas[i]
            M[i] = (M[P.eb[i]] if P.eb[i] >= 0 else np.eye(4)) @ L
        return M

    # ------------------------------------------------------------ ölçü
    def kol_t(s, p, sd):
        """kol ekseninde yer: 0 omuz, 1 dirsek, 2 bilek; eksene uzaklık"""
        a, b, c = s.j[sd + "UpperArm"], s.j[sd + "LowerArm"], s.j[sd + "Hand"]; O = []
        for u, w in ((a, b), (b, c)): d = w - u; t = ((p - u) @ d) / (d @ d); O.append((t, np.linalg.norm(p - u - np.clip(t, 0, 1)[:, None] * d, axis=1)))
        m = O[0][1] <= O[1][1]; return np.where(m, np.minimum(O[0][0], 1), 1 + np.maximum(O[1][0], 0)), np.minimum(O[0][1], O[1][1])

    def govde_boru(s, y0, y1, pay, adim=.01, na=96, sark=.25, kol=.35):
        """gövdeyi yatay kesitlerle saran, aşağı doğru sarkan boru: kesitin dışbükey örtüsü + pay(y, açı). Döner: y dizisi, açılar, R[y, açı], merkez z"""
        m = (s.kolW < kol) & (s.kafaW < .5); f = s.f[m[s.f].all(1)]; Y = np.arange(y0, y1 + 1e-6, adim); A = np.arange(na) * 2 * np.pi / na; R = np.zeros((len(Y), na)); t = s.v[f]; C = np.zeros(len(Y))
        for i, y in enumerate(Y):
            k = (t[:, :, 1].min(1) < y + .006) & (t[:, :, 1].max(1) > y - .006); q = t[k].reshape(-1, 3); q = q[np.abs(q[:, 1] - y) < .02][:, [0, 2]]
            if len(q) < 8: C[i] = C[i - 1]; R[i] = R[i - 1]; continue
            C[i] = (q[:, 1].min() + q[:, 1].max()) / 2; h = q[ConvexHull(q).vertices] - [0, C[i]]; d = np.stack([np.sin(A), np.cos(A)], 1); e = np.roll(h, -1, 0) - h; nn = np.stack([e[:, 1], -e[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12; u = (h * nn).sum(1); nn = np.where((u < 0)[:, None], -nn, nn); u = np.abs(u)
            c = d @ nn.T; R[i] = np.where(c > 1e-6, u / np.maximum(c, 1e-6), np.inf).min(1)
        C = g1(C, 4, mode="nearest"); R = R + np.array([np.broadcast_to(pay(y, A), na) for y in Y])
        for i in range(len(Y) - 2, -1, -1): R[i] = np.maximum(R[i], R[i + 1] - sark * adim)          # göğüsten / kürekten aşağı kumaş serbest düşer
        R = g1(g1(R, 2.0, axis=0, mode="nearest"), 1.5, axis=1, mode="wrap"); return Y, A, R, C

    def boru_uzak(s, p, B):
        Y, A, R, C = B; i = np.clip((p[:, 1] - Y[0]) / (Y[1] - Y[0]), 0, len(Y) - 1.001); i0 = i.astype(int); t = i - i0; zc = C[i0] * (1 - t) + C[i0 + 1] * t; x, z = p[:, 0], p[:, 2] - zc; a = (np.arctan2(x, z) % (2 * np.pi)) / (2 * np.pi) * len(A); a0 = a.astype(int) % len(A); w = a - np.floor(a); a1 = (a0 + 1) % len(A)
        r = (R[i0, a0] * (1 - w) + R[i0, a1] * w) * (1 - t) + (R[i0 + 1, a0] * (1 - w) + R[i0 + 1, a1] * w) * t; d = np.hypot(x, z) - r
        return np.maximum(d, np.maximum(p[:, 1] - Y[-1], Y[0] - p[:, 1]))

    # ------------------------------------------------------------ kumaş
    def sim(s, ad, v, f, rest, pin, carp=(), **par):
        """Blender kumaş benzetimi; çarpışma = gövde + carp (altta giyilen parçalar: (v, f) listesi) → üst kat alttakinin içine düşmez"""
        S = dict(govde_v=s.v, govde_f=s.f, adlar=np.array([ad])); S.update({ad + "_v": v, ad + "_f": f, ad + "_rest": rest, ad + "_pin": pin, ad + "_par": json.dumps(dict(dict(kare=36, egil=.5, ger=20, kay=6, kutle=.22, mes=.004, kendi=0, kalite=6), **par))}); n = len(s.v); cv, cf = [s.v], [s.f]
        for q in carp: cv.append(q[0]); cf.append(q[1] + n); n += len(q[0])
        S.update({ad + "_carp_v": np.concatenate(cv), ad + "_carp_f": np.concatenate(cf)}); a, b = (os.path.join(TMP, "yeni_%s_%s_%s.npz" % (s.sid, s.g, q)) for q in ("g", "c")); np.savez(a, **S); TK.blender("sim.py", a, b); return np.load(b)[ad]

    # ------------------------------------------------------------ parça ekleme
    def ekle(s, ad, v, f, c, W=None, n=None, tur=10, golge=True):
        """parça listeye girer; c tek renk ya da köşe rengi; W yoksa gövdeden aktarılır"""
        c = np.tile(np.asarray(c, float)[:3], (len(v), 1)) if np.ndim(c) == 1 else np.asarray(c, float)[:, :3]; W = K.agirlik(v, f, s.Y, s.W, tur) if W is None else W; s.parca.append(dict(ad=ad, v=v, f=f, c=c, W=W, n=n, golge=golge)); return s.parca[-1]

    def sade(s, hedef):
        """{parça adı: köşe hedefi} → Blender sadeleştirmesi; renk, ağırlık ve ışık yönü sık ağdan alınır"""
        L = [p for p in s.parca if p["ad"] in hedef and len(p["v"]) > hedef[p["ad"]]]
        if not L: return
        S = dict(adlar=np.array(["p%d" % i for i in range(len(L))])); a, b = (os.path.join(TMP, "yeni_s%s_%s_%s.npz" % (s.sid, s.g, q)) for q in ("g", "c"))
        for i, p in enumerate(L): S.update({"p%d_v" % i: p["v"], "p%d_f" % i: p["f"], "p%d_hedef" % i: hedef[p["ad"]]})
        np.savez(a, **S); TK.blender("sade.py", a, b); O = np.load(b)
        for i, p in enumerate(L): v, f = O["p%d_v" % i], O["p%d_f" % i]; n0 = K.normaller(p["v"], p["f"]) if p["n"] is None else p["n"]; Yz = K.Yuzey(p["v"], p["f"], n0); q, fi, w, _ = Yz.yakin(v, 16); nn = K.normaller(v, f); n1 = nrm(Yz.al(n0, fi, w)); n1 = np.where(((n1 * nn).sum(1) < .3)[:, None], nn, n1); p.update(c=Yz.al(p["c"], fi, w), W=Yz.al(p["W"], fi, w), v=v, f=f, n=n1)

    def yaz(s, ad, klasor="yeni"):
        V, N, C, W, F, n = [], [], [], [], [], 0
        for p in s.parca:
            nn = K.normaller(p["v"], p["f"]) if p["n"] is None else p["n"]; w = K.dort(p["W"]); w = w / w.sum(1, keepdims=True); T = np.linalg.inv(np.einsum("ij,jkl->ikl", w, s.MA)); r = np.einsum("ikl,il->ik", T[:, :3, :3], p["v"]) + T[:, :3, 3]; V.append(r); N.append(nrm(np.einsum("ilk,il->ik", np.einsum("ij,jkl->ikl", w, s.MA)[:, :3, :3], nn))); C.append(np.clip(p["c"], 0, 1)); W.append(w); F.append(p["f"] + n); n += len(r)
        V, N, C, W, F = (np.concatenate(x) for x in (V, N, C, W, F)); ham.yaz(ad, V, N, C, W, F, klasor=klasor); import json as _j; open(ham.R + klasor + "/" + ad + ".parca.json", "w", encoding="utf8").write(_j.dumps([[p["ad"], len(p["v"])] for p in s.parca], ensure_ascii=False)); print("YAZ", ad, "köşe", len(V), "üçgen", len(F), "parça", len(s.parca)); return V, F


# ---------------------------------------------------------------- süpürme (biye, bant, yaka, kemer)
def yeniden(P, n, kapali=False):
    """eğriyi eşit aralıkla n noktaya böler"""
    Q = np.r_[P, P[:1]] if kapali else P; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.arange(n) * u[-1] / n if kapali else np.linspace(0, u[-1], n); return np.stack([np.interp(t, u, Q[:, k]) for k in range(Q.shape[1])], 1)


def yumusat(P, s, kapali=False):
    if s <= 0: return P
    return g1(P, s, axis=0, mode="wrap") if kapali else np.concatenate([P[:1], g1(P, s, axis=0, mode="nearest")[1:-1], P[-1:]])


def supur(P, N, B, prof, kapali=False, uc=True):
    """P eğrisi boyunca kesit süpürür. prof: (N yönünde, B yönünde) noktalar (m,2) ya da (n,m,2); dışarı bakan yüz için saat yönü. Döner v, f, kesit no"""
    n = len(P); prof = np.asarray(prof, float); prof = np.tile(prof, (n, 1, 1)) if prof.ndim == 2 else prof; m = prof.shape[1]; v = (P[:, None] + N[:, None] * prof[:, :, :1] + B[:, None] * prof[:, :, 1:]).reshape(-1, 3); F = []
    i = np.arange(n if kapali else n - 1); j = np.arange(m); I, J = (x.ravel() for x in np.meshgrid(i, j, indexing="ij")); a = I * m + J; b = I * m + (J + 1) % m; c = ((I + 1) % n) * m + (J + 1) % m; d = ((I + 1) % n) * m + J; F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    if uc and not kapali:
        for o, ters in ((0, True), ((n - 1) * m, False)): q = np.arange(1, m - 1); t = np.stack([np.zeros(len(q), int) + o, q + o, q + 1 + o], 1); F = np.concatenate([F, t[:, ::-1] if ters else t])
    vol = np.einsum("ij,ij->i", v[F[:, 0]], np.cross(v[F[:, 1]], v[F[:, 2]])).sum(); F = F if vol > 0 else F[:, ::-1]; return v, F, np.repeat(np.arange(n), m)


def yuvar(kal, en, r=None, k=3):
    """köşeleri yuvarlak dikdörtgen kesit: kal = N yönünde kalınlık (0..kal), en = B yönünde (0..en)"""
    r = min(kal, en) * .45 if r is None else r; O = []
    for (cx, cy, a0) in ((kal - r, en - r, 0), (r, en - r, 90), (r, r, 180), (kal - r, r, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, k)): O.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    return np.array(O)


def levha(G, kal, yuv=.5):
    """ızgara yüzeyden (nu, nv, 3) kapalı kalın levha: ön yüz G, arka yüz G - n*kal, kenarı yuvarlak"""
    nu, nv = G.shape[:2]; du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); n = nrm(np.cross(du, dv).reshape(-1, 3)).reshape(G.shape); fq = K.izgara_yuz(nu, nv); a = G.reshape(-1, 3); b = (G - n * kal).reshape(-1, 3)
    i = np.arange(nu * nv).reshape(nu, nv); L = np.concatenate([i[:, 0], i[-1, 1:], i[-2::-1, -1], i[0, -2:0:-1]]); orta = (G - n * kal / 2).reshape(-1, 3)[L]; ic = np.zeros_like(orta); P = orta; tg = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); dis = nrm(np.cross(tg, n.reshape(-1, 3)[L])); mer = G.reshape(-1, 3).mean(0)
    if ((P - mer) * dis).sum() < 0: dis = -dis
    c = orta + dis * kal * yuv; m = nu * nv; F = [fq, fq[:, ::-1] + m]; q = np.arange(len(L)); r = np.roll(q, -1)
    for A, B in ((L[q], 2 * m + q), (2 * m + q, L[q] + m)): F += [np.stack([A, B, B[r]], 1), np.stack([A, B[r], A[r]], 1)]
    v = np.concatenate([a, b, c]); F = np.concatenate(F); nn = K.normaller(v, fq)[:m]
    if (nn * n.reshape(-1, 3)).sum() < 0: F[:len(fq)] = fq[:, ::-1]; F[len(fq):2 * len(fq)] = fq + m
    # kenar üçgenlerinin yönü ön yüzle tutarlı olsun
    e = set(map(tuple, np.concatenate([F[:len(fq)][:, [0, 1]], F[:len(fq)][:, [1, 2]], F[:len(fq)][:, [2, 0]]]).tolist())); s0 = 2 * len(fq); t = F[s0]
    if any((x, y) in e for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))): F[s0:] = F[s0:, ::-1]
    q = v - v.mean(0); return v, F if np.einsum("ij,ij->i", q[F[:, 0]], np.cross(q[F[:, 1]], q[F[:, 2]])).sum() > 0 else F[:, ::-1]


def kesit(v, f, s):
    """s = 0 eğrileri (yüzey üstünde): kapalı / açık noktalar dizisi listesi"""
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel().reshape(3, -1).T; s = np.where(np.abs(s) < 1e-9, 1e-9, s); k = (s[u[:, 0]] > 0) != (s[u[:, 1]] > 0); t = np.where(k, s[u[:, 0]] / np.where(k, s[u[:, 0]] - s[u[:, 1]], 1), 0)[:, None]; P = v[u[:, 0]] * (1 - t) + v[u[:, 1]] * t
    from collections import defaultdict
    kom = defaultdict(list)
    for tri in inv[k[inv].sum(1) == 2]: a, b = tri[k[tri]]; kom[a].append(b); kom[b].append(a)
    kal = set(kom); O = []
    while kal:
        uc = next((x for x in kal if len(kom[x]) == 1), None); x = uc if uc is not None else next(iter(kal)); L = [x]; kal.discard(x)
        while True:
            y = next((q for q in kom[L[-1]] if q in kal), None)
            if y is None: break
            L.append(y); kal.discard(y)
        O.append((P[L], uc is None))
    return sorted(O, key=lambda q: -len(q[0]))


def serit(Yz, P, en, kal, kapali=False, yuk=0.0, adim=.006, yum=1.5, yon=None):
    """yüzey üstündeki eğriye oturan ince şerit (dikiş, biye, cep ağzı). Döner v, f, no"""
    u = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); P = yumusat(yeniden(P, max(6, int(u / adim)), kapali), yum, kapali); q, fi, w, _ = Yz.yakin(P); N = nrm(Yz.al(Yz.n, fi, w)); T_ = nrm(np.roll(q, -1, 0) - np.roll(q, 1, 0)) if kapali else nrm(np.gradient(q, axis=0)); B = nrm(np.cross(N, T_)); r = kal * .45
    return supur(q + N * yuk, N, B, [(-.002, -en / 2), (kal - r, -en / 2), (kal, -en / 2 + r), (kal, en / 2 - r), (kal - r, en / 2), (-.002, en / 2)], kapali)


def halka(T, Yz, mer, eks, en, kal, yuk=0.0, na=64, egim=(0, 0), yum=2.0, ic=.002):
    """bir uzvu / beli saran kapalı kuşak: mer çevresinde eks'e dik düzlemde ışın atılır, yüzeye oturur. egim: düzlemin yatışı (rad)"""
    eks = nrm(np.asarray(eks, float)[None])[0]; a0 = nrm(np.cross(eks, [0, 0, 1.0])[None])[0]; b0 = np.cross(eks, a0); A = np.arange(na) * 2 * np.pi / na; d = np.cos(A)[:, None] * a0 + np.sin(A)[:, None] * b0; d = nrm(d + eks * (np.cos(A) * egim[0] + np.sin(A) * egim[1])[:, None])
    t, fi, _ = Yz.isin(np.tile(mer, (na, 1)), d, .35); ok = np.isfinite(t); r = np.where(ok, t, np.nan);          # içten dışa: öteki bacağa / kola takılmaz
    r = np.interp(np.arange(na), np.flatnonzero(ok), r[ok], period=na); r = np.maximum(r, g1(r, 3, mode="wrap")); r = g1(r, yum, mode="wrap"); P = mer + d * (r + yuk)[:, None]; k = min(kal, en) * .35
    v, f, no = supur(P, d, np.tile(eks, (na, 1)), [(-ic, -en / 2), (kal - k, -en / 2), (kal, -en / 2 + k), (kal, en / 2 - k), (kal - k, en / 2), (-ic, en / 2)], True); return v, f, no, P, d


def kutu(mer, X, Yy, Z, bx, by, bz, r=.004):
    """köşeleri yuvarlatılmış kutu: X, Yy, Z eksenleri; yarı boylar bx, by, bz"""
    seg = 3; O = []
    for zz, ic in ((-bz, r), (-bz + r, 0), (bz - r, 0), (bz, r)):
        x, y = bx - ic, by - ic; q = []
        for cx, cy, a0 in ((x - r, y - r, 0), (-x + r, y - r, 90), (-x + r, -y + r, 180), (x - r, -y + r, 270)):
            for a in np.radians(np.linspace(a0, a0 + 90, seg)): q.append((cx + r * np.cos(a), cy + r * np.sin(a)))
        O.append([mer + X * a + Yy * b + Z * zz for a, b in q])
    v = np.array(O); m = v.shape[1]; v = v.reshape(-1, 3); F = []
    for i in range(3):
        for j in range(m): a, b, c, d = i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j; F += [(a, b, c), (a, c, d)]
    for j in range(1, m - 1): F += [(0, j + 1, j), (3 * m, 3 * m + j, 3 * m + j + 1)]
    F = np.array(F); vol = np.einsum("ij,ij->i", v[F[:, 0]] - mer, np.cross(v[F[:, 1]] - mer, v[F[:, 2]] - mer)).sum(); return v, F if vol > 0 else F[:, ::-1]


def bol_dongu(L, m):
    """kapalı sınır döngüsünde m (maske) doğru olan en uzun ardışık parça"""
    n = len(L); m = np.asarray(m, bool)
    if m.all(): return L, True
    k = int(np.flatnonzero(~m)[0]); L = np.roll(L, -k); m = np.roll(m, -k); O = []; b = None
    for i in range(n + 1):
        if i < n and m[i]: b = i if b is None else b
        elif b is not None: O.append(L[b:i]); b = None
    return O, False


def agirlik_kop(T, v, vk, Wk):
    """süs parçasının ağırlığı altındaki kumaştan"""
    d, i = cKDTree(vk).query(v, 4); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); return (Wk[i] * w[..., None]).sum(1)
