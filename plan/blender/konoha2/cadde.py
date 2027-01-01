"""Ana cadde takımı (hedef refs/sokak/konoha_sokak.png): iki elektrik direği (kollar, izolatörler, trafo) arasında sarı-kırmızı köy bayrakları + üstte teller.
blender -b -t 2 --python plan/blender/konoha2/cadde.py      Çıktı: konoha2/k2_fener_bayrak.glb (yer: konoha_bl.gd _fener_yer, bir fener dizisi bir bayrak dizisi)"""
import sys, os
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cikti.py'), encoding='utf8').read().split('\nYALNIZ = ')[0], 'cikti.py', 'exec'))
sys.path.insert(0, 'D:/Naruto 3D Game/plan/blender/sokak2')
YARI, TEPE, SARK = 7.8, 6.7, .85      # bayrak.gdshader ile aynı
SARI, KIRMIZI, ACIK, KOYU, TELR, IZO = h('#d9a32b'), h('#a8322a'), h('#e8dcc0'), h('#6f7376'), h('#24242a'), h('#e9e4d6')


def isaret():      # içe dönen sarmal + yaprağın ucu + sap (birim: 1 = işaretin boyu)
    N = 26; sar = [((.05 + .225 * t) * math.cos(a), (.05 + .225 * t) * math.sin(a)) for t in [i / N for i in range(N + 1)] for a in [math.radians(170 - 620 * t)]]
    return [sar, [(-.02, .275), (.14, .285), (.44, .43), (.35, .2), (.268, -.05)], [(-.262, -.08), (-.45, -.31), (-.03, -.275)]]


ISARET = isaret(); ip = lambda x: TEPE - SARK * (1 - (x / YARI) ** 2)


def bayrak(g, x, en, boy, c, ci):
    D = g.at(DUZ, .4, .4, .6, .6); n, m = 4, 6; z0 = ip(x) - .03
    q = lambda i, j: V((x + en * (i / n - .5), 0, z0 + (ip(x + en * (i / n - .5)) - ip(x)) * (1 - j / m) - boy * j / m))
    for i in range(n):
        for j in range(m): g.yuz([q(i, j + 1), q(i + 1, j + 1), q(i + 1, j), q(i, j)], PARCA, D, kat_renk(c, 1.06 - .16 * (j % 2 == 0 and i % 2 == 0) * .5), (0, -1, 0))
    g.boru([(x - en / 2, 0, ip(x - en / 2) - .04), (x + en / 2, 0, ip(x + en / 2) - .04)], .03, kat_renk(c, .7), 5, DUZ)
    k = en * .74; orta = z0 - boy * .5
    for y in (-.02, .02):
        for yol in ISARET:
            Q = [V((x + u * k * (1 if y < 0 else -1), y, orta + v * k)) for u, v in yol]; w = k * .045
            for a, b in zip(Q, Q[1:]):
                d = (b - a).normalized(); s = V((-d.z, 0, d.x)) * w; e = d * w * .5; g.yuz([a - s - e, b - s + e, b + s + e, a + s - e], PARCA, D, ci, (0, y, 0))


g = Ag(5); g.boru([(-YARI + 2 * YARI * i / 20, 0, ip(-YARI + 2 * YARI * i / 20)) for i in range(21)], .024, TELR, 5, DUZ)
for i in range(6): bayrak(g, -5.5 + 2.2 * i, 1.5, 1.75, (SARI, KIRMIZI)[i % 2], (KIRMIZI, ACIK)[i % 2])
a = bitir(g, 'dizi'); a.data.materials.clear(); a.data.materials.append(bpy.data.materials.new('K2_bayrak')); [setattr(p, 'material_index', 0) for p in a.data.polygons]
g = Ag(6); k = Ag(6); g.yikik = False
for s in (-1, 1):
    X = s * YARI; g.boru([(X, 0, -.5), (X, 0, 4.6), (X, 0, 9.7)], .19, KOYU, 10, DUZ, r2=.13, kapak=True); g.boru([(X, 0, -.1), (X, 0, .55)], .24, kat_renk(KOYU, .75), 10, DUZ, kapak=True)
    for z in (1.6, 3.4, 5.6): g.boru([(X, 0, z), (X, 0, z + .09)], .205, kat_renk(KOYU, .62), 10, DUZ, kapak=True)      # çelik kuşak
    for z, b in ((9.15, 2.0), (8.45, 1.5)):      # kollar + izolatörler
        g.kutu((X, -.17, z), (b, .1, .13), PARCA, kat_renk(KOYU, .7), DUZ)
        for u in (-.46, 0, .46): g.boru([(X + u * b, -.17, z + .06), (X + u * b, -.17, z + .24)], .055, IZO, 7, DUZ, kapak=True)
        for u in (-1, 1): g.boru([(X + u * b * .3, -.17, z - .06), (X, -.14, z - .5)], .025, KOYU, 5, DUZ)
    t = X + s * .52; g.boru([(t, 0, 6.95), (t, 0, 7.0), (t, 0, 7.9), (t, 0, 7.98)], .31, kat_renk(GRI, .62), 12, DUZ, kapak=True)      # trafo
    for z in (7.08, 7.8): g.boru([(t, 0, z), (t, 0, z + .06)], .335, kat_renk(GRI, .42), 12, DUZ, kapak=True); g.kutu((X + s * .25, 0, z + .02), (.4, .1, .09), PARCA, KOYU, DUZ)
    for u in (-.14, .14): g.boru([(t + u, 0, 7.96), (t + u, 0, 8.2)], .045, IZO, 7, DUZ, kapak=True); g.boru([(t + u, 0, 8.18), (X + s * .3, -.1, 8.5), (X + u * 3, -.17, 8.68)], .014, TELR, 4, DUZ)
    g.boru([(X - s * .2, .1, .3), (X - s * .17, .1, 6.9), (t - s * .1, .1, 7.1)], .035, kat_renk(KOYU, .55), 6, DUZ)      # iniş borusu
    k.kutu((X, 0, 4.7), (.36, .36, 9.8), BETON, GRI)
for u, z, s_ in ((-.8, 8.69, .75), (.8, 9.39, .6)):      # caddeyi aşan iki tel
    g.boru([(-YARI + 2 * YARI * i / 14, u * .2 - .1, z - s_ * 4 * (i / 14) * (1 - i / 14)) for i in range(15)], .02, TELR, 4, DUZ)
for i in range(20):      # bayrak ipinin üstünde yürünür
    a_, b_ = [V((x, 0, ip(x))) for x in (-YARI + 2 * YARI * i / 20, -YARI + 2 * YARI * (i + 1) / 20)]; k.yuz([a_ + V((0, -.16, .03)), b_ + V((0, -.16, .03)), b_ + V((0, .16, .03)), a_ + V((0, .16, .03))], BETON, [(0, 0)] * 4, GRI, (0, 0, 1))
ob = [(a, 'dizi_cloth'), (bitir(g, 'd'), 'direk'), (bitir(k, 'k'), 'kaba-colonly')]
yaz('k2_fener_bayrak', ob); print('CADDE_OK')
