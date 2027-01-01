"""Kıyafet kiti (numpy/scipy): gövde + poz, uzaklık alanından dikişsiz kumaş ağı, düzgün kesim, kenar kalınlığı, yüzeye oturan parçalar,
ağırlık aktarımı, ters pozla dinlenme duruşuna dönüş, glb yazımı. Uzay: +Z ön, +X karakterin solu, +Y yukarı, metre."""
import os, json, struct
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
import scipy.sparse as sp
ROOT = r"D:\Naruto 3D Game"; TMP = os.path.join(ROOT, "_tmp", "kiyafet_bl")
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
nrm = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


def rot(ax, deg):
    ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); a = np.radians(deg); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


X, Y, Z = np.eye(3)
KISA = {"kalca": "C_Hips", "bel": "C_Spine", "gogus": "C_Chest", "ust": "C_UpperChest", "boyun": "C_Neck", "kafa": "C_Head"}
for s, S in (("l", "L"), ("r", "R")):
    KISA.update({"omuz_" + s: S + "_Shoulder", "kol_" + s: S + "_UpperArm", "onkol_" + s: S + "_LowerArm", "el_" + s: S + "_Hand", "uyluk_" + s: S + "_UpperLeg", "baldir_" + s: S + "_LowerLeg", "ayak_" + s: S + "_Foot", "parmak_" + s: S + "_ToeBase"})
    for p, P in (("bas", "Thumb"), ("isaret", "Index"), ("orta", "Middle"), ("yuzuk", "Ring"), ("serce", "Little")):
        for k in "123": KISA["%s%s_%s" % (p, k, s)] = "%s_%s%s" % (S, P, k)


def parmaklar(b, s, acik=1.0):
    """gevşek el: parmaklar hafif kıvrık (T duruşunda avuç aşağı, parmak ekseni ±X)"""
    y = 1 if s == "l" else -1; r = {}
    for p, a in (("isaret", 16), ("orta", 20), ("yuzuk", 24), ("serce", 27)):
        for k, m in (("1", 0.8), ("2", 1.25), ("3", 0.8)): r["%s%s_%s" % (p, k, s)] = rot(Z, -y * a * m * b)
    r["bas1_" + s] = rot(Y, y * 14 * b) @ rot(Z, -y * 16 * b); r["bas2_" + s] = rot(Y, y * 10 * b)
    return r


def kol_poz(indir, one, dirsek, s, bur=0):
    """indir: kolun aşağı açısı, one: öne açı, dirsek: bükülme (öne)"""
    y = 1 if s == "l" else -1
    omz = rot(Z, -y * indir * 0.10); U = rot(X, -one) @ rot(Z, -y * indir * 0.90)
    return {"omuz_" + s: omz, "kol_" + s: U @ rot(X, bur), "onkol_" + s: rot(Y, -y * dirsek), "el_" + s: rot(Z, -y * 3)}


def durus(a=68):
    p = {}
    for s in "lr":
        y = 1 if s == "l" else -1
        p.update(kol_poz(a, 3, 14, s)); p.update(parmaklar(1.0, s)); p["uyluk_" + s] = rot(Z, y * 3.0) @ rot(Y, y * 6); p["ayak_" + s] = rot(Z, -y * 3.0)
    return p


def kosu():
    """öne eğik koşu: sol bacak önde bükük, sağ arkada; kollar geride"""
    p = {"kalca": rot(X, 14), "bel": rot(X, 6), "gogus": rot(X, 6), "ust": rot(X, 3), "boyun": rot(X, -10), "kafa": rot(X, -10)}
    p.update({"uyluk_l": rot(X, -74), "baldir_l": rot(X, 82), "ayak_l": rot(X, 6), "uyluk_r": rot(X, 22), "baldir_r": rot(X, 48), "ayak_r": rot(X, 26), "parmak_r": rot(X, -20)})
    for s in "lr":
        y = 1 if s == "l" else -1
        p["omuz_" + s] = rot(Z, -y * 5) @ rot(Y, y * 6); p["kol_" + s] = rot(X, 50 if s == "l" else 42) @ rot(Z, -y * 62); p["onkol_" + s] = rot(Y, -y * 16); p.update(parmaklar(1.5, s))
    return p


class Govde:
    def __init__(s, g):
        d = np.load(os.path.join(TMP, "govde_%s.npz" % g), allow_pickle=False); s.g = g; s.d = d
        s.v = d["b_v"]; s.n = nrm(d["b_n"]); s.uv = d["b_uv"]; s.f = d["b_f0"]; s.fs = d["b_f1"]; s.ad = [str(x).replace("J_Bip_", "") for x in d["ad"]]; s.bas = d["bas"]; s.eb = d["ebeveyn"]; nb = len(s.ad)
        s.W = np.zeros((len(s.v), nb)); np.add.at(s.W, (np.arange(len(s.v))[:, None], d["b_J"]), d["b_W"])
        for a, b in (("J_Sec_L_Bust1", "C_UpperChest"), ("J_Sec_L_Bust2", "C_UpperChest"), ("J_Sec_R_Bust1", "C_UpperChest"), ("J_Sec_R_Bust2", "C_UpperChest")):
            pass                                                                                # göğüs kemikleri olduğu gibi kalır
        s.WY = np.zeros((len(d["y_v"]), nb)); np.add.at(s.WY, (np.arange(len(d["y_v"]))[:, None], d["y_J"]), d["y_W"])
    def b(s, k): return s.bas[s.ad.index(KISA[k])]
    def i(s, k): return s.ad.index(KISA.get(k, k))
    def mat(s, poz, kay=(0, 0, 0)):
        R = {s.i(k): m for k, m in poz.items()}; T = [None] * len(s.ad)
        def g(i):
            if T[i] is None:
                L = np.eye(4); L[:3, :3] = R.get(i, np.eye(3)); L[:3, 3] = s.bas[i] - L[:3, :3] @ s.bas[i]
                T[i] = (g(s.eb[i]) if s.eb[i] >= 0 else np.eye(4)) @ L
            return T[i]
        M = np.stack([g(i) for i in range(len(s.ad))]); M[:, :3, 3] += kay; return M


def lbs(v, W, M, n=None, ters=False):
    T = np.einsum("ij,jkl->ikl", W, M)
    if ters: T = np.linalg.inv(T)
    r = np.einsum("ikl,il->ik", T[:, :3, :3], v) + T[:, :3, 3]
    if n is None: return r
    return r, nrm(np.einsum("ilk,il->ik", np.linalg.inv(T[:, :3, :3]), n))


# ---------------------------------------------------------------- ağ işlemleri
def normaller(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v)
    for k in range(3): np.add.at(n, f[:, k], fn)
    return nrm(n)


def komsu(f, nv):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (nv, nv)); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel(); d[d == 0] = 1
    return sp.diags(1 / d) @ A


def sinir(f):
    """sınır kenarları (yönlü)"""
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); k = np.sort(e, 1); _, inv, c = np.unique(k, axis=0, return_inverse=True, return_counts=True)
    return e[c[inv.ravel()] == 1]


def donguler(f):
    e = sinir(f); nx = {int(a): int(b) for a, b in e}; out = []
    while nx:
        a, b = next(iter(nx.items())); L = [a]; del nx[a]
        while b != a and b in nx: L.append(b); b = nx.pop(b)
        out.append(np.array(L))
    return sorted(out, key=len, reverse=True)


def duzle(v, f, n=5, l=0.5, m=-0.53, sabit=None, maske=None):
    A = komsu(f, len(v)); bd = np.unique(sinir(f)); e = sinir(f); v = v.copy()
    Bv = None
    if len(e):
        ee = np.concatenate([e, e[:, ::-1]]); B = sp.csr_matrix((np.ones(len(ee)), (ee[:, 0], ee[:, 1])), (len(v), len(v))); d = np.asarray(B.sum(1)).ravel(); d[d == 0] = 1; Bv = sp.diags(1 / d) @ B
    for _ in range(n):
        for k in (l, m):
            if k == 0: continue
            dv = A @ v - v
            if Bv is not None: dv[bd] = (Bv @ v - v)[bd]
            if sabit is not None: dv[sabit] = 0
            if maske is not None: dv *= maske[:, None]
            v = v + k * dv
    return v


def ayikla(v, f, *at):
    """kullanılmayan köşeleri at"""
    u = np.unique(f); m = -np.ones(len(v), int); m[u] = np.arange(len(u)); return (v[u], m[f]) + tuple(a[u] for a in at)


def kes(v, f, s, *at):
    """s > 0 kalan taraf; sınır eş değer çizgisinden düzgün geçer"""
    s = np.asarray(s, float).copy(); s[np.abs(s) < 1e-7] = 1e-7; V = [v]; AT = [[a] for a in at]; nv = len(v); yeni = {}; ek = []; F = []
    ic = s[f] > 0; c = ic.sum(1); F.append(f[c == 3])
    def orta(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in yeni: yeni[k] = nv + len(ek); ek.append(k)
        return yeni[k]
    F2 = []
    for t, q in zip(f[(c == 1) | (c == 2)], ic[(c == 1) | (c == 2)]):
        if q.sum() == 1:
            i = int(np.argmax(q)); a, b, d = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; F2.append((a, orta(a, b), orta(a, d)))
        else:
            i = int(np.argmin(q)); a, b, d = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; p, r = orta(a, b), orta(a, d); F2 += [(p, b, d), (p, d, r)]
    if F2: F.append(np.array(F2, int))
    if ek:
        e = np.array(ek); t = (s[e[:, 0]] / (s[e[:, 0]] - s[e[:, 1]]))[:, None]
        V.append(v[e[:, 0]] * (1 - t) + v[e[:, 1]] * t)
        for A_, a in zip(AT, at): A_.append(a[e[:, 0]] * (1 - t) + a[e[:, 1]] * t if a.ndim > 1 else a[e[:, 0]] * (1 - t[:, 0]) + a[e[:, 1]] * t[:, 0])
    return ayikla(np.concatenate(V), np.concatenate(F), *[np.concatenate(a) for a in AT])


def parcalar(f, nv):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]]); return sp.csgraph.connected_components(sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (nv, nv)), False)


def en_buyuk(v, f, *at, en_az=0.05):
    n, l = parcalar(f, len(v)); c = np.bincount(l[f[:, 0]], minlength=n); k = c >= en_az * c.max(); return ayikla(v, f[k[l[f[:, 0]]]], *at)


def bol(v, f, *at):
    """her üçgeni dörde böl (orta nokta) ve hafif Loop düzeltmesi"""
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel(); n = len(f); nv = len(v)
    a, b, c = nv + inv[:n], nv + inv[n:2 * n], nv + inv[2 * n:]
    F = np.concatenate([np.stack([f[:, 0], a, c], 1), np.stack([a, f[:, 1], b], 1), np.stack([c, b, f[:, 2]], 1), np.stack([a, b, c], 1)])
    ad = lambda A: np.concatenate([A, (A[u[:, 0]] + A[u[:, 1]]) / 2])
    return (ad(v), F) + tuple(ad(q) for q in at)


def izgara_yuz(nu, nv, kapali=False):
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv if kapali else nv - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); k = (j + 1) % nv
    a, b, c, d = i * nv + j, i * nv + k, (i + 1) * nv + k, (i + 1) * nv + j
    return np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])


# ---------------------------------------------------------------- uzaklık alanı
try:                                                                          # derlenmiş çekirdek (numba): sonuç aynı, 5-10 kat hızlı; Blender'ın Python'unda numba yok, orada numpy yolu çalışır
    if os.environ.get("NUMBASIZ"): raise ImportError
    from numba import njit

    @njit(cache=True, nogil=True)
    def _yk(v, f, p, I):
        n, k = I.shape; Q = np.empty((n, 3)); FI = np.empty(n, np.int64); W = np.empty((n, 3)); DD = np.empty(n)
        for r in range(n):
            en = np.inf; px, py, pz = p[r, 0], p[r, 1], p[r, 2]; FI[r] = I[r, 0]
            for j in range(k):
                t = I[r, j]; a0, a1, a2 = f[t, 0], f[t, 1], f[t, 2]; ax, ay, az = v[a0, 0], v[a0, 1], v[a0, 2]
                bx, by, bz = v[a1, 0] - ax, v[a1, 1] - ay, v[a1, 2] - az; cx, cy, cz = v[a2, 0] - ax, v[a2, 1] - ay, v[a2, 2] - az; qx, qy, qz = px - ax, py - ay, pz - az
                d1 = bx * qx + by * qy + bz * qz; d2 = cx * qx + cy * qy + cz * qz; aa = bx * bx + by * by + bz * bz; bb = cx * cx + cy * cy + cz * cz; g = bx * cx + by * cy + bz * cz; den = aa * bb - g * g + 1e-18
                vv = (bb * d1 - g * d2) / den; ww = (aa * d2 - g * d1) / den; uu = 1 - vv - ww
                if not (vv >= 0 and ww >= 0 and uu >= 0):
                    t1 = min(max(d1 / (aa + 1e-18), 0.), 1.); e1 = (qx - bx * t1) ** 2 + (qy - by * t1) ** 2 + (qz - bz * t1) ** 2
                    ex, ey, ez = cx - bx, cy - by, cz - bz; t2 = min(max(((qx - bx) * ex + (qy - by) * ey + (qz - bz) * ez) / (ex * ex + ey * ey + ez * ez + 1e-18), 0.), 1.); e2 = (qx - bx - ex * t2) ** 2 + (qy - by - ey * t2) ** 2 + (qz - bz - ez * t2) ** 2
                    t3 = min(max(d2 / (bb + 1e-18), 0.), 1.); e3 = (qx - cx * t3) ** 2 + (qy - cy * t3) ** 2 + (qz - cz * t3) ** 2
                    if e1 <= e2 and e1 <= e3: uu, vv, ww = 1 - t1, t1, 0.
                    elif e2 <= e3: uu, vv, ww = 0., 1 - t2, t2
                    else: uu, vv, ww = 1 - t3, 0., t3
                x, y, z = bx * vv + cx * ww, by * vv + cy * ww, bz * vv + cz * ww; e = (x - qx) ** 2 + (y - qy) ** 2 + (z - qz) ** 2
                if e < en: en = e; FI[r] = t; W[r, 0], W[r, 1], W[r, 2] = uu, vv, ww; Q[r, 0], Q[r, 1], Q[r, 2] = x + ax, y + ay, z + az
            DD[r] = np.sqrt(en)
        return Q, FI, W, DD

    @njit(cache=True, nogil=True)
    def _is(v, f, lo, hi, o, d, sira, uzak, u):
        n = len(o); T = np.full(n, np.inf); FI = np.zeros(n, np.int64); BW = np.zeros((n, 3)); BW[:, 0] = 1; K = np.empty(len(f), np.int64)
        for b in range(0, n, 48):
            I = sira[b:b + 48]; l0 = l1 = l2 = np.inf; h0 = h1 = h2 = -np.inf
            for r in I:
                for e in (0., u):
                    x, y, z = o[r, 0] + d[r, 0] * e, o[r, 1] + d[r, 1] * e, o[r, 2] + d[r, 2] * e
                    l0 = min(l0, x); l1 = min(l1, y); l2 = min(l2, z); h0 = max(h0, x); h1 = max(h1, y); h2 = max(h2, z)
            l0 -= 1e-4; l1 -= 1e-4; l2 -= 1e-4; h0 += 1e-4; h1 += 1e-4; h2 += 1e-4; m = 0
            for t in range(len(f)):
                if lo[t, 1] <= h1 and hi[t, 1] >= l1 and lo[t, 0] <= h0 and hi[t, 0] >= l0 and lo[t, 2] <= h2 and hi[t, 2] >= l2: K[m] = t; m += 1
            for r in I:
                ox, oy, oz, dx, dy, dz = o[r, 0], o[r, 1], o[r, 2], d[r, 0], d[r, 1], d[r, 2]; en = np.inf
                x0, x1 = min(ox, ox + dx * u) - 1e-4, max(ox, ox + dx * u) + 1e-4; y0, y1 = min(oy, oy + dy * u) - 1e-4, max(oy, oy + dy * u) + 1e-4; z0, z1 = min(oz, oz + dz * u) - 1e-4, max(oz, oz + dz * u) + 1e-4
                for q in range(m):
                    t = K[q]
                    if lo[t, 0] > x1 or hi[t, 0] < x0 or lo[t, 1] > y1 or hi[t, 1] < y0 or lo[t, 2] > z1 or hi[t, 2] < z0: continue
                    a0, a1, a2 = f[t, 0], f[t, 1], f[t, 2]; ax, ay, az = v[a0, 0], v[a0, 1], v[a0, 2]; bx, by, bz = v[a1, 0] - ax, v[a1, 1] - ay, v[a1, 2] - az; cx, cy, cz = v[a2, 0] - ax, v[a2, 1] - ay, v[a2, 2] - az
                    hx, hy, hz = dy * cz - dz * cy, dz * cx - dx * cz, dx * cy - dy * cx; A = bx * hx + by * hy + bz * hz
                    if abs(A) < 1e-14: A = 1e-14
                    sx, sy, sz = ox - ax, oy - ay, oz - az; uu = (sx * hx + sy * hy + sz * hz) / A
                    if uu < -1e-6 or uu > 1 + 1e-6: continue
                    qx, qy, qz = sy * bz - sz * by, sz * bx - sx * bz, sx * by - sy * bx; vv = (dx * qx + dy * qy + dz * qz) / A
                    if vv < -1e-6 or uu + vv > 1 + 1e-6: continue
                    w = (cx * qx + cy * qy + cz * qz) / A
                    if w > 0 and w < uzak and w < en: en = w; T[r] = w; FI[r] = t; BW[r, 0], BW[r, 1], BW[r, 2] = 1 - uu - vv, uu, vv
        return T, FI, BW
except ImportError: _yk = _is = None


class Yuzey:
    """üçgen ağa en yakın nokta / ışın (KD ağacı + aday üçgenler)"""
    def __init__(s, v, f, n=None, at=None):
        s.v, s.f = v, f; s.at = at; s.c = (v[f[:, 0]] + v[f[:, 1]] + v[f[:, 2]]) / 3; s.t = cKDTree(s.c, balanced_tree=False, compact_nodes=False)
        if n is not None: s.n = n
    def __getattr__(s, k):                                                     # normal ve yarıçap yalnız istenince hesaplanır
        if k == "n": s.n = normaller(s.v, s.f); return s.n
        if k == "r": s.r = np.linalg.norm(s.v[s.f] - s.c[:, None], axis=2).max(); return s.r
        raise AttributeError(k)
    def yakin(s, p, k=10):
        d, i = s.t.query(p, k=min(k, len(s.f)), workers=1)
        if _yk is not None and i.ndim == 2: return _yk(np.ascontiguousarray(s.v, float), np.ascontiguousarray(s.f, np.int64), np.ascontiguousarray(p, float), np.ascontiguousarray(i, np.int64))
        a, b, c = (s.v[s.f[i][..., q]] for q in range(3)); P = p[:, None]
        # nokta-üçgen en yakın (izdüşüm + kenar kırpma)
        ab, ac, ap = b - a, c - a, P - a; d1 = (ab * ap).sum(-1); d2 = (ac * ap).sum(-1); aa = (ab * ab).sum(-1); bb = (ac * ac).sum(-1); g = (ab * ac).sum(-1); den = aa * bb - g * g + 1e-18
        vv = (bb * d1 - g * d2) / den; ww = (aa * d2 - g * d1) / den; uu = 1 - vv - ww; ic = (vv >= 0) & (ww >= 0) & (uu >= 0)
        def kenar(o, e):
            t = np.clip(((P - o) * e).sum(-1) / ((e * e).sum(-1) + 1e-18), 0, 1); return t, np.linalg.norm(P - o - e * t[..., None], axis=-1)
        t1, e1 = kenar(a, ab); t2, e2 = kenar(b, c - b); t3, e3 = kenar(a, ac)
        w = np.stack([uu, vv, ww], -1); z = np.zeros_like(t1); E = np.stack([e1, e2, e3], -1); m = E.argmin(-1)
        kw = np.where((m == 0)[..., None], np.stack([1 - t1, t1, z], -1), np.where((m == 1)[..., None], np.stack([z, 1 - t2, t2], -1), np.stack([1 - t3, z, t3], -1)))
        w = np.where(ic[..., None], w, kw); q = a * w[..., :1] + b * w[..., 1:2] + c * w[..., 2:]; D = np.linalg.norm(q - P, axis=-1); j = D.argmin(1); r = np.arange(len(p))
        return q[r, j], i[r, j], w[r, j], D[r, j]
    def al(s, A, fi, w): return (A[s.f[fi]] * (w[..., None] if A.ndim > 1 else w)).sum(1)
    def isaretli(s, p, k=10):
        q, fi, w, d = s.yakin(p, k); n = s.al(s.n, fi, w); return d * np.where(((p - q) * n).sum(1) >= 0, 1, -1), fi, w
    def isin(s, o, d, uzak=1.0):
        """o + t d; ilk çarpan (en küçük t); çarpmayan t=inf. Işınlar bölgesel öbeklenir, üçgenler kutuyla elenir."""
        o = np.asarray(o, float); d = np.broadcast_to(np.asarray(d, float), o.shape); T = np.full(len(o), np.inf); FI = np.zeros(len(o), int); BW = np.zeros((len(o), 3)); BW[:, 0] = 1
        if not hasattr(s, "lo"): P = s.v[s.f]; s.lo, s.hi = P.min(1), P.max(1)
        m = o + d * min(uzak, 0.3) * 0.5; h = np.floor((m - m.min(0)) / 0.05).astype(int); sira = np.lexsort((h[:, 2], h[:, 0], h[:, 1])); u = min(uzak, 3.0)
        if _is is not None: return _is(np.ascontiguousarray(s.v, float), np.ascontiguousarray(s.f, np.int64), np.ascontiguousarray(s.lo, float), np.ascontiguousarray(s.hi, float), np.ascontiguousarray(o), np.ascontiguousarray(d), sira.astype(np.int64), float(uzak), float(u))
        for b in range(0, len(o), 192):
            I = sira[b:b + 192]; O, D = o[I], d[I]; uc = O + D * u; l = np.minimum(O, uc).min(0) - 1e-4; r_ = np.maximum(O, uc).max(0) + 1e-4; k = np.nonzero(((s.lo <= r_) & (s.hi >= l)).all(1))[0]
            if not len(k): continue
            a = s.v[s.f[k, 0]]; e1 = s.v[s.f[k, 1]] - a; e2 = s.v[s.f[k, 2]] - a; O, D = O[:, None], D[:, None]; hh = np.cross(D, e2); A = (e1 * hh).sum(-1); A = np.where(np.abs(A) < 1e-14, 1e-14, A); S = O - a
            uu = (S * hh).sum(-1) / A; q = np.cross(S, e1); v_ = (D * q).sum(-1) / A; t = (e2 * q).sum(-1) / A
            t = np.where((uu >= -1e-6) & (v_ >= -1e-6) & (uu + v_ <= 1 + 1e-6) & (t > 0) & (t < uzak), t, np.inf); j = t.argmin(1); r = np.arange(len(j)); T[I] = t[r, j]; ok = np.isfinite(t[r, j]); FI[I] = k[j]; BW[I[ok]] = np.stack([1 - uu[r, j] - v_[r, j], uu[r, j], v_[r, j]], 1)[ok]
        return T, FI, BW


def yuzey_aglari(S, o, h):
    """naive surface nets: S < 0 iç"""
    ic = S < 0; nx, ny, nz = S.shape; c = np.zeros((nx - 1, ny - 1, nz - 1), int)
    K = [(a, b, d) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
    al = lambda A, k: A[k[0]:nx - 1 + k[0], k[1]:ny - 1 + k[1], k[2]:nz - 1 + k[2]]
    for k in K: c += al(ic, k)
    akt = (c > 0) & (c < 8); idx = -np.ones(akt.shape, int); I = np.argwhere(akt); idx[akt] = np.arange(len(I)); P = np.zeros((len(I), 3)); N = np.zeros(len(I))
    for a in K:
        for ax in range(3):
            if a[ax] == 1: continue
            b = list(a); b[ax] = 1; sa = S[tuple((I + a).T)]; sb = S[tuple((I + b).T)]; m = (sa < 0) != (sb < 0); t = np.where(m, sa / np.where(m, sa - sb, 1), 0)
            q = np.array(a, float)[None] + t[:, None] * np.eye(3)[ax]; P[m] += q[m]; N[m] += 1
    v = o + (I + P / N[:, None]) * h; F = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[ax] = slice(0, -1); s1[ax] = slice(1, None)
        A, B = ic[tuple(s0)], ic[tuple(s1)]; E = np.argwhere(A != B); E = E[(E[:, u] > 0) & (E[:, w] > 0) & (E[:, u] < S.shape[u] - 1) & (E[:, w] < S.shape[w] - 1)]
        yon = A[tuple(E.T)]; du = np.eye(3, dtype=int)[u]; dw = np.eye(3, dtype=int)[w]
        q = np.stack([idx[tuple((E - du - dw).T)], idx[tuple((E - dw).T)], idx[tuple(E.T)], idx[tuple((E - du).T)]], 1); q = np.where(yon[:, None], q, q[:, ::-1]); F.append(q)
    q = np.concatenate(F); return v, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def sdf_ag(fonk, lo, hi, h=0.009, yum=1.4, duz=4):
    """fonk(p) -> işaretli uzaklık; ızgarada yumuşatılır (kumaş çukuru köprüler)"""
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[k] + np.arange(n[k]) * h for k in range(3)], indexing="ij"), -1)
    S = fonk(g.reshape(-1, 3)).reshape(n)
    if yum: S = gaussian_filter(S, yum)
    v, f = yuzey_aglari(S, lo, h); return duzle(v, f, duz), f


# ---------------------------------------------------------------- kalınlık / kenar
def kenarla(v, f, kal=0.004, ic=0.045, renk=None, haric=None, W=None, rulo=1.35, adim=5, u=None):
    """her sınır döngüsüne kıvrılmış kenar + içeri dönen astar şeridi. Döner: v, f, ek bilgisi (kaynak köşe no, astar 0..1)"""
    n = normaller(v, f); V = [v]; F = [f]; src = [np.arange(len(v))]; ast = [np.zeros(len(v))]; nv = len(v); Yz = Yuzey(v, f, n)
    for L in donguler(f):
        if haric is not None and haric(v[L]): continue
        m = len(L)
        if m < 6: continue
        P = v[L]; Nn = n[L]; T = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); dis = nrm(np.cross(T, Nn))             # sınır yönü: iç solda → dışa bakan
        for _ in range(3): dis = nrm(dis + np.roll(dis, 1, 0) + np.roll(dis, -1, 0)); Nn = nrm(Nn + np.roll(Nn, 1, 0) + np.roll(Nn, -1, 0))
        r = kal * rulo / 2; satir = [L]
        prof = [(r * np.sin(a) * 0.9, -r + r * np.cos(a) + (kal * 0.28 * np.sin(a))) for a in np.linspace(0.35, np.pi, adim)]              # (dışa, normale)
        prof += [(-ic * t, -2 * r - 0.001 * t) for t in ((0.5, 1.0) if ic < 0.08 else (0.33, 0.66, 1.0))]
        for a, b in prof:
            if a < 0:                                                                                # astar yüzeyin kendisini izler: köşelerde kıymık çıkmaz
                q, fi, w, _ = Yz.yakin(P + dis * a); q = gauss_donen(q); V.append(q + nrm(Yz.al(n, fi, w)) * b)
            else: V.append(P + dis * a + Nn * b)
            src.append(L); ast.append(np.full(m, 1.0 if a < 0 else 0.35)); satir.append(np.arange(m) + nv); nv += m
        for A, B in zip(satir[:-1], satir[1:]):
            A2, B2 = np.roll(A, -1), np.roll(B, -1); F.append(np.stack([A2, A, B], 1)); F.append(np.stack([A2, B, B2], 1))
    return np.concatenate(V), np.concatenate(F), np.concatenate(src), np.concatenate(ast)


def kenar_duz(v, f, sig=0.009, adim=0.004, gev=6, haric=None):
    """kesim kenarındaki basamakları alır: sınır döngüsü yay uzunluğunda yumuşar, yüzeye geri oturur, iç köşeler uyum sağlar"""
    from scipy.ndimage import gaussian_filter1d as g1
    Y0 = Yuzey(v.copy(), f); v = v.copy(); bd = []
    for L in donguler(f):
        if len(L) < 8 or (haric is not None and haric(v[L])): continue
        P = v[L]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]; n = max(int(u[-1] / adim), 12); t = np.arange(n) * u[-1] / n; Q = np.stack([np.interp(t, u, np.r_[P[:, k], P[:1, k]]) for k in range(3)], 1); s = sig / (u[-1] / n)
        G = g1(Q, s, axis=0, mode="wrap"); G = G + (Q.mean(0) - G.mean(0)) * 0; G2 = g1(G, s, axis=0, mode="wrap"); G = G + (G - G2) * 0.9                              # büzülmeyi geri ver
        v[L] = np.stack([np.interp(u[:-1], np.r_[t, u[-1]], np.r_[G[:, k], G[:1, k]]) for k in range(3)], 1); q, _, _, _ = Y0.yakin(v[L]); v[L] = q; bd.append(L)
    if bd:
        b = np.unique(np.concatenate(bd)); A = komsu(f, len(v)); m = np.zeros(len(v)); m[b] = 1
        for _ in range(4): m = np.maximum(m, A @ m)
        m[b] = 0; m = np.clip(m * 3, 0, 1)
        for _ in range(gev): v = v + (0.6 * m)[:, None] * (A @ v - v)
        k = m > 0; q, _, _, _ = Y0.yakin(v[k]); v[k] = q
    return v


def gauss_donen(q):
    for _ in range(2): q = 0.5 * q + 0.25 * (np.roll(q, 1, 0) + np.roll(q, -1, 0))
    return q


def cift_yuz(v, f, kal=0.004, rulo=1.3, adim=4):
    """tam çift yüzlü kumaş (pelerin): dış + iç + kıvrık kenar"""
    n = normaller(v, f); m = len(v); V = [v, v - n * kal]; F = [f, f[:, ::-1] + m]; src = [np.arange(m)] * 2; ast = [np.zeros(m), np.ones(m)]; nv = 2 * m
    for L in donguler(f):
        P = v[L]; Nn = n[L]; T = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); dis = nrm(np.cross(T, Nn)); satir = [L]
        for a in np.linspace(0, np.pi, adim + 2)[1:-1]:
            V.append(P + dis * np.sin(a) * kal * rulo - Nn * (kal / 2 - np.cos(a) * kal * rulo / 2)); src.append(L); ast.append(np.full(len(L), 0.35)); satir.append(np.arange(len(L)) + nv); nv += len(L)
        satir.append(L + m)
        for A, B in zip(satir[:-1], satir[1:]):
            A2, B2 = np.roll(A, -1), np.roll(B, -1); F.append(np.stack([A2, A, B], 1)); F.append(np.stack([A2, B, B2], 1))
    return np.concatenate(V), np.concatenate(F), np.concatenate(src), np.concatenate(ast)


# ---------------------------------------------------------------- gürültü
_rs = np.random.RandomState(7); _G = _rs.rand(32, 32, 32)
def gur(p, olcek):
    q = np.asarray(p) / olcek; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2]); r = r + w * _G[(i[:, 0] + a) % 32, (i[:, 1] + b) % 32, (i[:, 2] + c) % 32]
    return r * 2 - 1


# ---------------------------------------------------------------- ağırlık / dinlenme duruşu
def agirlik(v, f, Y, W, tur=14, k=8, haric=None):
    """pozlu gövdeden ağırlık: en yakın yüzey + ağ üzerinde yumuşatma"""
    d, fi, w = Y.isaretli(v, k); A = Y.al(W, fi, w)
    if haric is not None: A[:, haric] = 0
    A /= A.sum(1, keepdims=True) + 1e-12; L = komsu(f, len(v))
    for _ in range(tur): A = 0.5 * A + 0.5 * (L @ A)
    A[A < 0.01] = 0; return A / A.sum(1, keepdims=True)


def dort(W):
    """en çok 4 kemik"""
    i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); w = w / w.sum(1, keepdims=True); R = np.zeros_like(W); np.put_along_axis(R, i, w, 1); return R


def egrilik(v, f, tur=2):
    """+ çukur (koyu), - sırt (açık); metre cinsinden laplas · normal"""
    n = normaller(v, f); L = komsu(f, len(v)); q = v
    for _ in range(tur): q = L @ q
    return ((q - v) * n).sum(1)
