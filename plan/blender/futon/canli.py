"""Canlı şimşek: her karede yeni, düzensiz yol. Kalın gövde -> kıl uç, her ölçekte keskin rastgele kırık, iç içe çatal. Kapalı çerçeve / nesne yok."""
from kit import *


def kir(A, B, r, n=5, k=.20, enk=.03):
    """A -> B hep ileri giden kırık yol: sapma orta nokta kaydırmayla her ölçekte, aralıklar düzensiz; kendi üstüne kıvrılmaz.
    enk: en kısa parça (gövde kalınlığının katı: kalın gövde boğum boğum olmasın)"""
    A = np.asarray(A, float); B = np.asarray(B, float); L = np.linalg.norm(B - A)
    if L < 1e-3: return np.array([A, B + [0, 0, .002]])
    d = (B - A) / L; x = birim(np.cross(d, [.31, .87, .23])); y = np.cross(d, x); U = [0., 1.]; O = [np.zeros(2), np.zeros(2)]
    for it in range(n):
        U2 = [U[0]]; O2 = [O[0]]
        for i in range(len(U) - 1):
            l = U[i + 1] - U[i]
            if l * L > enk * 1.6 and not (it > 1 and r.uniform() < .18):
                t = r.uniform(.25, .75); g = r.uniform(0, 6.283); q = l * L * k * min(1.9, .45 + abs(r.normal(0, .75))); U2.append(U[i] + l * t); O2.append(O[i] + (O[i + 1] - O[i]) * t + np.array([math.cos(g), math.sin(g)]) * q)
            U2.append(U[i + 1]); O2.append(O[i + 1])
        U, O = U2, O2
    O = np.array(O); return A + np.outer(U, d) * L + np.outer(O[:, 0], x) + np.outer(O[:, 1], y)


def simsek(a, A, B, w, r, n=5, k=.20, dal=.30, der=2, bagli=False, kop=None, tb=None, **o):
    """w: dipteki yarı kalınlık. bagli: iki ucu da tutunmuş ark (uçta incelmez). dal: kırık başına çatal olasılığı"""
    P = kir(A, B, r, n, k, max(.03, w * 1.0)); m = len(P); P[:, 2] = P[:, 2] if tb is None else np.maximum(P[:, 2], tb + w * .5); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = u[-1]; u = u / L
    W = w * ((.75 + .25 * np.cos(6.28 * u)) if bagli else ((1 - u) ** .85 * .96 + .04)) * r.uniform(.62, 1.22, m) * np.minimum(1, .28 + u * 9 if not bagli else 1); W = np.maximum(W, .0035); kop = r.uniform(.05, .95) if kop is None else kop
    a.ark(P, W, kop=kop, kat=4 if w > .055 else 3, sivri=(0, 1), yan=4 if w > .03 else 3, nab=0, enaz=.007 if w < .03 else .012, kt=2 if w <= .02 else None, **o)
    if der <= 0: return P
    for i in range(1, m - 1):
        if r.uniform() > dal: continue
        d = birim(P[i + 1] - P[i - 1]); v = r.normal(0, 1, 3); v = birim(v - d * v.dot(d)); l = L * (1.05 - u[i]) * min(.75, r.exponential(.22) + .07)
        if l < .06: continue
        simsek(a, P[i], P[i] + birim(d + v * r.uniform(.30, .95)) * l, max(.005, W[i] * r.uniform(.35, .7)), r, max(2, n - 1 - (l < .3)), k * 1.1, dal * .75, der - 1, False, kop * .8, tb, **o)
    return P


def govde(a, A, B, w, r, k=.15, dal=.26, **o):
    """ana çakma: aynı iki uç arasında birbirine dolanan üç düzensiz kol (biri baskın); silueti dişli, iğ gibi şişmez. Baskın kolun yolu döner"""
    A = np.asarray(A, float); B = np.asarray(B, float); G = simsek(a, A, B, w * .72, r, 6, k, dal, 2, **o)
    for q in (.46, .30): j = int(len(G) * r.uniform(.55, .95)); simsek(a, A + r.normal(0, w * .25, 3), G[min(j, len(G) - 1)] + r.normal(0, w * .5, 3), w * q, r, 6, k * 1.35, dal * .6, 1, **o)
    return G


def delen(a, L, w, r, cik, n, yz, son=.5):
    """delip geçen tek gövde (+Y): yumruktan L'ye kesintisiz, sık ve küçük kırıklı, kalın; çatallar yalnız y > cik (bedenden çıktıktan) sonra. son: çatal kalınlık payı"""
    Y = [-.05]
    while Y[-1] < L: Y.append(Y[-1] + r.uniform(.12, .46))
    Y[-1] = L
    if L - Y[-2] < .22: Y.pop(-2)      # uçta kanca olmasın
    Y = np.array(Y); m = len(Y); yon = np.where(np.arange(m) % 2, 1, -1); kay = np.where(Y > cik, .085, .034)
    P = np.c_[yon * r.uniform(.3, 1., m) * kay, Y, r.normal(0, 1, m) * kay * .8]; P[:, 0] += .10 * np.maximum(0, Y - cik); P[0] = [0, -.05, 0]; P[-1] = P[-2] * [1, 0, 1] * .6 + [0, L, 0]
    prof = np.interp(Y, [-.05, .12, .35, cik + .2, cik + (L - cik) * .5, L], [.35, .7, 1., .95, .5, .03]); a.ark(P, np.maximum(w * prof * r.uniform(.86, 1.14, m), .004), kop=.95, kat=4, sivri=(0, 1), yan=4, nab=0, enaz=.012)
    aday = [j for j in range(m) if Y[j] > cik and Y[j] < L * .82]
    for k in range(n):
        if not aday: break
        p = P[aday[k % len(aday)]]; s = 1 if k % 2 else -1; g = s * r.uniform(.35, .95); l = (L - p[1]) * r.uniform(.55, .95); B = p + V3(math.sin(g) * l, math.cos(g) * l, 0); B[2] = yz if k % 3 != 1 else r.uniform(.1, .8)
        simsek(a, p, B, w * son * r.uniform(.55, 1.05), r, 5, .17, .16, 1, tb=yz)
    return P


def parcala(a, r, dl, i, kopya=9, sira=None, guc=1., ucan=True, dag=(0, 0)):
    """toprağın çatallı yarılması: yanık dalların iki yanında kalkan kırık levhalar (iç kenar yukarı). i: 0..4 kare; 4 = kalan hâli"""
    yar = [.35, .7, 1., 1., 1.][i]; kab = [1.5, 1.45, 1.2, 1.05, 1.][i]; mx = max(np.linalg.norm(q - np.asarray(dag), axis=1).max() for q, *_ in dl); r = RS_(77)
    for q, w, *_ in dl:
        if len(q) < 3: continue
        for j in range(len(q) - 1):
            for s_ in (1, -1):
                u = r.uniform(size=9)
                m = (q[j] + q[j + 1]) / 2; e = q[j + 1] - q[j]; L = np.linalg.norm(e); kal = float(w[j]); f = np.linalg.norm(m - np.asarray(dag)) / mx
                if kal < .30 or u[0] > .02 + .46 * kal or f > yar: continue
                t = e / L; n = np.array([-t[1], t[0]]) * s_; ic = .03 + .09 * kal; de = (.10 + .26 * u[1]) * (.45 + .75 * kal) * guc; h = (.025 + .11 * u[2] ** 2 * kal + .03 * u[3]) * guc * kab; x0 = -L * (.45 + .25 * u[4]); x1 = L * (.45 + .25 * u[5]); P = lambda x, y, z: V3(*(m + t * x + n * (ic + y)), z)
                a.kati(np.array([P(x0, 0, -.02), P(x1, 0, -.02), P(x0 * .5, .02, h), P(x1 * .75, .05, h * (.12 + .45 * u[6])), P((u[7] - .5) * L, de, -.01), P(x1 * .9, de * .6, -.01), P(x0 * .9, de * .7, -.01)]), [(0, 1, 3, 2), (2, 3, 5), (2, 5, 4), (2, 4, 6), (0, 2, 6), (1, 5, 3), (0, 6, 4, 5, 1)], kon=.012, tonlar=(0, 1, 2), esik=(.55, .15), kop=.5)
RS_ = lambda k: np.random.default_rng(k)


def moloz(a, t, dl, n, tohum, v=1., yer=0., don=0.):
    """yarıktan fırlayan toprak parçaları: çıkar, döner, düşer, yerde kalır"""
    for k in range(n):
        r = RS_(tohum + k); q = dl[int(r.integers(len(dl)))][0]; p = V3(*q[int(r.integers(len(q)))], yer); d = V3(r.normal(0, 1.7), r.normal(0, 1.7), 0); vz = r.uniform(2.2, 4.9) * v; T = vz / 10.; u = min(t, T); T_, F = tas(r, (.035 + .12 * r.uniform() ** 2.2)); a.kati(dondur(T_, r.normal(0, 1, 3), u * r.uniform(6, 16)) + p + d * u + [0, 0, vz * u - 10. * u * u + .02], F, kon=.011, tonlar=(0, 1, 2), kop=.5)


def beden_r(z): return .15 if z < .75 else .235 if z < 1.42 else .13


def surun(a, r, w=.018, n=9, **o):
    """gövde üstünde kısa bir an sürünen akım: yüzeye yapışık, düzensiz"""
    g = r.uniform(0, 6.28); z = r.uniform(.10, 1.2); P = []
    yo = r.choice([-1, 1])
    for j in range(n):
        q = beden_r(z) + r.uniform(.0, .07); P.append([math.cos(g) * q, math.sin(g) * q, z]); g += yo * r.uniform(-.15, .75); z = float(np.clip(z + r.normal(0, .13), .03, 1.32))
    P = np.array(P); W = w * np.linspace(1, .15, n) * r.uniform(.6, 1.3, n); a.ark(P, W, kop=r.uniform(.1, .9), kat=3, sivri=(0, 1), yan=3, nab=0, enaz=.006, **o)
    for _ in range(2):
        i = r.integers(1, n - 1); d = birim(P[i] * [1, 1, 0] + r.normal(0, .12, 3)); simsek(a, P[i], P[i] + d * r.uniform(.08, .30), w * .5, r, 3, .25, .2, 1, **o)


def yerde(a, r, dl, w=.016, olc=1., **o):
    """yanık dallardan birinin üstünde kısa bir parça boyunca atlayan kıvılcım (yer = o deseni gerçekten izler)"""
    dl = [d for d in dl if len(d[0]) > 3]; q = np.asarray(dl[int(r.integers(len(dl)))][0], float); m = len(q)
    i = int(r.integers(0, m - 2)); j = min(m, i + int(r.integers(3, 6))); P = np.c_[q[i:j] * olc, np.full(j - i, .02)]; P = np.vstack([kir(P[x], P[x + 1], r, 1, .3)[:-1] for x in range(len(P) - 1)] + [P[-1:]]); P[1:-1, 2] += np.abs(r.normal(0, .09, len(P) - 2)); a.ark(P, w * r.uniform(.5, 1.3, len(P)), kop=r.uniform(.1, .9), kat=3, sivri=(1, 1), yan=3, nab=0, enaz=.006, **o)


def soluk(a, r, m=(0, 0, 0)):
    """sönük kare: çizilecek hiçbir şey kalmasın diye göze görünmez tek kırıntı"""
    a.ark(np.array([m, np.asarray(m, float) + [0, .004, 0]]), .001, kat=2, yan=3)
