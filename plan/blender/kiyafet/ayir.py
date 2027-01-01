"""Oyun ağını parçalarına ayırır: konumla kaynat → bağlı parça → ana renge göre tablo. python ayir.py <set> <m|f> [resim]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, oyun, scipy.sparse as sp
from scipy.sparse.csgraph import connected_components


def ana(O): return max((e for e in O["ag"] if e["ust"] == "GeneralSkeleton" and e["ad"].startswith("@")), key=lambda e: len(e["v"]))


def kaynat(v, f, *at, tol=2e-5):
    """aynı konumdaki köşeleri birleştirir (nitelikler ortalanır), sıfır alanlı üçgeni atar"""
    k = np.round(v / tol).astype(np.int64); _, ilk, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); c = np.bincount(inv).astype(float); F = inv[f]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    def ort(a): r = np.zeros((len(ilk),) + a.shape[1:]); np.add.at(r, inv, a); return r / c.reshape((-1,) + (1,) * (a.ndim - 1))
    return (ort(v), F) + tuple(ort(a) for a in at)


def bilesen(v, f):
    n, l = connected_components(sp.csr_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v), len(v))), False); return n, l


def parcala(e):
    """ham dizilerde (kaynatmadan) renk+konum bağlı parçalar: [dict(v,f,c,W,n)]"""
    v, f, c, W = e["vd"].astype(float), e["f"], e["c"][:, :3].astype(float), e["W"]; k = np.round(v / 2e-5).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); n, l = bilesen(inv.max() * [[0]] if 0 else np.zeros((inv.max() + 1, 3)), inv.ravel()[f]); lt = l[inv.ravel()[f[:, 0]]]; P = []
    for i in np.unique(lt):
        F = f[lt == i]; u, F2 = np.unique(F, return_inverse=True); P.append(dict(v=v[u], f=F2.reshape(-1, 3), c=c[u], W=W[u], n=e["nd"][u], u=u))
    return sorted(P, key=lambda p: -len(p["v"]))


if __name__ == "__main__":
    O = oyun.oku(sys.argv[1], sys.argv[2]); e = ana(O); P = parcala(e); print(len(e["v"]), "parca", len(P))
    for i, p in enumerate(P):
        c = np.median(p["c"], 0); w = p["W"].sum(0); b = np.argsort(-w)[:3]; vv, ff = kaynat(p["v"], p["f"])[:2]
        print("%3d %5d/%5d %5d %s %s | %s | sinir %d" % (i, len(p["v"]), len(vv), len(p["f"]), p["v"].min(0).round(2), p["v"].max(0).round(2), "%02x%02x%02x n%d " % (*np.clip(c * 255, 0, 255).astype(int), len(np.unique((p["c"] * 40).round(), axis=0))) + ",".join(O["ad"][j] for j in b if w[j] > 0.05 * w.sum()), len(K.sinir(ff))))
