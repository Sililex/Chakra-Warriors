# PARSEL 17 - OLUM UCURUMLARI (Kumo'nun Chunin sinavi 2. asama alani). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# Kaynak: Valley of Clouds and Lightning (refs/sinav/Valley_of_Clouds_and_Lightning.PNG): sudan ve buluttan yukselen tepesi duz kaya sutunlari. Ortadaki en genis sutunda sinav kulesi, sutundan sutuna halat kopru.
# His: "altin bulut, ustun simsek; her kopru bir kapan: gecerken gorunursun, gecmezsen ziplayacaksin".
class P17:
    ad = 'olum_ucurumlari'; lmk_id = 'sinav_kumo'; ulke = 'lightning'; C = (24440., -17840.); RX, RZ = 448., 436.; R = (C[0] - 640, C[1] - 620, C[0] + 640, C[1] + 620); SU, TP = 60., 140.
    KAMP = [(-206, -232, 40), (18, -330, 38), (246, -196, 42), (322, 40, 38), (218, 268, 44), (-40, 356, 36), (-262, 214, 42)]   # koprulerin vardigi genis sutunlar
    KAPI = (-466., -30.)

    def __init__(s):
        R = random.Random(1717); s.SUT = [(0., 34., 90., s.TP)]; s.KOP = []; m0 = np.array([0., 34.])
        for i, (a, b, r) in enumerate(s.KAMP):   # orta sutun -> ara sutun -> kamp sutunu; aciklik ~ 48 m (halat kopru)
            q = np.array([a, b], float); d = float(np.hypot(*(q - m0))); y = (q - m0) / d; ara = max(13., (d - 90 - r - 2 * 48.) / 2); o = 90 + 48. + ara; o = o if d - r - o - ara > 20 else (90 + d - r) / 2; s.SUT += [(*(m0 + y * o), ara, s.TP), (a, b, float(r), s.TP)]; s.KOP += [(m0, 90., m0 + y * o, ara), (m0 + y * o, ara, q, float(r))]
        k = np.array(s.KAPI); d = float(np.hypot(*(k - m0))); y = (k - m0) / d; r = (d - 90 - 3 * 48.) / 4; o1, o2 = 90 + 48 + r, 90 + 48 * 2 + 3 * r; s.SUT += [(*(m0 + y * o1), r, s.TP), (*(m0 + y * o2), r, s.TP)]; s.KOP += [(m0, 90., m0 + y * o1, r), (m0 + y * o1, r, m0 + y * o2, r), (m0 + y * o2, r, k, 0.)]
        for _ in range(4000):   # koprusuz yalniz sutunlar: alcaktan yuksege, atlanarak cikilir
            if len(s.SUT) > 44: break
            a, b, r = R.uniform(-420, 420), R.uniform(-410, 410), R.uniform(8, 21)
            if (a / 415) ** 2 + (b / 400) ** 2 < 1 and all(math.hypot(a - p, b - q) > r + t + 17 for p, q, t, _ in s.SUT) and all(s._uz(a, b, k) > r + 9 for k in s.KOP): s.SUT.append((a, b, r, R.choice((104., 112., 118., 126., 133., 147., 156., 166.)) + R.uniform(-3, 3)))
        s.ST = cKDTree(np.array([(a, b) for a, b, _, _ in s.SUT]))

    @staticmethod
    def _uz(a, b, k): p, _, q, _ = k; d = q - p; t = min(1., max(0., float(((a - p[0]) * d[0] + (b - p[1]) * d[1]) / (d @ d)))); return math.hypot(a - p[0] - d[0] * t, b - p[1] - d[1] * t)
    def yerel(s, x, z): return np.asarray(x, float) - s.C[0], np.asarray(z, float) - s.C[1]
    def kiyi(s, x, z): u, v = s.yerel(x, z); return (np.hypot(u / s.RX, v / s.RZ) - 1) * 440. + (30 * (fbm(x, z, 88, 701) - .5) + 12 * (fbm(x, z, 26, 703) - .5)) * ss(20, 90, np.hypot(u - s.KAPI[0], v - s.KAPI[1]))
    def w(s, x, z): a, b, c, d = s.R; x, z = np.asarray(x, float), np.asarray(z, float); n = 70 * fbm(x, z, 150, 705); return ss(0, 100, np.minimum(np.minimum(x - a, c - x), np.minimum(z - b, d - z)) - n)

    def kenar(s, x, z, h):   # vadiyi ceviren kaya halka: ici dik, disi 150 m'de dogal araziye iner
        u, v = s.yerel(x, z); e = s.kiyi(x, z); hb = np.maximum(h, s.SU + 8); e2 = e + 60 * (fbm(x, z, 110, 729) - .5); q = np.hypot(u - s.KAPI[0], v - s.KAPI[1]); y = hb + np.maximum(0, 128. + 26 * (fbm(x, z, 130, 707) - .4) - hb) * ss(165, 40, e2) + 5 * (fbm(x, z, 30, 709) - .5); y = y * ss(34, 88, q) + s.TP * (1 - ss(34, 88, q)); r = .3 * ss(-26, -17, e) + .28 * ss(-12, -5, e) + .42 * ss(0, 8, e); return e, s.SU - 3 + (y - s.SU + 3) * r

    def sutun(s, x, z):
        u, v = s.yerel(x, z); y = np.full(np.shape(u), -99.); n = 10 * (fbm(x, z, 24, 711) - .5) + 4 * (fbm(x, z, 9, 713) - .5)
        for i, (a, b, r, t) in enumerate(s.SUT):
            q = np.hypot(u - a, v - b); i_ = q < r + 40
            if not np.any(i_): continue
            q = q + n * (.9 if r > 24 else .55); k = .3 * ss(r + 15, r + 9, q) + .3 * ss(r + 9.5, r + 4.5, q) + .4 * ss(r + 4., r - 1.5, q); y = np.where(i_, np.maximum(y, s.SU - 4 + (t - s.SU + 4 + (1.2 * (fbm(x, z, 15, 715) - .5) if i else 0.)) * k), y)
        # kopru basi (2026-12-30): sutunun dalgali kenari tabliyenin basladigi yerden 2-6 m geride kaliyordu, kopru havada bitiyordu; her uca kopru boyunca tabliyeye kadar uzanan duz kaya cikintisi
        for p, r0, q, r1 in s.KOP:
            for c, r, o in ((p, r0, q), (q, r1, p)):
                if r <= 0: continue
                g = (o - c) / float(np.hypot(*(o - c))); du, dv = u - c[0], v - c[1]; b = du * g[0] + dv * g[1]; e = np.abs(dv * g[0] - du * g[1]); i_ = (b > r - 14) & (b < r + 11) & (e < 10)   # arazi izgarasi 4 m: cikinti tabliyenin altinda bir izgara boyu daha surer, tabliyenin sarkmasiyla (egim .27) birlikte alcalir
                if np.any(i_): k = ss(r + 10.5, r + 6., b) * ss(8.5, 4.5, e); t = s.TP - np.where(b > r + .4, .12 + .29 * (b - r - .4), 0.); y = np.where(i_ & (k > 0), np.maximum(y, s.SU - 4 + (t - s.SU + 4) * k), y)
        return y

    def yer(s, x, z, h, rd):   # golun kiyi kurali burada istenmiyor: hazir yer sekli saklanir, son() geri koyar
        w = s.w(x, z); e, k = s.kenar(x, z, h); g = h * (1 - w) + np.where(e < -26, s.SU - 5 + 2 * fbm(x, z, 40, 717), k) * w; y = s.sutun(x, z); g = np.where(y > s.SU - 3.5, np.maximum(g, y), g); s.SAK = (x.copy(), z.copy(), g); return g

    def son(s, x, z, h):
        k = getattr(s, 'SAK', None)
        return np.where(s.w(x, z) > .02, k[2], h) if k and k[0].shape == np.shape(x) and k[0].flat[0] == np.asarray(x).flat[0] and k[1].flat[0] == np.asarray(z).flat[0] else h
    def kara(s, x, z): return np.where((s.w(x, z) > .02) & ((s.sutun(x, z) > s.SU + 2) | (s.kiyi(x, z) > -20)), 40., -99.)

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z) > .3; u, v = s.yerel(x, z); e = s.kiyi(x, z); o = .46 * ss(.5, .62, fbm(x, z, 70, 719)) * ss(22, 60, e); t = np.full(np.shape(u), .13); t = np.maximum(t, .6 * ss(54, 34, np.hypot(u, v - 58) + 8 * (fbm(x, z, 14, 721) - .5))); t = np.maximum(t, .6 * ss(9.5, 5.5, np.maximum(np.abs(u), np.abs(v - 22) - 8) + 3 * (fbm(x, z, 9, 731) - .5))); t = np.maximum(t, .55 * ss(30, 16, np.hypot(u - s.KAPI[0], v - s.KAPI[1]) + 8 * (fbm(x, z, 14, 723) - .5)))
        for a, b, r in s.KAMP: t = np.maximum(t, .5 * ss(15, 8, np.hypot(u - a, v - b) + 5 * (fbm(x, z, 9, 725) - .5)))
        for a, b, r, _ in s.SUT[1:]:
            t = np.maximum(t, .34 * ss(.35, .7, fbm(x, z, 11, 727)) * ss(r, r * .5, np.hypot(u - a, v - b)))
        return np.where(w, o, orm), np.where(w, t, top)

    def kur(s):
        R = random.Random(1718); rr = lambda a, b: R.uniform(a, b); T = math.tau; cx, cz = s.C; say = {}; tp = s.TP
        def k(ad, u, v, yaw=None, sc=1., dz=-.08): koy(ad, cx + u, cz + v, rr(0, T) if yaw is None else yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        bak = lambda u, v, p, q: math.atan2(p - u, q - v); GOL.append((cx, cz, s.SU, s.RX + 100, s.RZ + 100)); SIS.append([cx, cz, s.SU + 34., s.RX - 30, s.RZ - 30, 2])
        k('kus_kule', 0, 14., 0., 1., -.2)
        for i in range(8): a = i * T / 8 + .39; k('kumo_lamp', math.sin(a) * 42, 60 + math.cos(a) * 42, a, 1.35)
        for a in (.7, 2.2, 4.1, 5.6): k('kus_sahin', math.sin(a) * 80, 34 + math.cos(a) * 80, rr(0, T), 1.1, -.2)
        for u, v, ad, a, b_ in ((-21, 8, 'konoha_life_crates_sacks', .5, 1.2), (20, 7, 's2_esya_bank', -.4, 1.1), (-19, 26, 's2_esya_bank', -2.4, 1.1), (19, 26, 'konoha_life_crates_sacks', 2.4, 1.1)): k(ad, u, v, a, b_)
        # kopruler: ucu ucuna sutun kenarina
        for p, r0, q, r1 in s.KOP:
            d = float(np.hypot(*(q - p))); y = (q - p) / d; a = r0 - 4.; b = d - r1 + (4. if r1 else -4.); o = p + y * (a + b) / 2; k('bridge_rope_suspension', o[0], o[1], math.atan2(-y[1], y[0]), (b - a) / 48.3, (0, tp - .32))
            for e_, g in ((a - 1., -1), (b + 1., 1)): c = p + y * e_ + np.array([-y[1], y[0]]) * 3.2 * g; k('kumo_lamp', c[0], c[1], None, 1.2)
        # agiz: kapi + gozetmen yeri (kenarda, kapinin arkasinda)
        p, q = s.KAPI; ya = bak(p, q, p - 60, q); k('kus_kapi', p - 9, q, ya, 1., -.25); k('ku_ikili', p - 48, q - 26, bak(p - 48, q - 26, p - 26, q), 1., -.25); k('kumo_signpost', p - 20, q + 9, ya, 1.25); k('rural_camp', p - 42, q + 26, 2.2, .95, -.1)
        for i in range(3): k('s2_esya_bank', p - 24 - i * 5, q - 11, 0., 1.15)
        # kamp sutunlari: her birinin isi baska: 0 talim yeri, 1 yildirim carpmis cam kumu, 2 odun deposu, 3 ruzgar dikmeleri, 4 cam korusu, 5 kaya siper, 6 terk edilmis nobet evi
        K = s.KAMP
        for i in range(5): k('gc_lightning_glass_shards', K[1][0] + rr(-16, 16), K[1][1] + rr(-16, 16), None, rr(1.4, 2.6), -.05)
        k('dead_tree_ame_a', K[1][0] + 9, K[1][1] - 9, None, 1.2, -.3); k('kaya_granit_b', K[0][0] - 12, K[0][1] - 14, None, 2.1, -.8); [k('konoha_life_crates_sacks', K[2][0] - 10 + j * 3, K[2][1] - 12, rr(-.3, .3), 1.2) for j in range(3)]; k('rural_camp', K[2][0] + 10, K[2][1] - 10, 2.4, .8, -.1)
        [k('kus_sahin', K[3][0] + math.sin(a) * 27, K[3][1] + math.cos(a) * 27, None, 1.15, -.2) for a in (.4, 1.9, 3.5, 5.2)]; [k(R.choice(('flora_pine_jp_a', 'flora_pine_jp_b')), K[4][0] + math.sin(a) * rr(20, 34), K[4][1] + math.cos(a) * rr(20, 34), None, rr(.8, 1.25), -.4) for a in np.arange(0, 6.2, .52)]
        [k('kaya_granit_' + 'abc'[j % 3], K[5][0] + math.sin(j * 1.2) * 15, K[5][1] + math.cos(j * 1.2) * 15, None, rr(1.4, 2.3), -.7) for j in range(5)]; k('ku_kase_b_yikik_0', K[6][0] - 8, K[6][1] - 14, .4, .9, -.6)
        # sutun tepeleri: kenarda cam, yosun yastigi, tas; dibinde dokuntu
        for i, (a, b, r, t) in enumerate(s.SUT):
            for j in range(max(1, int(r / 7)) if i else 9):
                g = rr(0, T); m = r * rr(.62, .86); u, v = a + math.sin(g) * m, b + math.cos(g) * m
                if min(s._uz(u, v, kk) for kk in s.KOP) < 6 or (i == 0 and v > 20 and abs(u) < 60): continue
                k(R.choice(('flora_pine_jp_a', 'flora_pine_jp_b', 'pine_coast_wind_a', 'kaya_granit_a', 'kaya_granit_c')), u, v, None, rr(.65, 1.15), -.45)
            for j in range(int(r * 1.9)):
                g = rr(0, T); m = r * math.sqrt(R.random()) * .93; k(R.choice(('gc_lightning_grass', 'gc_lightning_grass', 'gc_lightning_moss_cushion', 'gc_earth_scree', 'gc_grass_dry_a')), a + math.sin(g) * m, b + math.cos(g) * m, None, rr(1., 2.1), -.06)
        # dev kaya igneleri (Kumo'nun kendi igneleri): buluttan cikan uzak siluet, kiyi boyunca
        for i in range(11):
            g = i * T / 11 + rr(-.12, .12); m = rr(.86, .93); u, v = math.sin(g) * s.RX * m, math.cos(g) * s.RZ * m; sc = rr(.55, 1.)
            if all(math.hypot(u - a, v - b) > r + 36 * sc + 6 for a, b, r, _ in s.SUT) and all(s._uz(u, v, kk) > 36 * sc + 8 for kk in s.KOP): k('kumo_crag_needle_' + 'bcb'[i % 3], u, v, None, sc, (0, s.SU - 6.))
        s.SINAV = dict(merkez=[cx, cz], giris=[cx + p - 16, cz + q], kamp=[[cx + a, cz + b] for a, b, r in s.KAMP])
        lmk(s.lmk_id, 'Ölüm Uçurumları', cx, cz, 460.); print('olum ucurumlari', len(s.SUT), 'sutun', say)


ELR.append(P17())
