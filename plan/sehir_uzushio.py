"""UZUSHIOGAKURE KALINTILARI (kanon: denizle cevrili adada yikilmis koy, girdap amblemi): sarmal ana cadde tepedeki yikik halkali konaga tirmanir; kuleler, kemerler yikik; az sayida ayakta ev."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from koy_ortak import *
FP, YUK, DAM = olcu('uzushio'); RY = 330
MAH = [('merkez', 90 * math.sin(i * 1.57), 90 * math.cos(i * 1.57)) for i in range(4)] + [(('ev', 'bahce')[i % 2], 230 * math.sin(i * .785), 230 * math.cos(i * .785)) for i in range(8)]
OL = dict(merkez=(5600, 3.2, 'lane'), ev=(8500, 3., 'lane'), bahce=(14000, 2.4, 'path')); Y_ = [f'uz_y{t}_{a}' for t in (1, 2) for a in ('ev_a', 'ev_b', 'ev_c', 'kucuk')]
EV = dict(merkez=[*Y_, 'uz_ev_b'], ev=[*Y_, 'uz_ev_a'], bahce=[*Y_[:6], 'uz_kucuk']); ARA = dict(merkez=(3., 9., 2, 11., 2.2, .2), ev=(6., 16., 2, 14., 3., .35), bahce=(14., 34., 2, 24., 5., .5))
S = Sehir('uzushio', RY, FP, MAH, OL, EV, ARA, 79, dalga=10., RK=dict(zemin=(140, 160, 120), yol=(190, 185, 165), merkez=(170, 90, 80), ev=(180, 120, 110), bahce=(160, 140, 120), dis=(100, 130, 100), dolu=(140, 150, 125)))
R = S.R; A = Arazi(S); X, Z, D = A.X, A.Z, A.D
ks = D + 34 * A.gur(120, 2) + 14 * A.gur(42, 3); A.H += 12 * (1 - ss(40, 300, D)) + 1.2 * A.gur(90, 4) * ss(60, 160, D) * (1 - ss(280, 330, ks)); duz = 1 - ss(44, 62, D); A.H = A.H * (1 - duz) + 11.5 * duz
for x, z, r, b in ((-262, -190, 30, 30), (240, 215, 34, 34), (300, -90, 24, 24)): A.plato(np.hypot(X - x, Z - z) - r + 9 * A.gur(28, 30), b, 5.)
OM = []


def yol(P, hw, t): OM.append((S.yol(P, hw, t), hw))


S.sabit('uz_y1_salon', 0, -13, 0, 3, fp=[-13, 13, 26, 0], yaz=False, on=8); YER = dict(stadium=[-190, 130], training=[190, -150], lookout=[-60, 250])
S.daire(*YER['stadium'], 56, 'arena'); S.daire(*YER['training'], 26, 'talim'); S.daire(*YER['lookout'], 12, 'gozcu')
sar = [((50 + 250 * t) * math.sin(math.pi * 2.6 * t), (50 + 250 * t) * math.cos(math.pi * 2.6 * t)) for t in np.linspace(0, 1, 34)]; yol([(0, 8), *sar], 5.5, 'street')   # girdap caddesi
for a in (40, 110, 165, 235, 300): q = math.radians(a); yol([(70 * math.sin(q), -70 * math.cos(q)), (170 * math.sin(q + .2), -170 * math.cos(q + .2)), (290 * math.sin(q + .1), -290 * math.cos(q + .1))], 3.8, 'lane')
A.yollar(OM, 26.); ic = 1 - ss(700, 780, D + 40 * A.gur(150, 9)); den = ss(318, 350, ks) * ic; A.KES = ss(300, 350, ks) * (1 - ss(720, 800, D + 40 * A.gur(150, 9))); A.H = A.H * (1 - den) - 14. * den; A.SU |= den > .3; A.gol.append([0., 0., -5., 800., 800.])
for i in range(15):   # denizden cikan sivri kayalar
    a = i * .42 + .1; d = 400 + 190 * ((i * .618) % 1); A.plato(np.hypot(X - d * math.sin(a), Z - d * math.cos(a)) - (9 + 10 * ((i * .37) % 1)) + 4 * A.gur(18, 40 + i % 3), 24 + 30 * ((i * .73) % 1), 4.)
A.govde()
S.meydan('ana', 0, 34, 26, 15); S.meydan('pazar', *sar[12], 16, 13); S.meydan('m1', *sar[19], 13, 11); S.meydan('m2', *sar[26], 13, 11); S.adalar(); odalar(S, standart_oda('uz', 'ev_b', 'ev_a', 'kucuk', 'ev_b', 0, 0, 1.1))
S.kule('m1', 'uz_y1_kule'); S.kule('pazar', 'uz_y2_kule'); S.kule('m2', 'uz_y1_kule'); S.evler(); S.arka(dict(merkez=.45, ev=.3, bahce=.06), 2200, 9.5); KAY = []
for i, nm in ((4, 'uz_y1_kemer'), (16, 'uz_y1_kemer'), (30, 'uz_kemer')): d = (sar[i + 1][0] - sar[i][0], sar[i + 1][1] - sar[i][1]); kazik(A, KAY, nm, *sar[i], math.atan2(*d), 1.)
for x, z, s in ((-60, 70, 1.), (95, 60, 1.1), (150, 190, 1.), (-110, -170, 1.1), (60, -190, 1.)):
    if S.mes(x, z) < -6: kazik(A, KAY, 'uzushio_spiral_wall', x, z, R.uniform(0, 6), s)
for ad in ('m1', 'm2'): S.halka(ad, 'stone_toro', 5., 4, .3)
n1 = cali(S, A, 420, AG, lambda x, z, h, e: math.hypot(x, z) < 320 and e < .6 and h > 0, (1., 1.8), 11.); n2 = cali(S, A, 1300, CAL, lambda x, z, h, e: math.hypot(x, z) < 335 and h > -1, (.8, 1.7), 5.)
n3 = cali(S, A, 260, AG, lambda x, z, h, e: 350 < math.hypot(x, z) < 860 and e < .6 and h > 2, (1.5, 2.4), 13.); print(n1, n2, n3)
bitir(S, A, 'uzushio', 900, ['uz_y1_salon', 0, -13, 0], [], YER, KAY, gm='uz_kopru')
