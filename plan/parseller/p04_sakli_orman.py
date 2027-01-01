
# PARSEL 4 - SAKLI ORMAN (Konoha'nin dogusu). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# His: "dev agaclarin arasinda sakli bir koye yaklasiyorum". Arazi su asinmasindan (plan/asinma.py): yollar ve dereler taban, sirtlar onlarin arasinda kalir.
# Orman katmanli: dev agac > orta boy > genc agac / cali > egrelti, yosun, kutuk. Agac yeri nemden ve egimden; acikliklarin sebebi var (devrilen dev agac, dere cayiri). Suslu esya yok.
sys.path.insert(0, KOK + 'plan'); import asinma


class P04:
    ad = 'sakli_orman'; R = (1110., 90., 2430., 1400.); AD_ = 5.
    ANA_D = [(2330, 1080, 45), (2235, 985, 35), (2110, 880, 25), (1960, 790, 17), (1850, 735, 13.2), (1745, 742, 11), (1650, 735, 9.6), (1560, 705, 8.6), (1468, 688, 7.8), (1440, 668, 7.5), (1400, 625, 7.2), (1352, 560, 6.9), (1338, 470, 6.7), (1300, 385, 6.5), (1318, 290, 6.35), (1290, 200, 6.2), (1300, 110, 6.05), (1296, 48, 6.)]
    KOL = [(1905, 1340, 46), (1890, 1235, 34), (1838, 1120, 25), (1822, 1000, 18.5), (1770, 900, 14.5), (1762, 815, 12), (1745, 742, 11)]
    KOL2 = [(1560, 1290, 32), (1528, 1190, 23), (1552, 1080, 17), (1512, 970, 12.8), (1535, 860, 10.2), (1520, 770, 9), (1468, 688, 7.8)]
    ACIK = [(1678, 776, 40.), (1385, 470, 46.), (1985, 830, 26.), (1590, 1010, 24.), (1262, 700, 30.)]   # devrilen dev agac; dere cayiri; kaynak duzlugu; eski yangin yeri; yol kenari cayir

    PATIKA = [[(1322, 878), (1360, 890), (1420, 872), (1500, 818), (1580, 806), (1640, 800), (1668, 800)], [(1640, 800), (1650, 850), (1612, 930), (1592, 1004)], [(1690, 790), (1740, 800), (1800, 780), (1880, 790), (1960, 820), (1985, 832)]]   # yol -> devrilen agac -> eski yangin yeri / kaynak

    @staticmethod
    def kivir(D, g):   # dere duz akmaz: egim azaldikca genisleyen kivrim (uclar ve kavusma yerinde kalir)
        n = len(D); t = np.arange(n) * 8.; T = np.gradient(D[:, :2], axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; u = np.minimum(np.minimum(t, t[::-1]) / 60., 1); o = g * u * (np.sin(t / 21. + g) * .75 + np.sin(t / 11.5 + 2 * g) * .35); D = D.copy(); D[:, 0] -= T[:, 1] * o; D[:, 1] += T[:, 0] * o; return D

    def __init__(s):
        s.D = [s.kivir(P01.cizgi(q, 8.), g) for q, g in ((s.ANA_D, 9.), (s.KOL, 7.), (s.KOL2, 7.))]; s.PT = [P01.cizgi([(p[0], p[1], 0) for p in q], 4.) for q in s.PATIKA]; s.PA = cKDTree(np.vstack(s.PT)[:, :2]); Q = np.vstack(s.D); s.DT = cKDTree(Q[:, :2]); s.DL = Q[:, 2]; a, b, c, d = s.R; S = s.AD_; s.gx = np.arange(a - 60, c + 61, S); s.gz = np.arange(b - 60, d + 61, S); X, Z = np.meshgrid(s.gx, s.gz); h0, rd, _ = yer0(X, Z)
        ri = AG.query(np.stack([X, Z], -1).reshape(-1, 2))[1].reshape(X.shape); rh = YAH[ri]; dd, di = s.DT.query(np.stack([X, Z], -1).reshape(-1, 2)); dd = dd.reshape(X.shape); dl = s.DL[di].reshape(X.shape); yol = (rd < 13) & (dd > 14); su = dd < 5
        ic = (X > a + 5) & (X < c - 5) & (Z > b + 5) & (Z < d - 5); sab = ~ic | yol | su; hb = np.where(su, dl, np.where(yol, rh, h0))
        zarf = nd.gaussian_filter(h0, 14) * .5 + 8 + 38 * np.exp(-(((X - 1640) / 130) ** 2 + ((Z - 600) / 90) ** 2)) + 34 * np.exp(-(((X - 1500) / 110) ** 2 + ((Z - 330) / 120) ** 2)) + 30 * np.exp(-(((X - 1390) / 80) ** 2 + ((Z - 1000) / 150) ** 2)) + 26 * np.exp(-(((X - 2080) / 160) ** 2 + ((Z - 480) / 130) ** 2))
        ku = ss(0, 330, np.minimum(np.minimum(c - X, d - Z), Z - b)); zarf = zarf * ku + nd.gaussian_filter(h0, 5) * (1 - ku)   # disaridaki araziye yumusak gecis
        uz = np.minimum(np.where(yol.any(), rd, 1e3), dd); yuk = np.clip(zarf - hb * 0, 3, None) * (.7 + .6 * fbm(X, Z, 210, 501)) / 110.; tal = .34 + .6 * ss(.6, .74, fbm(X, Z, 230, 503)); K = .02; en = None
        lo, hi = .0005, .5
        for tur in range(11):   # kazima sertligi: sirtlarin boyu zarfa uyana kadar (ikiye bolme)
            K = (lo * hi) ** .5; h = np.where(sab, hb, np.minimum(h0, hb.min() + 4 + 14 * fbm(X, Z, 140, 505) + 5 * fbm(X, Z, 45, 506)) + .06 * uz).astype(float); h, A = asinma.oy(h, np.where(sab, 0, yuk), sab, S, K, .42, .07, tal, 90, 2.5); o = np.percentile(h[ic], 90) / np.percentile(zarf[ic], 90)
            if .94 < o < 1.07: break
            if o > 1: lo = K
            else: hi = K
        h = h * ku ** .5 + h0 * (1 - ku ** .5)
        s.A = A; e = np.hypot(*np.gradient(h, S)); print('asinma tur', tur, 'K %.4f' % K, 'oran %.2f' % o, 'yuk p5/50/95/max', np.percentile(h[ic], (5, 50, 95, 100)).round(), 'egim 50/90/99', np.percentile(e[ic], (50, 90, 99)).round(2))
        s.h = h; s.nem = nd.gaussian_filter(np.log10(A), 1.5); s.eg = nd.gaussian_filter(e, 1.); s.fr = nd.gaussian_filter(h, 12) - h   # cukurluk: + vadi, - sirt

    def oku(s, G, x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return nd.map_coordinates(G, [np.atleast_1d((z - s.gz[0]) / s.AD_), np.atleast_1d((x - s.gx[0]) / s.AD_)], order=1, mode='nearest').reshape(x.shape)

    def w(s, x, z): a, b, c, d = s.R; return ss(0, 70, x - a) * ss(0, 130, c - x) * ss(0, 130, d - z) * ss(0, 70, z - b)

    def yer(s, x, z, h, rd):
        w = s.w(x, z) * ss(6.5, 15, rd); y = nd.map_coordinates(s.h, [(z - s.gz[0]) / s.AD_, (x - s.gx[0]) / s.AD_], order=3, mode='nearest'); y = y + (1.5 * fbm(x, z, 24, 507) + .6 * fbm(x, z, 8, 509) - 1.05) * ss(8, 30, rd)
        for a, b, r in s.ACIK: q = np.hypot(x - a, z - b); m = (1 - ss(r * .55, r * 1.5, q)) * .7; y = y * (1 - m) + float(s.oku(nd.gaussian_filter(s.h, 4), a, b)) * m
        return h * (1 - w) + y * w

    def son(s, x, z, h): return h

    def sik(s, x, z, rd, su):   # orman sikligi 0..1: yamac ve vadi sik, sirt ve dik yer seyrek
        n = fbm(x, z, 150, 511); f = .62 + .5 * (n - .5) + .05 * np.clip(s.oku(s.fr, x, z), -5, 6) - .9 * ss(.62, 1., s.oku(s.eg, x, z)); f = f * ss(6, 20, rd + 9 * (fbm(x, z, 26, 513) - .5)) * ss(2, 9, su + 5 * (fbm(x, z, 22, 515) - .5)) * ss(1.6, 4.5, s.PA.query(np.stack([x, z], -1).reshape(-1, 2))[0].reshape(np.shape(x)))
        for a, b, r in s.ACIK: f = f * ss(r * .8, r * 1.35, np.hypot(x - a, z - b) + 12 * (fbm(x, z, 24, 517) - .5))
        a, b, c, d = s.R; ke = np.minimum(np.minimum(x - a, c - x), np.minimum(z - b, d - z)); f = f * ss(-25, 30, ke - 95 * np.maximum(fbm(x, z, 120, 521) - .42, 0) * 2.2 - 14 * fbm(x, z, 30, 523))   # orman siniri girintili cikintili, cetvel gibi degil
        g = fbm(x, z, 46, 525); f = f * (1 - .85 * ss(.6, .7, g))   # catida bosluklar: yere isik iner
        return np.clip(f * 1.25, 0, 1)

    def maske(s, x, z, orm, top, rd, su): w = (x > s.R[0]) & (x < s.R[2]) & (z > s.R[1]) & (z < s.R[3]); return np.where(w, .49 * ss(.12, .45, s.sik(x, z, rd, su)) + .5 * ss(.3, .5, s.sik(x, z, rd, su)), orm), np.where(w, np.maximum(np.maximum(top * (rd < 12), .11), .8 * (1 - ss(.7, 2.3, s.PA.query(np.stack([x, z], -1).reshape(-1, 2))[0].reshape(x.shape) + 1.3 * (fbm(x, z, 9, 527) - .5)))), top)

    def kur(s):
        R = random.Random(404); rr = lambda a, b: R.uniform(a, b); T = math.tau; a, b, c, d = s.R; Q = np.vstack(s.D)
        for D, g0, g1 in zip(s.D, (1.6, 1.2, 1.1), (6.2, 2.4, 2.2)): n = len(D); t = np.linspace(0, 1, n); DERE.append(np.c_[D, (g0 + (g1 - g0) * t ** .8) * (1 + .22 * np.sin(np.arange(n) * .9) + .16 * np.sin(np.arange(n) * .37))])
        SIS.append([1640., 742., 9.8, 130., 45., 0]); SIS.append([1370., 480., 6.8, 60., 90., 0])   # dere boyunda safak sisi
        # kopru: yol ana dereyi kesiyor
        k = int(np.hypot(*(YA[:, None] - Q[None, :, :2]).transpose(2, 0, 1)).min(1).argmin()) if len(YA) < 1 else min(((float(s.DT.query(YA[i])[0]), i) for i in AG.query_ball_point((1450., 675.), 90)), default=(9, 0))[1]; t = YAT[k]; koy('konoha_bridge_stone_arch', float(YA[k][0]), float(YA[k][1]), math.atan2(t[0], t[1]) + math.pi / 2, 1., (0, float(YAH[k]) - .1))
        N = 160000; X = np.array([rr(a, c) for _ in range(N)]); Z = np.array([rr(b, d) for _ in range(N)]); W_ = s.w(X, Z); rd = AG.query(np.c_[X, Z])[0]; su = s.DT.query(np.c_[X, Z])[0] - 4.5; kd = koyden(X, Z); F = s.sik(X, Z, rd, su) * (kd > 4); E = s.oku(s.eg, X, Z); NE = s.oku(s.fr, X, Z); TN = fbm(X, Z, 110, 519); dol = {}; say = {}
        def bos(x, z, r, kat):   # ayni kattaki govdeler arasi en az uzaklik
            i, j = int(x // 20), int(z // 20)
            for p in range(i - 2, i + 3):
                for q in range(j - 2, j + 3):
                    for u, v, g, kt in dol.get((p, q), ()):
                        if (u - x) ** 2 + (v - z) ** 2 < ((r + g) * (.5 if kt != kat else 1.)) ** 2 * .25 * (1 if kt != kat else 1): return False
            return True
        def dik(ad, i, r, kat, s0, s1, dz): x, z = float(X[i]), float(Z[i]); koy(ad, x, z, rr(0, T), rr(s0, s1), dz); dol.setdefault((int(x // 20), int(z // 20)), []).append((x, z, r, kat)); say[kat] = say.get(kat, 0) + 1
        # 1) dev agaclar: sik yerin icinde, yola yaklasinca secilmis kapi ciftleri gibi iri
        for i in range(0, 30000):
            if F[i] > .62 and E[i] < .6 and bos(X[i], Z[i], 30., 'dev') and rd[i] > 11: dik(R.choice(('tree_konoha_giant_a', 'tree_konoha_giant_b', 'tree_konoha_giant_c')), i, 30., 'dev', .62, 1.02, -1.)
        # 2) orta boy: catiyi kapatir; tur 100 m'lik obekler halinde degisir, sirtta igne yaprakli
        for i in range(30000, 110000):
            if R.random() > F[i] ** 1.2 or E[i] > .85: continue
            r = 9.6 if F[i] > .6 else 11.5
            if bos(X[i], Z[i], r, 'orta'):
                L = ('flora_ladin_A', 'flora_ladin_B') if NE[i] < -2.2 and TN[i] > .42 else ('flora_mese_A', 'flora_mese_B', 'tree_konoha_young_b') if TN[i] > .5 else ('flora_broadleaf_a', 'tree_konoha_young_a', 'flora_broadleaf_b'); dik(R.choice(L), i, r, 'orta', .75, 1.3, -.4)
        # 3) genc agac + cali: orman kenarinda kusak, icerde seyrek
        for i in range(110000, 160000):
            ke = .12 < F[i] < .6
            if F[i] < .1 or R.random() > (.75 if ke else .3) or E[i] > .95 or rd[i] < 8: continue
            r = 4.2 if ke else 6.5
            if bos(X[i], Z[i], r, 'alt'): dik(R.choice(('flora_shrub_a', 'flora_shrub_b', 'flora_shrub_a', 'flora_broadleaf_c', 'flora_mese_C') if ke else ('flora_shrub_a', 'flora_shrub_b', 'flora_broadleaf_c')), i, r, 'alt', *((.5, .85) if R.random() < .3 else (.9, 1.7)), -.12)
        # 3b) agac dibi: dev govdenin cevresinde egrelti + yosun halkasi, kuzey yuzu daha yosunlu
        DEV = [(x, z) for h in dol.values() for x, z, r, k in h if k == 'dev']; nd_ = 0
        for x, z in DEV:
            if min(float(AG.query((x, z))[0]), float(s.DT.query((x, z))[0]), float(s.PA.query((x, z))[0])) > 95: continue
            for _ in range(13): q = rr(0, T); g = rr(2.6, 5.4); koy(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_falls_fern_large', 'gc_moss_mound_a', 'gc_moss_mound_b', 'gc_leaf_litter_a', 'gc_mushrooms_a')), x + math.sin(q) * g, z + math.cos(q) * g, q, rr(1.2, 2.4), -.05); nd_ += 1
        # 3c) caglayan: derenin hizla indigi yerlerde
        for D in s.D:
            son_ = -99
            for q in range(3, len(D) - 4):
                e_ = (D[q - 1][2] - D[q + 2][2]) / 24. if D[0][2] > D[-1][2] else 0
                if e_ > .05 and (q - son_) > 7: koy('water_cascade', float(D[q][0]), float(D[q][1]), math.atan2(D[q - 1][0] - D[q + 1][0], D[q - 1][1] - D[q + 1][1]), .95, (0, float(D[q][2]) + .12)); son_ = q
        # 4) orman tabani: gorulen serit (yol + dere boyu 55 m) icinde egrelti, yosun, dokulmus yaprak, kutuk
        n = 0; PD = s.PA.query(np.c_[X, Z])[0]
        for i in range(N):
            u = min(rd[i], max(su[i], 0), PD[i])
            if u > 55 or rd[i] < 5.5 or su[i] < .5 or F[i] < .25 or n > 13000 or PD[i] < 1.4: continue
            koy(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_falls_fern_large', 'gc_moss_mound_a', 'gc_moss_mound_b', 'gc_leaf_litter_a', 'gc_leaf_litter_b', 'gc_mushrooms_a')), float(X[i]), float(Z[i]), rr(0, T), rr(1., 2.1), -.04); n += 1
            if R.random() < .012 and rd[i] > 9: koy('flora_kutuk_A', float(X[i]), float(Z[i]), rr(0, T), rr(.8, 1.4), -.15)
        # 5) kaya: yalniz sudan cikan (dere yatagi) ve dik yamactan cikan
        m = 0
        for D in s.D:
            for q in range(2, len(D) - 2):
                tx, tz = D[q + 1][0] - D[q - 1][0], D[q + 1][1] - D[q - 1][1]; l = math.hypot(tx, tz) + 1e-6
                for _ in range(2 if D[q][2] < 9 else 4):
                    if R.random() < .55: o = R.choice((-1, 1)) * rr(1.5, 6.5); x, z = D[q][0] - tz / l * o, D[q][1] + tx / l * o; koy(R.choice(('flora_granit_A', 'flora_granit_B', 'flora_granit_C')), x, z, rr(0, T), rr(.3, 1.05), -.45); m += 1
        for i in range(0, 60000):
            if E[i] > .85 and W_[i] > .4 and rd[i] > 20 and su[i] > 6 and bos(X[i], Z[i], 26., 'kaya'): dik(R.choice(('granite_mass_a', 'talus_forest', 'talus_granite', 'granite_mass_a')), i, 26., 'kaya', .35, .75, -2.4)
        # 6) tek odak: firtinada devrilen dev agac; tepesi acildigi icin isik iner, govdesinin cevresinde fidanlar
        x, z = s.ACIK[0][:2]; koy('log_fallen_giant', x, z, .7, 1.7, -1.); koy('root_deathforest_arch_a', x - 27, z - 21, .7, .7, -2.)
        for _ in range(70): q = rr(0, T); g = 34 * R.random() ** .6; koy(R.choice(('gc_fern_a', 'gc_falls_fern_large', 'gc_moss_mound_a', 'flora_shrub_a', 'gc_mushrooms_a', 'gc_fern_b')), x + math.sin(q) * g, z + math.cos(q) * g, q, rr(.9, 1.9), -.05)
        print('sakli orman', say, 'taban', n, 'dere kayasi', m)


ELR.append(P04())
