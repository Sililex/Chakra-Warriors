# PARSEL 20 - KONOHA'NIN DOGUSU + HOKAGE KAYASININ USTU. plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# His: "koyun ekmegi bu tarafta yetisiyor": orman surun dibine dek iner, arada tek tek ulu meseler, yolun iki yaninda pirinc tarlalari ve ciftlikler; tarlalar bitince
# orman once genc ve aydinlik, sonra sik. Ormanin icinde koyun kereste acikligi, nisan yeri ve fenerli patikayla cikilan orman tapinagi.
# Kayaligin ustu (P21): ruzgarli cam ormani, ucuruma yaklastikca agac bodurlasir ve kayalik acilir (asagidan kaya yuzunun ustunde yesil tac gorunur).
# Yer Konoha'nin kendi yer sekli (kon_yer); burasi yalniz orman, tarla, yol diker.
class P20:
    SURB = 809.; DIP = (2., 46.); KEN = (11., 22.); GUR = 22.   # orman surun dibine kadar iner (oyuncu istegi 2026-12-29; eskiden 100-200 m bos cayirdi); yol, tarla, irmak acik
    ad = 'konoha_dogu'; R = (-520., -372., 790., 1580.); TOHUM = 2020
    ACIK = [(604, 372, 46.), (452, 86, 30.), (664, 30, 26.), (560, 1130, 40.), (420, 1330, 34.), (690, 700, 26.), (380, -170, 34.), (250, 1200, 24.)]
    # dogudan gelen yol: ormandan cikar, tarlalarin arasindan gecer, surun dibinden donup kopruyle nehri asar, kapinin onune varir
    ANA_P = [[(1036, 1021), (938, 1004), (874, 993), (810, 979), (747, 965), (683, 954), (618, 946), (553, 937), (490, 924), (430, 904), (371, 884), (310, 880), (240, 912), (170, 950), (100, 976), (30, 986), (-50, 988), (-131, 986), (-215, 994), (-300, 1012), (-390, 1023), (-478, 1025)]]
    INCE_P = [[(470, 918), (462, 820), (474, 720), (470, 620), (500, 520), (548, 440), (604, 384), (560, 300), (500, 220), (456, 110), (480, 20), (560, 6), (664, 44)], [(456, 110), (410, 10), (392, -90), (380, -170), (420, -260)],
              [(470, 620), (400, 580), (350, 500)], [(553, 937), (566, 1040), (560, 1130), (500, 1240), (420, 1330)], [(604, 384), (650, 540), (690, 700), (683, 954)]]
    # pirinc tarlasi bloklari: (blok merkezi, yon, sira x sutun); aralarinda set yollari
    CELTIK = [(392, 800, .08, 3, 2), (556, 838, -.12, 2, 2), (392, 1010, -.2, 3, 2), (560, 1020, .1, 1, 2), (392, 660, .05, 2, 2)]
    EV = [(498, 768, -1.45), (500, 880, .2), (330, 940, 2.9), (520, 646, -1.7), (640, 985, 3.3), (430, 1112, 3.0)]

    def __init__(s):
        f = lambda L: [P01.cizgi([(p[0], p[1], 0) for p in q], 4.)[:, :2] for q in L]; s.PT, s.PI = f(s.ANA_P), f(s.INCE_P); s.PA, s.PB = cKDTree(np.vstack(s.PT) if s.PT else [(1e6, 1e6)]), cKDTree(np.vstack(s.PI) if s.PI else [(1e6, 1e6)])
        a, b, c, d_ = s.R; s.gx, s.gz = np.arange(a - 40, c + 41, 5.), np.arange(b - 40, d_ + 41, 5.); X, Z = np.meshgrid(s.gx, s.gz); h = np.nan_to_num(kon_yer(X, Z), nan=8.); s.h = h; s.eg = nd.gaussian_filter(np.hypot(*np.gradient(h, 5.)), 1.); s.fr = nd.gaussian_filter(h, 10) - h
        s.TR = []   # tarla parcalari (x, z, yaw): model orta cizgisi -z'ye 20.4 m
        for x, z, yaw, n, m in s.CELTIK:
            for i in range(n):
                for j in range(m): px, pz = donuk(x, z, yaw, (i - (n - 1) / 2) * 31.5, (j - (m - 1) / 2) * 22.5); s.TR.append((px, pz, yaw))
        s.TK = cKDTree([t[:2] for t in s.TR] or [(1e6, 1e6)]); s.EK = cKDTree([e[:2] for e in s.EV] or [(1e6, 1e6)])

    def oku(s, G, x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return nd.map_coordinates(G, [np.atleast_1d((z - s.gz[0]) / 5.), np.atleast_1d((x - s.gx[0]) / 5.)], order=1, mode='nearest').reshape(x.shape)

    def sur(s, x, z): return np.hypot(np.asarray(x, float) + 500., np.asarray(z, float) - 220.) - 800.

    def tarla(s, x, z): q = np.stack([np.asarray(x, float), np.asarray(z, float)], -1).reshape(-1, 2); return np.minimum(s.TK.query(q)[0] - 17., s.EK.query(q)[0] - 13.).reshape(np.shape(x))

    def w(s, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); a, b, c, d = s.R; n = 130 * (fbm(x, z, 190, 641) - .3); v = np.maximum(x - 66., 1030. - z); return ss(0, 30, np.minimum(np.minimum(c - x, d - z) - np.maximum(n, 0), z - b)) * ss(0, 6, x - a) * ss(2, 10, s.sur(x, z)) * ss(0, 4, v)

    def yer(s, x, z, h, rd): return h
    def son(s, x, z, h): return h
    def nehir(s, x, z):   # koyun kendi irmagi surdan cikip vadiye girer: kiyisi camur, icinde ot bitmez (suyu koyun kendi su yuzeyi)
        x, z = np.asarray(x, float), np.asarray(z, float); l = z - 280.; return np.where((z > 900) & (z < 1040) & (abs(x + 130) < 90), abs(x + 500. - (380. + 40. * np.sin(l / 150.) + ss(-200, 700, l) * 30.)) - 17., 1e9)
    def pat(s, x, z): q = np.stack([np.asarray(x, float), np.asarray(z, float)], -1).reshape(-1, 2); a, b = s.PA.query(q)[0], s.PB.query(q)[0]; return a.reshape(np.shape(x)), b.reshape(np.shape(x))

    def sik(s, x, z, su):   # orman sikligi: sur dibi 0 -> tarla kusagi seyrek -> dogu ve kuzey sik
        x, z = np.asarray(x, float), np.asarray(z, float); n = fbm(x, z, 150, 645); g = s.sur(x, z) + s.GUR * (fbm(x, z, 120, 647) - .5); f = .05 + .62 * ss(*s.DIP, g) + .55 * (n - .5) - .9 * ss(.6, 1., s.oku(s.eg, x, z)); a, b = s.pat(x, z)
        f = f * ss(3.5, 10, a + 4 * (fbm(x, z, 22, 649) - .5)) * ss(1.8, 5., b) * ss(1.5, 7, su) * ss(4, 16, s.tarla(x, z) + 8 * (fbm(x, z, 26, 651) - .5)) * ss(*s.KEN, g) * ss(0, 26, kon_dis(x, z, s.SURB) + 6)
        for cx, cz, r in s.ACIK: f = f * ss(r * .8, r * 1.35, np.hypot(x - cx, z - cz) + 12 * (fbm(x, z, 24, 653) - .5))
        return np.clip(f * (1 - .5 * ss(.6, .7, fbm(x, z, 46, 655))) * 1.25, 0, 1)

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z) > .3; f = s.sik(x, z, su); a, b = s.pat(x, z); n = 1.4 * (fbm(x, z, 9, 657) - .5); t = np.maximum(.9 * (1 - ss(1.8, 4.4, a + n)), .74 * (1 - ss(.7, 2.6, b + n)))
        q = np.stack([x, z], -1).reshape(-1, 2); av = (s.EK.query(q)[0]).reshape(x.shape); t = np.maximum(t, .8 * (1 - ss(6, 15, av + 5 * (fbm(x, z, 12, 659) - .5))))   # ciftlik avlusu
        for cx, cz, r in s.ACIK[:2]: t = np.maximum(t, .74 * (1 - ss(r * .3, r * .66, np.hypot(x - cx, z - cz) + 10 * (fbm(x, z, 15, 661) - .5))))
        o = .49 * ss(.12, .45, f) + .5 * ss(.3, .5, f); return np.where(w, o, orm), np.where(w, t, top)

    # tur secimi: (kucuk alan gurultusu TN, siklik F, yukseklik farki NE, sur uzakligi)
    def orta(s, R, tn, ne, x, z): return R.choice(('flora_mese_A', 'flora_mese_B', 'flora_broadleaf_a', 'flora_mese_A') if tn < .52 else ('flora_broadleaf_b', 'tree_konoha_young_a', 'tree_konoha_young_b', 'flora_maple_a') if ne > -1.5 else ('flora_ladin_A', 'flora_ladin_B', 'tree_konoha_young_b'))
    def olc(s, x, z): return 1.
    DEVP = .05

    def kur(s):
        R = random.Random(s.TOHUM); rr = lambda a, b: R.uniform(a, b); T = math.tau; a, b, c, d = s.R; yb = lambda x, z: math.atan2(x, z); KP = s.esya(R, rr)
        N = 240000; X = np.array([rr(a, c) for _ in range(N)]); Z = np.array([rr(b, d) for _ in range(N)]); W_ = s.w(X, Z); su = np.maximum(kon_dis(X, Z, s.SURB), 0) + 2.; F = s.sik(X, Z, su) * (W_ > .3); E = s.oku(s.eg, X, Z); NE = s.oku(s.fr, X, Z); TN = fbm(X, Z, 110, 663); PD = np.minimum(*s.pat(X, Z)); SU = s.sur(X, Z); TA = s.tarla(X, Z); KD = kon_dis(X, Z, s.SURB); dol = {}; DEV = []; say = {}
        def bos(x, z, r, kat):
            i, j = int(x // 20), int(z // 20)
            for p in range(i - 2, i + 3):
                for q in range(j - 2, j + 3):
                    for u, v, g, kt in dol.get((p, q), ()):
                        if (u - x) ** 2 + (v - z) ** 2 < ((r + g) * (.5 if kt != kat else 1.)) ** 2 * .25: return False
            return not any((u - x) ** 2 + (v - z) ** 2 < q * q for u, v, q in KP)
        def dik(ad, i, r, kat, s0, s1, dz): x, z = float(X[i]), float(Z[i]); koy(ad, x, z, rr(0, T), rr(s0, s1) * s.olc(x, z), dz); dol.setdefault((int(x // 20), int(z // 20)), []).append((x, z, r, kat)); say[kat] = say.get(kat, 0) + 1
        for i in range(0, 30000):   # dev agac: yalniz ormanin derininde, seyrek
            if F[i] > .62 and E[i] < .5 and R.random() < s.DEVP and bos(X[i], Z[i], 52., 'dev'): dik(R.choice(('tree_konoha_giant_a', 'tree_konoha_giant_b', 'tree_konoha_giant_c')), i, 52., 'dev', .5, .72, -1.1); DEV.append((float(X[i]), float(Z[i])))
        for i in range(30000, 42000):   # cayirda tek duran ulu mese: sur ile orman arasi
            if W_[i] > .3 and F[i] < .2 and 45 < SU[i] < 260 and TA[i] > 14 and PD[i] > 9 and KD[i] > 14 and E[i] < .5 and R.random() < .3 and bos(X[i], Z[i], 62., 'dev') and bos(X[i], Z[i], 30., 'orta'): dik(R.choice(('flora_mese_A', 'flora_mese_B', 'flora_broadleaf_a', 'flora_kestane_A')), i, 30., 'orta', 1.25, 1.75, -.4)
        for i in range(42000, 150000):
            if R.random() > F[i] ** 1.2 or E[i] > .85: continue
            r = 10.4 if F[i] > .6 else 13.
            if bos(X[i], Z[i], r, 'orta'): dik(s.orta(R, TN[i], NE[i], X[i], Z[i]), i, r, 'orta', .8, 1.35, -.4)
        for i in range(150000, 200000):
            ke = .1 < F[i] < .58
            if F[i] < .08 or R.random() > (.7 if ke else .3) or E[i] > .95 or PD[i] < 3: continue
            r = 4.4 if ke else 6.8
            if bos(X[i], Z[i], r, 'alt'): dik(R.choice(('flora_shrub_a', 'flora_shrub_b', 'flora_shrub_a', 'flora_broadleaf_c', 'flora_mese_C') if ke else ('flora_shrub_a', 'flora_shrub_b', 'flora_broadleaf_c')), i, r, 'alt', *((.5, .85) if R.random() < .3 else (.9, 1.7)), -.12)
        for x, z in DEV:
            for _ in range(6): y_ = rr(0, T); g = rr(3.4, 6.6); koy(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_moss_mound_a', 'gc_moss_mound_b', 'gc_leaf_litter_a', 'gc_mushrooms_a')), x + math.sin(y_) * g, z + math.cos(y_) * g, y_, rr(1.3, 2.4), -.05)
        n = 0
        for i in range(N):
            if W_[i] < .3 or PD[i] < 2 or KD[i] < 6 or SU[i] < 9 or TA[i] < 2 or n > 9000: continue
            u = PD[i]
            if F[i] < .2:   # cayir: kir cicegi ve uzun ot obek obek
                if fbm(np.array(X[i]), np.array(Z[i]), 40, 665) > .55 and R.random() < .16: koy(R.choice(('gc_clover_patch', 'gc_flowers_wild_a', 'gc_flowers_wild_b', 'gc_flowers_wild_c', 'gc_grass_seedhead', 'gc_grass_tall_a')), float(X[i]), float(Z[i]), rr(0, T), rr(1.1, 1.9), -.04); n += 1
            elif u < 46: koy(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_moss_mound_a', 'gc_leaf_litter_a', 'gc_leaf_litter_b', 'gc_mushrooms_a')), float(X[i]), float(Z[i]), rr(0, T), rr(1., 2.), -.04); n += 1
            if F[i] > .3 and R.random() < .006 and PD[i] > 5: koy(R.choice(('flora_kutuk_A', 'kaya_orman_a', 'kaya_orman_b')), float(X[i]), float(Z[i]), rr(0, T), rr(.5, 1.1), -.25)
        print(s.ad, say, 'taban', n)

    def esya(s, R, rr):   # insanin biraktigi; donen liste: agac dikilmeyecek daireler (x, z, r)
        T = math.tau; KP = []; yb = lambda x, z: math.atan2(x, z); ky = lambda x, z: float(kon_yer(np.array(float(x)), np.array(float(z))))
        def bak(ad, x, z, hx, hz, sc=1., dz=-.04): koy(ad, x, z, yb(hx - x, hz - z), sc, dz)
        koy('konoha_bridge_stone_arch', -131, 986, 0., 1.3, (0, min(ky(-151.5, 986), ky(-110.5, 986)) + .06 - 2.23 * 1.3)); KP.append((-131, 986, 26))   # tabliye ucu modelde 2.23 m yukarida: 5.55 taban sanilmisti, uclar kiyinin 2.5 m ustunde havada kaliyordu
        for x, z, yaw in s.TR: cx, cz = donuk(x, z, yaw, 0, 10.2); koy('konoha_paddy_plot', cx, cz, yaw, 1., (0, max(ky(*donuk(x, z, yaw, u, v)) for u in (-14, 0, 14) for v in (-9, 0, 9)) - .1))
        for k, (x, z, yaw) in enumerate(s.EV):
            koy('konoha_farmhouse', x, z, yaw, 1., (0, min(ky(*donuk(x, z, yaw, u, v)) for u in (-9, 9) for v in (-8, 1)) + .15)); KP.append((x, z, 15))
            px, pz = donuk(x, z, yaw, 13.5, 2); koy('konoha_life_firewood', px, pz, yaw - 1.57, 1.4); px, pz = donuk(x, z, yaw, -13, 5); koy('crates_barrels' if k % 2 else 'konoha_life_crates_sacks', px, pz, yaw + rr(-.4, .4))
            px, pz = donuk(x, z, yaw, -7, 9.5); koy('well_stone' if k % 3 == 0 else 'laundry_line' if k % 3 == 1 else 'konoha_life_drying_rack', px, pz, yaw)
            for i in range(3): px, pz = donuk(x, z, yaw, 6 + i * 4.6, 11.5); koy('npc_st_seed_bed', px, pz, yaw + 1.57, 1.05)
        for i in range(5):   # kestane bahcesi: sirali, ciftligin arkasinda
            for j in range(4): px, pz = donuk(596, 700, .15, (i - 2) * 11.5 + rr(-.7, .7), (j - 1.5) * 11.5 + rr(-.7, .7)); koy('flora_kestane_A' if (i + j) % 3 else 'flora_kestane_B', px, pz, rr(0, T), rr(.55, .72), -.2)
        KP.append((596, 700, 34))
        # kereste acikligi: kesilmis kutukler, devrik govde, istif, isci cadiri
        for _ in range(34): q, r = rr(0, T), 46 * math.sqrt(rr(.12, 1)); x, z = 604 + math.cos(q) * r, 372 + math.sin(q) * r; koy('flora_kutuk_A', x, z, rr(0, T), rr(.7, 1.25), -.12)
        koy('log_fallen_giant', 622, 352, .5, .5, -.35); bak('rural_camp', 584, 356, 604, 380, .8, -.1); [koy('konoha_life_firewood', 596 + i * 2.2, 396, .1, 1.7) for i in range(5)]; bak('npc_st_supply_stack', 616, 386, 604, 372)
        # nisan yeri: koyun gencleri surun disinda calisir
        for i in range(-2, 3): bak('konoha_kunai_targets' if i % 2 == 0 else 'konoha_training_stumps', 452 + i * 7.5, 66, 452, 100)
        bak('konoha_life_bench', 436, 104, 452, 80); bak('konoha_life_bench', 470, 106, 452, 80)
        bak('rural_shrine', 668, 24, 640, 48, .9, -.25); KP.append((668, 24, 17))   # orman tapinagi: son 100 m fenerli
        P = s.PI[0]; L = len(P)
        for k, i in enumerate(range(L - 34, L - 5, 5)): t = P[min(i + 1, L - 1)] - P[i - 1]; t = t / np.hypot(*t); o = 2.6 * (1 if k % 2 else -1); koy('konoha_life_stone_lantern', float(P[i][0] - t[1] * o), float(P[i][1] + t[0] * o), 0., 1.1, -.04)
        bak('konoha_life_signpost', 474, 929, 474, 960); bak('konoha_life_signpost', 560, 930, 560, 960); bak('rural_tower', 330, 862, 420, 900); bak('konoha_life_notice_board', -196, 984, -196, 1010, 1.1); bak('konoha_life_bench', 90, 968, 90, 990); koy('konoha_small_shrine', 742, 952, 0., 1.2)
        for x, z in ((-300, 1003), (-400, 1014), (-60, 978), (40, 976), (180, 936)): koy('konoha_life_stone_lantern', x, z, 0., 1.25, -.04)
        return KP


class P21(P20):
    nehir = lambda s, x, z: np.full(np.shape(x), 1e9)
    SURB = 834.; DIP = (70, 210); KEN = (26, 60); GUR = 90
    ad = 'hokage_ustu'; R = (-2010., -1100., 790., -470.); TOHUM = 2121; ANA_P = []; CELTIK = []; EV = []; DEVP = 0.
    ACIK = [(-500, -540, 60.), (-1180, -760, 44.), (120, -700, 50.), (-860, -900, 40.), (430, -900, 46.), (-1560, -640, 40.)]
    INCE_P = [[(-500, -540), (-560, -640), (-690, -700), (-820, -820), (-860, -900), (-900, -1010), (-940, -1090)], [(-560, -640), (-420, -720), (-240, -700), (-60, -680), (120, -700), (280, -800), (430, -900)], [(-820, -820), (-1000, -780), (-1180, -760), (-1380, -680), (-1560, -640)]]

    def sur(s, x, z): return -476. - np.asarray(z, float) + 40.   # ucurum kenarina uzaklik + sur payi
    def w(s, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); a, b, c, d = s.R; n = 130 * (fbm(x, z, 170, 671) - .3); return ss(0, 30, np.minimum(np.minimum(x - a, c - x), z - b) - np.maximum(n, 0)) * ss(2, 14, kon_dis(x, z, s.SURB))
    def orta(s, R, tn, ne, x, z): return R.choice(('flora_pine_jp_a', 'flora_pine_jp_b', 'flora_pine_jp_a', 'flora_ladin_A') if tn < .55 or z > -560 else ('flora_ladin_A', 'flora_ladin_B', 'flora_mese_A', 'flora_broadleaf_b'))
    def olc(s, x, z): return .55 + .45 * min(1., max(0., (-500. - z) / 140.))   # ruzgar: kenarda bodur
    def esya(s, R, rr):
        T = math.tau
        for _ in range(230):   # ucurum kenarinda ve acikliklarda ruzgarin actigi kayalik
            x = rr(-1900, 700); z = rr(-640, -492) if R.random() < .6 else rr(-1040, -640)
            if float(kon_dis(np.array(x), np.array(z))) > 8 and float(fbm(np.array(x), np.array(z), 70, 673)) > .5: koy(R.choice(('kaya_granit_a', 'kaya_granit_b', 'kaya_granit_c', 'flora_granit_A', 'flora_granit_B', 'flora_granit_C')), x, z, rr(0, T), rr(.5, 1.5), -.5)
        yb = lambda x, z: math.atan2(x, z); koy('konoha_life_bench', -512, -506, yb(0, 1), 1.); koy('konoha_life_bench', -488, -506, yb(0, 1), 1.); koy('konoha_life_signpost', -548, -628, .6, 1.); koy('konoha_small_shrine', -1180, -770, .4, 1.4); koy('konoha_training_stumps', 120, -712, 0., 1.); [koy('konoha_kunai_targets', 110 + i * 9, -726, 0., 1.) for i in range(3)]
        return [(-500, -506, 20), (120, -715, 20)]


ELR.append(P20()); ELR.append(P21())
