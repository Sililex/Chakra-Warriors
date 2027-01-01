# PARSEL 14 - OLUM ORMANI'NIN ETEGI (Konoha'nin batisi). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# His: "koyden uzaklastikca agaclar buyuyor, isik azaliyor; citin onune gelince icerisi gorunmuyor". Kuzeyi tam tersi: Nara klaninin acik, aydinlik geyik korusu.
# Yer Konoha'nin kendi yer sekli (konoha_bl.gd h); dere yatagi da orada oyulur (data/world/olum_deresi.json, plan/olum_deresi.py). Burasi suyu, ormani, patikayi diker.
class P14:
    ad = 'olum_etegi'; R = (-2235., -330., -1050., 1700.); DFC = (-1500., 580.)
    # kapi onu duzlukleri (sinavda adaylar burada toplanir), golet, geyik cayirlari, gozetmen kampi, patika agzi
    ACIK = [(-1264, 584, 30.), (-1403, 806, 21.), (-1591, 806, 17.), (-1724, 580, 17.), (-1591, 354, 17.), (-1385, 985, 64.), (-1560, 40, 50.), (-1850, -128, 44.), (-1398, 170, 34.), (-1842, 648, 22.), (-1985, 1008, 34.), (-1236, 846, 22.)]
    ANA_P = [[(-2042, 1018), (-1965, 1002), (-1880, 1012), (-1800, 985), (-1720, 958), (-1640, 936), (-1560, 926), (-1498, 914), (-1474, 862), (-1442, 822), (-1405, 808), (-1350, 813), (-1300, 806), (-1274, 760), (-1262, 690), (-1257, 620), (-1264, 584)],
             [(-1300, 806), (-1230, 824), (-1170, 818), (-1120, 828), (-1050, 902), (-960, 966), (-880, 999), (-800, 1023), (-748, 1042)]]   # batidan gelen yol -> 33 ve 44 numarali kapilar; sur dibinden koy kapisina
    INCE_P = [[(-1405, 808), (-1500, 798), (-1591, 806), (-1684, 796), (-1714, 740), (-1717, 660), (-1723, 580), (-1716, 480), (-1711, 392), (-1660, 364), (-1591, 356), (-1480, 363), (-1380, 361), (-1290, 372), (-1281, 450), (-1270, 530), (-1264, 584)],   # citin devriye yolu
              [(-1591, 356), (-1576, 250), (-1592, 150), (-1560, 40), (-1604, -50), (-1700, -104), (-1770, -118), (-1850, -128)], [(-1723, 580), (-1768, 604), (-1842, 648)], [(-1560, 40), (-1490, 96), (-1398, 170)]]

    def __init__(s):
        j = json.load(open(W + 'olum_deresi.json')); d = np.array(j['dere'], float); s.D = np.c_[d[:, 0] - 500., d[:, 1] + 280., d[:, 2] + 2., d[:, 3]]; g = j['gol']; s.G = (g[0] - 500., g[1] + 280., g[2] + 2., g[3], g[4])
        s.DT = cKDTree(s.D[:, :2]); f = lambda L: [P01.cizgi([(p[0], p[1], 0) for p in q], 4.)[:, :2] for q in L]; s.PT, s.PI = f(s.ANA_P), f(s.INCE_P); s.PA, s.PB = cKDTree(np.vstack(s.PT)), cKDTree(np.vstack(s.PI))
        a, b, c, d_ = s.R; s.gx, s.gz = np.arange(a - 40, c + 41, 5.), np.arange(b - 40, d_ + 41, 5.); X, Z = np.meshgrid(s.gx, s.gz); h = kon_yer(X, Z); s.h = h; s.eg = nd.gaussian_filter(np.hypot(*np.gradient(h, 5.)), 1.); s.fr = nd.gaussian_filter(h, 10) - h

    def oku(s, G, x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return nd.map_coordinates(G, [np.atleast_1d((z - s.gz[0]) / 5.), np.atleast_1d((x - s.gx[0]) / 5.)], order=1, mode='nearest').reshape(x.shape)

    def sur(s, x, z): return np.hypot(np.asarray(x, float) + 500., np.asarray(z, float) - 220.) - 800.

    def df(s, x, z): return np.maximum(abs(np.asarray(x, float) - s.DFC[0]), abs(np.asarray(z, float) - s.DFC[1])) - 190.   # cite uzaklik

    def w(s, x, z):   # kenari dalgali: komsu ormana cetvelle kesilmeden karisir
        x, z = np.asarray(x, float), np.asarray(z, float); a, b, c, d = s.R; n = 170 * (fbm(x, z, 190, 541) - .3); return ss(0, 30, np.minimum(np.minimum(x - a, d - z) - np.maximum(n, 0), z - b)) * ss(0, 6, c - x) * ss(2, 10, s.sur(x, z)) * ss(0, 4, np.maximum(-1062. - x, 1030. - z))

    def yer(s, x, z, h, rd): return h
    def son(s, x, z, h): return h

    def pat(s, x, z): q = np.stack([np.asarray(x, float), np.asarray(z, float)], -1).reshape(-1, 2); a, b = s.PA.query(q)[0], s.PB.query(q)[0]; return a.reshape(np.shape(x)), b.reshape(np.shape(x))

    def koru(s, x, z): return ss(330, 190, np.asarray(z, float) + 90 * (fbm(x, z, 210, 543) - .5))   # 1 = Nara korusu (kuzey), 0 = olum ormaninin etegi

    def sik(s, x, z, su):   # orman sikligi 0..1
        x, z = np.asarray(x, float), np.asarray(z, float); K = s.koru(x, z); q = s.df(x, z); n = fbm(x, z, 150, 545); f = (.66 - .2 * K) + .55 * (n - .5) + .22 * ss(220, 20, q) * (1 - .6 * K) + .04 * np.clip(s.oku(s.fr, x, z), -4, 5) - .9 * ss(.6, 1., s.oku(s.eg, x, z)); a, b = s.pat(x, z)
        f = f * ss(2.4, 7, a + 3 * (fbm(x, z, 22, 547) - .5)) * ss(1.6, 4.5, b) * ss(1.5, 7, su + 4 * (fbm(x, z, 22, 549) - .5)) * ss(5, 11, q) * ss(12, 24, s.sur(x, z) + 10 * (fbm(x, z, 60, 551) - .5)) * ss(0, 26, kon_dis(x, z) + 18 + 1e3 * (q < 12))
        for a, b, r in s.ACIK: f = f * ss(r * .8, r * 1.35, np.hypot(x - a, z - b) + 12 * (fbm(x, z, 24, 553) - .5))
        g = fbm(x, z, 46, 555); return np.clip(f * (1 - (.35 + .5 * K) * ss(.6, .7, g)) * 1.25, 0, 1)

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z) > .3; f = s.sik(x, z, su); ic = s.df(x, z) < 6; a, b = s.pat(x, z); n = 1.4 * (fbm(x, z, 9, 557) - .5); t = np.maximum(.8 * (1 - ss(1.2, 3.4, a + n)), .72 * (1 - ss(.6, 2.4, b + n)))
        for cx, cz, r in s.ACIK[:5]: t = np.maximum(t, .74 * (1 - ss(r * .3, r * .62, np.hypot(x - cx, z - cz) + 9 * (fbm(x, z, 15, 559) - .5))))   # kapi onleri cignenmis toprak
        o = np.where(ic, 1., .49 * ss(.12, .45, f) + .5 * ss(.3, .5, f)); return np.where(w, o, orm), np.where(w, np.maximum(np.where(s.df(x, z) < -2, 0, t), .11), top)

    def kur(s):
        R = random.Random(1414); rr = lambda a, b: R.uniform(a, b); T = math.tau; a, b, c, d = s.R; DERE.append(s.D); GOL.append(s.G); SIS.append([s.G[0], s.G[1], s.G[2] + .4, 95., 70., 0]); yb = lambda x, z: math.atan2(x, z)
        # kopruler: patika dereyi nerede keserse orada, enine
        for L, ad, en in ((s.PT, 'konoha_bridge_wood', 14.16), (s.PI, 'bridge_wood_beam', 12.)):
            for P in L:
                g = s.DT.query(P)[0]; i = 1
                while i < len(P) - 1:
                    if g[i] < 4.5 and g[i] <= g[i - 1] and g[i] <= g[i + 1]: t = P[i + 1] - P[i - 1]; t = t / np.hypot(*t); k = int(s.DT.query(P[i])[1]); hw = float(s.D[k][3]); kot = max(float(s.D[k][2]) + .95, min(float(kon_yer(np.array(P[i][0] + t[0] * o), np.array(P[i][1] + t[1] * o))) for o in (-(hw + 4.2), hw + 4.2)) + .05); koy(ad, float(P[i][0]), float(P[i][1]), math.atan2(-t[1], t[0]), max(.8, (2 * hw + 7.5) / en), (0, kot)); s.kop = getattr(s, 'kop', []) + [(float(P[i][0]), float(P[i][1]))]; print('kopru', ad, P[i].round(), 'su', round(float(s.D[k][2]), 1), 'tabla', round(kot, 1)); i += 6
                    i += 1
        N = 210000; X = np.array([rr(a, c) for _ in range(N)]); Z = np.array([rr(b, d) for _ in range(N)]); W_ = s.w(X, Z); su = np.minimum(s.DT.query(np.c_[X, Z])[0] - 3.2, (np.hypot((X - s.G[0]) / s.G[3], (Z - s.G[1]) / s.G[4]) - .97) * 40); F = s.sik(X, Z, su) * (W_ > .3); E = s.oku(s.eg, X, Z); NE = s.oku(s.fr, X, Z); TN = fbm(X, Z, 110, 561); Q = s.df(X, Z); KR = s.koru(X, Z); PD = np.minimum(*s.pat(X, Z)); dol = {}; say = {}; DEV = []
        KP = getattr(s, 'kop', [])
        def bos(x, z, r, kat):
            i, j = int(x // 20), int(z // 20)
            for p in range(i - 2, i + 3):
                for q in range(j - 2, j + 3):
                    for u, v, g, kt in dol.get((p, q), ()):
                        if (u - x) ** 2 + (v - z) ** 2 < ((r + g) * (.5 if kt != kat else 1.)) ** 2 * .25: return False
            return not any((u - x) ** 2 + (v - z) ** 2 < 100 for u, v in KP)
        def dik(ad, i, r, kat, s0, s1, dz): x, z = float(X[i]), float(Z[i]); koy(ad, x, z, rr(0, T), rr(s0, s1), dz); dol.setdefault((int(x // 20), int(z // 20)), []).append((x, z, r, kat)); say[kat] = say.get(kat, 0) + 1
        # 1) dev agaclar: cite yaklastikca sikilasir ve buyur; en yakindakiler ormanin icindekilerle ayni tur
        for i in range(0, 45000):
            y = max(0., 1 - Q[i] / 330.) * (1 - .8 * KR[i])
            if F[i] < .5 or E[i] > .6 or Q[i] < 13 or R.random() > .12 + y: continue
            r = 24. + 26 * (1 - y)
            if bos(X[i], Z[i], r, 'dev'): yk = Q[i] < 95 + 60 * (TN[i] - .5) and KR[i] < .7; dik(R.choice(('tree_deathforest_giant_a', 'tree_deathforest_giant_b', 'flora_giant_forest_a')) if yk else R.choice(('tree_konoha_giant_a', 'tree_konoha_giant_b', 'tree_konoha_giant_c')), i, r, 'dev', *((.72, .98) if yk else (.55 + .3 * y, .72 + .32 * y)), -1.1); DEV.append((float(X[i]), float(Z[i])))
        # 2) orta boy: catiyi kapatir; koruda genis tacli mese + akcaagac, eteginde koyu ladin + yaprakli
        for i in range(45000, 130000):
            if R.random() > F[i] ** 1.2 or E[i] > .85: continue
            r = (9.8 if F[i] > .6 else 12.) + 4.5 * KR[i]
            if bos(X[i], Z[i], r, 'orta'):
                L = (('flora_mese_A', 'flora_mese_B', 'flora_mese_A', 'flora_broadleaf_a') if TN[i] < .56 else ('flora_maple_a', 'flora_broadleaf_b', 'tree_konoha_young_a')) if KR[i] > .5 else ('flora_ladin_A', 'flora_ladin_B', 'tree_konoha_young_b') if TN[i] > .55 or NE[i] < -2 else ('flora_broadleaf_a', 'tree_konoha_young_a', 'tree_konoha_young_b', 'flora_mese_B'); dik(R.choice(L), i, r, 'orta', .8, 1.35, -.4)
        # 3) genc agac + cali: orman kenarinda kusak
        for i in range(130000, 185000):
            ke = .1 < F[i] < .58
            if F[i] < .08 or R.random() > (.7 if ke else .3) * (1 - .35 * KR[i]) or E[i] > .95 or PD[i] < 3: continue
            r = 4.4 if ke else 6.8
            if bos(X[i], Z[i], r, 'alt'): dik(R.choice(('flora_shrub_a', 'flora_shrub_b', 'flora_shrub_a', 'flora_broadleaf_c', 'flora_mese_C') if ke else ('flora_shrub_a', 'flora_shrub_b', 'flora_broadleaf_c')), i, r, 'alt', *((.5, .85) if R.random() < .3 else (.9, 1.7)), -.12)
        # 4) dev agac dibi: egrelti + yosun halkasi; cite yakin olanlarda kok kemeri ve mantar
        for x, z in DEV:
            q = float(s.df(x, z)); p_ = min(float(v) for v in s.pat(np.array(x), np.array(z)))
            if q < 130 and p_ > 16 and R.random() < .3 and float(s.DT.query((x, z))[0]) > 20: y_ = rr(0, T); koy(R.choice(('root_deathforest_arch_a', 'root_deathforest_arch_b')), x + math.sin(y_) * 9, z + math.cos(y_) * 9, y_, rr(.45, .75), -.9)
            if q < 160 and R.random() < .2: y_ = rr(0, T); koy('mushroom_giant_a', x + math.sin(y_) * 6.5, z + math.cos(y_) * 6.5, y_, rr(.28, .6), -.12)
            for _ in range(13 if p_ < 95 else 6): y_ = rr(0, T); g = rr(3.4, 6.6); koy(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_falls_fern_large', 'gc_moss_mound_a', 'gc_moss_mound_b', 'gc_leaf_litter_a', 'gc_mushrooms_a')), x + math.sin(y_) * g, z + math.cos(y_) * g, y_, rr(1.3, 2.5), -.05)
        # 5) orman tabani: patika, dere ve cit boyunda egrelti, yosun, yaprak, kutuk; koruda yonca ve kir cicegi
        n = 0
        for i in range(N):
            u = min(PD[i], max(su[i], 0), max(Q[i] - 12, 0) * 1.2)
            if W_[i] < .3 or u > 60 or su[i] < .5 or PD[i] < 1.8 or Q[i] < 3 or n > 17000 or s.sur(X[i], Z[i]) < 9: continue
            if F[i] < .22:
                if KR[i] > .5 and R.random() < .5: koy(R.choice(('gc_clover_patch', 'gc_flowers_wild_a', 'gc_flowers_wild_b', 'gc_grass_seedhead', 'gc_grass_tall_a')), float(X[i]), float(Z[i]), rr(0, T), rr(1.1, 1.9), -.04); n += 1
                continue
            koy(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_falls_fern_large', 'gc_moss_mound_a', 'gc_moss_mound_b', 'gc_leaf_litter_a', 'gc_leaf_litter_b', 'gc_mushrooms_a')), float(X[i]), float(Z[i]), rr(0, T), rr(1., 2.1), -.04); n += 1
            if R.random() < .011 and PD[i] > 5: koy('flora_kutuk_A', float(X[i]), float(Z[i]), rr(0, T), rr(.8, 1.4), -.15)
        # 6) dere: yataktan cikan kaya, hizli indigi yerde caglayan, kiyida sazlik; golette nilufer
        D = s.D; son_ = -99; m = 0
        for q in range(2, len(D) - 2):
            tx, tz = D[q + 1][0] - D[q - 1][0], D[q + 1][1] - D[q - 1][1]; l = math.hypot(tx, tz) + 1e-6
            if any(math.hypot(D[q][0] - u, D[q][1] - v) < 11 for u, v in KP): continue
            for _ in range(3):
                if R.random() < .5: o = R.choice((-1, 1)) * rr(1.2, 5.5); koy(R.choice(('flora_granit_A', 'flora_granit_B', 'flora_granit_C')), D[q][0] - tz / l * o, D[q][1] + tx / l * o, rr(0, T), rr(.3, .95), -.42); m += 1
            if q < len(D) - 4 and (D[q - 1][2] - D[q + 2][2]) / 24. > .035 and q - son_ > 7: koy('water_cascade', float(D[q][0]), float(D[q][1]), math.atan2(D[q - 1][0] - D[q + 1][0], D[q - 1][1] - D[q + 1][1]), .62, (0, float(D[q][2]) + .1)); son_ = q
        gx, gz, gy, rx, rz = s.G
        for _ in range(150): q = rr(0, T); k = rr(.93, 1.07); x, z = gx + math.cos(q) * rx * k, gz + math.sin(q) * rz * k; fbm(np.array(x), np.array(z), 30, 563) > .47 and koy(R.choice(('gc_reeds_a', 'gc_reeds_b')), x, z, rr(0, T), rr(.9, 1.5), -.15)
        for _ in range(60): q = rr(0, T); k = rr(.45, .8); x, z = gx + math.cos(q) * rx * k, gz + math.sin(q) * rz * k; fbm(np.array(x), np.array(z), 24, 565) > .52 and koy('gc_lily_pads', x, z, rr(0, T), rr(1., 1.8), (0, gy + .02))
        koy('log_fallen_giant', gx - rx * .86, gz + rz * .5, 2.3, 1.05, -.9)   # suyun kiyisina devrilmis dev agac: geyik de aday da burada su icer
        # 7) insanin biraktigi: yalniz isi olan yerde. 44 numarali kapi sinavin toplanma yeri (nobetci kulubesi, ilan tahtasi, tomar sandiklari), gozetmen kampi, sur dibinde kule, yol agizlarinda tabela
        def bak(ad, x, z, hx, hz, sc=1., dz=-.04): koy(ad, x, z, yb(hx - x, hz - z), sc, dz)
        bak('konoha_gate_guard_booth', -1288, 562, -1264, 578); bak('konoha_life_notice_board', -1291, 602, -1266, 592, 1.15); bak('konoha_life_crates_sacks', -1284, 566.5, -1264, 580); bak('konoha_life_bench', -1252, 604, -1290, 586); bak('konoha_life_bench', -1249, 563, -1290, 580)
        bak('rural_camp', -1844, 650, -1770, 606, .9, -.1); bak('rural_tower', -1236, 850, -1300, 806); bak('konoha_life_signpost', -1306, 816, -1320, 840); bak('konoha_life_signpost', -1976, 1010, -2040, 1022); bak('konoha_life_signpost', -1597, 344, -1560, 300)
        for x, z in ((-1270, 768), (-1258, 640)): koy('konoha_life_stone_lantern', x + 4.4, z, 0., 1.25, -.04)
        print('olum etegi', say, 'taban', n, 'dere kayasi', m)


ELR.append(P14())
