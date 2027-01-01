# Parsel 7 — Olu Agac Ormani (Kakuzu dovusu). Ates Ulkesi'nin kuzeyi, Nehir Ulkesi'ne giden yolun 1 km dogusu.
# Kaynak: Storm Rev "Forest of Dead Trees" (_tmp/kopru/vid/olu.jpg): ortada cıplak sari-kahve toprak acikligi; kenarinda 6-7 m capli
# dev govdeler (payanda kokler, dikey yosun); arkada tepesi kirik olu agac sutunlari ormani; capraz yatan dev devrik govdeler,
# yosunlu gri kayalar, kuru sari ot; en dista yasayan yesil orman seridi. Dovusun izi: bir dev govde ve birkac sutun yikik.
class P07:
    ad = 'olu_orman'; C = np.array([-2000., 12750.]); RA = 75.; RD = 470.   # aciklik yaricapi; ormanin dis siniri
    R = (-2000. - 560., 12750. - 560., -2000. + 560., 12750. + 560.)

    def __init__(s):
        s.H0 = float(bil(H, np.array([s.C[0]]), np.array([s.C[1]]))[0])   # aciklik kotu: yerin kendi yuksekligi
        print('olu orman merkez', s.C, 'kot', round(s.H0, 1))

    def d(s, x, z):
        e = 18 * (fbm(x, z, 70, 701) - .5); return np.hypot(np.asarray(x, float) - s.C[0], np.asarray(z, float) - s.C[1]) + e

    def w(s, x, z): return ss(s.RD + 80, s.RD, s.d(x, z))

    def yer(s, x, z, h, rd):   # aciklik hafif duzlenir (dovus alani), disa dogru yerin kendi sekli
        d = s.d(x, z); m = ss(s.RA + 60, s.RA * .6, d); ac = s.H0 + .7 * (fbm(x, z, 25, 703) - .5)
        return h * (1 - m) + ac * m

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):   # orm: yasayan orman yalniz en dis seritte; top: aciklikta ve dev govde diplerinde cıplak toprak
        d = s.d(x, z); w = s.w(x, z)
        o = .9 * ss(s.RD - 60, s.RD + 20, d) * ss(.35, .55, fbm(x, z, 60, 705))
        t = np.clip(.85 * ss(s.RA + 25, s.RA - 10, d) + .45 * ss(.55, .7, fbm(x, z, 18, 707)) * ss(s.RA + 160, s.RA + 40, d), 0, 1)
        return orm * (1 - w) + o * w, top * (1 - w) + t * w

    def kur(s):
        R = random.Random(707); rr = R.uniform; TT = math.tau; say = {}
        def k(ad, x, z, yaw, sc=1., dz=-.4):
            koy(ad, x, z, yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        def p(r, a): return s.C[0] + math.cos(a) * r, s.C[1] + math.sin(a) * r
        dolu = []
        def bos(x, z, r):
            if all(math.hypot(x - a, z - b) > r + c for a, b, c in dolu): dolu.append((x, z, r)); return True
            return False
        # aciklik kenari: dev govdeler (kaynak: acikligin iki yaninda, cok yakin); biri dovusta yikilmis
        for i in range(13):   # kaynakta dev govdeler acikligi kusatir, tepeleri kadrajdan tasar: 1,4-1,8 olcek
            a = TT * i / 13 + rr(-.15, .15); r = s.RA + rr(4, 18); x, z = p(r, a)
            if bos(x, z, 14): k('oo_dev_y' if i == 4 else ('oo_dev_a' if i % 2 else 'oo_dev_b'), x, z, rr(0, TT), rr(1.4, 1.8), -1.)
        # ikinci halka dev govdeler (seyrek)
        for i in range(40):
            a = rr(0, TT); r = rr(s.RA + 45, s.RD - 40); x, z = p(r, a)
            if bos(x, z, 15): k('oo_dev_a' if i % 2 else 'oo_dev_b', x, z, rr(0, TT), rr(1.1, 1.6), -1.)
        # olu agac sutunlari ormani: acikliktan disa sıklasir (kaynak: arka planda yuzlerce kirik sutun)
        n = 0
        tur = 0
        while n < 900 and tur < 30000:
            tur += 1
            a = rr(0, TT); r = s.RA + 25 + (s.RD - s.RA - 30) * math.sqrt(rr(0, 1)); x, z = p(r, a)
            if bos(x, z, 3.2):
                c = R.random(); ad = 'oo_sutun_y' if c < .07 else ('oo_sutun_a' if c < .45 else 'oo_sutun_b' if c < .75 else 'oo_sutun_c')
                k(ad, x, z, rr(0, TT), rr(1.0, 1.6), -.5); n += 1
        # devrik dev govdeler: acikligin kenarinda capraz, bir kismi sutunlarin arasinda
        for i in range(40):
            a = rr(0, TT); r = rr(s.RA - 15, s.RD - 60) if i > 3 else s.RA + rr(-8, 12); x, z = p(r, a)
            if bos(x, z, 10): k('oo_devrik_y' if i == 6 else ('oo_devrik_a' if i % 2 else 'oo_devrik_b'), x, z, a + math.pi / 2 + rr(-.7, .7), rr(.85, 1.15), -.7)
        # yosunlu kayalar (kaynak: dev govde diplerinde iri gri kaya)
        for i in range(45):
            a = rr(0, TT); r = rr(s.RA - 20, s.RD - 40); x, z = p(r, a)
            if bos(x, z, 5): k('oo_kaya_a' if i % 3 == 0 else 'oo_kaya_b', x, z, rr(0, TT), rr(.7, 1.3), -.6)
        # kuru sari ot ve cali: acikligin kenari, sutun diplerinde
        for i in range(1400):
            a = rr(0, TT); r = rr(s.RA - 25, s.RD); x, z = p(r, a)
            k(R.choice(('gc_rain_dead_grass', 'gc_rain_dead_grass', 'gc_rain_dead_grass', 'gc_rain_dead_grass')), x, z, rr(0, TT), rr(.9, 1.6), -.1)
        SIS.append([s.C[0], s.C[1], s.H0 + 1.5, s.RD * .9, s.RD * .9, 1])   # kaynakta orman hep puslu
        print('olu orman esya', sum(say.values()), say)


ELR.append(P07())
