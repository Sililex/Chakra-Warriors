"""Olum Ucurumlari (Kumo) yapilari: bulut denizinin icinden cikan orta sutunun tepesinde kat kat kaseli, paratoner tepeli sinav kulesi; ucurum agzinda kapi. Dokular kumo2."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(U), 'kumo2'))
from binalar import *
B.clear(); DAM.clear()


@bina('kule', 64, 13, (0, 12), 41)
def _(g):
    y = 12.; kaide(g, y, 11.); alt_kat(g, y, 10.6, .35, 4.6, False, 12); alt_kat(g, y, 10.2, 4.95, 3.8, False, 14); etek(g, y, 9.8, 13., 8.7, 1.9, YES, 34); cami(g, y, 9., 10.4, 3.4, 22)
    z = kase(g, y, 8.8, 11.4, 13.8, 3.6, TUR, 34, 12); teras(g, y, 11., z, None); alt_kat(g, y, 7.2, z, 4.2, False, 10); alt_kat(g, y, 7., z + 4.2, 3.8, False, 10); z = kase(g, y, 6.8, 9.2, z + 8., 3., ZEY, 30, 10); teras(g, y, 8.8, z, None)
    cami(g, y, 5.8, z, 3.8, 16); alt_kat(g, y, 5.9, z + 3.8, 3.6, False, 8); alt_kat(g, y, 5.7, z + 7.4, 3.6, False, 8); z = kase(g, y, 5.5, 7.6, z + 11., 2.8, TUR, 26, 8); teras(g, y, 7.2, z, None); cami(g, y, 4.6, z, 3.4, 14, satir=2); etek(g, y, 4.2, 6., z + 3.4, 1.4, YES, 26)
    don(g, 0, y, [(4.3, z + 4.7), (4.1, z + 5.6), (2.4, z + 7.2), (0, z + 7.9)], SARI, 26, BETON, 1.); g.boru([(0, y, z + 7.6), (0, y, z + 11.), (0, y, z + 17.)], .28, h('#6d7478'), 8, METAL, PARCA, .06)   # paratoner: sinav yildirim bulutunun icinde
    if g.kal(0, y, z + 10): [kure(g, 0, y, z + q, r, SARI, 14, 8) for q, r in ((9.4, .8), (12.2, .55), (14.4, .36))]
    for a in (0.8, 2.4, 3.9, 5.5): X, Y = cev(a, 10.4, y); X2, Y2 = cev(a, 5.8, y); g.boru([(X, Y, 17.7), (X2, Y2, 30.)], .06, h('#5d6468'), 5)
    g.kutu((0, 1.6, 2.7), (6., 3.4, 5.4), SIVA, kat_renk(BEY, .96)); g.kutu((0, 1.5, 5.6), (6.8, 4., .45), BETON, SARI)
    for s in (-1, 1): g.kutu((s * 1.1, -.18, 1.95), (2.1, .18, 3.7), PARCA, h('#7a4a2c'), KAPI); g.kutu((s * 2.55, -.35, 2.3), (.55, .7, 4.6), BETON, TURK); feneri(g, s * 2.55, -.8, 3.3); bayrakli(g, y, 10.6, s * .52, 8.2, 2.3, 6.4, h('#35506e'), RUZGAR if s < 0 else None)
    g.kutu((0, -.35, 4.25), (5.7, .7, .55), BETON, TURK); levha(g, 0, -.15, 7.1, 2., RUZGAR)


@bina('kapi', 16, 10, (0, 0), 42)
def _(g):   # ucurum agzi: kopruye giren iki kaseli direk, aralarinda kiris ve levha
    for s in (-1, 1):
        x = s * 5.4; temel(g, daire(2.2, 20, x=x, yb=0), BEYG); alt_kat(g, 0, 2., .35, 6.6, False, 5, x=x); z = kase(g, 0, 1.9, 3.3, 6.95, 1.9, TUR, 18, 6, x=x); cami(g, 0, 1.6, z, 1.9, 8, x=x, satir=2); etek(g, 0, 1.4, 2.6, z + 1.9, .9, YES, 18, x=x)
        don(g, x, 0, [(1.5, z + 2.7), (.8, z + 3.5), (0, z + 3.8)], SARI, 18, BETON, 1.); anten(g, 0, z + 3.6, 2.4, x=x); sancak(g, x, -2.05, 6.4, 1.6, 4.4, h('#35506e'), RUZGAR if s < 0 else None); feneri(g, s * 3.2, -.3, 6.2)
    g.kutu((0, 0, 7.8), (7.6, .9, .8), BETON, TURK); g.kutu((0, 0, 8.35), (8., 1.3, .3), BETON, SARI); levha(g, 0, -.45, 9.6, 2., RUZGAR); g.kutu((0, 0, 9.5), (2.6, .35, 2.4), BETON, TURK)


@bina('sahin', 5, 3, (0, 0), 43)
def _(g):   # ucurum kenari dikmesi: ruzgar tulumu + can (sisli havada yon verir)
    g.silindir(0, 0, -.6, .5, .55, BEYG, BETON, 12); g.boru([(0, 0, .3), (0, 0, 7.2)], .12, h('#7a4a2c'), 8, AHSAP); g.boru([(-.2, 0, 6.7), (1.5, 0, 6.7)], .07, h('#7a4a2c'), 6, AHSAP); kure(g, 0, 0, 7.35, .24, SARI, 12, 8)
    if g.kal(1.4, 0, 6): don(g, 1.35, 0, [(0, 6.5), (.2, 6.4), (.27, 5.95), (.4, 5.75), (.34, 5.72), (0., 6.)], SARI, 12, BETON, 1.)
    for a, b, k in ((0, .33, 0), (.33, .66, 1), (.66, 1., 0)): L = 3.2; g.boru([(0 - L * a, 0, 6.4 - a * 1.1), (0 - L * b, 0, 6.4 - b * 1.1)], .42 - .2 * a, TUR if not k else BEY, 10, BEZ, PARCA, .42 - .2 * b)
