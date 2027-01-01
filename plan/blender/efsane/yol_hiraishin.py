"""REDDEDİLDİ (2026-12-22): menteşe / kapı tasarımı oyuna alınmaz; yerine yol_yirtik.py.
Orito yolu (kimlik: hiraishin): yer, menteşeli kapı kanadı gibi katlanır. Özgün tasarım; yalnız tekniklerin işinden (işaretle ve geç).
python yol_hiraishin.py [id] (deneme)  ·  blender -b -t 2 --python yol_hiraishin.py -- [id]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from efs_kit import *
RENK = ('F4E9D2', 'C9A86A', 'D8402C', '2B3A78', '0D1026')      # kemik, pirinç, sırça kızılı, çivit lake, kontur


YAT0 = lambda t: T(0, -.30 * (1 - ss(0, .06, t)), .26 * (1 - ss(0, .06, t))) @ RX(-80 * (1 - ss(0, .06, t)))      # uçuş yönünden menteşe gibi dikilir


def dilim(w, h, th=.04, kont=.014, on=KIZ, moy=None):
    """işaretin dilimi: ucu sivri beşgen levha, menteşesi z=0"""
    return plaka([(-w / 2, 0), (w / 2, 0), (w / 2, h * .60), (0, h), (-w / 2, h * .60)], th, .70, on, moy=w * .16 if moy is None else moy, kont=kont)


def bogum(w, r=.03, kont=.01, renk=SARI):
    """menteşe boğumu: X boyunca yatık altıgen çubuk"""
    a = boru(r, -w / 2, w / 2, 6, renk, kont=kont); b = Ag(); return b.kat(a, RY(90))


# =============================================================== 1. Kanme Uchi (hiraishin_kunai)
def j_hiraishin_kunai():
    """Kapalı dört dilimli menteşe çivisi. Uçarken ardında akordeon kuyruk; saplanınca dört dilim çiçek gibi ŞAK açılır, işaret olarak kalır."""
    T_ = Teknik('hiraishin_kunai', RENK); L, W = .46, .24
    # --- uçuş: ileri +Y; çeyrek tur simetrik (döngü dikişsiz)
    S1 = .20; G = []; YAT = RX(-90)                                   # +Z -> +Y
    don = lambda t: RY(-90 * t / S1)
    G.append(Govde(igne(.07, -.34, .10, .62, 4, BEYAZ, TUR), lambda t: don(t) @ YAT))
    for k in range(4):
        ac = lambda t, k=k: 7 + 5 * math.sin(TP * t / S1)              # dilimler hız rüzgârında titrer
        G.append(Govde(dilim(W, L), lambda t, k=k, ac=ac: don(t) @ YAT @ RZ(90 * k) @ T(0, -.075, -.16) @ RX(ac(t))))
    for i in range(5):                                                 # akordeon kuyruk: zikzak levhalar, uca doğru küçülür
        w = .20 - .030 * i; a = plaka([(-w / 2, 0), (w / 2, 0), (w / 2 * .8, .24), (-w / 2 * .8, .24)], .022, .66, KIZ if i % 2 else TUR, kont=.010, cerceve=BEYAZ)
        def M(t, i=i): d = 1 if i % 2 else -1; z = .10 * math.sin(TP * (t / S1 - i * .2)) * (i + 1) * .35; return T(z * .5, -.36 - .215 * i, d * -.05 + z) @ RX(90 + d * 28) @ S(1, 1, 1)
        G.append(Govde(a, M))
    T_.parca('civi', S1, G, fps=30, dongu=True)

    # --- saplanma + açılma (yerde, yukarı +Z). Çiftler sırayla: önce ön-arka, sonra yan
    def cicek(t, k, s=1.):
        a = 4 + (112 - 4) * sak(.05 + .045 * (k % 2), .17 + .045 * (k % 2), t, .10); a -= 14 * ss(.42, .56, t); return a
    def acilan(olc=1., yer=True):
        G = [Govde(igne(.075, -.30, .12, .52, 4, BEYAZ, TUR), lambda t: YAT0(t) @ T(0, 0, -.06 * ss(.05, .07, t) + .06 * ss(.10, .16, t)))]
        for k in range(4):
            G.append(Govde(dilim(.40, .62, .05, .018), lambda t, k=k: YAT0(t) @ RZ(90 * k) @ T(0, -.13, .05) @ RX(cicek(t, k)) @ S(.6 + .4 * sak(.05, .17, t, 0))))
            G.append(Govde(bogum(.34, .038), lambda t, k=k: YAT0(t) @ RZ(90 * k) @ T(0, -.13, .05) @ S(.6 + .4 * sak(.05, .17, t, 0))))
        if yer:
            for k in range(8):                                          # kalkan döşeme kırıkları: menteşe gibi kalkıp geri kapanır, sonra düz kalıp yere gömülür
                a = 45 * k + 22.5; r = .62 + .10 * (k % 2); h = .34 + .12 * ((k * 5) % 3) / 2
                def M(t, a=a, r=r, k=k): b = .04 + .012 * (k % 4); q = 58 * math.sin(math.pi * float(lin(b, b + .30, t))) ** .7 * (1 - .15 * (k % 3)); g = sak(b, b + .06, t, 0) * (1 - ss(.55, .78, t)); return RZ(a) @ T(0, r, .015) @ RX(-90 + q) @ S(max(g, 1e-3))
                G.append(Govde(plaka([(-.17, 0), (.15, 0), (.05, h), (-.10, h * .8)], .05, .6, KIZ, SARI, KOR, kont=.012), M))
            for k in range(8):                                          # sıçrayan sivri kıymık: düz atılır, düşer, yere yatar
                a = 45 * k + 8 * ((k * 3) % 4); v = 2.6 + .5 * (k % 3); vz = 3.4 + .7 * ((k * 2) % 3); sn = 2 * vz / 14
                def M(t, a=a, v=v, vz=vz, sn=sn, k=k):
                    u = max(0, t - .045); u1 = min(u, sn); z = max(.03, vz * u1 - 7 * u1 * u1); g = 0 if u <= 0 else 1 - ss(.60, .80, t); return RZ(a) @ T(0, .25 + v * u1, z) @ RX(math.degrees(math.atan2(vz - 14 * u1, v)) if u < sn else 0) @ S(max(g, 1e-3))
                G.append(Govde(kiymik(.26, .035, TUR, BEYAZ, .010), M))
        return G
    T_.parca('acil', .82, acilan(), fps=30, tut=((.24, .40),))

    # --- bekleyen işaret (döngü 2.4 sn): dilimler sırayla bir kez tıklar; arası donuk
    S2 = 2.4
    def tik(t, k): b = .6 * k; return 98 - 26 * (sak(b, b + .07, t, .15) - ss(b + .20, b + .30, t))
    G = [Govde(igne(.075, -.30, .12, .52, 4, BEYAZ, TUR), lambda t: RZ(90 * sum(ss(.6 * k + .02, .6 * k + .10, t) for k in range(4))))]
    for k in range(4):
        G.append(Govde(dilim(.40, .62, .05, .018), lambda t, k=k: RZ(90 * k) @ T(0, -.13, .05) @ RX(tik(t, k)))); G.append(Govde(bogum(.34, .038), lambda t, k=k: RZ(90 * k) @ T(0, -.13, .05)))
    T_.parca('isaret', S2, G, fps=30, dongu=True, tut=[(.6 * k + .32, .6 * k + .595) for k in range(4)] + [(.6 * k + .11, .6 * k + .20) for k in range(4)])

    # --- süre bitti / ışınlanıldı: dilimler sıra sıra kapanır, çivi olur, döne döne yere girer
    def M0(t): return T(0, 0, .10 * ss(.26, .32, t) - 1.0 * lin(.36, .50, t) ** 2) @ RZ(180 * ss(.34, .50, t))
    G = [Govde(igne(.075, -.30, .12, .52, 4, BEYAZ, TUR), M0)]
    for k in range(4):
        G.append(Govde(dilim(.40, .62, .05, .018), lambda t, k=k: M0(t) @ RZ(90 * k) @ T(0, -.13, .05) @ RX(98 - 95 * sak(.05 * k, .05 * k + .10, t, .03)) @ S(1 - .3 * ss(.2, .3, t)))); G.append(Govde(bogum(.34, .038), lambda t, k=k: M0(t) @ RZ(90 * k) @ T(0, -.13, .05) @ S(1 - .3 * ss(.2, .3, t))))
    T_.parca('kapan', .50, G, fps=30)

    # --- hedefe işlenen işaret: gövdenin önünde (+Y dışarı) kilit gibi açılır, küçük baklavaya kapanıp kalır
    def D(t, k): return 6 + 84 * sak(.03 + .03 * (k % 2), .13 + .03 * (k % 2), t, .12) - 84 * sak(.52 + .03 * k, .62 + .03 * k, t, .03)
    G = [Govde(plaka([(-.17, -.0), (0, -.17), (.17, 0), (0, .17)], .06, .66, TUR, BEYAZ, KIZ, kont=.016), lambda t: T(0, .05, 0) @ RY(90 * sak(.0, .12, t, .1) + 90 * sak(.66, .78, t, .1)) @ S(.7 + .6 * sak(.0, .08, t, .3) - .3 * ss(.6, .7, t)))]
    for k in range(4): G.append(Govde(dilim(.26, .42, .04, .015), lambda t, k=k: RY(90 * k + 45) @ T(0, .02, .13) @ RX(-90 + D(t, k)) @ S(max(1 - ss(.66, .76, t), 1e-3))))
    for k in range(8):
        a = 45 * k + 22.5
        G.append(Govde(kiymik(.34, .03, BEYAZ, TUR, .010), lambda t, a=a, k=k: RY(a) @ T(0, .04, .34 + 1.0 * firla(.05, .26, t)) @ RX(90) @ S(1, .2 + 1.2 * float(np.sin(np.pi * lin(.04, .30, t))), 1) @ S(max(1e-3, float(lin(.03, .05, t) * (1 - lin(.24, .30, t)))))))
    T_.parca('damga', .80, G, fps=30, tut=((.32, .50),))
    G = [Govde(plaka([(-.17, -.0), (0, -.17), (.17, 0), (0, .17)], .06, .66, TUR, BEYAZ, KIZ, kont=.016), lambda t: T(0, .05, 0) @ RY(180 * sak(.0, .16, t, .1)))]
    T_.parca('damga_bekle', 1.6, G, fps=30, dongu=True, tut=((.20, 1.6),))

    # --- basılı tutma: avuç çevresinde dört dilim art arda gelir, çiviye kapanır, yeniden (sürekli döngü)
    S3 = .8
    def Y(t, k): u = (t / S3 + k / 4.) % 1.; return u
    G = [Govde(igne(.06, -.26, .08, .44, 4, BEYAZ, TUR), lambda t: RZ(90 * ss(0, S3, t)))]
    for k in range(4): G.append(Govde(dilim(.20, .36, .035, .012), lambda t, k=k: RZ(90 * k + 360 * 0) @ T(0, -.07 - .55 * (1 - ss(0, .45, Y(t, k))) * (Y(t, k) < .9) - .55 * ss(.9, 1, Y(t, k)), -.12) @ RX(6 + 70 * (1 - ss(.1, .5, Y(t, k)))) @ S(max(1e-3, float(lin(0, .12, Y(t, k)) * (1 - lin(.88, .98, Y(t, k))))))))
    T_.parca('yogur', S3, G, fps=24, dongu=True)
    return T_

BOY = lambda g: S(1, 1, float(g)) if g > .012 else S(1e-4)
KUC = lambda g: S(max(float(g), 1e-3))


# =============================================================== 2. Orito Giri (hiraishingiri)
def eskenar(w, h, al, z=lambda t: 0., boy=lambda t: 1., th=.045, on=KIZ, don=lambda t: 0.):
    """dört kanatlı menteşeli kutu: al(t) = yarı açı (45 kare kutu, 0 = dümdüz kapanmış)"""
    G = []
    for k in range(4):
        def M(t, k=k):
            a = al(t); p = [(-w * math.cos(math.radians(a)), 0), (0, -w * math.sin(math.radians(a))), (w * math.cos(math.radians(a)), 0), (0, w * math.sin(math.radians(a)))][k]; yn = (-a, a, 180 - a, 180 + a)[k]
            return RZ(don(t)) @ T(p[0], p[1], z(t)) @ RZ(yn) @ BOY(boy(t))
        G += [Govde(levha(w, h, th, .10, on), M), Govde(boru(.035, -.03, h + .05, 6, SARI, kont=.010), M)]
    return G


def eski_hiraishingiri():
    """Dört dar kanat bedeni kutu gibi kapatıp dümdüz ezilir; hedefte kutu yandan açılır, kanatların ağzı tek geniş yay keser, sonra kanatlar toprağa saplanıp devrilir."""
    T_ = Teknik('hiraishingiri', RENK)
    # kapanış: kare kutu -> yassı -> yere doğru kısalır
    al = lambda t: 66 - 21 * sak(0, .05, t, .1) - 44 * sak(.06, .13, t, .02); by = lambda t: max(.02, (.55 + .45 * sak(0, .05, t, .06)) * (1 - ss(.20, .30, t)))
    G = eskenar(.56, 1.95, al, boy=by, don=lambda t: 35 - 80 * ss(.05, .14, t))
    for k in range(6):                                                  # kapanırken dışa kaçan yatay hız dikenleri
        a = 60 * k + 20; G.append(Govde(kiymik(.9, .035, BEYAZ, KIZ, .010), lambda t, a=a, k=k: RZ(a) @ T(0, .5 + 1.5 * firla(.10, .26, t), .35 + .27 * k) @ S(1, 1, 1) @ KUC(lin(.09, .11, t) * (1 - lin(.20, .27, t)))))
    T_.parca('kapan', .30, G, fps=30, tut=((.14, .19),))
    # varış + kesik (ileri +Y). Kesik bırakıştan .08 sn sonra: parça ışınlanmada başlar
    G = eskenar(.56, 1.95, lambda t: 1 + 60 * sak(.0, .07, t, .15), boy=lambda t: 1 - ss(.055, .115, t), don=lambda t: -45 + 60 * ss(0, .07, t), z=lambda t: 0)
    b = lambda t: 105 - 15 * lin(.07, .10, t) - 170 * ss(.17, .32, t); s = lambda t: 105 - 210 * firla(.07, .13, t); G.append(yay_kesik(2.35, b, s, lambda t: .80 * ss(.07, .115, t) * (1 - ss(.22, .32, t)), egim=14, n=22, z=1.15))
    b2 = lambda t: 95 - 10 * lin(.09, .12, t) - 160 * ss(.18, .31, t); s2 = lambda t: 95 - 185 * firla(.09, .15, t); G.append(yay_kesik(1.62, b2, s2, lambda t: .26 * ss(.09, .12, t) * (1 - ss(.21, .30, t)), egim=20, n=16, z=1.10, renk=(TUR, TUR, KIZ), kal=.03, kont=.02))
    for k in range(5):                                                  # yaydan kopan kanat ağızları: fırlar, saplanır, titrer, devrilir
        a = 70 - 35 * k; bt = .10 + .008 * k; r1 = 2.5 + .35 * ((k * 2) % 3); h = .95 + .12 * (k % 2)
        def M(t, a=a, bt=bt, r1=r1, k=k):
            u = firla(bt, bt + .11, t); q = float(lin(bt + .11, bt + .42, t)); tit = 9 * math.exp(-6 * q) * math.sin(q * 34) * (t > bt + .11); dv = 82 * float(lin(.56 + .03 * k, .74 + .03 * k, t)) ** 2.2; z = 1.1 * (1 - u) + .55 * math.sin(math.pi * u)
            return RZ(a) @ T(0, 1.5 + (r1 - 1.5) * u, z - .10 * u) @ RX(-(1 - u) * 200 - 14 - tit - dv) @ KUC(lin(bt - .01, bt + .02, t) * (1 - ss(.86 + .02 * k, .95, t)))
        G.append(Govde(plaka([(-.16, 0), (.16, 0), (.16, h * .72), (-.16, h)], .045, .66, KIZ if k % 2 else TUR, BEYAZ, SARI, kont=.016), M))
    T_.parca('kes', .98, G, fps=30, tut=((.135, .168), (.50, .555)))
    return T_


# =============================================================== 3. Byōbu Watari (hiraishin_ranbu)
def j_hiraishin_ranbu():
    """Her sıçrayışta iki nokta arasında zikzak paravan boydan boya dikilir; varışta tek kanat kapı gibi savrulup çarpar; sonda paravan bedenin çevresine toplanır."""
    T_ = Teknik('hiraishin_ranbu', RENK); L = 6.; n = 7; w = L / n
    # yol paravanı: 0 -> +Y 6 m (oyunda boyu mesafeye çekilir)
    G = []
    for i in range(n):
        d = 1 if i % 2 else -1; b = .012 * i; cl = .26 + .020 * i
        def M(t, i=i, d=d, b=b, cl=cl):
            ac = 24 * sak(b, b + .07, t, .4) + 58 * ss(cl, cl + .10, t); y = L * i / n; y += (L - .2 - y) * ss(cl, cl + .10, t); return T(-.16 * d, y, 0) @ RZ(90 - d * ac) @ BOY(sak(b, b + .07, t, .12) * (1 - ss(cl + .07, cl + .13, t)))
        G.append(Govde(levha(w * 1.09, 1.55 + .16 * (i % 3), .045, .09, KIZ if i % 2 else TUR, mr=TUR if i % 2 else KIZ), M)); G.append(Govde(boru(.032, -.02, 1.75, 6, SARI, kont=.010), M))
    T_.parca('paravan', .52, G, fps=30, tut=((.17, .255),))
    # tokat: menteşesi solda 1.9 m'lik tek kanat 150 derece savrulur
    ac = lambda t: 118 - 200 * sak(0, .075, t, .07); M = lambda t: T(-.95, -.15, .15) @ RZ(ac(t)) @ S(1, 1, 1) @ KUC(sak(0, .03, t, 0) * (1 - ss(.24, .33, t)))
    G = [Govde(levha(1.9, 1.7, .07, .13, KIZ), M), Govde(boru(.05, -.08, 1.80, 6, SARI, kont=.012), M)]
    G.append(yay_kesik(1.95, lambda t: 30 - 25 * lin(0, .03, t) - 140 * ss(.05, .20, t), lambda t: 30 - 195 * firla(0, .075, t), lambda t: .44 * ss(0, .04, t) * (1 - ss(.12, .22, t)), n=16, z=1.0, kal=.06)); G[-1]._V = (lambda f: lambda t: f(t) + np.array([-.95, -.15, 0]))(G[-1]._V)
    for k in range(6): a = -70 + 28 * k; G.append(Govde(kiymik(.42, .05, TUR if k % 2 else BEYAZ, KIZ, .012), lambda t, a=a, k=k: T(.1, .9, 1.0) @ RZ(-a) @ RX(-30 + 14 * k) @ T(0, .2 + 1.5 * firla(.06, .26, t), 0) @ KUC(lin(.055, .075, t) * (1 - lin(.18, .28, t)))))
    T_.parca('tokat', .34, G, fps=30, tut=((.11, .16),))
    # dönüş: altı kanat halka hâlinde iner, içe katlanır, kapanıp düşer
    G = []
    for k in range(6):
        def M(t, k=k): r = .95 - .50 * sak(.10, .20, t, .06); return RZ(60 * k + 50 * ss(.08, .22, t)) @ T(-.5 * (1 - .28 * ss(.10, .20, t)), r, 1.5 * (1 - float(lin(0, .07 + .008 * k, t)) ** 2)) @ RX(-62 * ss(.30 + .02 * k, .44 + .02 * k, t) ** 2) @ BOY(lin(0, .02, t)) @ KUC(1 - ss(.46, .56, t))
        G.append(Govde(levha(.98, 1.75, .045, .09, KIZ if k % 2 else TUR, mr=TUR if k % 2 else KIZ), M))
    T_.parca('toplan', .58, G, fps=30, tut=((.22, .295),))
    return T_


# =============================================================== 4. Orikaeshi (hiraishin_ni_no_dan)
def j_hiraishin_ni_no_dan():
    """Çivinin ardından akordeon köprü açılır; köprü toplanınca kullanıcı oradadır, son kat dev kanat olup yukarıdan iner."""
    T_ = Teknik('hiraishin_ni_no_dan', RENK); n = 16; L = 8.; p = L / n
    # köprü: yelpaze körük; h(t) açılma cephesi. 0 = el, +Y 8 m = çivi
    G = []
    for i in range(n):
        d = 1 if i % 2 else -1
        def M(t, i=i, d=d):
            on = firla(0, .20, t); top = ss(.24, .34, t) ** 1.6; y0 = p * i * on; y = y0 + (L - y0) * top; k = max(.06, on * (1 - .96 * top)); ac = math.degrees(math.atan2(.42 * (1.25 - .35 * k), p * k))
            return T(0, y, .21 * -d + .06 * math.sin(i * .9 - t * 30) * (1 - top)) @ RX(-90 + d * ac) @ S(1 + .5 * top * (i > n - 4), 1, math.hypot(p * k, .42 * (1.25 - .35 * k)) / .55) @ KUC(lin(0, .02, t) * (1 - ss(.345, .37, t)))
        G.append(Govde(plaka([(-.24, 0), (.24, 0), (.24, .55), (-.24, .55)], .03, .74, KIZ if i % 2 else TUR, BEYAZ, SARI, kont=.014), M))
    T_.parca('kopru', .38, G, fps=30, tut=((.205, .235),))
    # son kat: menteşesi havada, dev kanat başın üstünden öne iner (ileri +Y), yerde çatlak plakalar
    ac = lambda t: 150 - 236 * sak(.0, .10, t, .0) + 9 * math.exp(-9 * max(0, t - .10)) * math.sin(max(0, t - .10) * 40) * (t > .1)
    MK = lambda t: T(-.62, -.10, 1.5 - 1.38 * ss(.02, .10, t)) @ RX(ac(t)) @ KUC(sak(0, .03, t, 0)) @ BOY(1 - ss(.52, .64, t))
    G = [Govde(levha(1.24, 2.5, .09, .15, KIZ), MK)] + [Govde(kutu(1.36, .12, .10, SARI, SARI, .014, -.06), lambda t: MK(t) @ T(.62, 0, 0))]
    for k in range(10):
        a = -80 + 160 * (k % 5) / 4.; r = 1.0 if k < 5 else 2.1; h = .34 + .10 * (k % 3); sd = 1 if k < 5 else .8; yb = .4 + .25 * r
        def M(t, a=a, r=r, k=k, yb=yb): b_ = .10 + .02 * (k >= 5); q = 64 * math.sin(math.pi * float(lin(b_, b_ + .24, t))) ** .6; return T((.86 + .10 * (k % 2) + .35 * (k >= 5)) * (1 if k % 2 else -1), .35 + .24 * k, .02) @ RZ(-90 if k % 2 else 90) @ RX(-90 + q) @ KUC(sak(b_, b_ + .05, t, 0) * (1 - ss(.50, .66, t)))
        G.append(Govde(plaka([(-.22, 0), (.18, 0), (.08, h), (-.14, h * .75)], .06, .6, KIZ, SARI, KOR, kont=.013), M))
    for k in range(8):
        sg = 1 if k % 2 else -1; v = 2.4 + .4 * (k % 3); vz = 2.8 + .6 * ((k * 3) % 4)
        def M(t, sg=sg, v=v, vz=vz, k=k): u = max(0, t - .10); sn = 2 * vz / 14; u1 = min(u, sn); return T(sg * (.6 + v * u1), .5 + .24 * k, max(.03, vz * u1 - 7 * u1 * u1)) @ RZ(-90 * sg) @ RX(math.degrees(math.atan2(vz - 14 * u1, v)) if u < sn else 0) @ KUC((u > 0) * (1 - ss(.52, .66, t)))
        G.append(Govde(kiymik(.34, .045, TUR, BEYAZ, .012), M))
    T_.parca('son_kat', .68, G, fps=30, tut=((.40, .50),))
    return T_


# =============================================================== 5. Orito no Jutsu (hiraishin_no_jutsu)
def j_hiraishin_no_jutsu():
    """İki uzun kapı kanadı bedenin üstüne kitap gibi kapanır, tek dik çizgi kalır, çizgi yere iner. Öbür yerde çizgi yükselir, kanatlar dışa ŞAK açılır; açılış vuruştur. Eşik yerde bir an kalır."""
    T_ = Teknik('hiraishin_no_jutsu', RENK); H = 2.35; w = .92
    def cift(ac, by, z=lambda t: 0, y0=.42):
        G = []
        for sg in (1, -1):
            M = lambda t, sg=sg: T(0, y0, z(t)) @ S(sg, 1, 1) @ RZ(-ac(t)) @ BOY(by(t)); a = levha(w, H, .07, .12, KIZ if sg > 0 else TUR, mr=TUR if sg > 0 else KIZ)
            if sg < 0: a.F = [(f[::-1], r, l) for f, r, l in a.F]; a.H = [f[::-1] for f in a.H]
            G.append(Govde(a, M))
        return G + [Govde(boru(.05, -.04, H + .10, 6, SARI, kont=.013), lambda t: T(0, y0, z(t)) @ BOY(by(t)))]
    # kanatlar arkadan öne doğru sarar (0 derece = yana açık, 88 = arkaya (bedene) kapalı)
    esik = lambda f: [Govde(kutu(2.0, .34, .05, KIZ, SARI, .014), lambda t: T(0, .42, 0) @ S(max(1e-3, f(t)), 1, 1)), Govde(kutu(1.86, .12, .075, TUR, BEYAZ, 0), lambda t: T(0, .42, 0) @ S(max(1e-3, f(t)), 1, 1))]
    G = cift(lambda t: 4 + 85 * sak(.0, .08, t, .0), lambda t: max(1e-3, (.7 + .3 * sak(0, .04, t, .05)) * (1 - ss(.22, .32, t)))) + esik(lambda t: sak(0, .05, t, .06) * (1 - ss(.20, .30, t)))
    for k in range(7): G.append(Govde(kiymik(.8 - .05 * k, .035, BEYAZ if k % 2 else TUR, KIZ, .010), lambda t, k=k: T(.10 * (k % 3 - 1), .30, .2 + .33 * k) @ RZ(180 if k % 2 else 0) @ T(0, .4 + 1.3 * firla(.08, .22, t), 0) @ KUC(lin(.075, .09, t) * (1 - lin(.16, .24, t)))))
    T_.parca('kapan', .34, G, fps=30, tut=((.09, .20),))
    G = cift(lambda t: 88 - 116 * sak(.03, .11, t, .10) + 20 * ss(.30, .42, t), lambda t: max(1e-3, sak(0, .03, t, .04) * (1 - ss(.50, .60, t)))) + esik(lambda t: sak(.01, .08, t, .10) * (1 - ss(.78, .90, t)))
    for k in range(8): a = -56 + 16 * k; G.append(Govde(kiymik(.55, .05, TUR if k % 2 else BEYAZ, KIZ, .012), lambda t, a=a, k=k: T(0, .55, 1.25) @ RZ(-a) @ RX(-24 + 7 * k) @ T(0, .25 + 1.9 * firla(.07, .28, t), 0) @ KUC(lin(.065, .085, t) * (1 - lin(.20, .30, t)))))
    T_.parca('ac', .92, G, fps=30, tut=((.18, .295), (.61, .775)))
    return T_


# =============================================================== 6. Tatami Dama (hiraishin_rasengan)
def kup_net(w, k):
    """küp açılımı: 0 taban, 1..4 yan (kapak ayrı parça, kendi yolundan gelir) -> açı q (0 açık, 90 kapalı) için M(q). Taban XZ düzleminde +Y'ye bakar"""
    def M(q):
        o = I()
        if k == 0: return T(-w / 2, 0, -w / 2)
        return RY(90 * (k - 1)) @ T(-w / 2, 0, w / 2) @ RX(q)
    return M


def j_hiraishin_rasengan():
    """Avucun üstünde altı levha gelip küpe katlanır, küp çeyrek tur çeyrek tur tıklayarak sıkışır; hedefte açılım hâlinde patlar, dört yan çapraz açılır, kapak koç başı gibi ileri fırlar, levhalar dökülür."""
    T_ = Teknik('hiraishin_rasengan', RENK); w = .36
    def don(t): q = t / .15; i = math.floor(q); u = sak(0, .55, q - i, .10); ek = [(0, 0, 1), (1, 0, 0), (0, 1, 0)]; m = I(); [m.__imatmul__(REK(ek[j % 3], 90)) if False else None for j in range(0)]; m = I()
    # küp dönüşü: her .15 sn'de bir çeyrek tur
    def don(t):
        m = I(); ek = [(0, 0, 1), (1, 0, 0), (0, 1, 0)]
        for j in range(12):
            u = sak(.15 * j + .02, .15 * j + .10, t, .12)
            if t > .15 * j: m = REK(ek[j % 3], 90 * u) @ m
        return m
    G = []; g = lambda t: 1 - .30 * ss(.14, .45, t)
    for k in range(6):
        f = kup_net(w, k); b = .022 * k
        def M(t, k=k, f=f, b=b): u = firla(b, b + .11, t); return don(max(0, t - .13)) @ RY(45 * (1 - ss(.10, .16, t))) @ KUC(g(t) * (.3 + .7 * u)) @ T(0, w / 2, 0) @ (T(-w / 2, -w - .5 * (1 - firla(b, b + .06, t)), -w / 2) if k == 5 else f(88 * sak(b + .04, b + .13, t, .03) - 40 * (1 - u)))
        G.append(Govde(levha(w, w, .05, .08, KIZ if k % 2 else TUR, mr=BEYAZ, kont=.016), M))
    for k in range(4): G.append(Govde(kiymik(.7, .03, BEYAZ, TUR, .010), lambda t, k=k: RY(90 * k + 200 * t) @ RX(20) @ T(0, 0, .95 - 1.6 * ((t * 3.3 + k * .25) % 1.) * .45) @ RX(-90) @ KUC(.9 * np.sin(np.pi * ((t * 3.3 + k * .25) % 1.)) ** .6 * lin(.05, .12, t) * (1 - lin(.40, .45, t)))))
    T_.parca('kat', .45, G, fps=30)
    # açılım patlaması: ileri +Y; w=1.0 levha
    W2 = 1.0; G = []
    for k in range(6):
        f = kup_net(W2, k)
        def M(t, k=k, f=f): sc = .28 + .72 * sak(0, .08, t, .16); q = 88 - 96 * sak(.0, .10, t, .10) + 14 * ss(.12, .22, t); ile = .9 * firla(.02, .20, t); d = float(lin(.42 + .03 * k, .62 + .03 * k, t)); return T(0, ile, 0) @ RY(45) @ KUC(sc * (1 - ss(.74, .86, t))) @ RY(-45) @ T(0, 0, -5.2 * d * d * .5) @ RX(-60 * d * d * (1 if k % 2 else -1)) @ RY(45) @ (T(0, .10 + 2.4 * firla(.02, .16, t), 0) @ RY(180 * firla(.02, .30, t)) @ T(-W2 / 2, 0, -W2 / 2) if k == 5 else f(q))
        G.append(Govde(levha(W2, W2, .08, .15, KIZ if k % 2 else TUR, mr=BEYAZ, kont=.024), M))
    for k in range(12):
        a = 30 * k + 15; G.append(Govde(kiymik(1.1 if k % 2 else .7, .07, BEYAZ if k % 2 else TUR, KIZ, .016), lambda t, a=a, k=k: RY(a) @ T(0, .15 + .9 * firla(.03, .3, t), 0) @ RX(62) @ T(0, .5 + 2.3 * firla(.03, .24, t), 0) @ KUC(lin(.025, .05, t) * (1 - lin(.20, .32, t)))))
    T_.parca('patla', .88, G, fps=30, tut=((.24, .41),))
    return T_


# =============================================================== 7. Ageita (hiraishin_dorai)
def j_hiraishin_dorai():
    """Hedefin altında altıgen döşeme kapağı: altı üçgen kanat dikilir, hedefin üstüne kapanır, tıklayıp yere gömülür. 14 m yukarıda ters kapak açılıp hedefi bırakır."""
    T_ = Teknik('hiraishin_dorai', RENK); R = 1.75; yk = R * math.cos(math.pi / 6); yan = R
    ucgen = lambda on: plaka([(-yan / 2, 0), (yan / 2, 0), (0, yk * .985)], .06, .68, on, BEYAZ, SARI, TUR if on != TUR else KIZ, moy=.17, kont=.018)
    def cer(f):          # kapağın kenar çerçevesi + karanlık boşluk
        G = [Govde(kutu(R * 1.12, .16, .13, SARI, KIZ, .016), lambda t, k=k: RZ(60 * k) @ T(0, yk + .05, 0) @ KUC(f(t))) for k in range(6)]; a = Ag(); q = [a.n(yk / math.cos(math.pi / 6) * math.sin(math.radians(60 * i + 30)), yk / math.cos(math.pi / 6) * math.cos(math.radians(60 * i + 30)), .035) for i in range(6)]; a.f(q[::-1], KOR, 0); G.append(Govde(a, lambda t: KUC(f(t)))); return G
    def kanat(ac, f): return [Govde(ucgen(KIZ if k % 2 else TUR), lambda t, k=k: RZ(60 * k) @ KUC(f(t)) @ T(0, yk, .10) @ RX(ac(t, k))) for k in range(6)]
    # +Z dik kanat; RX(+) = içe (merkeze) yatar:  0 = dik, 90 = kapalı
    f = lambda t: sak(0, .06, t, .05) * (1 - ss(.50, .60, t)); G = cer(f) + kanat(lambda t, k: 88 - 112 * sak(.02 + .008 * k, .13 + .008 * k, t, .08) + 112 * sak(.22 + .012 * k, .30 + .012 * k, t, .03), f)
    G.append(Govde(boru(.16, 0, .10, 6, TUR, BEYAZ, .016), lambda t: T(0, 0, .12 + .5 * (1 - sak(.30, .37, t, .02))) @ RZ(120 * sak(.37, .44, t, .1)) @ KUC(lin(.29, .31, t) * (1 - ss(.50, .58, t)))))          # kilit düğmesi: iner, çevrilir
    T_.parca('alt', .62, G, fps=30, tut=((.155, .215), (.445, .495)))
    # üst: ters asılı (aşağı bakar) : parça düğümü 14 m'de; model aşağı -Z açılır
    TERS = RX(180); f = lambda t: sak(0, .06, t, .08) * (1 - ss(.62, .74, t)); G = cer(f) + kanat(lambda t, k: 88 - 118 * sak(.03 + .006 * k, .12 + .006 * k, t, .14) + 116 * sak(.40 + .015 * k, .49 + .015 * k, t, .03), f)
    for k in range(9): a = 40 * k; G.append(Govde(kiymik(1.0, .05, BEYAZ if k % 3 else TUR, KIZ, .013), lambda t, a=a, k=k: RZ(a) @ T(0, .75, .2 + 2.6 * firla(.08, .30, t)) @ RX(90) @ KUC(lin(.075, .10, t) * (1 - lin(.24, .36, t)))))
    for g in G: g.M = (lambda m: lambda t: TERS @ m(t))(g.M)
    T_.parca('ust', .76, G, fps=30, tut=((.17, .235), (.24, .395)) if False else ((.37, .395),))
    # yere çakılış: hedef yere indiğinde kapak izi: altı üçgen döşeme kalkıp oturur
    G = [Govde(ucgen(KIZ if k % 2 else TUR), lambda t, k=k: RZ(60 * k) @ T(0, .20 + .55 * firla(0, .10, t), .03 + .03 * (k % 2)) @ RZ(30 * firla(.02, .20, t)) @ RX(-88 + 70 * math.sin(math.pi * float(lin(.0, .26 + .02 * k, t))) ** .7) @ KUC(sak(0, .05, t, .05) * (1 - ss(.62, .78, t)))) for k in range(6)]
    for k in range(8): a = 45 * k + 10; vz = 4 + .5 * (k % 3); G.append(Govde(kiymik(.45, .06, TUR if k % 2 else BEYAZ, KIZ, .013), (lambda a, vz, k: lambda t: RZ(a) @ T(0, .8 + 3.2 * min(t, vz / 7), max(.04, vz * min(t, vz / 7) - 7 * min(t, vz / 7) ** 2)) @ RX(math.degrees(math.atan2(vz - 14 * t, 3.2)) if t < vz / 7 else 0) @ KUC(lin(0, .02, t) * (1 - ss(.66, .80, t))))(a, vz, k)))
    T_.parca('dus', .82, G, fps=30)
    return T_


# =============================================================== 8. Rokumai Orito (rasen_senko_cho_rinbuko_sanshiki)
def j_rasen_senko_cho_rinbuko_sanshiki():
    """Altı menteşe direği altıgen kurar (R 5 m). Her geçişte iki direk arasındaki duvar ŞAK kapanır; altısı kapanınca duvarlar içe devrilip çatıda çarpışır, fırıldak gibi dışa açılıp düşer."""
    T_ = Teknik('rasen_senko_cho_rinbuko_sanshiki', RENK); R = 5.; H = 3.0; ke = R
    # direk: yere iner, halka açılır (tek direk; oyun altısını koyar), bekler, sonda gömülür
    G = [Govde(boru(.13, 0, H, 6, KIZ, SARI, .020), lambda t: T(0, 0, 4 * (1 - float(lin(0, .10, t)) ** 2)) @ KUC(1)), Govde(igne(.26, H - .1, H + .22, H + .75, 4, TUR, SARI, .020), lambda t: T(0, 0, 4 * (1 - float(lin(0, .10, t)) ** 2)) @ RZ(90 * sak(.10, .22, t, .1)))]
    for z in (.35, 1.5, 2.65): G.append(Govde(boru(.19, z - .10, z + .10, 6, SARI, SARI, .016), lambda t: T(0, 0, 4 * (1 - float(lin(0, .10, t)) ** 2))))
    for k in range(4): G.append(Govde(dilim(.42, .60, .05, .016), lambda t, k=k: T(0, 0, 4 * (1 - float(lin(0, .10, t)) ** 2)) @ RZ(90 * k + 45) @ T(0, .14, .06) @ RX(-4 - 82 * sak(.10 + .02 * k, .20 + .02 * k, t, .1))))
    for g in G: g.M = (lambda m: lambda t: BOY(1 - .999 * ss(1.72, 1.92, t)) @ m(t))(g.M)
    T_.parca('direk', 1.94, G, fps=30, tut=((.27, 1.715),))
    # duvar: iki direk arası (5 m, +X boyunca), üç kanat sırayla açılıp kilitlenir; bedenin vuruşu: orta kanat içe (+Y merkez) çarpar
    G = []; w = ke / 3
    for i in range(3):
        b = .018 * i
        def M(t, i=i, b=b): ac = (150 if i % 2 else -150) * (1 - sak(b, b + .07, t, .06)); return T(-ke / 2 + w * i, 0, .08) @ RZ(ac) @ KUC(lin(b, b + .02, t))
        G.append(Govde(levha(w * .985, H - .35, .09, .18, (KIZ, TUR, KIZ)[i], mr=(TUR, KIZ, TUR)[i], kont=.026), M))
    for k in range(5): G.append(Govde(kiymik(1.5, .08, BEYAZ if k % 2 else TUR, KIZ, .016), lambda t, k=k: T(-1.6 + .8 * k, .2 + 2.6 * firla(.07, .26, t), .6 + .38 * ((k * 2) % 5)) @ KUC(lin(.065, .09, t) * (1 - lin(.18, .28, t)))))
    T_.parca('duvar', .30, G, fps=30, tut=((.14, .17),))
    # son: altı duvar içe devrilir, ortada kapanır; dışa fırıldak gibi açılır, düz kalır, sırayla menteşesinden kapanıp yok olur
    G = []; yk = ke * math.cos(math.pi / 6)
    for k in range(6):
        P = plaka([(-ke / 2, 0), (ke / 2, 0), (.42, H * 1.28), (-.42, H * 1.28)], .11, .74, KIZ if k % 2 else TUR, BEYAZ, SARI, TUR if k % 2 else KIZ, moy=.55, kont=.030)
        def M(t, k=k): q = 72 * sak(.0, .10, t, .03) - 166 * sak(.16, .27, t, .04); kp = ss(.80 + .04 * k, .98 + .04 * k, t); return RZ(60 * k) @ T(0, yk, .06 + .05 * (k % 2)) @ RZ(26 * ss(.17, .27, t)) @ RX(q) @ S(max(1e-3, 1 - kp), 1, 1)
        G.append(Govde(P, M))
    for k in range(12):
        a = 30 * k; L_ = 2.6 if k % 2 else 1.7
        G.append(Govde(kiymik(L_, .16, BEYAZ if k % 2 else TUR, KIZ, .026), lambda t, a=a, k=k: RZ(a) @ T(0, .4 + 3.4 * firla(.16, .42, t), 1.3 + .5 * (k % 3)) @ RX(16) @ KUC(sak(.15, .19, t, .1) * (1 - ss(.38, .52, t)))))
    G.append(Govde(igne(.75, .5, 1.6, 3.4, 4, BEYAZ, TUR, .035), lambda t: RZ(45 + 180 * ss(.10, .40, t)) @ T(0, 0, 0) @ KUC(sak(.08, .15, t, .2) * (1 - ss(.26, .40, t)))))
    for k in range(18):
        a = 20 * k + 6; r = 2.2 + 1.1 * (k % 3); vz = 4.5 + .8 * ((k * 5) % 4); b = .18
        def M(t, a=a, r=r, vz=vz): u = max(0, t - b); sn = vz / 7; u1 = min(u, sn); return RZ(a) @ T(0, r + 3.4 * u1, max(.05, vz * u1 - 7 * u1 * u1)) @ RX(-88 - 720 * u1 / sn) @ KUC((u > 0) * (1 - ss(1.0, 1.2, t)))
        G.append(Govde(plaka([(-.24, 0), (.20, 0), (.10, .42), (-.16, .34)], .07, .6, KIZ if k % 2 else TUR, BEYAZ, KOR, kont=.016), M))
    T_.parca('son', 1.24, G, fps=30, tut=((.11, .155),))
    return T_



if __name__ == '__main__': raise SystemExit('REDDEDİLEN tasarım: çalıştırılmaz (teslim klasörüne yazardı). Yerine yol_yirtik.py')
