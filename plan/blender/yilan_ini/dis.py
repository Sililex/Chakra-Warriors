"""Nukegara no Ana'nin dagdaki girisi: kurumus dev kuyu. Ozgun tasarim: sekiz kenarli bazalt kuyu, pul cinili bilezik, uc ayakli bakir cikrik,
kurutma direklerinde gerili dokulmus deriler, kuyuya inen kirik basamaklar. Kuzey = +Y (dag), meydan gunde.
blender -b --python dis.py -- BAK_KLASORU | yaz"""
import sys, os, math; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
ARG = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
import ini as N; from ini import *
KY = 12.; KR = 5.2; KOT = 3.4   # kuyu tas setin ustunde: icindeki derinlik araziyi delmeden gorunur
#  # kuyunun merkezi (y) ve ic yaricapi


def kaya_f(X, Y, Z):   # kuyuyu kuzeyden saran alcak bazalt sirt: sutunlu, basamakli
    d = np.full(np.broadcast(X, Y, Z).shape, 9.); r = np.random.RandomState(5)
    for i in range(46):
        t = math.radians(r.uniform(-8, 188)); q = r.uniform(12.5, 21.); x, y = q * math.cos(t), KY + q * math.sin(t) * .9; H = (2.2 + (q - 12) * .95) * (.65 + .6 * math.sin(max(0, min(math.pi, t)))) * r.uniform(.75, 1.25); w = r.uniform(1.5, 2.5)
        a = np.arctan2(Y - y, X - x); m = np.hypot(X - x, Y - y) * (1 + .05 * np.cos(6 * a + i)); d = np.minimum(d, np.maximum(m - w, Z - H))
    return d + .12 * gur(X * .7, Y * .7, Z * .3)


def kaya_renk(P, Nn, G):
    x, y, z = P.T; T = np.array([c[:3] for c in BAZALT]); i = (np.floor(x * .5 + 2.3 * gur(x * .2, y * .2, 1.)).astype(int) + np.floor(y * .5).astype(int)) % 4; c = T[i] * 1.35; ust = np.clip((Nn[:, 2] - .6) * 3, 0, 1)[:, None] * np.clip(gur(x * .3, y * .3, 3.) + .6, 0, 1)[:, None]
    return (c * (1 - ust) + np.array(YOSUN[:3]) * .8 * ust) * (.45 + .65 * G)[:, None]


def set_ekle(g, kati, r):   # uc kademeli yuvarlak tas set + guneyden cikan merdiven
    for k, (q, z) in enumerate(((KR + 1.1, KOT), (KR + 2.3, KOT * .66), (KR + 3.5, KOT * .33))):
        m = 34 + k * 6
        for i in range(m):
            t = math.tau * (i + .5) / m; w = math.tau * (q + .6) / m; g.kutu((( q + .1) * math.cos(t), KY + (q + .1) * math.sin(t), z / 2 - 1.2), (1.5, w * 1.1, z + 2.4 + (0 if kati else r.uniform(-.06, .06))), BETON, kat_renk(BAZALT[(i + k) % 4], 1.15 + .1 * k), None, Matrix.Rotation(t, 3, 'Z'))
    for i in range(10): z = KOT - .34 * i; y = KY - KR - 2.1 - i * .46; kati or g.kutu((0, y, z / 2 - 1.2), (3.2, .52, z + 2.4), BETON, kat_renk(BAZALT[i % 4], 1.5))
    if kati: [g.duz([(-1.6, KY - KR - q0, z0), (1.6, KY - KR - q0, z0), (1.6, KY - KR - q1, z1), (-1.6, KY - KR - q1, z1)], BETON, BAZALT[0], (0, -.3, .9)) for q0, z0, q1, z1 in ((1.2, KOT + .02, 2.36, KOT + .02), (2.36, KOT + .02, 7.4, -.33))]   # yuruyus rampasi


def masa(kati=False):   # dikis masasi: tas ayak, kalin ahsap tabla, deri kemerler, alet rafi, askili fener
    g = Ag(9, False, None, 1, 4, (0, 3), kati); g.kati = kati; [g.kutu((s * .72, 0, .38), (.34, .72, .78), BETON, kat_renk(BAZALT[1 + (s > 0)], 1.4)) for s in (-1, 1)]; [g.kutu((0, (i - 1.5) * .245, .83), (2.25, .235, .11), AHSAP, kat_renk(TAHTAK, 1.1 + .12 * (i % 2))) for i in range(4)]
    if kati: return bitir(g, 'masa_k')
    for x in (-.7, -.05, .6): g.kutu((x, 0, .893), (.11, 1.03, .022), BEZ, PAS); [g.kutu((x, q * .52, .8), (.11, .022, .2), BEZ, PAS) for q in (-1, 1)]; g.kutu((x, -.4, .912), (.075, .06, .02), METAL, BAKIR)
    for s in (-1, 1): g.boru([(1.32, s * .4, 0), (1.32, s * .4, 1.75)], .035, TAHTAK, 7, AHSAP)
    g.boru([(1.32, -.48, 1.72), (1.32, .48, 1.72)], .035, TAHTAK, 7, AHSAP); g.boru([(1.32, -.44, 1.3), (1.32, .44, 1.3)], .02, BAKIR, 6, METAL)
    for i in range(6): y = -.36 + i * .145; b = .2 + .07 * (i % 3); g.boru([(1.3, y, 1.3), (1.28, y, 1.3 - b)], .011, KEMIK if i % 2 else BAKIR, 5, METAL); g.boru([(1.28, y, 1.3 - b), (1.25, y + .03, 1.24 - b)], .008, BAKIR, 5, METAL)
    [g.boru([(-.98, -.3 + .2 * i, .885), (-.98, -.3 + .2 * i, .98)], .05, (IP, PAS, CINIK)[i], 10, BEZ, PARCA, .05, True) for i in range(3)]   # iplik makaralari
    return bitir(g, 'masa')


def kefen():   # duvara asili sarili beden: capraz bez seritler, bakir halka
    g = Ag(4); K = 16; pr = [(0, .05), (.1, .15), (.45, .17), (.85, .23), (1.25, .27), (1.45, .22), (1.55, .12), (1.72, .135), (1.85, .06)]
    for i in range(44):
        z0, z1 = 1.85 * i / 44, 1.85 * (i + 1) / 44; R0, R1 = (float(np.interp(z, *zip(*pr))) for z in (z0, z1)); e = .014 if i % 4 < 3 else -.004
        for k in range(K): f = lambda q, R, z: (1.18 * (R + e) * math.cos(math.tau * q / K), .8 * (R + e) * math.sin(math.tau * q / K), z + .16 + .035 * math.sin(math.tau * q / K)); g.duz([f(k, R0, z0), f(k + 1, R0, z0), f(k + 1, R1, z1), f(k, R1, z1)], BETON, kat_renk(KEMIK, .62 + .16 * ((i // 4 + k // 4) % 3)), (math.cos(math.tau * (k + .5) / K), math.sin(math.tau * (k + .5) / K), 0))
    [g.boru([(1.2 * q * math.cos(a), .82 * q * math.sin(a), z) for a in np.linspace(0, math.tau, 17)], .016, PAS, 5, BEZ) for z, q in ((.62, .205), (1.1, .27), (1.5, .245))]; g.boru([(0, 0, 1.95), (0, 0, 2.5)], .022, IP, 5, BEZ); g.boru([(.07 * math.cos(a), 0, 2.5 + .07 * math.sin(a)) for a in np.linspace(0, math.tau, 13)], .016, BAKIR, 6, METAL); return bitir(g, 'kefen')


def dis(kati=False):
    g = Ag(9, False, None, 9, 24, (0, 8), kati); g.kati = kati; r = np.random.RandomState(2); kaya_ekle(g, kaya_f, (-26, 2, -1.5), (26, 36, 15), 1. if kati else .5, kaya_renk)
    P = lambda t, q, z: (q * math.cos(t), KY + q * math.sin(t), z + KOT); n = 40; set_ekle(g, kati, r)
    for i in range(n):   # bilezik: egik tas halka + ic yuz; guneyde basamak araligi
        t = math.tau * (i + .5) / n; ac = abs((t - 1.5 * math.pi + math.pi) % math.tau - math.pi) < .34; b = math.tau * KR / n
        if not ac: g.kutu(P(t, KR + .55, .45), (1.1, b * 1.22, 1.1 + .12 * (i % 3)), BETON, kat_renk(BAZALT[i % 4], 1.35), None, Matrix.Rotation(t, 3, 'Z'))
        kati or g.kutu(P(t, KR + .34, -1.9), (.4, b * 1.25, 3.8), BETON, kat_renk(BAZALT[0], .7), None, Matrix.Rotation(t, 3, 'Z'))   # cininin arkasindaki tas govde
        for k in range(1 if kati else 5):
            if kati: g.kutu(P(t, KR + .2, -1.9), (.5, b * 1.15, 3.8), BETON, BAZALT[0], None, Matrix.Rotation(t, 3, 'Z')); continue
            if r.rand() < .07: continue
            c = kat_renk((CINI, CINIK, h('#83709c'))[(i + k * 2) % 3], r.uniform(.8, 1.05) * (1 - .1 * k)); tt = t + (k % 2) * math.pi / n; o = lambda u, v: P(tt + math.pi / n * u, KR - .06 - .05 * (1 - v), -.75 - k * .62 + v * .75); g.duz([o(-1, 1), o(-1, .3), o(-.55, .06), o(0, 0), o(.55, .06), o(1, .3), o(1, 1)], BETON, c, (-math.cos(tt), -math.sin(tt), 0))
        kati or g.boru([P(t - math.pi / n, KR + .02, 1.02), P(t + math.pi / n, KR + .02, 1.02)], .09, BAKIR, 6, METAL) if not ac else None
    kati or g.duz([P(math.tau * i / 30, KR + .3, -KOT + .85) for i in range(30)], BETON, h('#0b0e0e'), (0, 0, 1))
    for i in range(8):   # kuyunun icine donen basamaklar: gunden baslar
        t = 1.5 * math.pi + i * .36; g.kutu(P(t, KR - 1.05, -.18 - i * .42), (2., 1.42, .3), BETON, kat_renk(BAZALT[i % 4], 1.4), None, Matrix.Rotation(t, 3, 'Z'))
    U3 = [P(a, KR + 1.5, 0) for a in (.5, math.pi - .5, 1.5 * math.pi - .75)]   # cikrik: uc egik ayak, tepede cark, ipte asili bos deri
    for p in U3: g.boru([(p[0], p[1], KOT - .3), (p[0] * .12, KY + (p[1] - KY) * .12, KOT + 7.4)], .2, TAHTAK, 8, AHSAP)
    g.boru([(0, KY, KOT + 7.1), (0, KY, KOT + 7.7)], .5, BAKIR, 12, METAL, PARCA, .35, True)
    if not kati:
        g.boru([(.75 * math.cos(a), KY, KOT + 6.5 + .75 * math.sin(a)) for a in np.linspace(0, math.tau, 21)], .08, BAKIR, 7, METAL); [g.boru([(0, KY, KOT + 6.5), (.72 * math.cos(a), KY, KOT + 6.5 + .72 * math.sin(a))], .04, BAKIR, 5, METAL) for a in np.linspace(0, math.tau, 7)[:6]]; g.boru([(.75, KY, KOT + 6.5), (.75, KY, KOT + 3.6)], .035, IP, 5, BEZ); deri(g, .75, KY, KOT + 3.6, .3, 1.3, 4.6)
    for x, y, a, en in ((-10.8, 2.6, .35, 3.), (11.2, 3.2, -.4, 2.6), (-7.6, -4.5, .15, 2.4), (8.2, -5.5, -.2, 2.6)):   # kurutma direkleri
        c, s = math.cos(a) * en / 2, math.sin(a) * en / 2; [g.boru([(x + q * c * 1.2, y + q * s * 1.2, -.5), (x + q * c * 1.1, y + q * s * 1.1, 4.6)], .11, TAHTAK, 7, AHSAP) for q in (-1, 1)]; deri(g, x, y, 4.3, a, en * .85, 3.2)
    for i in range(25):   # meydana inen plaka yol
        y = -.6 - i * .62; x = 1.1 * math.sin(i * .3) + (-.75 if i % 2 else .75); kati or g.kutu((x, y, .03), (1.35, .95, .14), BETON, kat_renk(BAZALT[i % 4], r.uniform(1.3, 1.7)), None, Matrix.Rotation(r.uniform(-.25, .25), 3, 'Z'))
    [kup(g, x, y, k, c) for x, y, k, c in ((-5.2, 1.6, 1.5, CINIK), (-6.5, 2.2, 1.1, PAS), (5.4, 1.2, 1.3, PAS), (4., .4, 1., CINIK))]; [kazan(g, x, y, .9) for x, y in ((8.4, .2), (-8.4, -.6))]
    return bitir(g, 'dis')


if ARG == 'yaz':
    src = open('D:/Naruto 3D Game/plan/blender/yilan_ini/cikti.py', encoding='utf8').read(); src = src[:src.rindex('\nyaz(')].replace('bpy.ops.wm.read_factory_settings(use_empty=True)', ''); S.malzemeler(); exec(src); yaz('yi_dis', [(dis(), 'yakin'), (dis(True), 'kaba-colonly')]); yaz('yi_masa', [(masa(), 'yakin'), (masa(True), 'kaba-colonly')]); yaz('yi_kefen', [(kefen(), 'yakin')]); print('DIS_OK')
else:
    from mathutils import Vector as V
    sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; q = W.node_tree.nodes['Background'].inputs; q[0].default_value = (.55, .68, .8, 1); q[1].default_value = .7; l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.6; l.color = (1, .94, .84); o = bpy.data.objects.new('s', l); o.rotation_euler = (.85, .2, .6); sc.collection.objects.link(o)
    S.malzemeler(); o = dis(); sc.collection.objects.link(o); print('UCGEN', o['ucgen']); m_ = masa(); m_.location = (0, -70, 0); sc.collection.objects.link(m_); k_ = kefen(); k_.location = (1.1, -68.6, 0); sc.collection.objects.link(k_); g = Ag(1); g.duz([(a * math.cos(t), KY + a * math.sin(t), 0) for a, t in ((60, 0), (60, 1.57), (60, 3.14), (60, 4.71))], BETON, h('#6d7452'), (0, 0, 1)) if 0 else None
    for i in range(24):
        t, u = math.tau * i / 24, math.tau * (i + 1) / 24; g.duz([((KR + .9) * math.cos(t), KY + (KR + .9) * math.sin(t), 0), (70 * math.cos(t), KY + 70 * math.sin(t), 0), (70 * math.cos(u), KY + 70 * math.sin(u), 0), ((KR + .9) * math.cos(u), KY + (KR + .9) * math.sin(u), 0)], SIVA, h('#747b56'), (0, 0, 1))
    sc.collection.objects.link(bitir(g, 'zemin')); sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 12; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.resolution_x, sc.render.resolution_y = 1120, 630; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 24
    for ad, k, t in (('on', (-3, -17, 3.2), (0, 12, 4.2)), ('ic', (.8, 2.6, KOT + 4.2), (0, 13.5, 1.2)), ('yan', (-19, -4, 9), (0, 12, 2.)), ('lab', (-1.6, -72.6, 1.9), (.5, -70, .9))): c.location = k; c.rotation_euler = (V(t) - V(k)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '%s/dis_%s.jpg' % (ARG, ad); bpy.ops.render.render(write_still=True)
    print('SAHNE_OK')
