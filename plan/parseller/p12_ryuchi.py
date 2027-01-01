# Parsel 12 — Ryuchi Magarasi (Ryuchido, yilanlarin yeri). Kaynak: refs/places/ryuchi/ryuchi.png + Storm magara sahnesi; wiki: Konoha'dan
# birkac gunluk yol, "yilanlar yalniz bilerek arayanin bulmasina izin verir", kirectasi, sulak alanlari var.
# Tasarim: Ates Ulkesinin batisinda, yoldan 4.5 km uzak ormanli tepelerde gizli bir kirectasi CUKURU (yukaridan isik iner, dibi sulak):
# kuzey duvarinda sarmasikli pembe tugla yikik cephe (ry_cephe), buyuk kemerden karanlik yesil magara salonuna girilir (ak yilan bilgesi orada).
# Cukurun cevresi soluk kirectasi yarlar; guneyden daracik bir patika iner. Yilan bilgesinin konumu contract_realms.gd realm_pos ile ayni.
class P12:
    ad = 'ryuchi'; P = np.array([-5500., -2000.]); RF, RR = 62., 80.   # cukur merkezi, taban / kenar yaricapi
    R = (-5500. - 200., -2000. - 200., -5500. + 200., -2000. + 200.)

    def __init__(s):
        s.H0 = float(bil(H, np.array([s.P[0]]), np.array([s.P[1]]))[0]); s.F = s.H0 - 24.
        s.CF = s.P + np.array([0., -58.]); s.CI = s.CF + np.array([0., -36.]); s.CO = s.CF + np.array([0., -46.])   # cephe, salon ic / dis kabuk merkezi
        print('ryuchi cukur', s.P, 'kenar', round(s.H0, 1), 'taban', round(s.F, 1), 'salon', s.CI)

    def r(s, x, z): return np.hypot(np.asarray(x, float) - s.P[0], np.asarray(z, float) - s.P[1]) + 6 * (fbm(x, z, 40, 1201) - .5)

    def w(s, x, z): return ss(s.RR + 110, s.RR + 40, s.r(x, z))

    def yer(s, x, z, h, rd):
        x = np.asarray(x, float); z = np.asarray(z, float); r = s.r(x, z)
        a = np.arctan2(x - s.P[0], z - s.P[1])   # 0 = guney
        patika = ss(.16, .06, np.abs(a)) * ss(s.RR + 80, s.RF - 10, r)   # guneyden inen patika
        derin = ss(s.RR, s.RF, r)
        ic = np.maximum(ss(31, 28, np.hypot(x - s.CI[0], z - s.CI[1])), ss(35, 33, np.hypot(x - s.CO[0], z - s.CO[1])))   # magara salonu tabani
        ic = np.maximum(ic, (np.abs(x - s.CF[0]) < 8) * (z < s.CF[1] + 2) * (z > s.CI[1]))   # tunel
        taban = s.F + 1.2 * (fbm(x, z, 14, 1203) - .5)
        egim = s.F + (s.H0 - s.F) * np.clip((r - s.RF) / (s.RR + 80 - s.RF), 0, 1)
        dis = h * (1 - s.w(x, z)) + s.H0 * s.w(x, z)
        y = dis + (taban - dis) * derin
        y = y + (egim - y) * patika * (r > s.RF)
        return y + (taban - y) * ic

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):   # kenarda sik orman; cukur tabani sulak, cipak toprak + yosun
        r = s.r(x, z); w = s.w(x, z); d = ss(s.RR + 10, s.RR - 10, r)
        o = .9 * (1 - d); t = .6 * d
        ic = ss(66, 56, np.hypot(np.asarray(x, float) - s.CI[0], np.asarray(z, float) - (s.CI[1] - 10)))   # magara salonu + kubbe ustu: agac yok (kok tavani deler)
        o = o * (1 - ic); t = t + (1. - t) * ic
        return orm * (1 - w) + o * w, top * (1 - w) + t * w

    def kur(s):
        R = random.Random(1212); rr = R.uniform; TT = math.tau; say = {}; P = s.P
        def k(ad, x, z, yaw, sc=1., dz=-1.):
            koy(ad, x, z, yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        k('ry_cephe', s.CF[0], s.CF[1], 0., 1., (0, s.F - .3))
        for i in range(9):   # salon dikitleri
            a = rr(0, TT); q = rr(6, 22); x, z = s.CI[0] + math.sin(a) * q, s.CI[1] + math.cos(a) * q
            if abs(x - s.CI[0]) < 5 and z > s.CI[1]: continue
            k('ry_dikit_a' if i % 2 else 'ry_dikit_b', x, z, rr(0, TT), rr(.8, 1.3), (0, s.F - .3))
        n = 26
        for i in range(n):   # cukur duvari: ice bakan soluk kirectasi yarlar (kuzey cephe ve guney patika haric)
            a = TT * i / n; gx, gz = math.sin(a), math.cos(a)   # a=0 guney
            if abs(math.atan2(gx, -gz)) < .55 or abs(a) < .22 or abs(a - TT) < .22: continue
            x, z = P[0] + gx * (s.RF + 14), P[1] + gz * (s.RF + 14)
            k(R.choice(('cliff_crag_pale_a', 'cliff_crag_pale_b', 'cliff_crag_pale_c')), x, z, math.atan2(-gx, -gz), rr(.4, .5), (0, s.F - 2))
        for i in range(70):   # sulak taban: saz, egrelti, yosunlu taslar
            a = rr(0, TT); q = rr(0, s.RF - 6); x, z = P[0] + math.sin(a) * q, P[1] + math.cos(a) * q
            if abs(x - s.CF[0]) < 14 and z < s.CF[1] + 16: continue
            k(R.choice(('gc_reeds_a', 'gc_reeds_b', 'gc_water_swamp_reeds', 'gc_fern_a', 'gc_falls_fern_large')), x, z, rr(0, TT), rr(.9, 1.6), (0, s.F - .1))
        for i in range(22):   # kenardan sarkan / cukur cevresi agaclar
            a = rr(0, TT); q = rr(s.RR + 8, s.RR + 60); x, z = P[0] + math.sin(a) * q, P[1] + math.cos(a) * q
            if math.hypot(x - s.CI[0], z - (s.CI[1] - 10)) < 62: continue   # magara kubbesinin ustu: kok tavani deler
            k(R.choice(('flora_giant_forest_a', 'flora_giant_forest_b', 'flora_giant_forest_c')), x, z, rr(0, TT), rr(.7, 1.), -1.)
        SIS.append([P[0], P[1], s.F + 3., s.RF, s.RF, 1])
        lmk('ryuchi', 'Ryūchidō', s.CI[0], s.CI[1], 120.)
        print('ryuchi esya', sum(say.values()), say)


ELR.append(P12())
