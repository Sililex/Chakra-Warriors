"""Altın ağ parçaları -> fx_bl/kidomaru/ag.glb. +Y uç / yukarı. COLOR.r ton, COLOR.g sırt çizgisi (koşan parıltı), COLOR.a 1 = sert kesik yüz.
blender -b --python plan/blender/kidomaru/ag.py"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../kukla/kukla.py'), encoding='utf8').read().split("temiz()\nb = nesne('bel'")[0])
CIK = KOK + '/godot/assets/fx_bl/kidomaru'; rnd = random.Random(4)


def yuzlu(p, pr, n, don=0., renk=None, ezik=1.):
    """üçgen yüzlü (düz gölgeli) dönel gövde: ardışık halkalar yarım adım kayık -> üçgenler. pr [(y, r)]"""
    H = []
    for j, (y, r) in enumerate(pr): H.append([np.array((math.cos((i + .5 * (j % 2)) * 2 * math.pi / n + don * y) * r, y, math.sin((i + .5 * (j % 2)) * 2 * math.pi / n + don * y) * r * ezik)) for i in range(n)])
    for j in range(len(pr) - 1):
        a, b = H[j], H[j + 1]
        for i in range(n):
            k = (i + 1) % n
            for f in (((a[i], b[i], a[k]), (a[k], b[i], b[k])) if j % 2 == 0 else ((a[i], b[i], b[k]), (a[i], b[k], a[k]))):
                t = .22 + .62 * rnd.random(); p.ek(list(f), [(0, 1, 2)], [(t, 0, 0, 1.)] * 3)


def ok():   # hafif ok: ağ liflerinden büzülmüş gövde, ucu üçgen yüzlü
    p = P(); yuzlu(p, [(.62, .035), (.70, .095), (.80, .080), (1.0, .002)], 5, 0)
    for k in range(4):
        a0 = k * math.pi / 2; tup(p, [(math.cos(a0 + s * 7) * (.030 + .012 * math.sin(s * 9 + k)), -.55 + s * 1.22, math.sin(a0 + s * 7) * (.030 + .012 * math.sin(s * 9 + k))) for s in np.linspace(0, 1, 22)], [.017 + .006 * math.sin(i * 1.3 + k) for i in range(22)], (.35 + .12 * k, 0, 0), 0., 6, (.7, 0, 0))
    for k in range(3):   # arkada çözülmemiş lifler
        a = k * 2.1; tup(p, [(0, -.5, 0), (math.cos(a) * .06, -.66, math.sin(a) * .06), (math.cos(a) * .16, -.86, math.sin(a) * .13)], [.016, .012, .002], (.5, 0, 0), 0., 5, (.9, 0, 0))
    return p


def agirok():   # ağır delici ok: kalın burgulu gövde, üçgen yüzlü iki kademeli başlık, sırt boyunca tek yiv
    p = P(); yuzlu(p, [(.45, .07), (.56, .17), (.72, .135), (.80, .15), (1.02, .06), (1.18, .002)], 6, 1.2)
    n, m = 34, 12; V, C, F = [], [], []
    for j in range(n + 1):
        s = j / n; y = -.95 + s * 1.45; r = .070 + .030 * s + .022 * math.exp(-((s - .03) / .05) ** 2)
        for i in range(m):
            a = 2 * math.pi * i / m; q = r * (1 + .16 * math.cos(3 * (a + y * 5.0))); sirt = math.exp(-((math.atan2(math.sin(a - math.pi / 2), math.cos(a - math.pi / 2))) / .28) ** 2)
            V.append((math.cos(a) * q, y, math.sin(a) * q + .022 * sirt)); C.append((.30 + .38 * math.cos(3 * (a + y * 5.0)) * .5 + .2 * math.sin(a), sirt, 0, 0.))
    for j in range(n):
        for i in range(m): a, b = j * m + i, j * m + (i + 1) % m; F.append((a, a + m, b + m, b))
    p.ek(V, F, C)
    for k in range(3):   # kuyruk kanatları: kalın üçgen
        a = k * 2 * math.pi / 3 + .5; d = np.array((math.cos(a), 0, math.sin(a))); t = np.array((-math.sin(a), 0, math.cos(a))) * .014; A = [d * .06 + (0, -.52, 0), d * .06 + (0, -.96, 0), d * .24 + (0, -1.06, 0), d * .20 + (0, -.86, 0)]
        for s in (1, -1): p.ek([x + t * s for x in A], [(0, 1, 2, 3)[::s]], [(.45, 0, 0, 1.), (.3, 0, 0, 1.), (.95, 0, 0, 1.), (.85, 0, 0, 1.)])
        p.ek([A[0] + t, A[3] + t, A[2] + t, A[0] - t, A[3] - t, A[2] - t], [(0, 1, 4, 3), (1, 2, 5, 4)], [(1., 0, 0, 1.)] * 6)
    return p


def yumak():   # ip yumağı: ayrı ayrı görünen sarımlar
    p = P(); top(p, (0, 0, 0), .84, (.18, 0, 0), 0., 12)
    for k in range(9):
        e = np.array([rnd.uniform(-1, 1) for _ in range(3)]); e /= np.linalg.norm(e); u = np.cross(e, (0, 1, .3)); u /= np.linalg.norm(u); w = np.cross(e, u); h = rnd.uniform(-.35, .35); r = math.sqrt(1 - h * h) * .93
        tup(p, [e * h + (u * math.cos(a) + w * math.sin(a)) * r * (1 + .02 * math.sin(a * 3 + k)) for a in np.linspace(0, 2 * math.pi, 26)], [.075] * 26, (.35 + .06 * k, 0, 0), 0., 6)
    return p


def dilim():   # yavru kesesinin altıda biri: üstte asılı, altta yarık. köken üstte, -Y aşağı
    p = P(); n, m = 14, 6; V, C, F = [], [], []; Hf = math.pi / 6 * 1.06
    for kat in (0, 1):
        for j in range(n + 1):
            s = j / n; r = (.62 * math.sin(math.pi * min(1, s * .93 + .035)) ** .75) * (1. if kat == 0 else .92)
            for i in range(m + 1):
                a = (i / m * 2 - 1) * Hf * (1 - .15 * s ** 4); V.append((math.sin(a) * r, -1.5 * s, math.cos(a) * r)); C.append((.30 + .35 * abs(i / m * 2 - 1) ** 3 + .16 * math.sin(s * 23 + i * 1.4) + (.0 if kat == 0 else -.25), 0, 0, 0.))
    W = m + 1; K = W * (n + 1)
    for kat in (0, 1):
        for j in range(n):
            for i in range(m): a = kat * K + j * W + i; f = (a, a + W, a + W + 1, a + 1); F.append(f if kat == 0 else f[::-1])
    p.ek(V, F, C)
    for i in (0, m): tup(p, [V[j * W + i] for j in range(n + 1)], [.022] * (n + 1), (.8, 0, 0), 0., 5)
    return p


def tac():   # ağ taç yaprağı: köken dipte, +Y uca; kalın dış ip, orta damar, ince bağlar, uçta düğüm
    p = P(); w = lambda s: .46 * math.sin(math.pi * s ** .8) ** .85; z = lambda s, u: .20 * s * s + .10 * u * u
    K = lambda s, u: (u * w(s), s, z(s, u))
    for sg in (-1, 1): tup(p, [K(s, sg) for s in np.linspace(0, 1, 18)], [.0125] * 18, (.45, 0, 0), 0., 6, (.75, 0, 0))
    tup(p, [K(s, 0) for s in np.linspace(0, 1, 14)], [.012 - .005 * s for s in np.linspace(0, 1, 14)], (.45, 0, 0), 0., 6)
    for sg in (-1, 1): tup(p, [K(s, sg * .5) for s in np.linspace(.10, .92, 12)], [.0062] * 12, (.7, 0, 0), 0., 5)
    for j in range(8):
        s = .14 + j * .105; tup(p, [K(s - .045 * (1 - u * u) + .02 * math.sin(j * 2.3), u) for u in np.linspace(-1, 1, 11)], [.0050] * 11, (.85, 0, 0), 0., 5)
    for s, u in ((1, 0), (.72, 1), (.72, -1), (.40, 1), (.40, -1)): top(p, K(s, u), .026 if s == 1 else .018, (.95, 0, 0), 0., 8)
    return p


def yapisik():   # hedefe yapışan yassı uç: geniş ayak, dışa akan parmaklar; +Y dışa (ipin geldiği yön)
    p = P(); n, m = 9, 26; V, C, F = [], [], []; k = [rnd.uniform(.72, 1.) for _ in range(9)]
    for j in range(n + 1):
        s = j / n
        for i in range(m):
            a = 2 * math.pi * i / m; par = 1 + .42 * max(0, math.cos(a * 7 + .6)) ** 3 * s * k[int(a / 2 / math.pi * 9) % 9]
            r = (.055 + .42 * s ** 1.6) * par; V.append((math.cos(a) * r, .36 * (1 - s) ** 2.2 + .015 * (1 - s) - .16 * (r ** 2), math.sin(a) * r)); C.append((.30 + .45 * (1 - s) + .25 * max(0, math.cos(a * 7 + .6)) * s, 0, 0, 0.))
    for j in range(n):
        for i in range(m): a, b = j * m + i, j * m + (i + 1) % m; F.append((a, b, b + m, a + m))
    p.ek(V, F, C); return p


temiz()
nesne('ok', ok(), aci=25); nesne('agirok', agirok(), aci=28); nesne('yumak', yumak(), aci=60); nesne('dilim', dilim(), aci=60); nesne('tac', tac(), aci=70); nesne('yapisik', yapisik(), aci=70)
p = P(); tup(p, [(0, 0, 0), (0, .5, 0), (0, 1, 0)], [.5, .5, .5], (.7, 0, 0), 0., 6); nesne('tel', p, aci=80)
yaz('ag')
import bpy
from mathutils import Vector
s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'STUDIO'; s.display.shading.color_type = 'MATERIAL'; s.display.shading.show_cavity = True
L = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'tel']; xs = 0
for o in L: o.location.x = xs; xs += 1.5
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.type = 'ORTHO'; c.data.ortho_scale = xs + .4; s.collection.objects.link(c); c.location = (xs / 2 - .7, -8, 4); c.rotation_euler = (Vector((xs / 2 - .7, 0, 0)) - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
s.render.resolution_x = 1800; s.render.resolution_y = 480; s.render.filepath = KOK + '/_tmp/ornek5/b.png'; bpy.ops.render.render(write_still=True)
