"""Kaguya kemikleri -> fx_bl/kaguya/kemik.glb. Hepsi +Y boyunca, dipte kalın, uçta keskin; tek uzun pah açık, kök gölgeli.
COLOR.r boyalı ton, COLOR.a 1 = pah / keskin yüz.  blender -b --python plan/blender/kaguya/kemik.py"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../kukla/kukla.py'), encoding='utf8').read().split("temiz()\nb = nesne('bel'")[0])
CIK = KOK + '/godot/assets/fx_bl/kaguya'
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))


def lof(p, n, m, merkez, kesit, ton_, kapa=True):
    """merkez(s)->(x,z) kayma ve y; kesit(s,a)->yarıçap çarpanlı (x,z); ton_(s,a)->(r,pah)"""
    V, C, F = [], [], []
    for j in range(n + 1):
        s = j / n; o = np.array(merkez(s))
        for i in range(m):
            a = 2 * math.pi * i / m; x, z = kesit(s, a); r, ph = ton_(s, a); V.append(o + (x, 0, z)); C.append((r, 0, 0, ph))
    for j in range(n):
        for i in range(m): a, b = j * m + i, j * m + (i + 1) % m; F.append((a, a + m, b + m, b))
    if kapa: V.append(np.array(merkez(0)) - (0, .01, 0)); C.append((.1, 0, 0, 0)); k = len(V) - 1; F += [(k, i, (i + 1) % m) for i in range(m)]
    p.ek(V, F, C); return p


def diken(p, eg=.16, dip=.12, faz=0., yassi=.72, bogum=0., yan=0., y0=0., oy=1., ox=0., oz=0.):
    """hafif eğri diken: pah a≈0 yönünde düzleşmiş yüz"""
    def mer(s): return (ox + yan * s * s * oy, y0 + s * oy, oz + eg * s * s * oy)
    def yr(s): return dip * oy * ((1 - s) ** .72 * (.62 + .38 * (1 - s)) + .35 * math.exp(-(s / .07) ** 2) + bogum * .10 * math.sin(s * 19 + faz) * (1 - s)) + .0015
    def kes(s, a):
        r = yr(s); x, z = math.cos(a) * r, math.sin(a) * r * yassi; d = max(0, math.cos(a - .5)); sinir = r * lerp(.92, .30, sm(.12, .5, s))
        k = x * math.cos(.5) + z * math.sin(.5)
        if k > sinir: x -= (k - sinir) * math.cos(.5); z -= (k - sinir) * math.sin(.5)
        return x, z
    def tn(s, a):
        pah = 1. if math.cos(a - .5) > lerp(.95, .42, sm(.12, .5, s)) and s > .12 else 0.
        return (min(1, .12 + .62 * sm(0, .34, s) + .16 * math.sin(a * 3 + s * 8 + faz) * (1 - s) + .28 * pah + .10 * math.sin(s * 47 + faz) * (1 - s)), pah)
    return lof(p, 22, 14, mer, kes, tn)


def lerp(a, b, t): return a + (b - a) * t


def kilic():
    """el kılıcı (gerçek ölçü m): bir avuçluk sap, eklem başı, iki yandan traşlı hafif eğri namlu. Köken avuç ortası"""
    p = P(); eg = lambda y: -.055 * max(0, y - .05) ** 2 * 1.0 + .10 * max(0, y - .62) ** 2
    # sap
    pr = [(-.115, .004), (-.112, .020), (-.100, .027), (-.084, .024), (-.072, .0165), (-.03, .0150), (.02, .0155), (.055, .0165), (.068, .024), (.080, .029), (.092, .026), (.104, .018)]
    lof(p, len(pr) - 1, 12, lambda s: (0, pr[round(s * (len(pr) - 1))][0], 0), lambda s, a: (math.cos(a) * pr[round(s * (len(pr) - 1))][1] * (1 + .16 * (abs(math.sin(a)) > .8) * (s > .6)), math.sin(a) * pr[round(s * (len(pr) - 1))][1] * 1.12),
        lambda s, a: (.25 + .5 * (pr[round(s * (len(pr) - 1))][1] - .015) / .012 + .1 * math.sin(a * 4), 0))
    # namlu: elmas kesit, z ekseni genişlik
    def kes(s, a):
        w = .040 * (1 - .28 * s) * (1 - sm(.84, 1.0, s) ** 1.4) * (.72 + .28 * sm(0, .06, s)) + .0008; t = .0095 * (1 - .55 * s) * (1 - sm(.9, 1., s)) + .0004
        c, z = math.cos(a), math.sin(a); return (math.copysign(abs(c) ** 1.0, c) * t * (1 if abs(z) < .62 else .8), z * w * (1.0 + .05 * math.sin(s * 9)))
    def tn(s, a):
        z = abs(math.sin(a)); k = 1. if z > .72 and s > .05 else 0.; return (.18 + .44 * sm(0, .15, s) + .40 * k - .22 * (abs(z - .62) < .1) * (s > .05), k)
    lof(p, 30, 16, lambda s: (0, .09 + s * .93, eg(.09 + s * .93)), kes, tn); return p


def bicak():
    """önkol / dirsek / diz bıçağı: +Y boyunca 1, kökte etli yumru, orak kavisli yassı (+Z iç kenar keskin)"""
    p = P()
    mer = lambda s: (0, s * (1 - .10 * s * s), .26 * s * s)
    def kes(s, a):
        w = (.070 * (1 - .15 * s) + .035 * math.exp(-(s / .09) ** 2)) * (1 - sm(.62, 1., s) ** 1.5) + .001; t = (.030 * (1 - s) + .008 + .030 * math.exp(-(s / .08) ** 2)) * (1 - sm(.85, 1, s)) + .0008
        z = math.sin(a); return math.cos(a) * t * (1 if z < .3 else .75), z * w
    def tn(s, a):
        k = 1. if math.sin(a) > .55 and s > .10 else 0.; return (.10 + .52 * sm(0, .25, s) + .42 * k + .12 * math.sin(a * 2 + 1) * (1 - k) + .07 * math.sin(s * 40), k)
    lof(p, 26, 14, mer, kes, tn); return p


def omur():
    """omur: geniş orta disk, arkaya (-Y) bakan iki yan çıkıntı, sırt dikeni, ince bağlantı. ~1 boy"""
    p = P(); pr = [(-.52, .050), (-.40, .060), (-.28, .075), (-.20, .17), (-.15, .245), (-.08, .27), (0, .235), (.07, .265), (.14, .24), (.19, .16), (.28, .075), (.42, .055), (.52, .048)]
    T = [.1, .15, .25, .5, .8, .95, .45, .9, .85, .5, .25, .15, .1]; n = len(pr) - 1
    lof(p, n, 16, lambda s: (0, pr[round(s * n)][0], 0), lambda s, a: (math.cos(a) * pr[round(s * n)][1], math.sin(a) * pr[round(s * n)][1] * (.86 if math.sin(a) > 0 else .72)), lambda s, a: (T[round(s * n)] - .1 * (math.sin(a) < -.6), 0))
    for sx in (-1, 1): tup(p, [(sx * .16, .06, .02), (sx * .36, .02, .05), (sx * .52, -.12, .06), (sx * .60, -.34, .04)], [.080, .070, .048, .004], (.35, 0, 0), 0., 8, (1., 0, 0))
    tup(p, [(0, .05, .14), (0, .0, .32), (0, -.12, .44), (0, -.32, .50)], [.075, .060, .040, .004], (.4, 0, 0), 0., 8, (1., 0, 0)); return p


def yaprak():
    """matkap yaprağı: bilekte geniş, uçta tek noktada birleşen burgulu kalın plaka; bir kenarı komşusunun üstüne biner. +Y boyunca 1"""
    p = P(); n, m = 40, 8; V, C, F = [], [], []
    R = lambda s: (.30 * sm(-.06, .16, s) * (1 - s) ** .86 + .004)
    for kat in (0, 1):
        for j in range(n + 1):
            s = j / n; a0 = s * 4.3
            for i in range(m + 1):
                u = i / m; a = a0 + (u - .5) * 1.75; k = .030 * (1 - s) * math.sin(math.pi * min(1, max(0, u)) ** .8) + .002
                r = R(s) * (1 + .26 * u ** 1.5) - (k if kat else 0) + .012 * (1 - s) * math.sin(u * math.pi)
                V.append((math.cos(a) * r, s, math.sin(a) * r)); ph = 1. if u > .80 else 0.
                C.append(((.10 + .50 * u + .20 * sm(0, .2, s) + .25 * ph) * (1 if kat == 0 else .35), 0, 0, ph if kat == 0 else 0))
    W = m + 1; K = W * (n + 1)
    for kat in (0, 1):
        for j in range(n):
            for i in range(m): a = kat * K + j * W + i; f = (a, a + W, a + W + 1, a + 1); F.append(f if kat == 0 else f[::-1])
    for j in range(n):
        for i in (0, m): a, b = j * W + i, (j + 1) * W + i; f = (a, a + K, b + K, b); F.append(f if i == 0 else f[::-1])
    p.ek(V, F, C); return p


def mermi():   # fırlayan uzun kemik: dipte yuvarlak eklem başı, boyunca tek pah, uçta keskin
    def yr(s): return .052 * (1 - max(0, (s - .12) / .88) ** 2.2) * (.80 + .45 * math.exp(-((s - .05) / .045) ** 2) + .22 * math.exp(-((s - .14) / .03) ** 2)) * min(1, (s + .004) * 45) ** .5 + .0012
    def kes(s, a):
        r = yr(s); x, z = math.cos(a) * r, math.sin(a) * r * .8; k = max(0, x - r * (.45 if s > .2 else 1.)); return x - k, z
    return lof(P(), 34, 12, lambda s: (.03 * math.sin(s * 3), s, .05 * s * s), kes, lambda s, a: (.15 + .55 * sm(0, .12, s) + .25 * (math.cos(a) > .45 and s > .2) - .2 * math.exp(-((s - .10) / .02) ** 2), 1. if math.cos(a) > .45 and s > .2 else 0.))


def oz():   # matkabın düz taşıyıcısı: yivli koni
    return lof(P(), 20, 20, lambda s: (0, -.05 + s * 1.09, 0), lambda s, a: tuple(q * (.17 * (1 - s) ** .9 + .004) * (1 - .14 * (math.cos(a * 5) > .3)) for q in (math.cos(a), math.sin(a))), lambda s, a: (.55 + .3 * math.cos(a * 5) - .3 * (1 - sm(0, .2, s)), 0))


def parmak():   # atılan parmak kemiği: iki boğum başı, sivri uç
    pr = [(-.42, .02), (-.38, .15), (-.28, .19), (-.16, .13), (.0, .085), (.14, .10), (.24, .15), (.32, .135), (.42, .075), (.58, .004)]; T = [.2, .7, .9, .5, .3, .5, .95, .9, 1., 1.]; n = len(pr) - 1
    return lof(P(), n, 10, lambda s: (0, pr[round(s * n)][0], 0), lambda s, a: (math.cos(a) * pr[round(s * n)][1] * 1.1, math.sin(a) * pr[round(s * n)][1] * .85), lambda s, a: (T[round(s * n)] - .12 * math.sin(a), 0))


temiz()
A = 50
for k, (eg, dip, yas, bg, yan) in enumerate([(.16, .11, .72, 0, .05), (-.10, .13, .80, .9, -.09), (.28, .09, .62, .4, .02)]): nesne('diken%d' % k, diken(P(), eg, dip, k * 2.1, yas, bg, yan), aci=A)
# orman gövdeleri: 0 geniş dipli öndeki, 1 uzun ince arkadaki, 2 çatallı
p = diken(P(), .10, .20, .4, .85, .7, .06); diken(p, .30, .15, 1.9, .8, .3, .22, .0, .46, .10, .03); diken(p, -.35, .14, 4., .8, .3, -.25, .0, .33, -.10, -.02); nesne('orman0', p, aci=A)
nesne('orman1', diken(P(), .20, .085, 3.1, .78, .9, -.10), aci=A)
p = diken(P(), .06, .125, 5.2, .8, .6, -.04); diken(p, .42, .15, .7, .8, .2, .5, .40, .40, .0, .0); nesne('orman2', p, aci=A)
nesne('kilic', kilic(), aci=40); nesne('bicak', bicak(), aci=40); nesne('omur', omur(), aci=50); nesne('yaprak', yaprak(), aci=50); nesne('oz', oz(), aci=40); nesne('parmak', parmak(), aci=60); nesne('mermi', mermi(), aci=50)
yaz('kemik')
import bpy
from mathutils import Vector
s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'STUDIO'; s.display.shading.color_type = 'MATERIAL'; s.display.shading.show_cavity = True
L = [o for o in bpy.data.objects if o.type == 'MESH']; xs = 0
for o in L: o.location.x = xs; xs += .75
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.type = 'ORTHO'; c.data.ortho_scale = xs + .4; s.collection.objects.link(c); c.location = (xs / 2 - .4, -8, 2.4); c.rotation_euler = (Vector((xs / 2 - .4, 0, .4)) - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
s.render.resolution_x = 2000; s.render.resolution_y = 420; s.render.filepath = KOK + '/_tmp/ornek5/b.png'; bpy.ops.render.render(write_still=True)
