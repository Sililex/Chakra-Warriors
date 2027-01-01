"""Gizli tekniklerin küçük parçaları -> fx_bl/hiden/parca.glb. +Y uç / dışa. COLOR.r ton, COLOR.g ikinci işaret, COLOR.a 1 = kesik yüz.
blender -b --python plan/blender/hiden/parca.py"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../kukla/kukla.py'), encoding='utf8').read().split("temiz()\nb = nesne('bel'")[0])
CIK = KOK + '/godot/assets/fx_bl/hiden'; rnd = random.Random(9)


def igne():   # köşeli kesitli taş iğne: düz yüzler, kırık kenar, arkada kopuk uç
    p = P(); n = 5; A = [rnd.uniform(.75, 1.2) for _ in range(n)]; H = []
    for y, r, k in ((-.5, .030, 0), (-.40, .062, .1), (-.05, .070, .2), (.30, .046, .25), (.62, .004, .3)): H.append([np.array((math.cos(2 * math.pi * i / n + k) * r * A[i], y + (.03 * math.sin(i * 2.4) if -.45 < y < .5 else 0), math.sin(2 * math.pi * i / n + k) * r * A[(i + 2) % n])) for i in range(n)])
    for j in range(len(H) - 1):
        for i in range(n):
            k = (i + 1) % n; t = .15 + .7 * ((i * 2) % n) / n + rnd.uniform(-.06, .06); p.ek([H[j][i], H[j + 1][i], H[j + 1][k], H[j][k]], [(0, 1, 2, 3)], [(t, 0, 0, 1.), (t + .12, 0, 0, 1.), (t + .12, 0, 0, 1.), (t, 0, 0, 1.)])
    p.ek(H[0], [tuple(range(n))], [(.1, 0, 0, 1.)] * n); return p


def pul():   # yassı pul: köke doğru dar, uçta yuvarlak; ortası hafif kabarık, damarlı
    p = P(); n, m = 7, 8; V, C, F = [], [], []
    for kat in (1, -1):
        for j in range(n + 1):
            s = j / n; w = .34 * math.sin(math.pi * (.10 + .72 * s)) ** .8 * (1 if j < n else .35)
            for i in range(m + 1): u = i / m * 2 - 1; V.append((u * w, s - .5 + .05 * (1 - u * u) * s, kat * (.018 + .040 * (1 - u * u)) * (1 - .6 * s))); C.append((.30 + .35 * s + .16 * math.cos(u * 14) * s + (.2 if abs(u) > .95 else 0), 0, 0, 0.))
    W = m + 1; K = W * (n + 1)
    for kat in (0, 1):
        for j in range(n):
            for i in range(m): a = kat * K + j * W + i; f = (a, a + 1, a + W + 1, a + W); F.append(f if kat == 0 else f[::-1])
    p.ek(V, F, C); return p


def oz():   # tenketsu odağı: geniş düz yüzlü asimetrik kristal; ana eksen +Y, iki eğik yan düzlem
    p = P()
    for d, e, L, r, n in (((0, 1, 0), 0, 1.0, .17, 6), ((.62, .70, .15), 1, .62, .12, 5), ((-.55, .62, -.30), 2, .50, .11, 5), ((.10, .55, .72), 3, .44, .10, 4), ((-.25, .45, .62), 4, .34, .08, 4)):
        d = np.array(d, float); d /= np.linalg.norm(d); u = np.cross(d, (0.2, .1, 1)); u /= np.linalg.norm(u); w = np.cross(d, u); H = []
        for s, k in ((0, .75), (.55, 1.), (.72, .92)): H.append([d * L * s + (u * math.cos(2 * math.pi * i / n + e) + w * math.sin(2 * math.pi * i / n + e)) * r * k for i in range(n)])
        uc = d * L + u * r * .35
        for i in range(n):
            k = (i + 1) % n; t = .15 + .75 * ((i * 3 + e) % n) / n
            for j in range(2): p.ek([H[j][i], H[j + 1][i], H[j + 1][k], H[j][k]], [(0, 1, 2, 3)[::-1]], [(t, 0, 0, 1.)] * 4)
            p.ek([H[2][i], uc, H[2][k]], [(2, 1, 0)], [(min(1, t + .2), 0, 0, 1.)] * 3)
    return p


def yuz():   # omuz yüzeyinden kabaran yüz: yükseklik alanı (kapalı kapaklar, burun, aralık ağız). z dışa; COLOR.r gölge/ışık, COLOR.g ağız içi, COLOR.b kenara yakınlık
    p = P(); n = 64; V, C, F = [], [], []; g = lambda x, y, cx, cy, sx, sy: math.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
    def h(x, y):
        r2 = (x / .78) ** 2 + ((y + .02) / (1.0 if y > 0 else .98 - .10 * abs(y))) ** 2; b = .46 * max(0, 1 - r2) ** .55
        ax = abs(x)
        b += .10 * g(ax, y, .27, .30, .26, .09) - .13 * g(ax, y, .31, .13, .17, .10) + .085 * g(ax, y, .31, .10, .135, .072)          # kaş kemeri, göz çukuru, kapak
        b += .19 * g(x, y, 0, -.03, .075, .22) + .10 * g(x, y, 0, -.17, .115, .07) + .04 * g(ax, y, .10, -.19, .05, .045)             # burun
        b += .07 * g(ax, y, .47, -.12, .17, .16) - .05 * g(ax, y, .40, -.42, .14, .20)                                                 # elmacık, avurt
        b += .055 * g(x, y, 0, -.385, .20, .035) + .065 * g(x, y, 0, -.53, .17, .045) - .16 * g(x, y, 0, -.455, .21, .030) + .09 * g(x, y, 0, -.76, .20, .11)   # dudaklar, ağız, çene
        return b * min(1, max(0, 1 - r2) * 3.0)
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n * 2 - 1) * .86, (j / n * 2 - 1) * 1.04; z = h(x, y); r2 = (x / .78) ** 2 + (y / 1.0) ** 2
            e = .02; gx, gy = (h(x + e, y) - h(x - e, y)) / 2 / e, (h(x, y + e) - h(x, y - e)) / 2 / e
            kap = math.exp(-((y - .075 + .35 * (abs(x) - .31) ** 2) / .016) ** 2) * (1 if .15 < abs(x) < .47 else 0); ag = g(x, y, 0, -.455, .22, .026)
            t = .56 + .20 * gy * -1 + .14 * gx * .6 - .50 * kap - .20 * g(abs(x), y, .31, .17, .16, .06) - .45 * ag
            V.append((x, y, z)); C.append((min(1, max(0, t)), min(1, ag * 1.3), min(1, max(0, 1 - r2) * 2.2), 0.))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            if max(C[a][2], C[a + 1][2], C[a + n + 1][2], C[a + n + 2][2]) > 0: F.append((a, a + 1, a + n + 2, a + n + 1))
    p.ek(V, F, C); return p


temiz()
nesne('igne', igne(), aci=20); nesne('pul', pul(), aci=60); nesne('oz', oz(), aci=20); nesne('yuz', yuz(), aci=80); yaz('parca')
import bpy
from mathutils import Vector
s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'STUDIO'; s.display.shading.show_cavity = True
L = [o for o in bpy.data.objects if o.type == 'MESH']; xs = 0
for o in L: o.location.x = xs; xs += 1.9
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.type = 'ORTHO'; c.data.ortho_scale = xs + .4; s.collection.objects.link(c); c.location = (xs / 2 - .9, -8, 3); c.rotation_euler = (Vector((xs / 2 - .9, 0, 0)) - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
s.render.resolution_x = 1500; s.render.resolution_y = 480; s.render.filepath = KOK + '/_tmp/ornek5/b.png'; bpy.ops.render.render(write_still=True)
