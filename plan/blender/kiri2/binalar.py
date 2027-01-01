"""Kirigakure binalari (refs/koyler/kirigakure.png): yuvarlak kesme tas kuleler, kat kat dar pencere, sacakli kiremit ust, mor / yesil kubbe.
Suna kitinin govde parcalari kullanilir (tambur, don, bant); doku ve tasarim Kiri'nin. DAM[ad] = [y, yaricap, z]: ust bahcenin agaclari."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(U), 'suna2'))
import kit; kit.TEX = os.path.join(U, 'tex')
from govde import *
B.clear(); DAM = {}
TAS, TASP, TASG, TASK, MOR, TEAL, YES, MAVI = h('#c9b7a0'), h('#c8ab98'), h('#a9a9a4'), h('#b5a58f'), h('#7a5a6e'), h('#46696b'), h('#566b54'), h('#5a6784')


def bina(ad, H, R, m, t=1):
    def d(fn):
        def k(yikik=False, tohum=0, uzak=False, kati=False):
            g = Ag(t * 13 + tohum, yikik, None, H, R, m, uzak); g.kati = kati; fn(g); moloz(g); return bitir(g, ad)
        B[ad] = k; return k
    return d


def kat_kat(g, y, r, z0, kat, c, boy=3., n=9, w=1.25, kapi=True, x=0., yv=28):   # her katta yatay dar pencere + ince tas hatil
    P = daire(r, yv, x=x, yb=y)
    for k in range(kat):
        z = z0 + k * boy; L = cerceve(P, n + 4, w * 1.12, .72, z + boy * .5, 'cam'); kk = kapi and k == 0
        duvar(g, P, z, z + boy, c, girisli(P, L, z=z) if kk else L, alt=.8 if k == 0 else 1., ust=.94)
        if k < kat - 1 and not g.uzak: don(g, x, y, [(r - .02, z + boy - .12), (r + .12, z + boy - .07), (r + .12, z + boy + .07), (r - .02, z + boy + .12)], kat_renk(c, .86), yv, BETON, 1.)
    return z0 + kat * boy


def sacakli(g, y, r, z, c, tas=1.2, dus=.75, bahce=True, ad=None, x=0., n=28):   # kiremit sacak halkasi + icinde bahceli dam
    don(g, x, y, [(r - .1, z - .25), (r + tas, z - .12)], kat_renk(AHSK, .8), n, BETON, 1.); don(g, x, y, [(r + tas, z - .12), (r + tas, z + .06), (r - .5, z + dus)], c, n, KAYA, .96)
    if bahce:
        P = daire(r - .5, n, x=x, yb=y); don(g, x, y, [(r - .5, z + dus), (r - .42, z + dus + .28), (r - .85, z + dus + .28), (r - .85, z + dus)], TASG, n, BETON, 1.); doseme(g, daire(r - .8, n, x=x, yb=y), z + dus + .05, h('#5c7a41'))
        if ad and not g.uzak: DAM[ad] = [y, r - 1.2, round(z + dus + .05, 2)]


def mkubbe(g, y, r, z, b, c, x=0., tas=1., n=32, uc=True):   # basik kiremit kubbe + sacak alti
    don(g, x, y, [(r - .1, z - .3), (r + tas, z - .1)], kat_renk(AHSK, .8), n, BETON, 1.); R = r + tas; don(g, x, y, [(R, z - .1), (R, z + .1)] + [(R * math.cos(math.pi / 2 * j / 7) if j < 7 else 0, z + .1 + b * math.sin(math.pi / 2 * j / 7)) for j in range(1, 8)], c, n, KAYA, .96)
    if uc and g.kal(x, y, z + b): g.silindir(x, y, z + b - .1, z + b + .45, .5, kat_renk(c, .8), BETON, 12)


def boru_(g, y, r, a, z0, z1): borulu(g, y, r, a, z0, z1, .14, h('#6b6f70'))


@bina('kule_a', 31, 6.6, (0, 6.4), 2)
def _(g):   # resmin solundaki kalin kule: yesil sacak, damda agaclar
    y, r = 6.4, 6.2; temel(g, daire(r, 28, yb=y), TASG); z = kat_kat(g, y, r, .35, 8, TAS, 3., 10); don(g, 0, y, [(r, z), (r + .3, z + .2), (r + .3, z + 1.), (r, z + 1.2)], kat_renk(TAS, .9), 28); sacakli(g, y, r + .1, z + 1.4, TEAL, ad='kule_a'); boru_(g, y, r, 1.1, .4, 20)


@bina('kule_b', 38, 5.4, (0, 5.2), 3)
def _(g):   # ince uzun gri kule
    y, r = 5.2, 5.; temel(g, daire(r, 26, yb=y), TASG); z = kat_kat(g, y, r, .35, 11, TASG, 3., 9, 1.1, yv=26); sacakli(g, y, r + .1, z + .2, YES, 1., ad='kule_b', n=26); boru_(g, y, r, -1.2, .4, 26)


@bina('kule_c', 27, 7, (0, 6.8), 4)
def _(g):   # mor kubbeli kule (resmin onundeki)
    y, r = 6.8, 6.6; temel(g, daire(r, 30, yb=y), TASG); z = kat_kat(g, y, r, .35, 6, TASP, 3.3, 10, 1.5, yv=30); don(g, 0, y, [(r, z), (r + .25, z + .15), (r + .25, z + .7), (r, z + .85)], kat_renk(TASP, .9), 30); mkubbe(g, y, r, z + 1.1, 3.4, MOR, n=34); boru_(g, y, r, 1.3, .4, 18)
    if g.kal(-3, .3, 3.5): sancak(g, -3.2, .75, 8.4, 1.3, 4.6, h('#3d4657'), RUZGAR, -.5)


@bina('kule_d', 30, 5.6, (0, 5.4), 5)
def _(g):   # ince mor kubbeli kule
    y, r = 5.4, 5.1; temel(g, daire(r, 26, yb=y), TASG); z = kat_kat(g, y, r, .35, 8, TASP, 3.1, 8, 1.2, yv=26); mkubbe(g, y, r, z + .4, 2.2, MOR, tas=.8, n=26)


@bina('kule_e', 24, 8, (0, 7.8), 6)
def _(g):   # kademeli: genis alt govde + daralan ust
    y, r = 7.8, 7.5; temel(g, daire(r, 30, yb=y), TASG); z = kat_kat(g, y, r, .35, 3, TASK, 3.1, 12, yv=30); sacakli(g, y, r, z + .2, TEAL, 1., bahce=False, n=30); doseme(g, daire(r - .4, 30, yb=y), z + .9, TASG); z = kat_kat(g, y, 5.2, z + .9, 4, TASK, 3., 8, kapi=False, yv=26); sacakli(g, y, 5.3, z + .2, TEAL, 1., ad='kule_e', n=26)


@bina('alcak_a', 13, 7.2, (0, 7), 7)
def _(g):   # uc katli genis yuvarlak ev, damda bahce
    y, r = 7, 6.7; temel(g, daire(r, 30, yb=y), TASG); z = kat_kat(g, y, r, .35, 3, TAS, 3., 11, yv=30); sacakli(g, y, r + .1, z + .2, TEAL, ad='alcak_a', n=30); feneri(g, 1.3, -.4, 2.6)


@bina('alcak_b', 11, 6.2, (0, 6), 8)
def _(g):   # iki kademe mavi-yesil catili yuvarlak ev
    y, r = 6, 5.6; temel(g, daire(r, 26, yb=y), TASG); z = kat_kat(g, y, r, .35, 2, TASP, 3., 9, yv=26); sacakli(g, y, r, z + .3, MAVI, 1.3, .9, False, n=26); doseme(g, daire(r - .4, 26, yb=y), z + 1.1, TASG); P = daire(3.4, 22, yb=y); duvar(g, P, z + 1.1, z + 2.6, TASK, cerceve(P, 7, 1., .6, z + 1.5, 'cam')); mkubbe(g, y, 3.4, z + 2.8, 1.7, YES, n=24); feneri(g, -1.3, -.4, 2.6)


@bina('kucuk', 8, 4.6, (0, 4.4), 9)
def _(g):   # kucuk yuvarlak ev, yesil kubbe
    y, r = 4.4, 4.1; temel(g, daire(r, 22, yb=y), TASG); z = kat_kat(g, y, r, .35, 2, TAS, 2.8, 7, 1.1, yv=22); mkubbe(g, y, r, z + .3, 1.9, YES, n=24)


@bina('koseli', 19, 7, (0, 5.6), 10)
def _(g):   # kosesi yuvarlatilmis blok: teal kirma cati, ustunde beyaz halka + baca
    P = yuvdik(11.6, 11., 1.1); Z = .35; temel(g, P, TASG)
    for k in range(4):
        z = Z + k * 3.2; L = cerceve(P, 14, 1.25, .75, z + 1.6, 'cam'); u = on_u(P); T_ = uzunluk(P)[-1]; L = [(u, z, 1.4, 2.3, 'kapi')] + [p for p in L if min(abs(p[0] - u), T_ - abs(p[0] - u)) > 1.6] if k == 0 else L; duvar(g, P, z, z + 3.2, TAS, L, alt=.82 if k == 0 else 1, ust=.94)
        if not g.uzak and k: duvar(g, otele(P, .1), z - .08, z + .1, kat_renk(TAS, .86), m=BETON, t=.1, alt=1, ust=1)
    z = Z + 12.8; y = 5.5; sacak(g, P, z + .3, TEAL, 1.2, .5); Q = otele(P, -.1); R_ = yuvdik(11.6 - 6, 11. - 6, .5, 3.); n = len(P)
    for i in range(n):
        a, b, c, d = Q[i], Q[(i + 1) % n], R_[(i + 1) % n], R_[i]; W = [V((*a, z + .3)), V((*b, z + .3)), V((*c, z + 1.7)), V((*d, z + 1.7))]; ce = sum(W, V((0, 0, 0))) / 4
        if g.kal(*ce): N = (W[1] - W[0]).cross(W[3] - W[0]); g.duz(W, KAYA, TEAL, N if N.z > 0 else -N)
    doseme(g, R_, z + 1.72, TASG); don(g, 0, y, [(3.7, z + 1.2), (3.7, z + 2.), (3.1, z + 2.), (3.1, z + 1.6)], h('#cfcabd'), 26, BETON, 1.)
    if g.kal(0, y, z + 4): g.silindir(0, y, z + 1.7, z + 4., 1.5, TASG, BETON, 18); g.silindir(0, y, z + 4., z + 4.3, 1.85, MOR, BETON, 18)


@bina('kosk', 6, 4.2, (0, 0), 11)
def _(g):   # meydan koskuu: dort yani acik, iki kademe cati, tezgah halkasi
    g.silindir(0, 0, 0, .3, 3.6, TASG, BETON, 24)
    for i in range(8): a = i * math.pi / 4 + .39; g.boru([(3. * math.sin(a), 3. * math.cos(a), .3), (3. * math.sin(a), 3. * math.cos(a), 3.1)], .14, AHSK, 8, AHSAP)
    don(g, 0, 0, [(2., .3), (2., 1.2), (1.5, 1.25), (1.5, .3)], AHS, 20, BETON, 1.); mkubbe(g, 0, 3.3, 3.2, 1.1, MAVI, tas=.7, n=24, uc=False); g.silindir(0, 0, 4.1, 4.7, 1.7, TASK, SIVA, 18); mkubbe(g, 0, 1.7, 4.8, .9, YES, tas=.5, n=20)


@bina('akademi', 15, 15, (0, 9.4), 15)
def _(g):   # akademi (2026-12-21): Kiri tas kulelerinin dilinde genis iki katli yuvarlak ders binasi, teal sacak + damda bahce; iki yanda mor kubbeli
    # kucuk kule (ogretmen odasi, kutuphane); onde 学 panolu giris, alcak tas duvarli talim avlusu: nisan tahtalari, silah sehpasi, ders siralari.
    # Avlunun ortasi BOS (gercek talim kuklalari oyunda oraya dogar).
    y, r = 9.4, 9.; temel(g, daire(r, 36, yb=y), TASG); z = kat_kat(g, y, r, .35, 2, TAS, 3.4, 14, 1.35, yv=36)
    don(g, 0, y, [(r, z), (r + .3, z + .2), (r + .3, z + .9), (r, z + 1.1)], kat_renk(TAS, .9), 36); sacakli(g, y, r + .1, z + 1.3, TEAL, ad='akademi', n=36)
    for s in (-1, 1):
        x = s * 11.6; zz = kat_kat(g, y + 1.5, 4.3, .35, 3, TASP, 3., 7, 1.1, kapi=False, x=x, yv=24); mkubbe(g, y + 1.5, 4.3, zz + .3, 2.1, MOR, x=x, n=24)
    levha(g, *cev(0, r + .05, y), 4.2, 2.1, 1, KREM); [feneri(g, s * 1.6, -.25, 2.7) for s in (-1, 1)]
    for s in (-1, 1): sancak(g, s * 3.4, .6, 6.6, 1.1, 3.6, h('#3d4657'), RUZGAR, -.5 * s)
    W, D0 = 16., -2.5; D1 = D0 - 20.   # talim avlusu: kapinin onunde 32 x 20
    avlu_duvar(g, TASG, [((-W, D1), (-3.2, D1)), ((3.2, D1), (W, D1)), ((-W, D1), (-W, D0)), ((W, D1), (W, D0))], 1.1, .45)
    for s in (-1, 1): g.silindir(s * 3.2, D1, -.4, 2.6, .5, TASG, BETON, 14); g.silindir(s * 3.2, D1, 2.6, 2.85, .68, TEAL, BETON, 14)
    [hedef_(g, x, D1 + 1.2) for x in (-13.5, -11.5, -9.5)]; silah_sehpa(g, 14.6, D0 - 3., 1.571); silah_sehpa(g, 14.6, D0 - 7., 1.571)
    for i in range(3):   # ders siralari (sol arka, golgelikte)
        g.kutu((-11.8, D0 - 3. - i * 1.6, .36), (4., .45, .08), PARCA, AHS, AHSAP); [g.kutu((-11.8 + q * 1.7, D0 - 3. - i * 1.6, .16), (.1, .4, .32), PARCA, AHSK, AHSAP) for q in (-1, 1)]
    tente(g, -11.8, D0 - 4.6, 3.2, 5.4, 5.6, h('#46696b'), .6)
    e.serit(g, -6., D1 + 3., 6., D0 - 3.)
    if g.yikik: e.talim_kuklasi(g, 2., D0 - 9., .5, True); e.talim_kuklasi(g, -2.5, D0 - 12., -.8, True)


@bina('hastane', 16, 13, (0, 7.4), 16)
def _(g):   # hastane (2026-12-21): acik renk uc katli koseli blok (Kiri tasi, teal kirma cati) + ortada yuvarlak giris kulesi (医 panosu, mor kubbe);
    # onde sedyeler, ilac sandiklari, kuruyan carsaflar, sifali ot rafi
    c = h('#d9d2c2'); P = yuvdik(22., 11., 1.6); Z = .35; temel(g, P, TASG); u = on_u(P); T_ = uzunluk(P)[-1]
    for k in range(3):
        z = Z + k * 3.3; L = cerceve(P, 22, 1.2, .85, z + 1.7, 'cam')
        L = [p for p in L if min(abs(p[0] - u), T_ - abs(p[0] - u)) > 3.6]; duvar(g, P, z, z + 3.3, kat_renk(c, 1 - .03 * k), L)
        if not g.uzak and k: duvar(g, otele(P, .1), z - .08, z + .1, kat_renk(TAS, .86), m=BETON, t=.1, alt=1, ust=1)
    sacak(g, P, Z + 9.9 + .3, TEAL, 1.1, .5); doseme(g, otele(P, -.2), Z + 10.5, TASG)
    y, r = -.4, 3.4; temel(g, daire(r, 24, yb=y), TASG); zz = kat_kat(g, y, r, .35, 4, c, 3.3, 6, 1.1, yv=24); mkubbe(g, y, r, zz + .3, 2.2, MOR, n=24)
    levha(g, *cev(0, r + .05, y), 7.6, 2.0, 0, KREM); [feneri(g, s * 1.3, y - r - .2, 2.7) for s in (-1, 1)]
    sedye(g, -6.4, -2.2, .1); sedye(g, -8.2, -2.3, -.05); carsaf(g, 7.4, -2.6, 4.6); carsaf(g, 7.4, -4.2, 4.6); ot_raf(g, 7.2, -.6); e.kup(g, 4.4, -1.8, 0, .34, .8)
    g.kutu((-10., -1.4, .3), (1., .7, .6), PARCA, AHS, AHSAP); g.kutu((-10., -1.4, .66), (1.06, .76, .1), PARCA, AHSK, AHSAP)


def kemer(g, w, b, yy, x=0., derin=3.4, sag=0.):   # on yuze oturan buyuk kemer: karanlik ic + tas cerceve
    m = 14; K = [(-w, 0.)] + [(-w * math.cos(math.pi * i / m), b - w + w * math.sin(math.pi * i / m)) for i in range(m + 1)] + [(w, 0.)]
    R = Matrix.Rotation(sag, 3, 'Z'); T = lambda a, d, e: V((x, 0, 0)) + R @ V((a, yy + d, e))
    if not g.kal(x, yy, b): return
    g.yuz([T(a, -.12, e) for a, e in K], PARCA, [(.625 + .1 * a / w, .375 - .1 + .2 * e / b) for a, e in K], (.22, .24, .3), tuple(R @ V((0, -1, 0))))
    for (a, e), (c, f) in zip(K, K[1:]):
        p, q = T(a, -.3, e), T(c, -.3, f); d = (q - p); L = d.length
        for k in range(max(1, int(L / 1.6))): s = p + d * ((k + .5) / max(1, int(L / 1.6))); ay = math.atan2(f - e, c - a); g.kutu(s, (L / max(1, int(L / 1.6)) * .97, 1.1, 1.5), BETON, kat_renk(TASG, .9 + .12 * ((k + int(a * 3)) % 2)), None, R @ Matrix.Rotation(-ay, 3, 'Y'))


@bina('mizukage', 47, 24, (0, 24), 12)
def _(g):   # kemerli dev kaide + yuvarlak salon: iki kademe mor kiremit, arada cam galeri
    y = 24.; P = daire(23.5, 8, yb=y); temel(g, P, TASG); duvar(g, P, .35, 20., TASG, (), alt=.8); duvar(g, otele(P, .5), 19.4, 21., kat_renk(TASG, 1.08), m=BETON, t=1.2, alt=1, ust=1); doseme(g, P, 20.3, TASG)
    on = y - 23.5 * math.cos(math.pi / 8)
    for k in range(8):
        if k in (0, 2, 6): a = k * math.pi / 4; R = Matrix.Rotation(a, 3, 'Z'); o = V((0, y, 0)) - R @ V((0, y, 0)); n0 = len(g.v); kemer(g, 7. if k == 0 else 4.6, 16.5 if k == 0 else 12., on, sag=a); [setattr(g.v[i], 'xyz', g.v[i] + o) for i in range(n0, len(g.v))]
    r = 19.; D = daire(r, 44, yb=y); duvar(g, D, 20.3, 30., TASG, cerceve(D, 14, 1.3, 1.3, 22.6, 'cam'), alt=.86); bant(g, 0, y, 24.9, r, .5, kat_renk(TASG, 1.05), .25, 44)
    don(g, 0, y, [(r - .1, 29.8), (r + 1.6, 30.), (r + 1.6, 30.3), (r - 2.4, 33.4)], MOR, 48, KAYA, .97); G = daire(r - 2.4, 44, yb=y); g.silindir(0, y, 33.2, 37.2, r - 3., h('#6f8791'), BETON, 44)
    if not g.uzak:
        for i in range(44): a = 2 * math.pi * i / 44; X, Y = cev(a, r - 2.6, y); g.kal(X, Y, 37) and g.kutu((X, Y, 35.2), (.28, .28, 4.), PARCA, AHSK, AHSAP, Matrix.Rotation(a, 3, 'Z'))
        [don(g, 0, y, [(r - 2.5, z), (r - 2.25, z), (r - 2.25, z + .25), (r - 2.5, z + .25)], AHSK, 44, BETON, 1.) for z in (33.3, 35.1, 36.9)]
    don(g, 0, y, [(r - 2.6, 37.1), (r - .4, 37.2), (r - .4, 37.6), (r - 2., 39.6), (r - 4.4, 41.6), (r - 4.6, 42.2)], MOR, 48, KAYA, .97); doseme(g, daire(r - 4.6, 44, yb=y), 42.2, kat_renk(MOR, .9))
    if g.kal(0, y - r, 27.5): X, Y = cev(0, r + .1, y); g.boru([(0, Y + .3, 27.7), (0, Y - .25, 27.7)], 2., h('#c8b978'), 26, DUZ, PARCA, None, True); g.boru([(0, Y + .2, 27.7), (0, Y - .32, 27.7)], 1.65, h('#56606a'), 26, DUZ, PARCA, None, True); [g.kutu((0, Y - .36, 27.7), (.22, .1, 3.), PARCA, h('#e6dcae'), DUZ, Matrix.Rotation(q * math.pi / 3, 3, 'Y')) for q in range(3)]


@bina('arena', 17, 50, (0, 0), 14)
def _(g):   # talim arenasi (profiller iceri/asagi yonlu yazilir: don yuzu o yone gore cevirir; 2026-12-21 ters yuz = seffaf duvar): yuvarlak tas tribun, dis duvarda kemer dizisi, ustte mor kiremit halka; iki giris
    bo = (-.13, .13); R0 = 33.
    don(g, 0, 0, [(R0 + .6, 2.6), (R0, 2.6), (R0, 0)], TASG, 60, SIVA, .9, bos=bo, kapak=False)
    for k in range(6): r = R0 + .6 + k * 2.1; z = 2.2 + k * 1.15; don(g, 0, 0, [(r + 2.1, z + 1.15), (r + 2.1, z), (r, z)], kat_renk(TASG, 1.0 + .06 * (k % 2)), 60, BETON, .96, bos=bo, kapak=False)
    z = 2.2 + 6 * 1.15; r = R0 + .6 + 12.6; don(g, 0, 0, [(r + 3.1, 0), (r + 3.1, z + 1.1), (r + 2.6, z + 1.1), (r + 2.6, z), (r, z)], TAS, 60, SIVA, .9, bos=bo, kapak=False)
    agiz(g, bo, tribun(R0, .6, 2.6, 2.2, 1.15, z, [(r + 2.6, z), (r + 2.6, z + 1.1), (r + 3.1, z + 1.1)]), TAS)
    if not g.uzak:
        for i in range(40):
            a = 2 * math.pi * (i + .5) / 40; X, Y = cev(a, r + 3.12, 0)
            if abs(((a + math.pi) % (2 * math.pi)) - math.pi) < .2 or not g.kal(X, Y, 4): continue
            M = Matrix.Rotation(a, 3, 'Z'); g.kutu((X, Y, 3.1), (3.4, .12, 4.6), BETON, h('#3c434c'), None, M); g.kutu((X, Y, 5.6), (4., .5, .5), BETON, TASG, None, M); X, Y = cev(a, r + 1.3, 0); i % 2 and g.kutu((X, Y, z + 1.9), (.35, .35, 3.8), BETON, AHSK, None, M)
    don(g, 0, 0, [(r - 1.6, z + 3.5), (r + 4., z + 3.2), (r + 4., z + 3.5), (r + 1.2, z + 5.)], MOR, 60, KAYA, .95, bos=bo); don(g, 0, 0, [(r + 1.2, z + 5.), (r - 1.6, z + 3.8), (r - 1.6, z + 3.5)], MOR, 60, KAYA, .95, bos=bo)
    for s in (-1, 1): X, Y = cev(s * .15, r + 1.5, 0); g.silindir(X, Y, 0, z + 4.6, 2.6, TAS, SIVA, 18); don(g, X, Y, [(3.4, z + 4.5), (3.4, z + 4.8), (0, z + 6.8)], MOR, 18, KAYA, .95)


@bina('rampa', 21, 26, (0, 30), 13)
def _(g):   # Mizukage kaidesine cikan genis tas yol: 60 m'de 20 m iner, altinda kemerler
    w, L, H0 = 4.2, 62., 20.3; n = 12
    for i in range(n):
        a, b = i / n, (i + 1) / n; z0, z1 = H0 * (1 - a), H0 * (1 - b); y0, y1 = L * a, L * b
        for sx in (-1, 1):
            N = (sx, 0, 0); g.duz([(sx * w, y0, -1), (sx * w, y1, -1), (sx * w, y1, z1), (sx * w, y0, z0)], SIVA, TASG, N); e0, e1 = z0 + 1., z1 + 1.; X0, X1 = sx * (w + .12), sx * (w - .55)
            g.duz([(X0, y0, z0 - .3), (X0, y1, z1 - .3), (X0, y1, e1), (X0, y0, e0)], BETON, kat_renk(TASG, 1.06), N); g.duz([(X1, y0, z0 - .1), (X1, y1, z1 - .1), (X1, y1, e1), (X1, y0, e0)], BETON, TASG, (-sx, 0, 0)); g.duz([(X0, y0, e0), (X0, y1, e1), (X1, y1, e1), (X1, y0, e0)], BETON, kat_renk(TASG, 1.1), (0, 0, 1))
        g.duz([(-w, y0, z0), (w, y0, z0), (w, y1, z1), (-w, y1, z1)], BETON, TASG, (0, 0, 1))
