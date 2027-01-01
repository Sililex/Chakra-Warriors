"""vadi.py tasarimi -> oyun bolgesi (godot/data/world/manzara/konoha_kapi.{bin,json}). Saf python (bpy yok).
Bolge: kare, yukseklik (float32, n*n, satir = z), zemin maskesi RGBA8 (orman, toprak, tarla, ot), su seridi, yol, yerlesim."""
import math, json, random, os, sys
import numpy as np
KOD = 'D:/Naruto 3D Game/'; s = open(KOD + 'plan/blender/vadi.py', encoding='utf8').read()
def r(a, n):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, n)
r("yol = lambda y: (46 * np.sin(np.asarray(y) / 135.) - 20 * np.sin(np.asarray(y) / 61.)) * ss(-20, -170, y)", "yol = lambda y: (46 * np.sin(np.asarray(y) / 135.) - 20 * np.sin(np.asarray(y) / 61.)) * ss(-20, -170, y) * (1 - ss(-940, -1100, y))")
r("dere = lambda y: yol(y) + 62 - 124 * ss(-440, -610, y) + 9 * np.sin(np.asarray(y) / 37.)", """nehir = lambda y: 410 + 40 * np.sin((750 - np.asarray(y, float)) / 150.)
dere = lambda y: nehir(y) * (1 - ss(-12, -262, y)) + ss(-12, -262, y) * (yol(y) + 62 - 124 * ss(-440, -610, y) + 9 * np.sin(np.asarray(y) / 37.))
su = lambda y: np.minimum(-3.2, np.maximum(taban(y), -8.) - 1.1)
GOL = (float(dere(-905.)) - 34, -905.); CR = float(min(np.arange(-610, -440, .5), key=lambda y: abs(float(dere(y) - yol(y)))))""")
r("taban = lambda y: .016 * np.minimum(np.asarray(y, float), 0)", "taban = lambda y: .006 * np.maximum(np.minimum(np.asarray(y, float), 0), -500) + 3 * ss(-800, -1090, y)")
r("    h = t0 + tepe\n", "    tepe = tepe * ss(16, 125, sd + 26 * (gur(x, y, 50) - .5)); h = t0 + tepe\n")
r("w = 1 - ss(14, 40, np.abs(y - 8)); h = h * (1 - w * (np.abs(x) < 400)) + t0 * w * (np.abs(x) < 400)", "w = (1 - ss(14, 95, np.abs(y - 8) + 40 * (gur(x, y, 55) - .5))) * ss(16, 40, sd); h = h * (1 - w) + (t0 + .5 * gur(x, y, 20)) * w")
r("15.4 * np.clip((e - 17) / 35., 0, 1)", "13 * np.clip((e - 18) / 34.7, 0, 1) - .7 * (np.abs(y - TY) < 7.5) * (e > 16) * (e < 53)"); r("+ (bas + 15.4) * w", "+ (bas + 13) * w")
r("    return h, tarla\n", "    ka = np.abs(y - CR); h = h + 2.05 * (1 - ss(4.5, 14, rd)) * (1 - ss(17, 46, ka)) * ss(11, 15, ka) * ss(7, 12, sd)   # kopru yaklasimi\n    return h, tarla\n")
i = s.index("nehir = lambda"); j = s.index("taban = lambda"); k = s.index("\n", j) + 1; t = s[j:k]; s = s[:j] + s[k:]; s = s[:i] + t + s[i:]   # taban once tanimlansin
r("sd = np.abs(x - dere(y)); rd", "sd = np.abs(x - dere(y)) / np.sqrt(1 + ((dere(y + 2) - dere(y - 2)) / 4) ** 2); kuz = 1 - ss(-40, -250, y); rd")
r("w = 1 - ss(3.5, 12., sd + 2.2 * (gur(x, y, 15) - .5)); h = h * (1 - w) + np.minimum(h, t0 - 2.1) * w   # dere yatagi", """w = 1 - ss(3.5 + 10 * kuz, 13. + 12 * kuz, sd + 2.2 * (gur(x, y, 15) - .5)); w = w * ss(-925, -900, y); h = h * (1 - w) + np.minimum(h, su(y) - 1.5) * w   # dere yatagi
    g_ = np.hypot((x - GOL[0]) / 1.5, y - GOL[1]) + 14 * (gur(x, y, 30) - .5); w = 1 - ss(24, 46, g_); h = h * (1 - w) + np.minimum(h, -6.3) * w""")
r("X0, X1, Y0, Y1, AD = -400, 420, -960, 70, 1.5; xs = np.arange(X0, X1 + .1, AD); ys = np.arange(Y0, Y1 + .1, AD)", "X0, X1, Y0, Y1, AD = -559, 559, -1121, -3, 2.; xs = np.arange(X0, X1 + .1, AD); ys = np.arange(Y0, Y1 + .1, AD)")
r("PM = pmes(XX, YY); HH, TAR = arazi(XX, YY, PM);", """PM = pmes(XX, YY); HH, TAR = arazi(XX, YY, PM); DIS = np.fromfile(KOD + '_tmp/vadi/dis_konoha_kapi.bin', np.float32).reshape(len(ys), len(xs))[::-1] - 8.; kk = np.minimum(np.minimum(XX - X0, X1 - XX), YY - Y0); kn = ss(0, 1, np.clip(kk / 210 + (gur(XX, YY, 110) - .5) * 1.1 * ss(0, 60, kk) * (1 - ss(150, 260, kk)), 0, 1)) * ss(0, 14, Y1 - YY)
yr = np.abs(XX - yol(YY)) < 14; kn = np.where((Y1 - YY < 30) & (SDN(XX, YY) < 34), 1, kn); HH = DIS * (1 - kn) + HH * kn; TAR = TAR & (kn > .98);""")
r("EV = [(-152", "SDN = lambda x, y: np.abs(x - dere(y))\nEV = [(-152")
r("(D > -205) & (YY < -118) & (YY > -452)", "(D > -158 - 34 * gur(XX, YY, 48)) & (YJ < -112) & (YJ > -458)")
r("ORM = ss(7, 15, YUK + 9 * (gur(XX, YY, 60) - .5)) * (YY < -35)", "YJ = YY + 70 * (gur(XX, YY, 64) - .5) + 24 * (gur(XX, YY, 23) - .5); ORM = ss(6, 13, YUK + 24 * (gur(XX, YY, 72) - .5) + 10 * (gur(XX, YY, 26) - .5)) * ss(-30, -44, YJ)")
r("ss(-610, -690, YY) * ss(12, 30", "ss(-600, -690, YJ) * ss(12, 30")
r("(1 - ((np.abs(YY - TY) < 8) & (XX > TX) & (XX < TX + 90)))", "(1 - ((np.abs(YY - TY) < 9 + 16 * (XX < TX + 34)) & (XX > TX - 12) & (XX < TX + 90))) * ss(-1100, -1075, YJ) * ss(0, 30, np.minimum(XX - X0, X1 - XX) + 40 * (gur(XX, YY, 40) - .3))")
r("SD = np.abs(XX - dere(YY)); gy", "SD = np.abs(XX - dere(YY)) / np.sqrt(1 + ((dere(YY + 2) - dere(YY - 2)) / 4) ** 2); SD = np.where(YY < -905, 99, SD); SD = np.minimum(SD, np.maximum(0, np.hypot((XX - GOL[0]) / 1.5, YY - GOL[1]) - 28)); gy")
r("((cr + 26, 1), (cr + 12, -1), (cr - 18, 1), (cr - 34, -1), (cr + 60, 1), (-330, 1), (-255, 1))", "((cr + 34, 1), (cr - 30, 1), (cr - 46, -1), (cr + 66, 1), (cr + 74, -1), (-330, 1), (-262, 1))")
r("R.choice((('flora_maple_a', 5.5, 1.3), ", "R.choice((('flora_maple_a', 5.5, 1.3) if R.random() < .3 else ('flora_broadleaf_b', 8, .7), "); r("('flora_maple_b', 6, 1.3))", "('flora_mese_A', 8, .75))")
hz = s[s.index("ss = lambda"):s.index("# ---- omurga")]; om = s[s.index("# ---- omurga"):s.index("# ---- zemin orgusu")]; ye = s[s.index("ry = lambda y, d:"):s.index("print('AGAC', say)")]
R = random.Random(7); RN = np.random.default_rng(7); YER = []; OTU = []; DOGU, BATI = math.pi / 2, -math.pi / 2; A = []; exec(hz); exec(om)


def koy(ad, x, y, yaw=0., s=1., dz=0., zz=None, egik=False):
    x, y = float(x), float(y); h_ = z(x, y) if zz is None else zz; YER.append([ad, round(x, 2), round(y, 2), round(float(h_ + dz), 2), round(float(yaw), 3), round(float(s), 3)])


exec(ye); N = len(xs)
# ---- orman kiyisi, ciplak yamac, cayir obekleri, dere taslari (oyun)
for _ in range(90000):
    x, y = R.uniform(X0 + 4, X1 - 4), R.uniform(Y0 + 4, -14); i = ij(x, y); o = float(ORM[i])
    if TAR[i] or TOP[i] > .12 or SD[i] < 8 or EG[i] > 1. or (abs(y - TY) < 9 and TX + 8 < x < TX + 90):
        continue
    n = float(gur(x, y, 19)); m = float(gur(x, y, 53)); q = R.random()
    if o > .45:
        if q < .16 and n > .45: koy(R.choice(('gc_fern_a', 'gc_fern_b')), x, y, R.uniform(0, 6), R.uniform(1.1, 1.8), -.05)
        elif q < .18: koy(R.choice(('flora_shrub_a', 'flora_shrub_b')), x, y, R.uniform(0, 6), R.uniform(1., 1.6), -.15)
    elif o > .1 and q < .2: koy(R.choice(('flora_shrub_a', 'flora_shrub_b', 'flora_shrub_c')), x, y, R.uniform(0, 6), R.uniform(1., 1.9), -.15)
    elif n > .62 and m > .5 and q < .5: koy(('gc_flowers_wild_a', 'gc_flowers_wild_b', 'gc_flowers_wild_c')[int(m * 31) % 3], x, y, R.uniform(0, 6), R.uniform(1.5, 2.3), -.04)
    elif n < .33 and m < .5 and q < .35: koy(R.choice(('gc_grass_tall_a', 'gc_grass_tall_b', 'gc_grass_seedhead')), x, y, R.uniform(0, 6), R.uniform(1.2, 1.8), -.04)
    elif YUK[i] > 7 and q < .05 and not bos(x, y, 7): IZ.setdefault((int(x // 10), int(y // 10)), []).append((x, y, 7)); koy(R.choice(('flora_shrub_a', 'flora_shrub_c', 'flora_mese_B', 'flora_broadleaf_c', 'flora_pine_jp_a')), x, y, R.uniform(0, 6), R.uniform(.9, 1.4), -.25)
for y in np.arange(-890, -30, 2.6):
    for s_ in (-1, 1):
        g_ = 6.5 + 12 * float(1 - ss(-40, -250, y)); x = float(dere(y)) + s_ * (g_ + R.uniform(-.8, 1.6)) * math.hypot(1, (float(dere(y + 2)) - float(dere(y - 2))) / 4); q = R.random()
        if abs(y - CR) < 17: continue
        if q < .20: koy(R.choice(('flora_granit_A', 'flora_granit_B', 'flora_granit_C')), x, y, R.uniform(0, 6), R.uniform(.25, .7), -.25)
        elif q < .52: koy(R.choice(('gc_reeds_a', 'gc_reeds_b')), x, y, R.uniform(0, 6), R.uniform(1., 1.5), -.1); SUV = []
for y in np.arange(-1., -906, -4):
    d = (float(dere(y - 2)) - float(dere(y + 2))) / 4; g = (6 + 13.5 * float(1 - ss(-40, -250, y)) + 5) * math.hypot(1, d); SUV.append([round(float(dere(y)) , 2), float(y), round(float(su(y)), 2), round(g, 1)])
ot = np.clip(1 - 1.4 * TOP - 1.4 * TAR - (SD < 5) * 1., 0, 1) * np.where(ORM > .5, .35, 1.) * np.clip(.25 + 1.1 * gur(XX, YY, 27), 0, 1) * (1 - (np.abs(YY - TY) < 8) * (XX > TX + 14) * (XX < TX + 84)); M = (np.clip(np.dstack([ORM, TOP, TAR * 1., ot]), 0, 1) * 255).astype(np.uint8)[::-1]; H = (HH + 8.).astype(np.float32)[::-1]
D_ = KOD + 'godot/data/world/manzara/'; os.makedirs(D_, exist_ok=True); ESK = D_ + 'konoha_kapi.bin'; mb = open(ESK, 'rb').read()[4 * N * N:] if os.path.exists(ESK) and 'maske' not in sys.argv else M.tobytes()   # zemin maskesi sonradan elle duzeltildi (2026-12-23): 'maske' verilmezse eskisi kalir
open(ESK, 'wb').write(H.tobytes() + mb)
# dunya koordinati: X = -500 + x, Z = 1030 - y, Y = 8 + h ; donus: Blender +z = Godot +y ayni yon
wx = lambda x: round(float(x) - 500, 2); wz = lambda y: round(1030 - float(y), 2)
J = dict(ad='konoha_kapi', x0=-1060., z0=1032., boyut=1120., n=N, res=2., yol=[[wx(yol(y)), wz(y)] for y in range(-3, -1120, -12)], yol_ab=['konoha', 'tani'], patika=[[wx(a), wz(b)] for a, b in PAT[::6]], su=[[wx(a), wz(b), round(c + 8, 2), g] for a, b, c, g in SUV], gol=[wx(GOL[0]), wz(GOL[1]), round(8 + float(su(-905.)), 2), 84, 60], yer=[[a, wx(x), round(h + 8, 2), wz(y), q, k] for a, x, y, h, q, k in YER])
json.dump(J, open(D_ + 'konoha_kapi.json', 'w'), separators=(',', ':')); from collections import Counter
print('BOLGE', N, H.min(), H.max(), len(YER), Counter(q[0] for q in YER).most_common(60)); from PIL import Image
gy_, gx_ = np.gradient(HH, 2.); sh = np.clip(.75 + .5 * (gx_ * .6 - gy_ * .5), .2, 1.3)[..., None]; c = np.array([.45, .62, .25]) * np.ones(HH.shape + (3,)); c = np.where(ORM[..., None] > .3, [.16, .33, .15], c); c = np.where(TAR[..., None], [.35, .5, .5], c); c = np.where(TOP[..., None] > .4, [.65, .48, .3], c); c = np.where((HH < su(YY) + .0)[..., None] & ((SD < 30)[..., None]), [.15, .45, .65], c); Image.fromarray((np.clip(c * sh, 0, 1) * 255).astype(np.uint8)[::-1]).resize((1120, 1120)).save(KOD + '_tmp/vadi/plan.png')
