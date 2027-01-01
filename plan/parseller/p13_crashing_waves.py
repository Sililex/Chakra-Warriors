# Parsel 13 — Crashing Waves Coast (Storm 4 sahnesi). Kaynak: sahne arka plani (_tmp/kopru/vid/crash*.png): dalgalarin surekli carptigi kayalik
# kiyi, soluk pembe-mor tabakali kaya, denizden yukselen kaya sutunlari, yukari firlayan beyaz kopuk. Yer: Dalga Ulkesinin guneydogu kiyisi
# (kiyiya dik inen tek yer; koyden 3 km). Tasarim: tepede cayirli yayla -> tabakali kiyi yarlari -> dalgalarin vurdugu yassi kaya sekileri ->
# derinlesen deniz ve icinde kaya sutunlari; dalga vuran her kayada kopuk patlar (parsel.gd DALGA). Yarlarin arasindan sekiye inen patika.
class P13:
    ad = 'crashing_waves'; C = np.array([1760., 21568.]); D = np.array([.7071, .7071]); YAW = math.pi / 4   # kiyi noktasi, denize dogru birim yon
    R = (1760. - 260., 21568. - 260., 1760. + 260., 21568. + 260.)

    def __init__(s): s.Up = np.array([s.D[1], -s.D[0]]); print('crashing waves', s.C)

    def uv(s, x, z):
        dx = np.asarray(x, float) - s.C[0]; dz = np.asarray(z, float) - s.C[1]
        return dx * s.Up[0] + dz * s.Up[1], dx * s.D[0] + dz * s.D[1]

    def xz(s, u, v): return s.C[0] + s.Up[0] * u + s.D[0] * v, s.C[1] + s.Up[1] * u + s.D[1] * v

    def w(s, x, z):
        u, v = s.uv(x, z); return ss(260, 200, np.abs(u)) * ss(260, 200, np.abs(v))

    def yer(s, x, z, h, rd):
        u, v = s.uv(x, z); n = fbm(x, z, 30, 1301) - .5
        yayla = 24 + 4 * n + 3 * np.clip(-(v + 40) / 120, 0, 1)
        raf = 1.2 + .6 * n
        deniz = -2 - 10 * np.clip((v - 18) / 60, 0, 1) + 2 * n
        y = np.where(v < -16, yayla, np.where(v < 18, raf, deniz))
        y = np.where((v >= -16) & (v < -8), yayla + (raf - yayla) * ss(-16, -8, v), y)   # yar dibine kadar (yar modelleri ortuyor)
        y = np.where((v >= 18) & (v < 26), raf + (deniz - raf) * ss(18, 26, v), y)
        pat = ss(9, 4, np.abs(u - 70)) * (v > -70) * (v < 0)   # patika: yarlarin arasindan sekiye
        y = y + (np.minimum(y, 24 + (raf - 24) * np.clip((v + 70) / 66, 0, 1)) - y) * pat
        w = s.w(x, z); return h * (1 - w) + y * w

    def son(s, x, z, h): return h

    def maske(s, x, z, orm, top, rd, su):   # yayla cayir + seyrek ruzgar camlari; kiyi ciplak kaya
        u, v = s.uv(x, z); w = s.w(x, z); o = .18 * ss(-40, -90, v); t = .85 * ss(-30, -10, v)
        return orm * (1 - w) + o * w, top * (1 - w) + t * w

    def kur(s):
        R = random.Random(1313); rr = R.uniform; TT = math.tau; say = {}
        def k(ad, u, v, yaw, sc=1., dz=-1.):
            koy(ad, *s.xz(u, v), yaw, sc, dz); say[ad] = say.get(ad, 0) + 1
        for u in (-160, -122, -84, -46, -8, 30, 108, 146):   # kiyi yarlari (70'te patika boslugu)
            k('cw_yar', u + rr(-3, 3), -14 + rr(-2, 2), s.YAW + rr(-.12, .12), rr(.95, 1.1), ('su', -.5))
        for u in (-110, -30, 50, 125):   # dalga vuran sekiler (dalga tarafi model -z -> denize)
            k('cw_raf', u + rr(-6, 6), 6 + rr(-2, 3), s.YAW + math.pi + rr(-.15, .15), rr(.8, 1.0), ('su', -.9))
        dolu = []
        for i in range(12):   # denizde kaya sutunlari
            for _ in range(100):
                u, v = rr(-200, 200), rr(34, 190)
                if all(math.hypot(u - a, v - b) > 34 for a, b in dolu): dolu.append((u, v)); break
            c = R.random(); ad = 'cw_sutun_y' if i == 5 else ('cw_sutun_c' if c < .3 else 'cw_sutun_a' if c < .7 else 'cw_sutun_b')
            k(ad, u, v, s.YAW + rr(-.5, .5), rr(.8, 1.2), ('su', -1.))
        for i in range(30):   # yaylada ruzgar camlari ve cali
            u, v = rr(-220, 220), rr(-200, -40)
            k(R.choice(('pine_coast_wind_a', 'pine_coast_wind_b', 'flora_shrub_c')), u, v, rr(0, TT), rr(.8, 1.2), -.5)
        x, z = s.xz(0, 40); SIS.append([x, z, 1.5, 230., 60., 1])
        lmk('crashing_waves', 'Kırılan Dalgalar Kıyısı', *s.xz(0, 10), 200.)
        print('crashing waves esya', sum(say.values()), say)


ELR.append(P13())
