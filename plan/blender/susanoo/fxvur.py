"""Her vuruşun kendi yer izi. Bağlam: V_ vuruş noktası (z), t vuruş anı."""
from fxkit import *
def z1(z, L, x=0): return [(x, z), (x, z + L)]
def kilic_4(f, z, t): yarik(f, [(0, z - .6), (.08, z + 1.2), (-.1, z + 2.6), (.05, z + 4.6)], .2, t, 14, yuk=.26); parca(f, (0, 0, z), 9, .09, 2.4, t); [levha(f, (sg * (.42 + .1 * k), 0, z + .2 + .75 * k), (sg, 0, .3), .62 - .07 * k, .34, t + .05 + .06 * k, 32) for k in range(5) for sg in (1, -1)]
def kilic_agir(f, z, t): yarik(f, [(0, .5), (0, z + .4)], .13, t - .08, 18, yuk=.12); [levha(f, ((-1) ** k * .1, 0, z + .1 + .62 * k), (0, 0, -1), .6 + .24 * k, .5 + .05 * k, t + .045 * k, -22, ad="yelken") for k in range(6)]; parca(f, (0, 0, z + .3), 8, .1, 3.2, t, yon=(0, 0, .8))
def mizrak_3(f, z, t):
    yarik(f, z1(z - .1, 4.4), .05, t, 16, yuk=.05, taslar=False)
    for k in range(6): cember(f, (0, 0, z + .75 * k), .2 + .02 * k, 5, t + .055 * k, .34 + .07 * k, .2, 38, a0=k, a1=k + TAU, bant=k % 2 == 0)
def mizrak_agir(f, z, t): [yarik(f, [(0, z), (sin(a) * L * .5 + .05, z + cos(a) * L * .5), (sin(a) * L, z + cos(a) * L)], .1, t, 14, yuk=.12) for a, L in ((0, 3.0), (.9, 1.7), (-.9, 1.7), (2.2, 1.0), (-2.2, 1.0))]; [levha(f, (0, 0, z + .5 + .5 * k), (0, 0, 1), .95 - .1 * k, .26, t + .05 * k, 12) for k in range(3)]; parca(f, (0, 0, z), 8, .08, 2.8, t)
def cift_3(f, z, t): [yarik(f, [(sg * -.9, z - .75), (0, z), (sg * 1.5, z + 1.5)], .15, t, 14, yuk=.18) for sg in (1, -1)]; cember(f, (0, 0, z), .4, 4, t, .55, .4, 34, a0=pi / 4, bant=True); parca(f, (0, 0, z), 8, .08, 2.4, t)
def cift_agir(f, z, t): [yarik(f, [(sg * 1.7, z - 1.1), (sg * 1.5, z - .1), (sg * .8, z + .7), (0, z + 1.0)], .13, t - .06, 16, yuk=.15) for sg in (1, -1)]; [levha(f, (sg * .22, 0, z + 1.05), (sg * -.5, 0, .4), 1.15, .5, t + .06, 14) for sg in (1, -1)]; levha(f, (0, 0, z + 1.4), (0, 0, 1), .8, .5, t + .11, 24); parca(f, (0, 0, z + 1), 7, .09, 2.8, t + .06)
def gun_3(f, z, t):
    for k in range(7): a = lerp(-1.05, 1.05, k / 6); d = V((sin(a), 0, cos(a))); yarik(f, [(d.x * .3, z - .6 + d.z * .3), (d.x * 2.0, z - .6 + d.z * 2.0)], .1, t, 16, yuk=.1, taslar=False); levha(f, V((0, 0, z - .6)) + d * 2.25, d, .5, .75, t + .1, 40, sivri=.8, bant=k % 2 == 0)
def gun_agir(f, z, t):
    for j in range(4):
        for k in range(5 + j): a = lerp(-.55, .55, k / (4 + j)); r = 1.1 + .85 * j; d = V((sin(a), 0, cos(a))); levha(f, d * (z * .4 + r), d, .32 + .16 * j, .36, t + .07 * j + abs(k - 2 - j / 2) * .012, 55 - 6 * j, sivri=.85, bant=(k + j) % 3 == 0)
def tir_3(f, z, t): yarik(f, [(.1, z + .8), (.55, z + .3), (.5, z - .4), (.05, z - .85)], .19, t + .3, 5, yuk=.24); levha(f, (0, 0, z + .95), (0, 0, 1), .9, .55, t, 10); [levha(f, (sg * .35, 0, z - .95 + .1 * sg), (sg, 0, -.8), .5, .35, t + .55, 45) for sg in (1, -1)]; parca(f, (0, 0, z - .8), 8, .09, 2.0, t + .5, yon=(0, 0, -.7))
def tir_agir(f, z, t): yarik(f, [(sin(a) * r, cos(a) * r) for a, r in [(-1.0 + TAU * k / 20, 1.25 + .035 * k) for k in range(21)]], .1, t - .16, 26, yuk=.13, adim=.42); cember(f, (0, 0, 0), 2.25, 12, t + .1, .55, .4, 48, bant=True)
def cek_3(f, z, t):
    for j, (r, n, h, e) in enumerate(((.45, 7, .3, 70), (.85, 10, .5, 50), (1.3, 13, .72, 34))): cember(f, (0, 0, z), r, n, t + .05 * j, h, .42, e, a0=j * .3, a1=j * .3 + TAU, bant=j == 1)
    parca(f, (0, 0, z), 12, .11, 3.0, t)
def cek_agir(f, z, t):
    [yarik(f, [(sin(a) * .4, z + cos(a) * .4), (sin(a) * 2.6, z + cos(a) * 2.6)], .15, t, 15, yuk=.16) for a in [TAU * k / 7 for k in range(7)]]
    for j in range(3): cember(f, (0, 0, z), .7 + .8 * j, 7 + 3 * j, t + .09 * j, .5 + .22 * j, .42 + .06 * j, 40 - 8 * j, a0=.4 * j, a1=.4 * j + TAU, bant=j == 2)
    parca(f, (0, 0, z), 12, .13, 3.8, t)
def kan_3(f, z, t): [levha(f, (sin(a) * r, 0, cos(a) * r + .2), (sin(a), 0, cos(a)), .3 + .16 * (r - 1), .3, t + .05 * (r - 1.4), 52, bant=(i + j) % 3 == 0) for j, r in enumerate((1.4, 2.0, 2.6)) for i, a in enumerate([lerp(-.2 - .1 * j, 1.1, k / (3 + j)) for k in range(4 + j)])]; parca(f, (.4, .8, z), 10, .1, 2.6, t, yon=(.8, 0, .6))
def kan_agir(f, z, t):
    for k, (x, dz, dt, s_) in enumerate(((-.35, -.1, 0, .8), (.35, .1, .32, 1.0), (0, .55, .72, 1.45))): cember(f, (x, 0, z + dz), .42 * s_, 7, t + dt, .42 * s_, .3 * s_, 48, a0=k, a1=k + TAU, bant=True); cember(f, (x, 0, z + dz), .2 * s_, 5, t + dt, .2 * s_, .26 * s_, 75); parca(f, (x, 0, z + dz), 5, .08 * s_, 2.2, t + dt)
def asa_3(f, z, t): [yarik(f, [(0, z), (sin(a) * L, z + cos(a) * L)], .13 if k % 2 == 0 else .07, t, 15, yuk=.15 if k % 2 == 0 else .07) for k, (a, L) in enumerate([(TAU * k / 8, 2.4 if k % 2 == 0 else 1.2) for k in range(8)])]; [levha(f, (sin(a) * 2.5, 0, z + cos(a) * 2.5), (sin(a), 0, cos(a)), .8, .3, t + .17, 8) for a in (0, pi / 2, pi, -pi / 2)]
def asa_agir(f, z, t): [levha(f, (sin(a) * r, 0, z + .9 + j * .0 + cos(a) * r), (cos(a), 0, -sin(a)), .35 + .2 * r, .34, t + .04 * i, 30, bant=i % 2 == 0) for j in range(4) for i, (a, r) in enumerate([(j * pi / 2 + .32 * i, .35 + .36 * i) for i in range(4)])]; yarik(f, z1(z - .4, .9), .08, t - .04, 16, yuk=.08)
def fum_3(f, z, t): [yarik(f, [(sin(a) * .15, z + cos(a) * .15), (sin(a) * .9 + cos(a) * .12, z + cos(a) * .9 - sin(a) * .12), (sin(a) * 1.6, z + cos(a) * 1.6)], .11, t, 14, yuk=.13) for a in [TAU * k / 6 for k in range(6)]]; [levha(f, (sin(a) * .6, 0, z + cos(a) * .6), (sin(a), 0, cos(a)), .5, .26, t + .06, 18) for a in [TAU * (k + .5) / 6 for k in range(6)]]
def fum_agir(f, z, t): [yarik(f, [(sg * .22, z), (sg * .3, z + 2.4), (sg * .1, z + 5.2)], .06, t + .05, 20, yuk=.09, adim=.6) for sg in (1, -1)]; [levha(f, (0, 0, z + .8 + 1.1 * k), (0, 0, 1), .22, .3, t + .1 + .055 * k, 60) for k in range(4)]
def kub_3(f, z, t):
    yarik(f, z1(z - .7, 2.6), .1, t, 16, yuk=.1, taslar=False)
    for sg in (1, -1): p = P("kapi"); p.slab([(0, -1.1), (.75, -1.1), (.75, 1.1), (0, 1.1)], .2, TASA, Matrix(((sg, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), TAS, inset=.05); p.slab([(.12, -.8), (.6, -.8), (.6, .8), (.12, .8)], .24, TAS, Matrix(((sg, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))), KENAR, inset=.03); f.ekle(p, (sg * .12, 0, z + .6), [(0, (0, -.3, 0), None, .001), (t - .001, (0, -.3, 0), None, .001), (t + .02, (0, -.08, 0), None, 1), (t + .16, (sg * .1, .02, 0), ((0, 0, 1), sg * 62), 1), (t + .26, (sg * .1, .02, 0), ((0, 0, 1), sg * 50), 1)])
    parca(f, (0, 0, z + .5), 9, .1, 3.0, t)
def kub_agir(f, z, t): [levha(f, (sin(a) * 2.0, 0, cos(a) * 2.0), (sin(a), 0, cos(a)), .75 + .3 * sin(pi * k / 10), .52, t - .06 + .016 * k, 24, sivri=.9, bant=k % 2 == 0) for k, a in enumerate([lerp(-1.35, 1.35, k / 10) for k in range(11)])]; yarik(f, [(sin(a) * 1.65, cos(a) * 1.65) for a in [lerp(-1.4, 1.4, k / 9) for k in range(10)]], .1, t - .06, 26, yuk=.08, taslar=False); parca(f, (0, .2, z), 8, .1, 2.6, t, yon=(.5, 0, .6))
def pen_3(f, z, t): [yarik(f, [(x, z + .35), (x * 1.15, z - .1), (x * 1.3, z - .55)], .06, t, 8, yuk=.12, adim=.3) for x in (-.52, -.38, -.24, -.1, .1, .24, .38, .52)]; cember(f, (0, 0, z + .5), .45, 5, t, .4, .34, 30, a0=-1.1, a1=1.1, bant=True)
def pen_agir(f, z, t):
    for sg in (1, -1):
        for k in range(4): p = P("tirnakiz"); M = Matrix(((sg, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); w = .42 - .05 * k; p.slab([(0, -.5), (w, -.42), (w * 1.1, .4), (0, .5)], .17 - .02 * k, TASA if k % 2 else TAS, M, TASK, inset=.04); p.slab([(.05, -.3), (w * .7, -.26), (w * .7, .24), (.05, .3)], .19 - .02 * k, ACIK, M, KENAR, inset=.02) if k == 1 else None; a = 20 + 32 * k; f.ekle(p, (sg * (.2 + .3 * k), .02, z + .25), [(0, (0, -.3, 0), None, .001), (t - .06, (0, -.3, 0), None, .001), (t - .03, (0, -.05, 0), None, 1), (t + .14, (0, .18 * k, 0), ((0, 0, 1), sg * a * 1.15), 1), (t + .24, (0, .16 * k, 0), ((0, 0, 1), sg * a), 1)])
    yarik(f, z1(z - .4, 1.4), .16, t - .06, 14, yuk=.1, taslar=False); parca(f, (0, 0, z), 12, .1, 3.4, t)
def kus_3(f, z, t): yarik(f, [(sin(a) * (2.35 + .22 * sin(6 * a)), cos(a) * (2.35 + .22 * sin(6 * a))) for a in [lerp(-1.2, 1.2, k / 16) for k in range(17)]], .07, t - .08, 34, yuk=.12, adim=.36)
def kus_agir(f, z, t):
    for k in range(9): yarik(f, z1(z - .4 + .72 * k, .5), .055, t + .028 * k, 20, yuk=.05, taslar=False); p = P("filiz"); h = .4 + .07 * k; [p.lathe([(.07 - .012 * j, h * j / 3), (.075 - .012 * j, h * j / 3 + .02), (.05 - .01 * j, h * (j + .92) / 3)], TAS if j % 2 else TASA, 7) for j in range(3)]; p.spike((0, h * .97, 0), (0, 1, .2), .2, .03, ACIK, tip=KEMIK); f.cik(p, ((-1) ** k * .12, 0, z + .2 + .72 * k), t + .03 + .028 * k, .1, yuk=h)
def hexa(f, o, r, t, y=.05, ust=TASA, cizgi=True, gom=None, d=.12):
    p = P("altigen"); p.lathe([(r, -.25), (r, y - .03), (r * .92, y), (0, y)], TAS, 6, roles=[TAS, KENAR if cizgi else TASK, ust]); f.cik(p, o, t, d, yuk=max(.3, y), gom=gom)
def kal_3(f, z, t): hexa(f, (0, 0, z), .5, t, .03, ACIK); [hexa(f, (sin(a) * r, 0, z + cos(a) * r), .46, t + .05 * j, .07 + .1 * ((k * 7) % 3) + .06 * j, TASA if k % 2 else TAS, k % 3 == 0) for j, (r, n) in enumerate(((.88, 6), (1.72, 12))) for k, a in enumerate([TAU * (q + .5) / n for q in range(n)])]
def kal_agir(f, z, t): [hexa(f, (sin(a) * 1.55, 0, cos(a) * 1.55), .36, t + .05 * abs(k - 3), 1.15 - .14 * abs(k - 3), ACIK if k == 3 else TASA, True, gom=3.1) for k, a in enumerate([lerp(-1.25, 1.25, q / 6) for q in range(7)])]; [levha(f, (sin(a) * 2.1, 0, cos(a) * 2.1), (sin(a), 0, cos(a)), .55, .4, 3.2, 46) for a in (-.7, -.35, 0, .35, .7)]
def yok_3(f, z, t): p = P("yumrukizi"); p.slab([(-.55, -.45), (.55, -.45), (.62, .1), (.4, .5), (-.4, .5), (-.62, .1)], .06, KOYU, rot(X, 90), TASK); [p.box((x, .03, .22), (.2, .03, .3), PLAKA) for x in (-.36, -.12, .12, .36)]; f.cik(p, (0, 0, z), t, .06); cember(f, (0, 0, z), .95, 9, t, .7, .5, 40, bant=True); [yarik(f, [(sin(a) * .7, z + cos(a) * .7), (sin(a) * 2.1, z + cos(a) * 2.1)], .09, t, 14, yuk=.1, taslar=False) for a in (.3, 1.4, 2.6, -.6, -1.7, -2.8)]; parca(f, (0, 0, z), 10, .1, 2.8, t)
def yok_agir(f, z, t):
    for k in range(5): p = P("sutun"); r = .42 - .05 * k; p.lathe([(r * .9, -.2), (r, 0), (r * .94, .34), (r * .7, .42), (0, .42)], TAS if k % 2 else TASA, 6, roles=[TASK, TASA if k % 2 else TAS, KENAR, ACIK if k == 4 else TASA], a0=k * .4); f.cik(p, (0, .34 * k, z + .1 + .07 * k * k * .5), t - .05 + .025 * k, .12, yuk=.5 + .3 * k)
    cember(f, (0, 0, z + .1), .6, 6, t - .04, .5, .36, 42); parca(f, (0, .3, z), 10, .1, 3.8, t)
def yay_3(f, z, t): [(cember(f, (x, 0, q), .3, 5, t + .16 + .05 * k, .45, .24, 36, a0=k, a1=k + TAU, bant=True), yarik(f, [(x, q), (x * 1.3, q + 1.0)], .06, t + .18 + .05 * k, 14, yuk=.07)) for k, (x, q) in enumerate(((0, 2.2), (-.55, 2.7), (.55, 2.7)))]
def yay_agir(f, z, t):
    for k in range(7):
        for sg in (1, -1): p = P("kivrim"); g = lambda u, v, sg=sg: V((sg * (.12 + .5 * sin(v * 1.9)), .75 * (1 - cos(v * 1.9)) * .8, (u - .5) * .7)); p.ref = (0, .9, 0); p.plate(g, 2, 5, .1, TASA, KENAR, .14, .3, "d", back=TAS); f.cik(p, (0, 0, .9 + .75 * k), t + .03 * k + .02, .12, 1 + .06 * k, yuk=.4)
    yarik(f, z1(.7, 5.4), .12, t, 24, yuk=.05, taslar=False, adim=.6)
def isk_agir(f, z, t): [yarik(f, [(x0, z), (x1, z + L)], .12, t, 9, yuk=.13, adim=.35) for x0, x1, L in ((-.32, -.75, .45), (-.18, -.3, 1.0), (0, 0, 1.15), (.18, .3, 1.0), (.32, .55, .75))]; cember(f, (0, 0, z - .1), .5, 5, t, .4, .34, 48, a0=pi * .6, a1=pi * 1.4); parca(f, (0, 0, z), 7, .1, 2.2, t)
# iz + küçük vuruş taşı: ilk adımlar
def ufak(f, z, t, tur, sg):
    """ilk vuruşların yer izi: silah türüne göre rüzgâr yarığı değil gerçek sürtme"""
    if tur == "bic": yarik(f, [(sin(a) * z, cos(a) * z) for a in [sg * lerp(-.75, .75, k / 6) for k in range(7)]], .045, t - .05, 30, yuk=.07)
    elif tur == "sap": yarik(f, z1(z * .75, z * .55), .04, t, 18, yuk=.06)
    elif tur == "ez": cember(f, (0, 0, z * .85), .32, 6, t, .26, .26, 55); parca(f, (0, 0, z * .85), 5, .06, 1.8, t)
YER = dict(kilic_4=kilic_4, kilic_agir=kilic_agir, mizrak_3=mizrak_3, mizrak_agir=mizrak_agir, cift_kilic_3=cift_3, cift_kilic_agir=cift_agir, gunbai_3=gun_3, gunbai_agir=gun_agir, tirpan_3=tir_3, tirpan_agir=tir_agir, cekic_3=cek_3, cekic_agir=cek_agir, kanabo_3=kan_3, kanabo_agir=kan_agir, asa_3=asa_3, asa_agir=asa_agir, fuma_3=fum_3, fuma_agir=fum_agir, kubikiri_3=kub_3, kubikiri_agir=kub_agir, pence_3=pen_3, pence_agir=pen_agir, kusanagi_3=kus_3, kusanagi_agir=kus_agir, kalkan_3=kal_3, kalkan_agir=kal_agir, yok_3=yok_3, yok_agir=yok_agir, yay_3=yay_3, yay_agir=yay_agir, iskelet_agir=isk_agir)
UFAK = {"kilic_1": ("bic", 1), "kilic_2": ("bic", -1), "kilic_3": ("bic", 1), "mizrak_1": ("sap", 1), "mizrak_2": ("bic", 1), "cift_kilic_1": ("bic", 1), "cift_kilic_2": ("bic", -1), "gunbai_1": ("bic", 1), "gunbai_2": ("bic", -1), "tirpan_1": ("bic", 1), "tirpan_2": ("bic", -1), "cekic_1": ("bic", 1), "cekic_2": ("ez", 1), "kanabo_1": ("ez", 1), "kanabo_2": ("ez", 1), "asa_1": ("bic", 1), "asa_2": ("bic", -1), "fuma_1": ("bic", 1), "fuma_2": ("bic", -1), "kubikiri_1": ("ez", 1), "kubikiri_2": ("bic", -1), "pence_1": ("sap", 1), "pence_2": ("sap", 1), "kusanagi_1": ("sap", 1), "kusanagi_2": ("bic", -1), "yok_1": ("sap", 1), "yok_2": ("bic", -1), "kalkan_1": ("sap", 1), "kalkan_2": ("bic", 1), "yay_1": ("sap", 1), "yay_2": ("bic", -1), "iskelet_1": ("bic", 1), "iskelet_2": ("bic", -1)}
UZ = {"pence": .75, "yok": .16, "kalkan": .16, "iskelet": .2, "yay": 1.1}   # izde kullanılan uç uzaklığı
def vurus_fx(K, L, d):
    """klipten: gerçek namlu yolu izi + yer izi"""
    ad = K.ad.rsplit("_", 1)[0]; f = Fx("fx_" + K.ad); t = d["vurus"]; w0, w1 = d["pencere"]; i0, i1 = max(0, round(w0 * 30) - 1), min(len(L) - 1, round(max(w1, t) * 30) + 1); R_.seed(K.ad); u = K.uc if K.uc >= .3 and ad != "pence" else UZ[ad]
    sap_ = K.ad in ("mizrak_1", "mizrak_3", "kusanagi_1", "kusanagi_agir", "asa_3", "asa_agir", "yok_1", "kalkan_1", "kalkan_agir", "yay_1", "yay_3", "yay_agir", "fuma_agir")
    for g, b in (("G", "b"), ("GL", "bl")):
        if g == "GL" and (K.sol == "bos" or K.iki is not None): continue
        if ad in ("pence", "yok", "kalkan", "iskelet"): b = "e" if g == "G" else "el"
        if ad == "yay" and g == "G": continue
        A = [L[i][g] + L[i][b] * u * .42 for i in range(i0, i1 + 1)]; B = [L[i][g] + L[i][b] * u for i in range(i0, i1 + 1)]; yol = sum((q - p).length for p, q in zip(B, B[1:]))
        if ad in ("yok", "iskelet", "kalkan"): A = [q - V((0, .16, 0)) for q in B]; B = [q + V((0, .16, 0)) for q in B]
        if yol > .55 and not sap_: yay_iz(f, A, B, [i / 30 for i in range(i0, i1 + 1)])
    i = min(len(L) - 1, round(t * 30)); uc = L[i]["G"] + L[i]["b" if ad not in ("pence", "yok", "kalkan", "iskelet") else "e"] * u
    if K.ad in ("kalkan_1", "kalkan_3", "yok_2", "pence_2", "iskelet_2"): uc = L[i]["GL"] + L[i]["el"] * u
    if ad == "yay": uc = V((0, 1.2, 1.4))
    if sap_ and K.ad not in ("asa_3", "yay_3"):   # saplama: ucun önünde ileri kaçan üç sert halka
        for k in range(3): p = P("halka"); r = .16 + .1 * k; p.ring((0, 0, 0), r, (.02, .035), [KEMIK, ACIK, ANA][k], (0, 0, 1), 18, 4); f.an(p, uc + V((0, 0, .1 + .25 * k)), t + .02 * k, t + .2 + .03 * k, .5, 1.25, (0, 0, .5))
    cakma(f, uc, .3 if K.ad in YER else .2, t, 8, (0, 0, 1)); z = max(1.0, min(2.6, math.hypot(uc.x, uc.z)))
    if K.ad == "asa_3": z = .75
    if K.ad in YER: YER[K.ad](f, z, t)
    else: ufak(f, z, t, *UFAK[K.ad])
    return f
