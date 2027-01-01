# Parsel 11 — Daglar Mezarligi (Sangaku no Hakaba). Kanon (wiki): Takigakure ile Otogakure arasindaki karanin en kuzeyindeki daglik bolge;
# sik orman, icinden dev yaratik kemikleri yukselir; Otsutsuki kalintilarina inen terk edilmis maden (Madara / Obito usu).
# Kaynak: refs/places/daglar_mezarligi/Mountain_Graveyard.png. Tasarim: sik ormanla kapli cukur vadi; vadinin her yerinden yukselen egri dev
# kemikler, uc kaburga kafesi (sarmasikli), yariya gomulu delikli kafataslari; kuzeyde sivri oker dag; dagin eteginde maden agzi.
# (Eski uydurma yer: plan/parsel.py o_iskelet, kare 40,23 — Oto'nun dogusu, kanona aykiri; OZY'den cikarildi.)
class P11:
    ad = 'daglar_mezarligi'; C = np.array([-2500., -14800.]); RD = 520.; TP = np.array([-2560., -15190.])   # merkez; sivri dag tepesi
    R = (-2500. - 640., -14800. - 640., -2500. + 640., -14800. + 640.)

    def __init__(s):
        s.H0 = float(bil(H, np.array([s.C[0]]), np.array([s.C[1]]))[0]); print('daglar mezarligi merkez', s.C, 'kot', round(s.H0, 1))

    def d(s, x, z): return np.hypot(np.asarray(x, float) - s.C[0], np.asarray(z, float) - s.C[1]) + 25 * (fbm(x, z, 90, 1101) - .5)

    def w(s, x, z): return ss(s.RD + 90, s.RD, s.d(x, z))

    def yer(s, x, z, h, rd):   # cukur vadi tabani (kemik ormani) + kuzeyde sivri oker dag (kaynakta arkada yukselen igne tepe)
        d = s.d(x, z); m = ss(s.RD + 60, s.RD - 60, d)
        taban = s.H0 + 6 * (fbm(x, z, 60, 1103) - .5) + 18 * ss(s.RD - 160, s.RD, d)
        dt = np.hypot(np.asarray(x, float) - s.TP[0], np.asarray(z, float) - s.TP[1]); tepe = 170 * np.clip(1 - dt / 150, 0, 1) ** 1.15 * (1 + .15 * (fbm(x, z, 25, 1105) - .5))
        return h * (1 - m) + (taban + tepe) * m

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):   # her yer sik orman (kaynak); maden onunde ve dag tepesinde ciplak
        w = s.w(x, z); dt = np.hypot(np.asarray(x, float) - s.TP[0], np.asarray(z, float) - s.TP[1])
        o = .3 * ss(70, 120, dt)   # kaynakta orman sik ama kemikler gorunur: agaclar kemiklerin dibinde kalir
        t = .8 * ss(110, 60, dt)
        return orm * (1 - w) + o * w, top * (1 - w) + t * w

    def kur(s):
        R = random.Random(1111); rr = R.uniform; TT = math.tau; say = {}; C = s.C
        def k(ad, x, z, yaw, sc=1., dz=-1.):
            koy(ad, x, z, yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        def p(r, a): return C[0] + math.cos(a) * r, C[1] + math.sin(a) * r
        dolu = [(s.TP[0], s.TP[1], 150)]
        def bos(x, z, r):
            if all(math.hypot(x - a, z - b) > r + c for a, b, c in dolu): dolu.append((x, z, r)); return True
            return False
        # maden agzi: dagin guney eteginde, agzi vadiye (guneye)
        mx, mz = s.TP[0] + 10, s.TP[1] + 150; k('dm_maden', mx, mz, math.pi, 1., -2.); dolu.append((mx, mz, 30))
        for i in range(3):   # kaburga kafesleri
            for _ in range(200):
                x, z = p(rr(60, s.RD - 120), rr(0, TT))
                if bos(x, z, 45): k('dm_kafes', x, z, rr(0, TT), rr(.85, 1.15), -3.); break
        for i in range(7):   # kafataslari
            for _ in range(200):
                x, z = p(rr(30, s.RD - 60), rr(0, TT))
                if bos(x, z, 16): k('dm_kafatasi_a' if i % 2 else 'dm_kafatasi_b', x, z, rr(0, TT), rr(.8, 1.3), -2.5); break
        n = 0; tur = 0
        while n < 34 and tur < 5000:   # tek tek yukselen egri kemikler
            tur += 1; x, z = p(rr(0, s.RD - 40), rr(0, TT))
            if bos(x, z, 14):
                c = R.random(); k('dm_kaburga_y' if c < .1 else ('dm_kaburga_c' if c < .3 else 'dm_kaburga_a' if c < .65 else 'dm_kaburga_b'), x, z, rr(0, TT), rr(.8, 1.25), -3.); n += 1
        for i in range(80):
            x, z = p(rr(0, s.RD), rr(0, TT)); k(R.choice(('gc_fern_a', 'gc_fern_b', 'flora_shrub_c')), x, z, rr(0, TT), rr(.9, 1.6), -.2)
        lmk('bone_yard', 'Dağlar Mezarlığı', C[0], C[1], 300.)
        print('daglar mezarligi esya', sum(say.values()), say)


ELR.append(P11())
