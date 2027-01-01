"""Amegakure girisi (2026-12-24, kullanici hedefi refs/places/ame/giris_hedef_solda.png: islak tas set yolu, iki ayakli kapi, tek sira telli direk).
Duzen / his referanstan, parcalar bizim: iri tas doseme, blok yan duvar, payanda; kapi = savak kapisi (yagmur koyu: kalkmis celik savak kapagi,
kirisin ustunden dolasan tahliye borulari, bakir yesili sapkalar). Cikti: ame2/am_set, am_set_kemer, am_giris, am_direk (.glb: yakin + uzak + carpisma).
Orijin: yol ustu ortasi, z = 0 yol yuzu; on = -Y (oyunda +z). Islak doseme: kose rengi alfa 0 (am_tek.gdshader g_wet ile parlatir).
blender -b --python giris.py -- [bak klasoru]   (klasor verilirse yalniz onizleme)"""
import sys, os, re, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from binalar import *
from mathutils import Vector as V, Matrix
TAS, TASA, TASK, DOS, DERZ = h('#7c8184'), h('#90969a'), h('#5b6165'), h('#868d92'), h('#33383c'); BAK, BAKK, CEL, CELK, KRL = h('#5d8078'), h('#45625c'), h('#5a646b'), h('#3c444a'), h('#8d4a4a')
Y2, KORK, ALT, BOY = 6.2, .75, -5.2, 8.   # yurunen yari genislik, korkuluk yuksekligi, golun dibi, parca boyu
kat = lambda c, k: tuple(x * k for x in c)


def blok(g, x, y, z, w, d, b, c, m=SIVA, bos=()): g.kutu((x, y, z + b / 2), (w, d, b), m, c, alt=.9, bos=bos)


def yan(g, sx, y0, y1, z0=-2.35):   # suya inen blok duvar: iki sira iri tas, altta su izi koyu
    if g.uzak: blok(g, sx * (Y2 + .3), (y0 + y1) / 2, ALT, .8, y1 - y0, -ALT, TASK); return
    n = max(1, round((y1 - y0) / 2)); w = (y1 - y0) / n
    blok(g, sx * (Y2 + .22), (y0 + y1) / 2, ALT, .7, y1 - y0, -ALT - .05, kat(TASK, .55))
    for s, (za, zb) in enumerate(((-1.18, -.08), (z0, -1.22))):
        for i in range(n + s % 2):
            a = max(y0, y0 + (i - .5 * (s % 2)) * w) + .02; b = min(y1, y0 + (i + 1 - .5 * (s % 2)) * w) - .02
            if b - a < .2: continue
            k = g.r.uniform(.86, 1.08) * (1 if s == 0 else .66); blok(g, sx * (Y2 + .42 + g.r.uniform(0, .05)), (a + b) / 2, za, .5, b - a, zb - za, kat(TAS, k), bos=(2,) if sx > 0 else (3,))


def ust(g, y0=-BOY / 2, y1=BOY / 2):   # doseme + korkuluk
    if g.uzak: g.kutu((0, 0, -.45), (2 * Y2, y1 - y0, .9), BETON, DOS + (0.,), bos=(5,))
    else:
        g.kutu((0, 0, -.5), (2 * Y2 + .3, y1 - y0, .9), BETON, DERZ, bos=(5,))
        for i in range(3):
            for j in range(2):
                w = 2 * Y2 / 3; d = (y1 - y0) / 2; x, y = -Y2 + (i + .5) * w, y0 + (j + .5) * d; k = g.r.uniform(.9, 1.07); dz = g.r.uniform(-.012, .0)
                g.kutu((x, y, -.06 + dz), (w - .05, d - .05, .12), BETON, kat(DOS, k) + (0.,), bos=(5,))
    for sx in (-1, 1):
        n = 1 if g.uzak else 2
        for j in range(n): d = (y1 - y0) / n; blok(g, sx * (Y2 + .28), y0 + (j + .5) * d, -.1, .5, d - (0 if g.uzak else .03), KORK - .06, kat(TASA, g.r.uniform(.9, 1.05)))
        g.kutu((sx * (Y2 + .28), 0, KORK - .08), (.66, y1 - y0, .16), BETON, TASA)


def renk4(g):   # kutu() uclu renk bekler: alfa kutu icinde carpilmasin
    pass


@bina('set', 8, 7, (0, 0))
def set_(g):
    ust(g)
    for sx in (-1, 1):
        yan(g, sx, -BOY / 2, BOY / 2)
        blok(g, sx * (Y2 + .62), -BOY / 2, ALT, .75, .95, -ALT + .28, kat(TASK, 1.1)); g.kutu((sx * (Y2 + .62), -BOY / 2, .34), (.95, 1.15, .14), BETON, TASA)   # payanda: parca ekini kapatir
        g.boru([(sx * (Y2 + .3), 1.9, -.28), (sx * (Y2 + 1.), 1.9, -.36)], .11, CELK, 7)   # yagmur oluklari
    for sy in (-1, 1): g.kutu((0, sy * (BOY / 2 - .1), ALT / 2 - .5), (2 * Y2 + .6, .2, -ALT - 1.), SIVA, kat(TASK, .6), bos=(4, 5))


@bina('set_kemer', 8, 7, (0, 0))
def kemer_(g):   # altindan su (ve kayik) gecen parca
    ust(g); r = 2.7; zy = -3.2; n = 5 if g.uzak else 12; nok = [(-r * math.cos(math.pi * i / n), zy + 2.45 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for sx in (-1, 1):
        X = sx * (Y2 + .62)
        for sy in (-1, 1): blok(g, sx * (Y2 + .3), sy * (r + (BOY / 2 - r) / 2), ALT, .66, BOY / 2 - r, -ALT, TASK); g.duz([(X, sy * r, ALT), (X, sy * BOY / 2, ALT), (X, sy * BOY / 2, -.05), (X, sy * r, -.05)], SIVA, kat(TAS, .85), (sx, 0, 0))
        for (a, za), (b, zb) in zip(nok[:-1], nok[1:]):
            g.duz([(X, a, za), (X, b, zb), (X, b, -.05), (X, a, -.05)], SIVA, kat(TAS, .92), (sx, 0, 0))
        if not g.uzak:
            for i in range(n):   # kemer taslari
                a = math.pi * (i + .5) / n; g.kutu((X, -(r + .2) * math.cos(a), zy + 2.62 * math.sin(a)), (.22, .72, .42), SIVA, kat(TASA, g.r.uniform(.85, 1.05)), R=Matrix.Rotation(-(a - math.pi / 2), 3, 'X').to_3x3() if False else Matrix.Rotation(math.pi / 2 - a, 3, 'X'))
        blok(g, sx * (Y2 + .62), -BOY / 2, ALT, .75, .95, -ALT + .28, kat(TASK, 1.1)); g.kutu((sx * (Y2 + .62), -BOY / 2, .34), (.95, 1.15, .14), BETON, TASA)
    for (a, za), (b, zb) in zip(nok[:-1], nok[1:]): g.duz([(-Y2 - .62, a, za), (Y2 + .62, a, za), (Y2 + .62, b, zb), (-Y2 - .62, b, zb)], SIVA, kat(TASK, .7), (0, -(a + b) / 2, -1 - (za + zb) * 0))
    for sy in (-1, 1): g.duz([(-Y2 - .62, sy * r, ALT), (Y2 + .62, sy * r, ALT), (Y2 + .62, sy * r, zy), (-Y2 - .62, sy * r, zy)], SIVA, kat(TASK, .6), (0, -sy, 0))


@bina('giris', 15, 10, (0, 0))
def giris_(g):
    IC, AW, AD, H = 5.3, 4.4, 4.6, 12.2   # aciklik yarisi, ayak genisligi / derinligi, ayak boyu
    for sx in (-1, 1):
        X = sx * (IC + AW / 2)
        blok(g, X, 0, ALT, AW + .9, AD + 1., -ALT + .5, kat(TASK, .95)); g.kutu((X, 0, .62), (AW + 1.1, AD + 1.2, .24), BETON, TASA)   # suya inen kaide
        if g.uzak: blok(g, X, 0, .7, AW, AD, H - .7, TAS)
        else:
            blok(g, X, 0, .7, AW - .1, AD - .1, H - .7, DERZ); z = .74; s = 0
            while z < H - .3:   # sira sira kesme tas
                b = min(.98 + .12 * ((s * 7) % 3 - 1), H - z); k = 3 if s % 2 else 2
                for yy, L, nx in ((-1, AW, 0), (1, AW, 0), (-1, AD, 1), (1, AD, 1)):
                    for i in range(k):
                        w = L / k; u = -L / 2 + (i + .5) * w; c = kat(TAS, g.r.uniform(.84, 1.1) * (1 - .16 * max(0, 1 - z / 4))); o = (.03 + g.r.uniform(0, .03))
                        if nx == 0: g.kutu((X + u, yy * (AD / 2 + o / 2 - .06), z + b / 2), (w - .04, .12 + o, b - .04), SIVA, c, alt=.92, bos=(1,) if yy < 0 else (0,))
                        else: g.kutu((X + yy * (AW / 2 + o / 2 - .06), u, z + b / 2), (.12 + o, w - .04, b - .04), SIVA, c, alt=.92, bos=(3,) if yy < 0 else (2,))
                z += b; s += 1
        for ux in (-1, 1):   # kose celikleri
            for uy in (-1, 1): g.kutu((X + ux * (AW / 2 + .05), uy * (AD / 2 + .05), H / 2 + .4), (.3, .3, H - .7), PARCA, CEL, at=METAL)
        for zz in (4.3, 8.5): g.kutu((X, 0, zz), (AW + .3, AD + .3, .26), PARCA, CELK, at=DUZ)
        for uy in (-1, 1):   # nobetci odasi: isikli dar pencereler
            for q in (-1, 1): g.kutu((X + q * .95, uy * (AD / 2 + .08), 6.4), (.95, .14, 1.25), PARCA, CELK, at=DUZ); g.kutu((X + q * .95, uy * (AD / 2 + .13), 6.4), (.72, .1, 1.), PARCA, (1, 1, 1), at=CAM)
        g.kutu((X - sx * (AW / 2 + .06), 0, 1.75), (.16, 1.3, 2.3), PARCA, (1, 1, 1), at=KAPI)
        # sapka: tasan doseme + bakir yesili kirik egimli dam + kose oluklari + uyari lambasi
        g.kutu((X, 0, H + .16), (AW + 1.2, AD + 1.2, .34), BETON, TASA); e0, e1 = (AW / 2 + .85, AD / 2 + .85, H + .33), (AW / 2 - .6, AD / 2 - .6, H + 1.35); e2 = (.32, .32, H + 2.05)
        for (a, b, za), (c, d, zb), kk in ((e0, e1, 1.), (e1, e2, .88)):
            for (n, P) in (((0, -1, .6), ((-a, -b, za), (a, -b, za), (c, -d, zb), (-c, -d, zb))), ((0, 1, .6), ((a, b, za), (-a, b, za), (-c, d, zb), (c, d, zb))), ((-1, 0, .6), ((-a, b, za), (-a, -b, za), (-c, -d, zb), (-c, d, zb))), ((1, 0, .6), ((a, -b, za), (a, b, za), (c, d, zb), (c, -d, zb)))):
                g.yuz([(X + p[0], p[1], p[2]) for p in P], PARCA, g.at(BEZ), kat(BAK, kk), n)
        g.kutu((X, 0, H + .3), (AW + 1.72, AD + 1.72, .12), PARCA, BAKK, at=DUZ)
        for ux in (-1, 1):
            for uy in (-1, 1): g.boru([(X + ux * (AW / 2 + .7), uy * (AD / 2 + .7), H + .2), (X + ux * (AW / 2 + 1.25), uy * (AD / 2 + 1.25), H + .02)], .1, CELK, 6)
        g.boru([(X, 0, H + 1.95), (X, 0, H + 4.3)], .07, CELK, 6, r2=.03); g.kutu((X, 0, H + 2.35), (.42, .42, .42), PARCA, (1, 1, 1), at=KARA)
    # kiris: beton hatil + celik kafes alin, ustunde devriye yolu, altinda kalkmis savak kapagi
    W = 2 * IC + .2; g.kutu((0, 0, 9.75), (W, 2.5, 1.5), BETON, TAS)
    for uy in (-1, 1):
        for zz in (9.08, 10.42): g.kutu((0, uy * 1.34, zz), (W, .22, .26), PARCA, CEL, at=METAL)
        if not g.uzak:
            for i in range(9):
                if i == 4: continue
                g.kutu((-W / 2 + (i + .5) * W / 9, uy * 1.32, 9.75), (.16, .16, 1.15), PARCA, CELK, at=DUZ)
        g.kutu((0, uy * 1.42, 9.75), (2.1, .2, 2.1), PARCA, CELK, at=DUZ); P = [(-.92 * -uy, uy * 1.54, 8.83), (.92 * -uy, uy * 1.54, 8.83), (.92 * -uy, uy * 1.54, 10.67), (-.92 * -uy, uy * 1.54, 10.67)]; g.yuz(P, PARCA, g.at(RUZGAR), (.92, .95, .98), (0, uy, 0))   # koy isareti
        for zz in (11.05, 11.5): g.boru([(-W / 2, uy * 1.15, zz), (W / 2, uy * 1.15, zz)], .05, CELK, 5)
        if not g.uzak:
            for i in range(7): g.boru([(-W / 2 + .3 + i * (W - .6) / 6, uy * 1.15, 10.5), (-W / 2 + .3 + i * (W - .6) / 6, uy * 1.15, 11.5)], .045, CELK, 5)
    g.kutu((0, 0, 8.3), (W - .1, .34, 1.7), PARCA, CEL, at=PANJUR + 5 if False else BEZ)
    for zz in (7.55, 8.3, 8.95): g.kutu((0, 0, zz), (W - .1, .56, .2), PARCA, CELK, at=DUZ)
    for i in range(13 if not g.uzak else 0): g.kutu((-W / 2 + .45 + i * (W - .9) / 12, 0, 7.2), (.3, .3, .5), PARCA, CELK, at=DUZ)   # savak disleri
    for sx in (-1, 1):   # tahliye borusu: kirisin ustunden ayagin dis yuzune, oradan gole
        q = .34; x0, x1 = sx * 1.6, sx * (IC + AW + .55); g.boru([(x0, .45 * sx, 10.4), (x0, .45 * sx, 11.7), (sx * 2.2, .45 * sx, 12.05), (sx * (IC - .3), .45 * sx, 12.05)], q, BOR, 9)
        g.boru([(x1, .9, 9.6), (x1, .9, ALT + 1.)], q, BOR, 9); g.boru([(sx * (IC + AW - .4), .9, 9.9), (x1 - sx * .3, .9, 9.9), (x1, .9, 9.6)], q, BOR, 9)
        for zz in (2.4, 6.2): g.kutu((x1, .9, zz), (.9, .9, .16), PARCA, CELK, at=DUZ)
        g.boru([(sx * 3.3, 0, 7.5), (sx * 3.3, 0, 6.6)], .035, CELK, 4); g.kutu((sx * 3.3, 0, 6.45), (.5, .5, .62), PARCA, CELK, at=DUZ); g.kutu((sx * 3.3, 0, 6.42), (.54, .54, .4), PARCA, (1, 1, 1), at=CAM)   # asili sinyal feneri


def direk0(g, tel=True):   # 24 m arayla dizilir; teller on (-Y) yondeki direge gider
    if g.uzak: g.kutu((0, 0, 4.9), (.3, .3, 11.2), BETON, TASA); g.kutu((0, 0, 9.7), (2.1, .16, .16), PARCA, CELK, at=DUZ); g.kutu((.52, 0, 7.6), (.62, .62, 1.3), PARCA, CEL, at=DUZ); return
    g.boru([(0, 0, -.7), (0, 0, 4.5), (0, 0, 10.6)], .2, TASA, 9, DUZ, BETON, .13); g.kutu((0, 0, .1), (.72, .72, .36), BETON, TASK)
    for z, w in ((9.7, 2.1), (9.05, 1.5)):
        g.kutu((0, .16, z), (w, .12, .14), PARCA, CELK, at=DUZ)
        for sx in (-1, 1): g.boru([(sx * w * .4, .16, z - .02), (0, .16, z - .55)], .03, CELK, 4)
    U = [(-.92, 9.84), (0., 10.68), (.92, 9.84)]
    for x, z in U: g.boru([(x, .16 if x else 0, z - .1), (x, .16 if x else 0, z + .16)], .075, h('#c9d2d4'), 7, DUZ, kapak=True)
    g.boru([(.52, 0, 6.95), (.52, 0, 8.25)], .31, CEL, 12, METAL, kapak=True); g.boru([(.52, 0, 8.25), (.52, 0, 8.42)], .24, CELK, 10, DUZ, kapak=True)   # trafo kazani
    for z in (7.2, 8.0): g.kutu((.24, 0, z), (.5, .5, .08), PARCA, CELK, at=DUZ)
    for q in (-.12, .12): g.boru([(.52 + q, 0, 8.42), (.52 + q, 0, 8.66)], .045, h('#c9d2d4'), 6, DUZ); g.boru([(.52 + q, 0, 8.66), (.4 + q, .1, 9.3), (.92, .16, 9.9)], .018, KARAN, 4, DUZ)
    for i in range(7): g.boru([(-.2, 0, 2.2 + i * .62), (-.42, 0, 2.2 + i * .62)], .02, CELK, 4, DUZ)   # tirmanma demirleri
    for x, z in U if tel else ():
        P = [(x, (.16 if x else 0) - 24. * t, z + .16 - 1.05 * 4 * t * (1 - t)) for t in [i / 8 for i in range(9)]]; g.boru(P, .022, KARAN, 3, DUZ)


bina('direk', 11, 3, (0, 0))(direk0); bina('direk_son', 11, 3, (0, 0))(lambda g: direk0(g, False))   # _son: dizinin ucu, telsiz
KARAN = h('#1d2124')
AD_ = ('set', 'set_kemer', 'giris', 'direk', 'direk_son')
_kutu = Ag.kutu


def kutu4(s, ort, boy, m, c, **k):   # alfali renk (islak isareti) kutu icindeki ton carpiminda bozulmasin
    if len(c) < 4: return _kutu(s, ort, boy, m, c, **k)
    i = len(s.c); _kutu(s, ort, boy, m, c[:3], **k); s.c[i:] = [[tuple(q) + (c[3],) for q in L] for L in s.c[i:]]


Ag.kutu = kutu4
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    KOK = 'D:/Naruto 3D Game/godot/'; D = KOK + 'assets/world_bl/ame2/'

    def tekle(o):
        me = o.data; u = me.uv_layers.new(name='UV2'); k = []
        for p in me.polygons: k += [(min(p.material_index, 3) + .5) / 4, .5] * len(p.loop_indices)
        u.data.foreach_set('uv', k); me.uv_layers.active_index = 0; me.materials.clear(); me.materials.append(bpy.data.materials.get('AM_tek') or bpy.data.materials.new('AM_tek')); me.polygons.foreach_set('material_index', [0] * len(me.polygons))

    if A:   # onizleme
        O = A[0]; os.makedirs(O, exist_ok=True); sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (.50, .56, .66, 1); bg.inputs[1].default_value = .8
        s = bpy.data.lights.new('s', 'SUN'); s.energy = 2.2; s.angle = .1; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(46), 0, math.radians(-34)); sc.collection.objects.link(o)
        sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = 1500; sc.render.resolution_y = 850; sc.render.image_settings.file_format = 'JPEG'
        w = Ag(1); w.duz([(-300, -300, -1.55), (300, -300, -1.55), (300, 300, -1.55), (-300, 300, -1.55)], BETON, h('#4d5f6c'), (0, 0, 1)); sc.collection.objects.link(bitir(w, 'su'))
        for m in bpy.data.materials: m.use_backface_culling = True   # oyundaki gibi: ters yuz gorunmez
        M = {a: B[a]() for a in AD_}; print({a: (M[a]['ucgen'], B[a](False, 0, True)['ucgen']) for a in AD_})
        def koy(a, y, x=0):
            q = bpy.data.objects.new(a, M[a].data); q.location = (x, y, 0); sc.collection.objects.link(q)
        for i in range(12): koy('set_kemer' if i == 3 else 'set', -44 + i * 8)
        koy('giris', 8); [koy('direk', -40 + 24 * i, 5.55) for i in range(4)]
        c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 28; c.data.clip_end = 900
        for ad, p, t in (('a_yol', (-1.5, -38, 2.4), (0, 8, 4.5)), ('b_yan', (30, -40, 7), (0, -12, 1)), ('c_kapi', (-10, -14, 5), (1, 8, 7)), ('d_ici', (3, 24, 2.2), (-1, 6, 6.5))):
            c.location = p; c.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = O + '/' + ad + '.jpg'; bpy.ops.render.render(write_still=True)
        print('BAK_OK'); sys.exit()
    IMP = open(D + 'am_depo.glb.import', encoding='utf8').read()
    for ad in AD_:
        L = [(B[ad](), 'yakin'), (B[ad](False, 0, True), 'uzak'), (B[ad](False, 0, True, True), 'kaba-colonly')]; tr = [o['ucgen'] for o, _ in L]
        for o in bpy.data.objects: o.select_set(False)
        for o, n in L:
            bpy.context.scene.collection.objects.link(o); o.name = n; o.data.name = n; o.select_set(True)
            if n.endswith('-colonly'): o.data.materials.clear()
            else: tekle(o)
        bpy.ops.export_scene.gltf(filepath=D + 'am_' + ad + '.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_animations=False)
        if not os.path.exists(D + 'am_' + ad + '.glb.import'): open(D + 'am_' + ad + '.glb.import', 'w', encoding='utf8', newline='\n').write(re.sub(r'\nuid=.*|\npath=.*|\ndest_files=.*', '', IMP).replace('am_depo', 'am_' + ad))
        for o, n in L: bpy.data.objects.remove(o)
        print('CIKTI', ad, tr)
    print('CIKTI_OK')
