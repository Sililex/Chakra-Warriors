"""Oyunun dinlenme duruşundaki ağı, gövde dosyasının (vroid glb) ham dinlenme duruşuna çevirir ve glb yazar."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, takim as TK, osahne as OS
from scipy.spatial import cKDTree


def donusum(P, G):
    """kemik başına oyun → ham katı dönüşüm; iki gövdenin aynı köşelerinden (uv eş) ölçülür"""
    b = P.bod; d = b["vd"].astype(float); t = cKDTree(G.uv); u, j = t.query(b["uv"], 6); h = G.v[j]; k = np.where(u < 1e-4, np.linalg.norm(h - d[:, None], axis=2), 9).argmin(1); r = h[np.arange(len(d)), k]; ok = u[np.arange(len(d)), k] < 1e-4; W = b["W"].astype(float); nb = W.shape[1]; M = [None] * nb
    for i in range(nb):
        w = W[:, i] * ok; m = w > .55
        if m.sum() < 12: continue
        w = w[m]; a, c = d[m], r[m]; ca, cc = (a * w[:, None]).sum(0) / w.sum(), (c * w[:, None]).sum(0) / w.sum(); U, _, Vt = np.linalg.svd(((a - ca) * w[:, None]).T @ (c - cc)); D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]); R = Vt.T @ D @ U.T; T = np.eye(4); T[:3, :3] = R; T[:3, 3] = cc - R @ ca; M[i] = T
    for i in range(nb):
        k = i
        while M[k] is None and P.eb[k] >= 0: k = P.eb[k]
        if M[i] is None: M[i] = M[k] if M[k] is not None else np.eye(4)
    M = np.stack(M); q = K.lbs(d, W, M); e = np.linalg.norm(q - r, axis=1)[ok]; print("eş köşe %d/%d, geri dönüş hatası ort %.2f mm, en çok %.2f mm" % (ok.sum(), len(d), e.mean() * 1e3, e.max() * 1e3)); return M


def yaz(sid, g, no, ad):
    P = OS.Kisi(sid, g); G = K.Govde(g); T = np.load(os.path.join(K.TMP, "o_%s_%s_son.npz" % (sid, g)), allow_pickle=False); T = {k: T[k] for k in T.files}; M = donusum(P, G); W = T["W"]; nb = len(P.ad)
    if "ek_ad" not in T: T["ek_ad"], T["ek_eb"], T["ek_p"] = np.array([], str), np.array([], int), np.zeros((0, 3))
    Mt = list(M)
    for pi in T["ek_eb"]: Mt.append(Mt[pi])
    v, n = K.lbs(T["v"], W, np.stack(Mt), T["n"]); q = dict(T); q["v"], q["n"], q["ad"] = v, n, ad; q["ek_p"] = np.array([(Mt[pi] @ np.r_[p, 1])[:3] for pi, p in zip(T["ek_eb"], T["ek_p"])]).reshape(-1, 3)
    yol = os.path.join(K.TMP, "kiyafet_%d_%s_%s.glb" % (no, ad, g)); TK.glb_yaz(no, g, q, yol); Y = K.Yuzey(v, T["f"], n); return yol, len(v), len(T["f"])


if __name__ == "__main__": print(yaz(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]))
