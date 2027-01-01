# Parsel 8 — Myoboku Dagi (kurbaga diyari). Ates Ulkesi'nin guneydogusundaki ıssız daglik, koylerden 8 km, yollardan 2,5 km (kanon: yeri
# gizli, ancak ters cagri ya da bir ay suren gizli yolla varilir). Kaynak: refs/places/myoboku (anime), Storm Rev Myoboku sahnesi.
# Tasarim: karst igne kayalarla cevrili sisli bir havza. Havza ortasinda dovus / egitim alani (cıplak toprak, alcak tas duvar, arkasinda sira
# sira dua eden yosunlu kurbaga heykelleri = tasa donmus ogrenciler), kuzeyde yar duvarli Kutsal Yag Cesmesi avlusu ve bambu, havzanin
# kenar setlerinde yatik testi kurbaga evleri, aralarinda kemer gibi egilen dev yapraklar, kirmizi lekeli yosun kubbeler, kirmizi mantarlar;
# dogu kayasindan havzaya yag selalesi. Tek giris guneydogudaki dar gecit (gizli yol).
class P08:
    ad = 'myoboku'; C = np.array([6300., 5300.]); RB = 250.; RD = 470.   # havza yaricapi; dag halkasinin dis siniri
    R = (6300. - 560., 5300. - 560., 6300. + 560., 5300. + 560.)
    GA = math.atan2(1., 1.)   # gecit yonu (guneydogu: x+, z+)

    def __init__(s):
        s.H0 = float(bil(H, np.array([s.C[0]]), np.array([s.C[1]]))[0]); s.H0 = max(s.H0, 40.)
        print('myoboku merkez', s.C, 'kot', round(s.H0, 1))

    def pol(s, x, z):
        dx = np.asarray(x, float) - s.C[0]; dz = np.asarray(z, float) - s.C[1]
        return np.hypot(dx, dz) + 20 * (fbm(x, z, 80, 801) - .5), np.arctan2(dz, dx)

    def w(s, x, z): d, a = s.pol(x, z); return ss(s.RD + 70, s.RD, d)

    def yer(s, x, z, h, rd):
        d, a = s.pol(x, z)
        taban = s.H0 + 1.5 * (fbm(x, z, 40, 803) - .5) + 6 * ss(s.RB - 90, s.RB, d)   # havza: hafif kenar setleri (testi evleri)
        dag = s.H0 + 6 + 70 * ss(s.RB, s.RB + 110, d) * (.75 + .5 * fbm(x, z, 70, 805)) * ss(s.RD + 40, s.RD - 80, d)
        gec = ss(.32, .14, np.abs(np.angle(np.exp(1j * (a - s.GA)))))   # gecit: dag halkasinda dar yarik
        dag = dag * (1 - gec) + (s.H0 + 4 * ss(s.RB, s.RD, d)) * gec
        yt = np.where(d < s.RB, taban, np.maximum(taban, dag))
        m = ss(s.RD + 60, s.RD - 40, d)
        return h * (1 - m) + yt * m

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):   # havzada sik orman yok (dev yapraklar ve testiler ayri); dag halkasinda orman; arenada toprak
        d, a = s.pol(x, z); w = s.w(x, z)
        o = .75 * ss(s.RB + 20, s.RB + 90, d) * ss(.4, .55, fbm(x, z, 50, 807))
        t = np.clip(ss(60, 40, d) + .35 * ss(.6, .72, fbm(x, z, 16, 809)) * ss(s.RB, s.RB - 60, d), 0, 1)
        return orm * (1 - w) + o * w, top * (1 - w) + t * w

    def kur(s):
        R = random.Random(808); rr = R.uniform; TT = math.tau; say = {}; C = s.C
        def k(ad, x, z, yaw, sc=1., dz=-.3):
            koy(ad, x, z, yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        def p(r, a): return C[0] + math.cos(a) * r, C[1] + math.sin(a) * r
        def yuz(x, z): return math.atan2(C[0] - x, C[1] - z)   # merkeze bakis yaw'i
        dolu = []
        def bos(x, z, r):
            if all(math.hypot(x - a, z - b) > r + c for a, b, c in dolu): dolu.append((x, z, r)); return True
            return False
        def gecitte(a): return abs(math.remainder(a - s.GA, TT)) < .3
        # arena: alcak tas duvar halkasi (guney ve kuzey agizlari acik), arkasinda uc sira heykel merkeze donuk
        dolu.append((C[0], C[1], 44))
        for i in range(22):
            a = TT * i / 22
            if abs(math.remainder(a - math.pi / 2, TT)) < .25 or abs(math.remainder(a + math.pi / 2, TT)) < .25: continue
            x, z = p(46, a); k('mb_duvar', x, z, -a, 1., -.2)
        for sira, (r0, n, sc) in enumerate(((56, 26, 1.0), (66, 28, 1.15), (78, 30, 1.35))):
            for i in range(n):
                a = TT * (i + .5 * sira) / n
                if abs(math.remainder(a - math.pi / 2, TT)) < .2 or abs(math.remainder(a + math.pi / 2, TT)) < .2: continue
                x, z = p(r0 + rr(-2, 2), a); c = R.random()
                k('mb_heykel_y' if c < .08 else ('mb_heykel_b' if c < .35 else 'mb_heykel_a'), x, z, yuz(x, z) + rr(-.25, .25), sc * rr(.85, 1.15), -.25)
        dolu.append((C[0], C[1], 86))
        # Kutsal Yag Cesmesi avlusu: arenanin kuzeyinde, agzi arenaya (guneye) donuk; cevresinde bambu
        fx, fz = C[0], C[1] - 150; k('mb_cesme', fx, fz, math.pi, 1., -.5); dolu.append((fx, fz, 36))
        for i in range(14):
            a = rr(math.pi * .9, math.pi * 2.1); x, z = fx + math.cos(a) * rr(34, 50), fz + math.sin(a) * rr(34, 50)
            if bos(x, z, 3): k('bamboo_cluster', x, z, rr(0, TT), rr(.9, 1.4), -.2)
        # yag selalesi: dogu kayasindan havzaya
        sx, sz = p(s.RB + 18, -.25); k("water_fall_m", sx, sz, yuz(sx, sz), 1.6, -.5); dolu.append((sx, sz, 20))
        # testi evleri: havza kenar setlerinde, yatik, agizlari merkeze
        for i in range(12):
            a = TT * i / 12 + rr(-.15, .15)
            if gecitte(a): continue
            x, z = p(rr(150, 225), a)
            if bos(x, z, 20): k('mb_testi_y' if i == 7 else ('mb_testi_a' if i % 2 else 'mb_testi_b'), x, z, yuz(x, z) + math.pi / 2 + rr(-.4, .4), rr(.9, 1.2), -1.5)
        # dev yapraklar: havza boyunca, yollar ve arena acik
        n = 0
        while n < 34:
            a = rr(0, TT); r = rr(95, s.RB - 10); x, z = p(r, a)
            if bos(x, z, 9): k('mb_yaprak_a' if R.random() < .5 else 'mb_yaprak_b', x, z, rr(0, TT), rr(.8, 1.3), -.3); n += 1
        # kirmizi lekeli yosun kubbeler
        for i in range(12):
            a = rr(0, TT); x, z = p(rr(100, s.RB + 30), a)
            if bos(x, z, 10): k('mb_kubbe', x, z, rr(0, TT), rr(.7, 1.4), -1.)
        # karst igne kayalar: dag halkasinda sik, birkaci havza kenarinda; gecit acik
        n = 0; tur = 0
        while n < 42 and tur < 4000:
            tur += 1; a = rr(0, TT)
            if gecitte(a): continue
            r = rr(s.RB + 20, s.RD - 30) if n > 5 else rr(s.RB - 40, s.RB + 10); x, z = p(r, a)
            if bos(x, z, 22): k('mb_kule_a' if R.random() < .45 else 'mb_kule_b', x, z, rr(0, TT), rr(.7, 1.3), -3.); n += 1
        # mantarlar, egrelti, ot
        for i in range(70):
            a = rr(0, TT); x, z = p(rr(88, s.RB + 40), a); k('mb_mantar', x, z, rr(0, TT), rr(.7, 1.6), -.1)
        for i in range(260):
            a = rr(0, TT); x, z = p(rr(50, s.RB + 60), a)
            k(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_falls_fern_large', 'grass_tuft', 'grass_tuft')), x, z, rr(0, TT), rr(.9, 1.6), -.1)
        SIS.append([C[0], C[1], s.H0 + 3., s.RB * 1.1, s.RB * 1.1, 1])   # kaynak: havza hep sisli (yesil-altin pus)
        print('myoboku esya', sum(say.values()), say)


ELR.append(P08())
