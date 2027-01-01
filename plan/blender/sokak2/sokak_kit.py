"""Köy sokak takımı (2026-12-23, kullanıcı örneği refs/sokak/kirisokak.png): tezgâh, fener, afiş, duvar dibi köşesi, iş yeri.
Köyün kendi doku atlasını (plan/blender/<köy>2/tex) kullanır; parça başına TEK çizim (doku katmanı UV2.x, hareket + ışık türü UV2.y, salınım köşe alfası).
Orijin: duvar parçasında arkası y = 0 duvarda, önü -Y; ayakta duran parçada ortası zeminde."""
import sys, os, math; U = os.path.dirname(os.path.abspath(__file__)); UST = os.path.dirname(U); [sys.path.insert(0, p) for p in (os.path.join(UST, 'suna2'), U)]
import bpy, json, re
from mathutils import Vector as V, Matrix
import kit
KOY = sys.argv[sys.argv.index('--') + 1]
ONEK = dict(kiri='ki', kumo='ku', iwa='iw', ame='am', kusa='ks', taki='tk', oto='ot', yu='yu', shimo='sm', tani='tn', nami='nm', tetsu='tt', uzushio='uz', suna='s2', konoha='k2')[KOY]
bpy.ops.wm.read_factory_settings(use_empty=True)
kit.TEX = os.path.join(UST, KOY + '2', 'tex' if KOY != 'konoha' else 'tex_sokak')
from kit import *
from esya import ahsap, sandik, top, cuval, fici, saksi, yaprak, kova, kumas, direk, kup, kilim, YES, YES2, YESK, TOPR
SAL, SALI, ISI = 5, 6, 7          # sallanan parça, sallanan ışıklı parça, duran ışıklı parça (hepsi parça atlasından)
_m = kit.malzemeler()
for ad, gu in (('sal', 0), ('sali', 1.6), ('isi', 1.6)):
    m = _m[3].copy(); m.name = 'S2_' + ad
    if gu: b = m.node_tree.nodes['Principled BSDF']; k = b.inputs['Base Color'].links[0].from_socket; m.node_tree.links.new(k, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = gu
    _m.append(m)
EKB = {}
EK = {}     # ad -> (fener ışığı yerleri, buhar yerleri), Godot ekseninde
P = {}      # ad -> (tarif, yer)   yer: tezgah / duvar / asma / avlu / direk / yol / ip


def parca(ad, yer, is_=(), mus=False):
    """yer: tezgah / duvar / asma / avlu / direk / yol:kaldirim|izgara|cit / ip:ip|afis;  is_: başındaki kişiler [(yerel x, öne, bakış (0 = yola), iş)];  mus: müşterisi olur"""
    def d(fn):
        def k(uzak=False, kati=False):
            g = Ag(sum(map(ord, KOY + ad)), uzak=uzak); g.kati = kati; g.isik = []; g.buhar = []; fn(g); EK[ad] = (g.isik, g.buhar) if not uzak and not kati else EK.get(ad, ([], [])); return bitir(g, ad)
        P[ad] = (k, yer.split(':')[0]); EKB[ad] = dict(rol=yer.split(':')[-1], mus=mus, **{'is': [[round(q, 3) if not isinstance(q, str) else q for q in t] for t in is_]}); return k
    return d


_boru = Ag.boru


def boru_kapakli(g, P, r, c=h('#7a7a78'), n=8, at=METAL, m=PARCA, r2=None, kapak=False):
    """kapak parça atlasının düz karesinden (duvar dokusuna gitmez), ışıklı / sallanan parçada da çalışır"""
    i0 = len(g.f); _boru(g, P, r, c, n, at, m, r2, False)
    if not kapak or len(g.f) == i0: return
    k = min(n, 10) if g.uzak else n; P = [V(p) for p in P]
    for u, o, rr, t in ((P[0], P[0] - P[1], r, .8), (P[-1], P[-1] - P[-2], r if r2 is None else r2, 1.08)):
        o = o.normalized(); a = o.cross(V((0, 0, 1)) if abs(o.z) < .9 else V((1, 0, 0))).normalized(); b = a.cross(o); q = [(math.cos(i * 6.28318 / k), math.sin(i * 6.28318 / k)) for i in range(k)]; K = g.at(DUZ); (u0, v0), (u1, v1) = K[0], K[2]
        if rr > .004: g.yuz([u + (a * x + b * y) * rr for x, y in q], m, [(u0 + (u1 - u0) * (.5 + .48 * x), v0 + (v1 - v0) * (.5 + .48 * y)) for x, y in q], kat_renk(c, t), o)


Ag.boru = boru_kapakli


def sallan(g, i0, zk, boy=1.):      # i0'dan sonraki yüzler zk yüksekliğindeki kancadan sallanır
    for i in range(i0, len(g.f)):
        g.m[i] = {PARCA: SAL, ISI: SALI}.get(g.m[i], g.m[i]); g.c[i] = [(*c[:3], 1 - max(0., min(1., (zk - g.v[j].z) / 1.6 * boy))) for c, j in zip(g.c[i], g.f[i])]


FPR = dict(uzun=((-.32, .55), (-.27, .84), (-.12, 1.), (.12, 1.), (.27, .84), (.32, .55)), yuvar=((-.24, .4), (-.2, .74), (-.08, 1.05), (.08, 1.05), (.2, .74), (.24, .4)), kutu=((-.28, .85), (-.27, .9), (0, .9), (.27, .9), (.28, .85)))


def kfener(g, x, y, z, r=.17, c=h('#ffd9a0'), bic='uzun', yazi=3, ip=.22, n=12, kap=AHSK, iki=False):
    """kâğıt fener: z = kancanın yeri; kâğıt gövde ışır, önünde (ve arkasında) köyün yazısı, altta / üstte kapak"""
    if g.kati: return
    i0 = len(g.f); k = r / .17; pr = FPR[bic]; zo = z - ip - pr[-1][0] * k - .04; g.isik.append((round(x, 2), round(zo, 2), round(-y, 2)))
    if g.uzak:
        u = g.uzak; g.uzak = False; g.boru([(x, y, zo - .28 * k), (x, y, zo + .28 * k)], r, c, 6, FENER, ISI); g.uzak = u; return sallan(g, i0, z)
    if bic == 'kutu': n = 4
    for (a, ra), (b, rb) in zip(pr, pr[1:]): g.boru([(x, y, zo + a * k), (x, y, zo + b * k)], ra * r, c, n, FENER if bic != 'kutu' else DUZ, ISI, rb * r)
    for s, e in ((1, pr[-1]), (-1, pr[0])): g.boru([(x, y, zo + e[0] * k), (x, y, zo + e[0] * k + s * .045 * k)], e[1] * r * 1.12, kap, n, AHSAP, PARCA, None, True)
    g.boru([(x, y, zo + pr[-1][0] * k), (x, y, z)], .008, h('#2b2b2e'), 4)
    if yazi is not None:
        a = .30 * k * (1.15 if bic != 'yuvar' else .8); t0 = .62 if bic != 'yuvar' else .44; q = 4
        for yon in ((0, 1) if iki else (0,)):
            for i in range(q):
                t = [(-t0 + 2 * t0 * (i + e) / q) for e in (0, 1)]; f = lambda t_, e: (x + math.sin(t_ + yon * math.pi) * r * 1.035, y - math.cos(t_ + yon * math.pi) * r * 1.035, zo + e * a / 2)
                u0, v0 = (yazi % 2) / 2, 1 - (yazi // 2 + 1) / 2; g.yuz([f(t[0], -1), f(t[1], -1), f(t[1], 1), f(t[0], 1)], ISI, g.at(MUHUR, u0 + .5 * i / q, v0 + .01, u0 + .5 * (i + 1) / q, v0 + .49), kat_renk(c, .98), (math.sin(sum(t) / 2 + yon * math.pi), -math.cos(sum(t) / 2 + yon * math.pi), 0))
    sallan(g, i0, z)


def balik(g, o, boy, c, a=0., yat=0.):
    """tek balık: gövde + kuyruk + sırt yüzgeci; a: yatay yön"""
    if g.kati or g.uzak: return
    d = V((math.cos(a), math.sin(a), yat)); pr = ((0, .02), (.12, .1), (.35, .15), (.6, .12), (.85, .045)); o = V(o)
    for (s, r), (t, q) in zip(pr, pr[1:]): g.boru([o + d * s * boy, o + d * t * boy], r * boy * .8, c, 6, METAL, PARCA, q * boy * .8)
    u = V((0, 0, 1)) if abs(yat) < .7 else V((-math.sin(a), math.cos(a), 0)); e = o + d * boy * .82; s = o + d * boy * .4 + u * boy * .1
    for n in ((-d.y, d.x, 0), (d.y, -d.x, 0)): g.yuz([e, e + d * boy * .2 + u * boy * .13, e + d * boy * .13, e + d * boy * .2 - u * boy * .13], PARCA, g.at(DUZ), kat_renk(c, .8), n); g.yuz([s - d * boy * .12, s + d * boy * .16, s + u * boy * .09], PARCA, g.at(DUZ)[:3], kat_renk(c, .7), n)


def tezgah(g, w=2.5, d=.75, z=.86, y=-.75, c=AHS, etek=None, raf=True):
    """ahşap tezgâh gövdesi: dikme, çapraz, tabla, alt raf; etek: önünde bez"""
    if g.uzak or g.kati: g.kutu((0, y, z / 2), (w, d, z), PARCA, c, AHSAP); return
    for s in (-1, 1):
        for t in (-1, 1): g.kutu((s * (w / 2 - .06), y + t * (d / 2 - .06), z / 2), (.09, .09, z), PARCA, kat_renk(c, .75), AHSAP)
    n = max(3, int(d / .2)); [g.kutu((0, y - d / 2 + d * (i + .5) / n, z), (w + .12 + g.r.uniform(-.04, .04), d / n - .012, .045), PARCA, kat_renk(c, g.r.uniform(.9, 1.12)), AHSAP) for i in range(n)]
    for s in (-1, 1): g.kutu((0, y + s * (d / 2 - .03), z - .11), (w - .05, .04, .12), PARCA, kat_renk(c, .8), AHSAP)
    if raf: g.kutu((0, y, .22), (w - .15, d - .12, .04), PARCA, kat_renk(c, .7), AHSAP)
    if etek: bez(g, [(-w / 2 + .03, y - d / 2 - .02, z - .05), (w / 2 - .03, y - d / 2 - .02, z - .05)], [(-w / 2 + .03, y - d / 2 - .05, .16), (w / 2 - .03, y - d / 2 - .05, .16)], etek, n=6, m=2, sark=0, alfa=(0, .45))


def cati_bez(g, w, z0, z1, y0, y1, c, sacak=.24, dik=AHSK, sark=.12, dilim=None, on=True):
    """direkler üstünde gerilmiş tente: arkası z0 (yüksek), önü z1; kenarında dilimli saçak"""
    for s in (-1, 1):
        g.boru([(s * w / 2, y1, 0), (s * w / 2, y1, z1 + .04)], .05, dik, 6, AHSAP) if on else None; g.boru([(s * w / 2, y0, 0), (s * w / 2, y0, z0 + .04)], .05, dik, 6, AHSAP); g.boru([(s * w / 2, y0 + .06, z0), (s * w / 2, y1 - .1, z1 - .02)], .032, dik, 5, AHSAP)
    [g.boru([(-w / 2 - .12, y, z), (w / 2 + .12, y, z)], .036, dik, 5, AHSAP) for y, z in ((y0, z0), (y1, z1))]
    if g.kati: g.duz([(-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1)], BETON, c, (0, 0, 1)); return
    pay = .16; bez(g, [(-w / 2 - pay, y0 + .1, z0 + .06), (w / 2 + pay, y0 + .1, z0 + .06)], [(-w / 2 - pay, y1 - .16, z1 + .05), (w / 2 + pay, y1 - .16, z1 + .05)], c, n=6, m=4, sark=sark, alfa=(.0, .22)); n = dilim or max(4, int(w / .42)); W = w + 2 * pay
    for i in range(n): a, b = -w / 2 - pay + W * i / n, -w / 2 - pay + W * (i + 1) / n; bez(g, [(a, y1 - .16, z1 + .05), (b, y1 - .16, z1 + .05)], [(a + .02, y1 - .19, z1 + .05 - sacak), (b - .02, y1 - .19, z1 + .05 - sacak)], kat_renk(c, .8 if i % 2 else .9), n=1, m=2, sark=0, alfa=(.22, .75))
    for s in (-1, 1): bez(g, [(s * (w / 2 + pay), y0 + .1, z0 + .06), (s * (w / 2 + pay), y1 - .16, z1 + .05)], [(s * (w / 2 + pay + .02), y0 + .1, z0 - .12), (s * (w / 2 + pay + .02), y1 - .16, z1 - .13)], kat_renk(c, .78), n=3, m=1, sark=0, alfa=(.1, .4))


def ag_ort(g, x0, x1, z0, z1, y, c=h('#6d6a5c'), goz=.2, sark=.25, sal=True):
    """asılı balıkçı ağı: gerçek ip örgüsü (kart değil), alt kenarı sarkar, mantar şamandıralar"""
    if g.kati or g.uzak: return
    n, m = int((x1 - x0) / goz), int((z1 - z0) / goz); i0 = len(g.f)
    f = lambda i, j: V((x0 + (x1 - x0) * i / n, y - .05 * math.sin(3.1416 * j / m) - .02 * math.sin(i * 1.3), z1 - (z1 - z0) * j / m - sark * (j / m) * math.sin(3.1416 * i / n)))
    for i in range(n):
        for j in range(m):
            for a, b in ((f(i, j), f(i + 1, j + 1)), (f(i + 1, j), f(i, j + 1))):
                t = (b - a).normalized(); s = V((t.z, 0, -t.x)) * .009; g.yuz([a - s, a + s, b + s, b - s], PARCA, g.at(DUZ), kat_renk(c, g.r.uniform(.8, 1.15)), (0, -1, 0))
    for i in range(n): g.boru([f(i, m), f(i + 1, m)], .012, kat_renk(c, .7), 4)
    if sal: sallan(g, i0, z1, .5)
    for i in range(1, n, 3): top(g, f(i, m), .055, (h('#b5552f'), h('#c9b48a'))[i % 2], 6)


def ortu(g, x0, x1, y0, y1, z, alt, c, dal=.05):
    """yükün üstüne serilmiş bez: üstü yükün şeklinde, kenarı kıvrım kıvrım dökülür"""
    if g.kati or g.uzak: g.kutu(((x0 + x1) / 2, (y0 + y1) / 2, z / 2), (x1 - x0, y1 - y0, z), PARCA, c, BEZ); return
    n = 40; cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    def nok(i, k, e, zz):
        t = 2 * math.pi * i / n; u, v = math.cos(t), math.sin(t); q = (abs(u) ** 7 + abs(v) ** 7) ** (-1 / 7); d = e * (1 + dal * math.sin(i * 2.4) * (k > 1) * (k - 1)); return V((cx + u * q * (a + d), min(cy + v * q * (b + d), -.03), zz + (.03 * math.sin(i * 1.7) if k == 3 else 0)))
    H = [[nok(i, k, e, zz) for i in range(n)] for k, e, zz in ((0, -.09, z + .03), (1, .02, z), (2, .05, z - (z - alt) * .5), (3, .12, alt))]
    for k in range(3):
        for i in range(n): j = (i + 1) % n; w = [1 - .28 * max(0, r - 1) for r in (k + 1, k + 1, k, k)]; f = .82 + .2 * (math.sin(i * 2.4) > 0) * (k > 0) + (.12 if k == 0 else 0); g.yuz([H[k + 1][i], H[k + 1][j], H[k][j], H[k][i]], BEZM, g.at(BEZ, i / n, 1 - (k + 1) / 3, (i + 1) / n, 1 - k / 3), [(*kat_renk(c, f), q) for q in w], (H[k + 1][i] + H[k][j]) / 2 - V((cx, cy, z * .4)))
    g.yuz(H[0], BEZM, [((q.x - x0) / (x1 - x0) * .2 + .77, .52 + (q.y - y0) / (y1 - y0) * .2) for q in H[0]], (*kat_renk(c, 1.08), 1.), (0, 0, 1))


def cati_dam(g, w, y0, y1, z0, z1, c, sira=4, dik=AHSK, at=AHSAP, dil=.34, on=True):
    """padavra / kiremit dam: önü alçak, sıra sıra binen levhalar; w: direkler arası"""
    if dik:
        for s in (-1, 1): g.boru([(s * w / 2, y1 + .12, 0), (s * w / 2, y1 + .12, z1 + .02)], .055, dik, 6, AHSAP) if on else None; g.boru([(s * w / 2, y0, 0), (s * w / 2, y0, z0)], .055, dik, 6, AHSAP); g.boru([(s * w / 2, y0, z0 - .06), (s * w / 2, y1, z1 - .06)], .04, dik, 5, AHSAP)
    W = w + .36
    if g.uzak or g.kati: Q = [(-W / 2, y1, z1), (W / 2, y1, z1), (W / 2, y0, z0), (-W / 2, y0, z0)]; g.yuz(Q, PARCA, g.at(at), c, (0, -.3, 1)); return
    n = max(3, int(W / dil))
    for j in range(sira):
        t0, t1 = j / sira, (j + 1) / sira + .06; f = lambda t, d: (y1 + (y0 - y1) * t, z1 + (z0 - z1) * t + d)
        for i in range(n):
            k = kat_renk(c, g.r.uniform(.82, 1.12)); x0, x1 = -W / 2 + W * i / n + .012, -W / 2 + W * (i + 1) / n - .012; (ya, za), (yb, zb) = f(t0, .055 + g.r.uniform(-.006, .012)), f(min(t1, 1), .012); g.yuz([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], PARCA, g.at(at, 0, i % 4 / 4, 1, i % 4 / 4 + .25), k, (0, -.3, 1)); g.yuz([(x0, ya, za - .05), (x1, ya, za - .05), (x1, ya, za), (x0, ya, za)], PARCA, g.at(DUZ), kat_renk(k, .62), (0, -1, 0))
    g.yuz([(-W / 2, y1, z1 - .015), (W / 2, y1, z1 - .015), (W / 2, y0, z0 - .015), (-W / 2, y0, z0 - .015)][::-1], PARCA, g.at(at), kat_renk(c, .45), (0, .3, -1))


def demet(g, x, y, z, renk, L=.6, n=7, r=.04, ip=.1, bic='top'):
    """kancadan sarkan dizi: biber, hurma, soğan, ot, çan"""
    if g.kati or g.uzak: return
    i0 = len(g.f); renk = renk if isinstance(renk, list) else [renk]; g.boru([(x, y, z), (x, y, z - ip - (L if bic != 'ot' else .05))], .007, h('#8d7a54'), 3)
    if bic == 'ot':
        for j in range(n): a = j * 6.283 / n; g.boru([(x, y, z - ip), (x + .09 * math.cos(a) * r * 14, y + .07 * math.sin(a) * r * 14, z - ip - L * g.r.uniform(.8, 1.05))], .03, renk[j % len(renk)], 4, BEZ, PARCA, .008)
    elif bic == 'can':
        for j in range(n): q = z - ip - L * j / max(1, n - 1); g.boru([(x, y, q - r * 1.6), (x, y, q)], r, renk[j % len(renk)], 8, METAL, PARCA, r * .45); g.boru([(x, y, q - r * 1.62), (x, y, q - r * 1.9)], r * .3, AHSK, 4)
    else:
        for j in range(n): a = j * 2.4; q = z - ip - L * (j + .5) / n; g.boru([(x, y, q + r * .4), (x + r * 1.1 * math.cos(a), y + r * 1.1 * math.sin(a), q - r * (1.6 if bic == 'biber' else .8))], r * .75, renk[j % len(renk)], 5 if bic == 'biber' else 6, DUZ, PARCA, r * (.12 if bic == 'biber' else .7), True)
    sallan(g, i0, z)


def kazan(g, x, y, z, r, c, ic=h('#b98a4c'), buh=True):
    g.boru([(x, y, z), (x, y, z + r * .95)], r * .82, c, 12, METAL, PARCA, r); g.boru([(x, y, z + r * .92), (x, y, z + r * 1.04)], r * 1.07, kat_renk(c, 1.3), 12, METAL); g.silindir(x, y, z + r * .84, z + r * .88, r * .95, ic, PARCA, 12); buhar_yeri(g, x, y, z + r * 1.1) if buh else None


def sepet(g, x, y, z, r, b, c=h('#a98a55'), ic=None):
    g.boru([(x, y, z), (x, y, z + b)], r * .78, c, 11, BEZ, PARCA, r); g.boru([(x, y, z + b - .02), (x, y, z + b + .03)], r * 1.06, kat_renk(c, .8), 11, BEZ)
    if ic and not g.uzak and not g.kati: [top(g, V((x + r * .55 * (i > 0) * math.cos(i * 1.05), y + r * .55 * (i > 0) * math.sin(i * 1.05), z + b + .01)), r * .33, ic[i % len(ic)], 6) for i in range(7)]


def yalak(g, x, y, w, d, b, c, su=h('#6f9aa6'), at=BETON, buh=False):
    g.kutu((x, y, b * .4), (w, d, b * .8), at, c); [g.kutu((x, y + s * (d / 2 - .07), b * .9), (w, .14, b * .24), at, kat_renk(c, .9)) for s in (-1, 1)]; [g.kutu((x + s * (w / 2 - .07), y, b * .9), (.14, d, b * .24), at, kat_renk(c, .9)) for s in (-1, 1)]; g.kutu((x, y, b * .84), (w - .2, d - .2, .04), PARCA, su, MOLOZ); buhar_yeri(g, x, y, b) if buh else None


def buhar_yeri(g, x, y, z):         # buharı oyundaki ortak dünya sistemi verir: yeri json'a yazılır
    g.buhar.append((round(x, 2), round(z, 2), round(-y, 2)))


# ------------------------------------------------------------------ çıktı
KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/sokak/' + KOY + '/'


def tekle(o):
    me = o.data; u = me.uv_layers.new(name='UV2'); k = []; tur = {BEZM: .7, SAL: .3, SALI: .5, ISI: .9}
    for p in me.polygons: k += [(min(p.material_index, 3) + .5) / 4, tur.get(p.material_index, .1)] * len(p.loop_indices)
    u.data.foreach_set('uv', k); me.uv_layers.active_index = 0; me.materials.clear(); me.materials.append(bpy.data.materials.get('SK_' + KOY) or bpy.data.materials.new('SK_' + KOY)); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.update()


def cikar(isik=.25, yalniz=None):
    os.makedirs(D, exist_ok=True); IMP = open(KOK + 'assets/world_bl/kiri2/ki_kucuk.glb.import', encoding='utf8').read(); mat = 'SK_' + KOY; O = {}
    for ad, (f, yer) in P.items():
        if yalniz and ad not in yalniz: continue
        L = [(f(), 'yakin'), (f(True), 'uzak')] + ([(f(True, True), 'kaba-colonly')] if yer not in ('asma', 'ip', 'yol') else []); q = [v.co for v in L[0][0].data.vertices]; nm = 'sk_%s_%s' % (KOY, ad)
        O[nm] = dict(yer=yer, fp=[round(min(p.x for p in q), 2), round(max(p.x for p in q), 2), round(max(p.y for p in q), 2), round(-min(p.y for p in q), 2)], boy=round(max(p.z for p in q), 2), isik=EK[ad][0], buhar=EK[ad][1], **EKB[ad], ucgen=[L[0][0]['ucgen'], L[1][0]['ucgen']])
        for o in bpy.data.objects: o.select_set(False)
        for o, n in L:
            if not len(o.data.polygons): continue
            bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True); o.data.materials.clear() if n.endswith('-colonly') else tekle(o)
        bpy.ops.export_scene.gltf(filepath=D + nm + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
        s = re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('kiri2/ki_kucuk.glb', 'sokak/%s/%s.glb' % (KOY, nm)).replace('KI_tek', mat).replace('kiri2/' + mat, 'sokak/%s/%s' % (KOY, mat))
        if not os.path.exists(D + nm + '.glb.import'): open(D + nm + '.glb.import', 'w', encoding='utf8', newline='\n').write(s)
        for o, n in L: bpy.data.objects.remove(o)
    dz = [a for a in os.listdir(KOK + 'assets/world_bl/%s2' % KOY) if a.endswith('_dizi.png')]; dz = '%s2/%s' % (KOY, dz[0]) if KOY != 'konoha' else 'sokak/konoha/sk_konoha_dizi.png'
    open(D + mat + '.tres', 'w', encoding='utf8', newline='\n').write('[gd_resource type="ShaderMaterial" load_steps=3 format=3]\n\n[ext_resource type="Shader" path="res://shaders/sokak.gdshader" id="1"]\n[ext_resource type="Texture2DArray" path="res://assets/world_bl/%s" id="2"]\n\n[resource]\nresource_name = "%s"\nshader = ExtResource("1")\nshader_parameter/dizi = ExtResource("2")\nshader_parameter/gunduz = %.2f\n' % (dz, mat, isik))
    p = KOK + 'data/world/sehir/sokak_olcu.json'; J = json.load(open(p, encoding='utf8')) if os.path.exists(p) else {}; J.update(O); json.dump(J, open(p, 'w', encoding='utf8'), indent=0, ensure_ascii=False); print('SOKAK_OK', KOY, len(O), 'ucgen', {k[len(KOY) + 4:]: v['ucgen'][0] for k, v in O.items()})


def onizle(yol, sut=5, ara=5.2):
    """bütün parçalar yan yana, alacakaranlık"""
    sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.42, .5, .62, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .8
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 1.5; s.color = (1, .95, .9); s.angle = .1; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(46), 0, math.radians(-35)); sc.collection.objects.link(o)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'
    g = Ag(1); g.duz([(-90, -90, -.02), (90, -90, -.02), (90, 90, -.02), (-90, 90, -.02)], BETON, h('#5d6266'), (0, 0, 1)); sc.collection.objects.link(bitir(g, 'zemin')); L = list(P); sat = (len(L) + sut - 1) // sut
    for i, ad in enumerate(L):
        o = P[ad][0](); sc.collection.objects.link(o); x, y = (i % sut) * ara, -(i // sut) * 5.4; o.location = (x, y, {'asma': 3.1, 'ip': 2.2}.get(P[ad][1], 0))
        t = bpy.data.curves.new(ad, 'FONT'); t.body = ad; t.size = .34; q = bpy.data.objects.new('t', t); q.location = (x - 1.6, y - 2.3, .02); sc.collection.objects.link(q)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; w, d = sut * ara, sat * 5.4; c.data.ortho_scale = w + .5; sc.render.resolution_x = 2000; sc.render.resolution_y = int(2000 * (d * .66 + 2.6) / w)
    t = V(((sut - 1) * ara / 2, -(sat - 1) * 5.4 / 2, .9)); c.location = t + V((0, -1, .85)).normalized() * 60; c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = yol; bpy.ops.render.render(write_still=True); print('ONIZLE_OK')
