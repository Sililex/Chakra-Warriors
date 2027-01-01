# PARSEL 19 - AMEGAKURE GOLU (kullanici 2026-12-23: "sehirden dis dunyaya gecis cok keskin, yagmur gibi"). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# Kaynak: animede Amegakure genis bir golun ortasinda yukselen sanayi kuleleri; koye su ustundeki yollardan girilir (refs/koyler/amegakure.png).
# Giris (kullanici hedefi 2026-12-24, refs/places/ame/giris_hedef_solda.png): uc set yolu islak tas doseme (plan/blender/ame2/giris.py), kapi, tek sira telli direk;
# suda duran binalar yikik kule (Discord: "building standing in water should be tower ruins"). His: "tas rihtim, altinda kursuni su; sisin icinde yarisi suya batmis kuleler; karaya yalniz uc set yolu baglar". Koyun kendi zemini (R < ~690) aynen kalir.
class P19:
    ad = 'ame_golu'; lmk_id = 'ame_golu'; ulke = 'rain'; C = (-12460., 120.); GX_, GZ_ = 935., 925.; R = (C[0] - 1330, C[1] - 1300, C[0] + 1330, C[1] + 1300); SU = 3.55; ZE = 5.

    def yerel(s, x, z): return np.asarray(x, float) - s.C[0], np.asarray(z, float) - s.C[1]
    def ic(s, x, z): u, v = s.yerel(x, z); a = np.arctan2(v, u); return np.hypot(u, v) - (694 + 13 * np.sin(3 * a + .6) + 9 * np.sin(5 * a + 2.2) + 5 * np.sin(11 * a + 1.))   # rihtim cizgisine uzaklik (icerisi eksi)
    def rih(s, a): return 694 + 13 * math.sin(3 * a + .6) + 9 * math.sin(5 * a + 2.2) + 5 * math.sin(11 * a + 1.)
    def kiyi(s, x, z): u, v = s.yerel(x, z); a = np.arctan2(v, u); n = np.hypot(u / s.GX_, v / s.GZ_) * (1 + .1 * np.sin(a * 3 + s.C[0]) + .06 * np.sin(a * 5 + s.C[1])); return (n - .93) * min(s.GX_, s.GZ_)   # dis kiyi (oyundaki su yuzuyle ayni egri; + disari)
    def w(s, x, z): a, b, c, d = s.R; x, z = np.asarray(x, float), np.asarray(z, float); n = 60 * fbm(x, z, 170, 755); return ss(0, 130, np.minimum(np.minimum(x - a, c - x), np.minimum(z - b, d - z)) - n) * ss(-14, -4, s.ic(x, z))

    def set_(s, x, z):   # set yolunun ustu (yoksa -9): dunya yolu golu tas dolgu ustunde gecer; ortasinda su gecen aciklik (uzerinde kopru)
        x, z = np.asarray(x, float), np.asarray(z, float); d, i = s.YT.query(np.stack([x, z], -1).reshape(-1, 2)); d = d.reshape(x.shape); y = s.ZE - .02 - 2.5 * np.maximum(d - 4.6, 0); y = np.where(y > -8, np.maximum(y, -9.), -9.)
        for p, q, _ in s.ACIK: y = np.where((np.hypot(x - p, z - q) < 6.5), -9., y)
        return y

    def yer(s, x, z, h, rd):
        w = s.w(x, z); e = s.kiyi(x, z); d = s.SU + .75 + np.clip(e, 0, 70) * .03 + 1.2 * (fbm(x, z, 44, 761) - .5) * ss(4, 30, e); t = ss(30, 210, e); g = d * (1 - t) + np.maximum(h, s.SU + 1.2) * t
        dip = s.SU - 1.5 - 1.2 * ss(.42, .62, fbm(x, z, 90, 763)) + .5 * (fbm(x, z, 16, 765) - .5); m = ss(5, -14, e); g = g * (1 - m) + dip * m; return h * (1 - w) + g * w

    def ada(s, x, z):   # golde camur adaciklari (sazlik + olu agac)
        y = np.full(np.shape(x), -9.); n = 12 * (fbm(x, z, 30, 767) - .5) + 4 * (fbm(x, z, 11, 769) - .5)
        for a, r, q, h in s.ADA: y = np.maximum(y, (lambda m: np.where(m < q * 1.7, s.SU + h - (h + 1.8) * ss(q * .6, q * 1.3, m), -9.))(np.hypot(x - s.C[0] - r * math.cos(a), z - s.C[1] - r * math.sin(a)) + n))
        return y

    def son(s, x, z, h): w = s.w(x, z); i = s.ic(x, z); y = np.maximum(s.set_(x, z), s.ada(x, z)); h = np.where((w > .02) & (y > -8), np.maximum(h, y), h); return np.where(i < 1.5, s.ZE, h)   # koyun kendi zemini
    def kara(s, x, z): y = np.maximum(s.set_(x, z), s.ada(x, z)); return np.where(s.ic(x, z) < 0, 40., np.where(y > s.SU + .3, 2 + (y - s.SU) * 6, -99.))

    def maske(s, x, z, orm, top, rd, su):
        i = s.ic(x, z); e = s.kiyi(x, z); w = (s.w(x, z) > .3) | (i < 0); o = .55 * ss(.43, .56, fbm(x, z, 80, 771)) * ss(10, 70, e); t = .14 + .34 * ss(.46, .6, fbm(x, z, 30, 773)); t = np.where(np.abs(e) < 18, .5, t); t = np.where(s.set_(x, z) > s.SU, .75, t)
        yl = s.YT.query(np.stack([np.asarray(x, float), np.asarray(z, float)], -1).reshape(-1, 2))[0].reshape(np.shape(x)) < 9.   # set yolu + kapi sokagi: koyun kendi kiyi seridinde de ot cikmaz (2026-12-25)
        return np.where(i < 12, 0., np.where(w, o, orm)), np.where(yl, .85, np.where(i < 0, top, np.where(w, t, top)))

    def __init__(s):
        R = random.Random(1919); s.ACIK = []; s.ADA = [(R.uniform(0, math.tau), R.uniform(765, 830), R.uniform(12, 24), R.uniform(.5, 1.1)) for _ in range(17)]
        # koyun kapi sokaklari (sehir_ame.py ile ayni egri) dunya yolunun ucuna kadar: set yolu bunlarin altindan da gecer
        G = []
        for g in (82., 355.8, 181.7):
            a = math.radians(g); G += [(s.C[0] + math.sin(a) * r + 9 * math.sin(r / 70) * math.cos(a), s.C[1] - 40 * (1 - r / 800) - math.cos(a) * r + 9 * math.sin(r / 70) * math.sin(a)) for r in range(640, 801, 6)]
        yk_ = np.hypot(YA[:, 0] - s.C[0], YA[:, 1] - s.C[1]) < 1500; s.YP_ = np.vstack([YA[yk_], np.array(G)]); s.YT = cKDTree(s.YP_)
        # set yollari: kapi sokaginin ucundan dis kiyiya, yumusatilmis tek cizgi; 7,9 m'de bir tas parca, ortadaki kemerli (altindan su gecer)
        ya = ANA[0] if 'ANA' in globals() else YA; yr = np.hypot(ya[:, 0] - s.C[0], ya[:, 1] - s.C[1]); s.SET = []; ek = []
        for g in (82., 355.8, 181.7):
            a = math.radians(g); P = [(s.C[0] + math.sin(a) * r + 9 * math.sin(r / 70) * math.cos(a), s.C[1] - 40 * (1 - r / 800) - math.cos(a) * r + 9 * math.sin(r / 70) * math.sin(a)) for r in range(540, 801, 5)]
            while True:
                x, z = P[-1]; r = math.hypot(x - s.C[0], z - s.C[1]); d = np.hypot(ya[:, 0] - x, ya[:, 1] - z); m = np.flatnonzero((d < 45) & (yr > r + 1.))
                if r > 1120 or not len(m): break
                b = m[np.argmin(d[m])]; P.append((float(ya[b, 0]), float(ya[b, 1])))
            P = np.array(P); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.arange(0, L[-1], 1.); Q = np.stack([np.interp(t, L, P[:, k]) for k in (0, 1)], 1)
            Q = np.stack([nd.gaussian_filter1d(Q[:, k], 9, mode='nearest') for k in (0, 1)], 1); ek.append(Q); T_ = np.gradient(Q, axis=0); T_ /= np.hypot(*T_.T)[:, None]
            ic, ky = s.ic(Q[:, 0], Q[:, 1]), s.kiyi(Q[:, 0], Q[:, 1]); ur = np.hypot(Q[:, 0] - s.C[0], Q[:, 1] - s.C[1]); i0 = int(min(np.flatnonzero(ic > 4.)[0], np.flatnonzero(ur > (660. if 180 < g < 190 else 684.))[0])); i1 = int(np.flatnonzero(ky < 8.)[-1]); M = np.arange(i0, i1, 7.9); k = len(M) // 2
            nokta = lambda q: (float(np.interp(q, t, Q[:, 0])), float(np.interp(q, t, Q[:, 1])), math.atan2(np.interp(q, t, T_[:, 0]), np.interp(q, t, T_[:, 1])))
            D = [nokta(q) for q in M]; s.ACIK.append(D[k]); kp = int(np.argmin(np.abs(np.interp(M, t, ic) - 58.))); s.SET.append((D, k, kp, Q, T_, i0, i1, 8.1 if 180 < g < 190 else 6.5, ur)); print('ame set', g, 'parca', len(D), 'boy', i1 - i0, 'yol sonu r', round(float(np.hypot(*(Q[-1] - np.array(s.C))))), flush=True)
        s.YP_ = np.vstack([s.YP_] + ek); s.YT = cKDTree(s.YP_)
        s.ADA = [q for q in s.ADA if s.YT.query((s.C[0] + q[1] * math.cos(q[0]), s.C[1] + q[1] * math.sin(q[0])))[0] > q[2] * 1.7 + 26]   # adacik yola yapismasin (sogut kapiyi kapatiyordu)

    def kur(s):
        R = random.Random(1920); rr = lambda a, b: R.uniform(a, b); T = math.tau; cx, cz = s.C; su = s.SU; say = {}
        def k(ad, u, v, yaw=None, sc=1., dz=-.08): koy(ad, cx + u, cz + v, rr(0, T) if yaw is None else yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        GOL.append((cx, cz, su, s.GX_, s.GZ_)); yolda = lambda u, v, m: s.YT.query((cx + u, cz + v))[0] < m
        for i in range(10): a = i * T / 10 + .2; SIS.append([cx + math.cos(a) * 860, cz + math.sin(a) * 860, su + .8, 330, 300, 1])
        # rihtim: koyun kendi kanal kenari parcasi (8 m; suya bakan yuzu +z), yol agzinda acik
        A = np.linspace(0, T, 6000); P = np.array([(s.rih(a) * math.cos(a), s.rih(a) * math.sin(a)) for a in A]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; N = int(L[-1] / 7.9)
        for i in range(N):
            l = (i + .5) * L[-1] / N; u, v = np.interp(l, L, P[:, 0]), np.interp(l, L, P[:, 1]); tu, tv = np.interp(min(l + 3, L[-1]), L, P[:, 0]) - np.interp(max(l - 3, 0), L, P[:, 0]), np.interp(min(l + 3, L[-1]), L, P[:, 1]) - np.interp(max(l - 3, 0), L, P[:, 1]); q = math.hypot(u, v)
            if yolda(u, v, 12): continue
            k('ame_canal_edge', u, v, math.atan2(s.YON * u / q, s.YON * v / q) + 0 * math.atan2(tu, tv), 1.02, (0, s.ZE + .02))
            if i % 6 == 0: k('ame_lamp', u * (1 - 3.4 / q), v * (1 - 3.4 / q), math.atan2(u, v), 1.15, (0, s.ZE))
            if i % 41 == 7: k('ame_giant_pipe_outlet', u * (1 - 6 / q), v * (1 - 6 / q), math.atan2(-v, u), .8, (0, s.ZE - .6))   # golle beslenen dev tahliye borulari
        # tas set yollari + kapi + sagda telli direkler (tam 24 m kiris), solda fenerler
        ust = (0, s.ZE + .06)
        for D, ko, kp, Q, T_, i0, i1, hw_, ur in s.SET:
            for i, (x, z, ya) in enumerate(D): k('am_set_kemer' if i == ko else 'am_set', x - cx, z - cz, ya, 1., ust)
            x, z, ya = D[kp]; k('am_giris', x - cx, z - cz, ya, 1., ust)   # on yuz (gelenlere bakan) disari
            S_ = Q + np.stack([-T_[:, 1], T_[:, 0]], 1) * -(5.55 + (hw_ - .7 - 5.55) * ss(690, 660, ur))[:, None]; j = int(np.flatnonzero(ur > 562.)[0]); dz_ = [S_[j]]   # hat sehrin icinden baslar (tester: teller sehre gitmiyor)
            while True:
                q = np.flatnonzero(np.hypot(*(S_[j:i1] - S_[j]).T) >= 24.)
                if not len(q): break
                n = j + int(q[0]); a_, b_ = S_[n - 1], S_[n]; da, db = np.hypot(*(a_ - dz_[-1])), np.hypot(*(b_ - dz_[-1])); dz_.append(a_ + (b_ - a_) * np.clip((24. - da) / max(db - da, 1e-6), 0, 1)); j = n
            for n in range(len(dz_)):
                p = dz_[n]; o = dz_[n + 1] - p if n + 1 < len(dz_) else p - dz_[n - 1]; k('am_direk' if n + 1 < len(dz_) else 'am_direk_son', p[0] - cx, p[1] - cz, math.atan2(o[0], o[1]), 1., ust)
            for i in range(1, len(D), 3):
                if abs(i - kp) < 2: continue
                x, z, ya = D[i]; tx, tz = math.sin(ya), math.cos(ya); k('ame_lamp', x - tz * 5.55 - cx, z + tx * 5.55 - cz, math.atan2(tz, -tx), 1.15, ust)
        # golde batik yikik kuleler: eski sanayi mahallesi su altinda kalmis
        YK = []; t = 0
        while len(YK) < 26 and t < 900:
            t += 1; a = rr(0, T); r = rr(722, 868); u, v = r * math.cos(a), r * math.sin(a)
            if yolda(u, v, 34) or s.ic(cx + u, cz + v) < 20 or s.kiyi(cx + u, cz + v) > -16 or any(math.hypot(u - p, v - q) < 38 for p, q in YK): continue
            YK.append((u, v)); k(R.choice(('am_kule_a_yikik_0', 'am_kule_b_yikik_0', 'am_kule_c_yikik_0', 'am_kule_d_yikik_0', 'am_kule_b_yikik_0', 'am_depo_yikik_0')), u, v, None, rr(.95, 1.2), (0, su - rr(1.6, 5.5)))
        # golun ici: su tanklari, kirik borular, sazlik, olu agac; hepsi yoldan uzak
        def dagit(L, n, r0, r1, a0, a1, dz, m=16):
            t = 0
            while t < n: a = rr(0, T); r = rr(r0, r1); u, v = r * math.cos(a), r * math.sin(a); t += 1; yolda(u, v, m) or s.kiyi(cx + u, cz + v) > -14 or k(R.choice(L), u, v, None, rr(a0, a1), dz)
        dagit(('ame_giant_pipe_straight', 'ame_giant_pipe_elbow'), 20, 715, 860, 1., 1.3, (0, su - .4)); dagit(('ame_water_tank',), 16, 708, 770, 1.2, 1.7, (0, su - .6)); dagit(('dead_tree_ame_a', 'dead_tree_ame_b', 'dead_tree_ame_c'), 80, 760, 960, .8, 1.3, -.4, 12)
        for a, r, q, h in s.ADA:
            u, v = r * math.cos(a), r * math.sin(a)
            for i in range(7): t = i * T / 7 + rr(-.3, .3); k('reed_bed_strip', u + math.cos(t) * q * .95, v + math.sin(t) * q * .95, None, rr(.8, 1.1), -.3)
            for i in range(3): t = rr(0, T); k(R.choice(('dead_tree_ame_a', 'dead_tree_ame_c', 'willow_b')), u + math.cos(t) * q * .4, v + math.sin(t) * q * .4, None, rr(.8, 1.2), -.2)
        # dis kiyi: sazlik kusagi + sogut kumeleri + balikci iskeleleri
        for i in range(330):
            a = i * T / 330 + rr(-.006, .006); n = 1 + .1 * math.sin(a * 3 + cx) + .06 * math.sin(a * 5 + cz); f = .93 / (n * math.hypot(math.cos(a) / s.GX_, math.sin(a) / s.GZ_)); u, v = f * math.cos(a), f * math.sin(a)
            if yolda(u, v, 13): continue
            if fbm(np.array(u), np.array(v), 90, 777) > .45: k('reed_bed_strip', u * (1 - rr(-2, 5) / f), v * (1 - rr(-2, 5) / f), None, rr(.8, 1.15), -.3)
            elif i % 3 == 0: k(R.choice(('willow_b', 'willow_a', 'dead_tree_ame_b')), u * (1 + rr(8, 26) / f), v * (1 + rr(8, 26) / f), None, rr(.85, 1.2), -.25)
            if i % 47 == 11: k('rural_dock', u * (1 - 4 / f), v * (1 - 4 / f), math.atan2(-u, -v), .9, (0, su + .4))
        print('ame golu', len(s.ACIK), 'set yolu', say, flush=True)
    YON = 1.; KYON = math.pi / 2; KBOY = 1.


ELR.append(P19())
