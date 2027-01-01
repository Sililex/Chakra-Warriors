"""Gövde + kıyafet → pozlanmış sahne dosyası (cek.py çizer)."""
import os, numpy as np
import kit as K
from kit import TMP

YUZ = {0: "goz", 1: "goz", 2: "goz", 3: "ten", 4: "ten", 5: "goz", 6: "goz"}


def sac_kepi(G, y, kes_on=0.045):
    """kısa saç: kafa derisi + yüzün üstünden kalın, tutam tutam kesik kep (yalnız önizleme)"""
    d = G.d; kf = G.b("kafa"); v = d["y_v"]; f = d["y_f3"]; return None


def kur(yol, G, poz, kiyafet=(), gizle=None, kay=(0, 0, 0), cizgi=0.0011, sac=True, M=None, ekW=None):
    """kiyafet: [(ad, v_dinlenme, n, f, c(rgba), uv, W, doku)] ; gizle: saklanacak gövde köşesi maskesi"""
    M = G.mat(poz, kay) if M is None else M; S = {}; ad = []; d = G.d; nb = len(G.ad)
    def ekle(a, v, n, f, tur, uv=None, c=None, doku=None):
        S.update({a + "_v": v, a + "_f": f, a + "_tur": tur}); ad.append(a)
        if n is not None: S[a + "_n"] = n
        if uv is not None: S[a + "_uv"] = uv
        if c is not None: S[a + "_c"] = c
        if doku: S[a + "_doku"] = doku
    v, n = K.lbs(G.v, G.W, M[:nb], G.n); f = G.f
    if gizle is not None: f = f[~gizle[f].any(1)]
    ekle("govde", v, n, f, "ten", G.uv, None, os.path.join(TMP, "doku_%s_b0.png" % G.g)); konlar = [(v, n, f)]
    ekle("sac", v + n * 0.005, n, G.fs, "kumas", None, np.tile([0.17, 0.14, 0.15, 0.0], (len(v), 1)))
    yv, yn = K.lbs(d["y_v"], G.WY, M[:nb], K.nrm(d["y_n"]))
    for k in range(7):
        t = os.path.join(TMP, "doku_%s_y%d.png" % (G.g, k)); ekle("yuz%d" % k, yv + yn * {5: 0.0006, 6: 0.0008, 1: 0.0003, 2: 0.0006}.get(k, 0), yn, d["y_f%d" % k], YUZ[k], d["y_uv"], None, t)
    konlar.append((yv, yn, d["y_f3"]))
    if sac:
        sv, sn, sf, sW, sc = sac_yap(G); p, q = K.lbs(sv, sW, M[:nb], sn); ekle("sacim", p, q, sf, "kumas", None, sc); konlar.append((p, q, sf))
    for (a, kv, kn, kf, kc, kuv, kW, kd) in kiyafet:
        p, q = K.lbs(kv, kW, M, kn); ekle(a, p, q, kf, "kumas", kuv, kc, kd); konlar.append((p, q, kf, kc))
    if cizgi:
        for i, t in enumerate(konlar):
            c = np.tile([0.17, 0.12, 0.14], (len(t[0]), 1)) if len(t) < 4 else np.clip(t[3][:, :3] * 0.30 + [0.02, 0.01, 0.03], 0, 1)
            ekle("ciz%d" % i, t[0] + t[1] * cizgi, None, t[2][:, ::-1], "cizgi", None, c)
    S["adlar"] = np.array(ad); np.savez(yol, **S); return yol


_SAC = {}
def sac_yap(G):
    """önizleme saçı: kafa yüzeyinden çıkan üst üste binen sivri tutamlar"""
    if G.g in _SAC: return _SAC[G.g]
    d = G.d; hd = G.i("kafa"); kf = G.b("kafa"); hv = np.concatenate([G.v, d["y_v"]]); hf = np.concatenate([G.f, d["y_f3"] + len(G.v)]); m = hv[:, 1] > kf[1] - 0.02; hf = hf[m[hf].all(1)]
    Y = K.Yuzey(hv, hf); rs = np.random.RandomState(3); top = hv[m][:, 1].max(); mer = np.array([0, top - 0.105, kf[2] + 0.012]); V, N, F, C = [], [], [], []; nv = 0
    # taban kepi
    n = K.normaller(hv, hf); s = np.minimum(hv[:, 1] - (top - 0.115) - 0.9 * np.clip(hv[:, 2] - mer[2] - 0.0, 0, 1) * 1.05, 1); s = s + 0.055 * K.ss(0.02, -0.05, hv[:, 2] - mer[2])
    a, b, c = K.kes(hv, hf, s, n); a = a + c * 0.010; V.append(a); N.append(c); F.append(b); C.append(np.tile([0.17, 0.14, 0.15], (len(a), 1))); nv += len(a)
    def tutam(yon, asagi, boy, en, kalk):
        nonlocal nv
        o = mer + yon * 0.30; t, fi, w = Y.isin(o[None], -yon[None]); p = o - yon * (t[0] if np.isfinite(t[0]) else 0.2); T = K.nrm(asagi - yon * (asagi @ yon)); B = np.cross(yon, T); L = 9; R = 6; sat = []
        for i in range(L):
            q = i / (L - 1); r = en * (0.55 + 0.9 * q) * (1 - q ** 1.6) if q < 1 else 0.0004; r = max(r, 0.0006); merk = p + T * boy * q + yon * (0.012 + kalk * np.sin(q * np.pi * 0.75) - 0.35 * boy * q * q)
            z = np.linspace(0, 2 * np.pi, R, False); sat.append(merk + np.outer(np.cos(z), B) * r + np.outer(np.sin(z), yon) * r * 0.42)
        v = np.concatenate(sat); f = K.izgara_yuz(L, R, True)
        if ((np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])) * (v[f].mean(1) - p - T * boy / 2)).sum() < 0: f = f[:, ::-1]
        V.append(v); F.append(f + nv); N.append(K.normaller(v, f)); q = np.repeat(np.linspace(0, 1, L), R); C.append(np.array([0.20, 0.165, 0.175]) + 0.055 * np.sin(q * 3)[:, None] + rs.uniform(-0.015, 0.02)); nv += len(v)
    for hal, nn, bo in ((8, 7, 0.075), (30, 13, 0.085), (55, 18, 0.090), (78, 20, 0.085), (98, 15, 0.075)):
        for j in range(nn):
            az = (j + 0.5 * (hal % 4 == 0)) / nn * 2 * np.pi + rs.uniform(-0.1, 0.1); on = np.cos(az)
            if hal > 60 and on > 0.35: continue
            if hal > 90 and on > -0.1: continue
            h = np.radians(hal); yon = np.array([np.sin(az) * np.sin(h), np.cos(h), np.cos(az) * np.sin(h)]); asg = np.array([np.sin(az) * 0.9 + rs.uniform(-.25, .25), -0.55 - 0.5 * np.sin(h), np.cos(az) * 0.9])
            tutam(yon, asg, bo * rs.uniform(0.85, 1.15) * (0.8 if on > 0.3 else 1), 0.021 * rs.uniform(0.85, 1.2), 0.012)
    v = np.concatenate(V); W = np.zeros((len(v), len(G.ad))); W[:, hd] = 1; c = np.clip(np.concatenate(C), 0, 1); _SAC[G.g] = (v, np.concatenate(N), np.concatenate(F), W, np.c_[c, np.zeros(len(c))]); return _SAC[G.g]


if __name__ == "__main__":
    for g in "mf":
        G = K.Govde(g); kur(os.path.join(TMP, "sahne_%s_durus.npz" % g), G, K.durus()); kur(os.path.join(TMP, "sahne_%s_kosu.npz" % g), G, K.kosu())
