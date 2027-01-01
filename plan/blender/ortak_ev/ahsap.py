"""AHSAP EV TAKIMI: kirma / besik kiremit cati (alti kaplamali, mahyali, kar ortulu olabilir), dikmeli sivali kat, sundurma, balkon, korkuluk, cit. suna2 kiti ustunde."""
from govde import *
import kit as _k


def ucg(g, P, m, uv, c, n): g.yuz([V(p) for p in P], m, uv, c, V(n))


def cati(g, x0, x1, y0, y1, z, h_, tas=1., c=(.5, .2, .1), tip='kirma', kar=None, alt=None, mahya=None):   # duvar ustu z, yukseklik h_
    alt = alt or kat_renk(AHSK, .6); mahya = mahya or kat_renk(c, .72); X0, X1, Y0, Y1 = x0 - tas, x1 + tas, y0 - tas, y1 + tas; w, d = X1 - X0, Y1 - Y0; enine = w >= d; kis = min(w, d) / 2; top = z + h_; al = z - .38 * tas
    if not g.kal((x0 + x1) / 2, (y0 + y1) / 2, z): return
    if enine: r0, r1 = (X0 + (kis if tip == 'kirma' else 0), (Y0 + Y1) / 2), (X1 - (kis if tip == 'kirma' else 0), (Y0 + Y1) / 2)
    else: r0, r1 = ((X0 + X1) / 2, Y0 + (kis if tip == 'kirma' else 0)), ((X0 + X1) / 2, Y1 - (kis if tip == 'kirma' else 0))
    K = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]; S4 = [r0, r1, r1, r0] if enine else [r0, r0, r1, r1]; kes = (0, 1.) if g.uzak else (0, .3, 1.); zf = lambda t: al + (top - al) * (t * .86 + t * t * .14)
    nokta = lambda i, t: V((K[i][0] + (S4[i][0] - K[i][0]) * t, K[i][1] + (S4[i][1] - K[i][1]) * t, zf(t)))
    for i in range(4):
        e = (i + 1) % 4; a, b = V(K[i]), V(K[e]); le = (b - a).length; u = (b - a) / max(le, 1e-6); n = V((u.y, -u.x)); ucgen = (V(S4[i]) - V(S4[e])).length < 1e-4
        if tip == 'besik' and ((enine and i in (1, 3)) or (not enine and i in (0, 2))):   # kalkan duvari
            o = (a + b) / 2; kal = tas - .12; p0, p1 = a - n * kal, b - n * kal; tt = V(S4[i]) - n * kal; g.yuz([V((p0.x, p0.y, al + .1)), V((p1.x, p1.y, al + .1)), V((tt.x, tt.y, top - .12))], SIVA, [(0, 0), (le / 9, 0), (le / 18, h_ / 9)], kat_renk(KIR, .95) if kar is None else (.35, .3, .26), V((n.x, n.y, 0))); continue
        for t0, t1 in zip(kes, kes[1:]):
            Q = [nokta(i, t0), nokta(e, t0), nokta(e, t1), nokta(i, t1)]; y = [0, 0, 0, 0]; uv = []
            for j, q in enumerate(Q): p = V((q.x, q.y)); ic = -(p - a).dot(n); uv.append(((p - a).dot(u) / 7.5 + g.ou, math.hypot(ic, q.z - al) / 7.5))
            if ucgen and t1 == 1.: Q, uv = Q[:3], uv[:3]
            m, ck = (KAYA, c) if kar is None or (t0 == 0 and len(kes) > 2 and kar < 1.) else (SIVA, (.84, .88, .94)); g.yuz(Q, m, uv, [kat_renk(ck, .9 if q.z < al + .1 else 1.04) for q in Q], V((n.x, n.y, .8)))
        A, B_ = nokta(i, 0), nokta(e, 0); kl = V((0, 0, .2)); g.yuz([A - kl, B_ - kl, B_, A], PARCA, g.at(BOYA, 0, 0, 1, .2), kat_renk(c, .6) if kar is None else (.7, .74, .8), V((n.x, n.y, 0)))
    g.duz([(*K[0], al - .2), (*K[1], al - .2), (*K[2], al - .2), (*K[3], al - .2)], BETON, alt, (0, 0, -1))
    if g.uzak: return
    mk = mahya if kar is None else (.8, .84, .9); rr = .17 if kar is None else .24; g.boru([V((*r0, top + .04)), V((*r1, top + .04))], rr, mk, 6, 0, BETON)
    if tip == 'kirma':
        for i in range(4): g.boru([nokta(i, 0) + V((0, 0, .06)), nokta(i, .3) + V((0, 0, .05)), nokta(i, 1.)], rr * .8, mk, 5, 0, BETON)


def sundurma(g, x0, x1, y0, y1, z, h_, en, c, yan=(0,), kar=None):   # duvardan inen tek egimli sacak catisi; yan: 0 on 1 sag 2 arka 3 sol
    K = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in yan:
        a, b = V(K[i]), V(K[(i + 1) % 4]); u = (b - a).normalized(); n = V((u.y, -u.x)); A, B_ = a + n * en - u * (en if (i - 1) % 4 in yan else .3), b + n * en + u * (en if (i + 1) % 4 in yan else .3); le = (b - a).length
        if not g.kal((a.x + b.x) / 2, (a.y + b.y) / 2, z): continue
        a2, b2 = (a, b); Q = [V((A.x, A.y, z - h_)), V((B_.x, B_.y, z - h_)), V((b2.x, b2.y, z)), V((a2.x, a2.y, z))]; s = math.hypot(en, h_) / 7.5; m, ck = (KAYA, c) if kar is None else (SIVA, (.84, .88, .94)); g.yuz(Q, m, [(0, 0), ((B_ - A).length / 7.5, 0), (le / 7.5 + en / 7.5, s), (en / 7.5, s)], [kat_renk(ck, k) for k in (.9, .9, 1.04, 1.04)], V((n.x, n.y, 1)))
        k = V((0, 0, .18)); g.yuz([Q[0] - k, Q[1] - k, Q[1], Q[0]], PARCA, g.at(BOYA, 0, 0, 1, .2), kat_renk(c, .6), V((n.x, n.y, 0))); g.yuz([q - k for q in Q], BETON, [(0, 0), (1, 0), (1, .2), (0, .2)], kat_renk(AHSK, .6), V((0, 0, -1)))


def katman(g, x0, x1, y0, y1, z, b, c, pen=(2, 2, 2, 2), kapi=False, dikme=None, w=1.3, wb=1.3, zp=None, m=SIVA, alt_ahsap=0., ara=3., kapi_x=None, acik_on=False):   # sivali dikdortgen kat
    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; U_ = uzunluk(P); L = []; zp = zp if zp is not None else z + b * .34; kx = (x0 + x1) / 2 if kapi_x is None else kapi_x
    for i in range(4):
        le = U_[i + 1] - U_[i]; n = pen[i] if i < len(pen) else 0
        for k in range(n):
            u = le * (k + .5) / n
            if i == 0 and kapi and abs(x0 + u - kx) < 1.1 + w / 2: continue
            L.append((U_[i] + u, zp, w, wb, 'cam'))
    if kapi: L.append((kx - x0, z, 1.7, 2.4, 'kapi'))
    duvar(g, P, z, z + b, c, L, m=m, alt=.86 if kapi else .97, ust=.92)
    if alt_ahsap and not g.uzak:
        for i in range(4):
            a, b_ = V(P[i]), V(P[(i + 1) % 4]); u = (b_ - a).normalized(); n = V((u.y, -u.x)); le = (b_ - a).length; bol = [(0, le)] if not (kapi and i == 0) else [(0, kx - x0 - 1.1), (kx - x0 + 1.1, le)]
            for s0, s1 in bol: p, q = a + u * s0 + n * .05, a + u * s1 + n * .05; mx = (p + q) / 2; g.kal(mx.x, mx.y, z + .5) and g.yuz([V((p.x, p.y, z)), V((q.x, q.y, z)), V((q.x, q.y, z + alt_ahsap)), V((p.x, p.y, z + alt_ahsap))], PARCA, g.at(AHSAP), kat_renk(AHS, .8), V((n.x, n.y, 0)))
    if dikme is not None and not g.uzak:
        for i in range(4):
            a, b_ = V(P[i]), V(P[(i + 1) % 4]); u = (b_ - a).normalized(); n = V((u.y, -u.x)); le = (b_ - a).length; ac = math.atan2(u.y, u.x); k = max(1, round(le / ara)); R = Matrix.Rotation(ac, 3, 'Z')
            for j in range(k + 1):
                q = a + u * (le * j / k) + n * .04
                if any(abs(U_[i] + le * j / k - l[0]) < l[2] / 2 + .12 for l in L): continue
                if j < k and g.kal(q.x, q.y, z + b / 2): g.kutu((q.x, q.y, z + b / 2), (.24, .22, b), PARCA, dikme, AHSAP, R)
            q = a + u * le / 2 + n * .05; g.kal(q.x, q.y, z + b) and g.kutu((q.x, q.y, z + b - .12), (le + .2, .22, .26), PARCA, dikme, AHSAP, R)
    if not g.uzak:
        for u, zz, ww, bb, k in L:
            if k != 'cam': continue
            i = max(j for j in range(4) if U_[j] <= u + 1e-6); a, b_ = V(P[i]), V(P[(i + 1) % 4]); d = (b_ - a).normalized(); n = V((d.y, -d.x)); q = a + d * (u - U_[i]) + n * .05; R = Matrix.Rotation(math.atan2(d.y, d.x), 3, 'Z'); cc = dikme or AHSK
            if g.kal(q.x, q.y, zz): g.kutu((q.x, q.y, zz - .06), (ww + .36, .26, .14), PARCA, cc, AHSAP, R); g.kutu((q.x, q.y, zz + bb + .06), (ww + .36, .2, .14), PARCA, cc, AHSAP, R)
    return z + b


def kaide(g, x0, x1, y0, y1, b=.4, c=GRI, pay=.25): P = [(x0 - pay, y0 - pay), (x1 + pay, y0 - pay), (x1 + pay, y1 + pay), (x0 - pay, y1 + pay)]; duvar(g, P, -1.4, b, c, (), m=BETON, alt=.85, ust=1); doseme(g, P, b, c)


def korku(g, A, B_, z, c, b=1., ara=1.6):   # ahsap korkuluk parcasi
    if g.uzak: return
    A, B_ = V(A), V(B_); l = (B_ - A).length; u = (B_ - A) / l; R = Matrix.Rotation(math.atan2(u.y, u.x), 3, 'Z'); n = max(1, round(l / ara)); o = (A + B_) / 2
    if not g.kal(o.x, o.y, z): return
    for i in range(n + 1): q = A + u * l * i / n; g.kutu((q.x, q.y, z + b / 2), (.13, .13, b), PARCA, c, AHSAP, R)
    for e in (.5, 1.): g.kutu((o.x, o.y, z + b * e - .04), (l, .09, .11), PARCA, c, AHSAP, R)


def balkon(g, x0, x1, y0, y1, z, en, c, yan=(0,)):   # cevre balkon + korkuluk
    K = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in yan:
        a, b = V(K[i]), V(K[(i + 1) % 4]); u = (b - a).normalized(); n = V((u.y, -u.x)); s = en if (i - 1) % 4 in yan else 0.; e = en if (i + 1) % 4 in yan else 0.; A, B_ = a - u * s + n * en, b + u * e + n * en; o = (a + b) / 2 + n * en / 2; R = Matrix.Rotation(math.atan2(u.y, u.x), 3, 'Z'); le = (b - a).length
        if not g.kal(o.x, o.y, z): continue
        g.kutu((o.x, o.y, z - .1), (le, en, .2), PARCA, c, AHSAP, R); korku(g, A, B_, z, c)
        if not s: korku(g, a, a + n * en, z, c)
        if not e: korku(g, b, b + n * en, z, c)


def kopru(g, c, ck, L=30., w=4.6, dip=9.):   # dere ustu ahsap kopru: tahta doseme, yan kirisler, korkuluk; altta capraz bagli direk ayaklari, su alttan akar
    g.kutu((0, 0, 0), (L, w, .3), PARCA, c, AHSAP)
    for s in (-1, 1): g.kutu((0, s * w / 2, -.35), (L, .4, .8), PARCA, ck, AHSAP); g.kutu((0, s * w / 5, -.4), (L * .98, .4, .5), PARCA, kat_renk(ck, .8), AHSAP); korku(g, (-L / 2, s * (w / 2 - .12)), (L / 2, s * (w / 2 - .12)), .1, c, 1.1, 2.1)
    d = max(dip, 3.)
    for x in (-L * .36, -L * .12, L * .12, L * .36):
        g.kutu((x, 0, -.85), (.5, w + .5, .5), PARCA, ck, AHSAP)
        for s in (-1, 1): g.kutu((x, s * (w / 2 - .35), -d / 2 - .8), (.46, .46, d), PARCA, ck, AHSAP)
        if not g.uzak and d > 3.5:
            a = math.atan2(w - .7, 3.6); u = math.hypot(w - .7, 3.6)
            for s in (-1, 1): g.kutu((x + s * .18, 0, -2.9), (.16, .24, u), PARCA, kat_renk(ck, .85), AHSAP, Matrix.Rotation(s * a, 3, 'X'))


def arena(g, c, ck, oturma, yon=None, R0=33.):   # ahsap tribunlu yuvarlak talim arenasi (2026-12-21: profiller ters yonluydu -> duvarlar disaridan gorunmuyordu)
    bo = (-.13, .13); don(g, 0, 0, [(R0 + .5, 2.4), (R0, 2.4), (R0, 0)], c, 60, BETON, .9, bos=bo, kapak=False)
    for k in range(6): r = R0 + .5 + k * 2.1; z = 2. + k * 1.1; don(g, 0, 0, [(r + 2.1, z + 1.1), (r + 2.1, z), (r, z)], kat_renk(oturma, 1. + .08 * (k % 2)), 60, BETON, .96, bos=bo, kapak=False)
    z = 8.6; r = R0 + 13.1; don(g, 0, 0, [(r + 3.4, 0), (r + 3., z + 1.1), (r + 2.6, z + 1.1), (r + 2.6, z), (r, z)], c, 60, SIVA, .9, bos=bo, kapak=False)
    agiz(g, bo, tribun(R0, .5, 2.4, 2., 1.1, z, [(r + 2.6, z), (r + 2.6, z + 1.1), (r + 3., z + 1.1), (r + 3.4, 0)]), c)
    for i in range(0 if g.uzak else 36):
        a = 2 * math.pi * (i + .5) / 36
        if abs(((a + math.pi) % (2 * math.pi)) - math.pi) > .2 and i % 2: X, Y = cev(a, r + 1.3, 0); g.kutu((X, Y, z + 1.9), (.4, .4, 3.8), PARCA, AHS, AHSAP, Matrix.Rotation(a, 3, 'Z'))
    don(g, 0, 0, [(r - 1.8, z + 3.4), (r + 4., z + 3.1), (r + 4., z + 3.4), (r + 1.2, z + 5.)], ck, 60, KAYA, .95, bos=bo); don(g, 0, 0, [(r + 1.2, z + 5.), (r - 1.8, z + 3.7), (r - 1.8, z + 3.4)], ck, 60, KAYA, .95, bos=bo)
    for s in (-1, 1): X, Y = cev(s * .16, r + 1.5, 0); katman(g, X - 2.4, X + 2.4, Y - 2.4, Y + 2.4, 0, z + 4., c, (0, 1, 1, 1), zp=z); cati(g, X - 2.4, X + 2.4, Y - 2.4, Y + 2.4, z + 4., 2.2, .9, ck)


def boynuz(g, Y, R, c, n=8, dalga=0.):   # degisen yaricapli kivrik boru (pence / dal); Y noktalar, R yaricaplar
    H = []; m = len(Y); up = V((0, 0, 1))
    for i in range(m):
        d = (Y[min(i + 1, m - 1)] - Y[max(i - 1, 0)]).normalized(); s = d.cross(up); s = s.normalized() if s.length > .05 else V((1, 0, 0)); t = s.cross(d).normalized()
        H.append([Y[i] + (s * math.cos(2 * math.pi * k / n) + t * math.sin(2 * math.pi * k / n)) * R[i] * (1 + dalga * noise.noise(V((i * .9 + g.t, k * 1.7, Y[0].x * .1)))) for k in range(n)])
    for i in range(m - 1):
        for k in range(n):
            Q = [H[i][k], H[i][(k + 1) % n], H[i + 1][(k + 1) % n], H[i + 1][k]]; ce = sum(Q, V((0, 0, 0))) / 4; o = (Y[i] + Y[i + 1]) / 2; kr = lambda p: kat_renk(c, .86 + .12 * noise.noise(p * .06) + .1 * max(0, (p - o).normalized().z)); g.yuz(Q, SIVA, [(k / n * 2, i * .6), ((k + 1) / n * 2, i * .6), ((k + 1) / n * 2, i * .6 + .6), (k / n * 2, i * .6 + .6)], [kr(p) for p in Q], ce - o)


def kavis(g, x0, x1, y0, y1, z, h_, tas, c, mahya=0., us=1.9, kar=None, n=6):   # icbukey, sivri ya da mahyali catisi (Taki): etekte yayvan, tepede dik; mahya: tepe cizgisi uzunlugu (x)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    if not g.kal(mx, my, z): return
    W, D = (x1 - x0) / 2 + tas, (y1 - y0) / 2 + tas; n = 3 if g.uzak else n; al = z - .25 * tas; H = []
    for i in range(n + 1): t = i / n; k = (1 - t) ** us; H.append([V((mx + a * (mahya / 2 + (W - mahya / 2) * k + .02), my + b * (D * k + .02), al + h_ * t)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    N_ = [(0, -1), (1, 0), (0, 1), (-1, 0)]; s = 0.
    for i in range(n):
        s2 = s + (H[i + 1][0] - H[i][0]).length / 7.5
        for k in range(4):
            e = (k + 1) % 4; a, b, p, q = H[i][k], H[i][e], H[i + 1][e], H[i + 1][k]; u = V((-N_[k][1], N_[k][0], 0)); U_ = lambda v: v.dot(u) / 7.5 + g.ou; m, ck = (KAYA, c) if kar is None or i == 0 else (SIVA, (.84, .88, .94)); g.yuz([a, b, p, q], m, [(U_(a), s), (U_(b), s), (U_(p), s2), (U_(q), s2)], [kat_renk(ck, .88 + .18 * i / n)] * 2 + [kat_renk(ck, .9 + .18 * (i + 1) / n)] * 2, V((*N_[k], .7)))
            if not g.uzak: g.boru([a + V((0, 0, .05)), q + V((0, 0, .05))], .13, kat_renk(c, .8) if kar is None else (.8, .84, .9), 5, 0, BETON)
        s = s2
    for k in range(4): a, b = H[0][k], H[0][(k + 1) % 4]; d = V((0, 0, .2)); g.yuz([a - d, b - d, b, a], PARCA, g.at(BOYA, 0, 0, 1, .2), kat_renk(c, .6), V((*N_[k], 0)))
    g.duz([tuple(v - V((0, 0, .2))) for v in H[0]], BETON, kat_renk(AHSK, .75), (0, 0, -1))


def kayit(B):
    def bina(ad, H, R, m, t=1):
        def d(fn):
            def k(yikik=False, tohum=0, uzak=False, kati=False):
                g = Ag(t * 19 + tohum, yikik, None, H, R, m, uzak); g.kati = kati; fn(g); moloz(g); return bitir(g, ad)
            B[ad] = k; return k
        return d
    return bina
