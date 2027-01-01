# PARSEL 18 - OLUM KANYONU (Iwa'nin Chunin sinavi 2. asama alani). plan/parsel.py icinde calisir; dunya koordinati x dogu, z guney.
# Kaynak: Toprak Ulkesi'nin tas igne ormani ve dar bogazlari (refs/sinav/Land_of_Earth.png). Duz bir plato suyla catlamis: catlaklarin icinden yurunur, platolarin ustunden gecitlerle gecilir; ortada genis cukurda kule.
# His: "asagida yolunu kaybedersin, yukarida herkes seni gorur". Kopya degil: col duz ve acik, batak su, ucurum bosluk; burasi labirent.
class P18:
    ad = 'olum_kanyonu'; lmk_id = 'sinav_iwa'; ulke = 'earth'; C = (-12320., -19530.); R = (C[0] - 700, C[1] - 610, C[0] + 700, C[1] + 610); RX, RZ = 520., 440.; ORT = (0., 26., 96., 86.)   # orta cukur: merkez, yari eksenler
    KAPI = (0., 432.)

    def __init__(s):
        R = random.Random(1818); P = []
        for j in range(-6, 7):   # petek gibi dizilip oynatilmis platolar
            for i in range(-6, 7): P.append(((i + .5 * (j % 2)) * 128. + R.uniform(-30, 30), j * 112. + R.uniform(-26, 26), R.choice((31., 36., 41., 46., 52.)) + R.uniform(-2, 2)))
        s.HUC = np.array(P); s.HT = cKDTree(s.HUC[:, :2]); s.TB = None
    def yerel(s, x, z): return np.asarray(x, float) - s.C[0], np.asarray(z, float) - s.C[1]
    def w(s, x, z): a, b, c, d = s.R; x, z = np.asarray(x, float), np.asarray(z, float); n = 60 * fbm(x, z, 150, 751); return ss(0, 90, np.minimum(np.minimum(x - a, c - x), np.minimum(z - b, d - z)) - n)
    def taban(s):   # kanyon tabaninin kotu: girisin (guney) dogal yuksekligine yakin
        if s.TB is None: s.TB = float(np.percentile(bil(H, s.C[0] + np.linspace(-420, 420, 30), np.full(30, s.C[1] + 400.)), 30))
        return s.TB

    def cat(s, x, z):   # catlak icindeyse eksi: duvara isaretli uzaklik; hucre no; kot
        u, v = s.yerel(x, z); u = u + 26 * (fbm(x, z, 70, 753) - .5); v = v + 26 * (fbm(x, z, 70, 755) - .5); d, i = s.HT.query(np.stack([u, v], -1).reshape(-1, 2), k=2); sh = np.shape(u); d = d.reshape(*sh, 2); i = i.reshape(*sh, 2); A, B_ = s.HUC[i[..., 0]], s.HUC[i[..., 1]]
        k = (d[..., 1] ** 2 - d[..., 0] ** 2) / (2 * np.hypot(A[..., 0] - B_[..., 0], A[..., 1] - B_[..., 1]) + 1e-6); g = 10.5 + 9 * ss(.38, .66, fbm(x, z, 120, 757)); e = k - g + 5 * (fbm(x, z, 17, 759) - .5)
        U, V_ = s.yerel(x, z); a, b, rx, rz = s.ORT; q = (np.hypot((U - a) / rx, (V_ - b) / rz) - 1) * rz + 13 * (fbm(x, z, 30, 761) - .5); e = np.minimum(e, q); y = (np.hypot(U / s.RX, V_ / s.RZ) - 1) * 460. + 24 * (fbm(x, z, 80, 763) - .5)   # y > 0: labirentin disi
        g2 = np.where(V_ > 300, np.abs(U + 14 * np.sin(V_ / 40.) * ss(470, 440, V_)) - 13. - 40. * ss(440, 462, V_), 99.); e = np.where(y > -26, np.maximum(e, y + 26), e); e = np.minimum(e, g2); return e, A[..., 2], y

    def yer(s, x, z, h, rd):
        w = s.w(x, z); e, kot, y = s.cat(x, z); tb = s.taban() + 2.2 * (fbm(x, z, 60, 765) - .5); hb = np.maximum(h, tb - 6); y2 = y + 60 * (fbm(x, z, 100, 779) - .5); U, V_ = s.yerel(x, z)
        ust = tb + kot + 5 * (fbm(x, z, 46, 767) - .5); ust = ust * (1 - ss(-20, 50, y)) + (hb + np.maximum(0, tb + 34 + 16 * fbm(x, z, 120, 769) - hb) * ss(150, 35, y2)) * ss(-20, 50, y)
        p = .3 * ss(0, 3.6, e) + .08 * ss(3.6, 9, e) + .34 * ss(8, 12, e) + .06 * ss(12, 17, e) + .22 * ss(16.5, 20.5, e); g = tb + 1.6 * ss(-5, 0, e) + (ust - tb - 1.6) * p   # iki rafli dik duvar
        a, b, rx, rz = s.ORT; m = ss(1.0, .82, np.hypot((U - a) / rx, (V_ - b) / rz)); g = g * (1 - m) + s.taban() * m; return h * (1 - w) + g * w

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):
        w = s.w(x, z) > .3; u, v = s.yerel(x, z); e, _, y = s.cat(x, z); o = .4 * ss(.52, .64, fbm(x, z, 60, 771)) * ss(26, 44, e) * ss(-60, -10, y); t = np.where(e < 1, .44 + .16 * ss(.4, .6, fbm(x, z, 21, 773)), .15); t = np.maximum(t, .62 * ss(58, 38, np.hypot(u, v - 52) + 8 * (fbm(x, z, 14, 775) - .5))); return np.where(w, o, orm), np.where(w, t, top)

    def kur(s):
        R = random.Random(1819); rr = lambda a, b: R.uniform(a, b); T = math.tau; cx, cz = s.C; say = {}; tb = s.taban()
        def k(ad, u, v, yaw=None, sc=1., dz=-.08): koy(ad, cx + u, cz + v, rr(0, T) if yaw is None else yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        G = np.arange(-600, 601, 4.); GX, GZ = np.meshgrid(G, G[abs(G) <= 520]); E, KT, Y = s.cat(cx + GX, cz + GZ); e_ = lambda u, v: float(E[min(E.shape[0] - 1, max(0, int(round((v + 520) / 4)))), min(E.shape[1] - 1, max(0, int(round((u + 600) / 4))))]); gz, gx = np.gradient(nd.gaussian_filter(E, 1.5), 4.)
        k('iws_kule', 0, 12., 0., 1., -.3)
        for i in range(10): a = i * T / 10 + .31; k('stone_toro', math.sin(a) * 41, 54 + math.cos(a) * 41, a, 1.45)
        for u, v, ad, a, b_ in ((-21, 8, 'konoha_life_crates_sacks', .5, 1.2), (21, 8, 's2_esya_bank', -.4, 1.1), (-19, 26, 's2_esya_bank', -2.4, 1.1), (19, 27, 's2_esya_kupler', 2.4, 1.2)): k(ad, u, v, a, b_)
        p, q = s.KAPI; k('iws_kapi', p - 14 * math.sin(q / 40.), q, 0., 1., -.3); k('rural_camp', p - 30, q + 48, 2.6, .95, -.1); k('iwa_signpost' if 'iwa_signpost' in OLC else 'konoha_life_signpost', p + 15, q + 30, 0., 1.2); [k('s2_esya_bank', p + 22 + i * 4.6, q + 40 + i * 2, .3, 1.15) for i in range(3)]; k('s2_esya_golgelik', p + 32, q + 50, -.5, 1.5)
        # duvar dipleri: dokuntu (duvara gomulen kizil kaya parcalari oyunda yama gibi duruyordu: kaldirildi)
        ag = np.argwhere((E > 5.) & (E < 8.) & (Y < -30)); R.shuffle(ag_ := [tuple(a) for a in ag]); D = []
        for j, i in ag_:
            u, v = float(GX[j, i]), float(GZ[j, i]); ort = math.hypot(u, v - 26) < 150
            if len(D) > 300 or any((u - a) ** 2 + (v - b) ** 2 < (21. if ort else 30.) ** 2 for a, b in D): continue
            n = np.array([gx[j, i], gz[j, i]]); m = np.hypot(*n) + 1e-6
            if m < .35: continue
            D.append((u, v))
            if R.random() < .75: k('talus_canyon', u - n[0] / m * 8, v - n[1] / m * 8, math.atan2(-n[0], -n[1]), rr(.6, 1.25), -.25)
        # platolar arasi ahsap gecitler: karsilikli iki plato kenari ayni kotta ve 30 m'ye uygun aralikta ise
        n = 0; KOP = []
        for i in range(len(s.HUC)):
            for j in s.HT.query(s.HUC[i, :2], k=7)[1][1:]:
                if j <= i or abs(s.HUC[i, 2] - s.HUC[j, 2]) > 4.5: continue
                a, b = s.HUC[i, :2], s.HUC[j, :2]; L = float(np.hypot(*(b - a))); y = (b - a) / L; ts = np.arange(0, L, 2.); es = np.array([e_(*(a + y * t)) for t in ts]); dis = ts[es < 19]
                if len(dis) < 4 or np.ptp(dis) > 74 or np.any(np.hypot(*(a + y * dis.mean() - np.array([0, 26]))) < 120) or np.hypot(*((a + b) / 2) / (s.RX, s.RZ)) > .86: continue
                o = a + y * (dis.min() + dis.max()) / 2; uz = float(np.ptp(dis)) + 7; KOP.append((o, uz)); k('bridge_rope_suspension' if uz > 40 else 'iw_kopru', o[0], o[1], math.atan2(-y[1], y[0]), uz / (48.3 if uz > 40 else 30.), (0, tb + (s.HUC[i, 2] + s.HUC[j, 2]) / 2 + .8)); n += 1
        # tas igne ormani: plato ustlerinde kume kume, cukurun kiyisinda; tabanda yer yer tek igne
        N = [];
        for _ in range(9000):
            if len(N) > 150: break
            u, v = rr(-500, 500), rr(-420, 420); e = e_(u, v); f = float(fbm(np.array(cx + u), np.array(cz + v), 105, 777))
            if (u / s.RX) ** 2 + (v / s.RZ) ** 2 > .96 or not (e > 30 and f > .5 or -1 > e > -9 and R.random() < .03) or math.hypot(u, v - 26) < 118 or abs(u) < 26 and v > 290: continue
            sc = rr(.35, .95) if e > 0 else rr(.22, .4); m = R.choice(('rock_needle_karst_a', 'rock_needle_karst_c', 'rock_needle_karst_b', 'iwa_rock_spire_a')); r = 11 * sc * (1.3 if m == 'iwa_rock_spire_a' else 1)
            if any((u - a) ** 2 + (v - b) ** 2 < (r + t + 3) ** 2 for a, b, t in N) or any(math.hypot(u - o[0], v - o[1]) < uz / 2 + r + 3 for o, uz in KOP): continue
            N.append((u, v, r)); k(m, u, v, None, sc, -2.2 * sc)
        # taban: dokuntu, kuru agac, diken; raflarda ot; magara agizlari
        for _ in range(5200):
            u, v = rr(-560, 560), rr(-480, 470); e = e_(u, v)
            if math.hypot(u, v - 40) < 62 or abs(u) < 12 and v > 400: continue
            z = R.random()
            if e < -1.5 and z < .16: k(R.choice(('gc_earth_scree', 'gc_earth_scree', 'gc_earth_grass_b', 'gc_earth_thistle', 'gc_grass_dry_a')), u, v, None, rr(1., 2.), -.06)
            elif -4.5 < e < 0 and z < .24: k('kaya_kanyon_' + R.choice('abc'), u, v, None, rr(.35, 1.1), -.35)
            elif e > 24 and z < .3: k(R.choice(('gc_earth_grass_a', 'gc_earth_grass_b', 'gc_earth_edelweiss', 'gc_earth_lichen_crust', 'gc_earth_thistle')), u, v, None, rr(1., 2.1), -.06)
            elif e > 27 and z > .985: k(R.choice(('flora_pine_jp_a', 'flora_pine_jp_b', 'dead_tree_ame_b')), u, v, None, rr(.7, 1.1), -.4)
        # kamp yerleri: tabanin genis kavsaklari (duvara en uzak 8 nokta), birbirinden uzak
        KM = []
        for j, i in sorted(map(tuple, np.argwhere((E < -13) & (Y < -60) & (np.hypot(GX, GZ - 26) > 165))), key=lambda t: E[t]):
            u, v = float(GX[j, i]), float(GZ[j, i])
            if all(math.hypot(u - a, v - b) > 150 for a, b in KM) and not (abs(u) < 60 and v > 330): KM.append((u, v))
            if len(KM) >= 8: break
        for i, (u, v) in enumerate(KM): i % 2 or k('stone_toro', u + 6, v - 5, None, 1.2); i % 3 or k('konoha_life_crates_sacks', u - 6, v + 4, None, 1.2)
        s.SINAV = dict(merkez=[cx, cz], giris=[cx - 14 * math.sin(q / 40.), cz + q - 26], kamp=[[cx + a, cz + b] for a, b in KM])
        lmk(s.lmk_id, 'Ölüm Kanyonu', cx, cz, 470.); print('olum kanyonu taban %.0f' % tb, 'gecit', n, 'kamp', len(KM), say)


ELR.append(P18())
