"""Uçan Yıldırım yolu, İKİNCİ TASARIM (menteşe / kapı tasarımı reddedildi): his = oradaydı, şimdi arkanda, kesik çoktan oldu.
Hava ince ve sert kenarlı yırtılır (ağzı parlak, içi derin), yer yırtığa çekilir, yırtık ŞAK kapanınca saçılır. Nesne, desen, simge yok; beden hep görünür.
python yol_yirtik.py [id] · blender -b -t 2 --python yol_yirtik.py -- [id]. Zaman 0 = bırakış; 'gel' parçası bırakışta kendi .033. saniyesinden başlatılır (ilk karede açıktır)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from efs_kit import *
RENK = ('F7F6FC', '8C8762', 'A7A2C2', '2B2560', '0A0812')      # beyaz ağız, toprak/ot, soğuk gümüş-mor, koyu çivit, yarığın mürekkep karası (kırmızı / gül YOK)


GEC = tuple(np.arange(.06, .23, .034)) + (.26, .33, .42, .53, .66)      # savrulan taş: önce sık, sonra seyrek kare


TOPRAK = ('C99A58', '9C6E3C', '5E4027', '4F8138', '150F1C')      # yer parçaları: açık kırık toprak, toprak, koyu toprak, ot, yarığın içi


def rast(n, k=0): return np.random.RandomState(n * 77 + k)
def kesik_yer(y, g, h, dj, ac, son, kor=.9, dud=1.):
    """yerde düz, temiz kesik (bıçak izi, patlama değil): bir kenarı birkaç santim kalkmış, kesilen yüzü koyu, içi kapkara; dipte kısa süre gümüş-mor ışık.
    y, g, h: istasyonların yeri (+Y), yarı eni, kalkık kenarın boyu; dj: dış kenar oynaması (N x 2); ac(t) -> N açılma 0..1"""
    N = len(y); a = Ag(); KS = [KOR, TUR, BEYAZ, KOR, TUR, BEYAZ, SARI, KOR]; m = len(KS) + 1; [a.n(0, 0, 0) for _ in range(N * (m + 2))]
    for i in range(N - 1):
        for k, c in enumerate(KS): a.f((i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k), c, 0)
        b = N * m + 2 * i; a.f((b, b + 1, b + 3, b + 2), KIZ, 0)
    def V(t):
        A = np.asarray(ac(t), float) * (1 - float(ss(son, son + .7, t))); o = []
        for i in range(N):
            q = A[i]; G = g[i] * q; H = h[i] * q; e = q * min(1, g[i] / .05); l = (.02 + .06 * dj[i, 0]) * e * dud; k = (.03 + .11 * dj[i, 1]) * e * dud; e *= .35 + .65 * dud
            o += [(-G - l - .045 * e, y[i], .0), (-G - l - .02 * e, y[i], .014), (-G - .035 * e, y[i], .02), (-G, y[i], .024), (G, y[i], .024), (G + .012 * e, y[i], .024 + H), (G + .035 * e + .25 * k, y[i], .022 + .92 * H), (G + .035 * e + k, y[i], .012), (G + .06 * e + k, y[i], .0)]
        z = [float(np.clip((t - .03) / .02, 0, 1)) * (1 - float(ss(.22 + .5 * dj[i, 0], kor + .0 * i, t))) * A[i] * .15 * g[i] for i in range(N)]
        o = np.array(o + [p for i in range(N) for p in ((-z[i], y[i], .031), (z[i], y[i], .031))]); o[:, 2] *= np.minimum(1, np.concatenate([np.repeat(A, m), np.repeat(A, 2)]) * 4); return o
    G_ = Serit(a, V); G_.katli = 1; return G_


SEKIL = [None] * 4
def kirik(k):
    """dört ortak taş biçimi (hepsi yassı, köşeli)"""
    k %= 4
    if SEKIL[k] is None:
        q = rast(k, 88).rand(8); n = (5, 4, 5, 4)[k]; P = [(math.cos(TP * i / n + .5 * q[i]) * (.75 + .35 * q[i]), math.sin(TP * i / n + .5 * q[i]) * (.6 + .3 * q[7 - i])) for i in range(n)]; SEKIL[k] = prizma(P, -.24, .24, BEYAZ, SARI, TUR).kontur(.13)
    return SEKIL[k]


def alcak_tas(k0, y, sd, b, g, r, son, ileri):
    """kesiğin ağzından alçaktan, kesik yönünde sıyrılan kırık; düşer ve yassı yatar"""
    q = rast(k0, 4).rand(8); vz = 1.0 + 2.1 * q[1]; vy = (1.2 + 3.4 * q[2]) * ileri; vx = sd * (.5 + 1.7 * q[3]); sn = vz / 7
    def M(t):
        u = min(max(0, t - b), sn); f = u / sn; z = max(r * .2, vz * u - 7 * u * u); s_ = r * float(b < t) * (1 - float(ss(son, son + .6, t))); return T(sd * g + vx * u, y + vy * u, z) @ RZ(360 * q[4]) @ RX(90 + (360 + 6 * (q[5] - .5)) * f) @ S(max(1e-4, s_))
    return Govde(kirik(k0), M)


def dis(N, n, a=.45): r = rast(N, n); d = 1 - a * r.rand(N); d[1::2] *= .62; return d
def mercek(N, us=.75): return np.sin(np.pi * np.linspace(0, 1, N)) ** us


def tas(r, n):
    """köşeli taş kırığı"""
    q = rast(n); a = igne(r, -r * .8, r * .1, r * (.9 + .5 * q.rand()), 4, SARI, SARI, .010); a.V = [tuple(np.array(v) * (1, .7 + .3 * (n % 2), 1)) for v in a.V]; return a


def saçıl(n, sayi, cek, kap, rmin, rmax, hedef, v=(2.2, 5.2), koni=None, en=.10):
    """yerden kopan taş ve ot: yarığa hızlanarak çekilir (cek..kap), kapanışta savrulur, düşer, yatar, toprağa gömülür"""
    G = []; q = rast(n)
    for i in range(sayi):
        a = q.rand() * TP if koni is None else math.radians(koni[0] + (q.rand() - .5) * koni[1]); r0 = rmin + (rmax - rmin) * q.rand(); p0 = np.array([math.sin(a) * r0, math.cos(a) * r0, .02]); h = np.array([hedef[0] + en * (q.rand() - .5), hedef[1] + .10 * (q.rand() - .5), hedef[2] * (.35 + .9 * q.rand())]); bt = cek + .02 * q.rand()
        b = (a if en < 1 else math.atan2(h[0], 1.2)) + (q.rand() - .5) * 1.2; vv = v[0] + (v[1] - v[0]) * q.rand(); vz = 1.6 + 3.2 * q.rand(); sn = (vz + math.sqrt(vz * vz + 28 * h[2])) / 14; yon_ = np.array([math.sin(b), math.cos(b), 0]); ek = q.rand(3) - .5; don = 500 + 700 * q.rand(); ot = i % 3 == 0; g = 1 - .3 * q.rand()
        def M(t, p0=p0, h=h, bt=bt, vv=vv, vz=vz, sn=sn, yon_=yon_, ek=ek, don=don, ot=ot, g=g, b=b):
            if t < bt: return T(*p0) @ S(1e-4)
            if t < kap: u = float(lin(bt, kap, t)) ** 1.7; p = p0 + (h - p0) * u; d = h - p0; return T(*p) @ RZ(-math.degrees(math.atan2(d[0], d[1]))) @ RX(math.degrees(math.atan2(d[2], np.hypot(d[0], d[1]) + 1e-6))) @ S(g, g * (1 + 1.6 * u), g)          # çekilirken uzar
            u = min(t - kap, sn); z = h[2] + vz * u - 7 * u * u; p = h + yon_ * vv * u; y = u >= sn; bat = float(ss(.95, 1.25, t))
            return T(p[0], p[1], max(.03, z) - .16 * bat) @ (RZ(math.degrees(b)) if y else REK(ek, don * u)) @ S(g if bat < 1 else 1e-4)
        G.append(Govde(kiymik(.34, .022, SARI, SARI, .008) if ot else tas(.022 + .085 * q.rand() ** 2, i), M))
    return G


def j_hiraishingiri():
    """Beden bir karede yok olur; durduğu yerde hava dikine yırtılır, yer içine çekilir, yırtık kapanır. Öbür uçta yatay yırtıktan kayarak çıkar; arada tek uzun çizgi hedefi çoktan biçmiştir."""
    T_ = Teknik('hiraishingiri', RENK)
    # ---------------- git: ayrılış yırtığı (dikine, hafif eğik), t 0 = bırakış
    N = 13; U = np.linspace(0, 1, N); zz = rast(3).rand(N) - .5; zz[[0, -1]] = 0
    def eks(t):
        k = ss(.095, .150, t); z = -.05 + 2.75 * U; z = 1.25 + (z - 1.25) * (1 - .93 * k); return np.stack([.20 + (.055 * zz + .16 * np.sin(np.pi * U) + .34 * (U - .5)) * (1 - .8 * k), .06 * zz[::-1], z], 1)
    gen = lambda t: (.105 - .098 * float(ss(.010, .036, t))) * (1 - float(ss(.075, .125, t)))      # bir kare geniş, kamera yanından geçerken ince çizgi
    yc = lambda t: gen(t) * mercek(N, 1.15) * (t < .150)
    G = [yarik(N, eks, lambda t: np.where(yc(t) > 0, yc(t), 0) + (.004 * mercek(N) if .1 < t < .15 else 0), dis=dis(N, 1, .3) ** .45, kat=((KIZ, .026), (BEYAZ, .040), (TUR, .054), (KOR, .066)), ic=(KOR, KOR))]
    for k in range(9):                                                   # ağızdan kopup gidiş yönüne savrulan sivri hava parçaları
        q = rast(k, 61).rand(5); z0 = .35 + 2.0 * (k + .5) / 9; sd = 1 if k % 2 else -1; L = .5 + .9 * q[0]
        G.append(Govde(kiymik(L, .05 + .03 * q[1], KIZ if k % 3 else BEYAZ, KOR if k % 3 else TUR, .014), lambda t, q=q, z0=z0, sd=sd: T(sd * (.22 + .5 * firla(.0, .10, t) * q[2]), .25 + 3.4 * firla(.0, .11, t) * (.5 + q[3]), z0) @ RZ(-sd * (4 + 12 * q[4])) @ RX(8 * (z0 - 1.2)) @ S(max(1e-4, .62 * float((t > .004) * (1 - lin(.04, .085, t)))))))
    G2 = saçıl(11, 20, .004, .110, .75, 2.3, (.20, 0, 1.2))
    for k in range(7):                                                   # kapanış çıtlaması: tek kare sivri ışık
        a = 360 / 7 * k + 17; L = (.95, .45, .7)[k % 3]; G.append(Govde(kiymik(L, .022, BEYAZ, BEYAZ, .006), lambda t, a=a, L=L: T(.20, 0, 1.25) @ RY(a) @ RX(70 + 8 * L) @ T(0, .30 + L * .4 * firla(.125, .19, t), 0) @ S(max(1e-4, float((t > .121) * (1 - lin(.145, .195, t)))))))
    T_.parca('git_yer', 1.26, G2, fps=1, ek=GEC + (1.10, .008, .016, .025, .05, .112, .125), tut=((.76, .94),), renk=TOPRAK)
    T_.parca('git', .22, G, fps=20, ek=(.008, .016, .025, .05, .083, .112, .125, .142, .16, .182))

    # ---------------- iz: bedenin geçtiği yol, 8 m (oyunda boyu mesafeye çekilir); kuyruk ucu kovalar
    G = []
    for k, (x, z, r, a, b) in enumerate(((.02, 1.18, .040, 0, 1), (-.24, .55, .018, .30, .97), (.26, 1.55, .022, .12, .80), (.16, .20, .014, .55, 1.02))):
        n = 9; u = np.linspace(0, 1, n)
        def ek_(t, x=x, z=z, a=a, b=b, u=u, k=k): s = a + (b - a) * float(lin(.018 + .006 * k, .100 + .008 * k, t)) ** 1.3; e = a + (b - a) * firla(-.012, .030, t); w = s + (max(e, s) - s) * u; return np.stack([x * (1 - .5 * w), 8 * w, z + 0 * w], 1)
        G.append(yarik(n, ek_, lambda t, r=r, n=n, u=u, k=k: r * (u ** .8 * (1 - u ** 7)) * 1.2 * (t < .100 + .008 * k), kat=((BEYAZ if k == 0 else TUR, .35 * r + .006),), ic=(KOR, KIZ), m=4))
    T_.parca('iz', .17, G, fps=60)

    # ---------------- kes: hedefin üstünde tek uzun çizgi (merkez = hedefin ayağı, +Y = gidiş yönü). Vuruş .08
    N = 17; U = np.linspace(0, 1, N); A_ = np.array([-4.3, -.42, 2.28]); B_ = np.array([4.5, .52, .28])
    def dogru(t, s, e, dz=0., dy=0.): w = s + (e - s) * U; p = A_ + np.outer(w, B_ - A_); p[:, 1] += .50 * 4 * w * (1 - w) - .50 + dy; p[:, 2] += dz; return p
    ucu = np.sin(np.pi * U ** 1.2) ** 1.5
    ana = lambda t: dogru(t, float(ss(.125, .200, t)) ** 1.3 * .93, firla(.066, .084, t))
    G = [yarik(N, ana, lambda t: ucu * (t > .068) * (t < .200) * (.016 + .070 * float(ss(.086, .098, t)) * (1 - float(ss(.112, .15, t)))) * (1 - .7 * float(ss(.14, .20, t))), kat=((KIZ, .020), (BEYAZ, .034), (TUR, .048), (KOR, .060)), ic=(KOR, KOR), dis=1 - .25 * rast(9).rand(N))]
    for k, (dz, dy, r, b0, s1) in enumerate(((.17, .10, .016, .092, .27), (-.15, -.08, .011, .10, .24))):      # kısa art iz: çizgi yanına kayar, incelir
        G.append(yarik(N, lambda t, dz=dz, dy=dy, b0=b0, s1=s1: dogru(t, .10 + .85 * float(ss(b0 + .05, s1, t)), .96, dz * firla(b0, b0 + .08, t), dy), lambda t, r=r, b0=b0, s1=s1: ucu * r * (b0 < t < s1 - .004), kat=((KIZ, .016),), ic=(TUR, TUR), m=4))
    c = A_ + (B_ - A_) * .485
    for k in range(12):                                                  # kesikten sıyrılan uzun sivri hava şeritleri: önce yapışık, sonra açılır
        q = rast(k, 71).rand(6); w0 = .12 + .62 * q[0]; L = .10 + .20 * q[1]; n = 7; u = np.linspace(0, 1, n); aci = TP * q[2]; ac = .25 + .75 * q[3]
        def es(t, w0=w0, L=L, u=u, aci=aci, ac=ac): f = firla(.080, .165, t); w = w0 + .16 * f + L * u * (.5 + .5 * f); p = A_ + np.outer(w, B_ - A_); p[:, 1] += 2 * w * (1 - w) - .5; h = ac * f * (u * (1.7 - u)); p[:, 2] += (.05 + h) * math.sin(aci); p[:, 1] += (.05 + h) * math.cos(aci); return p
        G.append(yarik(n, es, lambda t, n=n, u=u, q=q: (.022 + .030 * q[4]) * (np.sin(np.pi * u ** .7) ** .9) * (t > .076) * (1 - float(ss(.135, .20 + .05 * q[5], t))), kat=((BEYAZ if k % 3 else TUR, .012), (KOR, .022)), ic=(KOR, KIZ), m=4))
    for k in range(9):                                                  # çarpış ışığı: kesik yönünde uzun, düzensiz sivriler
        q = rast(k, 21).rand(4); yn = np.array([math.cos(TP * k / 9 + .3 * q[0]) * 2.2, (q[1] - .5) * 1.2, math.sin(TP * k / 9 + .3 * q[0])]); L = .30 + .48 * abs(yn[0]) + .5 * q[2] ** 2; yn /= np.linalg.norm(yn); az = -math.degrees(math.atan2(yn[0], yn[1])); el_ = math.degrees(math.asin(yn[2]))
        G.append(Govde(kiymik(L, .060, BEYAZ, BEYAZ, .010), lambda t, az=az, el_=el_, L=L: T(*c) @ RZ(az) @ RX(el_) @ T(0, L * .28 + .35 * firla(.078, .15, t), 0) @ S(max(1e-4, float((t > .074) * (.75 + .25 * lin(.076, .092, t)) * (1 - lin(.108, .150, t)))))))
    for k in range(16):                                                  # kesik yönünde fırlayan koyu kıymıklar
        q = rast(k, 31).rand(5); vx = 5.0 + 8 * q[0]; vy = (q[1] - .35) * 4; vz = (q[2] - .35) * 4.5; L = .22 + .34 * q[3]
        def M(t, vx=vx, vy=vy, vz=vz, q=q):
            u = max(0, t - .08); w = (1 - math.exp(-5.5 * u)) / 5.5; z = c[2] + vz * w * 1.6 - 6 * u * u; zv = vz * 1.6 * math.exp(-5.5 * u) - 12 * u; e = math.exp(-5.5 * u); return T(c[0] + .15 + vx * w, c[1] + vy * w, max(.03, z)) @ RZ(-math.degrees(math.atan2(vx, vy))) @ RX(math.degrees(math.atan2(zv, np.hypot(vx, vy) * e + .3)) if z > .03 else 0) @ S(1, 1 + 1.4 * e, 1) @ S(max(1e-4, float((t > .078) * (1 - lin(.30 + .12 * q[4], .46 + .14 * q[4], t)))))
        G.append(Govde(kiymik(L, .032, KIZ if k % 3 else BEYAZ, KOR if k % 3 else TUR, .011), M))
    T_.parca('kes', .62, G, fps=30, ek=(.066, .074, .08, .086, .092, .108, .12, .135, .15, .165, .18, .19, .2))

    # ---------------- yara1..6: kesiğin yerdeki izi, altı kısa parça. Her parçanın merkezi kendi orta noktası, +Y = kesik yönü; oyunda iki ucu
    #                  araziye oturtulur ('yer': vuruş yerine göre uçlar, oyun ekseni x, z). Uçlar ortak: komşu parçalar birleşir
    son = 9.0; A2 = np.array([-3.2, -.95]); B2 = np.array([4.0, 1.05]); Lk = np.linalg.norm(B2 - A2); K6 = 6; m = 4; N = K6 * m + 1; W = np.linspace(0, 1, N); q = rast(5); dj = q.rand(N, 2) ** 1.4; pr = np.sin(np.pi * W ** .85); pr[[0, -1]] = 0
    gn = .19 * np.maximum(pr, 0) ** .8 * (.88 + .24 * q.rand(N)); hn = .09 * np.maximum(pr, 0) ** .9 * (.55 + .65 * q.rand(N)); TON = ('B08A54', '7A5432', '4A3222') + ('A7A2C2', TOPRAK[4])
    for k in range(K6):
        ix = np.arange(k * m, k * m + m + 1); yy = (W[ix] - (k + .5) / K6) * Lk; bs = .082 + .034 * W[ix]
        G = [kesik_yer(yy, gn[ix], hn[ix], dj[ix], lambda t, bs=bs: np.array([firla(b, b + .03, t) for b in bs]), son)]
        for i in range((1, 3, 5, 4, 2, 1)[k]):
            z = rast(40 + 9 * k + i, 6).rand(3); G.append(alcak_tas(7 * k + i, (z[0] - .5) * Lk / K6 * .8, 1 if z[1] > .35 else -1, bs[2] + .006, .1, .04 + .09 * z[2] ** 2.2, son, 1.))
        ad = 'yara%d' % (k + 1); T_.parca(ad, son + .8, G, fps=1, ek=(.086, .10, .114, .13, .16, .20, .25, .31, .38, .47, .60, .75, .92, son + .35, son + .7), tut=((.94, son),), renk=TON)
        a_, b_ = (A2 + (B2 - A2) * (k + e) / K6 for e in (0, 1)); T_.p[ad]['yer'] = [[round(float(a_[0]), 3), round(float(-a_[1]), 3)], [round(float(b_[0]), 3), round(float(-b_[1]), 3)]]

    # ---------------- yol: gidiş çizgisinin yerdeki kılcal izi, 1,4 m'lik tek döşeme. Oyunda yol boyunca uç uca dizilir (n = yukarı yuvarla(mesafe / 1,4)),
    #                  her biri iki ucuyla araziye oturur, sırayla başlar; eni başta .5, sonda 1,1; varış yerinin 1,5 m gerisinde biter (kesikle haç yapmasın). Uçları aynı ende: dizi tek çizgi okunur
    n = 7; yy = np.linspace(-.7, .7, n); d2 = .15 + .6 * rast(12).rand(n, 2); d2[-1] = d2[0]
    G = [kesik_yer(yy, np.full(n, .030), np.full(n, .012), d2, lambda t: np.array([firla(.001 + .01 * w, .026 + .01 * w, t) for w in np.linspace(0, 1, n)]), son, kor=.5, dud=.16)] + [alcak_tas(60 + i, (-.35, .1, .5)[i], (1, -1, 1)[i], .012 + .01 * i, .05, (.04, .022, .03)[i], son, .8) for i in range(3)]
    T_.parca('yol', son + .8, G, fps=1, ek=(.012, .025, .04, .06, .09, .13, .18, .24, .31, .40, .50, .60, .72, son + .35, son + .7), tut=((.74, son),), renk=TON); T_.p['yol']['boy'] = 1.4

    # ---------------- gel: varış yırtığı (yatık), bedenin ARKASINDA; t 0 = bırakıştan .033 sn önce. +Y = gidiş yönü
    N = 11; U = np.linspace(0, 1, N); z2 = rast(8).rand(N) - .5; z2[[0, -1]] = 0
    def eg(t): k = 1 - .92 * float(ss(.085, .135, t)); w = (U - .5) * 2.7 * k; return np.stack([w, -1.30 + .05 * z2, 1.15 - .42 * w + (.05 * z2 + .10 * np.sin(np.pi * U)) * k], 1)
    G = [yarik(N, eg, lambda t: (.05 + .08 * float(lin(0, .03, t)) - .095 * float(ss(.042, .075, t))) * mercek(N, 1.15) * (1 - float(ss(.075, .115, t))) * (t < .135) + (.004 * mercek(N) if .1 < t < .135 else 0), dis=dis(N, 7, .3) ** .45, kat=((KIZ, .024), (BEYAZ, .037), (TUR, .050), (KOR, .061)), ic=(KOR, KOR))]
    G2 = saçıl(23, 16, .012, .060, .5, 1.4, (0, -.7, .16), v=(3.5, 8.5), koni=(180, 200), en=1.7)
    for sd, L, yb in ((1, 1.0, .50), (-1, 1.2, .05)):                      # kayan ayakların açtığı iki kısa oluk
        n = 7; u = np.linspace(0, 1, n)
        G2.append(yarik(n, lambda t, sd=sd, L=L, yb=yb, u=u: np.stack([.17 * sd + .05 * (u - .5) * sd, yb - L * (1 - u) * max(.02, firla(.02, .12, t)), 0 * u + .010], 1), lambda t, n=n: .026 * mercek(n, .6) * (t > .021) * (1 - float(ss(1.7, 2.2, t))), kat=((SARI, .012), (TUR, .024), (KOR, .032)), ic=(KOR, KOR), yas=.18, m=5))
    T_.parca('gel_yer', 2.24, G2, fps=1, ek=GEC + (.80, .94, 1.10, 1.27, 1.95, .016, .025, .045), tut=((1.27, 1.7),), renk=TOPRAK)
    T_.parca('gel', .16, G, fps=20, ek=(.008, .016, .025, .045, .06, .075, .09, .115, .135))
    return T_


if __name__ == '__main__': calistir(globals())
