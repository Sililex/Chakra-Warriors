
# PARSEL 2 - RUZGAR KANYONU (Suna'nin kuzeydogu kapisi). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# Ana fikir: Suna'ya kizil kanyondan girilir; duvar ustunde nobet kuleleri + asma kopru; cikista yol ayriminda han / karakol; yan duvardaki yariktan gizli sarnic; batida kumun yuttugu eski karakol
class P02:
    ad = 'ruzgar_kanyonu'; R = (-17420., 10880., -15800., 12180.); A, BB = np.array([-16090., 11140.]), np.array([-16560., 11600.]); YUK = 46.; YAR = 20.   # kanyonun iki agzi, duvar boyu, yarigin kanyon boyunca yeri
    KAV = (-16690., 11728.); HAR = (-17085., 11400.)

    def __init__(s):
        d = s.BB - s.A; s.L = float(np.hypot(*d)); s.t = d / s.L; s.n = np.array([-s.t[1], s.t[0]]); s.M = (s.A + s.BB) / 2; c = s.M + s.t * s.YAR; s.SAR = c - s.n * 128.   # sarnic: duvarin 128 m icinde (kuzeybati yani)

    def w(s, x, z): a, b, c, d = s.R; return ss(0, 130, x - a) * ss(0, 130, c - x) * ss(0, 130, d - z) * ss(0, 130, z - b)

    def st(s, x, z): return (x - s.M[0]) * s.t[0] + (z - s.M[1]) * s.t[1], (x - s.M[0]) * s.n[0] + (z - s.M[1]) * s.n[1]

    def gen(s, u): return np.clip(21 + 34 * (fbm(u, u * 0 + 3., 95, 301) - .5), 13, 34)   # kanyon tabaninin yari genisligi

    def yer(s, x, z, h, rd):
        w = s.w(x, z); i = AG.query(np.stack([x, z], -1).reshape(-1, 2))[1].reshape(x.shape); hy = YAH[i]; u, v = s.st(x, z)
        # kumul denizi: uzun sirtli kumullar (ruzgar kuzeybatidan), yol boyunca alcalir
        xa = x * .82 + z * .57 + 70 * fbm(x, z, 420, 303); za = -x * .57 + z * .82; k = 1 - abs(2 * vn(xa / 210., za / 520., 305) - 1); d = 17 * k ** 2.2 + 2.2 * (1 - abs(2 * vn(xa / 44., za / 130., 307) - 1)) ** 2
        t = ss(14, 120, rd) * w; h = h * (1 - t) + (bil(H, x, z) - 4 + d) * t
        # kanyon duvari: yolun iki yaninda dik, arkada kumula iner
        a = ss(-s.L / 2 - 40, -s.L / 2 + 25, u + 14 * (fbm(x, z, 40, 309) - .5)) * ss(s.L / 2 + 40, s.L / 2 - 25, u + 14 * (fbm(x, z, 40, 311) - .5)); g = s.gen(u); r2 = rd + 5 * (fbm(x, z, 34, 313) - .5)
        e = (s.YUK + 9 * (fbm(x, z, 90, 315) - .5) + 16 * ss(.5, .62, fbm(x, z, 120, 317)) * ss(50, 62, rd)) * ss(g + 15, g + 24, r2) * ss(290, 130, np.abs(v)) * a
        c = np.abs(u - s.YAR + 5 * np.sin(v * .07)); m = ss(6.5, 11, c) + (v > -10) * 1. + (v < -s.gen(u) - 106) * 1.; q = np.hypot(x - s.SAR[0], z - s.SAR[1]); e = e * np.clip(m, 0, 1) * ss(26, 36, q + 5 * (fbm(x, z, 18, 319) - .5))   # dar yarik + sarnic cukuru
        tb = h * (1 - a * w * (np.abs(v) < 300) * ss(300, 200, np.abs(v))) + hy * a * w * ss(300, 200, np.abs(v)); h = np.where(rd > 9, tb + e * w, h)
        for (px, pz), r, y in ((s.KAV, 62, 0.), (s.HAR, 66, -3.)):   # yol ayrimi duzlugu; eski karakolun cukuru
            q = np.hypot(x - px, z - pz); yy = float(YAH[int(AG.query((px, pz))[1])]) if y == 0 else float(bil(H, np.array([px]), np.array([pz]))[0]) + y; m = (1 - ss(r, r + 70, q + 12 * (fbm(x, z, 40, 321) - .5))) * w * ss(8, 22, rd); h = h * (1 - m) + (yy + (2.6 * k if y else 0)) * m
        return h

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z) > .02; u, v = s.st(x, z); o = .44 * ss(.5, .6, fbm(x, z, 130, 323)); t = np.maximum(.11, .7 * (1 - ss(30, 58, np.hypot(x - s.KAV[0], z - s.KAV[1]) + 8 * (fbm(x, z, 20, 325) - .5)))); t = np.maximum(t, .6 * (np.abs(u - s.YAR + 5 * np.sin(v * .07)) < 4) * (v < 0) * (v > -126))
        return np.where(w, o, orm), np.where(w, t, top)

    def kur(s):
        R = random.Random(202); rr = lambda a, b: R.uniform(a, b); T = math.tau; yl = lambda p: int(AG.query((p[0], p[1]))[1]); P = lambda u, v: s.M + s.t * u + s.n * v; hy = lambda p: float(YAH[yl(p)]); bak = lambda p, q: math.atan2(q[0] - p[0], q[1] - p[1])
        yan = {}
        for k in (-1, 1):   # kanyon duvarlari: kizil kaya yuzleri
            u = -s.L / 2 + 34; j = 0
            while u < s.L / 2 - 26:
                c = P(u, 0); i = yl(c); m = YAT[i]; nn = np.array([-m[1], m[0]]); nn = nn if nn @ s.n > 0 else -nn; g = float(s.gen(np.array(u))); p = YA[i] + nn * k * (g + 8 + rr(-1, 2)); b_ = rr(.6, .68)
                if not (k < 0 and abs(u - s.YAR) < 24) and AG.query(p)[0] > g + 4: koy('cliff_canyon_red_' + 'abc'[(j * 2 + (k > 0)) % 3], p[0], p[1], bak(p, YA[i]) + rr(-.1, .1), b_, (0, hy(p) - 2.5 - 2 * R.random())); yan.setdefault(k, []).append((p, YA[i].copy()))
                if R.random() < .6: q = YA[i] + nn * k * (g + rr(0, 2)); koy('talus_canyon', q[0], q[1], rr(0, T), rr(.7, 1.4), -.3)
                u += 24.; j += 1
        for e in (-1, 1):   # agiz koseleri: duvar disari doner, modelin kesik yani gorunmez
            for k in (-1, 1):
                u = e * (s.L / 2 - 24); g = float(s.gen(np.array(u)))
                for o, c, b_ in ((9., .75, .62), (27., 1.35, .52), (46., 1.5, .4)):
                    i = yl(P(u, 0)); m = YAT[i]; nn = np.array([-m[1], m[0]]); nn = nn if nn @ s.n > 0 else -nn; p = YA[i] + nn * k * (g + o) - s.t * e * (o * .12); f = -nn * k * math.cos(c) + s.t * e * math.sin(c); koy('cliff_canyon_red_' + 'bca'[int(o) % 3], p[0], p[1], math.atan2(f[0], f[1]), b_, (0, hy(p) - 3.))
        for k in (-1, 1):   # yarigin agzini cerceveleyen iki yuz
            p = P(s.YAR + k * 22, -s.gen(np.array(s.YAR)) - 9); koy('cliff_canyon_red_b', p[0], p[1], bak(p, P(s.YAR + k * 22, 0)), .5, (0, hy(p) - 3))
        for e in (-1, 1):   # iki agizda nobetci gibi kaya kuleleri
            for k in (-1, 1):
                for o, b_ in ((38, 1.25), (64, .85), (88, .55)): p = P(e * (s.L / 2 + 14 + (o - 38) * .5), k * o); AG.query(p)[0] > 27 and koy('s2_kaya_' + 'abc'[(o // 13) % 3], p[0], p[1], rr(0, T), b_, -3.)
        for u, k in ((-150., -1), (-150., 1), (130., 1)):   # nobet kuleleri
            p = P(u, k * 52); koy('s2_gozcu', p[0], p[1], bak(p, P(u, 0)), .42, -.4)
            for a in (.8, 2.4, 4.): koy('s2_sancak_yol', p[0] + math.sin(a) * 7, p[1] + math.cos(a) * 7, a, 1.1)
        i = yl(P(-118, 0)); m = YAT[i]; nn = np.array([-m[1], m[0]]); koy('bridge_rope_suspension', YA[i][0], YA[i][1], math.atan2(-nn[1], nn[0]), 1.3, (0, float(YAH[i]) + s.YUK + .6))
        for j, d in enumerate(np.arange(-s.L / 2 - 210, s.L / 2 + 330, 34.)):   # yol boyu sancak ve fener
            i = yl(P(d, 0)); m = YAT[i]; k = 1 if j % 2 else -1; p = YA[i] + np.array([-m[1], m[0]]) * k * 8.6
            if AG.query(p)[0] > 8: koy('s2_sancak_yol' if j % 3 else 'stone_toro', p[0], p[1], math.atan2(m[0], m[1]), 1.1)
        # --- gizli sarnic
        x, z = s.SAR; y = hy(s.SAR); GOL.append((x, z, y - 1.2, 13., 10.)); koy('s2_esya_kuyu', x + 17, z - 6, 1.2, 1.2); koy('s2_kubbe_ev', x - 20, z - 14, bak((x - 20, z - 14), (x, z)), .75, -.3); koy('s2_esya_kupler', x + 15, z + 8, .3); koy('stone_toro', x + 12, z - 14, 0); koy('s2_esya_golgelik', x - 4, z + 17, 2.8, 1.3)
        for j in range(9): a = j * T / 9 + rr(-.2, .2); m = rr(15, 21); koy(('date_palm_a', 'palm_oasis_a', 'palm_oasis_b')[j % 3], x + math.sin(a) * m, z + math.cos(a) * m, rr(0, T), rr(.55, .85), -.4)
        for j in range(46): a = rr(0, T); m = rr(11, 20); koy(R.choice(('gc_wind_oasis_grass', 'gc_wind_succulent_a', 'gc_wind_shrub_a')), x + math.sin(a) * m, z + math.cos(a) * m, a, rr(1., 2.), -.05)
        # --- yol ayrimi: han, karakol, golgelik altinda tezgahlar
        cx, cz = s.KAV; c = np.array(s.KAV)
        for ad, a, m, b_ in (('s2_han', .55, 27, 1.1), ('s2_karakol', 2.0, 27, 1.1), ('s2_lokanta', 1.25, 29, 1.), ('s2_kubbe_ev', 5.3, 29, .95), ('s2_duz_kule', 4.6, 31, 1.), ('s2_borulu', .95, 50, 1.), ('s2_kerpic_a', 1.6, 48, 1.1), ('s2_kerpic_b', .2, 47, 1.1), ('s2_omuzlu', 4.95, 52, 1.), ('s2_kubbe_kule', 2.35, 51, 1.), ('s2_kerpic_c', 4.2, 49, 1.1), ('s2_ikiz_kubbe', 5.7, 52, .95)):
            p = c + m * np.array([math.sin(a), math.cos(a)])
            for _ in range(8):
                if AG.query(p)[0] > 21: break
                p = p + (p - c) / np.hypot(*(p - c)) * 5
            koy(ad, p[0], p[1], bak(p, c), b_, -.2)
        for a, m in ((.9, 17), (1.62, 17), (4.95, 18), (5.65, 19), (2.4, 18)):
            p = c + m * np.array([math.sin(a), math.cos(a)])
            if AG.query(p)[0] < 12: p = p + (p - c) * .5
            koy('s2_golge_yol', p[0], p[1], bak(p, c), 1.05)
            for ad, o in (('s2_esya_tezgah', -2.6), ('s2_esya_baharat', .4), ('s2_esya_kupler', 3.)): koy(ad, p[0] + math.cos(bak(p, c)) * o, p[1] - math.sin(bak(p, c)) * o, bak(p, c), 1.1)
        for ad, dx, dz in (('npc_st_water_desert', -22, 20), ('s2_esya_araba', -30, 6), ('s2_esya_araba', -33, 11), ('s2_esya_kuyu', 14, -30), ('s2_esya_sandik', -27, 14), ('stone_toro', 13, 17), ('stone_toro', -15, -17), ('s2_esya_bank', 18, -24)):
            AG.query((cx + dx, cz + dz))[0] > 8 and koy(ad, cx + dx, cz + dz, rr(0, T), 1.1)
        # --- kumun yuttugu karakol: kirik evler yari gomulu
        x, z = s.HAR; YK = sorted({a for a in OLC if a.startswith('s2_') and 'yikik' in a and any(t in a for t in ('gozcu', 'karakol', 'duz_kule', 'kerpic', 'kubbe_ev', 'dar_ev', 'omuzlu', 'ince_kule', 'talim'))}); print('yikik suna', len(YK))
        if YK:
            for j in range(13):
                a = j * 2.4; m = 10 + 4.1 * j; ad = YK[(j * 5) % len(YK)]; koy(ad, x + math.sin(a) * m, z + math.cos(a) * m, a + rr(-.6, .6), rr(.95, 1.15), -rr(1.2, 3.6))
        for j in range(16): a = rr(0, T); m = rr(8, 70); koy(R.choice(('s2_kaya_c', 'talus_canyon', 's2_esya_kupler', 's2_sancak_yol')), x + math.sin(a) * m, z + math.cos(a) * m, a, rr(.3, .5) if j % 4 == 0 else rr(.8, 1.2), -.6)
        koy('oz_iskelet', x + 96, z + 60, .7, 1., -1.2)
        # --- palmiye kumeleri: yalniz suyun / golgenin oldugu cukurlarda
        for px, pz, n_, r_ in ((cx + 62, cz + 26, 7, 17), (cx - 50, cz - 44, 5, 12), (s.HAR[0] - 78, s.HAR[1] + 34, 6, 15), (-15985., 11255., 6, 14), (-17230., 11960., 8, 20), (-16230., 11960., 5, 13), (-16960., 11080., 5, 14)):
            for j in range(n_): a = rr(0, T); m = r_ * R.random() ** .6; AG.query((px + math.sin(a) * m, pz + math.cos(a) * m))[0] > 12 and koy(R.choice(('date_palm_a', 'palm_oasis_a', 'palm_oasis_b')), px + math.sin(a) * m, pz + math.cos(a) * m, rr(0, T), rr(.6, 1.05), -.4)
            for j in range(n_ * 4): a = rr(0, T); m = r_ * 1.3 * R.random() ** .5; koy(R.choice(('gc_wind_oasis_grass', 'gc_wind_shrub_a', 'gc_grass_dry_a')), px + math.sin(a) * m, pz + math.cos(a) * m, a, rr(1.2, 2.4), -.05)
        # --- kumul denizi: tek tuk kuru agac, kaya, corak bitki (yola yakin yerde sik)
        a, b, c_, d = s.R; say = 0
        for _ in range(5200):
            x, z = rr(a, c_), rr(b, d); rd = AG.query((x, z))[0]; u, v = s.st(x, z)
            if rd < 10 or float(s.w(np.array(x), np.array(z))) < .05 or (abs(u) < s.L / 2 + 20 and abs(v) < 40): continue
            q = float(fbm(np.array(x), np.array(z), 120, 331)) - min(rd, 500) / 2600.
            if q > .47: koy(R.choice(('gc_wind_shrub_a', 'gc_wind_shrub_b', 'gc_wind_tumble_twigs', 'gc_wind_succulent_a', 'gc_wind_succulent_b', 'gc_grass_dry_a', 'gc_wind_bones')), x, z, rr(0, T), rr(1., 2.3), -.05); say += 1
            elif q > .455 and R.random() < .4: koy(R.choice(('dead_tree_ame_b', 's2_kaya_c', 's2_kaya_b', 'talus_canyon')), x, z, rr(0, T), rr(.35, .8), -.8)
        print('kanyon bitki', say); POI.append(dict(id='el_kanyon_han', t='cay', x=cx + 18., y=-(cz + 14.), yaw=90., name='Rüzgâr Kanyonu', country='wind'))


ELR.append(P02())
