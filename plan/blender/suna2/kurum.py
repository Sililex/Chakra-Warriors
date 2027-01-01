"""Koy kurumlari (2026-12-21): akademi ve hastanenin ONUNDEKI ortak isler; bina govdesi her koyun kendi binalar.py'sinde kendi diliyle yapilir.
Kaynak: Suna akademisi (s2_akademi) ve hastanesi (s2_hastane) - Naruto 1. bolum akademi avlusu: alcak duvarli talim sahasi, nisan tahtalari,
silah sehpasi, golgelikte ders siralari; avlunun ortasi BOS (gercek talim kuklalari oyunda oraya dogar). Hastane onu: sedye, carsaf, sifali ot.
Bina onu -y yonunde, kapi x = 0, y = 0 cizgisinde."""
from govde import *


def akademi_avlu(g, c, cap, W=16., D0=-2.5, L=20., kapi=3.2, tente_c=None):
    """kapinin onunde W*2 x L alcak duvarli talim avlusu; c duvar rengi, cap kapi babasi baslik rengi"""
    D1 = D0 - L
    avlu_duvar(g, c, [((-W, D1), (-kapi, D1)), ((kapi, D1), (W, D1)), ((-W, D1), (-W, D0)), ((W, D1), (W, D0))], 1.1, .45)
    for s in (-1, 1): g.silindir(s * kapi, D1, -.4, 2.6, .5, c, BETON, 14); g.silindir(s * kapi, D1, 2.6, 2.85, .68, cap, BETON, 14)
    [hedef_(g, x, D1 + 1.2) for x in (-W + 2.5, -W + 4.5, -W + 6.5)]; silah_sehpa(g, W - 1.4, D0 - 3., 1.571); silah_sehpa(g, W - 1.4, D0 - 7., 1.571)
    for i in range(3):
        g.kutu((-W + 4.2, D0 - 3. - i * 1.6, .36), (4., .45, .08), PARCA, AHS, AHSAP); [g.kutu((-W + 4.2 + q * 1.7, D0 - 3. - i * 1.6, .16), (.1, .4, .32), PARCA, AHSK, AHSAP) for q in (-1, 1)]
    tente(g, -W + 4.2, D0 - 4.6, 3.2, 5.4, 5.6, tente_c or cap, .6)
    e.serit(g, -6., D1 + 3., 6., D0 - 3.)
    if g.yikik: e.talim_kuklasi(g, 2., D0 - 9., .5, True); e.talim_kuklasi(g, -2.5, D0 - 12., -.8, True)


def hastane_on(g, x0=-10.):
    """kapinin iki yaninda: sedyeler, ilac sandigi (sol), kuruyan carsaflar + sifali ot rafi (sag)"""
    sedye(g, x0 + 3.6, -2.2, .1); sedye(g, x0 + 1.8, -2.3, -.05); g.kutu((x0, -1.4, .3), (1., .7, .6), PARCA, AHS, AHSAP); g.kutu((x0, -1.4, .66), (1.06, .76, .1), PARCA, AHSK, AHSAP)
    carsaf(g, -x0 - 2.6, -2.6, 4.6); carsaf(g, -x0 - 2.6, -4.2, 4.6); ot_raf(g, -x0 - 2.8, -.6); e.kup(g, -x0 - 5.6, -1.8, 0, .34, .8)
