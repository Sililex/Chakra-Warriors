"""Köy şenliği takımı (2026-12-25): davul kulesi (yagura), fener dizisi + direği, nişan tezgâhı, hedef levhaları, yemek yarışı masası, müsabaka halkası.
Her köy kendi doku atlası ve kendi renkleriyle (sokak takımı kiti); tasarım bizim.
blender -b -P senlik.py -- <köy> [onizle <çıktı.jpg>]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sokak2'))
import sokak_kit as K
from sokak_kit import *
P.clear()
KREM, SIY = h('#efe6cd'), h('#2b2b2e')
# ahşap, koyu ahşap, bez A, bez B, fener, fener 2, dam
R = dict(konoha=('#97693f', '#5b4230', '#b63f30', '#efe6cd', '#ff9a5a', '#ffd28c', '#c2583a'), suna=('#b08a58', '#6e5236', '#c9822f', '#f0e2c0', '#ffb45a', '#ffdc9a', '#b5763c'),
         kiri=('#7d6a58', '#43382f', '#34597c', '#e6ecec', '#a8d8e8', '#ffe0a8', '#3f5a6c'), kumo=('#9a7450', '#54402f', '#d8a52c', '#f4f2ea', '#ffd86a', '#ffefc0', '#8a5a34'),
         iwa=('#8a6c50', '#4c3b2c', '#a4552f', '#e4d6bc', '#ff9450', '#ffca86', '#7c5a40'), ame=('#6c6862', '#3a3836', '#55698c', '#d9dde2', '#9cc4ff', '#ffd9a0', '#4a5260'),
         kusa=('#8f7a4a', '#55472c', '#6d8f3a', '#f0ecd2', '#d8f08a', '#ffe09a', '#6f7c3a'), taki=('#8a704c', '#4a3c2c', '#2f8478', '#ecf2e8', '#8ae8d0', '#ffdf9c', '#3c6e64'),
         oto=('#6f5a50', '#3a2f30', '#6b4a86', '#e8e0ea', '#c89aff', '#ffd49a', '#54406a'), yu=('#a07850', '#5c4432', '#cc6f7c', '#f6ece4', '#ffb0b0', '#ffe0b4', '#9a5a50'),
         shimo=('#8a7a6c', '#4c423c', '#4f7fae', '#f4f7fa', '#b4dcff', '#fff0cc', '#56718a'), tani=('#9a7c50', '#5a462e', '#4f8c6a', '#f0ead4', '#a8ecb8', '#ffde98', '#6c7c50'),
         nami=('#86705a', '#4a3e34', '#2f6f9c', '#f0eee4', '#9ad4f4', '#ffdc9c', '#4c6474'), tetsu=('#7c6c60', '#38322f', '#8c2f2c', '#ececec', '#ff8a70', '#ffe2b8', '#4c4a4c'),
         uzushio=('#9c7452', '#583f30', '#c8503a', '#f4ecdc', '#ff9a70', '#ffe0a4', '#a8503c'))[KOY]
AH, AHK_, BEZA, BEZB, FEN, FEN2, DAM = [h(c) for c in R]
KEM = h('#e9dcc0')


def davul(g, o, r, b, c, eks='y'):
    o = V(o); d = {'x': V((1, 0, 0)), 'y': V((0, 1, 0)), 'z': V((0, 0, 1))}[eks]; g.boru([o - d * b / 2, o, o + d * b / 2], r * .88, c, 16, AHSAP); g.boru([o - d * b * .18, o + d * b * .18], r, c, 16, AHSAP)
    for s in (-1, 1): g.boru([o + d * s * b / 2, o + d * s * (b / 2 + .015)], r * .9, KEM, 16, DUZ, PARCA, None, True); g.boru([o + d * s * b * .42, o + d * s * b * .5], r * .93, SIY, 16, METAL)


def perde(g, a, b, z, boy, n=8, alfa=(0, .5)):
    """şenlik perdesi: iki renk dikey şerit"""
    a, b = V(a), V(b)
    for i in range(n): p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n); bez(g, [(p.x, p.y, z), (q.x, q.y, z)], [(p.x, p.y, z - boy), (q.x, q.y, z - boy)], (BEZA, BEZB)[i % 2], n=2, m=2, sark=0, alfa=alfa)


def yazi(g, x, y, z, b, alfa, k=3, ters=False):
    """açık bez üstünde köyün mürekkep yazısı (z = karenin ortası)"""
    s = -1 if ters else 1; bez(g, [(x - s * b / 2, y, z + b / 2), (x + s * b / 2, y, z + b / 2)], [(x - s * b / 2, y, z - b / 2), (x + s * b / 2, y, z - b / 2)], BEZB, MUHUR, 2, 0, alfa, False, ((k % 2) / 2, 1 - (k // 2 + 1) / 2, (k % 2 + 1) / 2, 1 - (k // 2) / 2), 2)


@parca('yagura', 'avlu')
def _(g):      # davul kulesi: 3.4 m kare, döşeme 2.3 m, dam 5.6 m; merdiven arkada (+Y)
    w = 1.7; zd, zt = 2.3, 4.75
    for sx in (-1, 1):
        for sy in (-1, 1): g.boru([(sx * w, sy * w, 0), (sx * w, sy * w, zt)], .11, AHK_, 8, AHSAP); g.kutu((sx * w, sy * w, .1), (.42, .42, .2), PARCA, kat_renk(AH, .7), AHSAP)
    for s in (-1, 1):
        for z in (zd - .16, zt - .08): g.kutu((0, s * w, z), (2 * w + .5, .16, .2), PARCA, AHK_, AHSAP); g.kutu((s * w, 0, z), (.16, 2 * w + .5, .2), PARCA, AHK_, AHSAP)
        if not g.kati and not g.uzak: g.boru([(-w, s * w, .5), (w, s * w, zd - .3)], .045, AHK_, 6, AHSAP) if s < 0 else None; g.boru([(s * w, -w, .5), (s * w, w, zd - .3)], .045, AHK_, 6, AHSAP)
    n = 12
    if g.uzak or g.kati: g.kutu((0, 0, zd), (2 * w + .5, 2 * w + .5, .12), PARCA, AH, AHSAP)
    else: [g.kutu((-w - .25 + (2 * w + .5) * (i + .5) / n, 0, zd), ((2 * w + .5) / n - .015, 2 * w + .5, .09), PARCA, kat_renk(AH, g.r.uniform(.88, 1.1)), AHSAP) for i in range(n)]
    # korkuluk + şenlik perdesi (arkada merdiven açıklığı)
    for a, b in (((-w, -w), (w, -w)), ((-w, -w), (-w, w)), ((w, -w), (w, w))):
        for z in (zd + .5, zd + .88): g.boru([(*a, z), (*b, z)], .045, AHK_, 6, AHSAP)
        dx, dy = (0, -.1) if a[1] == b[1] else ((-.1, 0) if a[0] < 0 else (.1, 0)); perde(g, (a[0] + dx, a[1] + dy, 0), (b[0] + dx, b[1] + dy, 0), zd + .86, .86, 9, (0, .25)); perde(g, (a[0] + dx * 1.4, a[1] + dy * 1.4, 0), (b[0] + dx * 1.4, b[1] + dy * 1.4, 0), zd - .06, 1.0, 9)
    # merdiven
    for s in (-1, 1): g.boru([(s * .38, w + 1.35, 0), (s * .38, w + .2, zd + .75)], .05, AHK_, 6, AHSAP)
    [g.kutu((0, w + 1.35 - 1.15 * (z / (zd + .75)), z), (.74, .16, .05), PARCA, AH, AHSAP) for z in [.32 + .33 * i for i in range(6)]]
    # dam: dört yana eğimli, iki kat kiremit sırası, tepe topuzu
    tp, sa = 5.95, 2.35; zs = zt + .05
    for k in range(4):
        ca, sn = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]; f = lambda x, y, z: (x * ca - y * sn, x * sn + y * ca, z)
        m = 1 if g.uzak or g.kati else 6; pr = lambda t: (sa * (1 - t) + .12 * t, zs + (tp - zs) * (t ** .82))
        for j in range(m):
            t0, t1 = j / m, (j + 1) / m; (r0, z0), (r1, z1) = pr(t0), pr(t1); ek = .05 if m > 1 else 0; q = max(1, int(r0 * 5)) if m > 1 else 1
            for i in range(q):
                u0, u1 = -1 + 2 * i / q, -1 + 2 * (i + 1) / q; g.yuz([f(r0 * u0, -r0, z0 + ek), f(r0 * u1, -r0, z0 + ek), f(r1 * u1, -r1, z1), f(r1 * u0, -r1, z1)], PARCA, g.at(AHSAP), kat_renk(DAM, g.r.uniform(.8, 1.12) if m > 1 else 1), f(0, -.6, 1))
        g.yuz([f(-sa, -sa, zs - .02), f(sa, -sa, zs - .02), f(.1, -.1, tp - .3), f(-.1, -.1, tp - .3)][::-1], PARCA, g.at(AHSAP), kat_renk(DAM, .42), f(0, .3, -1))
        if not g.kati: g.boru([f(-sa, -sa, zs + .03), f(sa, -sa, zs + .03)], .07, AHK_, 6, AHSAP); g.boru([f(-sa, -sa, zs + .1), f(-.1, -.1, tp + .03)], .07, AHK_, 6, AHSAP)
    g.boru([(0, 0, tp - .05), (0, 0, tp + .2), (0, 0, tp + .42)], .16, h('#d8b04a'), 10, METAL, PARCA, .02)
    # büyük davul (öne bakar, hafif yukarı) + sehpası, küçük davul
    davul(g, (0, -.35, zd + 1.02), .62, .95, kat_renk(BEZA, .8)); [g.boru([(s * .72, y, zd), (-s * .3, y, zd + .95)], .06, AHK_, 6, AHSAP) for s in (-1, 1) for y in (-.72, .02)]
    davul(g, (1.05, -.7, zd + .55), .3, .34, AH, 'z'); [g.boru([(1.05 + .26 * math.cos(a), -.7 + .26 * math.sin(a), zd), (1.05 + .2 * math.cos(a), -.7 + .2 * math.sin(a), zd + .4)], .03, AHK_, 5) for a in (.5, 2.6, 4.7)]
    # saçak fenerleri
    for k in range(4):
        ca, sn = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]
        for x in (-1.5, -.75, 0, .75, 1.5): kfener(g, x * ca + 2.18 * sn, x * sn - 2.18 * ca, zs + .02, .17, (FEN, FEN2)[int(x * 4 / 3) % 2], 'uzun' if x else 'yuvar', 3, .1)


@parca('tel', 'ip')
def _(g):      # kuleden direğe fener dizisi: x 1.9 -> 8.6 (kule saçağı 4.75 m, direk ucu 3.5 m)
    f = lambda t: V((1.9 + 6.7 * t, 0, 4.72 - 1.24 * t - 3.0 * t * (1 - t)))
    [g.boru([f(i / 16), f((i + 1) / 16)], .014, SIY, 3 if g.uzak else 4) for i in range(16)]
    for i in range(6): p = f((i + .8) / 6.6); kfener(g, p.x, 0, p.z, .18, (FEN, FEN2)[i % 2], 'yuvar' if i % 2 else 'uzun', 3, .08, iki=True)


@parca('direk', 'direk')
def _(g):
    g.boru([(0, 0, 0), (0, 0, 3.55)], .075, AHK_, 8, AHSAP); g.boru([(0, 0, 3.5), (0, 0, 3.68)], .11, AH, 8, AHSAP, PARCA, .02); g.kutu((0, 0, .14), (.44, .44, .28), PARCA, kat_renk(AH, .75), AHSAP)
    if not g.kati and not g.uzak: [g.boru([(.27 * math.cos(a), .27 * math.sin(a), .27), (0, 0, .9)], .025, AHK_, 5, AHSAP) for a in (.8, 2.37, 3.94, 5.5)]
    bez(g, [(-.3, -.09, 3.05), (.3, -.09, 3.05)], [(-.3, -.09, 1.15), (.3, -.09, 1.15)], BEZA, n=2, m=5, sark=0, alfa=(0, .55)); g.boru([(-.36, -.09, 3.07), (.36, -.09, 3.07)], .022, AH, 5, AHSAP)
    if not g.uzak and not g.kati: yazi(g, 0, -.105, 2.45, .5, (.08, .34), 3)


@parca('nisan', 'tezgah')
def _(g):      # nişan tezgâhı: 4.4 m, üç basamaklı raf, arkada koyu perde; hedefler ayrı parça (raf z .95 / 1.5 / 2.05)
    cati_bez(g, 4.6, 3.0, 2.75, 1.0, -1.35, BEZA, sark=.03, dilim=10)
    for j, z in enumerate((.95, 1.5, 2.05)): g.kutu((0, .15 + j * .28, z - .03), (4.3, .3, .06), PARCA, AH, AHSAP); [g.kutu((x, .15 + j * .28, z / 2), (.07, .07, z), PARCA, AHK_, AHSAP) for x in (-2.0, -.67, .67, 2.0)]
    if not g.kati: bez(g, [(-2.25, .98, 2.95), (2.25, .98, 2.95)], [(-2.25, .98, .1), (2.25, .98, .1)], kat_renk(BEZA, .42), n=10, m=3, sark=0, alfa=(0, .12)); perde(g, (-2.15, .0, 0), (2.15, .0, 0), .9, .78, 12, (0, .2))
    else: g.kutu((0, .98, 1.5), (4.4, .1, 2.8), PARCA, AH, AHSAP)
    tezgah(g, 4.2, .5, .8, -1.1, AH, BEZB, False); [g.boru([(-1.4 + i * .3, -1.24, .845), (-1.4 + i * .3, -.98, .845)], .02, SIY, 5, METAL) for i in range(5)]
    [kfener(g, x, -1.52, 2.7, .19, FEN if i % 2 else FEN2, 'yuvar') for i, x in enumerate((-2.1, -1.05, 0, 1.05, 2.1))]


def levha(g, c, tur):
    """nişan levhası (.5 m): tahta kesim yüz, arkasında ayak; 0 tanuki, 1 balık, 2 davul-çocuk değil: girdaplı top"""
    if g.uzak: g.boru([(0, .02, .27), (0, -.02, .27)], .25, c, 10, DUZ, PARCA, None, True); return
    g.boru([(0, .025, .28), (0, -.025, .28)], .25, c, 20, AHSAP, PARCA, None, True); g.kutu((0, .06, .1), (.1, .1, .2), PARCA, AHK_, AHSAP); g.kutu((0, .03, .015), (.3, .2, .03), PARCA, AHK_, AHSAP)
    if g.kati: return
    y = -.03; D = lambda x, z, r, k, n=14, d=0.: g.boru([(x, y, z), (x, y - .006 - d, z)], r, k, n, DUZ, PARCA, None, True)
    if tur == 0:
        for s in (-1, 1): D(s * .17, .46, .085, c); D(s * .17, .46, .045, SIY, d=.004); D(s * .095, .32, .075, SIY); D(s * .085, .33, .03, KREM, d=.006); D(s * .08, .33, .014, SIY, d=.01)
        D(0, .2, .105, KREM); D(0, .235, .032, SIY, d=.006)
    elif tur == 1:
        D(0, .28, .2, KREM); D(0, .28, .14, c, d=.004); D(0, .28, .08, KREM, d=.008); D(0, .28, .035, h('#c23a2c'), d=.012)
    else:
        q = 26; pt = [V((.2 * (i / q) * math.cos(i * .5), y - .012, .28 + .2 * (i / q) * math.sin(i * .5))) for i in range(q + 1)]; D(0, .28, .22, KREM); [g.boru([a, b], .016, h('#c23a2c'), 5, DUZ) for a, b in zip(pt, pt[1:])]


@parca('hedef_tanuki', 'avlu')
def _(g): levha(g, h('#9a6b3c'), 0)


@parca('hedef_halka', 'avlu')
def _(g): levha(g, BEZA, 1)


@parca('hedef_girdap', 'avlu')
def _(g): levha(g, AH, 2)


@parca('yemek_masa', 'avlu')
def _(g):      # yemek yarışı: uzun alçak masa (diz üstü oturulur), iki yanda minder, ortada büyük tencere
    g.kutu((0, 0, .36), (3.4, .78, .07), PARCA, AH, AHSAP); [g.kutu((x, y, .17), (.1, .1, .34), PARCA, AHK_, AHSAP) for x in (-1.55, 1.55) for y in (-.3, .3)]; g.kutu((0, 0, .28), (3.1, .05, .1), PARCA, AHK_, AHSAP)
    if not g.kati: bez(g, [(-1.7, -.4, .4), (1.7, -.4, .4)], [(-1.7, -.42, .1), (1.7, -.42, .1)], BEZA, n=8, m=2, sark=0, alfa=(0, .3)); [g.kutu((x, .78, .05), (.62, .56, .1), PARCA, (BEZA, BEZB)[i % 2], BEZ) for i, x in enumerate((-1.1, 0, 1.1))]; kazan(g, 0, -.02, .4, .24, h('#4c4f52'), h('#d9a860'))


@parca('kase', 'avlu')
def _(g):
    if g.uzak or g.kati: return
    g.boru([(0, 0, 0), (0, 0, .03), (0, 0, .075)], .05, BEZA, 12, DUZ, PARCA, .095); g.boru([(0, 0, .07), (0, 0, .08)], .098, KREM, 12, DUZ)


@parca('tokmak', 'avlu')
def _(g):      # davul tokmağı (.42 m, +Y boyunca)
    if not g.uzak and not g.kati: g.boru([(0, 0, 0), (0, .42, 0)], .016, h('#d8b884'), 8, AHSAP, PARCA, .013, True)


@parca('halka', 'direk')
def _(g):      # müsabaka alanı çiti: 3.2 m'lik parça (direk solda), kalın ip + bez çaput
    g.boru([(-1.6, 0, 0), (-1.6, 0, 1.15)], .075, AHK_, 8, AHSAP); g.boru([(-1.6, 0, 1.13), (-1.6, 0, 1.24)], .1, BEZA, 8, AHSAP, PARCA, .05)
    f = lambda t, z: V((-1.6 + 3.2 * t, 0, z - .5 * t * (1 - t)))
    for z in (.98,): [g.boru([f(i / 8, z), f((i + 1) / 8, z)], .038, KEM, 6, BEZ) for i in range(8)]
    if not g.kati and not g.uzak: [bez(g, [(f(t, .96).x - .09, 0, f(t, .96).z), (f(t, .96).x + .09, 0, f(t, .96).z)], [(f(t, .96).x - .09, 0, f(t, .96).z - .34), (f(t, .96).x + .09, 0, f(t, .96).z - .34)], (BEZB, BEZA)[i % 2], n=1, m=3, sark=0, alfa=(0, .8)) for i, t in enumerate((.2, .4, .6, .8))]


@parca('sancak', 'direk')
def _(g):      # müsabaka sancağı (iki yanda durur)
    g.boru([(0, 0, 0), (0, 0, 4.2)], .07, AHK_, 8, AHSAP); g.boru([(-.08, 0, 4.0), (.95, 0, 4.0)], .035, AHK_, 6, AHSAP); g.kutu((0, 0, .12), (.5, .5, .24), PARCA, kat_renk(AH, .75), AHSAP)
    if not g.kati: bez(g, [(.06, 0, 3.96), (.92, 0, 3.96)], [(.06, 0, 1.0), (.92, 0, 1.0)], BEZA, n=3, m=7, sark=0, alfa=(0, .6))
    if not g.uzak and not g.kati: [yazi(g, .49, y, 3.2, .74, (.08, .28), 3, y > 0) for y in (-.02, .02)]


def cikar_senlik():
    KO = 'D:/Naruto 3D Game/godot/'; DD = KO + 'assets/world_bl/senlik/%s/' % KOY; os.makedirs(DD, exist_ok=True); O = {}
    S = KO + 'assets/world_bl/sokak/%s/' % KOY; ornek = sorted(a for a in os.listdir(S) if a.endswith('.glb.import'))[0]; IMP = open(S + ornek, encoding='utf8').read()
    for ad, (f, yer) in P.items():
        L = [(f(), 'yakin'), (f(True), 'uzak')] + ([(f(True, True), 'kaba-colonly')] if yer != 'ip' and ad not in ('kase', 'tokmak') and not ad.startswith('hedef') else []); O[ad] = dict(isik=K.EK[ad][0], ucgen=[L[0][0]['ucgen'] if 'ucgen' in L[0][0] else len(L[0][0].data.polygons), len(L[1][0].data.polygons)])
        for o in bpy.data.objects: o.select_set(False)
        for o, n in L:
            if not len(o.data.polygons): continue
            bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True); o.data.materials.clear() if n.endswith('-colonly') else tekle(o)
        bpy.ops.export_scene.gltf(filepath=DD + 'sn_%s.glb' % ad, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
        s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('sokak/%s/%s' % (KOY, ornek[:-7]), 'senlik/%s/sn_%s.glb' % (KOY, ad))
        if not os.path.exists(DD + 'sn_%s.glb.import' % ad): open(DD + 'sn_%s.glb.import' % ad, 'w', encoding='utf8', newline='\n').write(s)
        for o, n in L: bpy.data.objects.remove(o)
    p = KO + 'data/world/senlik.json'; J = json.load(open(p, encoding='utf8')) if os.path.exists(p) else {}; J[KOY] = O; json.dump(J, open(p, 'w', encoding='utf8'), indent=0, ensure_ascii=False); print('SENLIK_OK', KOY, {k: v['ucgen'] for k, v in O.items()})


if __name__ == '__main__': (onizle(sys.argv[-1], 4, 6.4) if 'onizle' in sys.argv else cikar_senlik())
