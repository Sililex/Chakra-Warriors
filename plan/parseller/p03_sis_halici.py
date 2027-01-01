
# PARSEL 3 - SIS HALICI (Kirigakure'nin batisi). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# Ana fikir: koyden limana suyun ustunden zikzak giden fenerli tahta yol; sis icinden yukselen yosunlu kaya igneleri, mezarlik adasi, kosk, eski tapinak kayasi; ucta liman mahallesi + deniz feneri
class P03:
    ad = 'sis_halici'; R = (29620., 6200., 31090., 7440.); SU = 4.7
    HAT = [(29620, 6692, 15), (29680, 6718, 15), (29755, 6778, 15), (29860, 6804, 15), (29967, 6799, 15), (30049, 6813, 16), (30132, 6800, 18), (30220, 6800, 30), (30310, 6815, 70), (30450, 6835, 112), (30620, 6855, 138), (30780, 6885, 118), (30890, 6905, 72), (30950, 6910, 36)]
    ADA = [(30385., 6800., 50., 2.2), (30706., 6952., 25., 1.7), (30596., 6806., 11., 1.2), (30560., 6925., 15., .9), (30770., 6820., 17., .9), (30480., 6905., 12., .8), (30655., 6985., 10., .7), (30850., 6870., 12., .8), (30520., 6745., 13., .9), (30735., 6765., 10., .7)]
    YOL = [[(30992, 6962), (30880, 6950), (30768, 6975), (30722, 6956)], [(30692, 6938), (30640, 6878), (30606, 6812)], [(30588, 6802), (30510, 6782), (30434, 6797)], [(30602, 6797), (30640, 6748), (30652, 6728)]]

    def __init__(s): s.D = P01.cizgi(s.HAT, 8.); s.DT = cKDTree(s.D[:, :2]); Q = np.vstack([P01.cizgi([(a, b, 0.) for a, b in y], 6.) for y in s.YOL]); s.YT = cKDTree(Q[:, :2])

    def w(s, x, z): a, b, c, d = s.R; return ss(0, 130, x - a) * ss(0, 130, c - x) * ss(0, 130, d - z) * ss(0, 130, z - b)

    def ds(s, x, z): d, i = s.DT.query(np.stack([x, z], -1).reshape(-1, 2)); return (d - s.D[i, 2]).reshape(np.shape(x)), s.D[i, 2].reshape(np.shape(x))   # su kenarina uzaklik (icerde eksi), suyun yari genisligi

    def yer(s, x, z, h, rd):
        w = s.w(x, z); d, g = s.ds(x, z); d = d + 14 * (fbm(x, z, 60, 401) - .5) * ss(18, 60, g); b = 5.7 + 1.6 * fbm(x, z, 40, 403)   # halicin cevresi alcak, sonra yosunlu yamac
        t = ss(4, 60 + 1.5 * g, d); y = ham(x, z) + 10 * (fbm(x, z, 110, 405) - .5); y = np.where(y > b, b + (y - b) * t, b); return h * (1 - w) + np.maximum(y, 5.2) * w

    def son(s, x, z, h):
        for px, pz, r, u in s.ADA:
            q = np.hypot(x - px, z - pz) + 7 * (fbm(x, z, 16, 407) - .5); h = np.where(q < r * 1.5, np.maximum(h, s.SU + u - (u + 1.6) * ss(r * .7, r * 1.3, q)), h)
        return h

    def kara(s, x, z): return np.max([np.where(np.hypot(x - a, z - b) < r * 1.5, r * 1.02 - np.hypot(x - a, z - b) - 6 * (fbm(x, z, 16, 407) - .5), -99.) for a, b, r, u in s.ADA], 0)

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z) > .02; d, g = s.ds(x, z); o = .44 * ss(.44, .54, fbm(x, z, 90, 409)) * ss(6, 20, d); t = np.full(x.shape, .11)
        for px, pz, r, u in s.ADA[:3]: t = np.maximum(t, .5 * (1 - ss(r * .5, r * .85, np.hypot(x - px, z - pz) + 5 * (fbm(x, z, 12, 411) - .5))))
        return np.where(w, o, orm), np.where(w, t, top)

    def kur(s):
        R = random.Random(303); rr = lambda a, b: R.uniform(a, b); T = math.tau; bak = lambda p, q: math.atan2(q[0] - p[0], q[1] - p[1]); su = s.SU; dsk = lambda x, z: float(s.ds(np.array([x]), np.array([z]))[0][0]); adada = lambda x, z, pay=0.: any(math.hypot(x - a, z - b) < r + pay for a, b, r, u in s.ADA)
        DERE.append(np.c_[s.D[:, :2], np.full(len(s.D), su), s.D[:, 2]]); SIS.append([30620., 6855., su, 235., 115., 1]); SIS.append([30330., 6820., su, 90., 60., 1])
        # --- tahta yol: iskele parcalari, kirilma yerlerinde fener
        for y in s.YOL:
            for (ax, az), (bx, bz) in zip(y, y[1:]):
                m = math.hypot(bx - ax, bz - az); n = max(1, math.ceil(m / 25.)); ya = math.atan2(-(bz - az), bx - ax); ux, uz = (bx - ax) / m, (bz - az) / m
                for j in range(n): t = (j + .5) / n; koy('nm_iskele', ax + (bx - ax) * t, az + (bz - az) * t, ya, 1., (0, su + 1.15 + .02 * (j % 2)))
                for j in range(int(m / 19) + 1): t = j * 19 / m; k = 1 if j % 2 else -1; koy('kiri_lamp', ax + ux * m * t - uz * 1.55 * k, az + uz * m * t + ux * 1.55 * k, rr(0, T), 1.1, (0, su + 1.6))
        koy('kiri_arch_tunnel', 31004., 6966., math.pi / 2, 1.05, -.3); koy('kiri_signpost', 30996., 6950., 1., 1.2); koy('stone_toro', 30996., 6976., 0, 1.3)
        # --- kosk adasi, mezarlik adasi (kanli sis gunlerinin olenleri), eski tapinak kayasi
        koy('ki_kosk', 30596., 6806., .4, 1., -.1); x, z = 30706., 6952.; koy('kiri_cemetery', x - 2, z - 9, 0., .95, -.1)
        for a in (.6, 2.2, 3.9, 5.3): koy('stone_toro', x + math.sin(a) * 19, z + math.cos(a) * 19, a, 1.1)
        koy('willow_b', x - 17, z + 9, 1., .9, -.4); koy('willow_a', x + 18, z - 10, 3., .8, -.4); koy('kiri_old_shrine', 30656., 6716., bak((30656, 6716), (30652, 6728)), 1.25, (0, su + 2.4))
        # --- liman mahallesi
        x, z, r, u = s.ADA[0]; c = (x, z)
        for ad, a, m, b_ in (('kiri_inn', 3.5, 30, 1.), ('ki_kucuk', 2.9, 31, 1.), ('ki_alcak_a', 4.15, 33, .9), ('kiri_house_round', 2.2, 33, 1.05), ('ki_kucuk', 5.0, 35, .95), ('kiri_house_round', 5.6, 36, 1.), ('ki_alcak_b', .15, 36, .85)):
            p = (x + math.sin(a) * m, z + math.cos(a) * m); koy(ad, p[0], p[1], bak(p, c), b_, -.2)
        for ad, dx, dz, yw in (('kiri_stall_fish', 10, -8, 4.), ('kiri_stall_fruit', 12, 1, 4.6), ('kiri_stall_tools', -9, 10, 1.6), ('npc_st_fish_table', 4, 12, .3), ('crates_barrels', -14, 2, 1.), ('crates_barrels', 16, -11, 2.4), ('kiri_bench', -3, -12, 0.), ('well_stone', -12, -8, 0.), ('kiri_lamp', 0, 0, 0.), ('kiri_lamp', 20, 12, 2.), ('kiri_lamp', -20, -10, 4.), ('kiri_signpost', 30, 4, 1.5)): koy(ad, x + dx, z + dz, yw, 1.1)
        for j in range(26):   # liman adasinin yesili: evlerin arkasi ve kiyi
            a = rr(0, T); m = r * rr(.84, .99)
            if s.YT.query((x + math.sin(a) * m, z + math.cos(a) * m))[0] > 8: koy(R.choice(('willow_a', 'flora_broadleaf_b', 'flora_pine_jp_a', 'bush_a', 'bush_b', 'kiri_planter')), x + math.sin(a) * m, z + math.cos(a) * m, rr(0, T), rr(.55, .85), -.3)
        for j in range(150): a = rr(0, T); m = r * rr(.6, 1.05); koy(R.choice(('gc_reeds_a', 'gc_fern_a', 'gc_water_swamp_reeds', 'gc_moss_mound_a')), x + math.sin(a) * m, z + math.cos(a) * m, a, rr(.9, 1.7), -.05)
        for ad, a, m, b_ in (('ki_kucuk', .95, 22, .8), ('kiri_house_round', 4.4, 14, .85), ('kiri_water_tank', 3.2, 17, 1.)): p = (x + math.sin(a) * m, z + math.cos(a) * m); koy(ad, p[0], p[1], bak(p, c), b_, -.15)
        koy('kiri_net_rack', x + 26, z + 22, .8, .8, 3.); koy('kiri_net_rack', x + 18, z + 30, .5, .8, 3.)
        for a, ad, b_ in ((.75, 'kiri_fish_market', 1.1), (1.95, 'kiri_pier_walk', 1.), (4.6, 'rural_dock', 1.)): m = r + (7 if ad != 'rural_dock' else 4); koy(ad, x + math.sin(a) * m, z + math.cos(a) * m, a + (math.pi if ad != 'rural_dock' else 0.), b_, (0, su + (1.5 if ad != 'rural_dock' else 1.9)))
        for a in (.35, 1.2, 2.45, 3.9, 4.15): koy('kiri_harbor_boat', x + math.sin(a) * (r + 1), z + math.cos(a) * (r + 1), a, 1.25, (0, su + 1.5))
        koy('nami_lighthouse', 30212., 6766., 2.2, 1.35, (0, su + 1.6)); koy('nami_breakwater', 30246., 6768., .2, 1.2, (0, su + .4))
        # --- kaya igneleri: suda kumeler, kiyida seyrek
        KY = []
        for kx, kz, n, yay in ((30500, 6870, 5, 34), (30690, 6850, 6, 40), (30820, 6935, 4, 30), (30575, 6985, 4, 30), (30730, 6735, 5, 38), (30440, 6715, 4, 34), (30890, 6820, 4, 34), (30600, 6660, 5, 46), (30800, 7060, 5, 50), (30330, 6940, 4, 40), (30480, 7050, 5, 55), (30190, 6890, 3, 36), (30010, 6730, 3, 40), (29850, 6890, 3, 40)):
            for j in range(n):
                for _ in range(12):
                    a = rr(0, T); m = yay * R.random() ** .7; x, z = kx + math.sin(a) * m, kz + math.cos(a) * m; b_ = rr(.38, .95) if j else rr(.95, 1.35); d = float(s.YT.query((x, z))[0])
                    if d > 9 + 13 * b_ and not adada(x, z, 13 * b_ + 3) and all(math.hypot(x - p[0], z - p[1]) > 11 * (b_ + p[2]) for p in KY): KY.append((x, z, b_)); koy('rock_needle_karst_' + 'abc'[(j + int(kx)) % 3], x, z, rr(0, T), b_, -5. * b_); koy('talus_sea', x + rr(-9, 9) * b_, z + rr(-9, 9) * b_, rr(0, T), rr(.8, 1.4), -.3); break
        # --- mangrov adaciklari + kiyi saz / mangrov kusagi
        for px, pz, r, u in s.ADA[3:]:
            for j in range(max(2, int(r / 4))): a = rr(0, T); m = r * .8 * R.random() ** .5; koy(R.choice(('mangrove_a', 'mangrove_b')), px + math.sin(a) * m, pz + math.cos(a) * m, rr(0, T), rr(.7, 1.15), -.3)
            for j in range(14): a = rr(0, T); m = r * rr(.5, 1.25); koy(R.choice(('gc_water_swamp_reeds', 'gc_water_mangrove_seedlings', 'gc_reeds_a')), px + math.sin(a) * m, pz + math.cos(a) * m, a, rr(1., 2.), -.05)
        a, b, c_, d_ = s.R; n1 = n2 = 0; KK = [(p[0], p[1], 12 * p[2]) for p in KY] + [(p[0], p[1], p[2]) for p in s.ADA[:3]] + [(31004., 6966., 14.), (30212., 6766., 14.)]
        for _ in range(9000):
            x, z = rr(a, c_), rr(b, d_); d = dsk(x, z)
            if d < -4 or float(s.w(np.array(x), np.array(z))) < .05 or math.hypot(x - 32040, z - 7080) < 1010 or any(math.hypot(x - p[0], z - p[1]) < p[2] + 2 for p in KK) or s.YT.query((x, z))[0] < 7: continue
            f = float(fbm(np.array(x), np.array(z), 130, 413))
            if d < 12:
                if R.random() < .3: koy(R.choice(('mangrove_a', 'mangrove_b', 'reed_bed_strip', 'reed_bed_strip', 'willow_a')), x, z, rr(0, T), rr(.7, 1.15), -.35)
                else: koy(R.choice(('gc_water_swamp_reeds', 'gc_reeds_a', 'gc_reeds_b', 'talus_sea')), x, z, rr(0, T), rr(.9, 1.9), -.1)
            elif f > .47 and R.random() < (.4 if f < .55 else .62): koy(R.choice(('flora_pine_jp_a', 'flora_pine_jp_b', 'pine_coast_wind_a', 'pine_coast_wind_b', 'flora_broadleaf_b', 'flora_bambu_A', 'flora_bambu_B')) if d > 45 else R.choice(('willow_a', 'willow_b', 'mangrove_b', 'flora_broadleaf_b')), x, z, rr(0, T), rr(.8, 1.35), -.35); n1 += 1
            elif R.random() < .4: koy(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_moss_mound_a', 'gc_water_swamp_reeds', 'gc_mushrooms_a', 'talus_sea', 'flora_shrub_a')), x, z, rr(0, T), rr(1., 2.1), -.1); n2 += 1
        print('halic agac', n1, 'bitki', n2, 'igne', len(KY)); POI.append(dict(id='el_sis_liman', t='cay', x=30385., y=-6808., yaw=0., name='Sis Haliçi', country='water'))


ELR.append(P03())
