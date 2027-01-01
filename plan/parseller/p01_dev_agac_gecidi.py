# PARSEL 1 - DEV AGAC GECIDI (Konoha vadisinin devami). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# Ana fikir: vadi -> kavsak + cayevi -> dev koklerin altindan gecen yol -> kok kopru -> gozcu tepesi; doguda buyuk selale -> dere -> adacikli gol (can sinavi alani)
class P01:
    ad = 'dev_agac_gecidi'; R = (-1180., 2140., 240., 3330.); SEL = (-300., 3128.); GOLU = (-245., 2365., 6.3, 150., 86.); TEPE = (-1003., 3040.)
    DERE1 = [(-300, 3064, 30.6), (-298, 3034, 29.4), (-300, 2996, 25.6), (-320, 2950, 20.6), (-316, 2890, 14.6), (-284, 2830, 11.2), (-262, 2760, 9.2), (-282, 2690, 8.), (-256, 2620, 7.2), (-234, 2548, 6.7), (-212, 2470, 6.35), (-222, 2420, 6.3)]
    DERE2 = [(-1120, 2862, 25.), (-1010, 2838, 18.), (-890, 2834, 13.), (-800, 2862, 10.8), (-742, 2852, 10.2), (-660, 2818, 9.9), (-560, 2790, 9.6), (-450, 2806, 9.45), (-350, 2776, 9.3), (-262, 2760, 9.2)]
    PATIKA = [[(-500, 2332), (-462, 2352), (-424, 2372), (-402, 2372)], [(-424, 2372), (-410, 2430), (-360, 2480), (-280, 2496), (-190, 2494), (-128, 2500)], [(-128, 2500), (-110, 2530), (-120, 2536)],
              [(-214, 2556), (-232, 2620), (-252, 2690), (-236, 2760), (-252, 2830), (-284, 2890), (-290, 2950), (-262, 3010), (-258, 3052)], [(-876, 3092), (-892, 3064), (-900, 3042)]]
    ACIK = [(-128, 2498, 30), (-590, 2506, 30), (-452, 2600, 17), (-258, 3056, 18), (-402, 2372, 15), (-1003, 3040, 25), (-95, 2450, 12)]   # acikliklar (x, z, r)
    TOPRAK = [(-128, 2498, 15, .8), (-578, 2500, 15, .85), (-452, 2602, 13, .85), (-262, 3052, 8, .6), (-402, 2372, 6, .7)]

    @staticmethod
    def cizgi(P, ad=4.): P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; t = np.arange(0, d[-1] + ad, ad).clip(0, d[-1]); return nd.gaussian_filter1d(np.c_[[np.interp(t, d, P[:, i]) for i in range(P.shape[1])]].T, 4, axis=0, mode='nearest')

    def __init__(s): s.D1, s.D2 = s.cizgi(s.DERE1, 8.), s.cizgi(s.DERE2, 8.); s.PT = [s.cizgi(p) for p in s.PATIKA]; s.PA = cKDTree(np.vstack(s.PT)); s.DT = cKDTree(s.D1[:, :2])

    def w(s, x, z):   # parselin agirligi: kenarda 0 (komsuyla ayni yer), icerde 1
        a, b, c, d = s.R; return ss(0, 130, x - a) * ss(0, 130, c - x) * ss(0, 130, d - z) * ss(0, np.where((x > -1070) & (x < 70), 24, 130), z - b)

    def dd(s, x, z): return s.DT.query(np.stack([x, z], -1).reshape(-1, 2))[0].reshape(np.shape(x))

    def yer(s, x, z, h, rd):   # su / duzluk oncesi yer: var olan zemine eklenir, yol kotu degismez
        w = s.w(x, z); uz = ss(10, 85, rd); t_ = ss(10, 70, rd) * w; h = h * (1 - t_) + ham(x, z) * t_; g = np.hypot(x - s.GOLU[0], (z - s.GOLU[1]) * 1.5)
        e = (3.2 * fbm(x, z, 85, 211) + 1.2 * fbm(x, z, 26, 213) - 1.7) * ss(8, 40, rd)   # ayak altinda canli zemin
        e += 36 * ss(.42, .78, fbm(x, z, 250, 215)) * uz * ss(170, 300, g) * ss(2240, 2420, z) * ss(18, 120, s.dd(x, z)) * ss(70, 170, np.hypot(x - s.SEL[0], z - 3070))   # dere vadisi acik kalir; ormanli sirtlar
        d1 = np.hypot(x - s.SEL[0], 0); u = z - (3104 + .0011 * np.clip(d1 - 34, 0, 400) ** 2 + 16 * (fbm(x, z, 70, 217) - .5)); e += (np.clip(84 - h, 8, 60)) * ss(-9, 24, u) * ss(330, 130, np.abs(x - s.SEL[0] - 20)) * ss(30, 110, rd) * (1 - .9 * (1 - ss(20, 30, d1)) * (u < 70))   # selalenin dayandigi kayalik plato (selale modelinin yeri bos)
        t = np.hypot(x - s.TEPE[0], z - s.TEPE[1]); m = 1 - ss(21, 74, t + 14 * (fbm(x, z, 40, 219) - .5)); h2 = h + e * w; h2 = h2 * (1 - m * w) + 61.3 * m * w * ss(14, 40, rd) + h2 * m * w * (1 - ss(14, 40, rd))
        k = (np.abs(z - 3040) < 7.5) & (x < -889) & (x > -984); yk = 33.6 + 13.85 * np.clip((-889 - x) / 41., 0, 1) + 13.85 * np.clip((-938 - x) / 41., 0, 1); return np.where(k, yk - .45, h2)

    def son(s, x, z, h):   # suyun ustune cikan adacik
        d = np.hypot((x + 232) / 1.25, z - 2350) + 5 * (fbm(x, z, 22, 223) - .5); return np.where(d < 30, np.maximum(h, s.GOLU[2] + 3.1 - 5.6 * ss(5, 26, d)), h)

    def kara(s, x, z): return np.where(np.hypot((x + 232) / 1.25, z - 2350) < 40, 25 - np.hypot((x + 232) / 1.25, z - 2350), -99.)

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z) > .02; dp = s.PA.query(np.stack([x, z], -1).reshape(-1, 2))[0].reshape(x.shape); n = fbm(x, z, 120, 225) * .7 + fbm(x, z, 38, 227) * .3
        o = ss(.36, .43, n + .12 * ss(2500, 2700, z)) * ss(11, 19, rd + 9 * (fbm(x, z, 24, 229) - .5)) * ss(3.5, 7, dp) * ss(5, 15, su + 8 * (fbm(x, z, 30, 231) - .5))
        o = o * ss(24, 40, s.dd(x, z) + 10 * (fbm(x, z, 28, 239) - .5) + 60 * (1 - ss(2690, 2800, z))) * ss(1.16, 1.42, np.hypot((x - s.GOLU[0]) / s.GOLU[3], (z - s.GOLU[1]) / s.GOLU[4]) + .3 * (fbm(x, z, 45, 241) - .5))   # selaleye bakis koridoru + gol cayiri
        o = o * np.where(z > 2740, ss(9, 22, dp + 6 * (fbm(x, z, 20, 243) - .5)), 1.)   # selale patikasi acik
        for a, b, r in s.ACIK: o = o * ss(r, r + 9, np.hypot(x - a, z - b) + 6 * (fbm(x, z, 18, 233) - .5))
        o = o * ss(24, 40, np.hypot(x - s.SEL[0], (z - 3090) * .6)) * ((np.abs(z - 3040) > 9) | (x > -880) | (x < -990)); t = np.maximum(0, .85 * (1 - ss(1.3, 3.2, dp + 1.2 * (fbm(x, z, 9, 235) - .5))))
        for a, b, r, g in s.TOPRAK: t = np.maximum(t, g * (1 - ss(r * .6, r, np.hypot(x - a, z - b) + 5 * (fbm(x, z, 14, 237) - .5))))
        return np.where(w, o, orm), np.where(w, t, top)

    def kur(s):
        R = random.Random(101); rr = lambda a, b: R.uniform(a, b); T = math.tau; yl = lambda x, z: int(AG.query((x, z))[1]); sn = lambda i: math.atan2(YAT[i][0], YAT[i][1]); OT2 = ('gc_fern_a', 'gc_fern_b', 'gc_moss_mound_a', 'gc_mushrooms_a')
        GOL.append(s.GOLU); GOL.append((-300., 3074., 31., 27., 37.)); DERE.append(np.c_[s.D1, 5.2 + 1.3 * np.sin(np.arange(len(s.D1)) * .5)]); DERE.append(np.c_[s.D2, 4.2 + .9 * np.sin(np.arange(len(s.D2)) * .6)])
        SIS.append([-245., 2365., 6.3, 150., 86., 0])   # golde safak sisi
        # --- buyuk selale + dibindeki kayalar
        koy('water_fall_l', -300., 3128., math.pi, .55, (0, 31.51))   # modelin kendi havuzu golet kotunda
        for i in range(34):
            a = rr(.2, 1.8) * math.pi + math.pi * 0; x = -300 + math.sin(a) * rr(28, 31); z = 3074 + math.cos(a) * rr(38, 41)
            if abs(x + 300) > 9: koy(R.choice(('flora_granit_A', 'flora_granit_B', 'flora_granit_C')), x, z, a, rr(.7, 2.1), -.5)   # derenin agzi acik
        for x, z, yw, k in ((-352, 3082, 2.7, 1.6), (-246, 3078, 3.6, 1.5), (-384, 3092, 3., 1.2), (-214, 3086, 3.3, 1.3)): koy('talus_forest', x, z, yw, k, -.3)
        for x, z in ((-268, 3040), (-334, 3036), (-250, 3062)): koy('flora_maple_a', x, z, rr(0, T), 1.2, -.3)
        koy('water_cascade', -299., 3041., math.pi, 1.5, (0, 30.6))
        for k in (-1, 1):   # selalenin iki yaninda granit kayalik
            koy('cliff_granite_grey_' + 'bc'[k > 0], -300 + k * 37, 3113, math.pi - k * .25, .4, -4.)   # model ile kayalik arasindaki ciplak yamac
            for i in range(9):
                d = 45 + i * 17.5; x = -300 + k * d
                if -482 < x < -422: continue
                koy('cliff_granite_grey_' + 'abc'[(i + (k > 0)) % 3], x, 3106 + .0011 * max(d - 34, 0) ** 2 + rr(-3, 4), math.pi - k * .1 * min(i, 3) + rr(-.12, .12), rr(.42, .52) * (1 - .035 * i), -3.)
                koy(R.choice(('talus_granite', 'talus_forest')), x + rr(-6, 6), 3092 + .0011 * d * d, math.pi + rr(-.3, .3), rr(.9, 1.3), -.4)
        koy('cave_mouth_forest', -452., 3128., math.pi, 1., -1.); koy('stone_toro', -440., 3116., 0, 1.2); koy('bench_red' if 'bench_red' in OLC else 'konoha_life_bench', -256., 3050., -2.2)
        # --- gol: adacik, iskele, saz, nilufer
        koy('tree_deathforest_giant_a', -232., 2350., 1.9, 1.05, -.6); koy('konoha_small_shrine', -222., 2341., .9, 1.1, -.1); koy('stone_toro', -219., 2346., 0, 1.); koy('stone_toro', -226., 2337., 0, 1.); koy('root_deathforest_arch_a', -251., 2352., .5, .6, -2.2)
        koy('konoha_boat_jetty', -386., 2372., math.pi / 2, 1., (0, 6.4))
        for i in range(150):
            a = rr(0, T); m = rr(.93, 1.04); x, z = s.GOLU[0] + math.cos(a) * s.GOLU[3] * m, s.GOLU[1] + math.sin(a) * s.GOLU[4] * m
            if math.hypot(x + 392, z - 2372) < 18 or math.hypot(x + 128, z - 2470) < 30: continue
            koy(R.choice(('gc_reeds_a', 'gc_reeds_b', 'gc_reeds_a', 'flora_granit_B')), x, z, rr(0, T), rr(.8, 1.5), -.25)
        for i in range(46): a = rr(0, T); m = rr(.62, .9); koy('gc_lily_pads', s.GOLU[0] + math.cos(a) * s.GOLU[3] * m, s.GOLU[1] + math.sin(a) * s.GOLU[4] * m, a, rr(.9, 1.6), (0, 6.33))
        for x, z in ((-395, 2325), (-352, 2292), (-110, 2300), (-92, 2350), (-372, 2432), (-150, 2452), (-300, 2458)): koy(R.choice(('willow_a', 'willow_b')), x, z, rr(0, T), rr(.8, 1.05), -.3)
        for x, z in ((-180, 2276), (-232, 2268), (-290, 2272), (-420, 2352), (-414, 2396)): koy('tree_sakura', x, z, rr(0, T), rr(.9, 1.2), -.3)
        # --- can sinavi alani (3. talim alani): uc kutuk, anit tasi, hedefler
        koy('konoha_training_stumps', -128., 2500., math.pi, 1.); koy('konoha_memorial_stone', -95., 2450., -2.4 + math.pi, 1.); koy('konoha_kunai_targets', -152., 2512., 2.2, 1.); koy('bench_red' if 'bench_red' in OLC else 'konoha_life_bench', -146., 2482., 2.6)
        # --- kavsak: cayevi, kervan duragi, fenerler
        koy('konoha_teahouse', -590., 2502., math.pi / 2, 1.); koy('konoha_caravan_stop', -452., 2606., math.pi, 1.); koy('well_stone', -572., 2522.); koy('konoha_life_firewood', -596., 2490., 0); koy('crates_barrels', -580., 2488., .4); koy('flora_maple_b', -600., 2524., 1., 1.5, -.3); koy('tree_sakura', -568., 2484., 2., 1.1, -.3)
        for z in range(2200, 3180, 46):
            j = int(np.hypot(YA[:, 0] + (500 if z < 2460 else 500 + .62 * (z - 2460)), YA[:, 1] - z).argmin()); p, t = YA[j], YAT[j]; k = 1 if (z // 46) % 2 else -1; koy('stone_toro', p[0] - t[1] * 8.4 * k, p[1] + t[0] * 8.4 * k, math.atan2(t[0], t[1]), 1.15)
        # --- dev agaclar: yolun iki yani; kokler yolun ustunden kemer
        for x, z, k in ((-618, 2684, 'a'), (-676, 2764, 'b'), (-716, 2810, 'a')):
            i = yl(x, z); p = YA[i]; koy('root_deathforest_arch_' + k, p[0], p[1], sn(i), 1.15, -1.)
        DV = [(-650, 2650), (-575, 2722), (-702, 2712), (-630, 2780), (-765, 2778), (-690, 2858), (-540, 2650), (-826, 2868), (-795, 2985), (-905, 2990), (-468, 2436), (-440, 2310), (-545, 2352), (-560, 2420), (-390, 2560), (-350, 2640), (-420, 2700), (-190, 2660), (-170, 2760), (-376, 2850), (-196, 2850), (-222, 2990), (-372, 2990), (-480, 2880), (-540, 2960), (-60, 2610), (20, 2560), (-30, 2420), (-690, 2500), (-780, 2560), (-860, 2640), (-960, 2700)]
        for n, (x, z) in enumerate(DV):
            x, z = x + rr(-5, 5), z + rr(-5, 5)
            if AG.query((x, z))[0] < 14: x += 14
            ad = ('tree_konoha_giant_a', 'tree_konoha_giant_b', 'tree_konoha_giant_c', 'tree_deathforest_giant_b', 'tree_deathforest_giant_a')[n % 5]; koy(ad, x, z, rr(0, T), rr(.85, 1.2), -.8); s.KOK.append((x, z))
            for i in range(15): a = rr(0, T); m = rr(4.5, 13); koy(R.choice(OT2), x + math.sin(a) * m, z + math.cos(a) * m, a, rr(1.1, 2.1), -.05)
        for x, z, yw in ((-470, 2760, .6), (-350, 2700, 2.1), (-830, 2760, 1.2), (-120, 2700, 2.7)): koy('log_fallen_giant', x, z, yw, rr(.6, .85), -.4)
        # --- kopruler: kok kopru (ana yol), tas kopru (dogu yolu)
        i = yl(-742, 2852); t = YAT[i]; koy('bridge_root', YA[i][0], YA[i][1], math.atan2(t[0], t[1]) + math.pi / 2, 1.7, ('yol', float(YAH[i]) + .1)); i = yl(-234, 2556); t = YAT[i]; koy('konoha_bridge_stone_arch', YA[i][0], YA[i][1], math.atan2(t[0], t[1]) + (math.pi / 2 if OLC['konoha_bridge_stone_arch'][2] - OLC['konoha_bridge_stone_arch'][1] >= OLC['konoha_bridge_stone_arch'][6] - OLC['konoha_bridge_stone_arch'][5] else 0), 1.5, ('yol', float(YAH[i])))
        for D in (s.D1, s.D2):   # dere kiyisi: tas, saz, egrelti
            for j in range(1, len(D)):
                for k in (-1, 1):
                    if R.random() < .62: t = D[j] - D[j - 1]; t = t / max(math.hypot(t[0], t[1]), .1); m = k * rr(6., 9.5); x, z = D[j][0] - t[1] * m, D[j][1] + t[0] * m; AG.query((x, z))[0] > 11 and koy(R.choice(('flora_granit_A', 'flora_granit_B', 'flora_granit_C', 'gc_fern_a', 'gc_reeds_a', 'gc_moss_mound_a', 'gc_fern_b')), x, z, rr(0, T), rr(.7, 1.7), -.3)
        # --- gozcu tepesi: iki kol merdiven, seyir terasi, sancak
        koy('konoha_hill_stair', -889., 3040., math.pi / 2, 1., (0, 33.6)); koy('konoha_hill_stair', -938., 3040., math.pi / 2, 1., (0, 47.45)); koy('konoha_lookout', -1003., 3033., math.pi, 1., (0, 61.5)); koy('banner_flag', -988., 3050., .4, 1.2); koy('banner_flag', -1018., 3050., .4, 1.2); koy('flora_pine_jp_a', -1022., 3058., 1., 1.5, -.3); koy('flora_pine_jp_b', -984., 3062., 2., 1.4, -.3); koy('stone_toro', -884., 3035., 0, 1.3); koy('stone_toro', -884., 3045., 0, 1.3)
        POI.append(dict(id='el_gecit_cay', t='cay', x=-578., y=-2500., yaw=90., name='Dev Ağaç Geçidi', country='fire'))
    KOK = []


ELR.append(P01())
