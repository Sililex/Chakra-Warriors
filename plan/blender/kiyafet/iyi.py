"""Oyunun kendi kıyafet ağını iyileştirir: aynı parça, aynı kesim, aynı renk; kalınlık, düzgün kenar, kumaş kırışığı, boyalı ton eklenir."""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, parca as PR, takim as TK, osahne as OS, gecme as GC, duzen as DZ
from ayir import parcala, kaynat
from kit import ss, nrm, TMP
from scipy.ndimage import gaussian_filter1d


class Is:
    def __init__(s, sid, g, no):
        s.P = P = OS.Kisi(sid, g); s.sid, s.g, s.no = sid, g, no; s.M = P.M("durus"); s.h = []; s.cik = []; s.simg = {}; s.oad = {}; s.kat = {}; s.haric = []; s.sus = (); s.sira = []; s.kal = {}
        for p in parcala(P.ana):
            v, f, c, W, n = kaynat(p["v"], p["f"], p["c"], p["W"].astype(float), p["n"].astype(float)); v = K.lbs(v, W, s.M); m = K.normaller(v, f); nn = K.lbs(p["v"][:1] * 0, p["W"][:1], s.M) if False else None
            np_ = K.lbs(kaynat(p["v"], p["f"])[0], W, s.M, nrm(n))[1]; f = f if (m * np_).sum() > 0 else f[:, ::-1]; o_ = v.mean(0); hc = np.einsum("ij,ij->i", v[f[:, 0]] - o_, np.cross(v[f[:, 1]] - o_, v[f[:, 2]] - o_)).sum() / 6
            if len(v) < 110 and hc < -.3 * np.prod(np.ptp(v, axis=0)): f = f[:, ::-1]; print("yüzü ters parça düzeltildi", len(s.h))       # oyunda içi dışına dönük küçük kutular
            s.h.append(dict(v=v, f=f, c=c, W=W, v0=v.copy(), f0=f))
        b = P.bod; s.bv, s.bn = K.lbs(b["vd"].astype(float), b["W"], s.M, b["nd"].astype(float)); s.Yb = K.Yuzey(s.bv, b["f"], s.bn); s.bas = np.einsum("bij,bj->bi", s.M, np.c_[P.bas, np.ones(len(P.bas))])[:, :3]
    def b(s, k): return s.bas[s.P.i(k)]
    def ince(s, i, k=1, duz=2, kenar=0.0, sab=None):
        """i. parçayı böl + yumuşat (oyun çokgenlerini giderir), kesim kenarını düzelt"""
        p = s.h[i]
        for _ in range(k): p["v"], p["f"], p["c"], p["W"] = K.bol(p["v"], p["f"], p["c"], p["W"]); p["v"] = K.duzle(p["v"], p["f"], duz)
        if kenar: p["v"] = K.kenar_duz(p["v"], p["f"], kenar)
        return p
    def kol_s(s, p, sd):
        o, d, b = s.b(sd + "UpperArm"), s.b(sd + "LowerArm"), s.b(sd + "Hand"); a1, a2 = nrm(d - o), nrm(b - d); L = np.linalg.norm(d - o); u = (p - d) @ nrm(a1 + a2); return np.where(u < 0, L + (p - d) @ a1, L + (p - d) @ a2), a1, a2, L, L + np.linalg.norm(b - d)
    def sim_kol(s, i, sd, prof, pin0, pin1, **k):
        p = s.h[i]; q, a1, a2, L, T = s.kol_s(p["v"], sd); t = ss(L - .05, L + .05, q)[:, None]; r = p["v"] + (a1 * (1 - t) + a2 * t) * prof(q)[:, None]; pin = np.maximum(ss(pin0 + .02, pin0, q), ss(pin1 - .02, pin1, q)); s.sim_ek(i, pin, r, **k)
    def sim_ek(s, i, pin, r, **k):
        a = "h%d" % i; p = s.h[i]; par = dict(buyu=0.012, kare=40, egil=1.4, ger=20); par.update(k); s.simg.update({a + "_v": p["v"], a + "_f": p["f"], a + "_pin": pin, a + "_rest": r, a + "_par": json.dumps(par)}); s.simg.setdefault("l", []).append(a)
    def sim(s, taze=True):
        a, b = (os.path.join(TMP, "o_%s_%s_%s.npz" % (s.sid, s.g, x)) for x in ("sg", "sc")); g = dict(s.simg); g["adlar"] = np.array(g.pop("l"))
        if taze or not os.path.exists(b): np.savez(a, govde_v=s.bv, govde_f=s.P.bod["f"], **g); TK.blender("sim.py", a, b)
        O = np.load(b)
        for k in O.files: s.h[int(k[1:])]["v"] = O[k]
    def host(s, *L):
        """eski ve yeni ev sahibi yüzey: çocuk parçalar bununla taşınır"""
        E = PR.birlestir(*[(s.h[i]["v0"], s.h[i]["f0"]) for i in L]); N = np.concatenate([s.h[i]["v"][:len(s.h[i]["v0"])] for i in L]); return K.Yuzey(*E), N, K.Yuzey(*PR.birlestir(*[(s.h[i]["v"], s.h[i]["f"]) for i in L]))
    def giy(s, i, H, ic=.0, kenar=None, kat=0.0, k=1, duz=1):
        """parçayı ev sahibinin YENİ yüzeyine, oyundaki kendi yüksekliğiyle yeniden oturtur (kırışan kumaşa gömülmez)"""
        Ye, N, Yy = H; p = s.h[i]; q, fi, w, _ = Ye.yakin(p["v"]); n0 = nrm(Ye.al(Ye.n, fi, w)); p["h"] = ((p["v"] - q) * n0).sum(1); D = Ye.al(N - Ye.v, fi, w); L = K.komsu(p["f"], len(D))
        for _ in range(4): D = 0.5 * D + 0.5 * (L @ D)
        p["v"] = p["v"] + D
        for _ in range(k): p["v"], p["f"], p["c"], p["W"], p["h"] = K.bol(p["v"], p["f"], p["c"], p["W"], p["h"])
        if duz: p["v"] = K.duzle(p["v"], p["f"], duz)
        q, fi, w, _ = Yy.yakin(p["v"]); n = nrm(Yy.al(Yy.n, fi, w)); L = K.komsu(p["f"], len(n))
        for _ in range(3): n = nrm(n + L @ n)
        h = ((p["v"] - q) * n).sum(1); hh = np.maximum(p["h"], ic) + kat; bd = np.unique(K.sinir(p["f"]))
        if kenar is not None and len(bd): hh[bd] = kenar
        t = hh - h
        for _ in range(2): t = 0.5 * t + 0.5 * (L @ t)
        if kenar is not None and len(bd): t[bd] = (hh - h)[bd]
        p["v"] = p["v"] + n * t[:, None]; return p
    def sar(s, i, H, pay=.0015, k=1, kenar=False):
        """sargı şeridi: kendi yuvarlaklığını korur, kumaşın kırışığı şeride çıkmaz; yalnız gömülen yer halka boyunca birlikte kalkar"""
        Ye, N, Yy = H; p = s.h[i]; q, fi, w, _ = Ye.yakin(p["v"]); D = Ye.al(N - Ye.v, fi, w); L = K.komsu(p["f"], len(D))
        for _ in range(40): D = .3 * D + .7 * (L @ D)
        p["v"] = p["v"] + D
        for _ in range(k): p["v"], p["f"], p["c"], p["W"] = K.bol(p["v"], p["f"], p["c"], p["W"])
        p["v"] = K.duzle(p["v"], p["f"], 2); L = K.komsu(p["f"], len(p["v"])); bd = np.zeros(len(p["v"]), bool); bd[np.unique(K.sinir(p["f"]))] = True
        for _ in range(3):
            q, fi, w, _ = Yy.yakin(p["v"]); n = nrm(Yy.al(Yy.n, fi, w)); h = ((p["v"] - q) * n).sum(1); t = np.where(bd & (not kenar), 0, np.maximum(0, pay - h))
            for _ in range(8): t = np.maximum(t, .92 * np.asarray((L @ t)).ravel()); t = np.maximum(t, 0)
            for _ in range(4): t = .5 * t + .5 * (L @ t); n = nrm(n + L @ n)
            p["v"] = p["v"] + n * t[:, None]
        return p
    def kenar_yum(s, i, sig=5, sec=None):
        """serbest kenarı tek akıcı eğriye çevirir, içerisi birlikte uyar (yırtık / dişli uç kalmaz)"""
        p = s.h[i]; v = p["v"]; D = np.zeros_like(v); bd = np.zeros(len(v), bool); L = K.komsu(p["f"], len(v))
        for d in K.donguler(p["f"]):
            if len(d) < 12 or (sec is not None and not sec(v[d])): continue
            P_ = v[d]; a = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P_, -1, 0) - P_, axis=1))]; m = max(24, int(a[-1] / .003)); t = np.linspace(0, a[-1], m, endpoint=False); Q = np.stack([np.interp(t, a, np.r_[P_[:, k], P_[:1, k]]) for k in range(3)], 1); Q = gaussian_filter1d(Q, sig, axis=0, mode="wrap"); D[d] = np.stack([np.interp(a[:-1], np.r_[t, a[-1]], np.r_[Q[:, k], Q[:1, k]]) for k in range(3)], 1) - P_; bd[d] = True
        E = D.copy()
        for _ in range(10): E = np.where(bd[:, None], D, .9 * (L @ E))
        p["v"] = v + E
    def dilim(s, i, kol, sd, pay=.0045, yum=3):
        """kolun üst dilimi olan parça: kolun iyileşmiş yüzeyinden, parçanın oyundaki bitiş çizgisinde kesilir, oyundaki yüksekliği kadar dışa alınır"""
        p, k = s.h[i], s.h[kol]; q0 = s.kol_s(p["v0"], sd)[0]; Y0 = K.Yuzey(k["v0"], k["f0"]); r, fi, w, _ = Y0.yakin(p["v0"]); hh = ((p["v0"] - r) * nrm(Y0.al(Y0.n, fi, w))).sum(1); yk = max(float(np.median(hh)), .004) if pay is None else pay; L_ = K.donguler(p["f0"]); son = max(float(np.median(q0[d])) for d in L_)
        q = s.kol_s(k["v"], sd)[0]; v, f, W = K.kes(k["v"], k["f"], son - q, k["W"]); n = K.normaller(v, f); L = K.komsu(f, len(v))
        for _ in range(6): n = nrm(n + L @ n)
        v = K.duzle(v, f, yum) + n * yk; print("dilim", i, "bitiş %.3f yükseklik %.4f" % (son, yk)); p.update(v=v, f=f, W=W / W.sum(1, keepdims=True), c=np.tile(np.median(p["c"], 0), (len(v), 1))); return p
    def gom(s, i, Y, der=.002, r=.03, yum=8, sec=None):
        """üst parçanın alttakine değen kenarını yüzeyin altına gömer: basamaklı uç görünmez"""
        p = s.h[i]; v = p["v"]; bd = np.unique(K.sinir(p["f"])); q, fi, w, _ = Y.yakin(v[bd]); m = np.linalg.norm(q - v[bd], axis=1) < r; m &= True if sec is None else sec(v[bd]); D = np.zeros_like(v); D[bd[m]] = (q - nrm(Y.al(Y.n, fi, w)) * der - v[bd])[m]; sb = np.zeros(len(v), bool); sb[bd[m]] = True; L = K.komsu(p["f"], len(v)); E = D.copy()
        for _ in range(yum): E = np.where(sb[:, None], D, .9 * (L @ E))
        p["v"] = v + E
    def _cift(s, ad, i, kal=.004, ic=.8, hedef=None, **k):
        """tam çift yüzlü kumaş (içi görünen yaka, pelerin)"""
        s.oad[i] = ad; p = s.h[i]; v, f, src, ast = K.cift_yuz(p["v"], p["f"], kal); s.ver(ad, v, f, s.boya(v, f, p["c"][src], ast=ast, astar=np.median(p["c"], 0) * ic, **k), p["W"][src], hedef)
    def _dikis(s, ad, i, ic=.008, sec=None, renk=None, boy=.0075, ara=.0055, koyu=.62):
        """kenara paralel makine dikişi (parçanın kendi renginin koyusu)"""
        p = s.h[i]; Y = K.Yuzey(p["v"], p["f"]); V = []
        for L in K.donguler(p["f"]):
            if len(L) < 24 or (sec is not None and not sec(p["v"][L])): continue
            P_ = PR.egri(gaussian_filter1d(p["v"][L], 3, axis=0, mode="wrap"), ad=.01, kapali=True); T = nrm(np.roll(P_, -1, 0) - np.roll(P_, 1, 0)); _, fi, w, _ = Y.yakin(P_); D = nrm(gaussian_filter1d(np.cross(T, nrm(Y.al(Y.n, fi, w))), 2, axis=0, mode="wrap")); V.append(PR.dikis(Y, P_ - D * ic, boy, ara, .0016, .0012, kapali=True))
        if V: v, f = PR.birlestir(*V); _, fi, w, _ = Y.yakin(v); s.ver(ad, v, f, np.c_[np.tile(np.median(p["c"], 0) * koyu if renk is None else renk, (len(v), 1)), np.zeros(len(v))], Y.al(p["W"], fi, w))
    def icine(s, i, Y, pay=.004, yer=None):
        """alttaki katmanı üstteki yüzeyin altına iter (kumaşın içinden çıkan leke kalmaz)"""
        p = s.h[i]; L = K.komsu(p["f"], len(p["v"]))
        for _ in range(3):
            q, fi, w, _ = Y.yakin(p["v"]); n = nrm(Y.al(Y.n, fi, w)); r = p["v"] - q; h = (r * n).sum(1); yan = np.linalg.norm(r - n * h[:, None], axis=1); t = np.where((yan < .002) & (h < .03), np.maximum(0, h + pay), 0)
            if yer is not None: t = np.where(yer(p["v"]), t, 0)
            for _ in range(3): t = np.maximum(t, .85 * np.asarray(L @ t).ravel())
            p["v"] = p["v"] - n * t[:, None]
    def tasi(s, i, H):
        """parça i, ev sahibi yüzeyin kaydığı kadar kayar (şekli bozulmadan)"""
        Ye, N, _ = H; p = s.h[i]; _, fi, w, _ = Ye.yakin(p["v"]); D = Ye.al(N - Ye.v, fi, w); L = K.komsu(p["f"], len(D))
        for _ in range(6): D = 0.5 * D + 0.5 * (L @ D)
        p["v"] = p["v"] + D
    def otur(s, i, Y, ic, kenar=-0.002, gen=0.0):
        """yüzeye oturan yama: iç köşe en az ic kadar üstte, sınır yüzeye gömülü → temiz çizgi, diş diş kesişim yok"""
        p = s.h[i]; q, fi, w, _ = Y.yakin(p["v"]); n = nrm(Y.al(Y.n, fi, w)); h = ((p["v"] - q) * n).sum(1); hh = np.maximum(h, ic); bd = np.unique(K.sinir(p["f"])); yat = p["v"] - n * h[:, None]
        if len(bd): hh[bd] = kenar
        p["v"] = yat + n * hh[:, None]
    def boya(s, v, f, c, ana=None, koru=0.35, **k):
        """oyunun rengi korunur; üstüne çukur / sırt tonu ve iri boya lekesi"""
        m = np.median(c, 0) if ana is None else np.asarray(ana); return TK.boya(v, f, m * (1 - koru) + c * koru, **k)
    def ver(s, ad, v, f, c, W, hedef=None, uv=8.0): s.cik.append(dict(ad=ad, v=v, f=f, c=c, W=W / W.sum(1, keepdims=True), n=K.normaller(v, f), hedef=hedef, uv=uv))
    def kumas(s, ad, i, kal=0.004, ic=0.03, hedef=None, **k): s.oad[i] = ad; s.kal[i] = kal; s.sira.append(lambda: s._kumas(ad, i, kal, ic, hedef, **k))
    def duz(s, ad, i, hedef=None, **k): s.oad[i] = ad; s.sira.append(lambda: s._duz(ad, i, hedef, **k))
    def cift(s, ad, i, kal=.004, ic=.8, hedef=None, **k): s.oad[i] = ad; s.kal[i] = kal; s.sira.append(lambda: s._cift(ad, i, kal, ic, hedef, **k))
    def dikis(s, *a, **k): s.sira.append(lambda: s._dikis(*a, **k))
    def _kumas(s, ad, i, kal=0.004, ic=0.03, hedef=None, **k):
        """kenarı kalın, içi dönen kumaş"""
        s.oad[i] = ad; p = s.h[i]; v, f, src, ast = K.kenarla(p["v"], p["f"], kal, ic); c = s.boya(v, f, p["c"][src], ast=ast, astar=np.median(p["c"], 0) * 0.55, **k); s.ver(ad, v, f, c, p["W"][src], hedef)
    def _duz(s, ad, i, hedef=None, **k): p = s.h[i]; s.ver(ad, p["v"], p["f"], s.boya(p["v"], p["f"], p["c"], **k), p["W"], hedef)
    def ayak(s, pay=0.0042, kal=0.003):
        """oyunda gövdeye boyanan sandalet üstü: aynı sınır, aynı renk, gerçek kalınlık; taban oyunun kendi tabanı"""
        P = s.P; b = P.bod; d = b["vd"].astype(float); v, f, W, n = kaynat(d, b["f"], b["W"].astype(float), b["nd"].astype(float)); m = (v[:, 1] < P.kutu[1] + .035); v, f, W, n = K.ayikla(v, f[m[f].all(1)], W, n); v, f, W = K.bol(v, f, W); v = K.duzle(v, f, 1); v, f, W = K.kes(v, f, P.parmak_z + .004 - v[:, 2], W); v, f, W = K.kes(v, f, P.kutu[1] + .02 - v[:, 1], W); W /= W.sum(1, keepdims=True); v = K.kenar_duz(v, f, .006); v = v + K.normaller(v, f) * pay; v = K.duzle(v, f, 2); v[:, 1] = np.maximum(v[:, 1], .0005); v = K.lbs(v, W, s.M); v2, f2, src, ast = K.kenarla(v, f, kal, .012)
        c = np.tile(P.pal[6][:3], (len(v2), 1)); s.ver("sandalet", v2, f2, TK.boya(v2, f2, P.pal[6][:3], ast=ast, cukur=.9), W[src], 2200)
        r = P.rig; yk = v2[:, 1].min(); v, f, W = kaynat(r["vd"].astype(float), r["f"], r["W"].astype(float)); m = v[:, 1] < .2; v, f, W = K.ayikla(v, f[m[f].all(1)], W)
        if len(f): v, f, W = K.bol(v, f, W); v = K.lbs(v, W, s.M); d_ = K.lbs(v, W, s.M, None, True)[:, 1]; c = np.where((d_ > .045)[:, None], P.pal[6][:3], np.array([.115, .085, .075])); s.ver("taban", v, f, TK.boya(v, f, c, cukur=.5), W, 900)
    def sirt(s, ana, *a, **k):
        for p in s.h: p["r"] = K.lbs(p["v"], p["W"], s.M, None, True)
        DZ.sirt(s.P, s.h, ana, *a, **k)
        for p in s.h: p["v"] = K.lbs(p.pop("r"), p["W"], s.M); p["v0"] = p["v"].copy()
    def oyuk(s, i, kol, sd, **k): DZ.oyuk(s.P, s.M, s.h[i], s.h[kol], sd, **k)
    def kno(s, a): return max(((len(k), v) for k, v in s.kat.items() if a.startswith(k)), default=(0, 50))[1]
    def hv(s, a, b): return any((a.startswith(x) and b.startswith(y)) or (a.startswith(y) and b.startswith(x)) for x, y in s.haric)
    def temizle(s):
        for p in s.cik: p["r"] = K.lbs(p["v"], p["W"], s.M, None, True); p["k"] = s.kno(p["ad"]); p["sus"] = any(p["ad"].startswith(x) for x in s.sus); p["uzak"] = .06 if p["ad"] in ("ic", "bel") else .02
        DZ.temizle(s.P, s.cik, s.hv, GC.pozlar(s.P), tur=1)
        for p in s.cik: p["v"] = K.lbs(p["r"], p["W"], s.M); p["n"] = K.normaller(p["v"], p["f"])
    def bitir(s):
        if s.kat:                                                                       # önce tek katlı kumaşta geçmeyi çöz, sonra kalınlık ver, en son görünmeyen yüzü sil
            L = []
            for i, a in s.oad.items(): p = s.h[i]; p.update(ad=a, k=s.kno(a), sus=any(a.startswith(x) for x in s.sus), kal=s.kal.get(i, 0), r=K.lbs(p["v"], p["W"], s.M, None, True)); L.append(p)
            DZ.temizle(s.P, L, s.hv, GC.pozlar(s.P), sil=False)
            for p in L: p["v"] = K.lbs(p["r"], p["W"], s.M)
        for q in s.sira: q()
        if s.kat: s.temizle()
        a, b = (os.path.join(TMP, "o_%s_%s_%s.npz" % (s.sid, s.g, x)) for x in ("dg", "dc")); D = {}; ad = []
        for i, p in enumerate(s.cik):
            if p["hedef"] and p["hedef"] < len(p["v"]): k = "p%d" % i; ad.append(k); D[k + "_v"], D[k + "_f"], D[k + "_hedef"] = p["v"], p["f"], p["hedef"]
        np.savez(a, adlar=np.array(ad), **D); TK.blender("sade.py", a, b); O = np.load(b); T = {k: [] for k in "vnfcWu"}; nv = 0; pn = []
        for i, p in enumerate(s.cik):
            v, f, n, c, W = p["v"], p["f"], p["n"], p["c"], p["W"]
            if "p%d_v" % i in O.files:
                Y = K.Yuzey(v, f, n); v, f = O["p%d_v" % i], O["p%d_f" % i]; _, fi, w, _ = Y.yakin(v, 14); g = K.normaller(v, f); n = nrm(Y.al(n, fi, w)); n = np.where(((n * g).sum(1) < .2)[:, None], g, n); c, W = Y.al(c, fi, w), Y.al(W, fi, w)
            ax = np.abs(n).argmax(1); uv = np.where((ax == 0)[:, None], v[:, [2, 1]], np.where((ax == 1)[:, None], v[:, [0, 2]], v[:, [0, 1]])) * p["uv"]; print("  %-12s %5d" % (p["ad"], len(v)))
            for k, x in zip("vnfcWu", (v, n, f + nv, c, K.dort(W), uv)): T[k].append(x)
            nv += len(v); pn.append(np.full(len(v), i))
        v, n, f, c, W, uv = (np.concatenate(T[k]) for k in "vnfcWu"); r, rn = K.lbs(v, W, s.M, n, True); print("SET", s.sid, s.g, "köşe", len(v), "(oyunda %d)" % (len(s.P.ana["v"]) + (len(s.P.rig["v"]) if s.P.rig else 0)), "TEPE BELLEK MB", TK.bellek()); np.savez(os.path.join(TMP, "o_%s_%s_son.npz" % (s.sid, s.g)), v=r, n=rn, f=f, c=c, W=W, uv=uv, pn=np.concatenate(pn), pad=np.array([p["ad"] for p in s.cik]), oyun_ad=json.dumps(s.oad), kat=json.dumps(s.kat), haric=json.dumps(s.haric))
