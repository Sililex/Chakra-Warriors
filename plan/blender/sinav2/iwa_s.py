"""Olum Kanyonu (Iwa) yapilari: kanyon labirentinin ortasindaki cukurda kaya kaideden yontulmus sinav kulesi (kirmizi kiremit), kanyon agzi kapisi, platolar arasi gecit iw_kopru. Dokular iwa2."""
import sys, os; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(U), 'iwa2'))
from binalar import *
B.clear(); DAM.clear()


@bina('kule', 66, 14, (0, 13), 51)
def _(g):
    y = 13.; don(g, 0, y, [(13.6, -3.), (12.9, .6), (12.2, 5.), (11.2, 8.6), (11.6, 9.), (11.6, 9.8), (10.6, 9.9)], KAY_, 34, KAYA, .78); doseme(g, daire(11.2, 34, yb=y), 9.86, TASK); kork(g, y, 11., 9.9)
    for a in range(10):   # kaideyi saran yontma kaya payandalar
        t = a * .6283 + .314; X, Y = cev(t, 12.6, y); g.kal(X, Y, 3) and g.boru([(X * 1.04, y + (Y - y) * 1.05, -2.), (X, Y, 3.5), (X * .9, y + (Y - y) * .9, 9.)], 1.7, kat_renk(KAY_, .88), 7, DUZ, KAYA, 1.)
    z = 9.9; r = 8.6
    for k in range(3): z = kat(g, y, r, z, 3.7, TAS, 9, False, k * 1.3); bilezik(g, y, r, z)
    koni(g, y, r, z + .5, 3., tas=2., uc=6.6, n=36); z += 3.4
    for k in range(4): z = kat(g, y, 6.4, z, 3.6, TASA, 7, False, k * 1.1); bilezik(g, y, 6.4, z)
    [balkon(g, y, 6.4, z - 7.2 + 3.6 * (i % 2), a, 3.6) for i, a in enumerate((-.9, .9, 2.5, 3.9))]; koni(g, y, 6.4, z + .5, 2.6, tas=1.8, uc=4.8, n=32); z += 3.
    for k in range(3): z = kat(g, y, 4.6, z, 3.5, TAS, 6, False, k * .9); bilezik(g, y, 4.6, z)
    halka_yol(g, 0, y, z + .4, 4.6, 1.8, TASK, 26, True); z = kat(g, y, 3.7, z + .4, 3., TASA, 8, False, .4, w=1.2, wb=1.7); koni(g, y, 3.7, z + .4, 5.4, tas=1.7, n=28); alem(g, y, z + 5.6)
    g.kutu((0, 1.6, 2.9), (6.6, 4.2, 5.8), KAYA, KAY_); g.kutu((0, 1.4, 6.), (7.4, 4.8, .5), BETON, LEN)   # kayaya oyulu kapi
    for s in (-1, 1): g.kutu((s * 1.1, -.58, 1.95), (2.1, .18, 3.7), PARCA, h('#6a4a34'), KAPI); g.kutu((s * 2.6, -.75, 2.3), (.7, .8, 4.6), BETON, LEN); feneri(g, s * 2.6, -1.25, 3.3); sancak(g, s * 5.4, 1.6, 8.6, 1.9, 6., h('#8f3f2c'), RUZGAR if s < 0 else None, -.42 * s)
    g.kutu((0, -.75, 4.3), (6., .8, .6), BETON, LEN); levha(g, 0, -.65, 7.6, 2.1, RUZGAR)


@bina('kapi', 20, 13, (0, 0), 52)
def _(g):   # kanyon agzi: iki yontma kaya kule, ustte kiremit catili gecit, kaldirilmis demir parmaklik
    for s in (-1, 1):
        x = s * 9.; don(g, x, 0, [(5.4, -3.), (4.9, .6), (4.4, 4.5), (4.1, 5.)], KAY_, 24, KAYA, .8); z = kat(g, 0, 4., 4.8, 4., TAS, 5, False, .5, yv=24, x=x); bilezik(g, 0, 4., z, x=x); z = kat(g, 0, 4., z, 3.4, TASA, 6, False, .2, yv=24, x=x); koni(g, 0, 4., z + .4, 4.2, tas=1.5, n=26, x=x); alem(g, 0, z + 4.4, x=x)
        sancak(g, x, -4.15, 11.2, 1.9, 5.4, h('#8f3f2c'), RUZGAR if s < 0 else None); feneri(g, s * 4.3, -2.2, 6.2)
    g.kutu((0, 0, 10.2), (10.6, 4.6, 3.), SIVA, TAS); g.kutu((0, 0, 8.7), (11., 5., .5), BETON, LEN)
    [g.duz([(-6., -3.2 * k, 11.7), (6., -3.2 * k, 11.7), (6., 0, 13.9), (-6., 0, 13.9)], KAYA, KIRE, (0, -.6 * k, 1)) for k in (1, -1)]; [g.duz([(s * 5.4, -2.6, 11.7), (s * 5.4, 2.6, 11.7), (s * 5.4, 0, 13.6)], SIVA, TASA, (s, 0, 0)) for s in (-1, 1)]
    for i in range(0 if g.uzak else 9): g.boru([(-4.2 + i * 1.05, -1.6, 6.6), (-4.2 + i * 1.05, -1.6, 8.6)], .11, h('#4b4644'), 6, METAL)
    [g.boru([(-4.6, -1.6, q), (4.6, -1.6, q)], .1, h('#4b4644'), 6, METAL) for q in (7., 8.)]; levha(g, 0, -2.35, 10.2, 2.1, RUZGAR)
