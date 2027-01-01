# PARSEL 6 - BES MUHUR KANYONU: Akatsuki siginagi (Nehir Ulkesi bati ucu, Ruzgar siniri; refs/places/bes_muhur). plan/parsel.py icinde calisir.
# Ana fikir: ovanin icinden yukselen ormanli kaya yaylasi; nehir onu dik, blok blok soluk haki duvarlarla ikiye yarar. Kuzeybati duvarinin
# oyugunda 禁 muhurlu dev kaya + torii (oyun koyar: akatsuki_cave.gd, yeri WorldAkatsuki.CAVE). Nehir yukarida duvarin dibinden kaynar;
# asagida kanyon agzi ovaya acilir. Kiyilarda yari devrik cit, kubbe kayalar, duvar diplerinde agaclar.
# Karsi (guneydogu) yaylada Deidara kovalamacasinin orman vadisi: sik uzun agaclar, devrik kutukler.
class P06:
    ad = 'bes_muhur'; kumsuz = 1; ulke = 'rivers'; YF = 1.6; HD = 42.; VD = -38.; VO = 46.; U0 = -206.; U1 = 262.   # VD / VO: kapi tarafi / karsi duvar yuzu (nehir eksenine gore)
    KAPI_T = 200.   # nehir boyunca (kaynaktan) kapinin yeri

    def __init__(s):
        L_ = json.load(open(W + 'nehirler.json'))[127]
        Q = np.array([(x, -y, g) for x, y, z_, g in L_]); t = np.r_[0, np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))]; tt = np.arange(0, t[-1], 8.); Q = np.c_[[np.interp(tt, t, Q[:, i]) for i in range(3)]].T
        Q[:, 0] += 13 * np.sin(tt / 61) * ss(0, 80, tt) * ss(0, 80, t[-1] - tt); Q[:, 1] += 13 * np.cos(tt / 47) * ss(0, 80, tt) * ss(0, 80, t[-1] - tt)   # parsel.py nehir kivrimi ile ayni
        Q = Q[:135]; P = Q[:, :2]; T = np.gradient(P, axis=0); T = nd.gaussian_filter1d(T, 3, axis=0, mode='nearest'); T /= np.hypot(*T.T)[:, None]
        s.P, s.T, s.N = P, T, np.c_[T[:, 1], -T[:, 0]]; s.S = np.arange(len(P)) * 8. - s.KAPI_T; s.K = cKDTree(P)
        k = int(s.KAPI_T / 8); s.M = P[k]; f = s.N[k]; s.KAPI = s.M + f * (s.VD + 3.2); s.KAPI_YAW = math.atan2(f[0], f[1])
        xs = [s.M[0] + a * s.T[k][0] + b * f[0] for a in (-560, 560) for b in (-420, 420)]; zs = [s.M[1] + a * s.T[k][1] + b * f[1] for a in (-560, 560) for b in (-420, 420)]
        s.R = (min(xs), min(zs), max(xs), max(zs))
        print('bes muhur kapi', s.KAPI.round(1), 'yaw', round(s.KAPI_YAW, 4), 'kare', s.R)

    def uv(s, x, z):   # nehir boyu (kapiya gore) + yana uzaklik (+ karsi taraf); uclarda tegetle uzar
        p = np.stack([x, z], -1).reshape(-1, 2); i = s.K.query(p)[1]; d = p - s.P[i]
        return (s.S[i] + (d * s.T[i]).sum(1)).reshape(x.shape), (d * s.N[i]).sum(1).reshape(x.shape)

    def w(s, x, z):
        u, v = s.uv(np.asarray(x, float), np.asarray(z, float)); return ss(560, 470, np.abs(u - 60)) * ss(420, 340, np.abs(v))

    def yayla(s, x, z, u, v):   # yayla tepesi ve yamaclari: icten 42 m, disa dogru ovaya iner (asinmis kenar)
        e = 60 * (fbm(x, z, 90, 601) - .5) + 20 * (fbm(x, z, 30, 611) - .5); r = ((np.abs(u + 4) / 386) ** 3 + (np.abs(v) / 330) ** 3) ** (1 / 3); ic = ss(1.0, .72, r + e / 330)
        tep = s.YF + s.HD + 2.2 * (fbm(x, z, 60, 603) - .5) + 4 * ss(200, 320, np.abs(v)) * 0
        vadi = 14 * ss(40, 0, np.abs(v - 150 - 18 * np.sin(u / 70))) * ss(-260, -200, u) * ss(250, 200, u)   # karsi yayladaki kovalamaca vadisi
        return tep - vadi, ic

    def yer(s, x, z, h, rd):
        u, v = s.uv(x, z); w = ss(560, 470, np.abs(u - 60)) * ss(420, 340, np.abs(v)); tep, ic = s.yayla(x, z, u, v)
        yt = h * (1 - ic) + tep * ic
        # kanyon: duvar yuzlerinin 4,5 m arkasina kadar taban (duvar modeli ortuyor); bas duvari (kaynak) ve asagi agiz
        icv = (v > s.VD - 4.5) & (v < s.VO + 4.5) & (u > s.U0 - 4.5)
        taban = s.YF + .8 * (fbm(x, z, 18, 605) - .5) * ss(9, 16, np.abs(v)) + .6 * ss(12, 30, np.abs(v))
        asagi = u > s.U1 - 4.5   # agizdan sonra ova: yayla ucu bas duvarlarla biter
        yt = np.where(icv, taban, yt); yt = np.where(asagi & (np.abs(v) < 266), np.minimum(yt, np.maximum(h, s.YF + .4 * ss(20, 90, np.abs(v)))), yt)
        return h * (1 - w) + yt * w

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):
        u, v = s.uv(x, z); w = s.w(x, z); tep, ic = s.yayla(x, z, u, v); icv = (v > s.VD - 4) & (v < s.VO + 4) & (u > s.U0 - 4) & (u < s.U1)
        o = np.where(icv, .05, ic * (.75 + .25 * ss(.3, .6, fbm(x, z, 40, 607)))) ; o = np.maximum(o, ss(40, 10, np.abs(v - 150)) * ic * .95)
        t = np.where(icv, .55 * ss(.35, .6, fbm(x, z, 12, 609)) * ss(8, 14, np.abs(v)) + .35 * ss(14, 9, np.abs(v)), .12 * ss(.55, .7, fbm(x, z, 25, 613)))   # otomatik patika boyasi yaylada yok
        return orm * (1 - w) + o * w, top * (1 - w) + t * w

    def kur(s):
        R = random.Random(606); rr = R.uniform; TT = math.tau; yw = lambda f: math.atan2(f[0], f[1])
        def at(u, v):   # kapiya gore nehir boyu u, yana v -> dunya noktasi + o noktadaki karsi yon (nehre bakis)
            i = int(np.clip(round((u + s.KAPI_T) / 8), 0, len(s.P) - 1)); q = s.P[i] + s.T[i] * (u - s.S[i]) + s.N[i] * v; return q, s.T[i], s.N[i]
        # duvarlar: kapi tarafi (nehre +N bakar) ve karsi taraf (-N bakar); kapi modulu oyunun, burada bosluk
        say = 0
        for yan, vv in ((-1, s.VD), (1, s.VO)):
            u = s.U0 + 20
            while u < s.U1 - 18:
                if yan < 0 and abs(u) < 30: u += 46; continue
                q, t_, n_ = at(u, vv); ad = 'bm_duvar_y' if (yan > 0 and abs(u - 92) < 23) else ('bm_duvar_a' if say % 2 else 'bm_duvar_b')
                koy(ad, q[0], q[1], yw(-n_ * yan), rr(.97, 1.04), (0, s.YF - .4)); say += 1; u += rr(42, 45)
        for vv in (s.VD + 18, s.VD + 58, s.VO - 14):   # bas duvar: nehir burada duvarin dibinden kaynar (asagiya bakar)
            q, t_, n_ = at(s.U0, vv); koy('bm_duvar_' + 'ab'[int(vv) % 2], q[0], q[1], yw(t_), 1.02, (0, s.YF - .4))
        for vv0, vv1 in ((s.VD, -260), (s.VO, 260)):   # yayla ucu: agizdan sonra ovaya bakan duvarlar
            for k in range(5):
                vv = vv0 + math.copysign(k * 44 + 22, vv1); q, t_, n_ = at(s.U1, vv); koy('bm_duvar_' + 'ab'[k % 2], q[0], q[1], yw(t_), 1.0, (0, s.YF - .4))
        # kiyi citleri: iki kiyida su kenarinda yer yer, bazi kirik; kapinin onu acik
        for yan in (-1, 1):
            u = s.U0 + 30
            while u < s.U1 - 10:
                if R.random() < .62 and not (yan < 0 and abs(u) < 22):
                    q, t_, n_ = at(u, yan * rr(10.5, 12.5)); koy('bm_cit_y' if R.random() < .3 else 'bm_cit', q[0], q[1], yw(n_) + rr(-.12, .12), 1., -.1)
                u += 7.4 if R.random() < .7 else rr(16, 30)
        # kubbe kumlu kayalar: kiyilarda, duvar dibine yakin
        for i in range(11):
            yan = (-1, 1)[i % 2]; u = rr(s.U0 + 20, s.U1 - 20); vv = rr(16, (-s.VD if yan < 0 else s.VO) - 6) * yan
            if yan < 0 and abs(u) < 30: continue
            q, _, _ = at(u, vv); koy('bm_tumsek_' + 'ab'[i % 3 == 0], q[0], q[1], rr(0, TT), rr(.8, 1.25), -.8)
        # duvar diplerinde ve kiyida agaclar (kaynak: duvar onunde genis yaprakli agaclar), kapinin onu acik
        for i in range(34):
            yan = (-1, 1)[i % 2]; u = rr(s.U0 + 10, s.U1 - 8); vv = ((-s.VD if yan < 0 else s.VO) - rr(4, 11)) * yan
            if yan < 0 and abs(u) < 34: continue
            q, _, _ = at(u, vv); koy(R.choice(('flora_broadleaf_a', 'flora_broadleaf_b', 'flora_mese_A', 'flora_kestane_A', 'flora_maple_a')), q[0], q[1], rr(0, TT), rr(.8, 1.2), -.3)
        for i in range(60):
            yan = (-1, 1)[i % 2]; u = rr(s.U0 + 6, s.U1 - 6); vv = ((-s.VD if yan < 0 else s.VO) - rr(2, 16)) * yan
            if yan < 0 and abs(u) < 26: continue
            q, _, _ = at(u, vv); koy(R.choice(('flora_shrub_a', 'flora_shrub_b', 'flora_shrub_c', 'grass_tuft')), q[0], q[1], rr(0, TT), rr(.8, 1.4), -.2)
        # duvar ust kenari: kenardan tasan calilar ve agaclar (kaynak: ustte orman, kenara sarkan cali)
        for yan, vv in ((-1, s.VD), (1, s.VO)):
            u = s.U0
            while u < s.U1:
                q, _, _ = at(u, vv - yan * rr(7, 12)); koy(R.choice(('flora_shrub_a', 'flora_shrub_c', 'flora_shrub_b')), q[0], q[1], rr(0, TT), rr(1.3, 2.0), -.3)   # yer yuksekligine (mutlak kot havada birakiyordu)
                if R.random() < .55: q, _, _ = at(u + rr(-4, 4), vv - yan * rr(13, 22)); koy(R.choice(('flora_broadleaf_a', 'flora_mese_B', 'flora_kestane_B', 'flora_broadleaf_c')), q[0], q[1], rr(0, TT), rr(.9, 1.3), -.3)
                u += rr(6, 11)
        # kovalamaca vadisi: sik uzun agaclar + devrik dev kutukler (bir kismi vadinin ustune kopru gibi)
        for i in range(16):
            u = rr(-230, 220); q, t_, n_ = at(u, 150 + 18 * math.sin(u / 70) + rr(-12, 12)); a = yw(t_) + (math.pi / 2 if i % 3 == 0 else rr(-.5, .5))
            koy('log_fallen_giant', q[0], q[1], a, rr(.7, 1.1), -.6)
        for i in range(70):
            u = rr(-250, 240); vv = 150 + 18 * math.sin(u / 70) + rr(-46, 46); q, _, _ = at(u, vv)
            koy(R.choice(('flora_giant_forest_a', 'flora_giant_forest_b', 'flora_giant_forest_c', 'tree_konoha_young_a', 'flora_ladin_A')), q[0], q[1], rr(0, TT), rr(.8, 1.15), -.4)
        # nehir (elle parselin icindeki nehir parsel.py'de silinir; burada kendi suyu): kanyonda genis + kiyidan 1 m asagi, agizdan sonra dogal nehre iner
        u = s.S; lv = s.YF - 1.0 - .55 * ss(s.U1, s.U1 + 220, u); hw = 7.3 + 3.7 * ss(s.U1 + 160, s.U1 - 20, u) * ss(s.U0 - 8, s.U0 + 30, u)
        DERE.append(np.c_[s.P, lv, hw])
        print('bes muhur esya', say, 'nehir', len(s.P))


ELR.append(P06())
