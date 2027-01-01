"""Taijutsu çizim yardımcıları (yalnız biçim araçları: renk, ritim, düzen her tekniğin kendi grup betiğinde).
Hepsi katı, opak: kati() yüz yönüne göre 3 keskin ton + koyu kontur kabuğu; ark() öz + bant + kontur kabukları.
Birim metre, ileri +Y, yukarı +Z."""
from kit import *

RS = lambda k: np.random.default_rng(int(k) + 91001)
kare = lambda n, fps=15: (np.arange(n) / fps, n / fps)


def eksen(d):
    d = birim(np.asarray(d, float)); x = birim(np.cross(d, [.31, .17, .93] if abs(d[2]) < .9 else [1., 0, 0])); return d, x, np.cross(d, x)


def diken(a, A, B, en, r, yan=4, ton=(0, 1, 2), kon=.014, kop=.5, egri=0.):
    """A tabanlı, B uçlu sivri katı diken (taban çokgeni + uç). egri: ucu yana büker (pençe / alev dili)"""
    A = np.asarray(A, float); B = np.asarray(B, float); d, x, y = eksen(B - A); g0 = r.uniform(0, 6.28)
    V = [A + (x * math.cos(g0 + 6.283 * k / yan) + y * math.sin(g0 + 6.283 * k / yan)) * en for k in range(yan)]
    if egri: M = (A + B) / 2 + x * egri * np.linalg.norm(B - A) * .5; V += [M + (x * math.cos(g0 + 6.283 * k / yan) + y * math.sin(g0 + 6.283 * k / yan)) * en * .55 for k in range(yan)]; B = B + x * egri * np.linalg.norm(B - A) * .6
    V.append(B); n = len(V) - 1
    if egri: F = [tuple(range(yan))[::-1]] + [(k, (k + 1) % yan, yan + (k + 1) % yan, yan + k) for k in range(yan)] + [(yan + k, yan + (k + 1) % yan, n) for k in range(yan)]
    else: F = [tuple(range(yan))[::-1]] + [(k, (k + 1) % yan, n) for k in range(yan)]
    a.kati(np.array(V), F, kon=kon, tonlar=ton, kop=kop)


def top(a, c, R, r, olc=(1, 1, 1), ton=(0, 1, 2), n=4, m=8, kon=.02, boz=.08, kop=.5):
    """bozulmuş katı küre (çekirdek, toz yumrusu, top beden)"""
    if n == 3: n, m = 5, max(m, 10)   # 3 katlı küre oyunda kutu gibi görünüyordu (toz yumruları): yuvarlak toz
    V = [V3(0, 0, -1)]
    for i in range(1, n): f = np.pi * i / n - np.pi / 2; V += [V3(math.cos(f) * math.cos(g), math.cos(f) * math.sin(g), math.sin(f)) for g in np.linspace(0, 2 * np.pi, m, endpoint=False)]
    V.append(V3(0, 0, 1)); V = np.array(V) * (1 + r.normal(0, boz, (len(V), 1))) * R * np.asarray(olc, float) + np.asarray(c, float)
    F = [(0, 1 + (j + 1) % m, 1 + j) for j in range(m)]
    for i in range(n - 2):
        for j in range(m): q = 1 + i * m; F.append((q + j, q + (j + 1) % m, q + m + (j + 1) % m, q + m + j))
    t = len(V) - 1; q = 1 + (n - 2) * m; F += [(q + j, q + (j + 1) % m, t) for j in range(m)]
    a.kati(V, F, kon=kon, tonlar=ton, kop=kop)


def yildiz(a, c, R, n, r, kal=.10, ic=.25, ton=(0, 1, 2), yassi=None, cek=True, kop=.5):
    """darbe yıldızı: merkezden dışa sivri dikenler (+ çekirdek). yassi = (normal, oran): dikenleri bir düzleme yatırır"""
    c = np.asarray(c, float)
    for k in range(n):
        d = birim(r.normal(0, 1, 3))
        if yassi is not None: m = birim(np.asarray(yassi[0], float)); d = birim(d - m * d.dot(m) * (1 - yassi[1]))
        L = R * r.uniform(.45, 1.) * (1.25 if k % 3 == 0 else 1)
        diken(a, c + d * R * ic * .4, c + d * L, kal * R * r.uniform(.7, 1.2), r, 3, ton, kop=kop)
    if cek: top(a, c, R * ic, r, ton=(ton[0], ton[0], ton[1]), n=3, m=6, kop=kop)


def halka(a, c, nrm, R, en, kal, r, n=20, bosluk=.18, ton=(1, 2, 3), egim=0., kop=.5, dalga=0.):
    """şok halkası: nrm eksenli çember boyunca kırık levhalar (aralarda boşluk). egim: levhaların koni açısı (0 = düz pul, 1 = silindir)"""
    c = np.asarray(c, float); d, x, y = eksen(nrm)
    for k in range(n):
        if r.uniform() < bosluk: continue
        g0 = 6.283 * k / n + r.uniform(-.05, .05); g1 = 6.283 * (k + 1) / n - r.uniform(.02, .12); V = []
        for g in (g0, g1):
            u = x * math.cos(g) + y * math.sin(g); Rr = R * (1 + dalga * math.sin(g * 5 + c.sum()))
            ic = c + u * (Rr - en * (1 - egim)) - d * en * egim * .5; dis = c + u * (Rr) + d * en * egim * .5
            V += [ic - d * kal, dis - d * kal, dis + d * kal, ic + d * kal]
        F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        a.kati(np.array(V), F, kon=min(.02, kal * .9), tonlar=ton, kop=kop)


def cizgi(a, A, B, w, kop=.5, ton=0, bant=1, kat=3, kt=None):
    """hız / darbe çizgisi: iki ucu sivri katı çubuk"""
    A = np.asarray(A, float); B = np.asarray(B, float); a.ark(np.array([A, A + (B - A) * .35, B]), [.004, w, .004], kop, oz=.5, kon=.3, enaz=.008, kat=kat, nab=0, bant=bant, ton=ton, sivri=(1, 1), yan=4, kt=kt)


def yay(a, c, nrm, bas, R, g0, g1, en, kal, r, n=14, ton=(0, 1, 2), kop=.5, uc=.25, kalin_bas=1.):
    """hilal / savuruş yayı: c merkezli, nrm eksenli çember üstünde g0..g1 açıları arası; ortası kalın, uçları sivri"""
    c = np.asarray(c, float); d = birim(np.asarray(nrm, float)); x = birim(np.asarray(bas, float) - d * np.dot(bas, d)); y = np.cross(d, x)
    G = np.linspace(g0, g1, n); V = []; F = []
    for i, g in enumerate(G):
        u = i / (n - 1); w = en * math.sin(math.pi * min(1, (u * (1 - uc) + uc * .5 if kalin_bas else u))) ** .6 + .003; h = kal * (.4 + .6 * math.sin(math.pi * u)); o = x * math.cos(g) + y * math.sin(g)
        V += [c + o * (R - w), c + o * (R + w * .25), c + o * (R - w * .4) + d * h, c + o * (R - w * .4) - d * h]
    V = np.array(V); F6 = [(0, 2, 1, 3)[::-1], (4, 6, 5, 7), (0, 4, 6, 2), (2, 6, 5, 1), (1, 5, 7, 3), (3, 7, 4, 0)]
    for i in range(n - 1): a.kati(V[i * 4:i * 4 + 8], F6, kon=min(.025, kal * .6), tonlar=ton, kop=kop)   # parça parça (kati dışbükey ister)


def kaya(a, p, boy, r, don=0., ton=(1, 2, 3), yas=.6, kop=.5):
    T_, F = tas(r, boy, yas); a.kati(dondur(T_, r.normal(0, 1, 3), don) + np.asarray(p, float), F, kon=.012, tonlar=ton, kop=kop)


def savrul(a, t, c, n, tohum, v=(2., 4.5), yay_=1.6, boy=(.04, .14), yer=0., ton=(1, 2, 3), yon=None):
    """fırlayan taş parçaları: çıkar, döner, düşer, yerde kalır (t saniye)"""
    for k in range(n):
        r = RS(tohum + k); d = V3(r.normal(0, yay_), r.normal(0, yay_), 0)
        if yon is not None: d = d * .5 + np.asarray(yon, float) * r.uniform(.5, 1.5)
        vz = r.uniform(*v); T = 2 * vz / 10.; u = min(t, T); b = boy[0] + (boy[1] - boy[0]) * r.uniform() ** 2
        p = np.asarray(c, float) + V3(r.normal(0, .2), r.normal(0, .2), 0) + d * u + [0, 0, max(0., vz * u - 5. * u * u) + b * .5 + yer]
        kaya(a, p, b, r, u * r.uniform(6, 16), ton)


def catlak(r, R, kol, dal=.35, adim=(.18, .42), kalin=1.):
    """yer çatlağı deseni (T.iz için): merkezden dışa kırık kollar + yan çatallar -> [(yol[n,2], kalınlık[n])]"""
    out = []; a0 = r.uniform(0, 6.28)
    def kola(p, g, L, w, der):
        P = [np.asarray(p, float)]; s = 0.
        while s < L:
            g += r.normal(0, .35); l = r.uniform(*adim) * R / 2; P.append(P[-1] + [math.cos(g) * l, math.sin(g) * l]); s += l
            if der > 0 and r.uniform() < dal: kola(P[-1], g + r.choice([-1, 1]) * r.uniform(.5, 1.1), (L - s) * r.uniform(.3, .7), w * .55, der - 1)
        P = np.array(P); out.append((P, np.linspace(w, w * .15, len(P))))
    for k in range(kol): kola((0, 0), a0 + 6.283 * k / kol + r.uniform(-.3, .3), R * r.uniform(.6, 1.), kalin * r.uniform(.7, 1.2), 2)
    return out


def sarmal(a, A, d, L, R0, R1, tur, kol, faz, w, r, ton=0, kop=.5, kat=3, n=18):
    """d ekseni boyunca A'dan L kadar giden, yarıçapı R0 -> R1 daralan sarmal şeritler (matkap, burgu, girdap)"""
    A = np.asarray(A, float); d, x, y = eksen(d)
    for k in range(kol):
        u = np.linspace(0, 1, n); g = faz + 6.283 * (tur * u + k / kol); Rr = R0 + (R1 - R0) * u
        P = A + np.outer(u * L, d) + np.outer(Rr * np.cos(g), x) + np.outer(Rr * np.sin(g), y)
        a.ark(P, w * (1 - u * .8) * r.uniform(.8, 1.15), kop, oz=.5, kon=.28, enaz=.01, kat=kat, nab=0, ton=ton, sivri=(1, 1), yan=4)


def soluk(a, r=None, m=(0, 0, 0)):
    """sönük kare: göze görünmez tek kırıntı"""
    a.ark(np.array([m, np.asarray(m, float) + [0, .004, 0]]), .001, kat=2, yan=3)


def bant(a, D, I, S, kal, ton=(0, 1, 2), kop=.5, kon=.02):
    """dış kenar D[n,3], iç kenar I[n,3], kalınlık ekseni S[n,3]: parça parça katı şerit (savuruş izi). kal: yarı kalınlık [n]"""
    D = np.asarray(D, float); I = np.asarray(I, float); S = np.asarray(S, float); kal = np.broadcast_to(np.asarray(kal, float), (len(D),))
    F6 = [(0, 2, 1, 3)[::-1], (4, 6, 5, 7), (0, 4, 6, 2), (2, 6, 5, 1), (1, 5, 7, 3), (3, 7, 4, 0)]
    for i in range(len(D) - 1):
        V = []
        for j in (i, i + 1): m = I[j] * .55 + D[j] * .45; V += [I[j], D[j], m + S[j] * kal[j], m - S[j] * kal[j]]
        a.kati(np.array(V), F6, kon=kon, tonlar=ton, kop=kop)


def kubi(a, a0, a1, h0, h1, r, w, u0=0., u1=1., N=18, ton=(0, 1, 2), kal=.06, kop=.5):
    """Kubikiribōchō ağzının izi (eski _cleaver_arc yolu birebir; +Y ileri, +X yan): u0..u1 arası görünür; uçlar sivri"""
    dik = abs(a1 - a0) < .01; D = []; I = []; S = []; K = []
    for u in np.linspace(u0, u1, N):
        if dik: bb = 1.5 + (-.45 - 1.5) * u; rd = V3(0, math.cos(bb), math.sin(bb)); p = V3(0, 0, 1.2) + rd * r * (1 + .08 * u); s = V3(1, 0, 0)
        else: g = a0 + (a1 - a0) * u; rd = V3(-math.sin(g), math.cos(g), 0); p = V3(0, 0, h0 + (h1 - h0) * u) + rd * r; s = V3(0, 0, 1)
        e = math.sin(math.pi * (u - u0) / max(1e-3, u1 - u0)) ** .5 * .9 + .1
        D.append(p); I.append(p - rd * w * e); S.append(s); K.append(kal * e)
    bant(a, D, I, S, K, ton, kop)
