# PARSEL 5 - SAMURAY KOPRUSU (Demir Ulkesi kiyisi; refs/places/samuray_koprusu, bolum 208). plan/parsel.py icinde calisir.
# Ana fikir: sari yarlarin arasindaki derin bogazi baraj gibi kapatan mavi-gri tas kopru; kapisi yarin dibindeki sahanliga acilir, altinda dere ve koni kayalar.
# Anayoldan kopruye patika cikar; kapi ucundan ikinci patika bogazin dibine iner (dovus hem ustte hem altta gecer). Kar yok: ulkenin kiyisi.
class P05:
    ad = 'samuray_koprusu'; R = (10380., -27000., 11120., -26270.); M = np.array([10771., -26605.]); t = np.array([-.5592, .8290]); n = np.array([.8290, .5592]); YD = 62.; LB = 72.   # t: kopru boyu (+ guneybati), n: bogaz boyu (+ anayola dogru)
    YOL1 = [(10725., -26537.), (10688., -26485.), (10680., -26415.), (10706., -26350.), (10748., -26300.)]   # guneybati sahanligi -> anayol

    def __init__(s):
        q = lambda u, v: tuple(s.M + s.t * u + s.n * v); s.YOL2 = [q(-84, 0), q(-86, -55), q(-80, -115), q(-62, -175), q(-34, -235)]
        s.Y = []
        for P, y0, y1 in ((s.YOL1, s.YD, float(YAH[int(AG.query(s.YOL1[-1])[1])])), (s.YOL2, s.YD, float(bil(H, np.array([s.YOL2[-1][0]]), np.array([s.YOL2[-1][1]]))[0]) + 1.5)):
            P = np.array(P); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = np.linspace(0, d[-1], 90); s.Y.append((cKDTree(np.c_[np.interp(k, d, P[:, 0]), np.interp(k, d, P[:, 1])]), np.interp(k, [0, 14, d[-1]], [y0, y0, y1])))
        print('samuray patika uclari', [round(float(y[-1]), 1) for _, y in s.Y])

    def w(s, x, z): a, b, c, d = s.R; return ss(0, 90, x - a) * ss(0, 90, c - x) * ss(0, 60, d - z) * ss(0, 90, z - b)
    def st(s, x, z): return (x - s.M[0]) * s.t[0] + (z - s.M[1]) * s.t[1], (x - s.M[0]) * s.n[0] + (z - s.M[1]) * s.n[1]

    def yer(s, x, z, h, rd):
        w = s.w(x, z) * ss(10, 40, rd); u, v = s.st(x, z); au = np.abs(u) + 7 * (fbm(x, z, 30, 501) - .5) * ss(8, 24, np.abs(v)); a = ss(190, 130, np.abs(v)) * w
        ku = np.minimum(h, 9.) ; yz = ku + (s.YD - ku) * ss(50, 64, au)                                                              # dik bogaz duvari
        ar = np.where(u < 0, np.maximum(h, s.YD + 44), np.maximum(h, s.YD + 10 * ss(40, 90, np.abs(v)))); yz = np.where(au > 92, s.YD + (ar - s.YD) * ss(96, 112, au + 5 * (fbm(x, z, 22, 503) - .5)), yz); yz = np.where(au < 44, np.where(h > 9, 9 + (h - 9) * .15, h), yz); h = h * (1 - a) + yz * a
        for T, Y in s.Y:
            d, i = T.query(np.stack([x, z], -1).reshape(-1, 2)); d = d.reshape(x.shape) + 2.4 * (fbm(x, z, 14, 505) - .5); y = Y[i].reshape(x.shape); m = (1 - ss(4.5, 5 + np.clip(1.15 * np.abs(h - y), 3, 40), d)) * s.w(x, z); h = h * (1 - m) + y * m
        return h

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z); u, v = s.st(x, z); yk = w * ss(260, 200, np.abs(v)) * ss(190, 140, np.abs(u)); t = np.maximum(top, .42 * yk * ss(.40, .55, fbm(x, z, 26, 507)))
        for T, Y in s.Y: d = T.query(np.stack([x, z], -1).reshape(-1, 2))[0].reshape(x.shape); t = np.maximum(t, .9 * ss(4.4, 2.6, d + 1.6 * (fbm(x, z, 7, 509) - .5)) * (w > .02))
        return orm * (1 - ss(.02, .3, w)), t

    def kur(s):
        R = random.Random(505); rr = lambda a, b: R.uniform(a, b); T = math.tau; P = lambda u, v: s.M + s.t * u + s.n * v; yw = math.atan2(-s.t[1], s.t[0]); bak = lambda a, b: math.atan2(b[0] - a[0], b[1] - a[1]); yolda = lambda p, m: min(k.query(p)[0] for k, _ in s.Y) < m
        for i in range(6): p = P(-60 + 24 * i, 0); koy('sk_govde', p[0], p[1], yw, 1., (0, s.YD + .05 - .002 * (i % 2)))
        for u in (-48, 0, 48):
            for k in (-1, 1): p = P(u, k * 8.2); koy('sk_kule', p[0], p[1], yw, 1., (0, s.YD))
        p = P(-74.5, 0); koy('sk_kapi', p[0], p[1], yw, 1., (0, s.YD + .05))
        j = 0
        for k in (-1, 1):   # bogazin iki duvari: kopruden iki yana
            for v in (-120, -77, -33, 33, 77, 120):
                if k < 0 and v < -100: continue   # dibe inen patika burada
                p = P(k * 60, v); koy('sk_yar_' + 'ab'[j % 2], p[0], p[1], bak(p, P(0, v)) + rr(-.08, .08), rr(1.12, 1.22), (0, s.YD - 56.5)); j += 1
        for v, o in ((-72, 100), (-30, 106), (12, 107), (54, 104), (96, 98)): p = P(-o, v); koy('sk_yar_' + 'ab'[j % 2], p[0], p[1], bak(p, P(-40, v * .7)), rr(.98, 1.1), (0, s.YD - 2.5)); j += 1   # kapinin arkasindaki yar
        for v, b_ in ((58, .42), (92, .5)): p = P(106, v); koy('sk_yar_' + 'ab'[j % 2], p[0], p[1], bak(p, P(40, v)), b_, (0, s.YD - 3)); j += 1
        # yarin tepesinde koku sarkan agaclar (animedeki gibi)
        for o, v, b_ in ((101, -50, 1.1), (103, -8, 1.35), (102, 36, 1.2), (97, 78, 1.)):
            p = P(-o, v); y = s.YD + 48; koy('sk_kok', p[0], p[1], bak(p, P(0, v)), 1.5 * b_, (0, y + .5)); q = P(-o - 2.5, v); koy(('flora_mese_A', 'flora_broadleaf_a', 'flora_mese_B')[int(v) % 3], q[0], q[1], rr(0, T), b_, (0, y - 1.5))
        for u, v, ad, b_ in ((-84, 24, 'a', .62), (-80, 40, 'b', .9), (-88, 52, 'a', .85), (-76, 64, 'c', 1.2), (-82, 84, 'a', .7), (78, 30, 'b', .8), (72, 48, 'c', 1.1), (86, 66, 'a', .6), (74, -26, 'c', 1.), (84, -40, 'b', .75), (-74, -24, 'c', .8)):   # sahanliktaki koni kayalar
            p = P(u, v); yolda(p, 11) or koy('sk_sivri_' + ad, p[0], p[1], rr(0, T), b_, -1.2)
        for u, v, ad, b_ in ((27, 42, 'a', .9), (-29, 56, 'b', 1.1), (22, 78, 'c', 1.3), (-22, 98, 'a', .75), (33, 112, 'b', 1.), (26, -44, 'b', 1.), (-28, -60, 'a', .85), (30, -84, 'c', 1.4), (24, -120, 'a', .8), (-26, -112, 'c', 1.2)):   # bogazin dibindekiler
            p = P(u, v); yolda(p, 11) or koy('sk_sivri_' + ad, p[0], p[1], rr(0, T), b_, -1.5)
        say = 0   # agac ve cali: sahanlik kenarlari, bogaz dibi, patika boyu; kayanin icine degil
        for _ in range(900):
            u, v = rr(-210, 230), rr(-250, 240); p = P(u, v); au = abs(u)
            if not (s.R[0] + 60 < p[0] < s.R[2] - 60 and s.R[1] + 60 < p[1] < s.R[3] - 50) or 46 < au < 72 or (u < 0 and 92 < au < 118) or yolda(p, 6.5) or AG.query(p)[0] < 14 or (abs(v) < 14 and au < 96) or au < 13: continue
            ic = au < 46 or 72 < au < 92; ag = R.random() < (.10 if ic else .34); ad = R.choice(('flora_mese_A', 'flora_broadleaf_a', 'flora_broadleaf_b', 'flora_mese_B')) if ag else R.choice(('flora_shrub_a', 'flora_shrub_c', 'flora_shrub_a', 'kaya_kumtasi_c')); koy(ad, p[0], p[1], rr(0, T), rr(.55, .9) if ag and ic else rr(.8, 1.25), -.25); say += 1
        print('samuray koprusu esya', say)
ELR.append(P05())
