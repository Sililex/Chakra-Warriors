"""elle yapılan setleri toplu.py'nin görüntü denetimiyle ölçer (toplu.py'ye dokunmaz): edenet.py set_x_m ...  Sınır: yanlış görünen <= %0,36, tek leke <= 38 px, astar <= 14 px; süs kumaşından 12 mm'den fazla uzaklaşmamış"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import types, time, numpy as np, kit as K, ham, elle as E, toplu as TP
from ayir import bilesen
kod = lambda c: (np.round(c[:, :3] * 255).astype(int) * [65536, 256, 1]).sum(1)


def denet(ad):
    t0 = time.time(); P, PZ = E.beden(ad[-1]); o, L = E.oku(ad); b = ham.oku(ad, "cik"); v, f, W, c = b["v"].astype(float), b["f"], b["W"].astype(float), b["c"]; kb = kod(c)
    yon = lambda r, f, n: f if (np.cross(r[f[:, 1]] - r[f[:, 0]], r[f[:, 2]] - r[f[:, 0]]) * n[f].sum(1)).sum() >= 0 else f[:, ::-1]
    L0 = [dict(v=p["hv"].astype(float), f=yon(p["hv"].astype(float), p["hf"], p["hn"]), W=p["hW"].astype(float), c=p["hc"][:, :3].astype(float)) for p in L]
    ren = [set(kod(p["hc"]).tolist()) for p in L]; Y = [K.Yuzey(p["r"], p["f"]) for p in L]; inv = E.kaynak(b["v"]); _, l = bilesen(np.zeros((inv.max() + 1, 3)), inv[f]); lt = l[inv[f[:, 0]]]; par = {}
    for k in np.unique(lt):                                                     # çıktıdaki her ada → oyundaki parçası (aynı renk, en yakın yüzey)
        F = f[lt == k]; g = np.unique(F); rk = set(kb[g].tolist()); ay = [i for i in range(len(L)) if rk <= ren[i]] or list(range(len(L))); q = v[g] if len(g) < 60 else v[g[:: max(1, len(g) // 60)]]; i = min(ay, key=lambda i: float(np.median(Y[i].yakin(q)[3]))); par.setdefault(i, []).append(F)
    L1 = []; uz = []
    for i, p in enumerate(L):
        if i not in par: L1.append(dict(v=np.full((3, 3), 9.0) + np.eye(3) * 1e-3, f=np.array([[0, 1, 2]]), W=np.eye(W.shape[1])[[0, 0, 0]], c=np.zeros((3, 3)))); continue
        u, F = np.unique(np.concatenate(par[i]), return_inverse=True); F = F.reshape(-1, 3); L1.append(dict(v=v[u], f=yon(v[u], F, b["n"][u].astype(float)), W=W[u], c=c[u][:, :3].astype(float)))
    buyuk = [i for i in range(len(L)) if len(L[i]["f"]) > 600 and i in par]                                   # süs (küçük parça) kumaşından ayrıldı mı
    for k in ("durus", "kosu"):
        A, B = [[K.lbs(q["v"], q["W"], PZ[k]) for q in S] for S in (L0, L1)]; Ya, Yb = [[(i, K.Yuzey(S[i], T[i]["f"])) for i in buyuk] for S, T in ((A, L0), (B, L1))]
        for i, p in enumerate(L):
            if i in buyuk or i not in par or len(p["f"]) > 420: continue
            j = min(range(len(Ya)), key=lambda j: float(np.median(Ya[j][1].yakin(A[i])[3]))); d0, d1 = (float(np.percentile(S[j][1].yakin(X[i])[3], 90)) * 1000 for S, X in ((Ya, A), (Yb, B)))
            if d1 > d0 + 12:
                kay = float(np.median(K.Yuzey(A[i], L0[i]["f"]).yakin(B[i])[3])) * 1000                      # yerinden oynamayan parçanın altındaki gizli yüz silinmiştir: uzaklık artışı kusur değil
                if kay > 3: uz.append((k, p["ad"], round(d0, 1), round(d1, 1), "kayma %.1f mm" % kay))
    s = types.SimpleNamespace(P=P, PZ=PZ, _gc={}, ad=ad, tek=[0, 0]); a = TP.Set.goruntu(s, L0, L1); k = []
    if a[0] > .36: k.append("yanlış görünen")
    if s.tek[0] > 38: k.append("tek leke")
    if s.tek[1] > 14: k.append("astar")
    if a[2] > a[1] * 1.15 + 14: k.append("küçük leke")
    if uz: k.append("uzaklaşan süs")
    print(ad, "GECTI" if not k else "KALDI " + ", ".join(k), "| yanlış %.2f%%" % a[0], "tek leke %d px astar %d px" % tuple(s.tek), "leke %d→%d" % (a[1], a[2]), "en kötü yer", a[3], "adlar", [L[x - 1]["ad"] if 0 < x <= len(L) else x for x in (a[3][4] if a[3] else {})], "| süs", uz[:6], "| eksik parça", [p["ad"] for i, p in enumerate(L) if i not in par][:8], "| %.0f sn" % (time.time() - t0), flush=True); return not k


if __name__ == "__main__":
    for x in sys.argv[1:]: denet(x)
