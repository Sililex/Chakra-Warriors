"""Bes Kage zirvesi salonlari (2026-12-25). Kapi esigi (0,0,0), derinlik +Y. Oda TEK ag, binalarla ayni 4 malzeme.
Demir Ulkesi (tetsu): 26 x 24 x 8, ref refs/kage_summit/Five_Kage_Summit.png (anime 197): los tas salon, ortasi bos halka masa, icinde generalin
yarim ay kursusu, yerde aydinlik daire, arkada girdap kabartmali yuksek panolar. Koylerin kendi salonu: 20 x 19 x 6.4, besgen masa
(ref Anime_Kage_Summit.png), her koyun mimarisi ayri. Oyun noktalari interiors.gd summit_seat: tetsu merkez (0, 12.48) r 5.7, koy merkez (0, 10.45) r 4.9.
'sapka_<koy>' ayri nesne: oyun yalniz salonda oturan Kage'nin kasasini gosterir."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import esya as e
import sur
from sur import firca, Duzlem, kanji
from ic_ev import ab, yazma
SIRA = ('konoha', 'kiri', 'kumo', 'iwa', 'suna')
DEMIR_ACI = (180., 112., 248., 52., 308.)
SAPKA = dict(konoha=('#b8322a', '火'), kiri=('#2d5f9c', '水'), kumo=('#d8b13a', '雷'), iwa=('#8a5a38', '土'), suna=('#3f7f58', '風'))
FILD, SIYAH, ALTIN = h('#efe8d8'), h('#1e1d22'), h('#c9a24a')
sn, cs = math.sin, math.cos


def yer(c, r, a):   # a: oyundaki aci (0 = arka, pi = kapi yani)
    return V((sn(a) * r, c + cs(a) * r, 0))


def kasa(koy, o, a):   # masadaki Kage kasasi: altinda katli bez, sekiz dilim koni, onde renkli dilim + isaret; a: Kage'nin acisi (on yuz ortaya bakar)
    g = Ag(3); renk, kj = SAPKA[koy]; renk = h(renk); D = Matrix.Rotation(-a, 3, 'Z'); o = V(o)
    g.kutu(o + V((0, 0, .012)), (.86, .66, .024), PARCA, h('#d9d2c2'), BEZ, D); g.kutu(o + D @ V((.03, .02, .034)), (.74, .56, .02), PARCA, FILD, BEZ, D)
    n = 24; r, b = .40, .23; z0 = .06; T = o + V((0, 0, z0 + b)); P = lambda q, k: o + D @ V((sn(q) * r * k, cs(q) * r * k * .92, z0 + b * max(0., 1 - k) ** 1.15))
    for i in range(n):
        q0, q1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; m = (q0 + q1) / 2; on = cs(m) < -.55   # yerel -Y = ortaya bakan yuz
        for k0, k1 in ((1., .72), (.72, .4), (.4, .02)):
            c = renk if on else FILD; N = D @ V((sn(m), cs(m), 1.2)); g.yuz([P(q0, k0), P(q1, k0), P(q1, k1), P(q0, k1)], PARCA, g.at(BEZ, i / n, 0, (i + 1) / n, 1), [kat_renk(c, .86 + .14 * (1 - k0)), kat_renk(c, .86 + .14 * (1 - k0)), c, c], N)
        g.yuz([P(q0, 1.), P(q1, 1.), o + D @ V((sn(q1) * r * .97, cs(q1) * r * .89, z0 - .022)), o + D @ V((sn(q0) * r * .97, cs(q0) * r * .89, z0 - .022))], PARCA, g.at(DUZ), kat_renk(renk if on else h('#b9ad95'), .8), D @ V((sn(m), cs(m), 0)))
    g.boru([T - V((0, 0, .012)), T + V((0, 0, .02))], .022, renk, 8, DUZ, PARCA, .008, True)
    uz = lambda x, z: P(math.pi - x * 1.15 / max(.35, 1. - (.42 + z)) * .62, 1. - (.42 + z)) + D @ V((0, -.006, .012))   # koni yuzeyine sarilan yazi

    class K:
        n = D @ V((0, -1, 1.2))

        def __call__(s, x, z): return uz(x, z)
    kanji(g, K(), kj, 0, .30, FILD) if kj else None
    g2 = g; return g2


def _yazi_dik(g, met, o, ux, n, boy, c):
    kanji(g, Duzlem(o, ux, n, 1.), met, 0, boy, c)


def koltuk(g, x, y, a, ah, bez, tur=0, k=1.):
    """yuksek arkalikli Kage koltugu; +Y yerel = arkalik yonu (masadan disari). oturak ustu .535"""
    D = Matrix.Rotation(-a, 3, 'Z'); o = V((x, y, 0)); K = lambda p, b, c, at=AHSAP, R=None: g.kutu(o + D @ V(p), b, PARCA, c, at, (D @ R) if R else D)
    K((0, 0, .455), (.70, .66, .07), ah); K((0, -.01, .512), (.60, .56, .046), bez, BEZ)
    for s in (-1, 1):
        K((s * .31, -.29, .22), (.07, .07, .44), kat_renk(ah, .8)); K((s * .31, .30, .22), (.075, .075, .44), kat_renk(ah, .8)); K((s * .31, 0, .14), (.04, .54, .05), kat_renk(ah, .75))
        K((s * .345, -.03, .74), (.065, .60, .05), kat_renk(ah, 1.1)); K((s * .345, -.28, .61), (.055, .055, .24), ah)   # kolcak
    E = Matrix.Rotation(.09, 3, 'X').transposed()   # hafif geriye yatik
    ub = (1.72, 1.86, 1.66, 1.78, 1.6)[tur % 5] * k
    for s in (-1, 1): K((s * .325, .36, .50 + (ub - .5) / 2), (.07, .075, ub - .44), ah, AHSAP, E)
    ek = .10 if tur in (1, 3) else 0.; K((0, .355, .50 + (ub - .56 + ek) / 2), (.60, .045, ub - .66 + ek), bez, BEZ, E)
    zt = V((0, .36, ub + .02))
    if tur == 0:   # duz ust baslik, iki yani kalkik
        K((0, .40, ub - .01), (.84, .09, .10), kat_renk(ah, 1.1), AHSAP, E); [K((s * .43, .405, ub + .045), (.09, .09, .07), kat_renk(ah, 1.1), AHSAP, E) for s in (-1, 1)]
    elif tur == 1:   # yuvarlak tepe
        P = [o + D @ V((.33 * cs(q * math.pi / 8), .40, ub - .06 + .24 * sn(q * math.pi / 8))) for q in range(9)]; g.boru(P, .045, kat_renk(ah, 1.1), 7, DUZ)
        for i in range(8):
            g.yuz([o + D @ V((0, .385, ub - .10)), P[i] - V((0, 0, .01)), P[i + 1] - V((0, 0, .01))], PARCA, g.at(BEZ)[:3], bez, D @ V((0, -1, 0))); g.yuz([o + D @ V((0, .415, ub - .10)), P[i], P[i + 1]], PARCA, g.at(BEZ)[:3], kat_renk(bez, .8), D @ V((0, 1, 0)))
    elif tur == 2:   # citali arkalik
        K((0, .39, ub), (.74, .07, .11), kat_renk(ah, 1.12), AHSAP, E); [K((q * .10, .325, .50 + (ub - .5) / 2), (.035, .03, ub - .62), ah, AHSAP, E) for q in (-2, -1, 0, 1, 2)]
    elif tur == 3:   # tas gibi kalin, kademeli
        K((0, .39, ub), (.66, .13, .16), kat_renk(ah, 1.05), AHSAP, E); K((0, .395, ub + .12), (.40, .12, .10), kat_renk(ah, 1.05), AHSAP, E)
    else:   # kavisli ince
        P = [o + D @ V((x_, .40 + .02 * abs(x_), ub + .10 * (1 - (x_ / .4) ** 2))) for x_ in (-.4, -.27, -.13, 0, .13, .27, .4)]; g.boru(P, .042, kat_renk(ah, 1.1), 7, DUZ); K((0, .39, ub - .01), (.66, .05, .08), ah, AHSAP, E)


def daire_yer(g, c, r0, r1, z, m, renk, n=64, dilim=None):
    """yatay halka / daire; dilim: her parcanin renk carpani"""
    for i in range(n):
        q0, q1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; f = lambda r, q: (sn(q) * r, c + cs(q) * r, z); R = kat_renk(renk, dilim(i) if dilim else 1.)
        P = [f(r1, q0), f(r1, q1), f(r0, q1), f(r0, q0)] if r0 > 0 else [f(r1, q0), f(r1, q1), f(0, 0)]
        g.duz(P, m, R, (0, 0, 1)) if m != PARCA else g.yuz(P, PARCA, g.at(DUZ)[:len(P)], R, (0, 0, 1))


def tas_doseme(g, W, D, z, c, en=1.6, boy=1.6, m=BETON, oy=.07, kac=None):
    nx, ny = round(W / en), round(D / boy); a, b = W / nx, D / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -W / 2 + i * a, j * b; f = .015
            if kac and kac(x0 + a / 2, y0 + b / 2): continue
            g.duz([(x0 + f, y0 + f, z), (x0 + a - f, y0 + f, z), (x0 + a - f, y0 + b - f, z), (x0 + f, y0 + b - f, z)], m, kat_renk(c, g.r.uniform(1 - oy, 1 + oy)), (0, 0, 1))
    g.duz([(-W / 2, 0, z - .012), (W / 2, 0, z - .012), (W / 2, D, z - .012), (-W / 2, D, z - .012)], m, kat_renk(c, .45), (0, 0, 1))


def tahta_doseme(g, W, D, c, en=.5, parca=5, oy=.12):
    for i in range(round(W / en)):
        kay = g.r.random(); L = D / parca
        for j in range(-1, parca):
            x0 = -W / 2 + i * en; y0, y1 = max(0, (j + kay) * L), min(D, (j + 1 + kay) * L)
            if y1 - y0 < .02: continue
            g.yuz([(x0, y0, 0), (x0 + en, y0, 0), (x0 + en, y1, 0), (x0, y1, 0)], PARCA, [g.at(AHSAP, .18, 0, .32, 1)[q] for q in (1, 2, 3, 0)], kat_renk(c, g.r.uniform(1 - oy, 1 + oy)), (0, 0, 1))


def sira_duvar(g, A, B_, n, H, c, m=BETON, bh=.8, bw=1.7, oy=.10, z0=0., bos=(), kab=.0):
    """orgu tas duvar (bloklar tek tek tonlu, ustu karanlik); bos: (a, z, en, boy) pencere"""
    A, B_ = V((*A, 0)), V((*B_, 0)); u = (B_ - A).normalized(); L = (B_ - A).length; n = V((*n, 0)); s = 0; z = z0
    while z < H - .01:
        zt = min(H, z + bh); a = -(s % 2) * bw * .5
        while a < L - .01:
            b0, b1 = max(0., a), min(L, a + bw)
            if b1 - b0 > .02:
                ks = [(b0, b1, z, zt)]
                for p in bos:   # pencereyle kesisen blok parcalara bolunur
                    x0, x1, q0, q1 = p[0] - p[2] / 2, p[0] + p[2] / 2, p[1], p[1] + p[3]; y_ = []
                    for (i0, i1, j0, j1) in ks:
                        if i1 <= x0 or i0 >= x1 or j1 <= q0 or j0 >= q1: y_.append((i0, i1, j0, j1)); continue
                        if i0 < x0: y_.append((i0, x0, j0, j1))
                        if i1 > x1: y_.append((x1, i1, j0, j1))
                        if j0 < q0: y_.append((max(i0, x0), min(i1, x1), j0, q0))
                        if j1 > q1: y_.append((max(i0, x0), min(i1, x1), q1, j1))
                    ks = y_
                t = g.r.uniform(1 - oy, 1 + oy); d = g.r.uniform(0, kab)
                for i0, i1, j0, j1 in ks:
                    f = .012; P = [A + u * i0 + n * d + V((0, 0, j0)), A + u * i1 + n * d + V((0, 0, j0)), A + u * i1 + n * d + V((0, 0, j1)), A + u * i0 + n * d + V((0, 0, j1))]
                    P = [P[0] + u * f + V((0, 0, f)), P[1] - u * f + V((0, 0, f)), P[2] - u * f - V((0, 0, f)), P[3] + u * f - V((0, 0, f))]; k = lambda q: t * (.72 + .28 * min(1, q / 1.4)) * (1 - .30 * max(0, q / H - .55) / .45)
                    g.duz(P, m, [kat_renk(c, k(q.z)) for q in P], n)
            a += bw
        z = zt; s += 1
    x_ = [0., L]
    for p in bos: x_ += [p[0] - p[2] / 2, p[0] + p[2] / 2]
    x_ = sorted(x_)
    for a, b in zip(x_, x_[1:]):   # derz zemini
        if b - a < .01: continue
        dl = [p for p in bos if abs((a + b) / 2 - p[0]) < p[2] / 2]; par = [(z0, H)]
        for p in dl: par = [(i, j) for i0, j0 in par for i, j in ((i0, p[1]), (p[1] + p[3], j0)) if j - i > .01]
        for i, j in par: g.duz([A + u * a - n * .012 + V((0, 0, i)), A + u * b - n * .012 + V((0, 0, i)), A + u * b - n * .012 + V((0, 0, j)), A + u * a - n * .012 + V((0, 0, j))], m, kat_renk(c, .42), n)


def pencere_ic(g, A, B_, n, p, isik, cer, nx=3, nz=5, der=.35):
    """derin yuvada isikli kagit / cam + cita; p: (a, z, en, boy)"""
    A, B_ = V((*A, 0)), V((*B_, 0)); u = (B_ - A).normalized(); n = V((*n, 0)); a, z, w, b = p; ang = math.atan2(u.y, u.x); f = lambda i, j, d: A + u * i + n * d + V((0, 0, j))
    yazma(g, [f(a - w / 2, z, -der), f(a + w / 2, z, -der), f(a + w / 2, z + b, -der), f(a - w / 2, z + b, -der)], DUZ, [kat_renk(isik, .86), kat_renk(isik, .86), kat_renk(isik, 1.08), kat_renk(isik, 1.08)], n)
    for s in (-1, 1):
        ab(g, f(a + s * (w / 2 + .03), z + b / 2, -der / 2 + .03), (.10, der + .1, b + .16), cer, ang); ab(g, f(a, z + b / 2 + s * (b / 2 + .03), -der / 2 + .03), (w + .16, der + .1, .10), cer, ang)
    for i in range(1, nx): ab(g, f(a - w / 2 + w * i / nx, z + b / 2, -der + .03), (.035, .04, b), cer, ang)
    for i in range(1, nz): ab(g, f(a, z + b * i / nz, -der + .03), (w, .04, .035), cer, ang)


def cift_kapi(g, ah, dem, w=2.2, b=3.0):   # giris: iki kanat, demir kusak, halka
    for s in (-1, 1):
        x = s * w / 4
        for i in range(4): g.kutu((x - w / 4 + w / 8 * (i + .5), .04, b / 2), (w / 8 - .012, .07, b), PARCA, kat_renk(ah, .92 + .06 * (i % 3)), AHSAP)
        for z in (.35, b * .5, b - .35): g.kutu((x, .085, z), (w / 2 - .05, .03, .12), PARCA, dem, METAL); [g.boru([(x + q * w * .16, .09, z), (x + q * w * .16, .12, z)], .022, kat_renk(dem, 1.4), 6, DUZ, PARCA, None, True) for q in (-1, 0, 1)]
        c = V((s * .16, .13, b * .42)); g.boru([c + V((.075 * cs(q * .5236), 0, .075 * sn(q * .5236))) for q in range(13)], .014, kat_renk(dem, 1.7), 6)
        ab(g, (s * (w / 2 + .13), .10, b / 2 + .1), (.26, .24, b + .2), kat_renk(ah, .62))
    ab(g, (0, .12, b + .16), (w + .9, .30, .32), kat_renk(ah, .62)); ab(g, (0, .12, .03), (w + .5, .3, .06), kat_renk(ah, .5))


def mangal(g, x, y, c, alev=True):   # uc ayakli demir ates canagi
    for q in range(3):
        a = q * 2.094 + .5; g.boru([(x + .34 * cs(a), y + .34 * sn(a), 0), (x + .20 * cs(a), y + .20 * sn(a), .55), (x + .27 * cs(a), y + .27 * sn(a), .98)], .028, c, 6)
    g.boru([(x, y, .62), (x, y, .74), (x, y, .90), (x, y, 1.0)], .16, c, 16, METAL, PARCA, .40); g.boru([(x + .40 * cs(q * .3927), y + .40 * sn(q * .3927), 1.0) for q in range(17)], .03, kat_renk(c, 1.3), 6)
    for q in range(16):   # kor
        a, r = g.r.uniform(0, 6.28), g.r.uniform(0, .27); s = g.r.uniform(.06, .11); g.kutu((x + r * cs(a), y + r * sn(a), .985 + g.r.uniform(0, .05)), (s, s * .8, s * .7), PARCA, (1.6, .62, .16) if q % 3 else h('#2a2320'), DUZ, Matrix.Rotation(a, 3, 'Z'))


def girdap(g, x, y, z, r, c, n=(0, -1, 0), s=1):   # duvar kabartmasi: halka + iceri sarilan iki kol
    P = lambda q, k: V((x + s * k * r * cs(q), y, z + k * r * sn(q)))
    g.boru([P(q * math.pi / 20, 1.) for q in range(41)], .085, c, 7, DUZ); g.boru([P(q * math.pi / 16, .86) for q in range(33)], .035, kat_renk(c, .85), 6, DUZ)
    for f in (0., math.pi): g.boru([P(f + q * .30, .80 - q * .048) for q in range(16)], .075, c, 7, DUZ, PARCA, .02)


# ================================================================ Demir Ulkesi
def tetsu():
    W, D, H, c, R = 26., 24., 8., 24. * .52, 4.6; g = Ag(41); TAS_, KY = h('#5a5d66'), h('#3d3f49'); AG, AGK = h('#a9794a'), h('#6d4a2e'); BZ = h('#2d3b38'); PN = h('#4a4058')
    tas_doseme(g, W, D, 0, h('#555862'), 1.625, 1.6, kac=lambda x, y: math.hypot(x, y - c) < 2.2)
    for r in (7.75, 8.15): g.boru([(sn(q * math.pi / 32) * r, c + cs(q * math.pi / 32) * r, .0) for q in range(65)], .035, h('#34363f'), 4, DUZ)   # masayi cevreleyen iki yiv
    daire_yer(g, c, 0, 3.55, .012, PARCA, h('#d9d5dd'), 48, lambda i: 1. - .05 * ((i // 4) % 2)); daire_yer(g, c, 3.55, 3.75, .016, PARCA, h('#7a6a8c'), 64); daire_yer(g, c, 1.15, 1.22, .016, PARCA, h('#a79db4'), 48)
    # halka masa: disa bombeli govde, yuvarlak kenarli tabla; arkada (generalin onu) acik
    N, ac = 60, .46; q_ = [math.pi * 2 * i / N for i in range(N + 1)]; q_ = [ac + (2 * math.pi - 2 * ac) * i / N for i in range(N + 1)]
    pr = [(R - .50, 0.), (R - .50, .10), (R - .46, .12), (R - .46, .68), (R - .62, .715), (R - .645, .75), (R - .62, .785), (R - .58, .80), (R + .58, .80), (R + .62, .785), (R + .645, .75), (R + .62, .715), (R + .46, .68), (R + .46, .12), (R + .50, .10), (R + .50, 0.)]
    for i in range(N):
        a0, a1 = q_[i], q_[i + 1]; t = g.r.uniform(.93, 1.06); f = lambda p, a: V((sn(a) * p[0], c + cs(a) * p[0], p[1])); o = V((0, c, .4)); m = V((sn((a0 + a1) / 2) * R, c + cs((a0 + a1) / 2) * R, .42))
        for j, (p, s) in enumerate(zip(pr, pr[1:])):
            P = [f(p, a0), f(p, a1), f(s, a1), f(s, a0)]; k = AGK if j in (0, 1, 13, 14) else AG; v = {7: 1.12, 2: .84, 12: .84}.get(j, 1.); u = (i % 6) / 6
            uv = [g.at(AHSAP, u + .012, 0, u + .154, 1)[z] for z in (0, 1, 2, 3)]; nn = (P[0] + P[1] + P[2] + P[3]) / 4 - m; g.yuz(P, PARCA, uv, [kat_renk(k, v * t * (.72 if q.z < .3 else 1.)) for q in P], nn)
    for a in (ac, 2 * math.pi - ac):   # acik uclarin yanagi
        P = [V((sn(a) * p[0], c + cs(a) * p[0], p[1])) for p in pr]; g.yuz(P, PARCA, [((.5 + .24 * (i / 16) + .003), .8) for i in range(len(P))], kat_renk(AG, .8), (-cs(a) * (1 if a < 3 else -1), sn(a) * (1 if a < 3 else -1), 0))
    # generalin yarim ay kursusu: yuvarlak yuzu ortaya bakar
    dy = c + 3.02; K_ = [(-1.3, .0), (-1.3, -.42)] + [(-1.3 * cs(q * math.pi / 14), -.42 - .62 * sn(q * math.pi / 14)) for q in range(1, 14)] + [(1.3, -.42), (1.3, .0)]
    for (x0, y0), (x1, y1), i in zip(K_, K_[1:] + K_[:1], range(99)):
        nn = V((y1 - y0, -(x1 - x0), 0)); u = (i % 6) / 6
        for z0, z1, s, k in ((0, .10, .97, AGK), (.10, .76, .93, kat_renk(AG, .82)), (.76, .86, 1.0, AG)): g.yuz([(x0 * s, dy + y0 * s, z0), (x1 * s, dy + y1 * s, z0), (x1 * s, dy + y1 * s, z1), (x0 * s, dy + y0 * s, z1)], PARCA, g.at(AHSAP, u + .012, 0, u + .154, 1), [kat_renk(k, .8), kat_renk(k, .8), k, k], -nn if nn.dot(V((x0, y0 + .3, 0))) < 0 else nn)
    P = [(x, dy + y, .862) for x, y in K_]; g.yuz(P, PARCA, [((.5 + .125 + x * .015), 1 - .125 + (y - dy) * .06) for x, y, z in P], kat_renk(AG, 1.12), (0, 0, 1))
    g.kutu((-.62, dy - .35, .875), (.34, .46, .012), PARCA, FILD, BEZ); g.kutu((.60, dy - .36, .90), (.16, .22, .07), PARCA, SIYAH, METAL); g.boru([(.40, dy - .52, .875), (.52, dy - .24, .90)], .012, h('#7a2f28'), 6, DUZ)
    koltuk(g, 0, c + 3.5, 0., AG, h('#3a3346'), 1, 1.08)
    for i, a in enumerate(DEMIR_ACI): p = yer(c, R + 1.1, math.radians(a)); koltuk(g, p.x, p.y, math.radians(a), AG, BZ, 0)
    for i, a in enumerate(DEMIR_ACI):   # her yerde murekkep, firca, rapor
        a = math.radians(a); d = Matrix.Rotation(-a, 3, 'Z'); p = yer(c, R + .22, a) + V((0, 0, .80)); g.kutu(p + d @ V((.55, 0, .008)), (.30, .42, .014), PARCA, FILD, BEZ, d); g.boru([p + d @ V((-.55, .05, 0)), p + d @ V((-.55, .05, .11))], .05, h('#cfd3cf'), 10, DUZ, PARCA, .042)
    # duvarlar: iri taslar, yuksek dar kar isikli pencereler, tepe kusagi
    YP = [(y, 3.2, .9, 3.0) for y in (6.1, 12.0, 17.9)]; SOL, SAG = ((-W / 2, 0), (-W / 2, D), (1, 0)), ((W / 2, 0), (W / 2, D), (-1, 0))
    for A, B_, n in (SOL, SAG): sira_duvar(g, A, B_, n, H, TAS_, bh=1.0, bw=2.2, bos=YP, kab=.05); [pencere_ic(g, A, B_, n, p, (.92, 1.05, 1.28), KY, 2, 5, .5) for p in YP]
    sira_duvar(g, (-W / 2, D), (W / 2, D), (0, -1), H, TAS_, bh=1.0, bw=2.2, kab=.05); sira_duvar(g, (-W / 2, 0), (W / 2, 0), (0, 1), H, TAS_, bh=1.0, bw=2.2, kab=.05); cift_kapi(g, h('#5b4433'), h('#6d737c'), 2.6, 3.4)
    for z, b, d in ((.22, .44, .20), (H - 1.35, .30, .24)):
        for s in (-1, 1): g.kutu((s * (W / 2 - d / 2), D / 2, z), (d, D, b), BETON, KY)
        g.kutu((0, D - d / 2, z), (W, d, b), BETON, KY); [g.kutu((s * (W / 4 + .85), d / 2, z), (W / 2 - 1.7, d, b), BETON, KY) for s in (-1, 1)] if z < 1 else g.kutu((0, d / 2, z), (W, d, b), BETON, KY)
    for x, s, k in ((-6.2, 1, 0), (0, 1, 1), (6.2, -1, 0)):   # generalin arkasindaki yuksek panolar
        w = 3.6 if k else 3.2; g.kutu((x, D - .16, 3.75), (w, .20, 5.7), PARCA, kat_renk(PN, 1.25 if k else .95), BEZ); [g.kutu((x + q * (w / 2 + .08), D - .2, 3.75), (.16, .3, 5.9), PARCA, h('#2b2734'), AHSAP) for q in (-1, 1)]; [g.kutu((x, D - .2, 3.75 + q * 2.93), (w + .34, .3, .18), PARCA, h('#2b2734'), AHSAP) for q in (-1, 1)]
        for z in ((5.25, 2.45) if not k else (4.5,)): girdap(g, x, D - .28, z, 1.12 if not k else 1.35, h('#8478a0') if not k else h('#b3a7c9'), s=s)
    # sekizgen sutunlar: kademeli kaide ve baslik, demir kusak
    for x, y in [(s * 9.9, y) for s in (-1, 1) for y in (3.1, 9.05, 15.0, 20.9)]:
        for z0, z1, r in ((0, .30, 1.02), (.30, .55, .88), (.55, H - .95, .70), (H - .95, H - .6, .86), (H - .6, H - .02, 1.05)): g.silindir(x, y, z0, z1, r, kat_renk(KY, 1.18 if z1 - z0 > 2 else .95), BETON, 8, cz=5 if z1 - z0 > 2 else 1)
        for z in (1.5, 4.6): g.silindir(x, y, z, z + .16, .745, h('#8a8f98'), BETON, 8)
    # tavan: agir kirisler, ortada demir cemberli isiklik
    g.duz([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, D, H), (-W / 2, D, H)], BETON, h('#26272e'), (0, 0, -1))
    for y in (3.1, 6.1, 18.0, 20.9): ab(g, (0, y, H - .25), (W, .42, .5), h('#38302e'))
    for x in (-9.9, -5.2, 5.2, 9.9): ab(g, (x, D / 2, H - .52), (.36, D, .36), h('#2f2927'))
    for i in range(32):
        a0, a1 = i * math.pi / 16, (i + 1) * math.pi / 16; f = lambda r, a, z: (sn(a) * r, c + cs(a) * r, z); g.yuz([f(2.5, a0, H - .10), f(2.5, a1, H - .10), f(0, 0, H - .10)], PARCA, g.at(DUZ)[:3], (1.25, 1.34, 1.55), (0, 0, -1))
    g.boru([(sn(q * math.pi / 24) * 2.55, c + cs(q * math.pi / 24) * 2.55, H - .24) for q in range(49)], .15, h('#4a4e57'), 7); g.boru([(sn(q * math.pi / 16) * 1.3, c + cs(q * math.pi / 16) * 1.3, H - .18) for q in range(33)], .05, h('#4a4e57'), 5)
    for q in range(8): a = q * math.pi / 4; g.boru([(sn(a) * .1, c + cs(a) * .1, H - .18), (sn(a) * 2.5, c + cs(a) * 2.5, H - .18)], .045, h('#4a4e57'), 5)
    for s in (-1, 1): mangal(g, s * 7.9, 22.1, h('#3a3d44')); mangal(g, s * 7.6, 2.2, h('#3a3d44'))
    for s in (-1, 1):   # yan duvarda kilic askiligi: silahlar iceri alinmaz, girerken birakilir
        for y in (2.6,):
            x = s * (W / 2 - .30); g.kutu((x, y + 1.5, .55), (.42, 2.0, 1.1), PARCA, h('#4a352a'), AHSAP); g.kutu((x - s * .05, y + 1.5, 1.14), (.56, 2.1, .06), PARCA, h('#5d4434'), AHSAP)
            for i in range(5): z = 1.22 + .0 * i; yy = y + .75 + i * .37; g.boru([(x - s * .20, yy, z + .02), (x - s * .02, yy, z + .05), (x + s * .20, yy, z + .13)], .026, h(('#22262c', '#5a2a26', '#2b3a4a', '#3a2f22', '#22262c')[i]), 7, DUZ); g.boru([(x - s * .22, yy, z + .015), (x - s * .20, yy, z + .02)], .055, ALTIN, 8, DUZ, PARCA, None, True)
    return g


# ================================================================ koylerin salonu
def besgen(r, don=0.):   # kose noktalari; kenar ortalari Kage koltuklarina bakar
    return [(sn(math.pi + math.pi / 5 + i * 2 * math.pi / 5 + don) * r, cs(math.pi + math.pi / 5 + i * 2 * math.pi / 5 + don) * r) for i in range(5)]


def besgen_masa(g, c, ust, kenar, ayak, at=AHSAP, tas=False):
    ap = 4.02; r = ap / cs(math.pi / 5); A = besgen(r); m = BETON if tas else PARCA
    def cok(r_, z, renk, n):
        Q = besgen(r_); P = [(x, c + y, z) for x, y in Q]
        for i in range(5):   # bes ucgen dilim: her Kage'nin onu ayri tahta yonu
            p, q = V(P[i]), V(P[(i + 1) % 5]); o = V((0, c, z)); u_ = (q - p).normalized(); L = (q - p).length; ny = 8
            for k in range(ny):
                s0, s1 = k / ny, (k + 1) / ny; a0, b0, a1, b1 = p.lerp(o, s0), q.lerp(o, s0), p.lerp(o, s1), q.lerp(o, s1); F = [a0, b0, b1, a1] if k < ny - 1 else [a0, b0, o]
                if tas: g.duz(F, BETON, kat_renk(renk, g.r.uniform(.95, 1.05)), n)
                else: pl = (k % 6) / 6; uv = [((g.at(AHSAP, 0, 0, 1, 1)[0][0] + (pl + .02 + .12 * (0 if j < 2 else 1)) / 4), 1 - (.02 + .21 * ((w - p).dot(u_) / L))) for j, w in enumerate(F)]; g.yuz(F, PARCA, uv, kat_renk(renk, g.r.uniform(.95, 1.06)), n)
    def kusak(r0, r1, z0, z1, renk):
        P, Q = besgen(r0), besgen(r1)
        for i in range(5):
            j = (i + 1) % 5; F = [(P[i][0], c + P[i][1], z0), (P[j][0], c + P[j][1], z0), (Q[j][0], c + Q[j][1], z1), (Q[i][0], c + Q[i][1], z1)]; nn = V((P[i][0] + P[j][0], P[i][1] + P[j][1], (r0 - r1) * 3)); nn = nn if abs(z1 - z0) > .001 else V((0, 0, 1 if r1 < r0 else -1))
            g.duz(F, BETON, renk, nn) if tas else g.yuz(F, PARCA, [g.at(AHSAP, .02, 0, .15, 1)[k] for k in (0, 3, 2, 1)], renk, nn)
    cok(r - .10, .802, ust, (0, 0, 1)); kusak(r, r - .10, .802, .802, kenar); kusak(r, r, .70, .802, kenar); kusak(r - .06, r, .66, .70, kat_renk(kenar, .8)); kusak(r - .4, r - .06, .66, .66, kat_renk(kenar, .5))
    for x, y in besgen(r - .95):   # bes ayak
        g.kutu((x, c + y, .34), (.46, .46, .68), m, ayak, at, Matrix.Rotation(math.atan2(-x, y), 3, 'Z')); g.kutu((x, c + y, .05), (.62, .62, .10), m, kat_renk(ayak, .8), at, Matrix.Rotation(math.atan2(-x, y), 3, 'Z'))
    g.silindir(0, c, 0, .66, .95, ayak, BETON if tas else PARCA, 20); g.silindir(0, c, 0, .10, 1.2, kat_renk(ayak, .8), BETON if tas else PARCA, 20)


def ortak(g, c, ah, bez, tur):
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.pi; p = yer(c, 4.9, a); koltuk(g, p.x, p.y, a, ah, bez, tur); d = Matrix.Rotation(-a, 3, 'Z'); q = yer(c, 3.55, a) + V((0, 0, .802))
        g.kutu(q + d @ V((.62, .1, .008)), (.30, .42, .014), PARCA, FILD, BEZ, d); g.boru([q + d @ V((-.62, .1, 0)), q + d @ V((-.62, .1, .11))], .05, h('#cfd3cf'), 10, DUZ, PARCA, .042); g.boru([q + d @ V((-.45, .22, .012)), q + d @ V((-.36, -.04, .012))], .012, h('#5a3a2a'), 5, DUZ)


def sancaklar(g, c, r=8.35):   # bes koyun sancagi: koltugun sag arkasinda, ayakli direkte
    for i, k in enumerate(SIRA): sancak(g, c, 2 * math.pi * i / 5 + math.pi, k, 4.4 if i == 0 else 2.3)


def sancak(g, c, a, k, ya):
        renk, kj = SAPKA[k]; renk = h(renk); x = sn(a) * 7.6 + cs(a) * ya; y = c + cs(a) * 7.6 - sn(a) * ya; o = V((x, y, 0)); D = Matrix.Rotation(-a, 3, 'Z'); K = lambda p: o + D @ V(p)
        g.silindir(x, y, 0, .10, .26, h('#3a3432'), BETON, 12); g.boru([(x, y, .1), (x, y, 3.75)], .035, h('#4a352a'), 8, DUZ); g.boru([K((-.62, 0, 3.6)), K((.62, 0, 3.6))], .026, h('#4a352a'), 7, DUZ); e.top(g, (x, y, 3.80), .06, ALTIN, 8)
        f = lambda u, v: K((-.52 + 1.04 * u, -.06 - .035 * sn(u * 7 + v * 3), 3.57 - 2.0 * v - (.16 * (1 - abs(2 * u - 1)) if v > .99 else 0)))
        for p in range(6):
            for q in range(6):
                F = [f(p / 6, (q + 1) / 6), f((p + 1) / 6, (q + 1) / 6), f((p + 1) / 6, q / 6), f(p / 6, q / 6)]; kr = kat_renk(renk if 0 < p < 5 else kat_renk(renk, .72), 1. - .05 * q)
                for s in (-1, 1): g.yuz(F, PARCA, g.at(BEZ, p / 6, 1 - (q + 1) / 6, (p + 1) / 6, 1 - q / 6), kr, D @ V((0, s, 0)))
        kd = Duzlem(K((0, -.115, 2.75)), D @ V((1, 0, 0)), D @ V((0, -1, 0)), 1.); daire = [(cs(q * .3927) * .40, sn(q * .3927) * .40) for q in range(17)]; g.yuz([kd(x_, z_) - kd.n * -.0 for x_, z_ in daire[:16]], PARCA, [g.at(DUZ)[0]] * 16, FILD, kd.n); kd.o = kd.o + V(kd.n) * .008; kanji(g, kd, kj, 0, .52, kat_renk(renk, .8))


W2, D2, H2, C2 = 20., 19., 6.4, 19. * .55
SOL2, SAG2, ARKA2, ON2 = ((-W2 / 2, 0), (-W2 / 2, D2), (1, 0)), ((W2 / 2, 0), (W2 / 2, D2), (-1, 0)), ((-W2 / 2, D2), (W2 / 2, D2), (0, -1)), ((-W2 / 2, 0), (W2 / 2, 0), (0, 1))


def siva(g, A, B_, n, H, c, bos=(), alt=None, ahs=None, ah=1.05):   # duz siva + tahta alt kaplama
    A3, B3 = V((*A, 0)), V((*B_, 0)); u = (B3 - A3).normalized(); L = (B3 - A3).length; nn = V((*n, 0)); xs = sorted({0., L} | {p[0] + s * p[2] / 2 for p in bos for s in (-1, 1)}); xs = sorted(set(xs) | {L * i / 14 for i in range(15)}); zs = sorted({0., ah, H, H * .6} | {v for p in bos for v in (p[1], p[1] + p[3])})
    for a, b in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            if b - a < .004 or any(abs((a + b) / 2 - p[0]) < p[2] / 2 and p[1] < (z0 + z1) / 2 < p[1] + p[3] for p in bos): continue
            P = [A3 + u * a + V((0, 0, z0)), A3 + u * b + V((0, 0, z0)), A3 + u * b + V((0, 0, z1)), A3 + u * a + V((0, 0, z1))]; k = lambda q: (.80 + .20 * min(1, q / 1.6)) * (1 - .22 * max(0, q / H - .5) / .5)
            if z1 <= ah and ahs: yazma(g, P, AHSAP, [kat_renk(ahs, .72), kat_renk(ahs, .72), ahs, ahs], nn)
            else: g.duz(P, SIVA, [kat_renk(c, k(q.z)) for q in P], nn)


def tavan(g, H, c, W=W2, D=D2, m=PARCA):
    for i in range(10):
        x0 = -W / 2 + i * W / 10; P = [(x0, 0, H), (x0 + W / 10, 0, H), (x0 + W / 10, D, H), (x0, D, H)]; g.yuz(P, PARCA, [g.at(AHSAP)[q] for q in (1, 2, 3, 0)], kat_renk(c, g.r.uniform(.8, .95)), (0, 0, -1)) if m == PARCA else g.duz(P, m, c, (0, 0, -1))


def konoha():   # kirmizi direkli ahsap salon: kafes isiklik, buyuk yaprak armasi, saksilar
    g = Ag(51); W, D, H, c = W2, D2, H2, C2; AH, KI = h('#6b4630'), h('#a8352a'); tahta_doseme(g, W, D, h('#a87a4e')); daire_yer(g, c, 0, 6.5, .012, PARCA, h('#7d2b25'), 64); daire_yer(g, c, 6.5, 6.75, .014, PARCA, ALTIN, 64); daire_yer(g, c, 5.55, 5.65, .016, PARCA, ALTIN, 64)
    YP = [(y, 2.1, 2.3, 2.5) for y in (3.4, 7.9, 12.4, 16.4)]
    for A, B_, n in (SOL2, SAG2): siva(g, A, B_, n, H, h('#ece0c4'), YP, ahs=AH); [pencere_ic(g, A, B_, n, p, (1.38, 1.24, .98), kat_renk(AH, .75), 5, 5, .16) for p in YP]
    siva(g, *ARKA2, H, h('#ece0c4'), ahs=AH); siva(g, *ON2, H, h('#ece0c4'), ahs=AH); cift_kapi(g, h('#8a4a30'), h('#7c6a44'))
    for x, y in [(s * 9.15, y) for s in (-1, 1) for y in (1.1, 5.65, 10.15, 14.4, 18.0)] + [(s * 4.6, D - .45) for s in (-1, 1)]:
        g.silindir(x, y, 0, .34, .42, h('#8f8a80'), BETON, 16); g.boru([(x, y, .34), (x, y, 2.2), (x, y, H - .5)], .27, KI, 16, DUZ, PARCA); [g.silindir(x, y, z, z + .10, .295, ALTIN, PARCA, 16) for z in (.42, H - .95)]; ab(g, (x, y, H - .62), (.95, .34, .24), AH); ab(g, (x, y, H - .40), (.34, 1.3, .22), AH)
    for s in (-1, 1): ab(g, (s * 9.15, D / 2, H - .18), (.34, D, .34), kat_renk(AH, .8))
    for y in (1.1, 5.65, 10.15, 14.4, 18.0): ab(g, (0, y, H - .16), (W, .32, .36), kat_renk(AH, .85))
    tavan(g, H, kat_renk(AH, .9)); [ab(g, (x, D / 2, H - .07), (.12, D, .12), kat_renk(AH, .7)) for x in (-6.6, -4.4, -2.2, 0, 2.2, 4.4, 6.6)]
    g.kutu((0, D - .10, 3.5), (6.2, .12, 3.7), PARCA, h('#f0e6cf'), DUZ); [g.kutu((s * 3.15, D - .14, 3.5), (.16, .2, 4.0), PARCA, AH, AHSAP) for s in (-1, 1)]; [g.kutu((0, D - .14, 3.5 + s * 1.92), (6.5, .2, .16), PARCA, AH, AHSAP) for s in (-1, 1)]
    k = Duzlem((0, D - .17, 3.5), (1, 0, 0), (0, -1, 0), 1.05); sur.yaprak(g, k, KI)
    besgen_masa(g, c, h('#6f5442'), h('#4b3529'), h('#43301f')); ortak(g, c, h('#5b3827'), h('#a8352a'), 0); sancaklar(g, c)
    for x, y in ((-8.6, 3.2), (8.6, 3.2), (-7.2, 18.2), (7.2, 18.2), (-3.4, 18.3), (3.4, 18.3)): e.saksi(g, x, y, 0, .30, .46, h('#9c5038') if abs(x) > 4 else h('#3f6b45'), 2)
    return g


def suna():   # kum tasi kubbe: kabarik kaburgalar, yuvarlak lomboz pencereler, asma bezler, kupler
    g = Ag(52); W, D, H, c = W2, D2, H2, C2; KM, KK = h('#d3b27e'), h('#a88452'); tas_doseme(g, W, D, 0, h('#c39e68'), 1.25, 1.19, oy=.09); daire_yer(g, c, 0, 6.6, .012, PARCA, h('#2f6a58'), 64, lambda i: 1 - .08 * ((i // 2) % 2)); daire_yer(g, c, 6.6, 6.9, .014, PARCA, h('#d9b56a'), 64)
    for A, B_, n in (SOL2, SAG2, ARKA2, ON2): siva(g, A, B_, n, H, KM, ah=.0)
    def lomboz(x, y, z, r, n):   # n: ice bakan x yonu
        P = lambda q, k, d: V((x + n * d, y + cs(q) * r * k, z + sn(q) * r * k))
        for i in range(24):
            a, b = i * math.pi / 12, (i + 1) * math.pi / 12; g.yuz([P(a, 1, .02), P(b, 1, .02), V((x + n * .02, y, z))], PARCA, g.at(DUZ)[:3], (1.45, 1.22, .82), (n, 0, 0)); g.yuz([P(a, 1., .02), P(b, 1., .02), P(b, 1.28, .26), P(a, 1.28, .26)], SIVA, [(i / 24, 0), ((i + 1) / 24, 0), ((i + 1) / 24, .1), (i / 24, .1)], kat_renk(KM, 1.08), (n, 0, 0)); g.yuz([P(a, 1.28, .26), P(b, 1.28, .26), P(b, 1.42, 0), P(a, 1.42, 0)], SIVA, [(0, 0), (.1, 0), (.1, .1), (0, .1)], kat_renk(KM, .92), P((a + b) / 2, 1, 0) - V((x, y, z)))
        for q in (0, math.pi / 2): g.boru([P(q, 1, .05), P(q + math.pi, 1, .05)], .04, h('#6d5236'), 6)
    for s in (-1, 1): [lomboz(s * W / 2, y, 3.1, .82, -s) for y in (3.3, 7.8, 12.3, 16.4)]
    for y in (1.0, 5.55, 10.05, 14.35, 18.0):   # duvardan tavana kavislenen kum tasi kaburgalar
        for s in (-1, 1):
            P = [V((s * (W / 2 - .12), y, z)) for z in (0, 1.4, 2.8)] + [V((s * (W / 2 - .12 - 2.7 * (1 - cs(q * .2618))), y, 2.8 + 3.35 * sn(q * .2618))) for q in range(1, 7)] + [V((0, y, H - .16))]; g.boru(P, .46, kat_renk(KM, .97), 8, DUZ, SIVA, .30); g.silindir(s * (W / 2 - .2), y, 0, .5, .66, KK, BETON, 12)
    g.duz([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, D, H), (-W / 2, D, H)], SIVA, kat_renk(KM, .78), (0, 0, -1)); cift_kapi(g, h('#7a5a38'), h('#a07c3c'))
    for x in (-5.6, 5.6):   # arka duvarda asma dokuma
        for i in range(12): g.yuz([(x - 1.2 + i * .2, D - .16 - .05 * (i % 2), 1.0), (x - 1. + i * .2, D - .16 - .05 * ((i + 1) % 2), 1.0), (x - 1. + i * .2, D - .16 - .05 * ((i + 1) % 2), 4.6), (x - 1.2 + i * .2, D - .16 - .05 * (i % 2), 4.6)], PARCA, g.at(BEZ, i / 12, 0, (i + 1) / 12, 1), h('#2f6a58') if i % 4 in (1, 2) else h('#b5653f'), (0, -1, 0))
        g.boru([(x - 1.4, D - .16, 4.64), (x + 1.4, D - .16, 4.64)], .05, h('#6d5236'), 8)
    g.boru([(2.0 * cs(q * .1963), D - .18, 3.5 + 2.0 * sn(q * .1963)) for q in range(33)], .13, KK, 8, DUZ, SIVA); P = [(1.95 * cs(q * .1963), D - .1, 3.5 + 1.95 * sn(q * .1963)) for q in range(32)]; g.yuz(P, PARCA, [g.at(DUZ)[0]] * 32, h('#e9d4a6'), (0, -1, 0)); _yazi_dik(g, '風', (0, D - .13, 3.5), (1, 0, 0), (0, -1, 0), 2.6, h('#2f6a58'))
    besgen_masa(g, c, h('#cda771'), h('#8a6a40'), h('#a9854f'), DUZ, True); ortak(g, c, h('#7a5733'), h('#2f6a58'), 4); sancaklar(g, c)
    for x, y, r in ((-8.9, 2.2, .42), (-8.4, 3.0, .28), (8.9, 2.2, .42), (8.3, 2.9, .30), (-8.7, 17.6, .46), (8.7, 17.6, .46), (-7.7, 18.1, .30), (7.7, 18.1, .3)):   # toprak kupler
        P = [(0, .62), (.25, .92), (.6, 1.), (.95, .72), (1.15, .42), (1.25, .5)]
        for (a, k0), (b, k1) in zip(P, P[1:]): g.boru([(x, y, a * r * 2), (x, y, b * r * 2)], r * k0, h('#b06a40') if r > .35 else h('#8f7a52'), 16, DUZ, PARCA, r * k1)
        g.boru([(x, y, 1.0 * r), (x, y, 1.12 * r)], r * 1.01, h('#2f6a58'), 16, DUZ, PARCA)
    return g


def kiri():   # mavi gri tas, yan su kanallari, tavandan sarkan kagit fener dizisi, sis camli genis arka pencere
    g = Ag(53); W, D, H, c = W2, D2, H2, C2; TS, KY = h('#8d98a2'), h('#4c5863'); SU = h('#3f86a8')
    tas_doseme(g, W, D, 0, h('#74808a'), 1.25, 1.19, kac=lambda x, y: abs(x) > 8.7); daire_yer(g, c, 0, 6.5, .012, PARCA, h('#35506e'), 64); daire_yer(g, c, 6.5, 6.7, .014, PARCA, h('#c9d6da'), 64)
    for s in (-1, 1):   # su kanali: tas kenar, isikli yuzey, yuzen nilufer
        g.kutu((s * 8.62, D / 2, .14), (.24, D, .28), BETON, KY); g.yuz([(s * 8.7, 0, .16), (s * 10, 0, .16), (s * 10, D, .16), (s * 8.7, D, .16)], PARCA, g.at(DUZ), [kat_renk(SU, .8), kat_renk(SU, 1.25), kat_renk(SU, 1.25), kat_renk(SU, .8)], (0, 0, 1))
        for i in range(9):
            y = 1.4 + i * 2.0 + g.r.uniform(-.4, .4); x = s * g.r.uniform(8.95, 9.6); r = g.r.uniform(.16, .3); g.yuz([(x + cs(q * .5) * r, y + sn(q * .5) * r, .172) for q in range(1, 12)], PARCA, [g.at(DUZ)[0]] * 11, kat_renk(h('#4f7d4a'), g.r.uniform(.8, 1.15)), (0, 0, 1))
            if i % 3 == 1: [g.boru([(x, y, .18), (x + .07 * cs(q), y + .07 * sn(q), .26)], .03, h('#e6b8c6'), 5, DUZ, PARCA, .008) for q in range(6)]
        for i in range(24): y = g.r.uniform(.4, D - .4); x = s * g.r.uniform(8.85, 9.9); l = g.r.uniform(.3, .9); g.yuz([(x - .012, y, .168), (x + .012, y, .168), (x + .012, y + l, .168), (x - .012, y + l, .168)], PARCA, g.at(DUZ), h('#bfe0ea'), (0, 0, 1))
    for A, B_, n in (SOL2, SAG2, ON2): sira_duvar(g, A, B_, n, H, TS, bh=.8, bw=1.6, kab=.03)
    ap = [(x, 1.5, 2.5, 3.2) for x in (4.3, 7.2, 10., 12.8, 15.7)]; sira_duvar(g, *ARKA2, H, TS, bh=.8, bw=1.6, bos=ap); [pencere_ic(g, *ARKA2, p, (1.02, 1.18, 1.26), KY, 2, 3, .3) for p in ap]
    for x0, s, b in ((-5.2, .9, 1.7), (-2.5, .7, 1.3), (.4, 1.1, 2.0), (3.0, .8, 1.4), (5.6, .9, 1.8)):   # camda sis icinde karst kayalari
        P = [(x0 - s, 1.52), (x0 - s * .7, 1.52 + b * .55), (x0 - s * .3, 1.52 + b * .92), (x0 + s * .1, 1.52 + b), (x0 + s * .5, 1.52 + b * .8), (x0 + s * .8, 1.52 + b * .4), (x0 + s, 1.52)]; g.yuz([(x, D + .27, z) for x, z in P], PARCA, [g.at(DUZ)[0]] * 7, (.72, .86, .93), (0, -1, 0))
    for i in range(24):   # pencere ustunde sarkan mor perde
        t0, t1 = i / 24, (i + 1) / 24; f = lambda t, v: (-7. + 14 * t, D - .22 - .05 * sn(t * 70), 5.55 - v * (.35 + .75 * abs(sn(t * math.pi * 3)))); g.yuz([f(t0, 1), f(t1, 1), f(t1, 0), f(t0, 0)], PARCA, g.at(BEZ, t0, 0, t1, 1), [kat_renk(h('#6d5a92'), .75)] * 2 + [h('#6d5a92')] * 2, (0, -1, 0))
    g.boru([(-7.1, D - .22, 5.58), (7.1, D - .22, 5.58)], .06, KY, 8); cift_kapi(g, h('#4d5a63'), h('#8fa0a8'))
    for x, y in [(s * 8.25, y) for s in (-1, 1) for y in (1.2, 18.0)]: g.kutu((x, y, H / 2), (.7, .7, H), BETON, kat_renk(TS, .85)); g.kutu((x, y, .25), (.95, .95, .5), BETON, KY); g.kutu((x, y, H - .3), (1.0, 1.0, .6), BETON, KY)
    g.duz([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, D, H), (-W / 2, D, H)], BETON, h('#4a545d'), (0, 0, -1)); [g.kutu((0, y, H - .2), (W, .45, .4), BETON, KY) for y in (2.4, 6.4, 14.4, 18.2)]
    for i in range(10): a = i * math.pi / 5; x, y = sn(a) * 3.1, c + cs(a) * 3.1; g.boru([(x, y, H), (x, y, 5.0)], .012, SIYAH, 4, DUZ); fener(g, x, y, 4.75, .24, (1.0, 1.12, 1.2))
    besgen_masa(g, c, h('#5c7482'), h('#33444f'), h('#46565f'), DUZ, True); ortak(g, c, h('#3b4852'), h('#4f3f78'), 1); sancaklar(g, c)
    return g


def kumo():   # ref 1: dev mor sutunlar, eflatun hali, iki yanda basamaklar ve kafes pencereli balkon, kirmizi besgen masa
    g = Ag(54); W, D, H, c = W2, D2, H2, C2; MR, HL = h('#6a61a8'), h('#a04f74'); g.duz([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, D, 0), (-W / 2, D, 0)], BETON, HL, (0, 0, 1)); daire_yer(g, c, 6.75, 6.9, .012, PARCA, h('#d8b13a'), 64)
    YP = [(y, 2.2, 3.4, 3.2) for y in (6.6, 12.4)]
    for A, B_, n in (SOL2, SAG2): siva(g, A, B_, n, H, h('#c9cbe0'), YP, ah=.0); [pencere_ic(g, A, B_, n, p, (1.18, 1.26, 1.42), h('#7a7fb0'), 8, 7, .2) for p in YP]
    ap = [(x, 2.2, 3.6, 3.2) for x in (6.0, 14.0)]; siva(g, *ARKA2, H, h('#c9cbe0'), ap, ah=.0); [pencere_ic(g, *ARKA2, p, (1.18, 1.26, 1.42), h('#7a7fb0'), 8, 7, .2) for p in ap]; siva(g, *ON2, H, h('#c9cbe0'), ah=.0); cift_kapi(g, h('#565a86'), h('#c9a24a'))
    for s in (-1, 1):   # uc basamak + sahanlik (yanlar boyunca)
        for i in range(4): x0 = 8.35 + i * .33; g.kutu((s * (x0 + (10 - x0) / 2), 9.6, .11 + i * .22), (10 - x0, 11.6, .22), BETON, kat_renk(h('#8a3f60'), 1 - .05 * i)); g.kutu((s * (x0 + .02), 9.6, .20 + i * .22), (.05, 11.62, .05), PARCA, h('#c9a24a'), METAL)
    for x, y in [(s * 8.75, y) for s in (-1, 1) for y in (2.3, 17.0)] + [(s * 3.3, 18.35) for s in (-1, 1)]:
        R_ = .92 if abs(x) > 5 else .55; g.silindir(x, y, 0, .35, R_ + .16, h('#4b4584'), BETON, 24); g.boru([(x, y, .35), (x, y, 2.2), (x, y, 4.2), (x, y, H)], R_, MR, 24, DUZ, BETON, R_ * .94); g.silindir(x, y, .35, .47, R_ + .05, h('#d8b13a'), PARCA, 24)
    g.duz([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, D, H), (-W / 2, D, H)], SIVA, h('#8f93b8'), (0, 0, -1))
    for i in range(5):   # tavanda yildirim kollu bakir cember
        a = i * 2 * math.pi / 5; f = lambda r, d=0.: (sn(a + d) * r, c + cs(a + d) * r, H - .12); g.boru([f(1.2), f(2.4, .16), f(2.3, -.10), f(3.9, .05)], .07, h('#d8b13a'), 6, DUZ)
    g.boru([(sn(q * .1309) * 4.0, c + cs(q * .1309) * 4.0, H - .12) for q in range(49)], .10, h('#d8b13a'), 7, DUZ); g.boru([(sn(q * .1963) * 1.2, c + cs(q * .1963) * 1.2, H - .12) for q in range(33)], .08, h('#d8b13a'), 7, DUZ); daire = [(sn(q * .1963) * 1.15, c + cs(q * .1963) * 1.15, H - .06) for q in range(32)]; g.yuz(daire, PARCA, [g.at(DUZ)[0]] * 32, (1.3, 1.32, 1.4), (0, 0, -1))
    g.kutu((0, D - .10, 3.6), (3.4, .1, 3.0), PARCA, h('#4b4584'), BEZ); _yazi_dik(g, '雷', (0, D - .165, 3.6), (1, 0, 0), (0, -1, 0), 2.4, h('#e8c653')); [g.boru([(-1.75, D - .12, z), (1.75, D - .12, z)], .06, h('#d8b13a'), 8) for z in (5.12, 2.08)]
    besgen_masa(g, c, h('#c23a2c'), h('#7f221c'), h('#4a2320')); ortak(g, c, h('#1f1e24'), h('#34303c'), 3); sancaklar(g, c)
    return g


def iwa():   # kayaya oyulmus salon: duzensiz kaya duvar, kaba payandalar, kor canaklari, kristal damar, tas masa
    g = Ag(55); W, D, H, c = W2, D2, H2, C2; KY, KK = h('#8a6f55'), h('#5d4938'); tas_doseme(g, W, D, 0, h('#7d6650'), 1.6, 1.55, oy=.12); daire_yer(g, c, 0, 6.5, .012, BETON, h('#5c3128'), 48, lambda i: 1 - .06 * (i % 2)); daire_yer(g, c, 6.5, 6.85, .014, BETON, h('#3f322a'), 64)
    def kaya(A, B_, n, bos=()):   # gurultuyle oyulmus yuzey (iceri 0..0.55 m tasar)
        A, B_ = V((*A, 0)), V((*B_, 0)); u = (B_ - A).normalized(); L = (B_ - A).length; n = V((*n, 0)); nx, nz = round(L / .62), 11; f = {}
        for i in range(nx + 1):
            for j in range(nz + 1):
                a, z = L * i / nx, H * j / nz; p = A + u * a + V((0, 0, z)); d = noise.noise(p * .55 + V((3, 7, 1))) * .30 + noise.noise(p * 1.5) * .14 + .10 + .35 * max(0, (z / H - .62)) ** 1.5 * 2
                if any(abs(a - q) < w for q, w in bos) and z < 3.6: d = 0
                f[i, j] = p + n * max(0, min(.62, d))
        for i in range(nx):
            for j in range(nz):
                for T in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
                    P = [f[t] for t in T]; m = sum(P, V((0, 0, 0))) / 3; g.duz(P, BETON, kat_renk(KY, (.80 + .2 * min(1, m.z / 1.5)) * (1 - .35 * max(0, m.z / H - .5) * 2) * g.r.uniform(.88, 1.08)), n)
    kaya(*SOL2); kaya(*SAG2); kaya(*ARKA2); kaya(*ON2, bos=((10., 2.1),)); cift_kapi(g, h('#5d4632'), h('#6f665c')); g.duz([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, D, H), (-W / 2, D, H)], BETON, h('#4a3b2f'), (0, 0, -1))
    for x, y in [(s * 8.9, y) for s in (-1, 1) for y in (4.2, 10.4, 16.6)]:   # kaba yontulmus dort koseli payanda: asagi genis
        for z0, z1, b0, b1 in ((0, .5, 1.5, 1.35), (.5, 4.2, 1.15, .95), (4.2, 5.4, .95, 1.4), (5.4, H, 1.4, 1.9)):
            for q in range(4):
                a = q * math.pi / 2; ux, n = V((cs(a), sn(a), 0)), V((sn(a), -cs(a), 0)); o = V((x, y, 0)); P = [o + ux * -b0 / 2 + n * b0 / 2 + V((0, 0, z0)), o + ux * b0 / 2 + n * b0 / 2 + V((0, 0, z0)), o + ux * b1 / 2 + n * b1 / 2 + V((0, 0, z1)), o + ux * -b1 / 2 + n * b1 / 2 + V((0, 0, z1))]; g.duz(P, BETON, [kat_renk(KK, .9), kat_renk(KK, .9), kat_renk(KK, 1.15), kat_renk(KK, 1.15)], n)
            if b0 != b1 and z0 == .5: g.duz([(x - .675, y - .675, .5), (x + .675, y - .675, .5), (x + .675, y + .675, .5), (x - .675, y + .675, .5)], BETON, KK, (0, 0, 1))
    for x, y, z, yn in ((-9.7, 7.2, 1.2, 1), (-9.7, 13.6, 3.4, 1), (9.7, 7.4, 3.0, -1), (9.7, 13.5, 1.1, -1), (-3.6, 18.7, 4.6, 0), (4.0, 18.7, 4.2, 0)):   # duvardan cikan kristal obekleri
        for i in range(7):
            d = V((yn + g.r.uniform(-.35, .35), (-1 if yn == 0 else 0) + g.r.uniform(-.5, .5), g.r.uniform(-.2, .8))).normalized(); l = g.r.uniform(.35, .85); o = V((x - yn * .2, y, z)) + V((0, g.r.uniform(-.25, .25) if yn else 0, g.r.uniform(-.25, .25))) + V((g.r.uniform(-.25, .25) if not yn else 0, 0, 0)); g.boru([o, o + d * l * .75, o + d * l], .085, (h('#d98a5a'), h('#e6a873'), h('#c46a4a'))[i % 3], 6, DUZ, PARCA, .012)
    for s in (-1, 1): mangal(g, s * 7.7, 1.9, h('#3b332d')); mangal(g, s * 6.2, 17.9, h('#3b332d'))
    g.silindir(0, D - .42, 0, .01, .01, KK); P = [(1.7 * cs(q * .3927), D - .66, 3.4 + 1.7 * sn(q * .3927)) for q in range(16)]; g.boru([(p[0], D - .4, p[2]) for p in P] + [(P[0][0], D - .4, P[0][2])], .30, KK, 6, DUZ, BETON); g.yuz(P, BETON, [(p[0] / 6, p[2] / 6) for p in P], h('#a88a6a'), (0, -1, 0)); _yazi_dik(g, '土', (0, D - .69, 3.4), (1, 0, 0), (0, -1, 0), 2.1, h('#5c2a20'))
    besgen_masa(g, c, h('#9a7f63'), h('#5d4a3a'), h('#6b5644'), DUZ, True); ortak(g, c, h('#4a3626'), h('#7a2f22'), 2); sancaklar(g, c)
    return g


SALON = dict(tetsu=tetsu, konoha=konoha, suna=suna, kiri=kiri, kumo=kumo, iwa=iwa)


def sapkalar(koy):
    L = []
    for i, k in enumerate(SIRA):
        a = math.radians(DEMIR_ACI[i]) if koy == 'tetsu' else 2 * math.pi * i / 5 + math.pi; c, r, z = (24. * .52, 4.52, .80) if koy == 'tetsu' else (C2, 3.5, .802); L.append((k, kasa(k, yer(c, r, a) + V((0, 0, z)), a)))
    return L


# ================================================================ altinci koltuk (2026-12-27 Discord): gizli koy olmus kucuk koyun Kage'si
# Salonlardan ayri parca (k2_int_zirve_alti_koy / _tetsu): koltuk + yaziliklar her zaman, 'sancak_<koy>' ve 'sapka_<koy>' yalniz oturan koyunki gorunur
ALTI = dict(kusa=('#5d8a3a', '草'), ame=('#5b6f86', '雨'), taki=('#3a8f94', '滝'), oto=('#6d4f8f', '音'), yu=('#c26a4a', '湯'), shimo=('#8fa9c4', '霜'), tani=('#a07a45', '谷'))
ALTI_YER = dict(koy=(C2, 5.6, 4.28, .802, 0., 1.7), tetsu=(24. * .52, 5.7, 4.52, .80, math.radians(146.), 2.0))   # merkez, koltuk r, masa r, masa z, aci, sancak yana


def alti(tip):
    c, r, rm, z, a, ya = ALTI_YER[tip]; g = Ag(3); p = yer(c, r, a); koltuk(g, p.x, p.y, a, h('#4a3a30') if tip == 'koy' else h('#4b4038'), h('#7a2f3a') if tip == 'koy' else h('#3a3346'), 3 if tip == 'koy' else 0)
    d = Matrix.Rotation(-a, 3, 'Z'); q = yer(c, rm, a) + V((0, 0, z))
    g.kutu(q + d @ V((.56, .02, .008)), (.28, .38, .014), PARCA, FILD, BEZ, d); g.boru([q + d @ V((-.56, .02, 0)), q + d @ V((-.56, .02, .11))], .05, h('#cfd3cf'), 10, DUZ, PARCA, .042)
    k = Ag(1); k.kati = True; k.kutu((p.x, p.y, .26), (.68, .64, .52), BETON, GRI, None, d); w = p + d @ V((0, .37, 0)); k.kutu((w.x, w.y, 1.0), (.72, .12, 1.7), BETON, GRI, None, d)
    S = []
    for koy, v in ALTI.items():
        SAPKA[koy] = v; s = Ag(3); sancak(s, c, a, koy, ya); S.append((koy, s, kasa(koy, yer(c, rm - .05, a) + V((0, 0, z)), a)))
    return g, S, k


def katilar(koy):
    g = Ag(1); g.kati = True; k = lambda o, b, R=None: g.kutu(o, b, BETON, GRI, None, R); W, D, H, c = (26., 24., 8., 24. * .52) if koy == 'tetsu' else (W2, D2, H2, C2)
    k((0, D / 2, -.15), (W + .6, D + .6, .3)); k((0, D / 2, H + .15), (W + .6, D + .6, .3)); [k((s * (W / 2 + .15), D / 2, H / 2), (.3, D + .6, H)) for s in (-1, 1)]; [k((0, y, H / 2), (W, .3, H)) for y in (-.12, D + .15)]
    if koy == 'tetsu':
        R, ac = 4.6, .46; n = 20
        for i in range(n): a = ac + (2 * math.pi - 2 * ac) * (i + .5) / n; p = yer(c, R, a); k((p.x, p.y, .40), (R * (2 * math.pi - 2 * ac) / n + .30, 1.24, .80), Matrix.Rotation(-a, 3, 'Z'))
        k((0, c + 2.62, .43), (2.5, .9, .86)); yl = [(0., c + 3.5, 0.)] + [(*yer(c, R + 1.1, math.radians(a)).xy, math.radians(a)) for a in DEMIR_ACI]
        [g.silindir(s * 9.9, y, 0, H, .86, GRI, BETON, 8) for s in (-1, 1) for y in (3.1, 9.05, 15.0, 20.9)]; mg = [(s * 7.9, 22.1) for s in (-1, 1)] + [(s * 7.6, 2.2) for s in (-1, 1)]; [k((s * (W / 2 - .3), 4.1, .58), (.56, 2.1, 1.16)) for s in (-1, 1)]
    else:
        ap = 4.02; r = ap / cs(math.pi / 5)
        for i in range(5):   # masa: bes dilim (kenar boyunca kutu)
            a = 2 * math.pi * i / 5 + math.pi; p = yer(c, ap - .55, a); k((p.x, p.y, .40), (2 * (ap - .02) * math.tan(math.pi / 5) - .75, 1.1, .80), Matrix.Rotation(-a, 3, 'Z'))
        g.silindir(0, c, 0, .80, 3.0, GRI, BETON, 10); yl = [(*yer(c, 4.9, 2 * math.pi * i / 5 + math.pi).xy, 2 * math.pi * i / 5 + math.pi) for i in range(5)]
        mg = [(s * 7.7, 1.9) for s in (-1, 1)] + [(s * 6.2, 17.9) for s in (-1, 1)] if koy == 'iwa' else []
        for i in range(5): a = 2 * math.pi * i / 5 + math.pi; ya = 4.4 if i == 0 else 2.3; k((sn(a) * 7.6 + cs(a) * ya, c + cs(a) * 7.6 - sn(a) * ya, 1.2), (.24, .24, 2.4))
        if koy == 'konoha': [g.silindir(x, y, 0, H, .34, GRI, BETON, 8) for x, y in [(s * 9.15, y) for s in (-1, 1) for y in (1.1, 5.65, 10.15, 14.4, 18.0)] + [(s * 4.6, D - .45) for s in (-1, 1)]]; [k((x, y, .4), (.5, .5, .8)) for x, y in ((-8.6, 3.2), (8.6, 3.2), (-7.2, 18.2), (7.2, 18.2), (-3.4, 18.3), (3.4, 18.3))]
        if koy == 'suna': [k((s * (W / 2 - .25), y, H / 2), (.7, .8, H)) for s in (-1, 1) for y in (1.0, 5.55, 10.05, 14.35, 18.0)]; [g.silindir(x, y, 0, 2.3 * r_, r_ * .95, GRI, BETON, 8) for x, y, r_ in ((-8.9, 2.2, .42), (-8.4, 3.0, .28), (8.9, 2.2, .42), (8.3, 2.9, .30), (-8.7, 17.6, .46), (8.7, 17.6, .46), (-7.7, 18.1, .30), (7.7, 18.1, .3))]
        if koy == 'kiri': [k((s * 8.62, D / 2, .14), (.24, D, .28)) for s in (-1, 1)]; [k((s * 8.25, y, H / 2), (.8, .8, H)) for s in (-1, 1) for y in (1.2, 18.0)]
        if koy == 'kumo':
            for s in (-1, 1): [k((s * (8.35 + i * .33 + (10 - 8.35 - i * .33) / 2), 9.6, .11 + i * .22), (10 - 8.35 - i * .33, 11.6, .22)) for i in range(4)]
            [g.silindir(x, y, 0, H, .95 if abs(x) > 5 else .6, GRI, BETON, 10) for x, y in [(s * 8.75, y) for s in (-1, 1) for y in (2.3, 17.0)] + [(s * 3.3, 18.35) for s in (-1, 1)]]
        if koy == 'iwa': [k((s * 8.9, y, H / 2), (1.2, 1.2, H)) for s in (-1, 1) for y in (4.2, 10.4, 16.6)]; [k((s * (W / 2 - .1), D / 2, H / 2), (.4, D, H)) for s in (-1, 1)]; k((0, D - .12, H / 2), (W, .4, H))
    for x, y, a in yl: R_ = Matrix.Rotation(-a, 3, 'Z'); k((x, y, .26), (.68, .64, .52), R_); q = V((x, y, 0)) + R_ @ V((0, .37, 0)); k((q.x, q.y, 1.0), (.72, .12, 1.7), R_)
    [g.silindir(x, y, 0, 1.02, .38, GRI, BETON, 8) for x, y in mg]
    return g
