"""Katon: Akanebi - ozgun atesh topu. Birim = topun yaricapi, ileri = +Y (oyunda -Z).
Parcalar: oz (one egik damla), kurdele_0..2 (farkli kalinlikta donen alev kurdeleleri, tek kuyrukta birlesir),
yaprak (carpmada acilan 11 esitsiz alev dili), dalga (yere yayilan tirtikli halka), kor (kivrik pul).
UV: u = boyunca (0 bas .. 1 uc), v = enine."""
import bpy, math, os, random
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../godot/assets/fx_bl/akanebi/akanebi.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(41)


def izgara(ad, n, m, f, kapali=False):
    """n x m izgara: f(u, v) -> (x, y, z)"""
    n, m = n * 3, m * 3          # yakinda koseli durmasin; sekil ayni
    vs, uv, fs = [], [], []
    for i in range(n + 1):
        for j in range(m + 1):
            u, v = i / n, j / m
            vs.append(f(u, v)); uv.append((u, v))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            fs.append((a, a + 1, a + m + 2, a + m + 1))
    return ad, vs, uv, fs


def nesne(ad, parcalar):
    V, U, F = [], [], []
    for _, vs, uv, fs in parcalar:
        k = len(V); V += vs; U += uv; F += [tuple(q + k for q in f) for f in fs]
    me = bpy.data.meshes.new(ad); me.from_pydata(V, [], F)
    l = me.uv_layers.new(name='UVMap')
    for lp in me.loops:
        # glTF v eksenini cevirir: oyunda v = 0..1 ayni yone gelsin
        l.data[lp.index].uv = (U[lp.vertex_index][0], 1 - U[lp.vertex_index][1])
    for p in me.polygons: p.use_smooth = True
    me.update()
    o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o)


def damla(u, v):
    """on yari tam kure, arka yari kisa damla"""
    a = v * math.tau
    if u < .5:
        th = u * math.pi
        y, r = math.cos(th), math.sin(th)
    else:
        k = (u - .5) * 2
        y, r = -1.7 * k, (1 - k ** 2) ** .8
    return (math.cos(a) * r, y, math.sin(a) * r + .30 * max(0, u - .5) ** 2 * 4)


nesne('oz', [izgara('', 28, 32, damla)])
for i, (faz, en, tur, boy, rr) in enumerate(((0.2, 1.75, .42, 4.4, 1.02), (2.5, 1.25, .55, 5.2, 1.08), (4.3, .80, .70, 6.0, 1.14))):
    def kurdele(u, v, faz=faz, en=en, tur=tur, boy=boy, rr=rr):
        a = faz + tur * math.tau * u
        y = .30 - (boy - .65) * u ** 1.15
        r = rr * math.sin(math.pi * (.10 + .90 * u) ** .55) * (1 - .3 * u) + .05
        w = en * math.sin(math.pi * min(1, u * .96 + .04) ** .6) * (1 - .35 * u)
        s = (v - .5) * w
        a2 = a + s / max(r, .35)
        r2 = r + .22 * w * (2 * v - 1) ** 2               # kenarlari disa kalkik
        return (math.cos(a2) * r2, y + s * .55, math.sin(a2) * r2 + .45 * u ** 2)
    nesne('kurdele_%d' % i, [izgara('', 54, 6, kurdele)])

# yele: govdeden arkaya yatan 13 esitsiz genis alev dili (silueti kirar)
yl = []
for i in range(13):
    a0 = i / 13 * math.tau + random.uniform(-.2, .2); y0 = random.uniform(-.5, .75) * .7 - .1; L = random.uniform(1.5, 3.3); W = random.uniform(.8, 1.4); K = random.uniform(-.5, .5); Y = random.uniform(.10, .42)
    def yele(u, v, a0=a0, y0=y0, L=L, W=W, K=K, Y=Y):
        a = a0 + K * u; r = .98 * math.sqrt(max(.1, 1 - (y0 * .8) ** 2)) * (1 - .62 * u ** 1.3) + Y * math.sin(math.pi * u ** .8)
        s = (v - .5) * W * math.sin(math.pi * (.16 + .84 * u) ** .75)
        a += s / max(r, .45)
        return (math.cos(a) * r, y0 - L * u, math.sin(a) * r + .35 * u ** 2)
    yl.append(izgara('', 16, 6, yele))
nesne('yele', yl)
pl = []
for i in range(11):
    a0 = i / 11 * math.tau + random.uniform(-.2, .2)
    H = random.uniform(1.2, 2.9); W = random.uniform(1.5, 2.7); D = random.uniform(.9, 1.9); K = random.uniform(-1.1, 1.1)
    def dil(u, v, a0=a0, H=H, W=W, D=D, K=K):
        a = a0 + K * u ** 1.6
        r = .30 + D * math.sin(u * 2.5)                   # disa acilir, ucu ice kivrilir
        w = W * math.sin(math.pi * (.10 + .90 * u) ** .7)
        s = (v - .5) * w
        z = H * u ** 1.25 + .16 * w * math.cos((v - .5) * math.pi)
        return (math.cos(a) * r - math.sin(a) * s, math.sin(a) * r + math.cos(a) * s, z)
    pl.append(izgara('', 18, 6, dil))
nesne('yaprak', pl)


def dalga(u, v):
    a = v * math.tau
    r = .35 + u * (1 + .10 * math.sin(5 * a) + .06 * math.sin(13 * a + 1))
    return (math.cos(a) * r, math.sin(a) * r, .20 * math.sin(math.pi * u) ** 2)


nesne('dalga', [izgara('', 10, 72, dalga)])
nesne('kor', [izgara('', 5, 2, lambda u, v: ((v - .5) * .34 * math.sin(math.pi * u), .10 * math.sin(math.pi * u), u - .5))])
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_materials='NONE', export_yup=True)
print('CIKTI', OUT, {o.name: len(o.data.vertices) for o in bpy.data.objects})
