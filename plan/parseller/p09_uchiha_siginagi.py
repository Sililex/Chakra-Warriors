# Parsel 9 — Uchiha Siginagi (Sasuke - Itachi son dovusu). Ates Ulkesi'nin ıssız kuzeydogu ormani, koylerden 9 km.
# Kaynak: refs/places/uchiha_siginagi (anime dis gorunus + taht salonu) + wiki. Tasarim: genis ormanin ortasindaki duzlukte teras dag
# (uc_dag: 6 kat, katlarda agac), iki yaninda daga kol uzatan iki beyaz kule (uc_kule), tepede catisi dovus alani olan bina, icinde taht
# salonu (uc_tepe). Dovusun izi: dagin bir yamacinda Amaterasu'nun yaktigi kara orman seridi ve kirik agaclar (kanon: Itachi ormani yakti).
# Yikilabilir: uc_tepe_y (Kirin sonrasi) + uc_moloz hazir.
class P09:
    ad = 'uchiha_siginagi'; C = np.array([2500., 9250.]); RP = 132.; RD = 460.
    R = (2500. - 560., 9250. - 560., 2500. + 560., 9250. + 560.)
    KAT = [(118., 0.), (100., 13.), (82., 26.), (64., 38.), (47., 50.), (31., 61.)]; TEPE = 72.

    def __init__(s):
        s.H0 = float(bil(H, np.array([s.C[0]]), np.array([s.C[1]]))[0]); print('uchiha siginagi merkez', s.C, 'kot', round(s.H0, 1))

    def d(s, x, z): return np.hypot(np.asarray(x, float) - s.C[0], np.asarray(z, float) - s.C[1])

    def w(s, x, z): return ss(s.RD + 80, s.RD, s.d(x, z) + 20 * (fbm(x, z, 70, 901) - .5))

    def yer(s, x, z, h, rd):   # dagin oturdugu duz alan (yapi modeli kendi kotunda), disa dogru yerin kendi sekli
        d = s.d(x, z); m = ss(s.RP + 120, s.RP, d + 15 * (fbm(x, z, 40, 903) - .5))
        return h * (1 - m) + (s.H0 + .6 * (fbm(x, z, 30, 905) - .5)) * m

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):   # cevresi sik orman (kanon: "vast forestry"); dagin dibinde acik toprak halka
        d = s.d(x, z); w = s.w(x, z)
        o = .95 * ss(s.RP + 40, s.RP + 90, d)
        t = .7 * ss(s.RP + 30, s.RP + 5, d) * ss(s.RP - 30, s.RP - 10, d)
        return orm * (1 - w) + o * w, top * (1 - w) + t * w

    def kur(s):
        R = random.Random(909); rr = R.uniform; TT = math.tau; say = {}; C = s.C; H0 = s.H0
        def k(ad, x, z, yaw, sc=1., dz=-.3):
            koy(ad, x, z, yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        def p(r, a): return C[0] + math.cos(a) * r, C[1] + math.sin(a) * r
        k('uc_dag', C[0], C[1], 0., 1., (0, H0))
        k('uc_tepe', C[0], C[1] + 2, 0., 1., (0, H0 + s.TEPE + .05))
        # iki kule: dogu ve bati, kollari daga doner (modelde kol +x)
        for sx in (-1, 1):
            x, z = C[0] + sx * 150., C[1] - 10.
            k('uc_kule', x, z, 0. if sx < 0 else math.pi, 1., (0, H0 - .5))
        # katlardaki agaclar: her setin ustunde (mutlak kot), kenara yakin; merdiven serit (guney, x -8..+6) bos
        agac = ('flora_mese_A', 'flora_mese_B', 'flora_kestane_A', 'flora_kestane_B', 'flora_broadleaf_a', 'flora_broadleaf_b')
        zs = [q[1] for q in s.KAT] + [s.TEPE]
        for i in range(len(s.KAT) - 1):
            r0, r1 = s.KAT[i + 1][0], s.KAT[i][0]; zt = zs[i + 1]; n = int(2 * math.pi * (r0 + r1) / 2 / 9)
            for j in range(n):
                a = TT * j / n + rr(-.05, .05); r = rr(r0 + 3.5, r1 - 2.5); x, z = p(r, a)
                if abs(x - C[0]) < 11 and z > C[1]: continue   # merdiven (guney)
                k(R.choice(agac), x, z, rr(0, TT), rr(.55, .85), (0, H0 + zt - .3))
                if R.random() < .6: k('flora_shrub_c', x + rr(-3, 3), z + rr(-3, 3), rr(0, TT), rr(.9, 1.4), (0, H0 + zt - .2))
        # Amaterasu'nun yaktigi serit (kuzeybati yamac): kara kutuk ve kirik olu agaclar
        for i in range(55):
            a = rr(2.2, 3.0); r = rr(s.RP + 30, s.RP + 220); x, z = p(r, -a)
            k(R.choice(('oo_sutun_y', 'oo_sutun_c', 'oo_devrik_b', 'oo_kaya_b')), x, z, rr(0, TT), rr(.35, .6), -.4)
        # yikinti parcalari: dagin dibinde kopmus beton (Kirin'in izi degil; eski, terk edilmis us)
        for i in range(6):
            a = rr(0, TT); x, z = p(rr(s.RP - 6, s.RP + 10), a); k('uc_moloz', x, z, rr(0, TT), rr(.6, 1.), -.3)
        print('uchiha siginagi esya', sum(say.values()), say)


ELR.append(P09())
