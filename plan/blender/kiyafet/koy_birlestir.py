"""y_koy.py takımları + ayakkabı tek model: ozson/<set>_<g> + ayak/yalin_<g> → yeni/<set>_<g>.bin (sonra godot/tests/dbg_koytakim.gd ADIM=tasi)
Örtünün altında kalan üst giysi örtüyü delmez: örtüye 5 mm'den yakın / dışarıdaki köşe içeri alınır."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, ham, kit as K, ayakkabi as AY
from ayak_bak import kalca_bastir
ETEK = dict(set_kuretake=.034, set_hakusa=.056, set_kogarashi=.020, set_shamal=.020)      # koşarken arka eteği delen pantolon bu kadar içeri
AYAK = dict(set_kogarashi=(.215, .150, .125), set_kuretake=(.135, .125, .175), set_shamal=(.330, .215, .150), set_hakusa=(.300, .200, .150))


def yap(sid, g):
    ad = sid + "_" + g; o = ham.oku(ad, "ozson"); v = o["v"].astype(float).copy(); f = o["f"]; P = json.load(open(ham.R + "ozgun/" + ad + ".parca.json", encoding="utf8")); D = {}; i = 0
    for q in P: D.setdefault(q[0], []).append(np.arange(i, i + q[1])); i += q[1]
    it = 0
    if "ortu" in D:
        r = np.concatenate(D["ortu"]); m = np.zeros(len(v), bool); m[r] = True; F = f[m[f].all(1)]; u, F2 = np.unique(F, return_inverse=True); F2 = F2.reshape(-1, 3); vo = v[u]; no = K.nrm(o["n"][u].astype(float)); mer = np.array([0, vo[:, 1].mean(), vo[:, 2].mean()]); dis = ((vo - mer) * no).sum(1) > 0; k = dis[F2].all(1); Yk = K.Yuzey(vo, F2[k]); from scipy.spatial import cKDTree; ken = cKDTree(vo[np.unique(K.sinir(F2[k]))])
        for a in ("tunik", "tunik_on", "ic", "icbiye"):
            for s in D.get(a, []):
                for _ in range(2):
                    q, fi, w, _u = Yk.yakin(v[s]); n = K.nrm(Yk.al(Yk.n, fi, w)); sd = ((v[s] - q) * n).sum(1); yak = np.linalg.norm(v[s] - q, axis=1) < .030; ic = ken.query(q)[0] > .004; it_ = np.where(yak & ic, np.maximum(sd + (.0120 if a.startswith('tunik') else .0230), 0), 0); v[s] -= n * it_[:, None]; it += int((it_ > 0).sum())
    kb_ = np.concatenate(D["kusak"]); y0, y1 = v[kb_, 1].min(), v[kb_, 1].max(); mz = v[kb_, 2].mean(); rk = np.linalg.norm(v[kb_][:, [0, 2]] - [0, mz], axis=1).max() + .012; n_ku = 0      # kuşağın altındaki kumaş 8 mm içeri: hareket ederken kuşağı delmez
    for a in ("tunik", "tunik_on", "ceket", "ceket_on", "eri", "biye", "capraz", "ic", "icbiye"):
        for s in D.get(a, []):
            d = v[s][:, [0, 2]] - [0, mz]; r = np.linalg.norm(d, axis=1); t = np.clip((v[s, 1] - y0 + .006) / .010, 0, 1) * np.clip((y1 + .006 - v[s, 1]) / .010, 0, 1) * (r < rk); v[np.ix_(s, [0, 2])] = [0, mz] + d * (1 - (.016 if a.startswith('ic') else .008) * t / np.maximum(r, .03))[:, None]; n_ku += int((t > 0).sum())
    print(ad, "kusak alti", n_ku)
    if sid in ETEK: v, kb = kalca_bastir(o, v, f, AY.Ayak(g), ad, ETEK[sid]); print(ad, 'kalca', kb)
    ust = [a for a in ("tunik", "ceket") if a in D][0]; r = np.concatenate(D[ust]); m = np.zeros(len(v), bool); m[r] = True; F = f[m[f].all(1)]; u, F2 = np.unique(F, return_inverse=True); F2 = F2.reshape(-1, 3); vo = v[u]; no = K.nrm(o["n"][u].astype(float))      # iç gömlek üst giysinin her yerde en az 7 mm altında (örtü ucunda üçgen üçgen çıkıyordu)
    from scipy.spatial import cKDTree
    fn = np.cross(vo[F2[:, 1]] - vo[F2[:, 0]], vo[F2[:, 2]] - vo[F2[:, 0]]); fn *= np.sign((fn * no[F2].mean(1)).sum(1))[:, None]; fn = K.nrm(fn); fm = vo[F2].mean(1); kd = cKDTree(fm); n_ic = 0
    for a in ("ic", "icbiye"):
        for s in D.get(a, []):
            for _ in range(3): dd, j = kd.query(v[s], k=6); sd = np.median(((v[s][:, None] - fm[j]) * fn[j]).sum(2), axis=1); nn = K.nrm(fn[j].mean(1)); it_ = np.where((dd[:, 0] < .022) & (np.abs((fn[j] * nn[:, None]).sum(2)).min(1) > .5), np.clip(sd + .007, 0, .008), 0); v[s] -= nn * it_[:, None]; n_ic += int((it_ > 0).sum())
    print(ad, "ic gomlek", n_ic)
    y = ham.oku("yalin_" + g, "ayak"); c = y["c"][:, :3].astype(float); mavi = (c[:, 2] > c[:, 0] * 1.18); L = c @ [.3, .59, .11]; c[mavi] = np.clip(np.array(AYAK[sid]) * (L[mavi] / np.median(L[mavi]))[:, None], 0, 1)
    J = json.load(open(ham.R + "kemik_yeri.json"))[g]; ua, la = abs(J["LeftUpperArm"][0]), abs(J["LeftLowerArm"][0]); m = np.zeros(len(v), bool)      # iç gömleğin hiç görünmeyen omuz bölümü modelde durmaz (örtünün ucunda üçgen üçgen çıkıyordu)
    lo, hi = (0.0, la + .02) if "ortu" in D else (.095, ua + .30 * (la - ua))
    for a in ("ic", "icbiye"):
        for s in D.get(a, []): m[s] = (np.abs(v[s, 0]) >= lo) & (np.abs(v[s, 0]) < hi)
    sil = m[f].all(1); f = f[~sil]; ku, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); v = v[ku]; o.update({x: o[x][ku] for x in "ncW"}); print(ad, "silinen ic ucgen", int(sil.sum()))
    n0 = len(v); V = np.r_[v, y["v"]]; N = np.r_[o["n"], y["n"]]; C = np.r_[np.asarray(o["c"], float), np.c_[c, np.full(len(c), .88)]]; W = np.r_[o["W"], y["W"]]; ham.yaz(ad, V, N, C, W, np.r_[f, y["f"] + n0], klasor="yeni")
    A = AY.Ayak(g); p = ham.R + "yeni/" + ad + ".bin"; d = open(p, "rb").read(); k = d.index(b"\n"); B = json.loads(d[:k]); B["ayak_y"] = float(A.agz - .022 * A.o); open(p, "wb").write(json.dumps(B).encode() + d[k:]); print(ad, len(V), "kose", len(f) + len(y["f"]), "ucgen, ice alinan", it, "boyanan ayakkabi", int(mavi.sum()))


if __name__ == "__main__":
    for s in AYAK:
        for g in "mf": yap(s, g)
