"""Konoha 2 bina tarifleri: B[ad](yikik) -> tek nesne. Ozgun tasarim; sehrin havasi (silindir kuleler, cati su depolari, kirmizi sac sacak, disaridan boru)."""
from kit import *
B = {}


def bina(ad, H, R, m, yon=None, t=1):
    def d(fn):
        def k(yikik=False, tohum=0, uzak=False):
            g = Ag(t * 13 + tohum, yikik, yon if tohum == 0 or yon is None else yon + 2.1, H, R, m, uzak); fn(g); moloz(g); return bitir(g, ad + ('_yikik' if yikik else '') + ('_%d' % tohum if tohum else ''))
        B[ad] = k; return k
    return d


def kaide(g, P, c=GRI, b=.35):
    duvar(g, otele(P, .12), -.6, b, kat_renk(c, .8), m=BETON, alt=.9, ust=1); doseme(g, otele(P, .12), b, c)


def koni(g, r, z, yuk, c, yb, gen=1., n=20, x=0.):   # kavisli konik sac cati
    f = lambda q: daire(q, n, x=x, yb=yb); sacak(g, f(r * .5), z + yuk * .42, c, r * .5 + gen, yuk * .42 + .4, ic=0); sacak(g, f(.12), z + yuk, c, r * .5 - .07, yuk * .58 - .04, ic=0)
    if g.kal(x, yb, z + yuk):
        g.boru([(x, yb, z + yuk - .2), (x, yb, z + yuk + .9)], .16, kat_renk(c, .8), 8, BOYA, PARCA, .03)


def balkon(g, x, y, z, w, d=1.25):   # on yuze (−Y) bakan balkon
    if not g.kal(x, y, z + .6):
        return
    g.kutu((x, y - d / 2, z), (w, d, .16), BETON, GRI); g.kutu((x, y - d + .05, z + 1.0), (w, .08, .08), PARCA, AHSK, AHSAP)
    for s in (-1, 1):
        g.kutu((x + s * (w / 2 - .05), y - d / 2, z + 1.0), (.08, d, .08), PARCA, AHSK, AHSAP)
    n = max(3, int(w / .32))
    for i in range(n + 1):
        g.kutu((x - w / 2 + .05 + (w - .1) * i / n, y - d + .05, z + .54), (.05, .05, .92), PARCA, AHSK, AHSAP)
    if g.r.random() < .6 and not g.uzak:
        import esya as e
        e.saksi(g, x + w * .3, y - d + .35, z + .08, .15, .22, h('#b5653f'), g.r.randrange(3)); e.kumas(g, x - w * .4, x, y - d - .02, z + 1.04, .7, g.r.choice((h('#5d86a8'), h('#e9e4d6'), h('#b8503c'))))


def kat(g, P, z, b, c, pen=(), bant=True):
    duvar(g, P, z, z + b, c, pen)
    if bant:
        Q = otele(P, .08); duvar(g, Q, z + b - .14, z + b + .08, kat_renk(c, .82), m=BETON, t=.1, alt=1, ust=1)
        if not g.yikik:
            doseme(g, Q, z + b + .08, CATIZ)
    if g.yikik:
        doseme(g, otele(P, -.2), z + b)


def girisli(P, pen, en=1.1, bosluk=2.):   # yuvarlak binada on kapi: cevre sonu / basi = on yuz
    L = uzunluk(P)[-1]; n = len(P); u = L * (n - .5) / n
    return [(u, .35, en, 2.2, 'kapi')] + [p for p in pen if min(abs(p[0] - u), L - abs(p[0] - u)) > bosluk]


@bina('kule_kahve', 19, 4.4, (0, 4.2), yon=-2.2, t=3)
def _(g):
    P = daire(4.2, 20); kaide(g, P); z = .35
    for k in range(5):
        pen = cerceve(P, 7, .95, 1.25, z + 1.15); kat(g, P, z, 3.3, KAHVE, girisli(P, pen) if k == 0 else pen, bant=k in (1, 3)); z += 3.3
    sacak(g, P, z + .1, CATIK, 1.15, .55); korkuluk(g, daire(4.05, 20, yb=4.2), z, KAHVE, .5); doseme(g, P, z + .05, CATIZ); tank(g, 0, 4.2, z + .05, 2.45, 4.9, GRI, 22)
    if g.kal(-3.6, 1.6, 12):
        g.kutu((-3.4, 1.9, 10.6), (2.2, 2.4, 4.6), SIVA, kat_renk(KAHVE, .92)); g.kutu((-3.4, .66, 11.2), (.9, .06, 1.2), PARCA, (1, 1, 1), CAM); g.kutu((-3.5, 1.7, 13.0), (2.9, 3.1, .14), CATI, CATIK)
    for a, z0, z1 in ((.35, .4, 15.5), (.62, 6, 16.2)):
        yuruyen_boru(g, 4.2 * math.sin(a), 4.2 - 4.2 * math.cos(a), z0, z1, .2, BORU, (math.sin(a), -math.cos(a)))
    g.boru([(4.45 * math.sin(a), 4.2 - 4.45 * math.cos(a), 14.2) for a in [.35 + i * .16 for i in range(8)]], .2, BORU, 8)


@bina('kule_gri', 15.5, 4.9, (0, 4.6), t=4)
def _(g):
    P = daire(4.6, 18); kaide(g, P); z = .35
    for k in range(4):
        pen = cerceve(P, 9, 1.05, 1.3, z + 1.0, 'panjur' if k == 2 else 'cam'); kat(g, P, z, 3.1, KREM if k % 2 else KIR, girisli(P, pen) if k == 0 else pen); z += 3.1
    sacak(g, P, z + .1, CATIB, 1.1, .45); korkuluk(g, daire(4.45, 18, yb=4.6), z, KIR, .55); doseme(g, P, z + .05, CATIZ); catiesya(g, daire(3.4, 8, 1.2), z + .05, 4)
    for a in (.5, -.7):
        yuruyen_boru(g, 4.6 * math.sin(a), 4.6 - 4.6 * math.cos(a), .4, z - .4, .15, BORU, (math.sin(a), -math.cos(a)))


@bina('yuvarlak_kat', 12.5, 6.2, (0, 5.6), t=5)
def _(g):
    z = .35; P = daire(5.6, 20); kaide(g, P)
    for k, (r, b, c, ic, ce) in enumerate(((5.6, 3.4, KIR, 4.9, CATIK), (4.9, 3.1, KREM, 4.1, CATIT), (4.1, 2.9, KIR, 4.1, CATIK))):
        Q = daire(r, 20, yb=5.6); pen = cerceve(Q, (10, 9, 8)[k], 1.2, 1.3, z + 1.05); duvar(g, Q, z, z + b + (.2 if k == 2 else 0), c, girisli(Q, pen, 1.3, 2.2) if k == 0 else pen); z += b
        sacak(g, daire(ic, 20, yb=5.6), z + .35, ce, r - ic + 1.05, .75, ic=.1)
        if g.yikik:
            doseme(g, daire(r - .2, 20, yb=5.6), z)
    koni(g, 4.1, z + .3, 2.4, CATIK, 5.6)
    tabela(g, 0, -.95, 3.0, 2.4, .6, h('#e6dcc4'), 1); fener(g, -1.1, -.6, 2.35); fener(g, 1.1, -.6, 2.35)


@bina('kure_depo', 11, 6.4, (0, 5.2), yon=-.6, t=6)
def _(g):
    P = dik(10.5, 10.4); kaide(g, P); z = .35
    for k in range(3):
        pen = cerceve(P, (3, 3, 3, 2), 1.5, 1.25, z + 1.1, 'panjur' if k == 1 else 'cam')
        if k == 0:
            pen = [p for p in pen if not 4 < p[0] < 6.5] + [(5.25, .35, 1.3, 2.3, 'kapi')]
        kat(g, P, z, 3.2, KIR2 if k == 1 else BOZ, pen); z += 3.2
    sacak(g, P, z + .15, CATIT, .8, .4); korkuluk(g, P, z, BOZ, .6); doseme(g, P, z + .05, CATIZ); r = 3.6; zz = z + 1.7 + r
    for q in range(6):
        a = q * 1.047 + .3; x, y = math.cos(a), math.sin(a); g.boru([(2.9 * x, 5.2 + 2.9 * y, z), (2.3 * x, 5.2 + 2.3 * y, zz - r * .72)], .24, BORUK, 8)
    if g.kal(0, 5.2, z + .5):
        g.boru([(2.6 * math.cos(i * .449), 5.2 + 2.6 * math.sin(i * .449), z + .9) for i in range(15)], .2, BORUK, 8)
    kure(g, 0, 5.2, zz, r)
    for x in (-2.4, -1.2, 3.2):
        e = z - 2.2 if x < 0 else 1.2
        g.boru([(x * .7, 2.6, z + 1.6), (x, .7, z + 1.45), (x, -.8, z + 1.2), (x, -1.15, z + .5), (x, -1.15, e)], .27, BORUK, 10); g.boru([(x, -1.15, e), (x, -1.15, e - .9)], .31, KREM, 10)


@bina('sutunlu', 10.8, 7, (0, 5.6), yon=.5, t=7)
def _(g):
    P = yuvdik(12, 11.2, 1.6); kaide(g, P); z = .35; I = otele(P, -1.1); Lp = uzunluk(P); c = V((0, 5.6))
    pen = cerceve(I, 9, 1.9, 1.6, z + 1.0); duvar(g, I, z, z + 3.4, KIR2, [(p[0], .35, 1.3, 2.25, 'kapi') if i == 1 else p for i, p in enumerate(pen)]); sacak(g, P, z + 3.65, CATIK, .9, .5, ic=.1); z += 3.4; doseme(g, P, z); tavan = lambda y: g.yikik or g.duz([(p[0], p[1], y) for p in P], SIVA, kat_renk(KIR, .8), (0, 0, -1)); tavan(z - .02)      # balkon altı + üst balkonun tavanı: yoktu, sütunların arasından gök görünüyordu
    duvar(g, P, z, z + 1.0, KIR, alt=.95); duvar(g, I, z, z + 3.5, KIR2, cerceve(I, 9, 2.1, 1.7, z + 1.25)); n = 12
    for i in range(n):
        u = Lp[-1] * (i + .5) / n; j = max(a for a in range(len(P)) if Lp[a] <= u); q = V(P[j]).lerp(V(P[(j + 1) % len(P)]), (u - Lp[j]) / (Lp[j + 1] - Lp[j])); q = q + (c - q).normalized() * .55
        for a, b in ((.35, z), (z + .6, z + 3.5)):
            g.boru([(q.x, q.y, a + (b - a) * e / 4) for e in range(5)], .5, KIR, 12, DUZ, SIVA)
    z += 3.5; tavan(z - .02); duvar(g, P, z, z + 1.4, KIR, alt=1); sacak(g, otele(P, -.35), z + 2.0, CATIK, 1.3, 1.7, ic=.1); doseme(g, otele(P, -.3), z + 1.95, CATIZ); catiesya(g, dik(9, 8, 1.6), z + 1.95, 3); tabela(g, 0, -.95, 3.45, 3, .75, h('#e6dcc4'), 0)


def blok(ad, w, d, k, renk, cati, t, dukkan=False, etek=True, yon=None):
    @bina(ad, .35 + k * 3.1 + .8, max(w, d) * .62, (0, d / 2), yon, t)
    def _(g):
        P = dik(w, d); kaide(g, P); z = .35; n = max(2, round(w / 2.9)); m = max(1, round(d / 3.4))
        for i in range(k):
            pen = cerceve(P, (n, m, n, m), 1.25, 1.3, z + 1.0, 'panjur' if (i + t) % 3 == 2 else 'cam')
            if i == 0:
                pen = [p for p in pen if p[0] > w + .1] + [(w * (.22 if dukkan else .5), .35, 1.1, 2.2, 'kapi')]
                pen += [(w * .64, .35, w * .5, 2.35, 'dukkan')] if dukkan else [(w * .2, 1.35, 1.3, 1.3, 'cam'), (w * .8, 1.35, 1.3, 1.3, 'cam')]
            kat(g, P, z, 3.1, renk[i % len(renk)], pen)
            if i == 0 and etek:
                sacak(g, P, z + 3.35, cati, 1.1, .5)
            z += 3.1
        sacak(g, P, z + .2, cati, .95, .5); korkuluk(g, P, z + .05, renk[0], .65); doseme(g, P, z + .1, CATIZ); catiesya(g, P, z + .1, 3 if w > 8 else 2)
        if t == 7:
            tank(g, w * .18, d * .6, z + .1, min(w, d) * .2, 2.4, GRI, 16)
        yuruyen_boru(g, w / 2 - .5, 0, .4, z - .3, .12); yuruyen_boru(g, -w / 2, d * .7, .4, z - .3, .14, BORUK if t % 3 == 0 else BORU, (-1, 0))
        for i in range(1, k):
            if g.kal(-w * .15, 0, i * 3.1 + 1):
                g.kutu((-w * .15, -.35, .35 + i * 3.1 + .55), (.95, .55, .65), PARCA, h('#d2d3cc'), IZGARA)
        if dukkan:
            tabela(g, w * .14, -.1, 4.3, 3.4, .85, h('#ead9b0'), t % 4); tabela(g, -w / 2 + .45, -.2, 5.2, .55, 2.0, h('#d8664f'), t % 4)
            for i in range(2):
                fener(g, -w * .08 + i * w * .45, -.8, 2.55, .22)


blok('blok_a', 9, 8, 3, (KIR, KREM), CATIK, 7); blok('blok_b', 11, 9, 4, (KREM, KIR2), CATIT, 8); blok('blok_c', 8, 9, 2, (BOZ, KIR), CATIB, 9, True)
blok('blok_d', 10, 8.5, 3, (KIR2,), CATIK, 11, True); blok('blok_e', 7, 7.5, 4, (KIR, BOZ), CATIT, 12, False, False)


def kirma(g, w, d, z, yuk, c, gen=.9, ox=0., oy=0.):   # dort egimli sac cati
    O = dik(w + 2 * gen, d + 2 * gen, -gen); s = min(w, d) / 2 + gen; u = w >= d; zz = z - .35; al = V((0, 0, .12)); Q = [V((*p, zz)) for p in O]; yb = d / 2
    A = [V((-w / 2 - gen + s, yb, z + yuk)), V((w / 2 + gen - s, yb, z + yuk))] if u else [V((0, s - gen, z + yuk)), V((0, d + gen - s, z + yuk))]
    oo = V((ox, oy, 0)); Q = [q + oo for q in Q]; A = [a + oo for a in A]
    yz = [(0, 1, 1, 0), (1, 2, 1, 1), (2, 3, 0, 1), (3, 0, 0, 0)] if u else [(0, 1, 0, 0), (1, 2, 1, 0), (2, 3, 1, 1), (3, 0, 0, 1)]; k = 8 if g.yikik else 3
    for i0, i1, i2, i3 in yz:
        a, b, cc, d_ = Q[i0], Q[i1], A[i2], A[i3]; e = (b - a).normalized(); no = (b - a).cross(d_ - a); no = no if no.z > 0 else -no; n1 = max(2, round((b - a).length / (.9 if g.yikik else 2.5))); f = lambda p, q: a.lerp(b, p).lerp(d_.lerp(cc, p), q)
        for i in range(n1):
            for j in range(k):
                R = [f(i / n1, j / k), f((i + 1) / n1, j / k), f((i + 1) / n1, (j + 1) / k), f(i / n1, (j + 1) / k)]; m = (R[0] + R[1] + R[2] + R[3]) / 4
                if not g.kal(*m) or (g.yikik and g.r.random() < .07):
                    continue
                q = g.is_(*m); g.yuz(R, CATI, [((p - a).dot(e) / 4 + g.ou, (p - a - (p - a).dot(e) * e).length / 4) for p in R], [kat_renk(c, q * (1.05 - .22 * (p.z - zz) / yuk)) for p in R], no)
                g.yuz([p - al for p in R], PARCA, g.at(AHSAP), kat_renk(AHSK, .6), -no)
                if j == 0:
                    g.yuz([R[0] - al, R[1] - al, R[1], R[0]], PARCA, g.at(BOYA, 0, 0, 1, .2), kat_renk(c, .7), V((no.x, no.y, 0)))
    for a, b in [(Q[0], A[0]), (Q[1], A[1] if u else A[0]), (Q[2], A[1]), (Q[3], A[0] if u else A[1]), (A[0], A[1])]:
        if (b - a).length > .1:
            g.boru([a.lerp(b, i / 6) + V((0, 0, .06)) for i in range(7)], .13, kat_renk(c, .8), 6, BOYA)


KO_, TEL_ = h('#3a3c42'), h('#7c8286')


def tel_cit(g, P, z, ara=.32):   # cati korkulugu: dikme, iki ray, capraz tel orgu (iki yuzlu ince serit); uzak modelde yalniz raylar
    for i in range(len(P)):
        a, b = V((*P[i], z)), V((*P[(i + 1) % len(P)], z)); L = (b - a).length
        if L < .05: continue
        d = (b - a) / L; nn = V((-d.y, d.x, 0)); R = Matrix((d, nn, V((0, 0, 1)))).transposed(); U = V((0, 0, 1)); k = max(1, round(L / 1.7))
        for j in range(k):
            s0, s1 = L * j / k, L * (j + 1) / k; o = a + d * (s0 + s1) / 2
            if not g.kal(o.x, o.y, z + .4): continue
            for zz, q in ((.95, .06), (.08, .045)): g.kutu(o + U * zz, (s1 - s0, q, q), PARCA, KO_, METAL, R)
            if g.uzak: continue
            g.kutu(a + d * s0 + U * .5, (.06, .06, 1.03), PARCA, KO_, METAL, R); H = .83; t = s0 - H; w = .013; uv = g.at(METAL, .3, .3, .7, .7)
            while t < s1:
                for yon in (0, 1):
                    u0, u1 = max(s0 - t, 0.), min(H, s1 - t)
                    if u1 - u0 > .04:
                        f = lambda u: a + d * (t + u) + U * (.1 + (u if yon == 0 else H - u)); p, q = f(u0), f(u1); c = (q - p).normalized().cross(nn) * w
                        for y in (-1, 1): g.yuz([p - c, q - c, q + c, p + c], PARCA, uv, TEL_, nn * y)
                t += ara


def teras_cati(g, P, z, renk, cati, tur='tel', depo=1, kapi=True, etek=True):
    """DUZ, YURUNUR CATI (2026-12-23, hedef refs/sokak/konoha_sokak.png; sivri cati yalniz onemli binada): kiremit sacak + alcak duvar + tel korkuluk + su deposu + cati kapisi"""
    xs, ys = [p[0] for p in P], [p[1] for p in P]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); w, d = x1 - x0, y1 - y0
    if etek: sacak(g, P, z + .2, cati, .9, .48)
    korkuluk(g, P, z + .05, renk, .22 if tur == 'tel' else .6); doseme(g, P, z + .1, CATIZ)
    if tur == 'tel': tel_cit(g, otele(P, -.11), z + .36)
    dolu = []
    if kapi and w > 4.5 and d > 4.5:
        x, y = x1 - 1.6, y1 - 1.7; dolu.append((x, y))
        if g.kal(x, y, z + 1.2): g.kutu((x, y, z + 1.2), (1.7, 1.8, 2.2), SIVA, renk); g.kutu((x, y - .1, z + 2.36), (2.05, 2.3, .13), BETON, GRI); g.kutu((x, y - .93, z + 1.08), (.95, .07, 1.95), PARCA, AHSK, AHSAP); g.kutu((x, y - .97, z + 1.05), (.8, .06, 1.8), PARCA, KAHVE, AHSAP)
    for i in range(depo):
        r = min(1.25, min(w, d) * .17) * (1 - .3 * i); x, y = (x0 + .5 + r + i * (r * 2 + 1.1), y1 - .6 - r - .2 * i) if len(P) < 9 else ((x0 + x1) / 2 - w * .16, (y0 + y1) / 2 + d * .2); tank(g, x, y, z + .1, r, r * 1.7, GRI, 16, .35)
    if g.kal(x0 + 1., y0 + 1.2, z + .5): g.boru([(x0 + 1., y0 + 1.2, z), (x0 + 1., y0 + 1.2, z + 1.05), (x0 + 1.3, y0 + 1.2, z + 1.18)], .12, BORU, 8)
    if w > 6 and g.kal(x1 - 2.2, y0 + 1., z + .5): g.kutu((x1 - 2.2, y0 + .95, z + .5), (1., .5, .75), PARCA, h('#d2d3cc'), IZGARA)


def ev(ad, w, d, k, renk, cati, t, dukkan=False):
    @bina(ad, .35 + k * 3 + 1.6, max(w, d) * .62, (0, d / 2), None, t)
    def _(g):
        P = dik(w, d); kaide(g, P); z = .35; n = 2 if w < 8 else 3
        for i in range(k):
            pen = cerceve(P, (n, 2, n, 2), 1.35, 1.25, z + 1.0, 'panjur' if (i + t) % 2 else 'cam')
            if i == 0:
                pen = [p for p in pen if p[0] > w + .1] + [(w * .25, .35, 1.1, 2.2, 'kapi'), (w * .66, .35, w * .46, 2.35, 'dukkan') if dukkan else (w * .66, 1.35, 1.8, 1.3, 'cam')]
            kat(g, P, z, 3., renk[i % len(renk)], pen, bant=i < k - 1)
            if i == 0 and k > 1:
                sacak(g, P, z + 3.25, cati, 1.0, .5)
            z += 3.
        teras_cati(g, P, z, renk[-1], cati, 'duvar' if t == 16 else 'tel', 2 if t == 16 else 1); yuruyen_boru(g, w / 2 - .3, 0, .4, z - .5, .1)
        if dukkan:
            tabela(g, w * .12, -.1, 4.15, 2.9, .72, h('#ead9b0'), 2); fener(g, w * .4, -.7, 2.5, .22)


ev('ev_a', 8.5, 7, 2, (KREM, KIR), CATIK, 14); ev('ev_b', 7, 7.5, 2, (KIR,), CATIT, 15, True); ev('ev_c', 9.5, 7.5, 1, (KIR2,), CATIB, 16)


# ---------------------------------------------------------------- 2. tur: cesitler (2026-12-19)
MAVI, ARDUVAZ = h('#6288a0'), h('#68798a')


@bina('koni_ev', 10.5, 5, (0, 4.4), None, 17)
def _(g):
    P = daire(4.4, 20); kaide(g, P); z = .35
    for k in range(2):
        pen = cerceve(P, 8, 1.15, 1.3, z + 1.05, 'panjur' if k else 'cam'); kat(g, P, z, 3.2, (KREM, KIR)[k], girisli(P, pen, 1.2, 2.) if k == 0 else pen, bant=k == 0); z += 3.2
        if k == 0:
            sacak(g, P, z + .15, ARDUVAZ, 1., .5)
    teras_cati(g, P, z, KIR, ARDUVAZ, 'tel', 1, False); fener(g, 1.2, -.5, 2.5)


@bina('kose', 11, 6.4, (0, 5), None, 18)
def _(g):
    P = yuvdik(10, 10, 3.2, n=6); kaide(g, P); z = .35; L = uzunluk(P)[-1]
    for k in range(3):
        I = otele(P, -.0 if k else -.9); n = 11
        if k == 0:
            pen = [(u, zz, w, b, 'dukkan' if i % 3 else 'kapi') if i % 3 else (u, .35, 1.1, 2.2, 'kapi') if i == 0 else (u, zz, w, b, t) for i, (u, zz, w, b, t) in enumerate([(uzunluk(I)[-1] * (i + .5) / 9, .35, 1.9, 2.3, 'cam') for i in range(9)])]
            pen = [(u, zz if t != 'cam' else 1.35, w if t != 'cam' else 1.3, b if t != 'cam' else 1.3, t) for u, zz, w, b, t in pen]; duvar(g, I, z, z + 3.2, KIR2, pen); z += 3.2; doseme(g, P, z - .02 if g.yikik else z + .05); g.yikik or g.duz([(p[0], p[1], z + .02) for p in otele(P, .02)], SIVA, kat_renk(KIR, .8), (0, 0, -1)); sacak(g, P, z + .3, CATIK, .9, .5)      # ust katin alt yuzu (tavan): yoktu, zemin katla ust kat arasindan gok gorunuyordu
            for i in range(10):
                u = L * (i + .5) / 10; Lp = uzunluk(P); j = max(a for a in range(len(P)) if Lp[a] <= u); q = V(P[j]).lerp(V(P[(j + 1) % len(P)]), (u - Lp[j]) / max(1e-6, Lp[j + 1] - Lp[j])); q = q + (V((0, 5)) - q).normalized() * .3; g.boru([(q.x, q.y, .3), (q.x, q.y, 1.8), (q.x, q.y, z)], .16, AHSK, 8, AHSAP)
        else:
            kat(g, P, z, 3.1, KREM, cerceve(P, n, 1.3, 1.4, z + 1., 'panjur' if k == 2 else 'cam')); z += 3.1
    sacak(g, P, z + .15, CATIK, .8, .4); korkuluk(g, P, z + .05, KREM, .6); doseme(g, P, z + .1, CATIZ); catiesya(g, dik(7, 7, 1.5), z + .1, 4); tabela(g, 0, -.95, 3.9, 3.2, .8, h('#ead9b0'), 1)


@bina('kademeli', 12.5, 6, (0, 4.8), None, 19)
def _(g):
    z = .35; kaide(g, dik(9.6, 9.6))
    for k, (w, b) in enumerate(((9.6, 3.3), (7.6, 3.1), (5.6, 2.9))):
        y0 = (9.6 - w) / 2; P = dik(w, w, y0); n = (3, 3, 2)[k]; pen = cerceve(P, n, 1.35, 1.3, z + 1.05, 'panjur' if k == 1 else 'cam')
        if k == 0:
            pen = [p for p in pen if abs(p[0] - 4.8) > 1] + [(4.8, .35, 1.4, 2.3, 'kapi')]
        duvar(g, P, z, z + b, (KIR, KREM, KREM)[k], pen); z += b
        if g.yikik:
            doseme(g, otele(P, -.2), z)
        if k < 2:
            sacak(g, dik(w - 2, w - 2, y0 + 1), z + .55, MAVI, 2.0, .95, ic=.1)
    teras_cati(g, dik(5.6, 5.6, 2.0), z, KREM, MAVI, 'tel', 1, False); fener(g, -1.3, -.6, 2.4); fener(g, 1.3, -.6, 2.4)


@bina('uzun', 11.5, 8.4, (0, 4), None, 20)
def _(g):
    P = dik(14.5, 8); kaide(g, P); z = .35
    for k in range(3):
        pen = cerceve(P, (5, 2, 5, 2), 1.2, 1.35, z + 1., 'cam')
        if k == 0:
            pen = [(u, .35, 1.05, 2.2, 'kapi') if u < 14.5 and i % 2 == 0 else (u, a, b, c, t) for i, (u, a, b, c, t) in enumerate(pen)]
        else:
            pen = [(u, z + .12, 1.0, 2.1, 'kapi') if u < 14.5 and i % 2 == 0 else (u, a, b, c, t) for i, (u, a, b, c, t) in enumerate(pen)]
        kat(g, P, z, 3.05, (KIR2, KREM, KREM)[k], pen)
        if k:
            for i in range(0, 5, 2):
                balkon(g, -7.25 + .9 + 12.7 * (i + .5) / 5, 0, z + .04, 2.4)
        z += 3.05
    teras_cati(g, P, z, KREM, ARDUVAZ, 'tel', 3); yuruyen_boru(g, 7.0, 0, .4, z - .4, .12); yuruyen_boru(g, -7.0, 0, .4, z - .4, .12)
@bina('dar_ev', 11.6, 5, (0, 4), None, 21)
def _(g):
    P = dik(5.8, 8); kaide(g, P); z = .35
    for k in range(3):
        pen = cerceve(P, (2, 3, 2, 3), 1.2, 1.3, z + 1., 'panjur' if k == 1 else 'cam')
        if k == 0:
            pen = [p for p in pen if p[0] > 5.9] + [(1.7, .35, 1.1, 2.2, 'kapi'), (4.1, 1.35, 1.5, 1.3, 'cam')]
        kat(g, P, z, 3., (KAHVE, KREM, KREM)[k], pen, bant=k < 2)
        if k == 0:
            sacak(g, P, z + 3.2, CATIB, .9, .45)
        if k == 2:
            balkon(g, 0, 0, z, 4.4, 1.1)
        z += 3.
    teras_cati(g, P, z, KREM, CATIB, 'duvar', 1)


@bina('kanatli_ev', 8.6, 6.6, (1.8, 3.6), None, 22)
def _(g):
    P = dik(8, 7); K = dik(4.6, 5.4, .8, 6.2); kaide(g, P); kaide(g, K); z = .35
    pen = [p for p in cerceve(P, 2, 1.35, 1.25, 1.35) if p[0] > 15.1 or 8 < p[0] < 9.5] + [(2., .35, 1.1, 2.2, 'kapi'), (5.6, 1.35, 1.8, 1.3, 'cam')]
    kat(g, P, z, 3., KIR, pen); kat(g, K, z, 2.8, KREM, [p for p in cerceve(K, 2, 1.2, 1.2, 1.4, 'panjur') if p[0] < 15.], bant=False); teras_cati(g, K, z + 2.8, KREM, MAVI, 'duvar', 1, False)
    sacak(g, P, z + 3.25, MAVI, 1., .5); kat(g, P, z + 3, 3., KREM, cerceve(P, 2, 1.35, 1.25, z + 4.), bant=False); teras_cati(g, P, z + 6, KREM, MAVI, 'tel', 1); fener(g, -3.2, -.6, 2.5)


@bina('teras', 10.6, 6, (0, 4.5), None, 23)
def _(g):
    P = dik(10.5, 9); K = dik(5.5, 9, 0, -2.5); kaide(g, P); z = .35
    for k in range(2):
        pen = cerceve(P, (3, 2, 3, 2), 1.35, 1.3, z + 1., 'panjur' if k else 'cam')
        if k == 0:
            pen = [p for p in pen if abs(p[0] - 5.25) > 1.2] + [(5.25, .35, 1.2, 2.2, 'kapi')]
        kat(g, P, z, 3.1, (BOZ, KIR)[k], pen); z += 3.1
        if k == 0:
            sacak(g, P, z + .25, CATIT, 1., .45)
    korkuluk(g, P, z + .05, KIR, .7); doseme(g, P, z + .1, CATIZ); kat(g, K, z, 3., KREM, cerceve(K, (2, 2, 2, 2), 1.2, 1.3, z + 1.), bant=False); teras_cati(g, K, z + 3, KREM, CATIT, 'duvar', 2, False)
    if not g.yikik:
        for x in (1., 4.6):
            for y in (2., 6.5):
                g.kutu((x, y, z + 1.25), (.12, .12, 2.4), PARCA, AHSK, AHSAP)
        for i in range(10):
            g.kutu((2.8, 1.7 + i * .55, z + 2.5), (4.4, .12, .1), PARCA, AHS, AHSAP)


@bina('oyuncu_ev', 9.4, 7, (1.5, 3.8), None, 24)
def _(g):
    import esya as e
    w, d = 9., 7.6; P = dik(w, d); K = dik(4.6, 5.6, 1.2, 6.7); kaide(g, P); kaide(g, K); z = .35
    pen = [p for p in cerceve(P, (3, 2, 3, 2), 1.35, 1.25, 1.35) if p[0] > 17 or 9 < p[0] < 10.5] + [(4.5, .35, 1.5, 2.3, 'kapi'), (1.7, .95, 2.2, 1.7, 'cam'), (7.3, .95, 2.2, 1.7, 'cam')]
    kat(g, P, z, 3.1, KREM, pen); kat(g, K, z, 2.9, KIR, [p for p in cerceve(K, 2, 1.25, 1.25, 1.4, 'panjur') if p[0] < 15.5], bant=False); kirma(g, 4.6, 5.6, z + 2.9, 1.6, MAVI, .9, 6.7, 1.2)
    sacak(g, P, z + 3.35, MAVI, 2.3, .8)   # genis on sundurma
    g.kutu((0, -.95, .3), (w + .4, 1.9, .14), PARCA, AHS, AHSAP); g.kutu((0, -2.2, .12), (2.2, .6, .24), BETON, GRI)   # engawa + basamak
    for x in (-4.4, -1.5, 1.5, 4.4):
        if g.kal(x, -1.7, 1.5):
            g.kutu((x, -1.75, 1.55), (.16, .16, 2.4), PARCA, AHSK, AHSAP)
    kat(g, P, z + 3.1, 3., KREM, [p for p in cerceve(P, (3, 2, 3, 2), 1.4, 1.3, z + 4.1, 'panjur') if abs(p[0] - 4.5) > 1] + [(4.5, z + 3.25, 1.6, 2.1, 'cam')], bant=False); balkon(g, 0, 0, z + 3.75, 3.6, 1.3); kirma(g, w, d, z + 6.1, 2.2, MAVI, 1.1)
    yuruyen_boru(g, w / 2 - .4, 0, z + 3.6, z + 5.7, .1)
    if g.kal(2.4, 5, z + 7):
        g.kutu((2.4, 5.2, z + 7.4), (.8, .8, 2.2), SIVA, KIR2)
    fener(g, -1.5, -1.95, 2.2, .24); fener(g, 1.5, -1.95, 2.2, .24)
    if g.kal(1.05, 0, 1.6) and not g.uzak:
        g.kutu((1.1, -.06, 1.75), (.18, .06, .6), PARCA, h('#d9b483'), AHSAP)   # isim levhasi
    if g.yikik:
        return
    # on bahce: tahta cit, kapi dikmeleri, tas yol, cam, bank, camasir
    for a, b in (((-6.2, -4.9), (-1.5, -4.9)), ((1.5, -4.9), (9.4, -4.9)), ((-6.2, -4.9), (-6.2, 7.8)), ((9.4, -4.9), (9.4, 7.8))):
        a, b = V((*a, 0)), V((*b, 0)); u = (b - a).normalized(); L = (b - a).length; R = Matrix.Rotation(math.atan2(u.y, u.x), 3, 'Z'); m = (a + b) / 2; n = max(2, round(L / 1.9))
        for zz in (.45, .95):
            g.kutu(m + V((0, 0, zz)), (L, .06, .12), PARCA, AHSK, AHSAP, R)
        if g.uzak:
            g.kutu(m + V((0, 0, .62)), (L, .05, 1.1), PARCA, AHS, AHSAP, R)
        else:
            for i in range(n + 1):
                g.kutu(a + u * L * i / n + V((0, 0, .65)), (.13, .13, 1.4), PARCA, AHSK, AHSAP, R)
            k = int(L / .2)
            for i in range(k):
                g.kutu(a + u * (i + .5) * L / k + V((0, 0, .62)), (.16, .035, 1.1 + .04 * (i % 3)), PARCA, kat_renk(AHS, g.r.uniform(.85, 1.1)), AHSAP, R)
    for s in (-1.5, 1.5):
        g.kutu((s, -4.9, 1.25), (.2, .2, 2.5), PARCA, AHSK, AHSAP)
    g.kutu((0, -4.9, 2.55), (3.9, .22, .18), PARCA, AHSK, AHSAP); kirma(g, 3.4, .5, 2.75, .45, MAVI, .35, 0, -5.15)
    if g.uzak:
        return
    for i, (x, y, r) in enumerate(((.1, -2.9, .42), (-.2, -3.6, .38), (.2, -4.3, .42), (0, -5.0, .46), (-.1, -5.7, .4))):
        g.silindir(x, y, -.1, .07, r, kat_renk(GRI, .95 + .05 * (i % 3)), BETON, 9)
    e.saksi(g, -2.3, -2.6, 0, .34, .4, h('#4f7387'), 2); e.saksi(g, 2.3, -2.6, 0, .3, .36, h('#b5653f'), 1); e.saksi(g, 2.9, -2.4, 0, .2, .26, h('#8f9aa0'), 0)
    for s in (-5.2, -3.6):
        g.kutu((s, -4.2, .2), (.1, .4, .4), PARCA, AHSK, AHSAP)
    g.kutu((-4.4, -4.2, .43), (2., .5, .07), PARCA, h('#a27a4f'), AHSAP)
    for x in (4.6, 8.4):
        e.direk(g, x, -2.6, 2.1, .05)
    g.boru([(4.6, -2.6, 2.05), (6.5, -2.6, 1.97), (8.4, -2.6, 2.05)], .01, e.BEYAZ, 4)
    for x0, x1, L, c in ((4.9, 5.6, .9, e.BEYAZ), (5.8, 6.6, 1.1, h('#5d86a8')), (6.9, 7.5, .7, h('#c98f5a')), (7.6, 8.2, .95, e.BEYAZ)):
        e.kumas(g, x0, x1, -2.6, 2.0, L, c)
    for x, y, r in ((8.6, -.4, .5),):   # bahce taslari + ot
        g.boru([(x, y, -.1), (x, y, r * .5), (x + .05, y, r * .85)], r, kat_renk(GRI, .8), 8, DUZ, BETON, r * .45, True); e.yaprak(g, x + r, y - .2, 0, 12, .5, .06, e.YES)
    e.kova(g, 3.6, -.9, .37)
