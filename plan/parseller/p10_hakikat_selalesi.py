# Parsel 10 — Kaplumbaga Ada + Kabuk Pinari (kendi tasarimimiz): yuzen dev kaplumbaganin sirtinda, dort basamakli kaya tepeden inen dere ve ayak havuzu.
# canavari kontrol egitiminin ilk adimi burada yapilir. His: kiyidan su ustunde kosup vardigin, sirtinda orman tasiyan sakin bir dev.
# Yer: kabugun her levhasi basamakli bir yesil teras, aralarindaki oluklar patika (bicim: plan/ada_kabuk.py, model: plan/blender/ozel2/ada*.py).
# Akis: iskele -> kabuga oyulu yokus -> han avlusu -> selale duzlugu (en tepe) -> iki yana tapinak ve cayir -> onde kaplumbaganin basina bakan seyir tasi,
# arkada bambuluk. Once (2026-12-23'e kadar) bu parselin temizligi kaplumbaganin kendisini siliyordu; artik adanin tamami burada.
import ada_kabuk as AK


class P10:
    ad = 'hakikat_selalesi'; lmk_id = 'turtle_island'; X, Z, YAW = 24080., -13200., math.radians(230.)   # iskele tarafi (+b) kiyiya bakar
    R = (24080. - 260., -13200. - 260., 24080. + 260., -13200. + 260.)

    def __init__(s): s.PAT = cKDTree(np.vstack([np.linspace(a, b, 24) for a, b in AK.RAMPA])); print('kaplumbaga ada', s.X, s.Z)

    def w(s, x, z): return ss(250, 235, np.hypot(np.asarray(x, float) - s.X, np.asarray(z, float) - s.Z))

    def yer(s, x, z, h, rd): return h - 14. * ss(240, 150, np.hypot(np.asarray(x, float) - s.X, np.asarray(z, float) - s.Z))   # altindaki deniz derin

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su): return orm, top

    def kur(s):   # model uzayi (x basa, y yana): on = -y
        R = random.Random(1010); rr = R.uniform; say = {}; dolu = [(0, -6, 27.), (0, 24, 26.), (44, -70, 14.), (-55, 3, 12.), (106, 0, 9.), (-32, -72, 12.)]
        def k(ad, x, y, yw=None, sc=1., d=-.3, kot=None):
            koy(ad, *donuk(s.X, s.Z, s.YAW, x, -y), s.YAW + (rr(0, math.tau) if yw is None else yw), sc, ('su', (float(AK.KAB(float(x), float(y))) if kot is None else kot) + d)); say[ad] = say.get(ad, 0) + 1
        k('oz_kaplumbaga', 0, 0, 0., 1., 0., 0.); k('rural_dock', 23.2, -131, 0., 1., 1.2, 0.)
        k('oz_ada_pinar', 0, 0, 0., 1., 0., 0.); k('rural_inn_kaya', 44, -70, math.pi / 2 * -1, 1., .1); k('rural_shrine', -55, 3, math.pi / 2, 1., .1); k('rural_monument', 106, 0, math.pi / 2, 1., .1); k('rural_camp', -32, -72, 0., 1., .1)
        for x, y, yw in ((29.5, -96, 0.), (2, -24, 0.)): k('sm_torii', x, y, yw, .8, -.1)
        for q in np.arange(1., 33., 2.4):   # derenin iki kiyisinda yosunlu kayalar, golcuklerin basinda egrelti
            for sg in (-1, 1):
                x = float(AK.su_yolu(q)) + sg * rr(4.1, 5.6); k(R.choice(GRA), x, q + rr(-.6, .6), None, rr(.22, .5), -.35)
                if R.random() < .55: k(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_moss_mound_a')), x + sg * rr(1.4, 2.6), q + rr(-1, 1), None, rr(.8, 1.3), -.1)
        for i in range(15):   # havuzun kenar taslari; on taraf (yolun geldigi yer) acik
            t = math.tau * i / 15 + rr(-.1, .1)
            if math.sin(t) > -.62: k(R.choice(GRA), AK.HAVUZ[0] + math.cos(t) * (AK.HAVUZ[2] + 1.3), AK.HAVUZ[1] + math.sin(t) * (AK.HAVUZ[3] + 1.2), None, rr(.25, .5), -.3)
        k('flora_giant_forest_a', -13, 41, 0., .8, -.8); k('momiji_big_a', 11, 38, 1., 1., -.5); k('flora_pine_jp_a', 15, 24, 2., .9, -.5); k('flora_pine_jp_b', -14, 22, 0., .9, -.5)
        for a, b in AK.RAMPA:   # yolun iki yaninda tas fenerler
            a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); [k('stone_toro', *(a + (b - a) * t + n * sg * 3.), None, 1., -.1) for t, sg in ((.2, 1), (.8, -1))]
        for x, y, yw in ((9, -24, math.pi), (-10, -24, math.pi), (113, -5, -math.pi / 2), (113, 5, -math.pi / 2)): k('bench_red', x, y, yw, 1., 0.)
        # agaclar: levha basina kendi korusu
        KORU = {0: (('flora_bambu_A', 'flora_bambu_B', 'flora_bambu_C'), 3.2, 46), 1: (('momiji_big_a', 'momiji_big_b', 'flora_pine_jp_a'), 7., 12), 2: (('flora_giant_forest_a', 'flora_giant_forest_b', 'flora_giant_forest_c'), 13., 7), 3: (('flora_mese_A', 'flora_maple_a'), 11., 6), 4: (('flora_pine_jp_a', 'flora_pine_jp_b'), 6.5, 10), 5: (('flora_broadleaf_a', 'flora_broadleaf_b', 'flora_mese_A'), 6.5, 22),
                6: (('flora_giant_forest_b', 'flora_giant_forest_c', 'flora_broadleaf_a'), 10., 12), 7: (('flora_giant_forest_a', 'flora_broadleaf_b', 'flora_mese_A'), 9., 13), 8: (('flora_broadleaf_a', 'flora_pine_jp_b', 'flora_mese_B'), 6.5, 22), 9: (('flora_broadleaf_b', 'flora_maple_b', 'flora_mese_A'), 6.5, 22), 10: (('flora_mese_A', 'flora_broadleaf_a'), 7., 10), 11: (('flora_pine_jp_a', 'momiji_big_c'), 7., 9), 12: (('flora_pine_jp_a', 'flora_pine_jp_b', 'momiji_big_b'), 6.5, 18)}
        for no, (T, ara, adet) in KORU.items():
            n = 0
            for _ in range(adet * 40):
                x, y = AK.LEV[no] + np.array([rr(-34, 34), rr(-36, 36)]); q, e, f = AK.levha(x, y)
                if int(q) != no or e < 5.2 or s.PAT.query((x, y))[0] < 5.5 or any(math.hypot(x - a, y - b) < c + ara * .45 for a, b, c in dolu): continue
                dolu.append((x, y, ara * .55)); k(R.choice(T), x, y, None, rr(.85, 1.2), -.5); n += 1
                if n >= adet: break
        for _ in range(26):   # teras kenarlarinda yosunlu kayalar
            x, y = rr(-125, 125), rr(-90, 90); q, e, f = AK.levha(x, y)
            if not 3 < e < 9 or s.PAT.query((x, y))[0] < 5: continue
            k(R.choice(GRA), x, y, None, rr(.5, 1.1), -.5)
        for _ in range(900):   # ot, egrelti, cicek: olukta golge bitkisi, teraslarda cayir
            x, y = rr(-135, 135), rr(-100, 100); q, e, f = AK.levha(x, y)
            if f > .85 or s.PAT.query((x, y))[0] < 2.6 or any(math.hypot(x - a, y - b) < c * .82 for a, b, c in dolu[:6]): continue
            if e < 3.4: R.random() < .45 and k(R.choice(('gc_fern_a', 'gc_fern_b', 'gc_moss_mound_a', 'gc_moss_mound_b')), x, y, None, rr(.7, 1.2), -.1)
            elif 4.6 < e < 7.2 or 9.6 < e < 13 or e > 15.6: k(R.choice(('gc_grass_tall_a', 'gc_grass_tall_b', 'gc_grass_seedhead', 'gc_clover_patch', 'gc_flowers_wild_a', 'gc_flowers_wild_b', 'gc_fern_a', 'bush_a')), x, y, None, rr(.8, 1.35), -.1)
        for _ in range(60):   # kenar levhalari: deniz ruzgarinda birkac bodur cam ve kiyi otu
            t = rr(0, math.tau); f = rr(.9, .97); x, y = math.cos(t) * AK.A * f, math.sin(t) * AK.B * f
            if s.PAT.query((x, y))[0] < 9 or (abs(y) < 26 and abs(x) > 100): continue
            k('pine_coast_wind_a' if R.random() < .14 else R.choice(('gc_water_beach_grass', 'gc_moss_mound_a', 'gc_wind_shrub_a')), x, y, None, rr(.7, 1.1), -.3)
        lmk('turtle_island', 'Kaplumbağa Ada', s.X, s.Z, 230.); print('kaplumbaga ada esya', sum(say.values()), say)


ELR.append(P10())
