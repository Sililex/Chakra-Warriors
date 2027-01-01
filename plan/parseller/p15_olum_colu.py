# PARSEL 15 - OLUM COLU (Suna'nin Chunin sinavi 2. asama alani). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# Kaynak: Ma no Sabaku / Demon Desert (Shippuden 394-399, refs/sinav/Demon_Desert.png): surla cevrili genis col, ortada ince uzun kule, doguda ikiz kaya kutlesi,
# batida uzun kaya sirti, kuzeyde ve guneydoguda tek kayalar, surun GB kosesine yaslanan dev kayalik; zehirli kaktus, bataklik kumu, kum selalesi cukuru, eski uygarlik harabeleri, tek tuk su.
# His: "surun kapisi kapaninca su nerede bilmiyorsun; kule hep gorunuyor ama yol hep kumun altindan kayiyor".
class P15:
    ad = 'olum_colu'; lmk_id = 'sinav_suna'; C = (-18850., 15170.); RX, RZ, US = 520., 452., 2.6; R = (C[0] - 690, C[1] - 640, C[0] + 690, C[1] + 640)
    # yer, yaricap (merkeze gore): kum selalesi cukuru, bataklik kumlari, gomulu sehir, vaha
    CUK = (190., -165., 46.); BAT = [(-95., 235., 44.), (330., 250., 36.), (-330., -215., 40.), (60., -300., 30.)]; HAR = (-245., 150., 105.); VAH = (-150., -300.)
    # kaya kutleleri: x, z, yaricap, yer kabarmasi, model olcegi
    KAY = [(320., 28., 46., 13., 1.25), (405., 48., 52., 16., 1.5), (-335., -62., 34., 9., 1.), (-268., -84., 38., 11., 1.15), (-205., -104., 28., 8., .9), (-92., -262., 30., 9., 1.05), (232., 262., 42., 12., 1.25), (-60., 172., 20., 5., .65), (322., 158., 20., 5., .7)]
    DIS = (-430., 372., 120., 30., 2.2)   # surun disindan yaslanan dev kayalik

    def yerel(s, x, z): return np.asarray(x, float) - s.C[0], np.asarray(z, float) - s.C[1]
    def sur(s, x, z): u, v = s.yerel(x, z); n = ((abs(u) / s.RX) ** s.US + (abs(v) / s.RZ) ** s.US) ** (1 / s.US); return (n - 1) * 470.   # sura isaretli uzaklik (+ disari)
    def w(s, x, z): a, b, c, d = s.R; x, z = np.asarray(x, float), np.asarray(z, float); n = 70 * fbm(x, z, 150, 601); return ss(0, 90, np.minimum(np.minimum(x - a, c - x), np.minimum(z - b, d - z)) - n)

    def yol(s, x, z):   # ana kapidan (kuzey) kuleye kivrilan, yer yer kumun ortutugu iz; kuleden arenaya
        u, v = s.yerel(x, z); m = np.where((v > -s.RZ - 150) & (v < -20), abs(u - 26 * np.sin(v / 74.) * ss(0, -90, v) * ss(-s.RZ, -s.RZ + 90, v)), 99.); return np.minimum(m, np.where((v >= -20) & (v < 60), abs(u), 99.))

    def kum(s, x, z):   # hilal kumullar: ruzgar kuzeydogudan; bir yani yatik, bir yani dik
        a = x * .8 - z * .6 + 55 * fbm(x, z, 330, 603); b = x * .6 + z * .8; k = 1 - abs(2 * vn(a / 150., b / 340., 605) - 1); f = .25 + .95 * ss(.36, .66, fbm(x, z, 260, 607)); return (13 * k ** 2.1 + 1.5 * (1 - abs(2 * vn(a / 26., b / 90., 609) - 1)) ** 2) * f

    def yer(s, x, z, h, rd):
        w = s.w(x, z); u, v = s.yerel(x, z); t = s.sur(x, z); hb = bil(H, x, z); d = s.kum(x, z)
        duz = ss(9, 58, abs(t)) * ss(100, 165, np.hypot(u, v - 28)) * ss(4, 34, s.yol(x, z) + 26 * (v > -s.RZ + 60)); g = hb + 1 + (d - 1.) * (.12 + .88 * duz)
        for a, b, r in s.BAT: q = np.hypot(u - a, (v - b) * 1.2); m = 1 - ss(r * .8, r * 1.45, q + 9 * (fbm(x, z, 26, 611) - .5)); g = g * (1 - m) + (hb - 2.4 + .22 * np.sin(q * .85)) * m   # bataklik kumu: halka halka cokuk
        for a, b, r, y, _ in s.KAY + [s.DIS]: q = np.hypot(u - a, v - b) + 15 * (fbm(x, z, 30, 613) - .5); g = g + y * ss(r * 1.55, r * .35, q) * (ss(8, 30, abs(t)) if y < 20 else ss(6, 60, t))
        a, b, r = s.HAR; m = ss(r * 1.2, r * .55, np.hypot(u - a, v - b) + 22 * (fbm(x, z, 48, 615) - .5)); g = g * (1 - m * .8) + (hb - 1.5) * m * .8
        a, b, r = s.CUK; q = np.hypot(u - a, v - b) + 5 * (fbm(x, z, 19, 617) - .5); g = g + 4.5 * np.exp(-((q - r * 1.32) / 15.) ** 2); m = ss(r * 1.14, r * .92, q); g = g * (1 - m) + (hb - 25. + 7. * ss(0, r, q) + 2.5 * np.sin(np.arctan2(v - b, u - a) * 2 + q * .16) * ss(4, 14, q)) * m
        return h * (1 - w) + g * w

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z) > .3; u, v = s.yerel(x, z); y = s.yol(x, z); t = .11 + .5 * ss(4.4, 1.6, y + 2.6 * (fbm(x, z, 11, 619) - .5)) * ss(.3, .46, fbm(x, z, 58, 621) + .12)
        t = np.maximum(t, .6 * ss(62, 30, np.hypot(u, v - 24) + 16 * (fbm(x, z, 21, 623) - .5)))
        for a, b, r in s.BAT: t = np.maximum(t, .5 * ss(r * .95, r * .6, np.hypot(u - a, (v - b) * 1.2) + 8 * (fbm(x, z, 13, 625) - .5)))
        for a, b, r, _, _ in s.KAY: t = np.maximum(t, .38 * ss(r * 1.5, r * .8, np.hypot(u - a, v - b) + 14 * (fbm(x, z, 17, 627) - .5)))
        t = np.maximum(t, .5 * ss(3.4, 1.4, abs(s.sur(x, z) - 24 + 5 * (fbm(x, z, 60, 631) - .5))))   # surun disindan dolanan devriye patikasi (eski patika surda kesilmesin)
        return np.where(w, .0, orm), np.where(w, t, top)

    def kur(s):
        R = random.Random(1515); rr = lambda a, b: R.uniform(a, b); T = math.tau; cx, cz = s.C; say = {}
        def k(ad, u, v, yaw=None, sc=1., dz=-.05): koy(ad, cx + u, cz + v, rr(0, T) if yaw is None else yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        # sur: sekiz kapi esit aralikla (birinci kapi kuzeyde, koye bakar), aralari sur parcalari; on yuz disari
        th = np.linspace(-math.pi / 2, 1.5 * math.pi, 6001); c, n = np.cos(th), np.sin(th); q = (abs(c / s.RX) ** s.US + abs(n / s.RZ) ** s.US) ** (-1 / s.US); P = np.c_[c * q, n * q]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        yk = lambda l: np.array([np.interp(l % L[-1], L, P[:, i]) for i in (0, 1)]); KP = []
        def yon(l): a, b = yk(l - 6), yk(l + 6); t = (b - a) / np.hypot(*(b - a)); o = np.array([t[1], -t[0]]); p = yk(l); return math.atan2(*(o if o @ p > 0 else -o))
        for i in range(8):
            l0 = L[-1] * i / 8; a = yon(l0); p = yk(l0); KP.append((p, a)); k('sn_col_kapi', *p, a, 1., -.35); m = L[-1] / 8 - 27.2; j = int(math.ceil(m / 25.6))
            for e in range(j): l = l0 + 13.6 + m * (e + .5) / j; k('sn_col_sur', *yk(l), yon(l), 1., -.75)
        s.KP = KP
        # kule: kapisi guneye, dovus meydanina bakar; dibinde gozetmenlerin golgeligi, su kupleri
        k('sn_col_kule', 0, 13., 0., 1., -.25)
        for u, v, ad, a, b_ in ((-19, 9, 's2_esya_golgelik', .5, 1.4), (-17.5, 3, 's2_esya_kupler', 1.2, 1.2), (18, 8, 's2_direk_cati', -.4, 1.2), (20, 2, 's2_esya_sandik', .4, 1.1), (15.5, 16, 's2_esya_bank', 2.6, 1.1), (-15, 18, 's2_esya_bank', -2.6, 1.1)): k(ad, u, v, a, b_)
        for i in range(12): a = i * T / 12 + .26; k('s2_sancak_yol', math.sin(a) * 47, 58 + math.cos(a) * 47, a + math.pi, 1.25)   # dovus meydanini cevreleyen sancaklar
        for v in np.arange(-s.RZ - 128, -58, 36.):   # iz boyunca kumdan cikan sancak direkleri: yolu ancak onlar gosterir
            y = 26 * math.sin(v / 74.) * float(ss(0, -90, v) * ss(-s.RZ, -s.RZ + 90, v)); R.random() < .82 and abs(v + s.RZ) > 16 and k('s2_sancak_yol', y + R.choice((-1, 1)) * 5.4, v, math.pi, 1.15)
        # surun disinda, ana kapinin onu: adaylarin bekledigi gozetmen kampi
        v0 = -s.RZ - 44
        for u, v, ad, a, b_ in ((-26, v0 - 4, 's2_direk_cati', .5, 1.5), (-24, v0 - 7, 's2_esya_tezgah', .5, 1.1), (-37, v0 - 20, 's2_esya_golgelik', .9, 1.5), (-34, v0 + 8, 's2_esya_kupler', 0, 1.3), (25, v0 - 2, 's2_esya_golgelik', -.7, 1.5), (27, v0 - 14, 's2_esya_bank', -1.2, 1.2), (24, v0 - 20, 's2_esya_bank', -1.8, 1.2), (35, v0 + 6, 's2_esya_sandik', .3, 1.3), (39, v0 - 9, 's2_esya_araba', 1.1, 1.1)): k(ad, u, v, a, b_)
        # kaya kutleleri: ayni kutlenin parcalari yan yana, eteginde dokuntu
        for a, b, r, y, sc in s.KAY + [s.DIS]:
            n = 5 if r > 30 else 3; n = 9 if y > 20 else n; ek = rr(-.4, .4)
            for i in range(n): o = (i / max(1, n - 1) - .5) * r * 1.7; k('s2_kaya_' + 'abc'[i % 3 if i % 2 else 0], a + math.cos(ek) * o + rr(-5, 5), b + math.sin(ek) * o + rr(-r, r) * .3, None, sc * rr(.75, 1.15) * (1.1 - .5 * abs(o) / r), -4. * sc)
            for i in range(int(r * .5)): q = rr(0, T); m = r * rr(.95, 1.7); (y < 20 or s.sur(cx + a + math.sin(q) * m, cz + b + math.cos(q) * m) > 9) and k(R.choice(('kaya_kumtasi_a', 'kaya_kumtasi_b', 'kaya_kumtasi_c', 'talus_canyon')), a + math.sin(q) * m, b + math.cos(q) * m, None, rr(.5, 1.5), -.4)
        # kum selalesi cukuru: agzi kirik kaya halkasi; kum dort yerden dokulur
        a, b, r = s.CUK
        for i in range(17): q = i * T / 17 + rr(-.1, .1); i % 4 and k('kaya_kumtasi_' + 'abc'[i % 3], a + math.sin(q) * r * 1.1, b + math.cos(q) * r * 1.1, None, rr(1.4, 2.6), -1.6)
        for i in range(6): q = rr(0, T); k('gc_wind_bones', a + math.sin(q) * r * .4, b + math.cos(q) * r * .4, None, rr(1.4, 2.4), -.1)
        # gomulu sehir: iki sokak boyunca kuma batmis yikik Suna evleri; ortada kirik kule, meydaninda kupler
        a, b, r = s.HAR; Y = ['s2_basamakli_yikik_0', 's2_kerpic_a_yikik_0', 's2_dar_ev_yikik_0', 's2_kubbe_ev_yikik_0', 's2_kerpic_c_yikik_1', 's2_arsiv_yikik_1', 's2_kerpic_b_yikik_1', 's2_omuzlu_yikik_0', 's2_borulu_yikik_1', 's2_kose_ev_yikik_0', 's2_kerpic_a_yikik_1', 's2_ikiz_kubbe_yikik_0']; ek = .42; i = 0
        for yn in (-1, 1):
            for j in range(6): o = -72 + j * 29. + rr(-3, 3); d = yn * (17 + rr(0, 4)); k(Y[i], a + math.cos(ek) * o - math.sin(ek) * d, b + math.sin(ek) * o + math.cos(ek) * d, -ek + (math.pi if yn > 0 else 0.) + rr(-.12, .12), rr(.95, 1.1), -rr(.8, 3.6)); i += 1
        k('s2_ince_kule_yikik_0', a + 8, b - 44, .9, 1.15, -2.2); k('s2_halkali_kule_yikik_1', a - 78, b + 38, 2.2, 1.1, -4.)
        for _ in range(16): o, d = rr(-76, 76), rr(-9, 9); k(R.choice(('s2_esya_kupler', 'kaya_kumtasi_c', 'gc_wind_bones', 'gc_wind_tumble_twigs')), a + math.cos(ek) * o - math.sin(ek) * d, b + math.sin(ek) * o + math.cos(ek) * d, None, rr(.7, 1.2), -.35)
        # vaha: colun tek suyu, kayanin golgesinde
        a, b = s.VAH; y = float(bil(H, np.array([cx + a]), np.array([cz + b]))[0]); GOL.append((cx + a, cz + b, y - 1.4, 15., 10.))
        for i in range(8): q = i * T / 8 + rr(-.3, .3); m = rr(16, 22); k(('date_palm_a', 'palm_oasis_a', 'palm_oasis_b')[i % 3], a + math.sin(q) * m * 1.15, b + math.cos(q) * m * .85, None, rr(.6, .95), -.4)
        for _ in range(60): q = rr(0, T); m = rr(1.02, 1.6); k(R.choice(('gc_wind_oasis_grass', 'gc_wind_oasis_grass', 'gc_reeds_a', 'gc_wind_succulent_a')), a + math.sin(q) * 15 * m, b + math.cos(q) * 10 * m, None, rr(.9, 1.7), -.08)
        # zehirli kaktusler: gurultuyle toplanan tarlalar; yolda, bataklikta, meydanda yok
        KK = []; N = 26000; X = np.array([rr(-s.RX, s.RX) for _ in range(N)]); Z = np.array([rr(-s.RZ, s.RZ) for _ in range(N)]); ic = s.sur(cx + X, cz + Z); f = fbm(cx + X, cz + Z, 92, 629); yl = s.yol(cx + X, cz + Z); md = np.hypot(X, Z - 28)
        def bos(u, v, pay): return all(np.hypot(u - a, (v - b) * 1.2) > r * 1.05 + pay for a, b, r in s.BAT) and np.hypot(u - s.CUK[0], v - s.CUK[1]) > s.CUK[2] * 1.35 and np.hypot(u - s.HAR[0], v - s.HAR[1]) > 100 and np.hypot(u - s.VAH[0], v - s.VAH[1]) > 30 and all(np.hypot(u - a, v - b) > r * 1.2 for a, b, r, _, _ in s.KAY)
        for i in range(N):
            if len(KK) > 520: break
            u, v = X[i], Z[i]
            if ic[i] > -14 or yl[i] < 7 or md[i] < 112 or R.random() > ss(.47, .62, f[i]) * .9 + .012 or not bos(u, v, 6): continue
            tp = R.choices(('a', 'b', 'c'), (3, 5, 4))[0]; m = {'a': 9., 'b': 6.5, 'c': 6.}[tp]
            if any((u - p) ** 2 + (v - q) ** 2 < m * m for p, q in KK): continue
            KK.append((u, v)); k('sn_kaktus_' + tp, u, v, None, rr(.7, 1.35), -.15)
        # kuru col bitkisi, kemik, tas: seyrek
        for i in range(N - 1, N - 5200, -1):
            u, v = X[i], Z[i]
            if ic[i] > -7 or yl[i] < 3.5 or md[i] < 60 or not bos(u, v, 0): continue
            q = R.random()
            if q < .2 and f[i] > .4: k(R.choice(('gc_wind_shrub_a', 'gc_wind_shrub_b', 'gc_wind_succulent_b', 'gc_wind_tumble_twigs', 'gc_grass_dry_a')), u, v, None, rr(.9, 1.8), -.06)
            elif q > .985: k(R.choice(('gc_wind_bones', 'kaya_kumtasi_a', 'kaya_kumtasi_c')), u, v, None, rr(.6, 1.6), -.25)
        s.SINAV = dict(merkez=[cx, cz], giris=[cx, cz - s.RZ + 26], kamp=[[cx + a, cz + b] for a, b in ((-150, -262), (-245, 150), (275, 70), (-292, -120), (215, 215), (60, 330), (262, -205), (-60, 205))])
        lmk(s.lmk_id, 'Ölüm Çölü', cx, cz, 470.); print('olum colu', say)


ELR.append(P15())
