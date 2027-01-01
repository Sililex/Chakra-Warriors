"""Oyunun kendi kıyafetini yenilerken kullanılan ortak atölye (genin ceketinde öğrenilenler).
Kol / paça / sargı oyunun ağından iyileşir (iyi.Is); gövde katmanları (yelek, omuz, yaka, cep) SİMETRİK duruşta yeniden kurulur, ağırlıkla geri açılır.
Simetrik uzay: +Z ön, +X karakterin solu, +Y yukarı (metre)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, parca as PR, yeni as YN, takim as TK
from kit import ss, nrm
from scipy.ndimage import gaussian_filter, gaussian_filter1d as g1, maximum_filter1d
from scipy.spatial import cKDTree
UP, ON, SOL = np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), np.array([1.0, 0, 0]); METAL = np.array([.66, .67, .71])
boya = lambda v, f, c, cukur=.9, leke=.03, olcek=.16, yum=8, e0=.0016, **k: TK.boya(v, f, c, cukur=cukur, leke=leke, olcek=olcek, yum=yum, e0=e0, **k)[:, :3]


class At:
    def __init__(s, S):
        s.S, s.P = S, S.P; s.T = T = YN.Terzi(S.sid, S.g); s.o, s.j = T.o, T.j; s.ad = S.P.ad; hw = T.W[:, s.ad.index("Head")] < .25; f = T.f[hw[T.f].all(1)]
        gv, gf, gk, gW = K.ayikla(T.v, f, T.kolW[:, None], T.W.astype(float)); sec = [k for k, x in enumerate(s.ad) if x.startswith("J_Sec")]; gW = gW.copy(); gW[:, s.ad.index("UpperChest")] += gW[:, sec].sum(1); gW[:, sec] = 0; s.Yg = K.Yuzey(gv, gf); s.gk, s.gW = gk[:, 0], gW          # başsız gövde
    # ---------------------------------------------------------------- duruş çevirme
    def sim(s, v, W): return K.lbs(K.lbs(v, W, s.S.M, None, True), W, s.T.MA)
    def dur(s, v, W): return K.lbs(K.lbs(v, W, s.T.MA, None, True), W, s.S.M)
    def ver(s, ad, v, f, c, W, hedef=None):
        """simetrik duruştaki parça → çıkış listesi"""
        c = np.tile(np.asarray(c, float)[:3], (len(v), 1)) if np.ndim(c) == 1 else np.asarray(c, float)[:, :3]; W = np.tile(W, (len(v), 1)) if np.ndim(W) == 1 else W; W = W / W.sum(1, keepdims=True); s.S.sira.append(lambda: s.S.ver(ad, s.dur(v, W), f, np.c_[c, np.zeros(len(v))], W, hedef))
    # ---------------------------------------------------------------- oyunun kumaşını gövdeye indirme (duruş uzayı)
    def omuz_indir(s, i, sd, ic=.010, dis=.026):
        """balon omuz / kambur: kolun omuz başı gövde kumaşının hizasına iner"""
        S = s.S; p = S.h[i]; v = p["v"]; L_ = K.komsu(p["f"], len(v))
        for _ in range(3):
            q = S.kol_s(v, sd)[0]; d_, fi, w = S.Yb.isaretli(v, 8); n = nrm(S.Yb.al(S.bn, fi, w)); lim = ic + dis * ss(.05, .26, q); t = np.where(d_ > lim, (d_ - lim) * .85, 0) * ss(.34, .20, q)
            for _ in range(4): t = .5 * t + .5 * (L_ @ t); n = nrm(n + L_ @ n)
            v = v - n * t[:, None]
        p["v"] = K.duzle(v, p["f"], 3)
    def indir(s, i, lim, ag=lambda v: 1.0, tur=4, oran=.9):
        S = s.S; p = S.h[i]; v = p["v"]; L_ = K.komsu(p["f"], len(v))
        for _ in range(tur):
            d_, fi, w = S.Yb.isaretli(v, 8); n = nrm(S.Yb.al(S.bn, fi, w)); t = np.maximum(d_ - lim(v), 0) * oran * ag(v)
            for _ in range(6): t = .5 * t + .5 * (L_ @ t); n = nrm(n + L_ @ n)
            v = v - n * t[:, None]
        p["v"] = K.duzle(v, p["f"], 4)
    def yasla(s, L, Y, pay=.001):
        """bele asılı kese: şekli bozulmadan altındaki kumaşa dayanır"""
        v = np.concatenate([s.S.h[i]["v"] for i in L]); d, fi, w = Y.isaretli(v, 8); k = int(d.argmin()); n = nrm(Y.al(Y.n, fi, w))[np.argsort(d)[:20]].mean(0)
        for i in L: s.S.h[i]["v"] = s.S.h[i]["v"] - nrm(n[None])[0] * (d[k] - pay)
        print("KESE dayandı %.0f mm" % ((d[k] - pay) * 1000))
    # ---------------------------------------------------------------- dolgulu gövde kabuğu
    def kabuk(s, y0, pay, omuz, sark=.05, h=.0092, ust=.10, yum=1.6, ek=None):
        """gövdeyi saran tek parça dolgulu kabuk (kollu, kesilmemiş): pay(y, açı) gövdede, omuz: kol başında kalınlık"""
        T, j = s.T, s.j; B = T.govde_boru(y0 - .03, j["UpperChest"][1] + .02, pay, sark=sark)
        def alan(p):
            d, fi, w = s.Yg.isaretli(p, 8); a = s.Yg.al(s.gk, fi, w); u = YN.smin(d - (omuz[0] * (1 - a) + omuz[1] * a), T.boru_uzak(p, B), .012); return u if ek is None else YN.smin(u, ek(p), .012)
        v, f = K.sdf_ag(alan, [-.33, y0 - .02, -.26], [.33, j["Neck"][1] + ust, .30], h=h, yum=yum, duz=6); return K.en_buyuk(v, f)
    def agir(s, v, f, tur=34): return K.agirlik(v, f, s.Yg, s.gW, tur)
    def kol_oyugu(s, v, q0, r):
        """kol deliği: omuz ekleminden q0 sonra düz uçlu silindir; > 0 kalan taraf"""
        k = np.full(len(v), 1.0); _, fi, w = s.Yg.isaretli(v, 8); kw = s.Yg.al(s.gk, fi, w)
        for sd, y_ in YN.YON.items(): a, b = s.j[sd + "UpperArm"], s.j[sd + "LowerArm"]; e = nrm((b - a)[None])[0]; q = (v - a) @ e; dik = np.linalg.norm(v - a - np.outer(q, e), axis=1); k = np.minimum(k, np.where(v[:, 0] * y_ > .03, np.maximum(q0 - q, np.minimum(dik - r, (.26 - kw) * .06)), .05))
        return k
    def govde_agirligi(s, v, f, W, kolt, tur=560):
        """koltuk altından aşağıda kol etkisi yok, göğüsten bele dönüş bütün boya yayılır: fermuar tek eğri kalır"""
        ad = s.ad; W = W.copy(); on = [k for k, x in enumerate(ad) if any(y in x for y in ("LowerArm", "Hand", "Thumb", "Index", "Middle", "Ring", "Little"))]; us = [k for k, x in enumerate(ad) if "UpperArm" in x]; W[:, on] = 0; W[:, us] *= ss(kolt - .03, kolt + .05, v[:, 1])[:, None]; W[W.sum(1) < .05, ad.index("Spine")] = 1; W /= W.sum(1, keepdims=True); L = K.komsu(f, len(v)); kt = kolt + .12 * ss(.13, .06, np.abs(v[:, 0])); m = (.6 * ss(kt + .02, kt - .07, v[:, 1]))[:, None]
        for _ in range(12): W = .5 * W + .5 * (L @ W)
        for _ in range(tur): W = W * (1 - m) + m * (L @ W)
        # oyun köşe başına 4 kemik tutar: gövde yalnız bel-göğüs dörtlüsüne bağlanır, yoksa düşen kemik fermuarı kırar, amblemi gömer
        W = W / W.sum(1, keepdims=True); dort = [ad.index(x) for x in ("Hips", "Spine", "Chest", "UpperChest")]; dis = [k for k in range(len(ad)) if k not in dort]; m = ss(kolt - .01, kolt + .08, v[:, 1])[:, None]; W[:, dort[3]] += (W[:, dis] * (1 - m)).sum(1); W[:, dis] *= m; return W / W.sum(1, keepdims=True)
    # ---------------------------------------------------------------- yüzeye oturan dolgulu parça
    @staticmethod
    def at(Y, P, yon, geri=.30):
        """noktaları yon doğrultusunda yüzeye indirir (dışarıdan içeri ışın); çarpmayan en yakın noktaya"""
        P = np.asarray(P, float); yon = np.broadcast_to(np.asarray(yon, float), P.shape); t, fi, w = Y.isin(P + yon * geri, -yon, geri * 2 + .1); q = P + yon * geri - yon * np.where(np.isfinite(t), t, 0)[:, None]; k = ~np.isfinite(t); n = nrm(Y.al(Y.n, fi, w))
        if k.any(): q2, fi2, w2, _ = Y.yakin(P[k]); q[k] = q2; n[k] = nrm(Y.al(Y.n, fi2, w2))
        return q, n
    @staticmethod
    def kare(sa, sb, b=.22): return sa * np.sqrt(1 - b * sb ** 2), sb * np.sqrt(1 - b * sa ** 2)
    def yastik(s, har, kal, kab, na=17, nb=13, gom=.0025, sig=1.2, b=.22):
        """har(x, y) → (nokta, normal), x,y ∈ [-1,1]; köşeleri yuvarlak kabarık parça, dış sırası kumaşa gömülür. Döner v, f, çevre(oran)"""
        u_ = lambda n: np.r_[-1, -.97, np.linspace(-.88, .88, n - 4), .97, 1]; sa, sb = np.meshgrid(u_(na), u_(nb), indexing="ij"); x, y = s.kare(sa, sb, b); q, n = har(x.ravel(), y.ravel()); q, n = (gaussian_filter(k.reshape(na, nb, 3), (sig, sig, 0), mode="nearest").reshape(-1, 3) if e else k for k, e in ((q, 0), (n, 1))); n = nrm(n); ken = np.maximum(np.abs(sa), np.abs(sb)).ravel()
        gom = gom(x.ravel(), y.ravel()) if callable(gom) else gom; hh = np.where(ken > .99, -gom, kal + kab * np.sqrt(np.clip((1 - sa.ravel() ** 4) * (1 - sb.ravel() ** 4), 0, 1))); v = q + n * hh[:, None]; i = np.arange(na * nb).reshape(na, nb); a, b_, c, e = (i[k].ravel() for k in (np.s_[:-1, :-1], np.s_[1:, :-1], np.s_[1:, 1:], np.s_[:-1, 1:])); f = np.r_[np.c_[a, b_, c], np.c_[a, c, e]]; f = f if (K.normaller(v, f) * n).sum() > 0 else f[:, ::-1]
        def cevre(o, m=90): t = np.linspace(0, 2 * np.pi, m, endpoint=False); X, Y_ = np.clip(np.cos(t) * 1.4, -1, 1) * o, np.clip(np.sin(t) * 1.4, -1, 1) * o; X, Y_ = s.kare(X, Y_, b); Q, N = har(X, Y_); return Q + N * (kal + kab * .5)
        return v, f, cevre
    @staticmethod
    def dikis(v, f, P, kapali=True, boy=.0080, ara=.0046, en=.0012, kal=.0006): return PR.dikis(K.Yuzey(v, f), PR.egri(P, ad=.008, kapali=kapali), boy, ara, en, kal, kapali=kapali)
    @staticmethod
    def fitil(P, N, r, k=8, kapali=False, sivri=.03):
        """eğri boyunca yuvarlak fitil; açık uçlar yuvarlanıp kapanır"""
        T_ = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if kapali else nrm(np.gradient(P, axis=0)); N = nrm(N - T_ * (N * T_).sum(1)[:, None]); B = np.cross(T_, N); m = len(P); t = np.linspace(0, 1, m); rr = np.full(m, r) if kapali else r * np.sqrt(np.clip(1 - np.clip(1 - np.minimum(t, 1 - t) / sivri, 0, 1) ** 2, .02, 1)); a = np.linspace(0, 2 * np.pi, k, endpoint=False); pr = rr[:, None, None] * np.stack([np.cos(a), np.sin(a)], 1)[None]; v, f, _ = YN.supur(P, N, B, pr, kapali); return v, f
    @staticmethod
    def cit(P, N, r, kal, n=10):
        """yuvarlak çıtçıt / düğme"""
        N = nrm(N[None])[0]; X = nrm(np.cross(UP, N)[None])[0]; Y = np.cross(N, X); a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.concatenate([P + N * h_ + r * k * (np.cos(a)[:, None] * X + np.sin(a)[:, None] * Y) for k, h_ in ((1.0, -.0015), (1.0, kal * .55), (.78, kal), (.40, kal * .82))] + [(P + N * kal * .80)[None]]); i = np.arange(n); j = (i + 1) % n; f = [np.stack([o * n + i, o * n + j, (o + 1) * n + j], 1) for o in range(3)] + [np.stack([o * n + i, (o + 1) * n + j, (o + 1) * n + i], 1) for o in range(3)] + [np.stack([3 * n + i, 3 * n + j, np.full(n, 4 * n)], 1)]; f = np.concatenate(f); return v, f if (K.normaller(v, f)[:n] * (v[:n] - P)).sum() > 0 else f[:, ::-1]
    # ---------------------------------------------------------------- amblem: erkeğin girdabı, her bedende tam yuvarlak
    def amblem(s, kay, Y, mer, n2, R, yuk=.0022):
        """kay: girdabın parçaları (v0, f0, c); düzleme açılır, yuvarlatılır, R yarıçapla Y yüzeyine indirilir. Döner [(v, f, c, fi, w)]"""
        v = np.concatenate([p["v0"] for p in kay]); c1 = (v.min(0) + v.max(0)) / 2; n1 = np.linalg.svd(v - v.mean(0), full_matrices=False)[2][2]; dis = np.sign(((K.normaller(kay[0]["v0"], kay[0]["f0"])) @ n1).sum()) or 1; n1 = n1 * dis
        ek = lambda n: (lambda y: (np.cross(y, n), y))(nrm((UP - n * n[1])[None])[0]); x1, y1 = ek(n1); n2 = nrm(np.asarray(n2, float)[None])[0]; x2, y2 = ek(n2); D = [np.c_[(p["v0"] - c1) @ x1, (p["v0"] - c1) @ y1] for p in kay]; hep = np.concatenate(D); og = hep.mean(0); ez, eV = np.linalg.eigh(np.cov((hep - og).T)); A = eV @ np.diag(ez ** -.5) @ eV.T; D = [(d - og) @ A.T for d in D]; hep = np.concatenate(D); orta = (hep.min(0) + hep.max(0)) / 2; ol = R / np.linalg.norm(hep - orta, axis=1).max(); O = []
        for j, (p, d) in enumerate(zip(kay, D)):
            uv = (d - orta) * ol; P_ = mer + uv[:, :1] * x2 + uv[:, 1:] * y2; q, n = s.at(Y, P_, n2, .08); O.append((q + n * (yuk + .0006 * j), p["f0"].copy(), p["c"][:len(q)].copy()))
        return O
    # ---------------------------------------------------------------- etek / bel: kumaşlar aynı kemikle bükülür, bacak delmez
    def etek_bukum(s, L, etek, paca, y0, mer, deger=(0, .3, .4, .5, .6, .7, .8), bant=(.12, .0)):
        """L: {ad: dict(v,f,W)} simetrik uzayda bele inen üst katmanlar; etek: içlerinden delinmesi ölçülen; paca: [dict(v,W)]. k seçilir: koşuda bacak etekten çıkmasın, dalga en az"""
        AG = np.linspace(-np.pi, np.pi, 73)[:-1]; aci = lambda v: np.arctan2(v[:, 0] - mer[0], v[:, 2] - mer[2]); fark = lambda a, t: np.abs((a - t + np.pi) % (2 * np.pi) - np.pi)
        def cev(x, n):
            for _ in range(n): x = (np.roll(x, 1, 0) + 2 * x + np.roll(x, -1, 0)) / 4
            return x
        al = lambda x, v: np.stack([np.interp(aci(v), AG, x[:, k], period=2 * np.pi) for k in range(x.shape[1])], 1)
        pv = np.concatenate([p["v"] for p in paca]); pW = np.concatenate([p["W"] for p in paca]); hl = (pv[:, 1] > y0 - .13) & (pv[:, 1] < y0 - .02); a = aci(pv[hl]); Wh = cev(np.array([pW[hl][np.argsort(fark(a, t))[:40]].mean(0) for t in AG]), 22); E = L[etek]; We = np.tile(E["W"].mean(0), (len(AG), 1)); es = {k: p["W"].copy() for k, p in L.items()}
        def buk(k):
            ka = (k * (.22 + .78 * ss(-.45, .55, np.cos(AG))))[:, None]; Wr = We * (1 - ka) + Wh * ka
            for ad, p in L.items(): m = ss(y0 + bant[0], y0 + bant[1], p["v"][:, 1])[:, None]; p["W"] = es[ad] * (1 - m) + al(Wr, p["v"]) * m; p["W"] /= p["W"].sum(1, keepdims=True)
        rr = E["v"][E["f"]].mean(1) - mer; rr[:, 1] = 0; dy = np.cross(E["v"][E["f"][:, 1]] - E["v"][E["f"][:, 0]], E["v"][E["f"][:, 2]] - E["v"][E["f"][:, 0]]); Ef = E["f"][(nrm(dy) * nrm(rr)).sum(1) > .5]          # yalnız dışa bakan yüz
        def olc(pz):
            po = lambda p: K.lbs(K.lbs(p["v"], p["W"], s.T.MA, None, True), p["W"], s.P.M(pz)); e = po(E); Yq = K.Yuzey(e, Ef); nr = 0; en = 0
            for p in paca: x = po(p)[p["v"][:, 1] < y0 + .02]; q, fi, w, d = Yq.yakin(x); t = ((x - q) * nrm(Yq.al(Yq.n, fi, w))).sum(1); m = (d < .09) & (t > .001) & (E["v"][Ef[fi]][:, :, 1].min(1) > E["v"][:, 1].min() + .003); nr += int(m.sum()); en = max(en, t[m].max() if m.any() else 0)
            u = e[E["v"][:, 1] > np.median(E["v"][:, 1])]; b = u - u.mean(0); return nr, en, float(np.abs(b @ np.linalg.svd(b, full_matrices=False)[2][2]).max())
        sk = {}
        for k in deger: buk(k); sk[k] = olc("kosu"); print("BEL %.1f  dururken %s  koşarken %d nokta %.0f mm  dalga %.0f mm" % (k, olc("durus")[0], sk[k][0], sk[k][1] * 1000, sk[k][2] * 1000))
        k = min(sk, key=lambda k: (round(max(0, sk[k][1] - .003), 3), k)); buk(k); print("BEL secilen", k); return k
