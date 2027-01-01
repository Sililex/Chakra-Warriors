"""Sunagakure 2 bina tarifleri: B[ad](yikik) -> tek nesne. Ozgun tasarim; suna.png havasi: kum rengi kademeli silindir / kubbe kuleler,
cikintili halkalar, kucuk kare pencere siralari, duz damli kerpic evler, kirmizi golgelikler. On yuz -Y, ana kapi orijinde.
KOPRU[ad] = [merkez y, dis yaricap, z]: oyunda yuksek kopru bu halkaya baglanir."""
from govde import *


# ---------------------------------------------------------------- kuleler
@bina('kubbe_kule', 15.5, 5, (0, 4.7), None, 3)
def _(g):
    y, r, c = 4.7, 4.6, HARDAL; temel(g, daire(r, 24, yb=y)); tambur(g, y, r, .35, 4.2, c, 8, 2.1, True); bant(g, 0, y, 4.5, r, .55, kat_renk(c, .9)); tambur(g, y, r - .1, 5., 4.6, c, 9, 2.6); bant(g, 0, y, 9.5, r - .1, .5, kat_renk(c, .92), .25); kubbe(g, 0, y, 9.9, r - .25, 4.1, kat_renk(c, 1.06), 24, 8)
    bayrakli(g, y, r, .75, 9., 2., 4.6); borulu(g, y, r, -1.1, .4, 9.2); feneri(g, 1.2, -.4, 2.5)
    if g.kal(0, y, 14):
        g.boru([(0, y, 13.9), (0, y, 14.5), (0, y, 15.3)], .3, GRI, 10, DUZ, BETON, .06)


@bina('basamakli', 20, 7, (0, 6.6), None, 4)
def _(g):
    y, c = 6.6, ACIKK; temel(g, daire(6.5, 26, yb=y)); tambur(g, y, 6.5, .35, 4.6, c, 12, 2.5, True, n=26); bant(g, 0, y, 4.95, 6.5, .5, kat_renk(c, .9), n=26); tambur(g, y, 5.9, 5.4, 4.4, c, 13, 2.4, n=26); bant(g, 0, y, 9.8, 5.9, .5, kat_renk(c, .9), .45, 26, 1.1); tambur(g, y, 5., 10.2, 2., kat_renk(c, .98), 12, .7, n=26, pb=.7); omuz(g, 0, y, 12.2, 5., 3.2, 1.5, c, 26)
    tambur(g, y, 3.1, 13.5, 1.5, c, 8, .5, pb=.6); bant(g, 0, y, 15., 3.1, .35, kat_renk(c, .92), .35); omuz(g, 0, y, 15.35, 3.2, 1.8, 1.3, c); tambur(g, y, 1.75, 16.5, 1., c, 6, .35, pb=.4, n=16); bant(g, 0, y, 17.5, 1.75, .25, GRI, .2, 16); kubbe(g, 0, y, 17.7, 1.75, 1.3, c, 16, 4)
    bayrakli(g, y, 5.9, -.7, 9.4, 1.8, 3.8); borulu(g, y, 6.5, 1.2, .4, 4.6); feneri(g, -1.2, -.4, 2.5)


@bina('omuzlu', 17.5, 8, (0, 7.6), None, 5)
def _(g):   # alti genis terasli, ustu siskin omuzlu kule (resmin ortasindaki)
    y, c = 7.6, KIR; KOPRU['omuzlu'] = [y, 8.4, 7.75]; temel(g, daire(7.5, 28, yb=y)); tambur(g, y, 7.5, .35, 6.4, c, 13, 4.1, True, n=28); don(g, 0, y, [(7.45, 6.6), (8.4, 7.05), (8.4, 7.75), (4.6, 7.75)], kat_renk(GRI, 1.05), 28, BETON, .95)
    tambur(g, y, 5.1, 7.6, 3.1, c, 11, 1.9, ek=[(uzunluk(daire(5.1, 24, yb=y))[-1] * .98, 7.8, 1.2, 2.15, 'kapi')]); bant(g, 0, y, 10.6, 5.1, .3, kat_renk(c, .92), .3); omuz(g, 0, y, 10.85, 5.25, 2.8, 2.1, c, 24, 5); tambur(g, y, 2.6, 12.7, 1.6, c, 8, .6, pb=.6); don(g, 0, y, [(2.6, 14.2), (3.0, 14.4), (2.75, 15.6), (2.2, 15.95), (0, 16.0)], kat_renk(c, 1.08), 20)
    bayrakli(g, y, 7.5, -.62, 6.1, 2.1, 4.2); X, Y = cev(.62, 7.5, y); tente(g, X, Y, 3.3, 4.4, 2.6, KIRM, .7, .62); X, Y = cev(.62, 8.6, y); e.sandik(g, X - .6, Y - .4, 0, .9, .7, .6, .6); e.kup(g, X + .8, Y + .5, 0, .35, .85); borulu(g, y, 7.5, 1.7, .4, 6.2, .2); sutank(g, 5.9, y + 2.4, 7.75, .7, 1.2, 1.3)


@bina('ince_kule', 24, 4.6, (0, 4.4), None, 6)
def _(g):   # yuksek kule: halka yol + govdeye sarilan merdiven (kopru agina yuruyerek cikis)
    y, r, c = 4.4, 4.2, PEMBE; KOPRU['ince_kule'] = [y, 5.9, 8.7]; a0, a1 = 1.0, 4.35; aa = 2.2 / 8.35 * (a1 - a0); L = uzunluk(daire(r, 24, yb=y))[-1]; temel(g, daire(r, 24, yb=y)); tambur(g, y, r, .35, 8.4, c, 0, kapi=True, ek=[(L * u, z, .75, .75, 'cam') for u, z in ((.78, 3.), (.88, 3.), (.12, 3.), (.78, 6.1), (.88, 6.1), (.12, 6.1), (.97, 6.1))])
    halka_yol(g, 0, y, 8.7, r, 1.7, bos=(a1 - aa, a1)); sarmal(g, 0, y, r, .0, 8.7, a0, a1, 1.35); tambur(g, y, r - .25, 8.7, 5.6, c, 8, 3.3, ek=[(uzunluk(daire(r - .25, 24, yb=y))[-1] * .98, 8.75, 1.2, 2.2, 'kapi')]); bant(g, 0, y, 14.2, r - .25, .5, kat_renk(c, .9), .4); tambur(g, y, r - .5, 14.6, 4., c, 9, 2.1); bant(g, 0, y, 18.5, r - .5, .45, kat_renk(c, .9), .55); doseme(g, daire(r - .5, 24, yb=y), 18.95, CATIZ); tambur(g, y, 2.5, 18.9, 1.8, kat_renk(c, 1.05), 7, .7, pb=.55); bant(g, 0, y, 20.6, 2.5, .25, GRI, .25); kubbe(g, 0, y, 20.8, 2.5, 1.7, kat_renk(c, 1.08), 20, 5)
    feneri(g, -1.2, -.4, 2.5)
    if g.kal(0, y, 22):
        g.boru([(0, y, 22.4), (0, y, 24.4)], .05, AHSK, 5)


@bina('halkali_kule', 19, 5.6, (0, 5.4), None, 7)
def _(g):   # kopru dugumu: govde + halka yol + ust kule, duz dam
    y, r, c = 5.4, 5.2, KUMK; KOPRU['halkali_kule'] = [y, 7.0, 8.4]; temel(g, daire(r, 24, yb=y)); tambur(g, y, r, .35, 3.9, c, 10, 2.2, True); bant(g, 0, y, 4.2, r, .4, kat_renk(c, .9), .25); tambur(g, y, r - .05, 4.6, 3.9, c, 10, 1.9); halka_yol(g, 0, y, 8.4, r, 1.8)
    tambur(g, y, r - .3, 8.4, 4.2, c, 10, 2.5, ek=[(uzunluk(daire(r - .3, 24, yb=y))[-1] * .98, 8.45, 1.2, 2.2, 'kapi')]); don(g, 0, y, [(r - .35, 12.4), (r + .5, 12.7), (r + .5, 13.6), (r + .15, 13.65), (r + .15, 13.1), (r - 1, 13.1)], kat_renk(c, 1.03), 24); doseme(g, daire(r - .6, 24, yb=y), 13.08, CATIZ); tambur(g, y + .6, 2.4, 13.1, 2.6, kat_renk(c, .97), 6, 1.2, pb=.65); dam(g, y + .6, 2.4, 15.7, c, b=.4); dam_esya(g, y, 4.6, 13.1, 2); sutank(g, 0, y + .6, 15.8, .8, 1.3, 1.1)
    bayrakli(g, y, r, -.8, 8.0, 1.8, 3.6); borulu(g, y, r, 1.0, .4, 7.); borulu(g, y, r, 1.25, .4, 7., .12, BORUK)


@bina('duz_kule', 12.5, 5.3, (0, 5), None, 8)
def _(g):
    y, r, c = 5, 4.9, KIR; temel(g, daire(r, 24, yb=y)); tambur(g, y, r, .35, 5.2, c, 10, 3.2, True); bant(g, 0, y, 5.4, r, .5, kat_renk(c, .9), .3); don(g, 0, y, [(r - .1, 5.8), (r - .1, 8.4), (r - .9, 10.2)], c, 24); dam(g, y, r - .9, 10.1, c); dam_esya(g, y, 3.6, 10.15, 2)
    X, Y = cev(-.75, r, y); tente(g, X, Y, 3., 3.4, 2., KIRM, .6, -.75); borulu(g, y, r, .9, .4, 5., .2)
    for i in range(10):
        a = .2 + i * .6283; X, Y = cev(a, r - .06, y)
        if g.kal(X, Y, 7.2):
            g.kutu((X, Y, 7.2), (.8, .1, .8), PARCA, (1, 1, 1), CAM, Matrix.Rotation(a, 3, 'Z'))


@bina('borulu', 9.5, 5.8, (0, 5.5), None, 9)
def _(g):   # alcak genis tambur + basik kubbe, distan dirsekli kalin borular
    y, r, c = 5.5, 5.4, HARDAL; temel(g, daire(r, 26, yb=y)); tambur(g, y, r, .35, 3.6, c, 11, 1.9, True, n=26); bant(g, 0, y, 3.9, r, .9, kat_renk(c, 1.02), .35, 26); dam(g, y, r + .1, 4.8, c, b=.45, n=26); kubbe(g, 0, y, 4.8, 3.6, 2.4, ACIKK, 22, 6); bant(g, 0, y, 4.82, 3.6, .25, GRI, .25)
    for a in (-.9, 1.25, 2.4):
        X, Y = cev(a, r + .75, y); U, W = cev(a, 3.3, y); g.boru([(X, Y, 0), (X, Y, 4.9), (X, Y, 5.7), ((X * 3 + U) / 4, (Y * 3 + W) / 4, 5.95), (U, W, 5.95)], .24, BORU, 10); [g.boru([(X, Y, z - .12), (X, Y, z + .12)], .31, BORUK, 10) for z in (1.2, 3.2, 5.2)]
    sutank(g, -4.1, y + 1, 4.85, .6, 1., .9); feneri(g, 1.2, -.4, 2.5)


# ---------------------------------------------------------------- kubbe evler
@bina('kubbe_ev', 5.8, 4, (0, 3.7), None, 10)
def _(g):
    y, r, c = 3.7, 3.6, ACIKK; temel(g, daire(r, 22, yb=y)); tambur(g, y, r, .35, 2.7, c, 7, 1.2, True, n=22, pb=.7); bant(g, 0, y, 3., r, .3, kat_renk(c, .9), .28, 22); kubbe(g, 0, y, 3.25, r - .1, 2.4, kat_renk(c, 1.05), 22, 6); e.kup(g, 2.2, -.1, 0, .34, .8); g.kutu((0, -.5, 2.95), (1.9, 1.1, .14), PARCA, AHSK, AHSAP); [g.boru([(s * .8, -.95, 0), (s * .8, -.95, 2.9)], .06, AHSK, 6, AHSAP) for s in (-1, 1)]
    if g.kal(1.2, y + 1, 6):
        g.boru([(1.3, y + 1.4, 4.6), (1.3, y + 1.4, 6.1)], .22, kat_renk(c, .9), 8, DUZ, BETON)


@bina('ikiz_kubbe', 7.6, 6, (0, 4), None, 11)
def _(g):
    c = KIR; Q = dik(5.6, 4.6, .1); temel(g, Q); govde(g, Q, .35, 3.2, c, ikapi(Q, 0)); kdam(g, Q, 3.5, c, .45)
    for x, r, z, t in ((-4.1, 3.2, 3.6, 0), (4.3, 2.7, 2.7, 1)):
        y = 3.8; temel(g, daire(r, 20, x=x, yb=y)); tambur(g, y, r, .35, z, kat_renk(c, .97 + .06 * t), 7, 1.5, x=x, n=20, pb=.7); bant(g, x, y, z + .3, r, .3, kat_renk(c, .9), .28, 20); kubbe(g, x, y, z + .55, r - .1, r * .75, kat_renk(c, 1.06), 20, 6)
    kiris(g, Q, 3.1, 5); tente(g, 0, .1, 2.95, 2.6, 1.6, KIRM, .4); e.kup(g, -1.7, -.4, 0, .3, .7)


# ---------------------------------------------------------------- duz damli kerpic evler
@bina('kerpic_a', 6.4, 6, (0, 4.4), None, 12)
def _(g):   # tek kat, dam kulubesi, dam golgeligi, yandan merdiven
    c = KIR; P = dik(10, 8, .0, 1.6); temel(g, P); govde(g, P, .35, 3.5, c, ikapi(P, 0., cerceve(P, (4, 3, 4, 3), .8, .8, 2.))); kdam(g, P, 3.9, c); kiris(g, P, 3.4, 8); Q = dik(3.4, 3., 3.6, -.8); govde(g, Q, 4., 2.1, kat_renk(c, .95), cerceve(Q, (1, 0, 1, 1), .7, .7, 4.9), False); kdam(g, Q, 6.05, c, .3)
    T = [V((2.8, 6.6, 6.4)), V((5.6, 6.6, 6.2)), V((2.8, 3.8, 6.2)), V((5.6, 3.8, 6.4))]; [g.boru([V((p.x, p.y, 4.)), p], .06, AHSK, 5, AHSAP) for p in T]; tente(g, 4., 0, 3., 3.8, 2., KIRM, .6); g.kutu((4., -.9, .25), (3.4, 1.5, .5), PARCA, AHS, AHSAP); cubuk_merdiven(g, 6.6, 2., 0, 4.6, math.pi / 2)
    if g.kal(4.2, 5.2, 5.5):
        bez(g, T[:2], T[2:], h('#c98a5a'), sark=.2, alfa=(0, 0))


@bina('kerpic_b', 8.4, 5.6, (0, 4), None, 13)
def _(g):   # iki kat, ust kat iceri cekik
    c = HARDAL; P = dik(8.6, 8, 0, -1.4); temel(g, P); govde(g, P, .35, 3.6, c, ikapi(P, 0., cerceve(P, (3, 3, 3, 3), .8, .8, 2.))); kdam(g, P, 3.95, c, .45); Q = dik(5.6, 5., 2.8, -2.6); govde(g, Q, 4., 3.4, kat_renk(c, 1.04), [(4.4, 4.1, 1.1, 2.1, 'kapi')] + cerceve(Q, (2, 3, 3, 3), .75, .75, 5.6)[1:]); kdam(g, Q, 7.45, c, .5); kiris(g, Q, 7., 5); dam_esya(g, 5, 2.2, 7.55, 1, -2.6)
    tente(g, -3.6, 0, 3., 3.2, 1.8, KIRM, .55); sancak(g, 1.9, 0, 3.4, .9, 2.2, KIRMK, None); e.kup(g, 1.6, 1., 4.05, .3, .7); borulu_(g, 2.9, 3, .3, 3.4); feneri(g, -1.1, -.4, 2.6)


@bina('kerpic_c', 11.6, 6.4, (0, 4.8), None, 14)
def _(g):   # uc kademeli; her damda korkuluk, kirmizi tente, dukkan
    c = ACIKK; P = dik(11, 9, 0); temel(g, P); govde(g, P, .35, 3.7, c, ikapi(P, 0, [(2.2, .35, 2.6, 2.4, 'dukkan'), (8.8, .35, 2.6, 2.4, 'dukkan')] + cerceve(P, (3, 3, 4, 3), .8, .8, 2., kenarlar=(1, 2, 3)))); kdam(g, P, 4.05, c, .5); Q = dik(7.6, 6.8, 2.2, 1.5); govde(g, Q, 4.1, 3.4, kat_renk(c, .96), cerceve(Q, (4, 3, 4, 3), .8, .8, 5.6)); kdam(g, Q, 7.5, c, .5); S = dik(4.4, 4., 4.6, 2.9); govde(g, S, 7.6, 3., kat_renk(c, 1.03), cerceve(S, (2, 2, 2, 2), .75, .75, 8.9)); kdam(g, S, 10.6, c, .5)
    [tente(g, x, 0, 3.3, 3.2, 1.9, KIRM, .6) for x in (-3.3, 3.3)]; kiris(g, Q, 7.1, 7); sancak(g, 1.5, 2.2, 7.2, 1.2, 2.6, KIRM); e.sandik(g, -3.6, -.9, 0, .9, .6, .45, 0, [h('#c98a3a')]); e.cuval(g, -2.6, -.9, 0, .25, .42, e.KUM, h('#b5533f')); e.kup(g, 4.4, -.8, 0, .32, .75); cubuk_merdiven(g, -5.5, 5, 0, 4.6, -math.pi / 2)


@bina('yuvar_blok', 12.6, 6.6, (0, 4.8), None, 15)
def _(g):   # koseleri yuvarlak uc katli blok, cikintili halkalar, metal dam odasi
    P = yuvdik(11, 9.4, 2.4, n=6); z = .35; c = KIR2; temel(g, P); L = uzunluk(P)[-1]; u = on_u(P)
    for k in range(3):
        pen = [(L * (i + .5) / 16, z + 1.7, .8, .8, 'cam') for i in range(16)]
        if k == 0:
            pen = [(u, .35, 1.3, 2.25, 'kapi')] + [p for p in pen if min(abs(p[0] - u), L - abs(p[0] - u)) > 1.4]
        govde(g, P, z, 3.5, kat_renk(c, 1 + .04 * (k % 2)), pen); z += 3.5
        Q = otele(P, .32); duvar(g, Q, z - .22, z + .16, kat_renk(c, .92), m=BETON, t=.4, alt=1, ust=1); doseme(g, Q, z + .16, CATIZ)
    korkuluk(g, P, z + .1, c, .6, .34); dam_esya(g, 5, 3.4, z + .16, 1, 1.4); sancak(g, 3.2, 0, 10.5, 1.4, 3.1); borulu_(g, 5.5, 4, .3, 10., .18); tente(g, -3., 0, 3.1, 2.8, 1.8, KIRM, .55)
    if g.kal(-1, 5, z + 1):
        g.kutu((-1.4, 5., z + 1.1), (4.6, 3.6, 2.), PARCA, h('#b9b2a6'), IZGARA); g.kutu((-1.4, 5., z + 2.2), (5., 4., .2), PARCA, h('#a39a8c'), METAL)


@bina('dar_ev', 9.2, 4.6, (0, 4), None, 16)
def _(g):   # dar uc kat, pembemsi kerpic, balkon
    c = PEMBE; P = dik(5.8, 7.4, 0, -1.); temel(g, P); govde(g, P, .35, 3.3, c, ikapi(P, 0., cerceve(P, (2, 3, 2, 3), .75, .75, 1.9))); govde(g, P, 3.75, 2.9, kat_renk(c, 1.05), [(1.9, 3.85, 1.1, 2.1, 'kapi')] + cerceve(P, (2, 3, 2, 3), .75, .75, 5.2)[1:]); kdam(g, P, 6.7, c, .5); Q = dik(3., 3., 3.6, -.1); govde(g, Q, 6.8, 2., kat_renk(c, .95), cerceve(Q, (1, 1, 1, 1), .6, .6, 7.7), False); kdam(g, Q, 8.8, c, .3)
    if g.kal(-2, -.6, 4):
        g.kutu((-2., -.65, 3.75), (3., 1.3, .18), PARCA, AHS, AHSAP); [g.boru([(x, -.05, 2.9), (x, -1.15, 3.68)], .06, AHSK, 5, AHSAP) for x in (-3.2, -.8)]; [g.kutu((-2., -1.25, 3.85 + q), (3., .06, .06), PARCA, AHSK, AHSAP) for q in (.45, .9)]; [g.kutu((-3.45 + i * .58, -1.25, 4.28), (.06, .06, .9), PARCA, AHSK, AHSAP) for i in range(6)]; e.kumas(g, -2.9, -2., -1.3, 4.76, .75, h('#c98a3a')); e.saksi(g, -.8, -1., 3.84, .16, .22, h('#a5654a'))
    kiris(g, P, 6.3, 5); e.kup(g, -3.2, -.5, 0, .32, .75)


@bina('kose_ev', 7.8, 6.2, (0, 4), None, 17)
def _(g):   # L bicimli avlulu ev + kose kubbesi
    c = KUMK; P = dik(6.4, 8, 0, -1.); temel(g, P); govde(g, P, .35, 3.4, c, ikapi(P, 0, cerceve(P, (3, 0, 3, 3), .8, .8, 1.9))); kdam(g, P, 3.8, c, .5); y, r, x = 5., 2.9, 3.8; temel(g, daire(r, 20, x=x, yb=y)); tambur(g, y, r, .35, 5., kat_renk(c, 1.05), 7, 3., x=x, n=20); bant(g, x, y, 5.1, r, .35, kat_renk(c, .9), .3, 20); kubbe(g, x, y, 5.4, r - .1, 2.2, kat_renk(c, 1.1), 20, 6)
    avlu_duvar(g, c, [((2.5, .2), (6.5, .2)), ((6.5, .2), (6.5, 3.))]); e.kup(g, 3.2, 1.2, 0, .36, .85); e.saksi(g, 4.4, 1.1, 0, .3, .4, h('#b9794f')); tente(g, -2.6, 0, 2.95, 2.6, 1.6, KIRM, .5); kiris(g, P, 3.35, 6); dam_esya(g, 4, 2.4, 3.92, 2, -1)


# ---------------------------------------------------------------- islevli binalar
@bina('kazekage', 50, 26, (0, 26.25), -.9, 20)
def _(g):
    """buyuk yuvarlak ana bina: genis taban, daralan govde, pencere halkasi, cikintili sacak, egik ust, fener kulesi; nobet yeri, ilan panosu, sancaklar"""
    S_ = (g.H, g.R, g.o); g.H, g.R, g.o = 34, 18, (0, 17.5); y, c, n = 17.5, HARDAL, 40; P = daire(17.2, n, yb=y); L = uzunluk(P)[-1]; temel(g, P); duvar(g, P, .35, 6., kat_renk(c, .97), [(L * (n - .5) / n, .35, 2.6, 3.4, 'kapi')] + [p for p in sira(P, 26, 3., .95) if 2.6 < p[0] < L - 4], ust=.9); don(g, 0, y, [(17.1, 5.7), (17.9, 6.1), (17.9, 6.9), (15.6, 6.95)], kat_renk(GRI, 1.05), n, BETON, 1.)
    KOPRU['kazekage'] = [y * 1.5, 17.9 * 1.5, 6.95 * 1.5]; don(g, 0, y, [(15.5, 6.9), (15.35, 10.), (15.0, 14.), (14.7, 17.4)], c, n); Q = daire(14.75, n, yb=y); duvar(g, Q, 17.4, 19.4, c, sira(Q, 30, 17.95, .85), alt=1, ust=.95); don(g, 0, y, [(14.7, 19.2), (16., 19.6), (16., 20.6), (15.7, 20.65), (15.7, 20.2), (13.3, 20.2)], kat_renk(GRI, 1.04), n, BETON, 1.)
    don(g, 0, y, [(13.5, 20.2), (13.1, 21.4), (11.6, 23.8), (10.4, 24.5), (4., 24.9), (3.3, 24.9)], kat_renk(c, 1.06), n); tambur(g, y, 3.4, 24.8, 2.6, c, 10, 1.1); bant(g, 0, y, 27.4, 3.4, .35, GRI, .4); omuz(g, 0, y, 27.7, 3.3, 1.9, 1.2, c); tambur(g, y, 1.9, 28.8, 1.5, c, 7, .5, pb=.5, n=16); kubbe(g, 0, y, 30.3, 1.9, 1.2, ACIKK, 16, 4)
    levha(g, 0, y - 15.2, 12.4, 5.2, RUZGAR, kat_renk(KIR, 1.02)); f = lambda a, r, z: V((*cev(a, r + .08, y), z + .05))
    if g.kal(0, y - 12, 22) and not g.kati:   # egik ustte kirmizi serit
        for s in range(4):
            a0, a1 = -.16 + s * .08, -.08 + s * .08
            for (r0, z0), (r1, z1) in (((13.1, 21.4), (11.6, 23.8)), ((11.6, 23.8), (10.4, 24.5))):
                g.yuz([f(a0, r0, z0), f(a1, r0, z0), f(a1, r1, z1), f(a0, r1, z1)], PARCA, g.at(BEZ, s / 4, 0, (s + 1) / 4, 1), KIRM, (0, -1, 1))
    [bayrakli(g, y, 15.4, a, 16.4, 2.6, 7.4) for a in (-.62, .62, 1.6, -1.6)]; [borulu(g, y, 17.2, a, .4, 5.4, .22) for a in (1.1, -1.25, 2.6)]; sutank(g, *cev(-1.1, 14.6, y), 20.2, .9, 1.6, 1.6); sutank(g, *cev(1.5, 6.5, y), 24.7, .7, 1.2, 1.2)
    for a, b in ((2.2, 2.6), (3.6, 4.1), (4.9, 5.2)):
        g.boru([(*cev(a, 8, y), 24.5), (*cev(a, 8, y), 26.6), (*cev(b, 8, y), 26.6), (*cev(b, 8, y), 24.5)], .16, BORUK, 8)
    for p in g.v:   # govde 1.5 kat; avlu esyasi insan olcusunde kalir
        p *= 1.5
    g.H, g.R, g.o = S_; y_ = g.yikik
    if y_:   # iri duvar / doseme bloklari: yigin binanin boyuna yarasir
        g.yikik = False; u = V((g.yon[0], g.yon[1], 0)); w = V((-u.y, u.x, 0))
        for i in range(26):
            q = V((0, 26.25, 0)) + u * g.r.uniform(2, 33) + w * g.r.uniform(-17, 17); a, b, d_ = g.r.uniform(1.6, 4.6), g.r.uniform(1.4, 3.4), g.r.uniform(.5, .95); M_ = Matrix.Rotation(g.r.uniform(0, 6.28), 3, 'Z') @ Matrix.Rotation(g.r.uniform(-.55, .55), 3, 'X') @ Matrix.Rotation(g.r.uniform(-.4, .4), 3, 'Y')
            if abs(q.x) < 4.5 and q.y < 6:
                continue
            g.kutu((q.x, q.y, .5 + g.r.uniform(0, .8)), (a, d_, b) if i % 3 else (a, b, d_), SIVA if i % 4 else BETON, kat_renk(c if i % 4 else GRI, g.r.uniform(.7, .95)), None, M_)
        g.yikik = y_
    [g.kutu((0, -.5 - i * .5, .4 - i * .14), (6.4 + i * 1., .6, .3), BETON, GRI) for i in range(3)]; nobet(g, -6., -2.2); nobet(g, 6., -2.2); ilan(g, 11., 1.2, .4); [bayrak_direk(g, s * 4.2, -3.6, 5.6) for s in (-1, 1)]; [feneri(g, s * 2., -.45, 3.2) for s in (-1, 1)]; silah_sehpa(g, -10.4, .4, -.4); [e.saksi(g, s * 4.6, -1., 0, .5, .6, h('#a5654a')) for s in (-1, 1)]


@bina('akademi', 13, 12, (0, 7), 2.2, 21)
def _(g):
    """ders binasi: yuvarlak salon + iki kanat. Sag onde kum sahasi BOS kalir (gercek talim kuklalari oyunda oraya dogar); kenarda nisan tahtalari,
    silah sehpasi, golgelikli ders siralari, alcak avlu duvari"""
    y, c = 7.4, KIR; temel(g, daire(7.2, 28, yb=y)); tambur(g, y, 7.2, .35, 4., c, 14, 2.2, True, n=28); bant(g, 0, y, 4.2, 7.2, .5, kat_renk(c, .9), .4, 28); tambur(g, y, 6.7, 4.7, 3.4, kat_renk(c, 1.03), 14, 1.5, n=28); bant(g, 0, y, 8., 6.7, .4, kat_renk(c, .9), .4, 28); omuz(g, 0, y, 8.4, 6.6, 3., 2.4, c, 28, 5); tambur(g, y, 2.9, 10.7, 1.4, c, 8, .5, pb=.55); kubbe(g, 0, y, 12.1, 2.9, 1.3, ACIKK, 20, 5)
    for s in (-1, 1):
        P = dik(6., 6.4, 4., s * 9.2); temel(g, P); govde(g, P, .35, 3.6, kat_renk(c, .96), cerceve(P, (3, 2, 3, 2), .85, .85, 2.)); kdam(g, P, 3.95, c); kiris(g, P, 3.55, 6); e.kup(g, s * 10.8, 8.6, 4.07, .32, .75)
    levha(g, *cev(0, 6.75, y), 6.4, 2., 1, KREM); bayrakli(g, y, 6.7, -.75, 7.8, 1.5, 3.1); bayrakli(g, y, 6.7, .75, 7.8, 1.5, 3.1); [feneri(g, s * 1.2, -.3, 2.6) for s in (-1, 1)]
    e.serit(g, 3.2, -10.4, 12.2, -1.4); [hedef_(g, x, -.7) for x in (7.0, 8.7, 10.4)]; silah_sehpa(g, 11.4, 1.6, 0); silah_sehpa(g, -11.6, -5., 1.571); tente(g, -8.2, 4., 3.2, 4.6, 2.6, KIRM, .6)
    if g.yikik:
        e.talim_kuklasi(g, 6., -4., .5, True); e.talim_kuklasi(g, 9.5, -6.5, -.8, True)
    for i in range(2):
        g.kutu((-8.2, 2.6 - i * 1.5, .34), (3.6, .4, .08), PARCA, AHS, AHSAP); [g.kutu((-8.2 + s * 1.5, 2.6 - i * 1.5, .15), (.1, .36, .3), PARCA, AHSK, AHSAP) for s in (-1, 1)]
    avlu_duvar(g, c, [((-13., -11.5), (-2.9, -11.5)), ((2.9, -11.5), (13., -11.5)), ((-13., -11.5), (-13., 3.6)), ((13., -11.5), (13., 3.6))], 1.2, .4)
    for s in (-1, 1):
        g.silindir(s * 2.6, -11.5, -.4, 3.2, .55, c, SIVA, 14); g.silindir(s * 2.6, -11.5, 3.2, 3.45, .72, GRI, BETON, 14); kubbe(g, s * 2.6, -11.5, 3.4, .6, .5, ACIKK, 14, 4)


@bina('kukla', 9, 7, (0, 5), None, 22)
def _(g):
    """kukla atolyesi: golgelikte tezgah ve yatan yarim kukla, kazikta duran eksik kuklalar, askida parcalar, kutuk yigini"""
    c = KUMK; P = dik(11, 8.6, 0); temel(g, P); govde(g, P, .35, 4., c, ikapi(P, 0, [(2.1, .35, 3., 2.6, 'dukkan'), (9., 2.2, .9, .9, 'cikinti')] + cerceve(P, (3, 3, 3, 3), .8, .8, 2.4, kenarlar=(1, 2, 3)))); kdam(g, P, 4.35, c); y, r = 5., 3.1; tambur(g, y, r, 4.4, 2.6, kat_renk(c, 1.05), 8, 1.2, n=20, pb=.7); bant(g, 0, y, 6.9, r, .3, GRI, .3, 20); kubbe(g, 0, y, 7.15, r - .1, 1.8, kat_renk(c, 1.1), 20, 5); sancak(g, 1.9, 0, 4.2, 1.3, 2.5, h('#8a4a52'), 2)
    tente(g, -3.6, 0, 3.4, 4., 2.8, h('#a8783f'), .7); g.kutu((-3.6, -1.7, .84), (2.6, .9, .08), PARCA, AHS, AHSAP); [g.kutu((-3.6 + a * 1.15, -1.7 + b * .36, .4), (.1, .1, .8), PARCA, AHSK, AHSAP) for a in (-1, 1) for b in (-1, 1)]; Z = Matrix.Identity(3)
    if not g.yikik:
        e.kutuk_govde(g, (-4.5, -1.7, 1.06), Matrix.Rotation(1.571, 3, 'Y') @ Matrix.Rotation(1.571, 3, 'Z'), .95, kol=False)
    [g.boru([(-2.75 + i * .14, -1.9, .9), (-2.65 + i * .14, -1.5, .9)], .022, (AHSK, h('#8f9296'))[i % 2], 5) for i in range(4)]
    for x, q, b, kf, ko in ((3.7, -.8, 1.2, True, True), (5., -.8, 1.15, True, False), (4.4, -2., 1.05, False, True)):
        e.kutuk_govde(g, (x, q, 0), Matrix.Rotation(.3 * (x - 4), 3, 'Z') @ (Matrix.Rotation(-1.45, 3, 'X') if g.yikik and x != 5. else Z), b, g.r.choice((h('#c79a62'), h('#b5855a'), h('#d2ab78'))), kf, ko); g.boru([(x, q + .2, 0), (x, q + .2, 1.2)], .035, AHSK, 5, AHSAP)
    [g.boru([(6.3, q, 0), (6.3, q, 2.5)], .06, AHSK, 6, AHSAP) for q in (.6, 4.4)]; g.boru([(6.3, .5, 2.4), (6.3, 4.5, 2.4)], .05, AHSK, 6, AHSAP)
    for i in range(7):   # parca askisi: kollar, bacaklar, baslar
        q = .95 + i * .5; g.boru([(6.3, q, 2.36), (6.3, q, 2.1)], .012, KUM_, 4)
        if i % 3 == 2:
            g.boru([(6.3, q, 2.1), (6.3, q, 1.86)], .13, h('#c79a62'), 9, AHSAP, PARCA, .1)
        else:
            g.boru([(6.3, q, 2.1), (6.3, q, 1.75)], .06, h('#c79a62'), 7, AHSAP, PARCA, .05); e.top(g, (6.3, q, 1.72), .055, AHSK); g.boru([(6.3, q, 1.7), (6.3, q - .05, 1.35)], .05, h('#b5855a'), 7, AHSAP, PARCA, .035)
    for i in range(7):
        j = 0 if i < 4 else 1; q = .8 + (i - 4 * j) * .42 + .2 * j; g.boru([(-6.1, q, .2 + j * .36), (-7.2, q, .2 + j * .36)], .2, kat_renk(h('#a88a68'), g.r.uniform(.8, 1.05)), 9, AHSAP, PARCA, None, True)


@bina('hastane', 11.5, 9, (0, 6), None, 23)
def _(g):
    """hastane: kirec beyazina yakin iki kat + yuvarlak giris; sedyeler, ilac masasi, kuruyan carsaf, ot sergisi"""
    c, t = h('#e6dcc2'), h('#4f8a86'); P = yuvdik(15, 8.6, 1.6, 2., n=4); L = uzunluk(P)[-1]; temel(g, P); z = .35
    for k in range(2):
        govde(g, P, z, 3.6, c, [(L * (i + .5) / 20, z + 1.7, .85, .85, 'cam') for i in range(20)]); z += 3.6; Q = otele(P, .28); duvar(g, Q, z - .2, z + .16, t, m=BETON, t=.4, alt=1, ust=1); doseme(g, Q, z + .16, CATIZ)
    korkuluk(g, P, z + .1, c, .5, .3); y, r = 3.4, 3.2; temel(g, daire(r, 22, yb=y)); tambur(g, y, r, .35, 8.4, kat_renk(c, 1.03), 8, 5.6, True, n=22); bant(g, 0, y, 8.6, r, .4, t, .35, 22); kubbe(g, 0, y, 8.95, r - .1, 2.2, kat_renk(c, 1.05), 22, 6); levha(g, *cev(0, r, y), 4.6, 1.7, 0, h('#e9e4d6')); tente(g, 0, .0, 3.2, 3.6, 2., h('#d9cfb4'), .5)
    sedye(g, -4.4, -.4, .15); sedye(g, -5.7, -.5, -.05); g.kutu((-7.1, .4, .25), (.9, .6, .5), PARCA, AHS, AHSAP); [g.boru([(-7.3 + i * .22, .4, .5), (-7.3 + i * .22, .4, .75)], .07, (t, h('#b9794f'), h('#e9e4d6'))[i], 8, DUZ, PARCA, .05) for i in range(3)]
    carsaf(g, 5.6, -1., 4.6); carsaf(g, 5.6, -2.4, 4.6); ot_raf(g, 5.4, .9); e.kup(g, 2.6, -.2, 0, .34, .8); [feneri(g, s * 1.3, -.5, 2.7) for s in (-1, 1)]


@bina('silahci', 8.6, 6.4, (0, 4.6), None, 24)
def _(g):   # silahci: ocak bacasi, ors, bileme tasi, silah sehpalari, su ficisi
    c = KAHVE; P = dik(9.6, 8, 0); temel(g, P); govde(g, P, .35, 3.8, c, ikapi(P, 0, [(1.9, .35, 2.4, 2.4, 'dukkan'), (8.2, 2., .8, .8, 'cam')] + cerceve(P, (3, 3, 3, 3), .8, .8, 2.2, kenarlar=(1, 2, 3)))); kdam(g, P, 4.15, c); Q = dik(4.4, 4., 3.2, -2); govde(g, Q, 4.2, 2.6, kat_renk(c, 1.05), cerceve(Q, (2, 2, 2, 1), .7, .7, 5.4)); kdam(g, Q, 6.85, c, .4); g.silindir(3.2, 6, 4.2, 8.2, .75, kat_renk(c, .85), SIVA, 14, .5); g.silindir(3.2, 6, 8.1, 8.35, .65, GRI, BETON, 14)
    tabela(g, 1.35, -.1, 3.1, .6, 1.8, KREM, 2); tente(g, -2.9, 0, 3.1, 3.4, 2., KIRM, .6); tente(g, 3.6, 0, 3.1, 2.8, 2.4, h('#a8783f'), .6); ors(g, 3., -1.2); bileme(g, 4.5, -.9); silah_sehpa(g, 6.2, 1.8, math.pi / 2); silah_sehpa(g, -6.2, 1.8, -math.pi / 2); e.fici(g, 2.2, -.5, 0, .3, .75, AHS, True); e.sandik(g, -3.6, -.9, 0, .9, .6, .5)
    if not g.yikik:
        [g.boru([(-3.9 + i * .36, .15, 1.36), (-3.9 + i * .36, -.08, 1.37)], .03, h('#565b60'), 4, METAL, PARCA, .005) for i in range(6)]


@bina('han', 12.6, 7.4, (0, 5), None, 25)
def _(g):   # han: iki kat + kubbeli ust; golgelikte sofra, fenerler, kupler
    c = HARDAL; P = yuvdik(12, 9.4, 2., n=5); L = uzunluk(P)[-1]; u = on_u(P); temel(g, P); z = .35
    for k in range(2):
        pen = [(L * (i + .5) / 18, z + 1.5, .85, .95, 'cam') for i in range(18)]
        if k == 0:
            pen = [(u, .35, 1.6, 2.4, 'kapi')] + [p for p in pen if min(abs(p[0] - u), L - abs(p[0] - u)) > 1.6]
        govde(g, P, z, 3.6, kat_renk(c, 1 + .04 * k), pen); z += 3.6
    y, r = 5.2, 3.6; kdam(g, P, z, c, .6); tambur(g, y, r, z + .1, 2.6, kat_renk(c, 1.05), 9, 1.2, n=22); bant(g, 0, y, z + 2.6, r, .3, GRI, .3, 22); kubbe(g, 0, y, z + 2.85, r - .1, 2., ACIKK, 22, 6); tabela(g, 2.1, -.1, 3.6, .75, 2.4, KREM, 0); [feneri(g, s * 1.4, -.4, 2.7) for s in (-1, 1)]; tente(g, 0, 0, 3.3, 3.4, 1.8, KIRM, .5)
    tente(g, -4., .0, 3., 2.8, 2.6, KIRM, .5); g.silindir(-4., -1.4, 0, .42, .5, AHS, PARCA, 12); [g.boru([(-4. + a, -1.4 + b, .03), (-4. + a, -1.4 + b, .18)], .24, KIRMK, 9, BEZ, PARCA, None, True) for a, b in ((.85, 0), (-.85, .1))]; e.kup(g, 3.6, -.3, 0, .36, .9); e.kup(g, 4.35, -.1, 0, .28, .6)
    if not g.yikik:
        e.kilim(g, -4., -1.4, 2.4, 1.6, h('#2f6f78'))


@bina('lokanta', 7.2, 6, (0, 4.4), None, 26)
def _(g):   # acik ocakli lokanta: genis tezgah, tabureler, ocak, kupler
    c = KIR; P = dik(9.6, 7.6, 0, -2.9); temel(g, P); govde(g, P, .35, 3.6, c, ikapi(P, 0., [(3.6, .35, 4.6, 2.5, 'dukkan')] + cerceve(P, (1, 3, 3, 3), .8, .8, 2.1, kenarlar=(1, 2, 3)))); kdam(g, P, 3.95, c); kubbe(g, -4.5, 4.2, 4., 2.4, 1.7, ACIKK, 20, 5); g.silindir(-.4, 5.4, 4, 6.8, .6, kat_renk(c, .85), SIVA, 12, .42); g.silindir(-.4, 5.4, 6.7, 6.95, .55, GRI, BETON, 12); tente(g, -4.1, 0, 3.3, 5., 2.3, KIRM, .6); tabela(g, -4.1, -.1, 3.5, 3., .56, KREM, 0)
    for i in range(4):
        x = -5.7 + i * 1.05; g.silindir(x, -.75, 0, .45, .2, AHSK, PARCA, 9); g.silindir(x, -.75, .45, .52, .24, KIRMK, PARCA, 9)
        if not g.yikik:
            g.boru([(x, .1, 1.37), (x, .1, 1.48)], .09, h('#e9e4d6'), 9, DUZ, PARCA, .14)
    [e.kumas(g, -6.1 + i * 1.4, -4.9 + i * 1.4, -.1, 2.82, .5, KIRMK) for i in range(3)]; e.kup(g, 2.5, .6, 0, .42, 1.); e.kup(g, 2.6, 1.6, 0, .36, .8); g.silindir(-8.5, 1.4, 0, .8, .55, kat_renk(KAHVE, .85), SIVA, 12); g.silindir(-8.5, 1.4, .78, .84, .34, h('#c85a2a'), PARCA, 12); feneri(g, 1.2, -.4, 2.7)


@bina('terzi', 7.4, 5.6, (0, 4), None, 27)
def _(g):   # terzi / kumasci: boyali kumas askilari, top kumaslar, boya kupleri
    c, t = PEMBE, h('#2f6f78'); P = dik(8.4, 7.4, 0); temel(g, P); govde(g, P, .35, 3.6, c, ikapi(P, -.0, [(1.6, .35, 2.2, 2.4, 'dukkan'), (7., 2., .8, .8, 'cam')] + cerceve(P, (3, 3, 3, 3), .8, .8, 2.1, kenarlar=(1, 2, 3)))); kdam(g, P, 3.95, c); tambur(g, 4., 2.5, 4., 1.9, kat_renk(c, 1.06), 7, .8, x=1., n=18, pb=.65); dam(g, 4., 2.5, 5.9, c, 1., .4, 18); tabela(g, 1.35, -.1, 3., .55, 1.7, KREM, 3); tente(g, -2.6, 0, 3.05, 3., 1.8, t, .55); carsaf(g, 3.8, -1.1, 3.4, 0, (KIRM, t, h('#c98a3a'))); carsaf(g, 5.9, 2.8, 3.6, math.pi / 2, (h('#c98a3a'), h('#7a4a5a'), h('#e6ddc6')))
    for i in range(5):
        x = -3.4 + i * .3; g.boru([(x, -1., .18), (x, -.35, .18)], .13, (KIRM, t, h('#c98a3a'), h('#7a4a5a'), KIRMK)[i], 9, BEZ, PARCA, None, True)
    [e.kup(g, x, -.2, 0, .3, .5, k) for x, k in ((-4.9, t), (-5.5, KIRMK))]; dam_esya(g, 4, 2, 4.07, 1, -2.4)


@bina('eczane', 7.4, 5.4, (0, 4), None, 28)
def _(g):   # sifali ot dukkani: yuvarlak, yesil ayrintili, kuruyan ot raflari
    y, r, c, t = 4.4, 4.3, ACIKK, h('#6f8a62'); temel(g, daire(r, 22, yb=y)); tambur(g, y, r, .35, 3.4, c, 9, 1.7, True, n=22); bant(g, 0, y, 3.6, r, .35, t, .35, 22); omuz(g, 0, y, 3.95, r, 2., 1.8, c, 22); tambur(g, y, 1.9, 5.6, .9, c, 6, .3, pb=.4, n=16); kubbe(g, 0, y, 6.5, 1.9, 1., kat_renk(c, 1.06), 16, 4); tabela(g, 1.25, -.15, 2.5, .55, 1.6, KREM, 1); X, Y = cev(-.8, r, y); tente(g, X, Y, 2.9, 3., 1.7, t, .5, -.8); ot_raf(g, 3.9, -.6); e.kup(g, -1.5, -.4, 0, .28, .62); e.saksi(g, -4., .2, 0, .3, .4); e.saksi(g, -4.6, .9, 0, .24, .32)


@bina('arsiv', 13.5, 6.6, (0, 6), None, 29)
def _(g):   # kitaplik / arsiv: sagir govde, ince yarik pencereler, kat halkalari, ilan panosu
    y, r, c = 6., 5.8, KIR2; P = daire(r, 28, yb=y); L = uzunluk(P)[-1]; temel(g, P); duvar(g, P, .35, 8.4, c, girisli(P, [(L * (i + .5) / 16, 2.8 + 3. * k, .42, 1.6, 'cam') for i in range(16) for k in range(2)]), ust=.92); bant(g, 0, y, 5., r, .22, kat_renk(c, .9), .18, 28); bant(g, 0, y, 8.3, r, .5, GRI, .5, 28, 1.4); tambur(g, y, 4.6, 8.7, 2.2, kat_renk(c, 1.04), 12, .8, n=24, pb=.65); bant(g, 0, y, 10.8, 4.6, .3, GRI, .3); kubbe(g, 0, y, 11.05, 4.5, 2.4, kat_renk(c, 1.07), 24, 7); sancak(g, 0, .1, 7.8, 1.6, 3.6, KIRMK, 3); [e.saksi(g, s * 1.7, -.4, 0, .34, .5) for s in (-1, 1)]; ilan(g, 5., -.4, .3); [feneri(g, s * 1.25, -.4, 2.8) for s in (-1, 1)]


@bina('karakol', 11, 6, (0, 4.6), None, 30)
def _(g):   # nobetci karakolu: gozetleme kulesi, silah sehpasi, ilan panosu, nobet yeri
    c = KUMK; P = dik(9, 8, 0); temel(g, P); govde(g, P, .35, 3.8, c, ikapi(P, 0, cerceve(P, (4, 3, 4, 3), .7, .7, 2.3))); kdam(g, P, 4.15, c, .7); y, r, x = 5., 2.2, 2.; tambur(g, y, r, 4.2, 4.6, kat_renk(c, 1.04), 6, 3., x=x, n=18, pb=.65); doseme(g, daire(r, 18, x=x, yb=y), 8.78, CATIZ); halka_yol(g, x, y, 8.8, r, .9, GRI, 18, True); [g.boru([(x + 1.8 * math.cos(a), y + 1.8 * math.sin(a), 8.8), (x + 1.8 * math.cos(a), y + 1.8 * math.sin(a), 10.6)], .08, AHSK, 6, AHSAP) for a in (.78, 2.36, 3.93, 5.5)]; kubbe(g, x, y, 10.6, 2.3, .9, KIRM, 16, 3)
    sancak(g, -2.8, 0, 3.9, 1.2, 2.6); silah_sehpa(g, 3.2, -.7); ilan(g, -5.9, .6, -.4); nobet(g, 5.8, 2.6); [feneri(g, s * 1.2, -.4, 2.7) for s in (-1, 1)]


@bina('gazino', 10.4, 7, (0, 5.6), None, 31)
def _(g):   # eglence evi: iki kademe tambur, kirmizi sacak, cok fener, oyun masasi
    y, c = 5.8, HARDAL; temel(g, daire(5.6, 26, yb=y)); tambur(g, y, 5.6, .35, 4., c, 11, 2., True, n=26); don(g, 0, y, [(5.5, 4.2), (6.5, 4.5), (6.5, 4.9), (4., 4.9)], KIRMK, 26, BETON, 1.); tambur(g, y, 4.3, 4.8, 2.6, kat_renk(c, 1.06), 10, 1.2); don(g, 0, y, [(4.2, 7.2), (5., 7.5), (5., 7.8), (4.1, 7.9)], KIRMK, 24, BETON, 1.); kubbe(g, 0, y, 7.8, 4.2, 2.3, ACIKK, 24, 6); tente(g, 0, .1, 3.3, 3.6, 2.2, KIRM, .5)
    for i in range(9):
        X, Y = cev(-1.2 + i * .3, 6.35, y); fener(g, X, Y, 3.95, .19, h('#e2703a') if i % 2 else h('#e9b45a'))
        if not g.uzak:
            g.boru([(X, Y, 4.2), (X, Y, 4.5)], .012, AHSK, 4)
    [bayrakli(g, y, 5.6, a, 3.7, 1.2, 2.4, h('#2f6f78'), None) for a in (-.95, .95)]; g.silindir(-3.9, -.9, 0, .7, .6, AHS, PARCA, 12); [g.silindir(-3.9 + a, -.9 + b, 0, .42, .2, KIRMK, PARCA, 9) for a, b in ((.95, 0), (-.95, .1), (0, -.95))]; e.fici(g, 3.4, -.2, 0, .34, .85)


@bina('ev_oyuncu', 8.6, 7, (0, 4.6), None, 32)
def _(g):
    """oyuncu evi: kerpic govde + kubbeli kose kulesi, dam golgeligi; avluda talim kosesi (kukla yeri bos), kuyu, sedir"""
    c, t = KIR, h('#4f8a86'); P = dik(9., 8, 0); temel(g, P); govde(g, P, .35, 3.7, c, ikapi(P, 0, [(1.5, 1.5, 1.1, 1.1, 'cikinti'), (7.6, 1.5, 1.1, 1.1, 'cikinti')] + cerceve(P, (3, 3, 3, 3), .9, .9, 1.8, kenarlar=(1, 2, 3)))); kdam(g, P, 4.05, c, .55); kiris(g, P, 3.6, 8); Q = dik(4.6, 4.8, 2.6, -1.8); govde(g, Q, 4.1, 2.9, kat_renk(c, 1.04), [(3.3, 4.15, 1.1, 2.1, 'kapi'), (1., 5.3, .9, .9, 'cikinti')] + cerceve(Q, (2, 2, 2, 2), .8, .8, 5.3, kenarlar=(1, 2, 3))); kdam(g, Q, 7.05, c, .45); y, r, x = 5.2, 2.3, 4.3; temel(g, daire(r, 20, x=x, yb=y)); tambur(g, y, r, .35, 5.6, ACIKK, 6, 3.4, x=x, n=20, pb=.75); bant(g, x, y, 5.9, r, .35, t, .3, 20); kubbe(g, x, y, 6.2, r - .05, 1.9, ACIKK, 20, 6)
    tente(g, 0, 0, 3.15, 3.2, 1.7, KIRM, .5); [feneri(g, s * 1.25, -.4, 2.45) for s in (-1, 1)]; sancak(g, -3.6, 0, 3.8, .9, 1.9, KIRMK, None); T = [V((1., 2.4, 6.3)), V((3.6, 2.4, 6.3)), V((1., .6, 6.1)), V((3.6, .6, 6.1))]; [g.boru([V((p.x, p.y, 4.1)), p], .05, AHSK, 5, AHSAP) for p in T]; e.kup(g, -3.9, 1., 4.17, .3, .7); e.saksi(g, 3.9, .6, 4.17, .22, .3)
    if g.kal(2.3, 1.5, 5.6):
        bez(g, T[:2], T[2:], KIRM, sark=.2, alfa=(0, .05))
    e.serit(g, -8.4, -4.9, -2.8, -.9); hedef_(g, -7.6, -.2); silah_sehpa(g, -4., -.6); g.silindir(-3.2, -4.4, 0, .6, .22, AHS, PARCA, 9)
    if g.yikik:
        e.talim_kuklasi(g, -5.8, -2.8, .25, True)
    g.silindir(6.4, -1.6, 0, .75, .75, GRI, BETON, 14); g.silindir(6.4, -1.6, .75, .88, .86, kat_renk(GRI, 1.1), BETON, 14); g.silindir(6.4, -1.6, .88, .9, .58, h('#23333b'), PARCA, 14); [g.boru([(6.4 + s * .8, -1.6, 0), (6.4 + s * .8, -1.6, 2.3)], .06, AHSK, 6, AHSAP) for s in (-1, 1)]; g.boru([(5.5, -1.6, 2.25), (7.3, -1.6, 2.25)], .05, AHSK, 6, AHSAP); g.boru([(6.4, -1.6, 2.25), (6.4, -1.6, 1.15)], .014, KUM_, 4); e.kova(g, 6.4, -1.6, .9)
    e.kup(g, 4.5, -.45, 0, .36, .9); e.kup(g, 5.2, -.3, 0, .27, .6, h('#a5654a')); g.kutu((3.1, -.45, .25), (1.6, .5, .5), SIVA, c)
    if not g.yikik:
        e.kilim(g, 2.3, 1.5, 2., 1.4, t, 0, 4.24); e.kilim(g, 3.1, -.45, 1.3, .46, KIRM, 0, .52)
    avlu_duvar(g, c, [((-9., -5.6), (-1.9, -5.6)), ((1.9, -5.6), (8.2, -5.6)), ((-9., -5.6), (-9., 4.)), ((8.2, -5.6), (8.2, 3.2))])


# ---------------------------------------------------------------- buyuk yapilar (orijin: ortasi)
@bina('arena', 23, 78, (0, 0), 2.2, 41)
def _(g):
    """Chunin arenasi: yuvarlak saha (r 58, bos: dovus yeri), ic duvar, alti kademe tribun, pencere kusakli dis duvar, kapida iki kubbe kule, karsida loca"""
    c, n, u = KIR, 64, math.tau / 64; K = [(77.6, -.4), (77.55, 1.3), (77.4, 3.4), (77.2, 6.), (78., 6.4), (78., 7.4), (76.8, 7.6), (76.3, 15.5), (77.4, 15.9), (77.4, 17.), (76.6, 17.05), (76.6, 16.5), (73.6, 16.5)]
    for i in range(6):
        r = 73.6 - i * 2.2; z = 16.5 - i * 1.3; K += [(r, z - .75), (r - 2.2, z - .75)] if i < 5 else [(r, z - .75), (61.2, z - .75)]
    K += [(61.2, 9.2), (58.9, 9.2), (58.9, 10.), (58.3, 10.), (58.2, 5.), (58.1, 2.2), (58., -.4)]
    don(g, 0, 0, K, c, n, SIVA, .86, bos=(-2 * u, 2 * u))
    for a0, r, z, w, b in [(i * u + u / 2, 76.75, z, 1., 1.2) for i in range(64) if 3 < i < 61 for z in (3.1, 11.2)]:
        for d in (-.28, .28):
            X, Y = cev(a0 + d * u, r + (.45 if z < 5 else .0), 0)
            if g.kal(X, Y, z) and not g.kati:
                g.kutu((X, Y, z), (w, .3, b), PARCA, (1, 1, 1), CAM, Matrix.Rotation(a0 + d * u, 3, 'Z'))
    for i in range(4, 61, 4):   # tribunu bolen merdivenler + dis sancaklar
        a = i * u
        for k in range(11):
            X, Y = cev(a, 72.6 - k * 1.1, 0); z = 15.75 - k * .65
            if g.kal(X, Y, z) and not g.uzak:
                g.kutu((X, Y, z - .3), (1.3, 1.15, .62), BETON, GRI, None, Matrix.Rotation(a, 3, 'Z'))
        if i % 8 == 4:
            bayrakli(g, 0, 77.8, a, 14.6, 2.6, 7.)
    for s in (-1, 1):   # kapi kuleleri
        X, Y = cev(s * 2.75 * u, 77.5, 0); don(g, X, Y, [(4.6, -.4), (4.4, 10.), (4.2, 17.4)], kat_renk(c, .98), 20); bant(g, X, Y, 9., 4.4, .6, GRI, .4); bant(g, X, Y, 17.4, 4.2, .6, GRI, .55); kubbe(g, X, Y, 17.9, 4., 2.8, ACIKK, 20, 6); sancak(g, X, Y - 4.7, 15.6, 2.4, 6.4)
    if g.kal(0, -77, 13):
        g.kutu((0, -77.6, 13.2), (35., 2.2, 1.6), SIVA, c); g.kutu((0, -77.6, 14.1), (35., 2.7, .25), BETON, GRI); levha(g, 0, -78.8, 13.2, 3.2, 3)
    if g.kal(0, 62, 13):
        for x in (-4.6, 4.6):   # Kage locasi (kuzey): sahaya bakan dort dikmeli kubbeli kosk
            for y in (59.4, 64.6):
                g.kutu((x, y, 11.9), (.7, .7, 4.6), SIVA, ACIKK)
        g.kutu((0, 62., 9.5), (11., 7., .6), BETON, GRI); g.kutu((0, 62., 14.4), (11.4, 7.4, .6), SIVA, ACIKK); kubbe(g, 0, 62., 14.7, 3.2, 2.2, HARDAL, 20, 5)
        if not g.kati:
            [g.kutu((x, 63., 10.5), (1.5, 1., 1.4), BETON, kat_renk(GRI, 1.1)) for x in (-1.6, 1.6)]
            if g.kal(0, 58, 12):
                sancak(g, 0, 58.2, 9.6, 2.6, 5., KIRM)
    if g.yikik:   # moloz yalniz coken yayda; saha acik kalir
        g.o = (g.yon[0] * 60, g.yon[1] * 60); g.R = 17


@bina('gozcu', 48, 9, (0, 0), None, 42)
def _(g):
    """gozetleme kulesi: 41.3 m'de genis seyir dami, govdeye dolanan tas merdivenle cikilir"""
    c = KUMK; z1 = 41.3; don(g, 0, 0, [(6.2, -.5), (5.9, 12.), (5.6, 26.), (5.4, 39.2)], c, 26); [bant(g, 0, 0, z, r, .55, GRI, .16, 26) for z, r in ((.3, 6.2), (13., 5.85), (27., 5.58))]
    P = daire(5.62, 26, yb=0)
    for z in (6., 19., 33.):
        for i in range(8):
            a = i * math.tau / 8 + z; X, Y = cev(a, 5.88 - z * .012, 0)
            if g.kal(X, Y, z) and not g.kati:
                g.kutu((X, Y, z), (.9, .16, 1.), PARCA, (1, 1, 1), CAM, Matrix.Rotation(a, 3, 'Z'))
    t1 = .4 + math.tau * 3.5; ac = 2.4 / z1 * (t1 - .4); don(g, 0, 0, [(5.5, 39.2), (5.5, z1), (0, z1)], c, 26); don(g, 0, 0, [(5.45, 39.9), (8.2, 40.7), (8.2, z1), (5.4, z1)], kat_renk(GRI, 1.05), 44, BETON, .92, bos=((t1 - ac) % math.tau - (.6 if g.yikik else 0), (t1 - ac) % math.tau + ac + (.6 if g.yikik else 0))); sarmal(g, 0, 0, 5.55, 0, z1, .4, t1, 1.35)
    for i in range(6):
        a = i * math.tau / 6; X, Y = cev(a, 5.1, 0)
        if g.kal(X, Y, z1):
            g.kutu((X, Y, z1 + 1.7), (.4, .4, 3.4), PARCA, AHSK, AHSAP)
    don(g, 0, 0, [(6.4, z1 + 3.3), (6.4, z1 + 3.6), (4.2, z1 + 4.6), (0, z1 + 5.6)], KIRM, 18, SIVA); g.boru([(0, 0, z1 + 5.4), (0, 0, z1 + 7.)], .07, AHSK, 6)
    if not g.kati and g.kal(0, -6, 36):
        [bayrakli(g, 0, 5.5, a, 38.2, 1.7, 3.2) for a in (0, 2.1, 4.2)]


@bina('talim', 3, 14, (0, 0), None, 43)
def _(g):
    """talim alani: kum saha + tas kenar; hedefler, kutuk basamaklari, silah sehpasi. Ortadaki kukla sirasi ve guneydeki nokta bos"""
    don(g, 0, 0, [(13.6, -.3), (13.6, .28), (12.9, .28), (12.8, .05)], GRI, 34, BETON, bos=(-.24, .24)); g.yuz([(*cev(i * math.tau / 34, 12.85, 0), .05) for i in range(34)], SIVA, [(p[0] / 9, p[1] / 9) for p in [cev(i * math.tau / 34, 12.85, 0) for i in range(34)]], kat_renk(ACIKK, 1.05), (0, 0, 1))
    for x in (-7., -3.5, 3.5, 7.):
        hedef_(g, x, 9.8)
    for i in range(6):
        a = 1.2 + i * .28; X, Y = cev(a, 10.4, 0); g.silindir(X, Y, 0, .5 + i * .32, .42, AHS, PARCA, 10)
    silah_sehpa(g, -10., -3., 1.57); silah_sehpa(g, -10., 1.5, 1.57); e.sandik(g, -9.2, 4.6, 0, 1., .8, .7, .4)
    for s in (-1, 1):
        bayrak_direk(g, s * 3.9, -13.4)
