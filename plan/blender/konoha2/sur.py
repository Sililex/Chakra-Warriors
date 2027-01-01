"""Koy suru (2026-12-25, kullanicinin hedef resmi refs/konoha/sur_hedef_kullanici_20261225.png): dik ahsap kaplama govde, ustunde iki yana egimli
turuncu cati, sirtindan asip inen CIFT gri destek borusu (sur_boru), tas tabelali + turuncu catili ahsap kapi binasi, disari acik iki yesil kanat.
Orijin = surun ekseni, zemin; on (-Y) = DISARISI. Parca genisligi 20.3 m (yari capi 800 m cemberde 248 dilim)."""
import kit
from binalar import *
W = 20.3
E, MAH, T, GE = 17.0, 21.8, 3.3, 5.7   # sacak kotu, mahya kotu, govde yari kalinligi, sacak ucu
AH, AHC, AHD, TUR, TURK = h('#bd8a5c'), h('#8a5d3c'), h('#5a3a26'), h('#e2772f'), h('#a04f22')
TASA, TASK, BORR, YESIL, YESILA, YAZI = h('#d6d1c3'), h('#8f8b80'), h('#c6c0b2'), h('#5f8a6a'), h('#83ab88'), h('#7a2f22')


def tahta(g, a, b, z0, z1, c, n, panel=2.9, alt=.74, ust=.66, ol=8.5):
    """dikey tahta kaplama: a -> b (x, y) arasi, panel panel ton farki; yikikta hucre hucre kirilir, arkasi da gorunur"""
    a, b, n = V((*a, 0)), V((*b, 0)), V(n); L = (b - a).length; k = max(1, round(L / ((3. if g.uzak else 1.5) if g.yikik else 99. if g.uzak else panel)))
    if g.yikik:
        m = max(1, round((z1 - z0) / (3. if g.uzak else 1.5))); Z = [z0 + (z1 - z0) * j / m for j in range(m + 1)]
    else:
        Z = [z0, z1] if g.uzak or z1 - z0 < 3 else [z0, z0 + 1.6, z1 - 1.5, z1]
    f = lambda z: alt + (1 - alt) * min(1, (z - z0) / 1.6) if z < (z0 + z1) / 2 else ust + (1 - ust) * min(1, (z1 - z) / 1.5)
    for i in range(k):
        p, q = a.lerp(b, i / k), a.lerp(b, (i + 1) / k); s = g.r.uniform(.92, 1.08); u = g.r.random(); w = L / k / ol
        for z, y in zip(Z, Z[1:]):
            o = (p + q) / 2
            if not g.kal(o.x, o.y, (z + y) / 2):
                continue
            oy = [g.r.uniform(-.35, .35) if g.yikik and not g.uzak and not g.kal(o.x, o.y, y + 1.4) else 0 for _ in range(2)]
            Q = [p + V((0, 0, z)), q + V((0, 0, z)), q + V((0, 0, y + oy[0])), p + V((0, 0, y + oy[1]))]; uv = [(u, z / ol), (u + w, z / ol), (u + w, y / ol), (u, y / ol)]
            r = [kat_renk(c, s * f(e.z) * g.is_(*e)) for e in Q]; g.yuz(Q, CATI, uv, r, n)
            if g.yikik:
                g.yuz([e - n * .3 for e in Q], CATI, uv, [kat_renk(e, .55) for e in r], -n)


def cati(g, x0, x1, ye, ze, zr, c=TUR, kat=3, altta=True, y0=0.):
    """x boyunca mahyali iki yana egimli ahsap cati: ust uste binen tahta siralari, her panel kendi tonunda"""
    n = max(1, round((x1 - x0) / (3.2 if g.yikik else 99. if g.uzak else 2.9))); kat = (2 if g.yikik else 1) if g.uzak else kat; eg = math.hypot(ye, zr - ze); up = V((0, 0, 1))
    for s in (-1, 1):
        f = lambda x, t, y=0.: V((x, y0 + s * ye * (1 - t), ze + (zr - ze) * t + y)); no = V((0, s * (zr - ze), ye))
        for j in range(kat):
            for i in range(n):
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; t0, t1 = j / kat, (j + 1) / kat; o = f((a + b) / 2, (t0 + t1) / 2)
                if not g.kal(*o) or (g.yikik and g.r.random() < .1):
                    continue
                e = 0 if g.uzak else g.r.uniform(.2, .34); d = -(.05 if j else 0) - (0 if g.uzak else g.r.uniform(0, .035)); u = g.r.random(); r = g.r.uniform(.88, 1.1) * g.is_(*o)
                Q = [f(a, t0 + d, e), f(b, t0 + d, e), f(b, t1, .04), f(a, t1, .04)]; w = (b - a) / 7.; hh = eg / kat / 7.
                g.yuz(Q, CATI, [(u, 0), (u + w, 0), (u + w, hh), (u, hh)], [kat_renk(c, r * q) for q in (1.08, 1.08, .8, .8)], no)
                A = [q - up * (.34 if j == 0 else .26) for q in Q]; g.yuz([A[0], A[1], Q[1], Q[0]], PARCA, g.at(AHSAP, 0, 0, 1, .2), kat_renk(TURK, r * .75), V((0, s, 0)))
                if altta and (j == 0 or g.yikik):
                    g.yuz(A, PARCA, g.at(AHSAP), kat_renk(AHD, .7), -no)
    m = max(1, round((x1 - x0) / 5))
    for i in range(1 if g.uzak and not g.yikik else m):   # mahya kapagi
        k = 1 if g.uzak and not g.yikik else m; a, b = x0 + (x1 - x0) * i / k, x0 + (x1 - x0) * (i + 1) / k
        if g.kal((a + b) / 2, y0, zr):
            g.kutu(((a + b) / 2, y0, zr + .2), (b - a - (0 if g.uzak else .05), .95, .4), PARCA, kat_renk(TURK, g.r.uniform(.92, 1.08)), AHSAP)


def govde(g, x0, x1):
    w, x = x1 - x0, (x0 + x1) / 2; a, b = x0 - .07, x1 + .07; n = max(1, round(w / 5.07))
    for s in (-1, 1):
        duvar(g, [(a, s * (T + .35)), (b, s * (T + .35)), (b, s * (T + .35) - s * .1), (a, s * (T + .35) - s * .1)][::1 if s < 0 else -1], -3, .9, TASK, m=BETON, alt=.8, ust=1, t=.02) if not g.uzak else None
        if not g.yikik:
            g.duz([(a, s * T, .9), (b, s * T, .9), (b, s * (T + .35), .9), (a, s * (T + .35), .9)], BETON, TASK, (0, 0, 1))
        tahta(g, (a, s * T), (b, s * T), -3 if g.uzak else .6, E, AH, (0, s, 0))
        for i in range(n + 1):   # pano dikisi: koyu citalar
            px = min(max(x0 + w * i / n, x0 + .1), x1 - .1)
            if not g.uzak and g.kal(px, s * T, 8):
                g.kutu((px, s * (T + .05), E / 2 + .3), (.17, .16, E - .8), PARCA, AHD, AHSAP)
        for i in range(n):
            px = x0 + w * (i + .5) / n
            if g.kal(px, s * T, E - .8) and not g.uzak:
                g.kutu((px, s * (T + .1), E - .55), (w / n, .3, .55), PARCA, AHC, AHSAP)
        for i in range(0 if g.uzak else round(w / 1.7)):   # mertekler
            px = x0 + w * (i + .5) / round(w / 1.7)
            if g.kal(px, s * 4.4, E - .2):
                g.kutu((px, s * 4.45, E - .32), (.2, 2.3, .24), PARCA, AHD, AHSAP)
    cati(g, a, b, GE, E - .5, MAH)


def egri(P, m=5):   # Catmull-Rom
    P = [V(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        o += [.5 * (b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) for t in (j / m for j in range(m))]
    return o + [P[-1]]


def hortum(g, P, r, c, n, x0=(1, 0, 0)):   # y-z duzleminde kivrilan boru: kesit hep ayni eksene bagli (burulma yok)
    u = V(x0); H = []
    for i, p in enumerate(P):
        v = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized().cross(u).normalized(); H.append([p + (u * math.cos(q * 2 * math.pi / n) + v * math.sin(q * 2 * math.pi / n)) * r for q in range(n)])
    L = 0
    for i in range(len(P) - 1):
        o = (P[i] + P[i + 1]) / 2; d = (P[i + 1] - P[i]).length
        for q in range(n) if g.kal(*o) else ():
            e = (q + 1) % n; Q = [H[i][q], H[i][e], H[i + 1][e], H[i + 1][q]]; k = 6.6 * r / kit.OLC[BETON]
            g.yuz(Q, BETON, [(q / n * k + g.ou, L / 6), ((q + 1) / n * k + g.ou, L / 6), ((q + 1) / n * k + g.ou, (L + d) / 6), (q / n * k + g.ou, (L + d) / 6)], kat_renk(c, .9 + .1 * math.sin(q * 5.1 + i * 1.7)), sum(Q, V((0, 0, 0))) / 4 - o)
        L += d


def destek(g, x):   # surun ustunden asan cift gri boru: yerden cikar, sacagi asar, sirttan gecip iceride yere iner
    yr = [(5.1, -3), (5.15, 5), (5.4, 11.5), (6.75, 15.4), (6.55, 18.3), (4.7, 20.6), (2.3, 22.9), (0, 23.6)]
    for q in (-1.45, 1.45):
        P = egri([(x + q, -y, z) for y, z in yr] + [(x + q, y, z) for y, z in yr[-2::-1]], 2 if g.uzak else 4); hortum(g, P, 1.05, kat_renk(BORR, g.r.uniform(.94, 1.04)), 8 if g.uzak else 14)
        if g.uzak:
            continue
        L = 0
        for a, b in zip(P, P[1:]):   # ek yeri bilezikleri + koyu catlaklar
            L += (b - a).length; o = (a + b) / 2; d = (b - a).normalized()
            if not g.kal(*o):
                continue
            if L > 2.6:
                L = 0; hortum(g, [o - d * .16, o + d * .16], 1.13, kat_renk(BORR, .82), 14)
            for _ in range(2):
                u = V((1, 0, 0)); v = d.cross(u).normalized(); t = g.r.uniform(0, 6.28); e = g.r.uniform(.25, .6); w = g.r.uniform(.05, .1); z = g.r.uniform(-.5, .5)
                k = lambda aci, y: o + d * (z + y) + (u * math.cos(aci) + v * math.sin(aci)) * 1.075
                g.yuz([k(t - e, -w), k(t + e, -w * .2), k(t + e, w * .2), k(t - e, w)], PARCA, g.at(DUZ), kat_renk(AHD, .8), k(t, 0) - o)
    for s in (-1, 1):
        if g.kal(x, s * 5.1, 1):
            g.kutu((x, s * 5.1, .1), (5.6, 3., 1.9), BETON, TASK)


@bina('sur_duz', 21, 10, (0, 0), 1.2, 31)
def _(g):
    govde(g, -W / 2, W / 2)


@bina('sur_boru', 24, 5, (0, 0), 1.2, 35)
def _(g):
    destek(g, 0)


@bina('sur_kule', 33, 9, (0, 0), .8, 32)
def _(g):
    B_ = 5.6; K = lambda q: [(-q, -q), (q, -q), (q, q), (-q, q)]
    duvar(g, K(B_ + .4), -3, 1.3, TASK, m=BETON, alt=.82, ust=.97); doseme(g, K(B_ + .4), 1.3, TASK)
    for i, (a, b) in enumerate(zip(K(B_), K(B_)[1:] + K(B_)[:1])):
        n = ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[i]; tahta(g, a, b, .9, 25, AH, n)
        for z in (9.2, 17.4, 24.4):
            c = V((*a, 0)).lerp(V((*b, 0)), .5)
            if g.kal(c.x, c.y, z):
                g.kutu((c.x, c.y, z), (2 * B_ + .5, .4, .55) if n[1] else (.4, 2 * B_ + .5, .55), PARCA, AHC, AHSAP)
    for x, y in K(B_):
        if g.kal(x, y, 12):
            g.kutu((x, y, 12.8), (.8, .8, 24.4), PARCA, AHD, AHSAP)
    doseme(g, K(7.3), 25.3, AHC, m=CATI)
    if not g.uzak:
        for x, y, w, d in ((0, -7.1, 14.4, .16), (0, 7.1, 14.4, .16), (-7.1, 0, .16, 14.4), (7.1, 0, .16, 14.4)):
            if g.kal(x, y, 26):
                for z in (25.85, 26.5):
                    g.kutu((x, y, z), (w, d, .16), PARCA, AHC, AHSAP)
        for i in range(-3, 4):
            for x, y in ((i * 2.35, -7.1), (i * 2.35, 7.1), (-7.1, i * 2.35), (7.1, i * 2.35)):
                if g.kal(x, y, 26):
                    g.kutu((x, y, 25.95), (.2, .2, 1.3), PARCA, AHD, AHSAP)
    P = K(4.4); duvar(g, P, 25.3, 30, KREM, cerceve(P, 2, 1.7, 1.8, 26.9), alt=.9, ust=.85)
    for x, y in K(4.45) + K(6.7):
        if g.kal(x, y, 27.5):
            g.kutu((x, y, 27.6), (.4, .4, 4.8), PARCA, AHD, AHSAP)
    kirma(g, 13.4, 13.4, 30.2, 5.4, TUR, 1.5, 0, -6.7)
    for s in (-1, 1):
        fener(g, s * 5.4, -7.0, 28.2, .42)


def firca(g, k, P, ge, c, m=6):   # fircayla cizilmis tek vurus: k(x, z) -> yuzey noktasi; ge = genislik dizisi
    Q = egri([(x, 0, z) for x, z in P], m); N = len(Q) - 1; al = []
    for i, q in enumerate(Q):
        d = (Q[min(i + 1, N)] - Q[max(i - 1, 0)]).normalized(); t = i / N * (len(ge) - 1); j = min(int(t), len(ge) - 2); w = ge[j] + (ge[j + 1] - ge[j]) * (t - j); y = V((-d.z, 0, d.x)) * w
        al.append((q + y, q - y))
    for (a, b), (e, d) in zip(al, al[1:]):
        R = [k(p.x, p.z) for p in (b, d, e, a)]; g.yuz(R, PARCA, g.at(DUZ), c, k.n)


class Duzlem:   # yazi duzlemi: o + ux * x + z
    def __init__(s, o, ux, n, b):
        s.o, s.ux, s.n, s.b = V(o), V(ux), V(n), b

    def __call__(s, x, z):
        return s.o + s.ux * x * s.b + V((0, 0, z * s.b))


_YZ = {}


def kanji(g, k, met, x, boy, c):
    if met not in _YZ:
        cu = bpy.data.curves.new('y', 'FONT'); cu.body = met; cu.font = bpy.data.fonts.load('C:/Windows/Fonts/YuGothB.ttc'); cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        o = bpy.data.objects.new('y', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.calc_loop_triangles(); _YZ[met] = [[tuple(me.vertices[i].co) for i in t.vertices] for t in me.loop_triangles]; bpy.data.objects.remove(o)
    for t in _YZ[met]:
        g.yuz([k(x + q[0] * boy, q[1] * boy) for q in t], PARCA, g.at(DUZ)[:3], c, k.n)


def yaprak(g, k, c):   # koy armasi: yaprak govdesi, icinde helezon, solda sap ucu
    e = [.13, .17, .16, .15, .12]
    firca(g, k, [(-1.45, -1.0), (-.55, -1.02), (.3, -.92), (.92, -.42), (1.08, .22), (1.5, 1.12)], e, c)
    firca(g, k, [(1.5, 1.12), (.62, .92), (-.1, 1.0), (-.78, .62), (-1.0, -.05), (-.82, -.6), (-1.45, -1.0)], e, c)
    firca(g, k, [(.98 * math.cos(a) * r + .02, .95 * math.sin(a) * r) for a, r in ((6.1 - i * .62, .66 - i * .044) for i in range(14))], [.11, .13, .12, .1], c, 3)


def basamak(g, y0, yon, A, zt, k=1.):
    """esigin onunde yarim yuvarlak kademeler (ref refs/konoha/kapi_basamak_kullanici_20261225.png): isinsal ahsap esik, iki sira tas halka,
    yanlarda cignenmis toprak dilimi. yon: -1 disari, 1 koy ici; k: derinlik carpani. Yer seviyesine iner, toprak yolla cim seridi birakmaz"""
    if g.yikik:
        return
    n = 12 if g.uzak else 36; TS = h('#a9b0b0'); TP = h('#b98f5e')
    HL = [(A - .2, .0, zt, None), (A + .1, 2.7 * k, zt, 'ahsap'), (A + 3.1, 5.6 * k, zt - .10, 'tas'), (A + 6.0, 8.6 * k, zt - .22, 'tas'), (A + 8.6, 10.9 * k, zt - .34, 'toprak')]
    f = lambda j, i, z: V((HL[j][0] * math.cos(math.pi * i / n), y0 + yon * HL[j][1] * math.sin(math.pi * i / n), z))
    for j in range(1, 5):
        z = HL[j][2]; tur = HL[j][3]; kal = .05 if tur == 'toprak' else .13
        for i in range(n):
            P = [f(j - 1, i, z), f(j - 1, i + 1, z), f(j, i + 1, z), f(j, i, z)]; r = g.r.uniform(.93, 1.05)
            if tur == 'ahsap':
                P[0], P[1] = V((P[3].x * .02 + HL[0][0] * (1 - 2 * i / n), y0, z)), V((HL[0][0] * (1 - 2 * (i + 1) / n), y0, z)); u = (i % 6) / 6; g.yuz(P, PARCA, [g.at(AHSAP, u + .01, 0, u + .155, 1)[q] for q in (0, 1, 2, 3)], kat_renk(h('#a9683a'), r), (0, 0, 1))
            elif tur == 'tas':   # her iki dilim bir tas: arada koyu derz
                c = kat_renk(TS, (.92, 1.0, 1.05)[(i // 3 + j) % 3]); d = .06 if i % 3 == 0 and not g.uzak else 0.
                if d:
                    q0, q1 = P[0].lerp(P[1], d), P[3].lerp(P[2], d); g.duz([P[0], q0, q1, P[3]], BETON, kat_renk(TS, .55), (0, 0, 1)); P = [q0, P[1], P[2], q1]
                g.duz(P, BETON, c, (0, 0, 1))
            else:
                g.duz(P, BETON, [kat_renk(TP, 1.0), kat_renk(TP, 1.0), kat_renk(TP, .94), kat_renk(TP, .94)], (0, 0, 1))
            Q = [f(j, i, z), f(j, i + 1, z), f(j, i + 1, z - (kal if j < 4 else .9)), f(j, i, z - (kal if j < 4 else .9))]; o = (Q[0] + Q[1]) / 2 - V((0, y0, z))
            g.duz(Q, BETON, kat_renk({'ahsap': h('#6d4428'), 'tas': TS, 'toprak': TP}[tur], .72), o)


@bina('sur_kapi', 30, 20, (0, 0), 2.6, 33)
def _(g):
    A, GY = 8.6, 5.8   # acikligin yari eni, kapi binasinin yari derinligi
    for s in (-1, 1):
        govde(g, *sorted((s * (A + 2.2), s * 22.3))); destek(g, s * 19.2); P = dik(2.8, 2 * GY, -GY, s * (A + 1.4)); D = AHC
        duvar(g, otele(P, .3), -3, 1.1, TASK, m=BETON, alt=.82, ust=.97); doseme(g, otele(P, .3), 1.1, TASK)
        for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
            tahta(g, a, b, .8, 16.4, kat_renk(D, .8 if i in (1, 3) else 1), ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[i], ust=.8)
        for y in (-GY, 0, GY):
            if g.kal(s * A, y, 8):
                g.kutu((s * (A + .1), y, 7.7), (.5, .7, 15.4), PARCA, AHD, AHSAP)
        # disari acik yesil kanat: tahtalar, uc kusak, cerceve, firca yazisi (solda あ, sagda ん)
        a = math.radians(30); d = V((s * math.cos(a), -math.sin(a), 0)); n = V((-s * math.sin(a) * -1 * -1, -math.cos(a), 0)); o = V((s * (A + .1), -GY - .35, 0)); G, Y = 8.2, 14.4; k = lambda u, e, z: o + d * u + n * e + V((0, 0, z))
        if not g.kal(o.x, o.y, 9):
            continue
        for sg, e in ((1, .22), (-1, -.22)):
            for i in range(1 if g.uzak else 6):
                q = 1 if g.uzak else 6; u0, u1 = G * i / q, G * (i + 1) / q; b = g.r.random(); r = g.r.uniform(.9, 1.08)
                g.yuz([k(u0, e, .35), k(u1, e, .35), k(u1, e, Y), k(u0, e, Y)], CATI, [(b, 0), (b + (u1 - u0) / 6, 0), (b + (u1 - u0) / 6, 2.3), (b, 2.3)], [kat_renk(YESIL, r * q_) for q_ in (.8, .8, 1.04, 1.04)], n * sg)
        M = Matrix((d, n * -1, V((0, 0, 1)))).transposed()
        for u, z, w, b in ((G / 2, .7, G + .1, .7), (G / 2, 5.2, G, .55), (G / 2, 9.9, G, .55), (G / 2, Y, G + .1, .7), (.25, Y / 2 + .2, .5, Y), (G - .2, Y / 2 + .2, .5, Y)):
            g.kutu(k(u, 0, z), (w, .72, b), PARCA, YESILA, AHSAP, M)
        for z in (2.2, 12.6) if not g.uzak else ():
            g.boru([k(-.1, 0, z - .7), k(-.1, 0, z + .7)], .3, h('#4c4a48'), 8)
        f = Duzlem(k(G / 2, .39, 7.5), d * s, n, 4.5)
        if not g.uzak:
            if s > 0:
                firca(g, f, [(.12, 1.0), (-.12, .35), (-.42, -.38), (-.62, -.98), (-.4, -.42), (-.12, -.02), (.12, .02), (.2, -.32), (.24, -.78), (.46, -.92), (.68, -.6), (.8, -.2)], [.1, .13, .12, .06, .09, .12, .13, .12, .08, .03], YAZI)
            else:
                firca(g, f, [(-.62, .58), (0, .62), (.6, .74)], [.1, .085, .12], YAZI); firca(g, f, [(-.1, 1.0), (-.12, .4), (-.08, -.25), (.06, -.72)], [.12, .1, .09, .04], YAZI)
                firca(g, f, [(.36, .42), (.18, -.08), (-.2, -.56), (-.52, -.7), (-.68, -.42), (-.46, -.04), (.04, .16), (.48, .06), (.7, -.28), (.54, -.68), (.12, -.98)], [.1, .09, .08, .1, .1, .09, .1, .12, .12, .1, .03], YAZI)
        fener(g, s * (A - 1.1), -GY - 1.0, 12.9, .8)
        if not g.uzak and g.kal(s * (A - 1.1), -GY - .5, 14):
            g.kutu((s * (A - 1.1), -GY - .4, 15.0), (.24, 1.6, .24), PARCA, AHD, AHSAP)
    for i in range(6):   # lento + gecit tavani: parca parca (yikilinca kirik kalir)
        x = (i - 2.5) * (2 * A + 5.6) / 6
        if g.kal(x, 0, 16):
            g.kutu((x, 0, 15.9), ((2 * A + 5.6) / 6, 2 * GY + .5, 1.5), PARCA, AHD, AHSAP)
    HX = A + 3.4; P = dik(2 * HX, 2 * GY, -GY)
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        tahta(g, a, b, 16.6, 24.8, AH, ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[i], alt=.85)
    for x in (-HX, -HX / 3, HX / 3, HX):
        for s in (-1, 1):
            if g.kal(x, s * GY, 21) and not g.uzak:
                g.kutu((x, s * (GY + .06), 20.8), (.45, .3, 8), PARCA, AHD, AHSAP)
    cati(g, -HX - 1.9, HX + 1.9, GY + 2.6, 23.7, 30.6, kat=4)
    for s in (-1, 1):   # alin ucgeni
        if g.kal(s * HX, 0, 27):
            g.yuz([(s * HX, -GY, 24.8), (s * HX, GY, 24.8), (s * HX, 0, 30.2)], CATI, [(0, 0), (1.3, 0), (.65, .6)], kat_renk(AH, .85), (s, 0, 0))
    if not g.uzak:   # sacak mertekleri + sirtta alcak korkuluk
        for i in range(14):
            x = (i - 6.5) * (2 * HX + 2.4) / 14
            for s in (-1, 1):
                if g.kal(x, s * 7, 23):
                    g.kutu((x, s * 7.0, 23.35), (.26, 2.6, .28), PARCA, AHD, AHSAP)
        for i in range(-6, 7):
            if g.kal(i * 1.9, 0, 30):
                g.kutu((i * 1.9, 0, 31.4), (.14, .14, 1.5), PARCA, h('#7d8a86'), BOYA); g.kutu((i * 1.9 + .95, 0, 31.5), (1.9, .1, .1), PARCA, h('#7d8a86'), BOYA) if i < 6 else None; g.kutu((i * 1.9 + .95, 0, 32.0), (1.9, .12, .12), PARCA, h('#7d8a86'), BOYA) if i < 6 else None
    # tas tabela: ortada yay basli genis levha, iki ucta kulak; kenari oyuk cizgi
    if not g.yikik or any(g.kal(x_, -GY - .4, 19) for x_ in (-9, 0, 9)):
        def ust(x):
            x = abs(x); return 21.3 + .55 * math.cos(x / 7.9 * math.pi / 2) if x < 7.9 else 19.3 + math.sqrt(max(0, 1.75 ** 2 - (x - 9.65) ** 2)) * .95 if x < 11.4 else 19.3
        X = [i * .95 - 11.4 for i in range(25)] if not g.uzak else [-11.4, -7.95, -7.9, 0, 7.9, 7.95, 11.4]; X = sorted(set(X) | {-7.95, -7.85, 7.85, 7.95}); y0, y1 = -GY - .75, -GY + .1
        for a, b in zip(X, X[1:]):
            if not g.kal((a + b) / 2, -GY - .4, 19):
                continue
            r = [kat_renk(TASA, q) for q in (.84, .84, 1.02, 1.02)]; g.duz([(a, y0, 16.9), (b, y0, 16.9), (b, y0, ust(b)), (a, y0, ust(a))], BETON, TASA, (0, -1, 0))
            g.duz([(a, y0, ust(a)), (b, y0, ust(b)), (b, y1, ust(b)), (a, y1, ust(a))], BETON, kat_renk(TASA, 1.05), (0, 0, 1)); g.duz([(a, y0, 16.9), (b, y0, 16.9), (b, y1, 16.9), (a, y1, 16.9)], BETON, kat_renk(TASA, .55), (0, 0, -1))
        for s in [s for s in (-1, 1) if g.kal(s * 11, -GY - .4, 19)]:
            g.duz([(s * 11.4, y0, 16.9), (s * 11.4, y1, 16.9), (s * 11.4, y1, 19.3), (s * 11.4, y0, 19.3)], BETON, kat_renk(TASA, .8), (s, 0, 0))
        if not g.uzak and not g.yikik:
            K = Duzlem((0, y0 - .03, 0), (1, 0, 0), (0, -1, 0), 1.); oy = kat_renk(TASK, .8)
            firca(g, K, [(x, ust(x) - .38) for x in (-7.3, -5.5, -3.6, -1.8, 0, 1.8, 3.6, 5.5, 7.3)], [.06, .06], oy, 3)
            for P_ in ([(-7.3, 17.25), (7.3, 17.25)], [(-7.3, 17.25), (-7.3, 21.0)], [(7.3, 17.25), (7.3, 21.0)]) + tuple([(s * 9.65 + 1.3 * math.cos(t), 19.2 + 1.3 * math.sin(t)) for t in (i * math.pi / 8 for i in range(9))] for s in (-1, 1)) + tuple([(s * 9.65 + q * 1.3, 17.25), (s * 9.65 + q * 1.3, 19.2)] for s in (-1, 1) for q in (-1, 1)):
                firca(g, K, P_, [.06, .06], oy, 2)
            for s in (-1, 1):
                kanji(g, Duzlem((s * 4.9, y0 - .05, 19.2), (1, 0, 0), (0, -1, 0), 1.), '忍', 0, 3.3, YAZI)
            yaprak(g, Duzlem((0, y0 - .05, 19.35), (1, 0, 0), (0, -1, 0), 1.45), YAZI)
    if not g.yikik:
        g.duz([(-A, -GY - .6, .34), (A, -GY - .6, .34), (A, GY + .6, .34), (-A, GY + .6, .34)], CATI, AHC, (0, 0, 1)); g.kutu((0, 0, .1), (2 * A, 2 * GY + 1.2, .46), PARCA, AHD, AHSAP, bos=(4, 5))
    basamak(g, -GY - .6, -1, A, .34); basamak(g, GY + .6, 1, A, .34, .62)


@bina('sur_nehir', 22, 16, (0, 0), .4, 34)
def _(g):   # nehir kapisi: 30 m acikliktan akan su; tas kemer, ustu ayni ahsap govde + cati
    A, R0, RY = 15.4, 4.2, 9.2
    for s in (-1, 1):
        govde(g, *sorted((s * A, s * 21.5))); P = dik(4.6, 2 * T + 3, -T - 1.5, s * (A + 2.3)); duvar(g, P, -9, 13.6, TASA, m=BETON, alt=.72, ust=.95); doseme(g, P, 13.6, TASA)
    n = 16
    for i in range(n):
        a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; p, q = [V((A * math.cos(a), 0, R0 + RY * math.sin(a))) for a in (a0, a1)]; o = (p + q) / 2
        if not g.kal(o.x, 0, o.z):
            continue
        for s in (-1, 1):
            u = g.r.random(); y = s * T; Q = [(p.x, y, p.z), (q.x, y, q.z), (q.x, y, E), (p.x, y, E)]; g.yuz(Q, CATI, [(u + e[0] / 8.5, e[2] / 8.5) for e in Q], [kat_renk(AH, e) for e in (.9, .9, .66, .66)], (0, s, 0))
            e = (o - V((0, 0, R0))).normalized(); r = [V((e_.x, s * (T + .3), e_.z)) for e_ in (p, q)]; d = [V((v.x, 0, v.z - R0)).normalized() * 1.7 for v in (p, q)]
            g.duz([r[0], r[1], r[1] + d[1], r[0] + d[0]], BETON, kat_renk(TASA, 1.04 if i % 2 else .88), (0, s, 0)); g.duz([r[0] + d[0], r[1] + d[1], r[1] + d[1] - V((0, s * .4, 0)), r[0] + d[0] - V((0, s * .4, 0))], BETON, TASA, e)
        g.duz([(p.x, -T - .3, p.z), (p.x, T + .3, p.z), (q.x, T + .3, q.z), (q.x, -T - .3, q.z)], BETON, kat_renk(TASK, .6), (-p.x - q.x, 0, -1))
    for s in (-1, 1) if not g.uzak else ():
        for i in range(6):
            x = (i - 2.5) * 2 * A / 6
            if g.kal(x, 0, 16):
                g.kutu((x, s * (T + .1), E - .55), (2 * A / 6, .3, .55), PARCA, AHC, AHSAP)
    cati(g, -A, A, GE, E - .5, MAH)
    for i in range(0 if g.uzak else 11):   # kaldirilmis demir izgara
        x = -10 + i * 2; z0 = R0 + RY * math.sqrt(1 - (x / A) ** 2) - 1.6; g.kutu((x, 0, (z0 + 15) / 2), (.24, .24, 15 - z0), PARCA, h('#4c4a48'), METAL)
