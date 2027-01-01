"""Sumie — kullanıcının kendi görseli (8de5db2a). Krem kısa üst: sağ kolsuz, sol kol çok geniş ve üstünde fırça darbeleri; yana kapanan önde üç tahta düğme, etekte mürekkep sıçraması;
petrol yeşili dik yakalı içlik + sağda kolluk, üstünde boş plakalı bant; bordo kuşak, önde uzun uçlar; sağda dört fırçalı deri kılıf, solda kayışlı tomar; lacivert bol şalvar, krem baldır sargısı"""
from ai_kit import *
KREM, KREM_A, KREM_G = H("c9bda6"), H("d8cdb8"), H("9d907a"); MUR = H("191719"); PET = H("1c3a41"); LAC = H("262a3c"); BOR, BOR_A, BOR_G = H("74202b"), H("8a303a"), H("4c121b"); TAHTA = H("8a5a2c"); DERI = H("5a3524"); SARG = H("d6cbb4"); ALT = H("b58a3a"); LEV = H("a9acb2"); KIL = H("e2dccd"); KOYU = R(.082, .076, .080)


def ss_sumie(G):
    temel(G, PET, LAC, SARG, pa=.50, yaka=.036); o, T = G.o, G.T; WT = lambda p: Y.agirlik_kop(T, p, T.v, T.W); salvar(G, LAC, pa=.50, prof=(.054, .058, .094, .112, .112, .108, .098, .084, .071), kir=KIR1, golge=.45); sandalet(G, KOYU, KOYU, ek=.0120)
    # sağ kolluk (içliğin kolu)
    t = kolt(G, T.v); v, f, W, n = K.kes(T.v, T.f, np.where((T.v[:, 0] < 0) & (T.kolW > .12), np.minimum(1.93 - t, t - .50) * .2, -.05), T.W, T.n); n = nrm(n); t = kolt(G, v); a = np.arctan2(v[:, 2], v[:, 1] - 1.2); kv = np.exp(-((t - 1.05) / .18) ** 2) * np.sin(t * 40 + a * 2) + .6 * np.exp(-((t - 1.80) / .14) ** 2) * np.sin(t * 60) + .4 * np.exp(-((t - .62) / .1) ** 2) * np.sin(t * 50 + a); v = v + n * ((.0050 + .0022 * kv) * o)[:, None]; v2, f2, src, ast = K.kenarla(v, f, .0030, .006); T.ekle("kolluk", v2, f2, PET * (1 + .12 * kv[src])[:, None], W[src]); G.hedef["kolluk"] = 2600
    U = ust(G, "ust", KREM, KREM_A, KREM_G, kol=(1.74, 0), rl=((.057, .052, 1.5), (.058, .02, 1.5)), sark=.020, dus=.62, alt=.010, pay=.0185, omuz=.012, kivrim=.0045, etek_ac=.010, tur=70, kes=lambda v: np.where(np.abs(v[:, 0]) < .165 * o, v[:, 1] - G.belY - (.058 - .046 * np.exp(-((v[:, 0] + .030 * o) / (.050 * o)) ** 2) * (v[:, 2] > 0)) * o, .05)); izd = lambda q: on_nok(G, [U.Yg], q[:, 0] * o, G.belY + q[:, 1] * o)
    kenarlar(G, U, lambda P: P[:, 1] < G.boyun - .05 * o, .0030, .0022, KREM_G, "dikis")
    yaka(G, U, KREM, KREM_G * 1.1, d0=24, boy=.066, ac=lambda s: .016 + .026 * ss(95, 24, s), kose=.016, us=1.25, kal=.0070)
    # yana kapanan kenar + tahta düğmeler
    L = np.array([(-.034, .345), (-.052, .270), (-.060, .190), (-.066, .100), (-.052, .050)]); q = np.linspace(0, 1, 46); u = np.linspace(0, 1, 5); C = np.c_[np.interp(q, u, L[:, 0]), np.interp(q, u, L[:, 1])]; C = gf(C, 3, axis=0, mode="nearest"); P, N = izd(C); boru(G, "dikis", P + N * .0012 * o, .0030 * o, KREM_G * .75, U.WC); G.hedef["dikis"] = 2600
    for x, y in ((-.046, .285), (-.058, .200), (-.062, .118)):
        p, N = izd(np.array([[x, y]])); an = .42; X_ = nrm((X3 - N[0] * (X3 @ N[0]))[None])[0]; U_ = np.cross(N[0], X_); d = X_ * np.cos(an) + U_ * np.sin(an); kutu(G, "dugme", p[0], d, np.cross(N[0], d), N[0], 0, 0, .0085, .0225, .0060, .0050, TAHTA, U.WC, .0030); s = np.linspace(-1, 1, 9); e = np.cross(N[0], d); boru(G, "ip", p[0] + e * (s * .011 * o)[:, None] + N[0] * ((1 - s ** 2) * .0145 * o)[:, None], .0020 * o, DERI, U.WC)
    G.hedef["dugme"] = 700
    # mürekkep: kol darbeleri + sıçrama
    Yk = kol_kumas(G, U, "Left"); kv = Yk.v; x0, x1 = .20 * o, kv[:, 0].max() - .020 * o; xx = np.linspace(x0, x1, 24); on = kv[:, 2] > np.median(kv[:, 2]); dl = .020 * o
    ust_ = gf(np.array([np.percentile(kv[on & (np.abs(kv[:, 0] - x) < dl), 1], 96) for x in xx]), 2, mode="nearest"); alt_ = gf(np.array([np.percentile(kv[on & (np.abs(kv[:, 0] - x) < dl), 1], 4) for x in xx]), 2, mode="nearest")
    ax = (x1 - x0) / o; ay = float(np.mean(ust_ - alt_)) / o  # darbe yolu metre/o; dikey yer kolun ön yüzünün alt-üst sınırına oranlanır

    def kiz(q): x = x0 + np.clip(q[:, 0] / ax, 0, 1) * (x1 - x0); a, b = np.interp(x, xx, alt_), np.interp(x, xx, ust_); return on_nok(G, [Yk], x, a + np.clip(q[:, 1] / ay, .06, .94) * (b - a))
    w1 = lambda k: (lambda q: k * ss(0, .14, q) * (1 - q) ** .55 * (1 + .25 * np.sin(q * 9))); yol = lambda *n: [(a * ax, b * ay) for a, b in n]
    firca(G, "murekkep", yol((.97, .30), (.76, .36), (.56, .54), (.34, .60), (.06, .80)), w1(.0135), kiz, MUR, U.WC, tel=5, tohum=2)
    firca(G, "murekkep", yol((.90, .12), (.70, .18), (.56, .32), (.42, .44)), w1(.0105), kiz, MUR, U.WC, tel=4, tohum=5)
    firca(G, "murekkep", yol((.99, .56), (.84, .58), (.66, .74), (.44, .80)), w1(.0090), kiz, MUR, U.WC, tel=3, tohum=8)
    r = np.random.default_rng(6)
    for k in range(26): x = r.normal(.030, .045); y = .074 + abs(r.normal(0, .034)) + .35 * max(-x, 0); leke(G, "murekkep", (np.clip(x, -.055, .085), y), r.choice([.0028, .0040, .0056, .0085], p=[.4, .3, .2, .1]), izd, MUR, U.WC, k)
    G.hedef["murekkep"] = 9000
    # kuşak + düğüm + uçlar
    WW = sabit(G, Hips=.72, Spine=.28); y0 = G.belY - .022 * o; Ys = [G.pant[3], T.Y]; na, nr = 200, 32; aa = np.linspace(0, 2 * np.pi, na, endpoint=False)[:, None]; s = np.linspace(0, 1, nr)[None]; ph = lambda a, s: s * 3.4 + .42 * np.sin(a + .4) + .14 * np.sin(3 * a + 1); CC = ton3(BOR, BOR_A, BOR_G)(np.cos(2 * np.pi * ph(aa, s)) * .7)
    halka_bel(G, Ys, y0, .078, nr, lambda a, s: .003 + .0065 * np.abs(np.sin(np.pi * ph(a, s))) ** .55, CC, "kusak", WW, pay=.0090, egim=.004); G.hedef["kusak"] = 5000; Yb = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kusak"]; p, D = govde_nok(G, Yb, [14], y0 + .004 * o, .008); N = D[0]; X_ = np.cross(UP, N); th = np.linspace(-1, 1, 9)
    for an, gn in ((1.2, .0160), (.2, .0150)): d = X_ * np.cos(an) + UP * np.sin(an); boru(G, "dugum", p[0] + d * (th * .027 * o)[:, None] + N * ((1 - th ** 2) * .007 * o)[:, None], gn * (1 - .5 * th ** 2) * o, BOR, WW)
    G.hedef["dugum"] = 900; Wu = pant_w(G, y0, WW); [uc(G, [G.pant[3]] + Yb, g0, g1, y0 - .002 * o, L_, en, BOR, Wu, pay=.0150, dal=.007, faz=fz, egri=.55, nv=48) for g0, g1, L_, en, fz in ((10, 15, .46, .024, .4), (19, 31, .30, .027, 2.1))]; G.hedef["serit"] = 2400
    # sağda fırça kılıfı
    p, D = govde_nok(G, Yb + [G.pant[3]], [-44], y0 - .050 * o, .0150); N = nrm((D[0] + UP * .06)[None])[0]; X_ = nrm(np.cross(UP, N)[None])[0]; U_ = np.cross(N, X_); p = p[0]; kutu(G, "kilif2", p, X_, U_, N, 0, -.004, 0, .036, .066, .0050, DERI, WW, .003); kutu(G, "kilif2", p, X_, U_, N, 0, -.034, .0085, .034, .034, .0070, DERI * 1.18, WW, .004); kutu(G, "kilif2", p, X_, U_, N, 0, -.012, .0165, .038, .0065, .0035, DERI * .75, WW, .002)
    for k, (x, uz_, kr) in enumerate(((-.0235, .030, .0042), (-.0085, .046, .0048), (.0080, .040, .0052), (.0235, .028, .0044))):
        b = p + (X_ * x + N * .0105) * o; q = np.linspace(-.040, uz_, 8); boru(G, "firca", b + U_ * (q[:, None] * o), kr * .75 * o, DERI * 1.3 if k % 2 else TAHTA * .8, WW); q = np.linspace(uz_ - .004, uz_ + .008, 4); boru(G, "firca", b + U_ * (q[:, None] * o), kr * o, ALT, WW); q = np.linspace(0, 1, 10); boru(G, "firca", b + U_ * ((uz_ + .008 + q * .032) * o)[:, None], kr * (1.15 * np.sin(np.pi * np.minimum(q * .62 + .32, 1)) ** .8 * (1 - q ** 4) + .02) * o, KIL if k != 3 else MUR * 1.4, WW)
    [kutu(G, "tokak", p, X_, U_, N, x, -.012, .0205, .0030, .0030, .0016, ALT, WW, .001) for x in (-.032, .032)]; G.hedef.update(firca=2200, kilif2=900)
    # solda kayışlı tomar
    p, D = govde_nok(G, Yb + [G.pant[3]], [70], y0 - .042 * o, .030); N = D[0]; ax = nrm((np.cross(UP, N) * .55 + N * .80 - UP * .12)[None])[0]; m = p[0] + N * .012 * o; s = np.linspace(-1, 1, 14); boru(G, "tomar", m + ax * (s * .054 * o)[:, None], .0245 * o, KIL * .92, WW); boru(G, "tomar", m + ax * (s * .0555 * o)[:, None], .0150 * o, KREM_G, WW); boru(G, "tomar", m + ax * (s * .0570 * o)[:, None], .0060 * o, DERI, WW); e1 = nrm(np.cross(ax, UP)[None])[0]; e2 = np.cross(ax, e1); th = np.linspace(0, 2 * np.pi, 26, endpoint=False)
    for x in (-.022, .022):
        for dx in (-.004, 0, .004): boru(G, "kilif2", m + ax * (x + dx) * o + (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2) * .0258 * o, .0036 * o, DERI, WW, True)
    G.hedef.update(tomar=1000, kilif2=2400)
    # sağ pazı bandı + boş plaka
    Yr = [kol_yuz(G)]
    for t in (.46, .515, .57): kol_halka(G, "Right", t, .0120, Yr, .0062, .0038, MUR * 1.3, "bant2", WT)
    G.hedef["bant2"] = 700; kol_plaka(G, "Right", .435, .595, .45, .72, Yr, WT, LEV, pay=.0125)


if __name__ == "__main__": calistir("ss_sumie", ss_sumie)
