# PARSEL 16 - OLUM BATAKLIGI (Kiri'nin Chunin sinavi 2. asama alani). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# Kaynak: Su Ulkesi'nin mangrov bataklari ve sisi (refs/sinav/Land_of_Water, Kiri'nin "kanli sis" gelenegi); Olum Ormani'nin karsiligi: kazikli cit, numarali degil tek agiz.
# His: "on adim otesi yok; tek duz bilgi kulenin tepesindeki isik. Tahta yola guvenirsen pusuya, suya girersen hizina yazik".
class P16:
    ad = 'olum_batakligi'; lmk_id = 'sinav_kiri'; ulke = 'water'; C = (33050., 8560.); RX, RZ = 452., 432.; R = (C[0] - 660, C[1] - 620, C[0] + 660, C[1] + 640); SU = 13.2
    # adalar: merkeze gore x, z, yaricap, sudan yukseklik. 0: kule + dovus meydani (guneye uzun)
    ADA = [(0, 24, 92, 1.5), (-238, -128, 46, 1.6), (-96, -268, 40, 1.3), (150, -226, 50, 1.8), (292, -52, 44, 1.5), (246, 168, 52, 2.0), (52, 286, 46, 1.4), (-196, 208, 54, 1.7), (-330, 52, 38, 1.2),
           (-138, -40, 19, .9), (128, -92, 16, .8), (164, 62, 18, 1.), (-90, 150, 17, .9), (-20, -160, 20, 1.), (-300, -250, 24, 1.1), (330, -230, 26, 1.2), (356, 90, 20, 1.), (150, 356, 22, 1.), (-90, 366, 24, 1.1), (-352, 170, 20, .9), (30, -372, 22, 1.)]
    # tahta yol: kapidan (kuzeybati) adadan adaya; iki yerinde cokmus
    YOL = [[(-262, -352), (-300, -262), (-246, -172)], [(-214, -98), (-140, -44), (-92, -2)], [(-78, -254), (-22, -166), (-14, -72)], [(170, -186), (130, -94), (84, -28)], [(212, 142), (162, 64), (92, 40)], [(-160, 176), (-92, 152), (-58, 100)], [(-60, -272), (30, -300), (106, -244)]]
    GX_, GZ_ = 522., 500.

    def __init__(s): s.KAPI = s.cev(math.atan2(-268, -372), -10.); s.YOL = [list(y) for y in s.YOL]; s.YOL[0][0:1] = [tuple(q * f for q in s.KAPI) for f in (1.045, .93)]   # kiyidan baslar, kapinin tam icinden gecer
    def yerel(s, x, z): return np.asarray(x, float) - s.C[0], np.asarray(z, float) - s.C[1]
    def kiyi(s, x, z): u, v = s.yerel(x, z); a = np.arctan2(v, u); n = np.hypot(u / s.GX_, v / s.GZ_) * (1 + .1 * np.sin(a * 3 + s.C[0]) + .06 * np.sin(a * 5 + s.C[1])); return (n - .93) * min(s.GX_, s.GZ_)   # golun kiyisi (oyundaki su yuzuyle ayni egri; + disari)
    def cev(s, a, e): u, v = math.sin(a), math.cos(a); t = math.atan2(v, u); m = (.93 + e / min(s.GX_, s.GZ_)) / (math.hypot(u / s.GX_, v / s.GZ_) * (1 + .1 * math.sin(t * 3 + s.C[0]) + .06 * math.sin(t * 5 + s.C[1]))); return u * m, v * m   # a yonunde kiyidan e uzak nokta
    def w(s, x, z): a, b, c, d = s.R; x, z = np.asarray(x, float), np.asarray(z, float); n = 70 * fbm(x, z, 150, 655); return ss(0, 110, np.minimum(np.minimum(x - a, c - x), np.minimum(z - b, d - z)) - n)

    def ada(s, x, z):   # en yakin adanin yuzey kotu (su ustu +), yoksa -9
        u, v = s.yerel(x, z); y = np.full(np.shape(u), -9.); n = 15 * (fbm(x, z, 34, 657) - .5) + 5 * (fbm(x, z, 12, 659) - .5)
        for i, (a, b, r, h) in enumerate(s.ADA):
            q = np.hypot((u - a), (v - b) * (.86 if i == 0 else 1.)) + n * (1. if r > 30 else .6); y = np.maximum(y, np.where(q < r * 1.6, h - (h + 1.9) * ss(r * .74, r * 1.24, q), -9.))
        return y

    def yer(s, x, z, h, rd):
        w = s.w(x, z); e = s.kiyi(x, z); hb = bil(H, x, z); d = s.SU + 1.1 + np.clip(e, 0, 60) * .035 + 1.3 * (fbm(x, z, 40, 661) - .5); t = ss(20, 150, e); g = d * (1 - t) + np.maximum(hb, s.SU + 2.) * t
        dip = s.SU - 1.25 - .9 * ss(.45, .62, fbm(x, z, 60, 663)) + .5 * (fbm(x, z, 14, 665) - .5); m = ss(3, -9, e); g = g * (1 - m) + dip * m; return h * (1 - w) + g * w

    def son(s, x, z, h): a = s.ada(x, z); return np.where(a > -2., np.maximum(h, s.SU + a), h)
    def kara(s, x, z): a = s.ada(x, z); return np.where(a > .1, 2 + a * 6, -99.)

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z) > .3; u, v = s.yerel(x, z); e = s.kiyi(x, z); a = s.ada(x, z); o = .5 * ss(.44, .56, fbm(x, z, 70, 667)) * ss(14, 60, e); t = .16 + .3 * ss(.5, .62, fbm(x, z, 26, 669)); t = np.where(np.abs(e) < 16, .42, t); t = np.maximum(t, .55 * ss(58, 34, np.hypot(u, v - 52) + 9 * (fbm(x, z, 14, 671) - .5)))
        for i, (p, q, r, h) in enumerate(s.ADA[1:9]): t = np.maximum(t, .5 * ss(17, 9, np.hypot(u - p, v - q) + 6 * (fbm(x, z, 9, 673) - .5)))
        return np.where(w, o, orm), np.where(w, t, top)

    def kur(s):
        R = random.Random(1616); rr = lambda a, b: R.uniform(a, b); T = math.tau; cx, cz = s.C; say = {}; su = s.SU
        def k(ad, u, v, yaw=None, sc=1., dz=-.08): koy(ad, cx + u, cz + v, rr(0, T) if yaw is None else yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        bak = lambda u, v, p, q: math.atan2(p - u, q - v); yk = lambda u, v: float(s.ada(np.array([cx + u]), np.array([cz + v]))[0]); GOL.append((cx, cz, su, s.GX_, s.GZ_))
        for a, b, p, q in ((0, 0, 455, 435), (-235, -190, 190, 150), (225, 200, 190, 160)): SIS.append([cx + a, cz + b, su + (.6 if p > 300 else 2.4), p, q, 1])
        # kule: kapisi guneye, dovus meydanina; kulenin isigi sinavin pusulasi
        k('kis_kule', 0, 12., 0., 1., (0, su + 1.35)); MY = 58.
        for i in range(9): a = i * T / 9 + .35; k('kis_kazik' if i % 3 == 0 else 'kiri_lamp', math.sin(a) * 45, MY + math.cos(a) * 45, a, .9 if i % 3 == 0 else 1.3)
        for u, v, ad, a, b_ in ((-20, 6, 'kiri_cemetery', .4, .55), (19, 8, 's2_esya_sandik', .5, 1.2), (22, 3, 's2_esya_kupler', 0, 1.1), (-17, 24, 's2_esya_bank', -2.4, 1.1), (17, 24, 's2_esya_bank', 2.4, 1.1)): k(ad, u, v, a, b_)
        # agiz: kapi, nobetci kulubesi, kayik iskelesi; disarida gozetmen cadirlari
        p, q = s.KAPI; ya = bak(p, q, p * 1.2, q * 1.2); k('kis_kapi', p, q, ya, 1., (0, su + .9)); k('ki_kosk', p - 38, q - 30, ya, 1.); k('rural_camp', p + 34, q - 42, ya + 2.6, .95, -.1); k('kiri_signpost', p - 9, q - 17, ya, 1.25)
        for i in range(4): k('s2_esya_sandik' if i % 2 else 's2_esya_bank', p + 16 + i * 4.6, q - 24 - i * 2.1, ya + rr(-.3, .3), 1.15)
        # tahta yollar: 12 m parca, ustu sudan 1 m; fenerler; iki yerde cokmus aralik
        n0 = 0
        for j, y in enumerate(s.YOL):
            for (ax, az), (bx, bz) in zip(y, y[1:]):
                m = math.hypot(bx - ax, bz - az); n = max(1, round(m / 11.6)); ya = math.atan2(-(bz - az), bx - ax); ux, uz = (bx - ax) / m, (bz - az) / m
                for i in range(n):
                    t = (i + .5) / n; u, v = ax + (bx - ax) * t, az + (bz - az) * t; n0 += 1
                    if yk(u, v) > .75: continue   # adanin ustunde yol topraga iner
                    if n0 % 13 == 6: k('log_fallen_giant' if j % 2 else 'kis_kazik', u + 3, v - 2, ya + .5, .32 if j % 2 else .8, (0, su - .5)); continue   # cokmus aralik
                    k('kis_yol', u, v, ya + rr(-.03, .03), m / n / 12. * 1.01, (0, su + 1.02 + .03 * (i % 2)))
                for i in range(int(m / 23) + 1): t = min(1., i * 23 / m); g_ = 1 if i % 2 else -1; k('kiri_lamp', ax + ux * m * t - uz * 1.9 * g_, az + uz * m * t + ux * 1.9 * g_, None, 1.15, (0, max(su + .9, su + yk(ax + ux * m * t, az + uz * m * t))))
        # kazikli cit: kiyi boyunca su icinde; yalniz kapida acik, yer yer egilip kopmus
        CV = np.array([s.cev(a, -13.) for a in np.linspace(0, T, 2400)]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(CV, axis=0).T))]; lg = L[np.argmin(np.hypot(CV[:, 0] - p, CV[:, 1] - q))]; GY = 8.6; N = int((L[-1] - 2 * GY) / 11.7); ad_ = (L[-1] - 2 * GY) / N   # kapinin iki yanina dayanir
        for i in range(N):
            l = (lg + GY + (i + .5) * ad_) % L[-1]; u, v = np.interp(l, L, CV[:, 0]), np.interp(l, L, CV[:, 1]); tu, tv = np.interp(l + 3, L, CV[:, 0]) - np.interp(l - 3, L, CV[:, 0]), np.interp(l + 3, L, CV[:, 1]) - np.interp(l - 3, L, CV[:, 1])
            if 2 < i < N - 3 and R.random() < .045: continue
            n_ = (-tv, tu) if -tv * u + tu * v > 0 else (tv, -tu); k('kis_kazik', u, v, math.atan2(n_[0], n_[1]), 1.0, (0, su - .25))
        # adalar: her birinin kendi isi var (kamp yerleri): 1 mezar taslari, 2 batik kayiklar, 3 cokmus ev, 4 eski tapinak, 5 kutuk siper, 6 sogutluk, 7 odun deposu, 8 kaya
        def agac(i, L, n, r0, r1, a0, a1, dz=-.5):
            u, v, r, h = s.ADA[i]
            for j in range(n): a = j * T / n + rr(-.35, .35); m = r * rr(r0, r1); k(R.choice(L), u + math.sin(a) * m, v + math.cos(a) * m, None, rr(a0, a1), dz)
        MA = ('mangrove_a', 'mangrove_b', 'mangrove_a', 'dead_tree_ame_b')
        for i, a in enumerate(s.ADA): agac(i, MA, max(5, int(a[2] / 5.2)), .8, 1.12, .8, 1.55, -.7)
        u, v = s.ADA[1][:2]; k('kiri_cemetery', u, v - 14, .6, .9); u, v = s.ADA[2][:2]; [k('kiri_harbor_boat', u + d, v + e, f, 1., (0, su + g)) for d, e, f, g in ((-30, 22, .5, -.7), (-18, 34, 2.1, -1.2), (24, 30, 4., -.4))]; k('rural_dock', u + 6, v + 34, 0., .8, (0, su + .4))
        u, v = s.ADA[3][:2]; k('ki_kucuk_yikik_0', u - 12, v - 16, .8, 1., -.6); k('ki_alcak_b_yikik_0', u + 20, v + 6, 4., 1., -1.); u, v = s.ADA[4][:2]; k('kiri_old_shrine', u + 4, v - 12, bak(4, -12, 0, 20), 1.2, -.3); k('stone_toro', u - 5, v + 2, 0, 1.2); k('stone_toro', u + 13, v + 2, 0, 1.2)
        u, v = s.ADA[5][:2]; k('log_fallen_giant', u - 16, v - 12, .7, .8, -.5); k('log_fallen_giant', u + 14, v + 16, 2.5, .7, -.5); k('root_deathforest_arch_a', u + 6, v - 22, .4, .8, 1.5); agac(6, ('willow_a', 'willow_b'), 5, .45, .75, .75, 1.05); u, v = s.ADA[7][:2]; k('konoha_life_crates_sacks', u - 8, v - 10, 1., 1.2); k('rural_camp', u + 10, v - 8, 2., .85, -.1); u, v = s.ADA[8][:2]; [k('kaya_deniz_' + 'abc'[i % 3], u + rr(-14, 14), v + rr(-14, 14), None, rr(1.2, 2.4), -.8) for i in range(6)]
        # suyun ici: tek mangrovlar, olu agac, kaya ignesi, yuzen kutuk, nilufer, sazlik (gurultuyle toplanir)
        KK = []; X = []; hat = cKDTree(np.vstack([[(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 40)] for y in s.YOL for a, b in zip(y, y[1:])]))
        for i in range(9000):
            a, m = rr(0, T), math.sqrt(R.random()); u, v = s.cev(a, -20.); u, v = u * m, v * m; y = yk(u, v); f = float(fbm(np.array(cx + u), np.array(cz + v), 66, 675)); d = hat.query((u, v))[0]
            if math.hypot(u, v - 40) < 112 or d < 5.5 or math.hypot(u - p, v - q) < 26: continue
            if y < -1. and f > .44 and d > 7 and len(KK) < 520 and all((u - e) ** 2 + (v - g) ** 2 > 84 for e, g in KK): KK.append((u, v)); k(R.choices(('mangrove_a', 'mangrove_b', 'dead_tree_ame_a', 'dead_tree_ame_b', 'dead_tree_ame_c'), (5, 5, 1.2, 1.2, 1.))[0], u, v, None, rr(.75, 1.5), (0, su - rr(.5, 1.)))
            elif y < -1. and R.random() < .1: k('gc_lily_pads', u, v, None, rr(1., 2.2), (0, su + .02))
            elif y < .2 and f > .44 and R.random() < .16: k(R.choice(('gc_water_swamp_reeds', 'gc_reeds_a', 'gc_reeds_b', 'gc_water_mangrove_seedlings')), u, v, None, rr(1.1, 2.1), (0, su - .5))
            elif y > .5 and R.random() < .5: k(R.choice(('gc_reeds_b', 'gc_fern_a', 'gc_moss_mound_a', 'gc_moss_mound_b', 'gc_rain_dead_grass', 'gc_mushrooms_a')), u, v, None, rr(1., 2.), -.06)
            elif R.random() < .006: k('kiri_rock_needle_a', u, v, None, rr(.3, .62), (0, su - 3.))
        for i, (a, b, r, h_) in enumerate(s.ADA):   # adalarin bitkisi: ortasi (kamp) acik, kenari sik
            for j in range(int(r * r / (4.2 if i else 7.))):
                e, m = rr(0, T), r * math.sqrt(R.random()) * 1.05; u, v = a + math.sin(e) * m, b + math.cos(e) * m
                if (math.hypot(u, v - 58) < 50 or (abs(u) < 14 and v < 60)) if i == 0 else (r > 30 and m < 13 + 5 * R.random()): continue
                y = yk(u, v)
                if y > .15: k(R.choices(('gc_reeds_a', 'gc_reeds_b', 'gc_fern_a', 'gc_moss_mound_a', 'gc_moss_mound_b', 'gc_rain_dead_grass', 'gc_mushrooms_a'), (3, 3, 4, 2, 2, 3, 1))[0], u, v, None, rr(1.1, 2.2), -.06)
        for i in range(620):   # kiyi sazligi + kiyi agaclari
            a = rr(0, T); u, v = s.cev(a, rr(-5., 34.))
            if math.hypot(u - p, v - q) > 44: i % 6 and k(R.choice(('gc_reeds_a', 'gc_reeds_b', 'gc_water_swamp_reeds')), u, v, None, rr(1.1, 2.1), -.2) or i % 6 or k(R.choice(('mangrove_a', 'mangrove_b', 'willow_a', 'willow_b')), u * 1.05, v * 1.05, None, rr(.8, 1.2), -.5)
        s.SINAV = dict(merkez=[cx, cz], giris=[cx + p * 1.05, cz + q * 1.05], kamp=[[cx + a, cz + b] for a, b, r, h in s.ADA[1:9]])
        lmk(s.lmk_id, 'Ölüm Bataklığı', cx, cz, 455.); print('olum batakligi', say)


ELR.append(P16())
