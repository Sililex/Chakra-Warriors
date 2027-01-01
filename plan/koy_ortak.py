"""Kucuk koylerin (Kusa, Oto, Yu, Shimo...) ortak plan adimlari: kapi yollari, odalar, meydan esyasi, agac, yazma."""
from arazi import *
AG = ['flora_broadleaf_a', 'flora_broadleaf_b', 'flora_broadleaf_c']; CAL = ['flora_shrub_a', 'flora_shrub_b', 'flora_shrub_c']


def olcu(ad): o = json.load(open(KOK + f'godot/data/world/sehir/{ad}_olcu.json')); return o['FP'], o['YUK'], o['DAM']


def kapi_yolu(g, r0=0., r1=1000., dal=10., merkez=(0., 0.)):   # g: kuzeyden saat yonu derece
    a = math.radians(g); P = []
    for r in np.arange(r0, r1 + 1, 35.): k = 1 - min(r / 300., 1.); P.append((math.sin(a) * r + merkez[0] * k + dal * math.sin(r / 60.) * math.cos(a), -math.cos(a) * r + merkez[1] * k + dal * math.sin(r / 60.) * math.sin(a)))
    return P


def odalar(S, L):   # {oda: (model, x, z)}
    for r, (nm, x, z) in L.items(): S.oda(r, nm, x, z)


def standart_oda(o, buyuk, orta, kucuk, ozel, x=0., z=0., k=1.):
    Y = dict(academy=(buyuk, -110, 30), hospital=(buyuk, 110, 30), home_player=(orta, 55, 95), inn=(buyuk, -45, 110), teahouse=(orta, 35, 125), bbq=(kucuk, -30, 150), ramen=(kucuk, 40, 160), pharmacy=(kucuk, 85, 70), weapon_shop=(orta, -60, 170), tailor=(kucuk, 60, 190), gamble=(orta, -95, 190), scrolls=(orta, -90, -10), library=(orta, 95, -10), secret_hq=(ozel, 130, -70), contract_hall=(ozel, -130, -70))
    Y['academy'] = ('akademi',) + Y['academy'][1:]; Y['hospital'] = ('hastane',) + Y['hospital'][1:]   # 2026-12-21: koyun kendi akademi / hastane binasi (<koy>2/binalar.py)
    return {r: (o + '_' + m, x + a * k, z + b * k) for r, (m, a, b) in Y.items()}


def cali(S, A, adet, TUR, kosul, olc=(.6, 1.1), ara=6.):   # serbest bitki: kosul(x,z,h) dogruysa; agac listesine
    say = {}; n = 0; R = S.R; L = A.N * A.rs / 2 - 40; H = A.H; gz, gx = np.gradient(H, A.rs); eg = np.hypot(gx, gz)
    for _ in range(adet * 14):
        if n >= adet: break
        x, z = R.uniform(-L, L), R.uniform(-L, L); g = (int(x // ara), int(z // ara)); i, j = int((z + L + 40) / A.rs), int((x + L + 40) / A.rs)
        if g in say or A.SU[i, j] or A.YM[i, j] > -4: continue
        if not kosul(x, z, H[i, j], eg[i, j]): continue
        a, b = int(round(x)) - S.M0, int(round(z)) - S.M0
        if 0 <= a < S.W and 0 <= b < S.W and (S.MES[b, a] > -3 or S.OTO[max(0, b - 3):b + 4, max(0, a - 3):a + 4].any()): continue
        say[g] = 1; n += 1; t = R.choice(TUR); S.AGAC.append([t, round(x, 1), round(z, 1), round(R.uniform(0, 6.28), 2), round(R.uniform(*olc), 2)])
    return n


def kiyi_kaya(S, A, KAY, P, r0, adet, TUR=('flora_granit_A', 'flora_granit_B', 'flora_granit_C'), olc=(.8, 2.2)):   # dere kiyisina oturan kayalar
    P = egri(P, 6.); R = S.R
    for _ in range(adet):
        i = R.randrange(1, len(P) - 1); d = P[i + 1] - P[i - 1]; d = d / np.hypot(*d); s = R.choice((-1, 1)); q = P[i] + np.array([d[1], -d[0]]) * s * (r0 + R.uniform(-2., 4.))
        if math.hypot(*q) < 560 and A.al(A.YM, [q[0]], [q[1]])[0] < -4: kazik(A, KAY, R.choice(TUR), q[0], q[1], R.uniform(0, 6.28), R.uniform(*olc))


def kazik(A, KAY, nm, x, z, ya=0., s=1., sy=None, gom=0.): KAY.append([nm, round(x, 1), round(z, 1), round(ya, 2), round(s, 2), round(sy or s, 2)])


def tabanlar(S, A):   # egimde kalan binanin altina duz taban: oyun egri zemine bina koymaz
    Y = [q[:4] for q in S.YAPI] + [list(q[:4]) for q in S.ODA.values()]; ic = np.zeros(A.H.shape, bool); L = []
    for nm, x, z, ya in Y:
        f = S.FP[nm]; c, s = math.cos(ya), math.sin(ya); a = (A.X - x) * c - (A.Z - z) * s; b = (A.X - x) * s + (A.Z - z) * c; mx, mz = (f[0] + f[1]) / 2, (f[3] - f[2]) / 2; u = np.maximum(np.abs(a - mx) - (f[1] - f[0]) / 2, np.abs(b - mz) - (f[2] + f[3]) / 2)
        m = u < 1.5; ic |= m
        if m.any() and np.ptp(A.H[m]) > .7: L.append((u, float(A.H[m].mean())))
    H0 = A.H.copy()
    for u, h in L: k = ss(6., 1.5, u); k = np.where(ic & (u > 1.5), 0, k); A.H = A.H * (1 - k) + h * k
    print('duz taban', len(L))


def kiyi_bitki(S, A, kaya):   # su kenari (hedef: refs/taki/hedef_gol_kiyisi.png): kenarda yosunlu taslar (bir kismi suda), arada seyrek kamis,
    # biraz geride egrelti + cicek, en geride cali. Cimen suya dogrudan inmez (oyunda kiyi haritasi: camur / cakil, suya yakin ot yok)
    if not A.SU.any(): return
    ds = A.ds; R = S.R; L = A.N * A.rs / 2; kenar = int(((ds > 0) & (ds < A.rs * 1.5)).sum()); n = [0, 0, 0, 0]; hedef = (kenar * .35, kenar * .2, kenar * .8, kenar * .25)
    def al(x, z): i, j = int((z + L) / A.rs), int((x + L) / A.rs); return ds[i, j] if 0 <= i < A.N and 0 <= j < A.N else 99.
    B = np.argwhere((ds > 0) & (ds < 9)); B = B[(np.abs(B[:, 0] * A.rs - L) < L - 40) & (np.abs(B[:, 1] * A.rs - L) < L - 40)]   # yalniz kiyi seridinin hucreleri
    for _ in range(kenar * 12 if len(B) else 0):
        i_, j_ = B[R.randrange(len(B))]; x, z = j_ * A.rs - L + R.uniform(0, A.rs), i_ * A.rs - L + R.uniform(0, A.rs); d = al(x, z)
        if d > 9 or d <= 0: continue
        a, b = int(round(x)) - S.M0, int(round(z)) - S.M0
        if not (0 <= a < S.W and 0 <= b < S.W) or S.MES[b, a] > -3 or S.OTO[max(0, b - 2):b + 3, max(0, a - 2):a + 3].any(): continue
        if d < 2.2 and n[0] < hedef[0] and R.random() < .7:
            kazik(A, kaya, R.choice(('flora_granit_A', 'flora_granit_B', 'flora_granit_C')), x, z, R.uniform(0, 6.28), R.uniform(.6, 1.7)); n[0] += 1
        elif d < 3.2 and n[1] < hedef[1] and R.random() < .35: S.AGAC.append([R.choice(('gc_reeds_a', 'gc_reeds_b', 'gc_water_marsh_grass_a', 'gc_water_marsh_grass_b', 'gc_water_swamp_reeds')), round(x, 1), round(z, 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.7, 1.2), 2)]); n[1] += 1
        elif 1.5 < d < 6.5 and n[2] < hedef[2]: S.AGAC.append([R.choice(('gc_fern_a', 'gc_fern_b', 'gc_water_wet_fern', 'gc_falls_fern_large', 'gc_moss_mound_b', 'gc_flowers_wild_b', 'gc_flowers_wild_c')), round(x, 1), round(z, 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.8, 1.4), 2)]); n[2] += 1
        elif 4 < d < 9 and n[3] < hedef[3] and R.random() < .5: S.AGAC.append([R.choice(CAL), round(x, 1), round(z, 1), round(R.uniform(0, 6.28), 2), round(R.uniform(.7, 1.3), 2)]); n[3] += 1
    print('kiyi: kenar', kenar, 'tas', n[0], 'kamis', n[1], 'egrelti/cicek', n[2], 'cali', n[3])


def bitir(S, A, ad, R, kage, gecit, yer, kaya=(), dam=(), gm=None, **ek):
    tabanlar(S, A); c = A.yaz(ad, R); su = []; kaya = list(kaya); kiyi_bitki(S, A, kaya)
    for P in A.su: su.append(P)
    S.yaz(kaya=list(kaya), dam=list(dam), kage=kage, gecit=[g[:6] + ([gm] if gm else []) + g[6:] for g in gecit], yer=yer, taban=c, dere=su, gol=A.gol, **ek); yol_yaz(S, ad)
    from PIL import Image; a = np.asarray(Image.open(KOK + f'_tmp/sehir/{ad}_k.png').convert('RGB').resize((1000, 1000))); h = A.H; v = np.clip((h - h.min()) / (h.max() - h.min()) * 255, 0, 255).astype(np.uint8); im = np.stack([v, v, v], -1); im[A.SU] = (70, 130, 190); O = Image.new('RGB', (2004, 1000)); O.paste(Image.fromarray(a), (0, 0)); O.paste(Image.fromarray(im).resize((1000, 1000)), (1004, 0)); O.save(KOK + f'_tmp/sehir/{ad}_p.png'); print(ad, 'gecit', len(gecit), 'agac', len(S.AGAC))
