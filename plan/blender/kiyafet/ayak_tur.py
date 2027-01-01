"""Öteki ayakkabı türleri, aynı işçilikle: çizme / bot (konç boyu, kat izi, ağız bandı, bağcık, metal plaka, kürk), tabi (ayrık burunlu), zōri (hasır taban + parmak arası kayış).
kur(tur, g, desen, c1, c2, paca) → Ayak (parçalar düz bacak duruşunda). paca: kumaşın indiği yer; konç onun içine girer
python ayak_tur.py <tur> <g> [desen] [c1 hex] [c2 hex] → ayak/tur_<tur>_<desen>_<g>.bin"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, kit as K, yeni as Y, ayakkabi as AY
from kit import ss, nrm
from atolye import At
from ayakkabi import UP, METAL, boya
from scipy.ndimage import gaussian_filter1d as g1
from scipy.spatial import ConvexHull
HASIR = np.array([.74, .62, .38])


class Tur(AY.Ayak):
    def yuk(s, tur): return dict(cizme=s.ay + .200 * s.o, bilek_bot=s.ay + .092 * s.o, diz_cizme=s.diz - .020 * s.o, sargili_bot=s.ay + .110 * s.o, zirhli_tozluk=s.diz - .020 * s.o, tabi=s.ay + .060 * s.o, yuksek_sandal=s.ay + .076 * s.o, uzun_shinobi=s.ay + .56 * (s.diz - s.ay) + .032 * s.o)[tur]

    def bot(s, sd, yk, c1, c2, tabi=False, desen=0, paca=None, plaka=False):
        T, o, ay, zf, pz = s.T, s.o, s.ay, s.zf, s.pz; x0 = s.j[sd + "Foot"][0]; yn = Y.YON[sd]; ic = paca is not None and paca < yk + .055                # arada dar boşluk kalacaksa konç paçanın içine uzar
        if ic: yk = paca + .014
        a_, b_ = s.j[sd + "LowerLeg"], s.j[sd + "Foot"]; bol = .0030 if tabi else .0065
        fx = np.array([q for q in T.v if abs(q[0] - x0) < .09 and q[1] < .05 and abs(q[2] - pz) < .012]); mx, hw = (fx[:, 0].min() + fx[:, 0].max()) / 2, np.ptp(fx[:, 0]) / 2; tepe = max(q[2] for q in T.v if abs(q[0] - x0) < .09 and q[1] < .05); xg = mx - yn * hw * .34
        on = T.v[(np.abs(T.v[:, 0] - x0) < .09) & (T.v[:, 1] < .075) & (T.v[:, 2] > pz - .045)]; kab = ConvexHull(on).equations                      # parmakların dışbükey kabuğu: burun tek yuvarlak yüzey
        def alan(p):
            d, fi, w = T.Y.isaretli(p, 8); y = p[:, 1]; k = (.0070 + bol * ss(ay + .010 * o, ay + .075 * o, y) + .0022 * ss(.05, .012, y)) * o; k = np.where(ic, k * (1 - .88 * ss(yk - .060, yk - .018, y)), k); u = (p - [mx, .021, pz + (tepe - pz) * .30]) / [hw + .005, .0275, (tepe - pz) * .74 + .010]; burun = np.minimum((np.linalg.norm(u, axis=1) - 1) * .020, (p @ kab[:, :3].T + kab[:, 3]).max(1) - .0074)          # parmakların üstünü tek yüzey örter
            q = Y.smin(d - k, burun, .006)
            q = np.maximum(q, .0015 - p[:, 0] * yn)                                                   # yalnız kendi bacağı
            if tabi: q = np.maximum(q, .0050 - np.hypot(p[:, 0] - xg, np.minimum(p[:, 2] - pz - .002, 0)))
            return q
        v, f = K.sdf_ag(alan, [x0 - .125, -.012, -.19], [x0 + .125, yk + .03, tepe + .035], h=.0050 if yk < ay + .15 else .0062, yum=1.7, duz=8); m = b_ + (a_ - b_) * ((yk - b_[1]) / (a_[1] - b_[1])); eg = .10 if not ic else 0; v, f = K.kes(v, f, yk + eg * (v[:, 2] - m[2]) - v[:, 1]); v, f = K.kes(v, f, v[:, 1] - .0035); v, f = K.en_buyuk(v, f); v = K.kenar_duz(v, f, sig=.005)
        n = K.normaller(v, f); an = np.arctan2((v[:, 0] - x0) * yn, v[:, 2] - zf); h = (.0020 if not tabi else .0011) * np.exp(-((v[:, 1] - ay - .018 * o) / (.024 * o)) ** 2) * np.sin((v[:, 1] - ay) / o * 190 + 1.6 * np.cos(an)) * (.45 + .55 * np.cos(an) ** 2); h = np.maximum(h, -.0004); h = h + (.0016 * np.exp(-((v[:, 1] - ay - .11 * o) / (.030 * o)) ** 2) * np.sin((v[:, 1] - ay) / o * 130 + 2 * np.sin(an)) if yk > ay + .15 else 0); h = h * (1 - ss(yk - .055, yk - .020, v[:, 1])) if ic else h; v = K.duzle(v + n * (h * o)[:, None], f, 1)      # kumaşın altına giren ağız düz: kıvrım dışarı taşmasın
        Wb = K.agirlik(v, f, T.Y, T.W, 10); m_ = ss(.050, .018, v[:, 1])[:, None]; W = Wb * (1 - m_) + s.ayak_W(sd, v) * m_; c = boya(v, f, c1)
        fy = v[:, 1] - ay
        if desen == 1: c = np.where(((v[:, 2] > pz - .004) & (v[:, 1] < .055))[:, None], np.asarray(c2), c)
        V2, F2, src, ast = K.kenarla(v, f, .0032, .012, adim=3); s.ek("ayak_ust", V2, F2, np.where((ast > .6)[:, None], np.asarray(c1) * .5, c[src]), W[src]); Yz = K.Yuzey(v, f); al = lambda q: (lambda r: Yz.al(W, r[1], r[2]))(Yz.yakin(q))
        for L in K.donguler(f):
            P = v[L]
            if P[:, 1].mean() < .03: continue
            en, kal = (.0095, .0032) if tabi else (.0140, .0040); vv, ff, _ = Y.serit(Yz, P - UP * en * .42, en * o, kal, True, yum=2.0, adim=.007); s.ek("ayak_agiz", vv, ff, np.asarray(c2 if desen in (3, 9) else c1) * (1.0 if desen in (3, 9) else .72), al(vv))
        def dik(P, r=.0011): vv, ff = At.dikis(v, f, P, False, .0058, .0036, r, .0006); s.ek("ayak_dikis", vv, ff, np.clip(np.asarray(c1) * 1.7 + .12, 0, 1), al(vv))
        if tabi:                                                                                      # arkada kopçalı yırtmaç
            yy = np.linspace(yk - .006, .050 * o, 22); q, nn = At.at(Yz, np.stack([np.full(22, x0 - yn * .018 * o), yy, np.full(22, -.18)], 1), np.array([0, 0, -1.0]), .02); vv, ff, _ = Y.serit(Yz, q, .0042, .0012, yum=1.2, adim=.004); s.ek("ayak_yirtmac", vv, ff, np.asarray(c1) * .5, al(vv))
            for t in (.18, .50, .82): i = int(t * 21); N = nrm(nn[i][None])[0]; X = nrm(np.cross(UP, N)[None])[0]; Yy = np.cross(N, X); vv, ff = Y.kutu(q[i] + N * .0018, X, Yy, N, .0066 * o, .0030 * o, .0010, r=.0007)[:2]; s.ek("ayak_kopca", vv, ff, METAL, np.tile(al(q[i:i + 1]), (len(vv), 1)))
        else:                                                                                          # topuk derisi, burun dikişi, yan dikiş
            t_ust = (.062 - .030 * ss(zf - .020, zf + .062, v[:, 2])) * o - v[:, 1]; hv, hf, hW = K.kes(v, f, t_ust, W); hv, hf, hW = K.kes(hv, hf, zf + .064 - hv[:, 2], hW); hn = K.normaller(hv, hf); V2, F2, src, ast = K.kenarla(hv + hn * .0018, hf, .0016, .006, adim=2); s.ek("ayak_topuk", V2, F2, np.asarray(c1) * .78, hW[src])
            a = np.linspace(-1.42, 1.42, 36); d = np.stack([np.sin(a), np.cos(a), 0 * a], 1); q, _ = At.at(Yz, np.stack([np.full(36, mx), np.full(36, .014), pz - .014 + .018 * np.cos(a)], 1) + d * .075, d, .03); q = Y.yumusat(q, 1.0); vv, ff, _ = Y.serit(Yz, q, .0044, .0014, yum=1.5, adim=.005); s.ek("ayak_burun", vv, ff, np.asarray(c1) * .66, al(vv))
            if yk > ay + .06: yy = np.linspace(yk - .014, .062 * o, 30); m2 = b_ + (a_ - b_) * np.clip((yy - b_[1]) / (a_[1] - b_[1]), -.4, 1)[:, None]; q, _ = At.at(Yz, np.stack([m2[:, 0] + yn * .10, yy, m2[:, 2] - .004], 1), np.array([yn, 0, 0.0]), .02); vv, ff, _ = Y.serit(Yz, q, .0036, .0012, yum=1.5, adim=.006); s.ek("ayak_yan", vv, ff, np.asarray(c1) * .60, al(vv))
        eks = nrm((a_ - b_)[None])[0]; orta = lambda y: b_ + (a_ - b_) * ((y - b_[1]) / (a_[1] - b_[1]))
        def kus(y, en, kal, c, ad="ayak_kayis", eg=(0, 0)): vv, ff, _, P, N = Y.halka(T, Yz, orta(y), eks, en, kal, na=52, egim=eg, ic=.002); s.ek(ad, vv, ff, c, al(vv)); return P, N
        if desen == 2:                                                                                 # önde çapraz bağcık
            ys = np.arange(ay + .012 * o, yk - .016, .020 * o)
            for i, y in enumerate(ys):
                for u in (1, -1): t = np.linspace(-1, 1, 9); P = np.stack([orta(y)[0] + t * .017 * o * u, y + (t * .5 + .5) * .020 * o, np.full(9, orta(y)[2] + .075)], 1); q, _ = At.at(Yz, P, np.array([0, 0, 1.0]), .05); vv, ff, _ = Y.serit(Yz, q, .0040, .0026 + .0008 * (u > 0), yum=.8, adim=.004); s.ek("ayak_bag", vv, ff, c2, al(vv))
        if desen == 4:
            for y in np.arange(ay + .028 * o, yk - .018, .034 * o): kus(y, .011 * o, .0026, np.asarray(c2), "ayak_serit")
        if desen == 9:
            for y in np.arange(ay + .045 * o, yk - .03, .062 * o): P, N = kus(y, .015 * o, .0036, np.asarray(c2)); i = int(np.argmax((N * [yn, 0, .5]).sum(1))); N_ = nrm((N[i] * [1, 0, 1])[None])[0]; vv, ff = Y.kutu(P[i] + N_ * .0045, np.cross(UP, N_), UP, N_, .0085, .0095, .0014, .001); s.ek("ayak_kopca", vv, ff, METAL, np.tile(al(P[i:i + 1]), (len(vv), 1)))
        if desen == 8:
            for y in np.arange(ay + .05 * o, yk - .02, .045 * o):
                for u in (-.6, 0, .6): d = np.array([np.sin(u), 0, np.cos(u)]); q, nn = At.at(Yz, (orta(y) + d * .12)[None], d, .02); N_ = nrm(nn[:1])[0]; X = nrm(np.cross(UP, N_)[None])[0]; vv, ff = Y.kutu(q[0] + N_ * .0012, X, np.cross(N_, X), N_, .0058, .0058, .0024, .0016); s.ek("ayak_kopca", vv, ff, METAL, np.tile(al(q[:1]), (len(vv), 1)))
        if desen == 5 or plaka:                                                                        # kaval plakası: üç dilim, iki kayış
            alt, ust = ay + .050 * o, yk - .022 * o; nd = 3
            for u in (.22, .80): kus(alt + (ust - alt) * u, .013 * o, .0034, np.asarray(c1) * .55)
            for k in range(nd):
                y0, y1 = alt + (ust - alt) * k / nd, alt + (ust - alt) * (k + 1.12) / nd; A = np.linspace(-1.02, 1.02, 15); H = np.linspace(y1, y0, 7); G = np.zeros((15, 7, 3))
                for j, y in enumerate(H): d = np.stack([np.sin(A), 0 * A, np.cos(A)], 1); m3 = orta(min(y, a_[1])); q, _ = At.at(Yz, m3 + d * .14, d, .02); r = np.linalg.norm((q - m3)[:, [0, 2]], axis=1); r = g1(r, 1.5, mode="nearest"); G[:, j] = m3 * [1, 0, 1] + UP * y + d * (r + (.0085 + .0040 * (1 - np.abs(A)) - .0030 * j / 6) * o)[:, None]
                vv, ff = Y.levha(G, .0030); s.ek("ayak_plaka", vv, ff, METAL * (.92 - .05 * k), al(vv))
        if desen == 6:                                                                                 # kürk ağız
            r = np.random.default_rng(5); m3 = orta(yk - .012); P, N = kus(yk - .012, .034 * o, .0085, np.array([.80, .77, .71]), "ayak_kurk"); VV, FF, M = [], [], 0
            for k, (dy, te) in enumerate(((.006, -.55), (-.006, -.95), (-.016, -1.2))):
                for i in range(0, 52, 2): i2 = (i + k) % 52; N_, X = N[i2], nrm(np.cross(UP, N[i2])[None])[0]; kok = P[i2] + UP * dy * o + N_ * .006; uc = kok + (N_ * .55 + UP * te) * .024 * o * r.uniform(.8, 1.2) + X * r.normal(0, .004); e = .0068 * o; g = np.array([kok - X * e, kok + N_ * e * .7, kok + X * e, uc]); f4 = np.array([(0, 1, 3), (1, 2, 3), (2, 0, 3)]); q = g - g.mean(0); f4 = f4 if np.einsum("ij,ij->i", q[f4[:, 0]], np.cross(q[f4[:, 1]], q[f4[:, 2]])).sum() > 0 else f4[:, ::-1]; VV.append(g); FF.append(f4 + M); M += 4
            vv, ff = np.concatenate(VV), np.concatenate(FF); s.ek("ayak_kurk", vv, ff, np.array([.90, .87, .81]), al(vv))
        s.yk = yk; return v

    def zori(s, sd, kayis, ton=HASIR):
        """çıplak ayak (bedenin kendi ayağı) altında iki katlı hasır taban, parmak arasından iki yana kayış"""
        T, o, pz, zf = s.T, s.o, s.pz, s.zf; x0 = s.j[sd + "Foot"][0]; yn = Y.YON[sd]; e = s.TAB, s.ARA; s.TAB, s.ARA = np.asarray(ton) * .62, np.asarray(ton); s.taban(sd, T.v[(np.abs(T.v[:, 0] - x0) < .09) & (T.v[:, 1] < .02)]); s.TAB, s.ARA = e
        fx = np.array([q for q in T.v if abs(q[0] - x0) < .09 and q[1] < .05 and abs(q[2] - pz) < .012]); mx, hw = (fx[:, 0].min() + fx[:, 0].max()) / 2, np.ptp(fx[:, 0]) / 2; on = np.array([mx - yn * hw * .34, 0, pz + .004]); m = (np.abs(T.v[:, 0] - x0) < .10) & (T.v[:, 1] < .12); Yb = T.Y
        for u in (1, -1):
            t = np.linspace(0, 1, 26); P = np.stack([on[0] + (mx + u * hw * 1.02 - on[0]) * ss(0, 1, t) ** .8, np.full(26, .085), on[2] + (zf * .45 + pz * .55 - on[2]) * t], 1); q, n_ = At.at(Yb, P, UP, .02); kon = ss(.62, 1, t)[:, None]; q[:, 1] = q[:, 1] * (1 - kon[:, 0]) + .006 * kon[:, 0]; q[:, 0] += u * .004 * o * kon[:, 0]; q[0] = [on[0], .010, on[2] + .003]; q = Y.yumusat(q, 1.2); N = nrm(n_ * [1, 1, .6] + UP * .2 + np.array([u * .5, 0, 0]) * kon); q = q + N * .0035
            T_ = nrm(np.gradient(q, axis=0)); B = nrm(np.cross(N, T_)); N = nrm(np.cross(T_, B)); r = .0052 * o; vv, ff, _ = Y.supur(q, N, B, [(np.cos(a) * r * .75, np.sin(a) * r) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)][::-1]); s.ek("ayak_hanao", vv, ff, kayis, s.ayak_W(sd, vv))


def kur(tur, g, desen=0, c1=(.2, .15, .1), c2=(.8, .78, .7), paca=None, sargi_ust=None, taban=None):
    c1, c2 = np.maximum(np.asarray(c1, float), .085), np.maximum(np.asarray(c2, float), .085); A = Tur(g, c1, sargi=c2, taban=c2 if desen == 7 else (.10, .095, .105)); A.konc = {}; A.T.sid = "ayak%d" % os.getpid()                     # ara dosya adı işe özel: aynı anda çalışan işler birbirini ezmesin
    for k, sd in enumerate(("Left", "Right")):
        p = paca[k] if paca is not None else None
        if tur in ("zori", "terlik"): A.zori(sd, c1); continue
        if tur == "koyu_sandalet": A.zori(sd, c1, ton=np.array([.115, .108, .112])); A.T.parca[:] = [q for q in A.T.parca if q["ad"] != "ayak_hanao"]; continue
        if tur == "uzun_shinobi":                                                                     # uzun ninja botu: açık burunlu ninja sandaleti, konç baldıra çıkar, ağzı paçanın içinde
            e = A.agz; A.agz = max(A.yuk(tur), p + .030 * A.o) if p is not None else A.yuk(tur); uv = A.ust(sd, yirtmac=False, bol=.0050); A.taban(sd, uv); A.konc[sd] = A.agz; A.agz = e; continue
        yk = A.yuk(tur); v = A.bot(sd, yk, c1, c2, tabi=tur == "tabi", desen=desen, paca=p, plaka=tur == "zirhli_tozluk"); A.taban(sd, v); A.konc[sd] = A.yk
        if tur == "sargili_bot" and (p is None or p > A.yk + .02): e = A.agz; A.agz = A.yk + .004; A.sargi(sd, min(p + .012 if p is not None else 9, A.diz - .030 * A.o)); A.agz = e
    A.T.sade(dict(ayak_ust=1700 if tur == "uzun_shinobi" else 1500 if tur in ("cizme", "diz_cizme", "zirhli_tozluk") else 1350, ayak_topuk=380)); return A


if __name__ == "__main__":
    a = sys.argv + [None] * 5; A = kur(a[1], a[2], int(a[3] or 0), K.hexc(a[4] or "4a3424"), K.hexc(a[5] or "d9d1bd")); print("üçgen", sum(len(p["f"]) for p in A.T.parca)); A.T.yaz("tur_%s_%d_%s" % (a[1], int(a[3] or 0), a[2]), "ayak")
