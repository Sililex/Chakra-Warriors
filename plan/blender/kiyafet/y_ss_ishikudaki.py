"""Ishikudaki — kullanıcının kendi görseli (38cbd7de). Önü açık kısa hardal ceket: iki yanı gümüş fermuar dişli, kabarık kısa kollarda üç siyah halka, geniş siyah devrik yaka;
siyah atlet, koyu kemer + kare toka, kırmızı kahve çanta; petrol mavisi iş pantolonu (diz yamalı, kemer köprülü); dirseğe kadar beyaz sargı, sağda sarkan ucu; fitilli siyah çorap, yüksek sandalet"""
from ai_kit import *
HAR, HAR_A, HAR_G = H("bd8a1e"), H("d09f35"), H("8a6112"); SIY, SIY_A = H("211e21"), H("353135"); GUM = H("b4b6bc"); PET = H("26464f"); PET_K = H("152a31"); SARG = H("d9d2c6"); CAN = H("9c3d24"); KEM = H("2a2526"); COR = H("2c282b"); KOYU = R(.080, .074, .078)


def ss_ishikudaki(G):
    temel(G, SIY, PET, COR, pa=.50, yaka=-.034); o, T, j = G.o, G.T, G.j; G.kol_sargi(SARG, 1.08, 1.97, 10); boyun_ten(G); eldiven(G, SARG, uz=.062, geri=.030, pay=.0032, koyu=.8)
    salvar(G, PET, pa=.50, prof=(.056, .062, .090, .104, .104, .100, .092, .081, .070), kir=KIR3, golge=.40); sandalet(G, KOYU, KOYU, konc=.120, bagl=((.004, .0150), (.040, .0130), (.078, .0130)), ek=.0125)
    U = ust(G, "ust", HAR, HAR_A, HAR_G, kol=(.80, .80), rl=((.066, .010, 1.2),) * 2, alt=.066, pay=.0190, kivrim=.0050, etek_ac=.006, ac=lambda y: (.050 + .016 * ss(.10, .32, y), -.050 - .016 * ss(.10, .32, y)), tur=60)
    WT = lambda p: Y.agirlik_kop(T, p, T.v, T.W)
    # fermuar: iki kenarda koyu bez + dişler + elcik
    for sg in (1, -1):
        y = np.linspace(U.alt + .004 * o, G.belY + .285 * o, 60); x = sg * (.056 + .016 * ss(.10, .32, (y - G.belY) / o)) * o; P, N = on_nok(G, [U.Yg], x, y, .0012); boru(G, "fermuar", P, .0034 * o, H("6d6e74"), U.WC)
        q = np.linspace(0, 59, 34).astype(int)
        for i in q: e = nrm((P[min(i + 1, 59)] - P[max(i - 1, 0)])[None])[0]; X_ = np.cross(e, N[i]); kutu(G, "dis", P[i], X_, e, N[i], -sg * .0030 * (1 if X_[0] > 0 else -1), 0, .0030, .0046, .0017, .0018, GUM, U.WC, .0008)
        kutu(G, "tokak", P[0], X3, UP, N[0], 0, .004, .0060, .0050, .0085, .0024, GUM, U.WC, .0016); kutu(G, "tokak", P[0], X3, UP, N[0], 0, -.013, .0064, .0030, .0085, .0016, GUM, U.WC, .0012)
        # göğüs dikişi + etek bandı
        yy = np.linspace(U.alt + .024 * o, U.alt + .115 * o, 16); P, N = on_nok(G, [U.Yg], sg * (.098 * o + 0 * yy), yy, .0004); boru(G, "dikis", P, .0016 * o, HAR_G * .8, U.WC)
        yy = np.linspace(0, 1, 14); P, N = on_nok(G, [U.Yg], sg * (.066 + .056 * yy) * o, U.alt + (.128 - .010 * yy) * o, .0004); boru(G, "dikis", P, .0016 * o, HAR_G * .8, U.WC)
    for a0, a1 in ((30, 330),): P, D = govde_nok(G, [U.Yg], np.linspace(a0, a1, 90), U.alt + .022 * o, .0006, 1); boru(G, "dikis", P, .0017 * o, HAR_G * .8, U.WC)
    G.hedef.update(fermuar=1000, dis=2600, dikis=1800)
    # kol halkaları
    for sd in ("Left", "Right"):
        Yk = [kol_kumas(G, U, sd)]
        for t in (.36, .53, .70): kol_halka(G, sd, t, .0048, Yk, .0068, .0060, SIY, "bant2", U.WC, bom=.0028, na=65, tavan=1.5)
    G.hedef["bant2"] = 3000
    # devrik geniş yaka
    yaka(G, U, SIY_A, SIY, d0=34, boy=.030, on_boy=-.046, alt=-.006, on_alt=-.030, ac=lambda s: .062 + .030 * np.exp(-((s - 62) / 34) ** 2), us=.85, kal=.0070, rmax=.082, itme=.0110)
    # kemer, köprüler, toka, çanta
    WW = sabit(G, Hips=.85, Spine=.15); y0 = G.kalca + .024 * o; Ys = [G.pant[3], T.Y]; halka_bel(G, Ys, y0, .032, 7, lambda a, s: .0014 * np.sin(np.pi * s), KEM, "kemer", WW, pay=.0070); G.hedef["kemer"] = 1800; Yb = [K.Yuzey(q["v"], q["f"]) for q in T.parca if q["ad"] == "kemer"]
    for g in (-46, 46, -100, 100, 180): p, D = govde_nok(G, Yb, [g], y0, .0010); kutu(G, "kopru", p[0], np.cross(UP, D[0]), UP, D[0], 0, -.002, 0, .0085, .0260, .0040, PET, WW, .002)
    p, D = govde_nok(G, Yb, [0], y0, .0020); kutu(G, "tokak", p[0], X3, UP, Z3, 0, 0, .001, .0240, .0205, .0042, GUM, WW, .003); [kutu(G, "tokak", p[0], X3, UP, Z3, x, yy, .0055, .0022, .0022, .0014, GUM * .55, WW, .001) for x in (-.018, .018) for yy in (-.0145, .0145)]
    p, X_, N = canta(G, Yb, 52, y0 - .036 * o, .038, .042, .017, CAN, WW, kapak=.40, pay=.003); [kutu(G, "tokak", p, X_, UP, N, x, .006, .0205, .0040, .0040, .0022, GUM, WW, .0016) for x in (-.020, .020)]
    # pantolon dikişleri: ön orta, diz yaması, yan
    WP = lambda p: Y.agirlik_kop(T, p, G.pant[0], G.pant[2]); Yp = [G.pant[3]]; yy = np.linspace(y0 - .016 * o, y0 - .098 * o, 16); P, N = on_nok(G, Yp, 0 * yy, yy, .0006); boru(G, "pdikis", P, .0018 * o, PET_K, WP)
    for sg, sd in ((1, "Left"), (-1, "Right")):
        kx = abs(j[sd + "LowerLeg"][0]) + .008 * o; q = np.array([(-.040, -.060), (-.046, .030), (-.030, .062), (.030, .062), (.048, .030), (.044, -.060)]) * o; q = np.r_[q, q[:1]]; L = np.concatenate([a + (b - a) * np.linspace(0, 1, 12, endpoint=False)[:, None] for a, b in zip(q[:-1], q[1:])]); P, N = on_nok(G, Yp, sg * (kx + L[:, 0]), G.diz + L[:, 1], .0008); P[:, 2] = gf(P[:, 2], 1.0, mode="wrap"); boru(G, "pdikis", P, .0020 * o, PET_K, WP, True)
        t = np.linspace(0, 1, 40); P, N = on_nok(G, Yp, sg * (.080 + (kx / o - .080) * t) * o, y0 - .030 * o + (G.diz + .070 * o - y0 + .030 * o) * t, .0008); boru(G, "pdikis", P, .0017 * o, PET_K, WP)
    G.hedef["pdikis"] = 3000
    # fitilli çorap + iki halka
    Yc = [K.Yuzey(q["v"], q["f"]) for q in T.parca if "sarg" in q["ad"] and q["ad"] not in ("ayaksargi", "ksargi")] + [T.Y]; ya, yb = G.ay + .10 * o, G.ay + .52 * (G.diz - G.ay)
    for sd in ("Left", "Right"):
        for a in np.linspace(0, 2 * np.pi, 16, endpoint=False): y = np.linspace(ya, yb, 12); P, D = bacak_nok(G, sd, a, y, .0030, Yc); boru(G, "corap", P, .0036 * o, COR * 1.05, WT)
        for y0_ in (G.ay + .215 * o,): a = np.linspace(0, 2 * np.pi, 40, endpoint=False); P, D = bacak_nok(G, sd, a, y0_ + .004 * o * np.sin(a), .0080, Yc); boru(G, "corap", P, .0052 * o, SIY, WT, True)
    G.hedef["corap"] = 5200
    # sağ bilekten sarkan sargı ucu
    C, D, ek, _ = kol_nok(G, "Right", np.array([1.90]), np.array([2.2]), [kol_yuz(G)], .0060); w0 = WT(C); WS = lambda p: np.repeat(w0, len(p), 0); q = np.linspace(0, 1, 40); k = np.linspace(-1, 1, 9); C_ = C[0] - UP * (q[:, None] * .27 * o) + np.stack([-(.020 * np.sin(q * 6) + .050 * q) * o, 0 * q, (.012 * np.sin(q * 8 + 1) - .030 * q) * o], 1); X_ = np.stack([.25 + .5 * np.sin(q * 5), 0 * q, 1 - .3 * np.sin(q * 5)], 1); X_ = nrm(X_); P = C_[:, None] + X_[:, None] * (k[None, :, None] * .019 * o); P[..., 1] -= ss(.8, 1, q)[:, None] * (np.abs(((k * 2.3 + .2) % 1) - .5) * .050 + .010 * k)[None] * o; vv, ff = Y.levha(P, .0026 * o); T.ekle("sargiuc", vv, ff, SARG, WS(vv)); G.hedef["sargiuc"] = 900


if __name__ == "__main__": calistir("ss_ishikudaki", ss_ishikudaki)
