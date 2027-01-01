"""Ornek mahalle: resimdeki kadrajdan saglam / yikik goruntu.  blender -b --python mahalle.py -- <cikti klasoru> <saglam|yikik> [genislik]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit
from binalar import *
A = sys.argv[sys.argv.index('--') + 1:]; O, HAL = A[0], A[1]; GEN = int(A[2]) if len(A) > 2 else 1707
YIK = HAL == 'yikik'; sc = bpy.context.scene; R = random.Random(5); RY = random.Random(8); WB = 'D:/Naruto 3D Game/godot/assets/world_bl/'
YM, YR = (4., 92.), 58.   # yikim merkezi / yaricapi
col = sc.collection


def koy(me, x, y, z=0, a=0, s=1):
    o = bpy.data.objects.new('i', me); col.objects.link(o); o.location = (x, y, z); o.rotation_euler[2] = a; o.scale = (s,) * 3 if not isinstance(s, tuple) else s; return o


def yukle(yol):   # glb -> tek ag
    once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=WB + yol + '.glb'); N = [o for o in bpy.data.objects if o not in once]
    bpy.context.view_layer.update(); M = [o for o in N if o.type == 'MESH' and 'colonly' not in o.name]
    for o in M:
        w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.data = o.data.copy()
        o.data.transform(w); o.matrix_world.identity()
        for md in list(o.modifiers):
            o.modifiers.remove(md)
    bpy.ops.object.select_all(action='DESELECT')
    for o in M:
        o.select_set(True)
    bpy.context.view_layer.objects.active = M[0]
    if len(M) > 1:
        bpy.ops.object.join()
    me = bpy.context.view_layer.objects.active.data; me.use_fake_user = True
    for o in [o for o in bpy.data.objects if o not in once]:
        bpy.data.objects.remove(o)
    return me


# ---------------------------------------------------------------- yol / nehir / zemin haritasi
ana = lambda y: 5.5 + 3.0 * math.tanh((y - 60) / 25) - .012 * max(0, y - 120)
nehir = lambda y: -60 - .2 * y if y < 150 else -90 - .12 * (y - 150)
ARA, NW = 41., 12.
capraz = [70 + i * 62 for i in range(9)]
X0, X1, Y0, Y1 = -620, 620, -20, 900; W_, H_ = 2480, 1840


def gur(n, s, okt=4):
    r = np.random.default_rng(s); a = np.zeros((H_, W_), np.float32); w = 1; t = 0; from_ = np.interp
    for k in range(okt):
        m = n * 2 ** k; g = r.random((m + 1, m + 1)).astype(np.float32); yy = np.linspace(0, m - 1e-3, H_); xx = np.linspace(0, m - 1e-3, W_); i, j = yy.astype(int), xx.astype(int); f = (yy - i)[:, None]; u = (xx - j)[None]
        f = f * f * (3 - 2 * f); u = u * u * (3 - 2 * u); a += w * ((g[i][:, j] * (1 - u) + g[i][:, j + 1] * u) * (1 - f) + (g[i + 1][:, j] * (1 - u) + g[i + 1][:, j + 1] * u) * f); t += w; w *= .5
    return a / t


yy = Y0 + (np.arange(H_) + .5) * (Y1 - Y0) / H_; xx = X0 + (np.arange(W_) + .5) * (X1 - X0) / W_
an = np.array([ana(y) for y in yy])[:, None]; dx = np.abs((xx[None] - an + ARA / 2) % ARA - ARA / 2); rv = np.array([nehir(y) for y in yy])[:, None]
yol = 4.2 - dx
for c in capraz:
    yol = np.maximum(yol, 4.0 - np.abs(yy[:, None] - c - 6 * np.sin(xx[None] * .012)))
g1, g2, g3 = gur(60, 1), gur(22, 2), gur(160, 3, 3); kenar = yol + 5.5 + (g1 - .5) * 9
t = np.clip(kenar / 1.2 + .5, 0, 1)[..., None]; H3 = lambda q: np.array(h(q), np.float32)
cim = np.where((g1 > .5)[..., None], H3('#7fa24a'), H3('#64893f')); cim = np.where((g3 > .62)[..., None], H3('#93b257'), cim)
top = np.where((g2 > .52)[..., None], H3('#d9c19a'), H3('#cdb28a')); top = np.where((g3 > .64)[..., None], H3('#bfa27b'), top)
m = cim * (1 - t) + top * t; nh = (np.abs(xx[None] - rv) < NW + 13)[..., None] & ~(yol > 0)[..., None]; m = np.where(nh, cim, m); m = np.where((yy > 560)[:, None, None], cim * .85, m)
if YIK:
    d = np.hypot(xx[None] - YM[0], yy[:, None] - YM[1]) / YR + (g1 - .5) * .7; k = np.clip((1.05 - d) / .35, 0, 1)[..., None] * .62; m = m * (1 - k) + H3('#6b5a48') * (.75 + .5 * g3[..., None]) * k
im = bpy.data.images.new('harita', W_, H_, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([m, np.ones((H_, W_))]).astype(np.float32).ravel()); im.update()
D = 1024; q = np.random.default_rng(9).random((128, 128)).astype(np.float32)   # yakin zemin ayrintisi (dosenir)


def duzgun(q):
    n = q.shape[0]; i = np.arange(D) * n / D; a = i.astype(int); f = i - a; f = f * f * (3 - 2 * f); b = (a + 1) % n
    return (q[a][:, a] * (1 - f) + q[a][:, b] * f) * (1 - f[:, None]) + (q[b][:, a] * (1 - f) + q[b][:, b] * f) * f[:, None]


q2 = duzgun(q[:24, :24]) * .6 + duzgun(q[:64, :64]) * .4; dt = 1 - .10 * (q2 > .55) - .10 * (q2 > .66) + .08 * (q2 < .36) - .16 * (duzgun(q) > .86)
im2 = bpy.data.images.new('ayrinti', D, D, float_buffer=True); im2.colorspace_settings.name = 'Non-Color'; im2.pixels.foreach_set(np.dstack([dt] * 3 + [np.ones((D, D))]).astype(np.float32).ravel()); im2.update()


def zemin_mat():
    m = bpy.data.materials.new('zemin'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    a = nt.nodes.new('ShaderNodeTexImage'); a.image = im; a.extension = 'EXTEND'; d = nt.nodes.new('ShaderNodeTexImage'); d.image = im2; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.11,) * 3
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
    nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], d.inputs[0]); nt.links.new(a.outputs[0], x.inputs[6]); nt.links.new(d.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color']); return m


def duz_mat(ad, c, puruz=1.):
    m = bpy.data.materials.new(ad); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = puruz; b.inputs['Specular IOR Level'].default_value = .2; return m


ys = [Y0 + 10 * i for i in range(93)]; v = []; f = []; uv = []
for yan in (0, 1):
    for y in ys:
        e = nehir(y) + (-NW if yan == 0 else NW); v += [(X0 - 900, y, 0), (e, y, 0)] if yan == 0 else [(e, y, 0), (X1 + 900, y, 0)]
    b = len(v) - 2 * len(ys); f += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(len(ys) - 1)]
me = bpy.data.meshes.new('z'); me.from_pydata(v, [], f); u = me.uv_layers.new(name='UVMap')
for l in me.loops:
    p = me.vertices[l.vertex_index].co; u.data[l.index].uv = ((p.x - X0) / (X1 - X0), (p.y - Y0) / (Y1 - Y0))
me.materials.append(zemin_mat()); koy(me, 0, 0)
g = Ag(2)   # tas rihtim
for s in (-1, 1):
    for a, b in zip(ys, ys[1:]):
        for dz, ic in ((0, 0), (-1.2, .5)):
            P = [(nehir(a) + s * (NW - ic), a, dz - 1.9), (nehir(b) + s * (NW - ic), b, dz - 1.9), (nehir(b) + s * (NW + .0 - ic * .2), b, dz + (.35 if not ic else 0)), (nehir(a) + s * (NW - ic * .2), a, dz + (.35 if not ic else 0))]
            g.yuz(P, BETON, [(p[1] / 6, p[2] / 6) for p in P], h('#cdbb9c'), (-s, 0, 0))
        P = [(nehir(a) + s * NW, a, .35), (nehir(b) + s * NW, b, .35), (nehir(b) + s * (NW + .9), b, .35), (nehir(a) + s * (NW + .9), a, .35)]; g.yuz(P, BETON, [(p[1] / 6, p[0] / 6) for p in P], h('#e0d0b0'), (0, 0, 1))
col.objects.link(bitir(g, 'rihtim'))
sm = bpy.data.materials.new('su'); sm.use_nodes = True; nt = sm.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .25; b.inputs['Specular IOR Level'].default_value = .4
n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .35; n.inputs['Detail'].default_value = 3; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, .35, 1); cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
cr.color_ramp.elements[0].color = (*h('#3f7d92'), 1); cr.color_ramp.elements[1].position = .5; cr.color_ramp.elements[1].color = (*h('#4f90a3'), 1); e = cr.color_ramp.elements.new(.63); e.color = (*h('#8fc0c8'), 1)
nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs[0]); nt.links.new(n.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs['Base Color'])
me = bpy.data.meshes.new('su'); me.from_pydata([(-400, Y0, -2), (0, Y0, -2), (0, Y1, -2), (-400, Y1, -2)], [], [(0, 1, 2, 3)]); me.materials.append(sm); koy(me, 0, 0)

# ---------------------------------------------------------------- binalar
SAG = {ad: f_(False).data for ad, f_ in B.items()}; HARAP = {ad: [f_(True, t_).data for t_ in (0, 1)] for ad, f_ in B.items()} if YIK else {}
DOLU = []


def yikikmi(x, y):
    return YIK and math.hypot(x - YM[0], y - YM[1]) < YR * RY.uniform(.82, 1.08)


def yap(ad, x, y, a=0., s=1., merkez=None):
    cx, cy = merkez or (x, y); me = SAG[ad]
    if yikikmi(cx, cy):
        me = RY.choice(HARAP[ad])
    koy(me, x, y, 0, a, s); DOLU.append((cx, cy, 7.5))


yap('kure_depo', -20.5, 43.5, -.06, merkez=(-20, 49)); yap('sutunlu', -8.0, 45, .12, merkez=(-8, 51)); yap('kule_kahve', 13.4, 41, .25, merkez=(13, 45)); yap('blok_c', -22, 26, .0, merkez=(-22, 30)); yap('blok_d', 25.5, 27, -.2, merkez=(26, 31))
AGR = [('blok_a', 13), ('blok_b', 9), ('blok_c', 12), ('blok_d', 13), ('blok_e', 8), ('ev_a', 11), ('ev_b', 12), ('ev_c', 5), ('kule_gri', 8), ('kule_kahve', 3), ('yuvarlak_kat', 11), ('sutunlu', 4), ('kure_depo', 1)]
GENIS = dict(blok_a=9, blok_b=11, blok_c=8, blok_d=10, blok_e=7, ev_a=8.5, ev_b=7, ev_c=9.5, kule_gri=9.4, kule_kahve=8.6, yuvarlak_kat=11.4, sutunlu=12, kure_depo=10.5)
say = 0
for k in range(-13, 14):
    for yan in (-1, 1):
        y = 54 + R.uniform(0, 6)
        while y < 560:
            ad = R.choices([a for a, _ in AGR], [w for _, w in AGR])[0]; w = GENIS[ad]; yc = y + w / 2; x = ana(yc) + k * ARA + yan * (5.0 + R.uniform(0, 1.3)); cx = x + yan * 4.6; y += w + R.uniform(1.6, 4.2)
            if R.random() < .13:
                y += 6; continue
            if abs(cx) > .80 * yc + 25 or abs(cx - nehir(yc)) < NW + 15 or any(abs(yc - c - 6 * math.sin(cx * .012)) < 4.8 + w / 2 for c in capraz) or any(math.hypot(cx - a, yc - b) < r + 6 for a, b, r in DOLU[:5]):
                continue
            yap(ad, x, yc, math.pi / 2 * (1 if yan < 0 else -1) + R.uniform(-.05, .05), R.uniform(.94, 1.1), (cx, yc)); say += 1
print('BINA SAYISI', say)
# ---------------------------------------------------------------- agaclar
AG = [yukle('nature/flora_broadleaf_' + c) for c in 'abc']; na = 0


def agac(x, y, s, z=0):
    global na
    me, a = R.choice(AG), R.uniform(0, 6.28)
    if yikikmi(x, y) and RY.random() < .75:
        return
    koy(me, x, y, z, a, s); na += 1


for x, y, s in ((-14, 70, .8), (-1.5, 71, .7), (26.5, 62, 1.15), (33, 57, 1.0), (-31, 58, .9), (-34, 44, .85), (21, 52, .7), (38, 44, .9), (-2.5, 88, 1.0), (14.5, 72, .8)):
    agac(x, y, s)
for k in range(-13, 14):   # avlu ici + yol kenari
    y = 70
    while y < 560:
        x = ana(y) + (k + .5) * ARA + R.uniform(-3, 3); y += R.uniform(16, 46)
        if abs(x) < .8 * y + 20 and abs(x - nehir(y)) > NW + 4:
            agac(x, y, R.uniform(.6, 1.05))
for i in range(46):
    y = R.uniform(70, 540); s = R.choice((-1, 1)); agac(nehir(y) + s * (NW + R.uniform(7, 14)), y, R.uniform(.45, .9))
for i in range(330):
    agac(R.uniform(-560, 560), R.uniform(556, 600), R.uniform(.9, 1.7))
# ---------------------------------------------------------------- ucurum + yuzler + kage binasi
YZ = yukle('konoha/konoha_hokage_faces'); MOD = [yukle('konoha/konoha_cliff_module_' + c) for c in 'abc']; CX = -128.
koy(YZ, CX, 618)


def ucur(x, y, me, k):   # kirik siluet: her parca ayri boy / egim, ustunde agac
    s = R.uniform(*k); koy(me, x, y, 0, R.uniform(-.16, .16), (1.06, 1.1, s))
    for _ in range(R.choice((2, 5, 8))):
        agac(x + R.uniform(-17, 17), y + R.uniform(6, 20), R.uniform(.5, 1.0), 68.5 * s)


for i in range(9):
    ucur(CX - 83 - 36 * i, 622 + R.uniform(-7, 9), MOD[i % 3], (.80, 1.04))
for i in range(3):
    ucur(CX + 83 + 35 * i, 622 + 8 * i, MOD[(i + 1) % 3], (1.0 - .14 * i, 1.02 - .14 * i))
for i in range(9):
    koy(MOD[i % 3], 90 + 40 * i, 1080 + 4 * i, 0, 0, (1, 1, .95))
for i in range(22):
    agac(CX + R.uniform(-60, 60), R.uniform(632, 648), R.uniform(.5, 1.0), 76)
for i in range(260):
    agac(R.uniform(20, 700), R.uniform(640, 1060), R.uniform(1.2, 2.2))
koy(SAG['kule_gri'], CX - 92, 606, 14, 0, 2.1); koy(SAG['kule_gri'], CX + 92, 640, 62, 0, 1.6)
koy(yukle('konoha/konoha_hokage_tower'), -104, 512, 0, 0, 1.0)
print('AGAC', na)
# ---------------------------------------------------------------- direk, kablo, fener dizisi, kucuk tank
DIR = yukle('konoha/konoha_utility_pole'); g = Ag(21); P = []
for i in range(14):
    y = 47 + i * 22.; x = ana(y) + (-4.4 if i % 2 else 4.4) * (1 if i else -.2); P.append((x, y))
P = [(-27.5, 36), (-30, 20)] + P + [(21, 58), (44, 70)]
for x, y in P:
    if not yikikmi(x, y):
        koy(DIR, x, y, 0, RY.uniform(-.3, .3), 1.25)
    else:
        o = koy(DIR, x, y, .4, RY.uniform(0, 6), 1.25); o.rotation_euler[0] = RY.uniform(1.1, 1.5)


def kablo(a, b, sark, r=.035, c=h('#2a2a30'), n=12):
    a, b = V(a), V(b); L = [a.lerp(b, i / n) - V((0, 0, sark * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]; g.boru(L, r, c, 5); return L


for i in range(2, 15):
    (a, b), (c, d) = P[i], P[i + 1]
    if not YIK or math.hypot(a - YM[0], b - YM[1]) > YR:
        for q_ in (-.6, 0, .6):
            kablo((a + q_, b, 9.6), (c + q_, d, 9.6), 1.1)
for a, b in (((-30, 20, 9.4), (-27.5, 36, 9.6)), ((-27.5, 36, 9.6), (4.6, 47, 9.8)), ((-27.5, 36, 9.2), (21, 58, 9.6)), ((4.6, 47, 9.8), (44, 30, 9.6))):
    if not YIK:
        kablo(a, b, 1.2); kablo(V(a) - V((0, 0, .5)), V(b) - V((0, 0, .5)), 1.4)
for i, y in enumerate((58, 66, 80, 88, 101, 115, 150, 168, 190)):
    if YIK and y < 150:
        continue
    L = kablo((ana(y) - 5.2, y, 5.6), (ana(y) + 5.2, y + 2, 5.4), 1.0, .03)
    for p in L[1:-1]:
        fener(g, p.x, p.y, p.z - .42, .24)
for i in range(60):
    y = R.uniform(50, 260); k = R.randrange(-4, 5); x = ana(y) + (k + .5) * ARA + R.uniform(-6, 6)
    if abs(x - nehir(y)) > 20 and not (YIK and math.hypot(x - YM[0], y - YM[1]) < YR):
        tank(g, x, y, 0, 1.0, 2.2, h('#d6d8d2'), 14, .3)
col.objects.link(bitir(g, 'sokak'))
# ---------------------------------------------------------------- ucan yaprak
lm = duz_mat('yaprak', h('#6f9c35')); me = bpy.data.meshes.new('yp'); me.from_pydata([(0, -.5, 0), (.22, -.12, .06), (.16, .25, .05), (0, .55, 0), (-.16, .25, .05), (-.22, -.12, .06), (0, 0, -.02)], [], [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)]); me.materials.append(lm)
for i in range(46):
    d_ = R.uniform(10, 45); o = koy(me, d_ * R.uniform(-.62, .62), d_, 23 + d_ * R.uniform(-.02, .24), 0, R.uniform(.2, .42)); o.rotation_euler = [R.uniform(0, 6.28) for _ in range(3)]
# ---------------------------------------------------------------- gokyuzu (boyali tel bulut)
SW, SH = 4096, 2048


def bul(nx, ny, s, kay=None):
    r = np.random.default_rng(s); q = r.random((ny + 1, nx)).astype(np.float32); X, Y = np.meshgrid(np.arange(SW) / SW * nx, np.arange(SH) / SH * ny)
    if kay is not None:
        X = X + kay[0] * nx; Y = Y + kay[1] * ny
    X %= nx; Y = np.clip(Y, 0, ny - 1e-3); i, j = Y.astype(int), X.astype(int) % nx; f, u = Y - i, X - X.astype(int); f = f * f * (3 - 2 * f); u = u * u * (3 - 2 * u); j2 = (j + 1) % nx
    return (q[i, j] * (1 - u) + q[i, j2] * u) * (1 - f) + (q[i + 1, j] * (1 - u) + q[i + 1, j2] * u) * f


el = (np.arange(SH) / SH - .5)[:, None] * 180; yt = np.clip(el / 50, 0, 1)
b1 = (bul(14, 22, 1) - .5) * .05; b2 = (bul(16, 24, 2) - .5) * .05; egim = np.sin(np.arange(SW) / SW * 2 * np.pi * 3)[None] * .012; kay = (b1 + b2 * .5, b2 + egim)
n = bul(26, 70, 3, kay) * .34 + bul(48, 170, 4, kay) * .34 + bul(110, 400, 5, kay) * .22 + bul(220, 640, 6, kay) * .08
gk = H3('#8fc4ee') * (1 - yt[..., None]) + H3('#2f78d0') * yt[..., None]; gk = gk + (H3('#c4dff2') - gk) * np.clip(1 - el / 9, 0, 1)[..., None] * .8; gk = np.broadcast_to(gk, (SH, SW, 3)).copy()
for e_, c_, o_ in ((.50, '#86b3e2', .7), (.55, '#b9d2ec', .85), (.60, '#eeece4', 1.)):
    t = np.clip((n - e_) / .014, 0, 1)[..., None] * o_; gk = gk * (1 - t) + H3(c_) * t
si = bpy.data.images.new('gok', SW, SH, float_buffer=True); si.colorspace_settings.name = 'Non-Color'; si.pixels.foreach_set(np.dstack([gk, np.ones((SH, SW))]).astype(np.float32).ravel()); si.update()
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; nt = W.node_tree; bg = nt.nodes['Background']; ev_ = nt.nodes.new('ShaderNodeTexEnvironment'); ev_.image = si; nt.links.new(ev_.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.7; s.color = (1, .93, .80); s.angle = .008; o = bpy.data.objects.new('s', s); o.rotation_euler = (math.radians(46), 0, math.radians(48)); col.objects.link(o)
# ---------------------------------------------------------------- uzaklik pusu: malzeme icinde
for m in bpy.data.materials:
    if not m.use_nodes or not m.users:
        continue
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        continue
    cd = nt.nodes.new('ShaderNodeCameraData'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 60; mr.inputs[2].default_value = 1300; mr.inputs[4].default_value = .62; nt.links.new(cd.outputs['View Distance'], mr.inputs[0])
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; nt.links.new(mr.outputs[0], x.inputs[0]); i = b.inputs['Base Color']
    if i.links:
        nt.links.new(i.links[0].from_socket, x.inputs[6])
    else:
        x.inputs[6].default_value = i.default_value
    x.inputs[7].default_value = (0, 0, 0, 1); nt.links.new(x.outputs[2], i); b.inputs['Emission Color'].default_value = (*h('#9fc3e4'), 1)
    for l in list(b.inputs['Emission Strength'].links):
        nt.links.remove(l)
    nt.links.new(mr.outputs[0], b.inputs['Emission Strength'])
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); col.objects.link(c); sc.camera = c; c.data.sensor_width = 36; c.data.lens = 28; c.data.clip_end = 4000; c.location = (0, 0, 23); c.rotation_euler = (math.radians(90 - 2.6), 0, 0)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 32; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = GEN; sc.render.resolution_y = int(GEN * 921 / 1707); sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = O + '/mahalle_' + HAL + '.png'; bpy.ops.render.render(write_still=True)
if len(A) > 3:   # sokak seviyesi
    for i, (p, t) in enumerate((((6.5, 52, 2.2), (8, 100, 5)), ((-2, 60, 15), (8, 95, 3)))):
        c.location = p; c.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 24; sc.render.filepath = O + '/sokak_%s_%d.png' % (HAL, i); bpy.ops.render.render(write_still=True)
print('MAHALLE_OK', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'))
