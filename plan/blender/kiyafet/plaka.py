"""Kıyafetteki boş metal plakaların yerini oyuna yazar (CLAUDE.md kural 29): işareti oyun, alın bandıyla aynı dokudan, giyenin köyüne göre koyar.
python plaka.py  → godot/data/plaka.json   {set_g: [{v: [x,y,z...], uv, w: [[kemik, ağırlık]...]}]}   Yeni plakalı set: SET'e bir satır (parça adı)"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ham, kit as K
import scipy.sparse as sp, scipy.sparse.csgraph as cg
SET = dict(ss_takajo="levha", ss_suisho="levha", ss_amagappa="levha", ss_sumie="levha", ss_nisshoku="levha", ss_kumogasumi="levha", ss_hibiware="levha", ss_kokusa="levha", ss_karakurishi="levha", ss_nagisa="levha", ss_hanashobu="levha", ss_tsunokage="levha", ss_kemonomichi="levha", ss_fujikaze="toka", ss_yukemuri="toka", ss_yukimichi="levha", ss_shiosai="levha", ss_amagasa="levha", ss_ganseki="levha", ss_kenpo="levha", ss_shida="levha", ss_hibiki="levha", ss_kum_cocuk="plaka", ss_yesil_canavar="plaka")
A = json.load(open(ham.R + "kemik.json")); NX, NY, ORAN = 11, 7, 128 / 56


def bul(ad, parca):
    P = json.load(open(ham.R + "ozgun/" + ad + ".parca.json", encoding="utf8")); o = ham.oku(ad, "ayakli"); V = o["v"].astype(float); F = o["f"]; i = 0; R = []
    for q in P:
        a, k = q[0], q[1]
        if a == parca:
            m = ((F >= i) & (F < i + k)).all(1); f = F[m] - i; p = V[i:i + k]; _, u = np.unique(np.round(p, 5), axis=0, return_inverse=True); u = u.ravel(); e = np.r_[f[:, :2], f[:, 1:]]; n = u.max() + 1; _, l = cg.connected_components(sp.csr_matrix((np.ones(len(e)), (u[e[:, 0]], u[e[:, 1]])), (n, n)), False); l = l[u]
            for c in np.unique(l):
                s = p[l == c]; x = s - s.mean(0); d = np.ptp(x @ np.linalg.eigh(x.T @ x)[1], axis=0)
                if d[2] > .040 and d[1] > .024: R.append((d[2] * d[1], s, p, f[(l[f] == c).all(1)], i, l == c))
        i += k
    R.sort(key=lambda r: -r[0]); return R, o


def isle(ad, parca):
    R, o = bul(ad, parca); L = []; yer = []
    for _, s, p, f, i, m in R:
        c = s.mean(0)
        if any(np.linalg.norm(c - y) < .03 for y in yer): continue                       # aynı plakanın iç yüzü: en büyüğü yeter, yüzey ortak ölçülür
        yer.append(c); ayni = [r for r in R if np.linalg.norm(r[1].mean(0) - c) < .03]; vv = np.concatenate([r[1] * 0 + r[1] for r in ayni]); ff = []; vs = []; b = 0
        for r in ayni: vs.append(r[2]); ff.append(r[3] + b); b += len(r[2])
        Yz = K.Yuzey(np.concatenate(vs), np.concatenate(ff)); x = s - c; n = np.linalg.eigh(x.T @ x)[1][:, 0]; W = o["W"][i:i + len(p)][m].mean(0); W = W / W.sum(); kol = sum(w for w, a in zip(W, A) if "Arm" in a or "Hand" in a) > .5
        dis = np.array([0, 1.0, 1.0]) if kol else c * [1, 0, 1]
        if kol: e_ = np.array([np.sign(c[0]), 0, 0.0]); up = -e_       # kıyafet kollar yana açık kurulu; kol sarkınca işaret dik durur
        else: up = np.array([0, 1.0, 0])
        n = n if n @ dis > 0 else -n; up = up - n * (up @ n); up /= np.linalg.norm(up); sag = np.cross(up, n); q = vv - c; g, h = np.ptp(q @ sag), np.ptp(q @ up); mer = c + sag * (np.ptp(q @ sag) / 2 + (q @ sag).min()) + up * (np.ptp(q @ up) / 2 + (q @ up).min())
        for kc in (1, .85, .72):       # eğik duran plaka: işaret kenardan taşıyorsa küçült
            H = min(h * .70, g * .74) * kc; G = min(H * ORAN, g * .80 * kc); X, Y_ = np.meshgrid(np.linspace(-.5, .5, NX), np.linspace(.5, -.5, NY)); O = mer + X.reshape(-1, 1) * G * sag + Y_.reshape(-1, 1) * H * up + n * .06; t = Yz.isin(O, -n, .12)[0]; ok = np.isfinite(t)
            if ok.mean() >= .9: break
        if ok.mean() < .9: print("ATLANDI", ad, "%.1f x %.1f" % (g * 100, h * 100), "n", np.round(n, 2), "up", np.round(up, 2), "parca", len(ayni)); print(ok.reshape(NY, NX).astype(int)); continue
        t = np.where(ok, t, np.median(t[ok])).reshape(NY, NX); t = np.minimum(t, np.percentile(t, 60)) if np.ptp(t) < .0025 else t; v = O - n * (t.reshape(-1, 1) - .0009); k = np.argsort(-W)[:4]; w = W[k] / W[k].sum()
        L.append(dict(v=np.round(v, 5).ravel().tolist(), uv=np.round(np.c_[.5 + X.ravel() * G / (H * ORAN), .5 - Y_.ravel()], 4).ravel().tolist(), n=np.round(n, 4).tolist(), w=[[A[j], round(float(y), 4)] for j, y in zip(k, w) if y > .001]))
        print(ad, "plaka %.1f x %.1f cm, işaret %.1f x %.1f" % (g * 100, h * 100, G * 100, H * 100), "kol" if kol else "gövde", A[k[0]])
    return L


if __name__ == "__main__":
    D = {s + "_" + g: isle(s + "_" + g, p) for s, p in SET.items() for g in "mf" if os.path.exists(ham.R + "ayakli/" + s + "_" + g + ".bin") and os.path.exists(ham.R + "ozgun/" + s + "_" + g + ".bin")}
    json.dump(dict(nx=NX, ny=NY, set={k: v for k, v in D.items() if v}), open(r"D:\Naruto 3D Game\godot\data\plaka.json", "w"), separators=(",", ":")); print("PLAKA", len([k for k in D if D[k]]), "BOS", [k for k in D if not D[k]])
