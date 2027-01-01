"""fuuton_shinkuu - ağızdan art arda dört mermi (.12 sn ara, 45 m/sn, yarıçap .5). Önerilen özgün ad: Fūton: Utsuro Dane (kof tohum).
Fikir: KOF TOHUM. Her mermi iki yarım kabuklu, içi boş bir hava tohumu; boşluğu arkasındaki her şeyi peşinden çeker. Çarpınca kabuk ÇATLAR,
boşluk çevreyi içine çeker (iki kare durur) ve yeri aşağı oymak yerine YUKARI emer: toprak sivri bir diken gibi kalkar, çevresinde içe doğru sürüklenme çizgileri kalır."""
from hava import *
from tarz import yirtik, yirtma, sacinti
PALET = hava_rengi(-0.5)
PRE = .25; HEDEF = 11.; KUKLA = 11.; ARA = .12
ANLAR = [-.2, -.06, .02, .07, .14, .22, .28, .34, .44, .58, .72, 1.3]; SON = 1.8; VIDEO = ('arka', 'yan', 'hedef')
BAKIS = dict(yan=((12.5, 5.5, 2.6), (0, 6, 1.0), 56), on=((-3.4, 15.5, 2.6), (0, 6, 1.1), 48), uc=((3.4, -3.6, 2.7), (.2, 5, .9), 52), arka=((.45, -4.4, 2.75), (0, 11, 1.0), 48), hedef=((4.4, 7.4, 2.1), (0, 11.0, .9), 56))
YAKIN = [(-.06, (2.4, 2.6, 1.9), (0, .6, 1.2), 46), (.07, (2.4, 2.4, 1.9), (0, 3.2, 1.4), 54), (.30, (3.4, 8.4, 1.7), (0, 11, .9), 50), (.36, (3.4, 8.4, 1.7), (0, 11, .9), 50), (.50, (3.4, 8.4, 1.7), (0, 11, .9), 50), (1.5, (2.8, 8.2, 2.4), (0, 11.3, .3), 52)]
SAP = ((-.34, 0.), (.38, .5), (-.46, .9), (.32, -.35)); YUK = (1.05, .85, 1.25, .75)                         # dört merminin hedefteki yana / öne sapması ve yüksekliği


def cekim(k, t):
    """nefes: yerden ve yanlardan ağza düz çekilen kısa kesik çizgiler + taneler (döngü .4)"""
    for i in range(18):
        a = i * GA; f = (t / .4 * (1 + i % 2) + sa(i)) % 1; R = .5 + 1.5 * sa(i, 2); L = .5 + 2.2 * sa(i, 3); yol = lambda u: V3(np.cos(a) * R * (1 - u) ** 1.4, .06 + L * (1 - u), np.sin(a) * R * .75 * (1 - u) ** 1.4); p = pencere(yol, f * 1.35 - .35, f * 1.35, 6); p is None or k.serit(p, uc(6, .012 + .055 * sa(i, 4) ** 2, .65), kal=.4, ust=(np.cos(a), .1, np.sin(a)), kontur=.010)
    for i in range(7): f = (t / .4 + sa(i, 9)) % 1; k.tas(V3(sr(i, 8, -1.2, 1.2) * (1 - f) ** 1.3, .2 + 1.6 * (1 - f), -1.35 * (1 - f) ** 1.6 + .02), .03 + .02 * sa(i, 5), i, f * 7, kontur=.006)


def cikis(k, t):
    """ağız önü: tohumun arkasında kapanan dudak; dört kısa küt dil öne, iki uzun ince çizgi atış yönünde"""
    q = t / .16
    for i in (0, 2, 4): a = (.3, 1.25, 2.6, 3.4, 4.5, 5.6)[i]; b = (.5, .9, .6, 1.1, .45, .8)[i]; d = V3(np.cos(a) * .2, 1, np.sin(a) * .2); u = np.linspace(.15 + b * ss(.1, 1, q), .3 + b * (1 - (1 - q) ** 2) + .1, 5); k.serit(d * u[:, None], uc(5, (.12, .05, .10, .04, .09, .05)[i] * (1 - .6 * q), .4), ust=(np.cos(a), 0, np.sin(a)), kal=.35, kontur=.014)


def kabuk(k, y0, boy, r, ac, don, i=0, kop=.9, kal=1.):
    """iki yarım kabuk: sivri başta birleşir, arkaya doğru aralanır; içleri çelik mavisi, yalnız bir dilimi koyu (boşluk). ac: açıklık"""
    n = 9; m = 6; u = np.linspace(0, 1, n)
    for s in (0, 1):
        f = np.linspace(-1, 1, m); gen = (1.62, .88)[s]; bas = don + s * 2.85; V = np.empty((n, m, 3)); W = np.empty((n, m, 3))
        for j in range(n):
            q = r * np.sin(np.pi * (.06 + .80 * u[j])) ** .8 * (1 + .10 * s); itme = ac * u[j] ** 1.5 * r * 1.5
            for c in range(m): b = bas + f[c] * gen * (1 - .55 * u[j] ** 3); e = 1 + .12 * (abs(f[c]) > .9) * (sa(j, 60 + i + c + 9 * s) - .3); V[j, c] = [np.cos(b) * q * e + np.cos(bas) * itme, y0 + boy * (.5 - u[j]) - .12 * boy * abs(f[c]) * u[j] * sa(j, 3 + c), np.sin(b) * q * e + np.sin(bas) * itme]; W[j, c] = V[j, c] - V3(np.cos(b), 0, np.sin(b)) * r * .16 * kal
        renk = (1, 2, 3, 3, 1)
        for c in range(m - 1): k._bant(V[:, c + 1], V[:, c], renk[c], kop); k._bant(W[:, c], W[:, c + 1], (2, 3, 2, 1, 0)[c], kop)
        for A, B in ((V[:, 0], W[:, 0]), (W[:, -1], V[:, -1])): k._bant(A, B, 3, kop); k._bant(B, A, 3, kop)
        k._bant(V[-1], W[-1], 2, kop); k._bant(W[-1], V[-1], 2, kop); D = V + np.stack([np.cos(bas + f * gen), 0 * f, np.sin(bas + f * gen)], 1)[None] * .030; D[0, :, 1] += .05; D[-1, :, 1] -= .03
        for c in range(m - 1): k._bant(D[:, c], D[:, c + 1], 0, kop)


def mermi(k, t):
    """uçuş döngüsü (.20 sn, 5 kare): kabuk nefes alır gibi aralanıp kapanır; boşluğun peşine takılan çizgiler İÇERİ, arkadaki deliğe akar"""
    m = int(round(t / .04)) % 5; uz = (1.12, 1.0, .88, .94, 1.06)[m]; ac = (.03, .08, .15, .11, .05)[m]; kabuk(k, .15, 1.15 * uz, .30 / uz ** .4, ac, .5 + .16 * m, m)
    for i in range(5):
        a = i * GA + .3 * m; R = .07 + .13 * sa(i, 1); y0 = -.35 - .5 * ((sa(i, 2) + m / 5) % 1); L = (.7 + 1.0 * sa(i, 3) ** 1.5); u = np.linspace(0, 1, 6); p = np.stack([np.cos(a) * R * u ** .7, y0 - L * u, np.sin(a) * R * u ** .7], 1); k.serit(p, uc(6, .012 + .060 * sa(i, 4) ** 2, .3), ust=(np.cos(a), .1, np.sin(a)), kal=.35, kontur=.011, bant=(2, 3, 1))
    for i in range(3): a = i * 2.1 + m; k.tas(V3(np.cos(a) * .22, -1. - .7 * ((sa(i, 6) + m / 5) % 1), np.sin(a) * .22), .04, i, m, kontur=.008)


def carpma(k, t):
    """0-.07 çatlama + içe emiş (iki kare durur) | sonra kabuk parçaları savrulur, boşluk kapanır. +Y gidiş yönü"""
    if t < .075:
        q = t / .07; kabuk(k, 0, .95 * (1 - .15 * q), .34 + .12 * q, .55 + .9 * q, .9, 3)
        for i in range(9):                                                                                    # çevreden içeri çakılan çizgiler (uçları merkezde)
            a = i * GA; h = -.9 + 1.8 * sa(i, 1); d = bir(V3(np.cos(a), .5 * (sa(i, 2) - .6), h * .8)); L = .7 + .75 * sa(i, 3); u = np.linspace(.26, 1, 6) * (1 - .35 * q); k.serit(d * (u * L)[:, None] + V3(0, 0, 0), uc(6, .02 + .10 * sa(i, 4) ** 1.6, .22), ust=np.cross(d, V3(.3, .2, 1)), kal=.35, kontur=.016)
        return
    T = t - .075; q = T / .5; o = 1 - (1 - min(1, q)) ** 3
    if T < .07:                                                                                               # kapanma: kısa, iki yöne uzayan çakma (gidiş yönüne dik değil, dikey)
        for i, (x, z, L, w) in enumerate(((0, 1, 1.0, .13), (.35, -1, .55, .10), (1, .25, .5, .09), (-1, .1, .65, .10))): d = bir(V3(x, -.2, z)); k.serit(d * np.linspace(-.12, L, 6)[:, None], w * (1 - np.linspace(0, 1, 6)) ** .8 + .002, ust=(0, -1, 0), kal=.35, bant=(3, 3, 2), alt=(3, 3), kontur=.028)
    for i in range(7):                                                                                        # kabuk kırıkları: kavisli kısa dilimler
        a = i * GA + .4; d = bir(V3(np.cos(a), .35 - .9 * sa(i, 5), np.sin(a) * .9 + .25)); c = d * (.35 + (.9 + .8 * sa(i, 6)) * o) - V3(0, 0, 2.2 * T * T); R = donme(T * 9, i); b = np.linspace(-.7, .7, 5); r = (.16 + .22 * sa(i, 7)) * (1 - .75 * ss(.4, 1, q)); k.serit(c + (np.stack([np.sin(b), np.cos(b) - 1, 0 * b], 1) * r) @ R.T, uc(5, r * .55, .5), ust=R @ V3(0, 0, 1), kal=.25, kontur=.018, bant=(2, 3, 2), alt=(1, 1))
    for i in range(6):
        a = i * GA + 1; d = bir(V3(np.cos(a), -.9 + .7 * sa(i, 8), np.sin(a) * .8 + .1)); g1 = .4 + (.8 + .8 * sa(i, 9)) * o; g0 = g1 - (.7 + .5 * sa(i, 10)) * (1 - .8 * ss(.2, 1, q)); k.serit(d * np.linspace(g0, g1, 5)[:, None], uc(5, (.016 + .05 * sa(i, 11) ** 2) * (1 - .6 * q), .7), ust=np.cross(d, V3(.2, .3, 1)), kal=.4, kontur=.012)


def iz(k, t):
    """yukarı emilmiş toprak dikeni: üç kat burulmuş kesek, önce .09 sn'de fırlar (aşar), sonra oturur; çevresinde İÇE dönük sürüklenme çizgileri"""
    b = 1 - ss(5.4, 6, t); H = (1.35 * ss(0, .06, t) - .42 * ss(.08, .24, t)) * b + .003; n = 7; kat = 5; V = []
    for j in range(kat):
        u = j / (kat - 1); r = (.34 * (1 - u) ** 1.3 + .015) * (.6 + .4 * b) * ss(-.02, .05, t)
        for c in range(n): a = c * TP / n + u * 1.1; e = .75 + .55 * sa(c, 5 + j); V.append([np.cos(a) * r * e + .16 * u * u * H, np.sin(a) * r * e + .28 * u * u * H, H * u ** 1.15])
    V.append([.17 * H, .31 * H, H * 1.10]); V = np.array(V); F = [[j * n + c, j * n + (c + 1) % n, (j + 1) * n + (c + 1) % n] for j in range(kat - 1) for c in range(n)] + [[j * n + c, (j + 1) * n + (c + 1) % n, (j + 1) * n + c] for j in range(kat - 1) for c in range(n)] + [[(kat - 1) * n + c, (kat - 1) * n + (c + 1) % n, kat * n] for c in range(n)]
    F = np.array(F); A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; N = bir(np.cross(B - A, C - A)); q = V[F].reshape(-1, 3); k.ekle(q, np.arange(len(q)).reshape(-1, 3), np.repeat(np.where(N @ bir(V3(-.5, -.6, .5)) > .1, 5, 4), 3), .99, .6); W = V.copy(); ek = V - np.array([.16, .28, 0]) * (V[:, 2:] / H) ** 2 * H; W[:, :2] += bir(ek[:, :2] + 1e-6) * .022 * (.1 + .9 * b); W[-1, 2] += .04 * b; k.ekle(W, F[:, [0, 2, 1]], 0, .99)
    a = np.linspace(0, TP, 17); r = (.50 + .16 * np.array([sa(j % 16, 9) for j in range(17)])) * ss(-.01, .05, t) * (.1 + .9 * b); D = np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a + .013], 1); k._bant(0 * D + [0, 0, .013], D, 4, .99, 1.)
    for i in range(11):                                                                                       # sürüklenme: dışta ince, dikene yaklaştıkça kalınlaşıp kökte birleşir
        c = i * GA + .3; L = (.7 + 1.1 * sa(i, 2)) * ss(-.02, .07, t); u = np.linspace(0, 1, 7); rr = .25 + L * (1 - u); s = c + .22 * np.sin(u * 3 + i) * (1 - u); P = np.stack([np.cos(s) * rr, np.sin(s) * rr], 1); yirtma(k, P, (.02 + .13 * u ** 1.4) * b + .001, 4 if i % 3 else 5, .015 + .0008 * i, i); i % 3 == 0 and yirtma(k, P[2:], (.045 * u[2:]) * b + .001, 0, .026, i + 30, 0.)
    for i in range(9): c = i * GA; rr = .42 + .25 * sa(i, 3); k.tas(V3(np.cos(c) * rr, np.sin(c) * rr, .04 * b), (.05 + .11 * sa(i, 4) ** 2) * ss(-.02, .06, t) * b + .002, i, 1)
    for i in range(24): c = i * GA; rr = .7 + 1.0 * sa(i, 6); d = V3(-np.cos(c), -np.sin(c), 0); e = 1 - .35 * ss(.6, 1.6, t); k.ot(V3(np.cos(c) * rr, np.sin(c) * rr, 0), d * .95 * e + V3(0, 0, .8) * (1 - e) + V3(0, 0, .06), (.24 + .16 * sa(i, 7)) * ss(-.03, .07, t) * b + .002, .04 * (.1 + .9 * b), i=i)
    sacinti(k, t, lambda i: .05 + .02 * sa(i, 1), lambda i: V3(.2 * (sa(i, 2) - .5), .2 * (sa(i, 3) - .5), .25), lambda i: V3(np.cos(i * GA), np.sin(i * GA), 0) * sr(i, 4, .4, 2.4) + V3(0, .8, sr(i, 5, 2.5, 6.5)), 13, boy=(.035, .15), ot=4)


def uret(bpy=None):
    T = Teknik('fuuton_shinkuu'); T.parca('cekim', np.arange(6) / 15, .4, cekim, True); T.parca('cikis', [0, .03, .06, .095, .13], .16, cikis, yirt_bas=.8); T.parca('mermi', np.arange(5) * .04, .20, mermi, True)
    T.parca('carpma', [0, .035, .075, .105, .14, .18, .225, .28, .34, .41, .49], .58, carpma, yirt_bas=.6); T.parca('iz', [0, .03, .06, .10, .14, .19, .25, .32, .40, .5, .62, .76, 1.2, 1.7, 5.5, 5.7, 5.86], 6., iz, yirt_bas=.98); T.bitir(PALET, bpy)


def vurus(i, m=V3(0, .5, 1.3)): h = V3(SAP[i][0], HEDEF - .25, YUK[i]); return h, bir(h - m), np.linalg.norm(h - m) / 45


def olaylar(t, agiz):
    L = [('cekim', t + PRE, agiz(t), (0, 1, .02), .8, dict(omur=PRE))] if t < 0 else []
    for i in range(4):
        u = t - ARA * i
        if u < 0: continue
        m = agiz(ARA * i) + V3(0, .12, 0); h, d, s = vurus(i, m); L.append(('cikis', u, m, d, .6))
        if u < s: L.append(('mermi', u, m + d * (.3 + 45 * u), d, min(.85, .30 + u * 6), dict(don=i * 1.3)))
        L += [('carpma', u - s, h, d, .8, dict(don=i * 1.9)), ('iz', u - s - .04, V3(SAP[i][0] * 2.4, HEDEF + .35 + SAP[i][1] * 1.5, 0), (SAP[i][0], 1, 0), (.8, .65, .9, .7)[i])]
    return L


def kukla(t):
    """dört ayrı sarsılış: her vuruşta kısa geri itiş (4 N gücündeki küçük itme), sonuncuda düşer gibi geriye yatar"""
    y = KUKLA; n = 0; x = 0.; yat = 0.; s = vurus(0)[2]
    for i in range(4):
        T = t - ARA * i - s
        if T > 0: g = 1 - np.exp(-9 * T); y += .42 * g; x += (-1) ** i * .10 * g * np.exp(-2 * T); yat = .30 * np.exp(-7 * T) + .05 * i; n = 1 if T < .22 or i == 3 and T < .5 else 0
    return n, V3(x, y, 0), yat
