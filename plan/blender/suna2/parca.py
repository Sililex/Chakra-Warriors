"""Sunagakure 2: bina olmayan parcalar. PA[ad](kati) -> nesne: yuksek kopru bolumu (4 m), kopru ayagi, halka korkulugu, cati diregi,
sokak ustu golgelik, kanyon gecidi kapisi. KANYON(): koyu saran gercek yay, uc gecidi acik (world.json acilari)."""
from govde import *
PA = {}


def parca(ad):
    def d(fn):
        def k(kati=False, uzak=False, yikik=False):
            g = Ag(sum(map(ord, ad))); g.kati = kati; g.uzak = uzak; fn(g, yikik); return bitir(g, ad)
        PA[ad] = k; return k
    return d


@parca('kopru')   # x boyunca 4 m, yuruyus yuzu z = 0, en 2.4
def _(g, yikik):
    if yikik:   # yere dusmus kirik bolum
        for i in range(9):
            R = Matrix.Rotation(g.r.uniform(-1, 1), 3, 'Z') @ Matrix.Rotation(g.r.uniform(-.25, .25), 3, 'X'); g.kutu((g.r.uniform(-1.9, 1.9), g.r.uniform(-1.3, 1.3), .12 + .07 * (i % 3)), (g.r.uniform(1., 2.3), .42, .07), PARCA, kat_renk(AHS, g.r.uniform(.6, .9)), AHSAP, R)
        [g.kutu((g.r.uniform(-1, 1), s * .8, .3), (3.6, .2, .3), PARCA, AHSK, AHSAP, Matrix.Rotation(s * .3, 3, 'Z') @ Matrix.Rotation(.09 * s, 3, 'Y')) for s in (-1, 1)]; return
    if g.kati:
        g.kutu((0, 0, -.12), (4.02, 2.4, .24), BETON, GRI); return
    if g.uzak:
        g.uzak = False; g.kutu((0, 0, -.2), (4., 2.4, .4), PARCA, AHSK, AHSAP, bos=(2, 3)); [g.kutu((0, s * 1.16, .9), (4., .07, .1), PARCA, AHSK, AHSAP, bos=(2, 3)) for s in (-1, 1)]; return
    for i in range(8):
        g.kutu((-1.75 + i * .5, 0, -.04), (.46, 2.4, .08), PARCA, kat_renk(AHS, g.r.uniform(.78, 1.05)), AHSAP)
    for s in (-1, 1):
        g.kutu((0, s * .95, -.3), (4., .2, .42), PARCA, AHSK, AHSAP, bos=(2, 3)); [g.boru([(x, s * 1.14, -.4), (x, s * 1.14, 1.02)], .055, AHSK, 6, AHSAP) for x in (-1., 1.)]; [g.boru([(-2., s * 1.14, z), (2., s * 1.14, z)], .04, AHSK, 5, AHSAP) for z in (.5, .98)]
        g.boru([(-1., s * 1.14, 0), (1., s * 1.14, .5)], .03, AHSK, 4, AHSAP)
    g.kutu((-1., 0, -.46), (.16, 2.3, .16), PARCA, BORUK, METAL); g.kutu((1., 0, -.46), (.16, 2.3, .16), PARCA, BORUK, METAL)


@parca('kopru_ayak')   # 1 m birim yukseklik (oyunda boyu verilir), tepesi z = 0 -> asagi -1
def _(g, yikik):
    for s in (-1, 1):
        g.kutu((0, s * .9, -.5), (.3, .3, 1.), PARCA, AHSK, AHSAP)
    g.kutu((0, 0, -.06), (.34, 2.3, .05), PARCA, AHSK, AHSAP)
    if not g.kati:
        for a, b in ((-.12, -.45), (-.45, -.12), (-.55, -.9), (-.9, -.55)):
            g.boru([(0, -.9, a), (0, .9, b)], .05, AHSK, 5, AHSAP)


@parca('korkuluk')   # 1 birim boy (x), halka yollarin kenari
def _(g, yikik):
    if g.kati:
        g.kutu((0, 0, .45), (.6, .06, .9), BETON, GRI); return
    g.kutu((-.5, 0, .48), (.05, .09, .96), PARCA, AHSK, AHSAP); [g.kutu((0, 0, z), (1., .06, .07), PARCA, AHSK, AHSAP, bos=(2, 3)) for z in (.5, .94)]


@parca('direk_cati')
def _(g, yikik):
    g.boru([(0, 0, -.5), (0, 0, 2.1)], .06, AHSK, 7, AHSAP); g.kutu((0, 0, 1.75), (.1, 1.15, .1), PARCA, AHSK, AHSAP); [g.boru([(0, y, 1.78), (0, y, 2.0 if y else 2.18)], .05, h('#e9e4d6'), 7, DUZ) for y in (-.45, 0, .45)]


@parca('golge_yol')   # sokagin ustune gerili iki bez + dort direk (x boyunca 9 m acik)
def _(g, yikik):
    P = [V((s * 4.8, t * 2.2, 4.6 + .35 * s * t)) for s in (-1, 1) for t in (-1, 1)]
    for p in P:
        g.boru([V((p.x, p.y, -.3)), p + V((0, 0, .15))], .09, AHSK, 7, AHSAP); g.silindir(p.x, p.y, -.2, .3, .22, GRI, BETON, 9)
        if g.kati:
            g.kutu((p.x, p.y, 2.3), (.2, .2, 4.6), BETON, GRI)
    if g.kati:
        g.duz([P[0] - V((0, 0, .3)), P[2] - V((0, 0, .3)), P[3] - V((0, 0, .3)), P[1] - V((0, 0, .3))], BETON, KIRM, (0, 0, 1)); return
    m = [(a + b) / 2 for a, b in ((P[0], P[2]), (P[1], P[3]))]; bez(g, [P[1], m[1] - V((.15, 0, 0))], [P[0], m[0] - V((.15, 0, 0))], KIRM, n=5, m=5, sark=.4, alfa=(.0, .12)); bez(g, [m[1] + V((.15, 0, .2)), P[3]], [m[0] + V((.15, 0, .2)), P[2]], h('#c98a5a'), n=5, m=5, sark=.45, alfa=(.0, .12)); [g.boru([P[a], P[b]], .025, AHSK, 4, BEZ) for a, b in ((0, 2), (1, 3))]


@parca('sancak_yol')   # yol kenari dikili sancak
def _(g, yikik):
    bayrak_direk(g, 0, 0, 6.2)


@parca('kapi')   # kanyon gecidi: iki kaya tasi kule + ust gecit + buyuk yazi; acik en 22 m
def _(g, yikik):
    for s in (-1, 1):
        x = s * 14.5; don(g, x, 0, [(3.9, -2.), (3.7, 4.), (3.4, 11.)], KUMK, 18); bant(g, x, 0, 11., 3.4, .7, GRI, .5, 18); P = daire(3.2, 18, x=x, yb=0); duvar(g, P, 11.7, 14.4, kat_renk(KUMK, 1.05), sira(P, 7, 12.6, .8)); bant(g, x, 0, 14.4, 3.2, .5, GRI, .45, 18); kubbe(g, x, 0, 14.8, 3.1, 2.1, ACIKK, 18, 5); sancak(g, x - s * .6, -3.55, 10.4, 2., 5.6)
    g.kutu((0, 0, 11.5), (23., 3., 1.), SIVA, KUMK); g.kutu((0, 0, 12.06), (23., 3.5, .2), BETON, GRI); [g.kutu((0, q * 1.55, 12.6), (23., .25, 1.), SIVA, kat_renk(KUMK, 1.04)) for q in (-1, 1)]; levha(g, 0, -1.75, 11.9, 2.6, 3, KREM); levha(g, 0, 1.75, 11.9, 2.6, 3, KREM, math.pi)


@parca('mezarlik')   # koyun mezarligi (graveyard.gd ile ayni olcu: 26 x 18, giris onde, 3 sira x 7 mezar)
def _(g, yikik):
    avlu_duvar(g, KUMK, [((-13., -9.), (-2.6, -9.)), ((2.6, -9.), (13., -9.)), ((-13., 9.), (13., 9.)), ((-13., -9.), (-13., 9.)), ((13., -9.), (13., 9.))], 1.05, .45)
    for s in (-1, 1):
        g.silindir(s * 2.6, -9., -.4, 2.5, .5, KUMK, SIVA, 14); g.silindir(s * 2.6, -9., 2.5, 2.72, .66, GRI, BETON, 14); kubbe(g, s * 2.6, -9., 2.68, .55, .5, ACIKK, 14, 4)
        if not g.kati:
            e.kup(g, s * 2.3, 4.6, 0, .34, .8); bayrak_direk(g, s * 11.6, 7.4)
    g.silindir(0, 6.6, -.3, .4, 2., GRI, BETON, 20); g.silindir(0, 6.6, .4, 2.5, 1.35, KUMK, SIVA, 20); g.silindir(0, 6.6, 2.5, 2.75, 1.6, GRI, BETON, 20); kubbe(g, 0, 6.6, 2.7, 1.35, 1.1, ACIKK, 20, 5); g.kutu((0, 5.22, 1.15), (.8, .1, 1.3), PARCA, AHSK, AHSAP)
    for r_ in range(3):
        for c_ in range(7):
            x, y = -9. + c_ * 3., -5. + r_ * 3.4; b = g.r.uniform(.85, 1.2); eg = Matrix.Rotation(g.r.uniform(-.07, .07), 3, 'Y')
            g.kutu((x, y, .12), (1.3, .95, .26), BETON, kat_renk(GRI, g.r.uniform(.85, 1.05))); g.kutu((x, y + .2, .2 + b / 2), (.62, .3, b), BETON, kat_renk(GRI, g.r.uniform(.9, 1.1)), None, eg); g.silindir(x, y + .2, .2 + b - .06, .2 + b + .1, .3, kat_renk(GRI, .9), BETON, 10)
            if not g.kati and g.r.random() < .4:
                e.kup(g, x + .42, y - .3, .24, .1, .24, kirik=g.r.random() < .3)


@parca('salincak')   # okul bahcesi salincagi: iki ayakli cati + ip + tahta
def _(g, yikik):
    for s in (-1, 1):
        [g.boru([(s * 1.5, d * .95, 0), (s * 1.5, 0, 2.9)], .085, AHSK, 7, AHSAP) for d in (-1, 1)]
        if not g.kati:
            g.boru([(s * .42, 0, 2.85), (s * .42, 0, .52)], .022, h('#c9b48a'), 5, DUZ)
    g.boru([(-1.85, 0, 2.9), (1.85, 0, 2.9)], .1, AHS, 8, AHSAP)
    if not g.kati:
        g.kutu((0, 0, .5), (1.05, .34, .06), PARCA, AHS, AHSAP)


def KANYON(acilar=(29.5, 96., 215.), R0=1006.5, GW=19.):
    """[(ad, nesne)]: merkez orijin, x = dogu, y = kuzey; harita acisi (sin a, cos a). Ic ucurum 64 m, basamakli; dis yuz kademeli iner."""
    N = noise.noise; ren = [h(q) for q in ('#c79a6e', '#d9b183', '#b98a62', '#c5a079', '#dcbd92')]; U = []; A = sorted(acilar)
    blk = lambda s, f, sd: math.floor(3 * N(V((s * f, sd, 0))) + .5) / 3   # basamakli girinti: dik yarik bloklar
    def prof(s, top):   # iri payandalar + derin yariklar; teraslar yer yer kaybolur
        y = abs(N(V((s * .019, 31, 0)))); yar = 9 * max(0, 1 - y / .07)   # dar dikey yarik
        o = 15 * blk(s, .011, 1.3) + 6 * blk(s, .043, 5.1) + 2.5 * N(V((s * .13, 9, 0))) + yar; o = max(o, -9)
        t = top * (1 + .22 * blk(s, .009, 3.7) + .10 * blk(s, .034, 8.8) + .05 * N(V((s * .07, 2, 0)))) - yar * .8
        f = lambda k, sd: k + .07 * blk(s, .02, sd); a, b = f(.2, 40), f(.46, 50); c = f(.72, 60); d1, d2, d3 = [max(.4, 5.5 * (N(V((s * .015, sd, 0))) + .45)) for sd in (70, 80, 90)]; w = 16 * N(V((s * .016, 21, 0)))
        return [(-5 + o, -14), (-3 + o, 0), (-1.5 + o, a * t), (-1 + o + d1, a * t + 1.2), (.5 + o + d1, b * t), (1 + o + d1 + d2, b * t + 1.5), (2 + o + d1 + d2, (c - .03) * t), (1 + o + d1 + d2, c * t), (2.5 + o + d1 + d2 + d3 * .6, c * t + 1.3), (4 + o + d1 + d2 + d3, t), (48 + w, t + 2), (82 + w, t - 1), (87 + w, .62 * t), (120 + w, .58 * t), (125 + w, .3 * t), (158 + w, .27 * t), (166 + w, 0), (170 + w, -14)]

    def renk(s, z, ust, g_=1):   # yatay kaya tabakalari, kiyi boyunca agir agir degisir
        k = (z + 7 * N(V((s * .006, 4, 0))) + 2 * N(V((s * .03, 5, 0)))) / 8.5 + 40; i = int(math.floor(k)); e = min(1, (k - i) * 4); a, b = ren[(i * 3) % 5], ren[(i * 3 + 3) % 5]; c = tuple(a[q] * (1 - e) + b[q] * e for q in range(len(a)))
        return kat_renk(c, (1.14 if ust else 1.) * (.97 + .16 * N(V((s * .011, z * .03, 7)))) * (.82 if z < 3 else 1))
    k_ = 0
    for i in range(3):
        a0, a1 = A[i], A[(i + 1) % 3] + (360 if i == 2 else 0); n = round((a1 - a0) / 10.5)
        for j in range(n):
            b0, b1 = a0 + (a1 - a0) * j / n, a0 + (a1 - a0) * (j + 1) / n; g = Ag(7); m = max(6, round(math.radians(b1 - b0) * R0 / 5.5)); X = []
            for q in range(m + 1):
                a = b0 + (b1 - b0) * q / m; s = math.radians(a) * R0; P = []
                for r, z in prof(s, 64.):
                    rr = R0 + r; kb = GW + 2.5 * N(V((r * .05, a0 + i, 0))) + max(0, z) * .06; am = math.degrees(math.asin(min(1, kb / rr)))   # gecit kenari: sabit genislik
                    aa = max(a, a0 + am) if j == 0 else a; aa = min(aa, a1 - am) if j == n - 1 else aa; t = math.radians(aa); P.append(V((math.sin(t) * rr, math.cos(t) * rr, z)))
                X.append(P)
            for q in range(m):
                for p in range(len(X[0]) - 1):
                    Q = [X[q][p], X[q + 1][p], X[q + 1][p + 1], X[q][p + 1]]
                    if (Q[0] - Q[1]).length < .05 and (Q[2] - Q[3]).length < .05:
                        continue
                    ce = sum(Q, V((0, 0, 0))) / 4; dz = abs(X[q][p + 1].z - X[q][p].z); dr = abs(X[q][p + 1].length - X[q][p].length); ust = dz < 4 and dr > 4; s0 = math.radians(b0 + (b1 - b0) * q / m) * R0; ds = math.radians(b1 - b0) * R0 / m; din = V((ce.x, ce.y, 0)).normalized(); nn = V((0, 0, 1)) if ust else (-din if p < 11 else din)
                    S = (s0, s0 + ds, s0 + ds, s0); u = [(v_ + 14 * N(V((v_ * .012, 3, 0)))) / 34 + p * .37 for v_ in S]
                    uv = [(u[w_], Q[w_].z / 34 + p * .13) for w_ in range(4)] if not ust else [(v.x / 17, v.y / 17) for v in Q]
                    g.yuz(Q, SIVA if ust else KAYA, uv, [renk(S[w_], Q[w_].z, ust) for w_ in range(4)], nn)
            for uc, q, sg in ((j == 0, 0, -1), (j == n - 1, m, 1)):   # gecit yan duvarlari
                if uc:
                    P = X[q]; t = math.radians(a0 if sg < 0 else a1); no = V((math.cos(t), -math.sin(t), 0)) * sg
                    for p in range(len(P) - 1):
                        B = [V((v.x, v.y, -14)) for v in (P[p], P[p + 1])]; z = [B[0], B[1], P[p + 1], P[p]]
                        if (P[p + 1] - P[p]).length < .05 or max(P[p].z, P[p + 1].z) < -13:
                            continue
                        rr = [v.length for v in (V((B[0].x, B[0].y)), V((B[1].x, B[1].y)))]
                        if rr[1] - rr[0] < .05:
                            continue
                        g.yuz(z, KAYA, [(rr[0] / 24, B[0].z / 24), (rr[1] / 24, B[1].z / 24), (rr[1] / 24, z[2].z / 24), (rr[0] / 24, z[3].z / 24)], [kat_renk(ren[2], .75), kat_renk(ren[2], .75), ren[1], ren[1]], no)
            U.append(('kanyon_%d' % k_, bitir(g, 'kanyon_%d' % k_))); k_ += 1
    return U


def KAYALIK(sd, boy, yar):
    """Sehrin icindeki ruzgar oymasi kaya sivriligi: kapali govde, kanyonla ayni tabaka renkleri; teraslari ustunde durulur."""
    N = noise.noise; ren = [h(q) for q in ('#c79a6e', '#d9b183', '#b98a62', '#c5a079', '#dcbd92')]; g = Ag(7); m = 34; X = []
    K = [(-3, 1.16), (0, 1.1), (.07, .98), (.2, .9), (.215, .8), (.42, .74), (.44, .86), (.6, .8), (.615, .62), (.8, .56), (.82, .68), (.93, .62), (.97, .5), (1.02, .28)]
    for q in range(m):
        a = math.tau * q / m; c, s = math.cos(a), math.sin(a); b = math.floor(4 * N(V((c * 1.5 + sd, s * 1.5, sd * 3.1))) + .5) / 4; b2 = math.floor(3 * N(V((c * 3.4, s * 3.4 + sd, 9))) + .5) / 3; y = max(0, 1 - abs(N(V((c * 2.2, s * 2.2, sd + 4)))) / .08); P = []
        for k, r in K:
            z = k if k < 0 else k * boy * (1 + .16 * b * min(1, max(0, k) * 1.4)); rr = yar * r * (1 + .30 * b + .13 * b2 - .13 * y + .10 * N(V((c * 2, s * 2, k * 3 + sd)))); P.append(V((c * rr * 1.12 + yar * .12 * N(V((k * 1.7, sd, 2))), s * rr + yar * .12 * N(V((k * 1.7, sd, 8))), z)))
        X.append(P)

    def renk(v, ust):
        k = (v.z + 3 * N(V((v.x * .05, v.y * .05, sd)))) / 4.2 + 40; i = int(math.floor(k)); e_ = min(1, (k - i) * 4); a, b = ren[(i * 3) % 5], ren[(i * 3 + 3) % 5]; return kat_renk(tuple(a[w] * (1 - e_) + b[w] * e_ for w in range(len(a))), (1.12 if ust else 1.) * (.8 if v.z < .6 else 1))
    for q in range(m):
        for p in range(len(K) - 1):
            Q = [X[q][p], X[(q + 1) % m][p], X[(q + 1) % m][p + 1], X[q][p + 1]]; ce = sum(Q, V((0, 0, 0))) / 4; dz = abs(Q[3].z - Q[0].z); dr = math.hypot(Q[3].x - Q[0].x, Q[3].y - Q[0].y); ust = dr > dz * 1.3; s0 = math.tau * q / m * yar; ds = math.tau / m * yar; nn = V((0, 0, 1)) if ust and K[p + 1][1] < K[p][1] else V((ce.x, ce.y, 0)).normalized()
            if ust and K[p + 1][1] > K[p][1]: nn = V((0, 0, -1))
            uv = [(v.x / 17, v.y / 17) for v in Q] if ust else [((s0 + (ds if w in (1, 2) else 0)) / 22, Q[w].z / 22) for w in range(4)]; g.yuz(Q, SIVA if ust else KAYA, uv, [renk(v, ust) for v in Q], nn)
        Q = [X[q][-1], X[(q + 1) % m][-1], sum((x[-1] for x in X), V((0, 0, 0))) / m + V((0, 0, .6))]; g.yuz(Q, SIVA, [(v.x / 17, v.y / 17) for v in Q], [renk(v, True) for v in Q], V((0, 0, 1)))
    return bitir(g, 'kaya')
