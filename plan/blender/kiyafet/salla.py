"""Sallanan kumaş (pelerin, uzun palto eteği, hasır, kuşak / halat / atkı uçları): zincir ve köşe ağırlıkları burada hazırlanır, oyun yalnız bağlar.
yap(ad)  : ozgun/<ad>.bin + parça adları → salla/<ad>.json {zincir: [{kok, pts, stiff...}], idx, b, w}   b >= 1000: zincir noktası (sıra), altı: beden kemiği
Köşe sırası ozgun = ozson = ayakli (ayakkabı ve eldiven sona eklenir), o yüzden sıra numarası üç adımda da aynı."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, ham
from scipy.spatial import cKDTree
KUMAS = ("pelerin", "palto", "mino"); UZER = ("pelkenar", "pelerin_kenar", "biye", "eri", "cizgi", "cep", "cepk", "yama", "dugme", "arma", "dikis", "toka", "minoalt", "tel", "bulut", "bulutk", "desen", "desenk", "kanji", "kanjik", "uchiha", "uchihab", "serit", "catlak", "buz", "origami"); UC = ("uc", "ipuc", "atki_uc")
ETEK = dict(stiff=.26, stiff_tip=.143, damp=.8, grav=.6, drag=.8, air=.22, follow=.92, inertia=.35, col_r=.068, col_from=1); SERIT = dict(stiff=.30, stiff_tip=.14, damp=.82, grav=1.15, drag=1.2, air=.18, follow=.92, inertia=.22, col_r=.012, col_from=1)
KATI = dict(stiff=.20, stiff_tip=.20, damp=.86, grav=1.3, drag=.8, air=.12, follow=.92, inertia=.18, col_r=.022, col_from=1)
GENIS = dict(ss_kokusa=.060, ss_kumogasumi=.092, ss_amagappa=.060)      # bol şalvar üstünde geniş etek: bacak kumaşı şalvarın kalınlığından iter, yoksa geri duran bacak eteği deler
NS, NP, NU = 12, 5, 5


def kokbul(W, i, p):
    """asıldığı yerde en çok ağırlığı olan gövde / bacak kemiği"""
    A = json.load(open(ham.R + "kemik.json")); w = W[i][p[:, 1] > p[:, 1].max() - .015].mean(0); k = int(np.argmax([x if A[j] in ("Hips", "Spine", "Chest", "UpperChest", "LeftUpperLeg", "RightUpperLeg") else -1 for j, x in enumerate(w)])); return A[k]


def pay_(p, g, bol=False):
    """dilimin bacak borularına dinlenmedeki en dar aralığı: ayakta dururken kumaş boşuna kabarmaz (kıyafet düz bacakta kurulu: diz ve bilek kalça hizasında)"""
    J = kemik_yeri(g); r = .075; p = p[1:]
    for sd in ("Left", "Right"):
        a, b, c = (np.array(J[sd + k], float) for k in ("UpperLeg", "LowerLeg", "Foot")); b[0] = c[0] = a[0]; M = [(a + [0, -.04, -.03], .09), ((a + b) / 2, .08), (b, .065), ((b + c) / 2, .055), (c, .055)]
        for (m, x), (n, y) in zip(M[:-1], M[1:]): u = np.clip((p - m) @ (n - m) / ((n - m) @ (n - m)), 0, 1); r = min(r, float((np.linalg.norm(p - m - u[:, None] * (n - m), axis=1) - x - (y - x) * u).min()))
    return round(max(r, .056 if bol else .040), 4)


def parcalar(ad, nv):
    P = json.load(open(ham.R + "ozgun/" + ad + ".parca.json", encoding="utf8")); i = 0; L = []
    for q in P: L.append((q[0], i, i + q[1])); i += q[1]
    return L


def birlestir(W, idx, cb, cw, fw):
    """beden ağırlığı (1-fw) + zincir ağırlığı (fw) → en büyük 4"""
    k = np.argsort(-W[idx], 1)[:, :4]; b = np.c_[k, cb]; w = np.c_[np.take_along_axis(W[idx], k, 1) * (1 - fw)[:, None], cw * fw[:, None]]; o = np.argsort(-w, 1)[:, :4]
    b = np.take_along_axis(b, o, 1); w = np.take_along_axis(w, o, 1); return b, w / w.sum(1, keepdims=True)


def yap(ad):
    o = ham.oku(ad, "ozgun"); v = o["v"].astype(float); L = parcalar(ad, len(v)); J = {k: i for i, k in enumerate(json.load(open(ham.R + "kemik.json")))}; Z, IX, B, W = [], [], [], []; np_ = 0
    kal = kemik_yeri(ad[-1])["Hips"]; mer = np.array([kal[0], 0, kal[2]]); say = {}
    ana = [q for q in L if q[0] in KUMAS]
    if ana:
        for ky, kok_ in ((kal[1] + .03, "Hips"), (kemik_yeri(ad[-1])["UpperChest"][1] - .02, "UpperChest")):
            # ikinci yol: kalçaya inmeyen KISA pelerin (sırttan asılı, ANBU kaptan): zincir göğüs kemiğinden, sırtın ortasından aşağı sallanır
            if kok_ == "UpperChest" and (Z or not any(q[0] == "pelerin" for q in ana)): break
            # pelerin / palto: kalçadan aşağısı dilim zincirleri
            A = np.concatenate([np.arange(a, b) for _, a, b in ana]); sol = .10; T = cKDTree(v[A]); S = [A]
            for n, a, b in L:
                if n in UZER and v[a:b, 1].min() < ky + sol and np.median(T.query(v[a:b])[0]) < (.045 if n == "origami" else .014): S.append(np.arange(a, b))
            S = np.concatenate(S); yaw = lambda p: np.mod(np.arctan2(p[:, 0] - mer[0], p[:, 2] - mer[2]), 2 * np.pi) / (2 * np.pi) * NS
            q = v[A]; alt = q[:, 1] < ky + .02; s = yaw(q).astype(int) % NS; dip = np.full(NS, np.nan); zn = np.full(NS, -1)
            for i in range(NS):
                m = alt & (s == i)
                if m.sum() < 12 or ky - q[m, 1].min() < .10: continue
                dip[i] = q[m, 1].min(); g = ky - dip[i]; pts = []; k = np.clip(np.round((ky - q[m, 1]) / g * (NP - 1)), 0, NP - 1).astype(int); son = None
                for t in range(NP): c = q[m][k == t].mean(0) if (k == t).any() else son.copy() if son is not None else q[m][np.argmax(q[m][:, 1])].copy(); c[1] = ky - g * t / (NP - 1); pts.append(c); son = c
                a_ = (i + .5) / NS * 2 * np.pi; zn[i] = len(Z); Z.append(dict(ETEK, kok=kok_, dis=[round(float(np.sin(a_)), 4), round(float(np.cos(a_)), 4)], pts=np.round(pts, 5).tolist(), col_r=pay_(np.array(pts), ad[-1], any(q[0] == "hakama" for q in L)) if kok_ == "Hips" else .045, sec=i, nsec=NS, n0=np_)); np_ += NP
                if ad[:-2] in GENIS: Z[-1]["col_r"] = GENIS[ad[:-2]] if Z[-1]["dis"][1] < -.2 else .052
                elif Z[-1]["dis"][1] < -.2: Z[-1]["col_r"] = min(Z[-1]["col_r"], .020)      # arka dilim: ayakta bacak kumaşı dışarı itmesin (2026-12-28)
            if (zn >= 0).any():
                idx = S[v[S, 1] < ky + sol]; p = v[idx]; y = yaw(p) - .5; s0 = np.floor(y).astype(int); f = y - s0; cb = np.zeros((len(p), 4), int); cw = np.zeros((len(p), 4))
                for j, (si, wi) in enumerate(((s0 % NS, 1 - f), ((s0 + 1) % NS, f))):
                    ok = zn[si] >= 0; g = np.where(ok, ky - np.where(ok, dip[si], 0), 1); t = np.clip((ky - p[:, 1]) / g * (NP - 1), 0, NP - 1); k = np.minimum(t.astype(int), NP - 2); r = t - k; n0 = np.array([Z[z]["n0"] if z >= 0 else 0 for z in zn[si]])
                    cb[:, 2 * j] = 1000 + n0 + k; cb[:, 2 * j + 1] = 1001 + n0 + k; cw[:, 2 * j] = wi * (1 - r) * ok; cw[:, 2 * j + 1] = wi * r * ok
                top = cw.sum(1); ok = top > 1e-6; idx, p, cb, cw = idx[ok], p[ok], cb[ok], cw[ok] / top[ok, None]; ust_, alt_ = (ky + .03, ky - .12) if kok_ == "UpperChest" else (ky + .05, ky - .08) if any(q[0] == "palto" for q in ana) else (ky + sol, ky - sol); fw = np.clip((ust_ - p[:, 1]) / (ust_ - alt_), 0, 1);      # palto: üst eteği kalça taşır, kalça altı sallanır
                fw = fw * fw * (3 - 2 * fw); b, w = birlestir(o["W"], idx, cb, cw, fw); IX.append(idx); B.append(b); W.append(w); say["kumaş"] = len(idx)
    # uçlar: her sarkan şerit kendi zinciri; ucundaki düğüm / püskül en yakın şeridin zincirine
    U = [q for q in L if q[0] in UC]; bag = []; kucuk = []
    for n, a, b in U: (bag if np.ptp(v[a:b, 1]) > .075 else kucuk).append([n, [np.arange(a, b)]])
    for n, l in kucuk:
        if bag: c = v[l[0]].mean(0); d = [np.linalg.norm(v[np.concatenate(x[1])] - c, axis=1).min() for x in bag]; i = int(np.argmin(d)); bag[i][1].append(l[0]) if d[i] < .02 else None
    for n, l in bag:
        i = np.concatenate(l); p = v[i]; ust, alt = p[:, 1].max(), p[:, 1].min(); g = ust - alt; y = ust - g * np.linspace(0, 1, NU); pts = []
        for t in range(NU): m = np.abs(p[:, 1] - y[t]) < g / (NU - 1) * .6; c = p[m].mean(0) if m.any() else (p[np.argmin(np.abs(p[:, 1] - y[t]))]).copy(); c[1] = y[t]; pts.append(c)
        kok = kokbul(o["W"], i, p); Z.append(dict(SERIT, kok=kok, pts=np.round(pts, 5).tolist(), n0=np_)); t = np.clip((ust - p[:, 1]) / g * (NU - 1), 0, NU - 1); k = np.minimum(t.astype(int), NU - 2); r = t - k
        cb = np.c_[1000 + np_ + k, 1001 + np_ + k, np.zeros((len(p), 2), int)]; cw = np.c_[1 - r, r, np.zeros((len(p), 2))]; b, w = birlestir(o["W"], i, cb, cw, np.clip(t / .6, 0, 1)); IX.append(i); B.append(b); W.append(w); np_ += NU; say["uç"] = say.get("uç", 0) + 1
    # asılı eşya (su kabağı, çan, kese...): tek katı parça, askı noktasından döner
    for n in sorted({q[0] for q in L if q[0].startswith("sark")}):
        i = np.concatenate([np.arange(a, b) for q, a, b in L if q == n]); p = v[i]; t = p[:, 1] > p[:, 1].max() - .006; a = p[t].mean(0); b = p[p[:, 1] < p[:, 1].min() + .02].mean(0); Z.append(dict(KATI, kok=kokbul(o["W"], i, p), pts=np.round([a, b], 5).tolist(), n0=np_)); IX.append(i); B.append(np.tile([1000 + np_, 0, 0, 0], (len(i), 1))); W.append(np.tile([1.0, 0, 0, 0], (len(i), 1))); np_ += 2; say["asılı"] = say.get("asılı", 0) + 1
    y = ham.R + "salla/" + ad + ".json"; os.makedirs(ham.R + "salla", exist_ok=True)
    if not Z: os.path.exists(y) and os.remove(y); return ad + " sallanan yok"
    IX, B, W = np.concatenate(IX), np.concatenate(B), np.concatenate(W); _, t = np.unique(IX, return_index=True); IX, B, W = IX[t], B[t], W[t]; assert np.isfinite(W).all() and B.max() < 1000 + np_ and abs(W.sum(1) - 1).max() < 1e-6
    json.dump(dict(zincir=Z, idx=IX.tolist(), b=B.ravel().tolist(), w=np.round(W, 4).ravel().tolist()), open(y, "w")); return "%s zincir %d nokta %d köşe %d %s" % (ad, len(Z), np_, len(IX), say)


def kemik_yeri(g): return {k: np.array(x) for k, x in json.load(open(ham.R + "kemik_yeri.json"))[g].items()}


if __name__ == "__main__":
    import glob
    for a in sys.argv[1:] or [os.path.basename(p)[:-4] for p in glob.glob(ham.R + "ozgun/set_*.bin")]: print(yap(a), flush=True)
