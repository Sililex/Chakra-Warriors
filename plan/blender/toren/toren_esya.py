"""Tören eşyaları (2026-12-23): elde uzatılan alın bandı (ortada levha, uçları yerçekimiyle sarkan kumaş) ve katlanmış yelek.
blender -b --python toren_esya.py -- <çıkış klasörü> [resim]. Renk oyunda verilir: köşe rengi yalnız gölge / kat koyuluğu (beyaz = tam renk).
Nesneler: hitai_kumas, hitai_levha / yelek_kumas, yelek_koyu. Eksen: x sağ, y öne, z yukarı; elin arası sıfır noktası."""
import bpy, sys, math, random
from mathutils import Vector, noise
a = sys.argv[sys.argv.index('--') + 1:]; CIK = a[0]; RESIM = len(a) > 1
bpy.ops.wm.read_factory_settings(use_empty=True); R = random.Random(7)


def nesne(ad, V, F, renk, duz=False):
    m = bpy.data.meshes.new(ad); m.from_pydata(V, [], F); m.update(); c = m.color_attributes.new('Col', 'BYTE_COLOR', 'POINT')
    for i, q in enumerate(renk): c.data[i].color = (q, q, q, 1)
    for p in m.polygons: p.use_smooth = not duz
    o = bpy.data.objects.new(ad, m); bpy.context.scene.collection.objects.link(o); mt = bpy.data.materials.new(ad); mt.use_nodes = True; m.materials.append(mt)
    n = mt.node_tree; v = n.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; n.links.new(v.outputs[0], n.nodes['Principled BSDF'].inputs[0]); return o


def serit(P, W, dik, kal=.0035, en=7, renk=lambda u, v: 1.):      # P: orta çizgi, W: yarı en, dik: yüzey dikmesi; iki yüzlü, kenarı kapalı kumaş
    V, F, C = [], [], []; n = len(P)
    for yuz in (1, -1):
        for i, (p, w, d) in enumerate(zip(P, W, dik)):
            for j in range(en): v = j / (en - 1) * 2 - 1; V.append(p + Vector((0, 1, 0)) * w * v + d * kal * yuz * (1 - .5 * v ** 4)); C.append(renk(i / (n - 1), v) * (1 if yuz > 0 else .72))
        o = 0 if yuz > 0 else n * en
        for i in range(n - 1):
            for j in range(en - 1): q = [o + i * en + j, o + (i + 1) * en + j, o + (i + 1) * en + j + 1, o + i * en + j + 1]; F.append(q if yuz > 0 else q[::-1])
    N = n * en
    for i in range(n - 1): F += [[i * en, N + i * en, N + (i + 1) * en, (i + 1) * en], [i * en + en - 1, (i + 1) * en + en - 1, N + (i + 1) * en + en - 1, N + i * en + en - 1]]
    for j in range(en - 1): k = (n - 1) * en; F += [[j, j + 1, N + j + 1, N + j], [k + j, N + k + j, N + k + j + 1, k + j + 1]]
    return V, F, C


# --- alın bandı: ortası iki avuçta düz, avuç dışında bükülüp sarkar
def bant():
    n = 91; P, D, W = [], [], []; ac = lambda s: 0. if abs(s) < .115 else min(1.46, (abs(s) - .115) / .055 * 1.46)      # eğim (radyan)
    L = .37; ds = 2 * L / (n - 1); sag = {}
    for yon in (1, -1):
        p = Vector((0, 0, 0)); s = 0.
        for i in range((n - 1) // 2 + 1):
            t = ac(s) + (.16 * math.sin((s - .17) * 26 + (0 if yon > 0 else 1.3)) if s > .17 else 0); sag[yon * i] = (p.copy(), Vector((yon * math.sin(t), 0, math.cos(t))), s); p = p + Vector((yon * math.cos(t), .10 * max(0, s - .15) * (1 if yon > 0 else -.6), -math.sin(t))) * ds; s += ds
    for i in range(-(n - 1) // 2, (n - 1) // 2 + 1): p, d, s = sag[i]; P.append(p); D.append(d); W.append(.034 * (1 - .22 * max(0, (s - .1) / .27)))
    kat = lambda u, v: 1 - .20 * max(0, math.sin((u - .5) * 34 + v * 2.2)) * min(1, abs(u - .5) * 5) - .10 * abs(v) ** 6
    V, F, C = serit([p + d * (.0022 * math.sin(i * .9)) for i, (p, d) in enumerate(zip(P, D))], W, D, renk=kat); nesne('hitai_kumas', V, F, C)
    # levha: köşesi yuvarlak, hafif kavisli çelik, dört perçin
    V, F, C = [], [], []; X, Y, K = .078, .030, .010; H = lambda x: .0062 - 2.1 * x * x * .25
    dis = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for q in range(6): t = math.radians(a0 + q * 18); dis.append((sx * (X - K) + K * math.cos(t), sy * (Y - K) + K * math.sin(t)))
    m = len(dis)
    for olc, z, c in ((1., -.003, .55), (1., .0012, .78), (.955, .0034, 1.), (0., .0036, .96)):
        for x, y in dis: V.append(Vector((x * olc, y * olc, H(x * olc) + z))); C.append(c)
    for r in range(3):
        for q in range(m): F.append([r * m + q, r * m + (q + 1) % m, (r + 1) * m + (q + 1) % m, (r + 1) * m + q])
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = len(V); cx, cy = sx * (X - .008), sy * (Y - .008); z = H(cx) + .0034
            for olc, dz, c in ((1., 0, .5), (.8, .0014, .8), (0., .002, 1.)):
                for q in range(8): t = q * math.pi / 4; V.append(Vector((cx + .0032 * olc * math.cos(t), cy + .0032 * olc * math.sin(t), z + dz))); C.append(c)
            for r in range(2):
                for q in range(8): F.append([b + r * 8 + q, b + r * 8 + (q + 1) % 8, b + (r + 1) * 8 + (q + 1) % 8, b + (r + 1) * 8 + q])
    nesne('hitai_levha', V, F, C)


# --- katlanmış yelek: üst üste üç kat (kenarı yuvarlak yastık), üstte kıvrık yaka, önde iki sıra tomar gözü, yan kayış
def yastik(V, F, C, mx, my, mz, X, Y, Z, us=.32, dalga=.004, tohum=0, nu=26, nv=12, c0=1.):
    b = len(V); sg = lambda q, e: math.copysign(abs(q) ** e, q)
    for j in range(nv + 1):
        f = -math.pi / 2 + math.pi * j / nv
        for i in range(nu):
            t = 2 * math.pi * i / nu; x = X * sg(math.cos(f), .55) * sg(math.cos(t), us); y = Y * sg(math.cos(f), .55) * sg(math.sin(t), us); z = Z * sg(math.sin(f), .75)
            q = noise.noise(Vector((x * 14 + tohum, y * 14, z * 9))); V.append(Vector((mx + x * (1 + q * .03), my + y * (1 + q * .03), mz + z + q * dalga * (1 if z > 0 else .2)))); C.append(c0 * min(1., max(.5, .74 + .24 * (z / Z) + .25 * q)))
    for j in range(nv):
        for i in range(nu): F.append([b + j * nu + i, b + j * nu + (i + 1) % nu, b + (j + 1) * nu + (i + 1) % nu, b + (j + 1) * nu + i])


def yelek():
    V, F, C = [], [], []
    for k, (z, X, Y) in enumerate(((-.026, .172, .132), (.004, .166, .128), (.032, .160, .122))): yastik(V, F, C, (-.004, .005, 0)[k], (0, -.004, .003)[k], z, X, Y, .0165, .24, .0035, k * 9, 40, 12)
    # yaka: arkada yarım halka biçiminde kabarık rulo
    b = len(V); nu, nv = 26, 12
    for i in range(nu):
        t = math.radians(8 + i * 164 / (nu - 1)); uc = min(1., (min(i, nu - 1 - i) + .35) / 3.); o = Vector((.084 * math.cos(t), .022 + .074 * math.sin(t), .052)); d = Vector((math.cos(t), math.sin(t), 0))
        for j in range(nv): f = 2 * math.pi * j / nv; V.append(o + d * (.021 * uc * math.cos(f)) + Vector((0, 0, 1)) * (.019 * uc * math.sin(f) + .0012 * math.sin(i * 1.7 + f))); C.append(.72 + .28 * max(0, math.sin(f)))
    for i in range(nu - 1):
        for j in range(nv): F.append([b + i * nv + j, b + (i + 1) * nv + j, b + (i + 1) * nv + (j + 1) % nv, b + i * nv + (j + 1) % nv])
    F += [[b + j for j in range(nv)], [b + (nu - 1) * nv + j for j in range(nv)][::-1]]
    nesne('yelek_kumas', V, F, C); V, F, C = [], [], []
    for sx in (-1, 1):
        for q in range(3): yastik(V, F, C, sx * (.036 + q * .040), -.070, .053, .0165, .034, .0125, .42, .0008, q, 16, 8); yastik(V, F, C, sx * (.036 + q * .040), -.045, .060, .0175, .014, .0075, .36, .0004, q + 3, 16, 6, .86)
    yastik(V, F, C, 0, .004, .049, .007, .118, .0028, .3, .0003, 2, 14, 6, .8)      # ön fermuar şeridi
    nesne('yelek_koyu', V, F, C)


def yaz(ad, adlar):
    for o in bpy.data.objects: o.select_set(o.name in adlar)
    bpy.ops.export_scene.gltf(filepath=f'{CIK}/{ad}.glb', export_format='GLB', use_selection=True, export_apply=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT')


bant(); yelek(); yaz('hitai', ('hitai_kumas', 'hitai_levha')); yaz('yelek', ('yelek_kumas', 'yelek_koyu'))
print('UCGEN', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects})
if RESIM:
    REN = dict(hitai_kumas=(.05, .08, .33), hitai_levha=(.62, .65, .70), yelek_kumas=(.13, .19, .085), yelek_koyu=(.09, .13, .06))
    for o in list(bpy.data.objects):
        n = o.active_material.node_tree; b = n.nodes['Principled BSDF']; mx = n.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.; mx.inputs[7].default_value = (*REN[o.name], 1)
        n.links.new(n.nodes['Color Attribute'].outputs[0], mx.inputs[6]); n.links.new(mx.outputs[2], b.inputs[0]); b.inputs['Roughness'].default_value = .8
        if o.name.startswith('yelek'): o.location.x = .62
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE_NEXT'; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .70, 1)
    g = bpy.data.objects.new('g', bpy.data.lights.new('g', 'SUN')); g.data.energy = 3; g.rotation_euler = (.6, .4, .3); s.collection.objects.link(g)
    k = bpy.data.objects.new('k', bpy.data.cameras.new('k')); s.collection.objects.link(k); k.location = (.31, -1.15, .75); k.rotation_euler = (Vector((.31, 0, -.06)) - k.location).to_track_quat('-Z', 'Y').to_euler(); k.data.lens = 42; s.camera = k
    s.render.resolution_x, s.render.resolution_y = 1500, 750; s.view_settings.view_transform = 'Standard'; s.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
