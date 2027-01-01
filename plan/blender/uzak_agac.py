"""Uzak agaclar: her Blender agacinin kendi goruntusunden (on / yan / ust) capraz kart modeli -> godot/assets/world_bl/uzak/<ad>.glb
(170 m otesi; kodla yapilan koni / kure vekillerin yerine). Ek: devrik kutuk (log_fallen_giant'tan 4 m'lik sade kopya).
blender -b -t 6 --python uzak_agac.py"""
import bpy, math, json, struct, os, sys
import numpy as np
from mathutils import Vector as V
K = 'D:/Naruto 3D Game/godot/assets/world_bl/'; D = K + 'uzak/'; T = 'D:/Naruto 3D Game/_tmp/uzak/'; os.makedirs(D, exist_ok=True); os.makedirs(T, exist_ok=True)
ADLAR = '''flora_broadleaf_a flora_broadleaf_b flora_broadleaf_c pine_coast_wind_a pine_coast_wind_b flora_ladin_A flora_ladin_B dead_tree_ame_a dead_tree_ame_b dead_tree_ame_c
tree_deathforest_giant_a tree_deathforest_giant_b flora_bambu_A flora_bambu_B flora_bambu_C palm_oasis_a palm_oasis_b date_palm_a tree_konoha_young_a tree_konoha_young_b
flora_mese_A flora_mese_B pine_snow_a pine_snow_b pine_snow_c flora_maple_a flora_maple_b flora_sakura_a flora_sakura_b flora_pine_jp_a flora_pine_jp_b'''.split()
N = 512


def yukle(ad):
    bpy.ops.wm.read_factory_settings(use_empty=True); p = next(K + d + ad + '.glb' for d in ('nature/', 'flora/', 'common/') if os.path.exists(K + d + ad + '.glb')); bpy.ops.import_scene.gltf(filepath=p)
    for o in list(bpy.data.objects):
        n = o.name.lower()
        if o.type == 'MESH' and (n.split('.')[0].endswith(('only', '-col')) or '_col_' in n or n.startswith('col_')):
            bpy.data.objects.remove(o)
    return [o for o in bpy.data.objects if o.type == 'MESH']


def yama(p, kes=True):   # malzeme: alfa kesme, tek yuz
    b = open(p, 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + l]); rest = b[20 + l:]
    for m in j['materials']:
        m['alphaMode'] = 'MASK'; m['alphaCutoff'] = .42; m['doubleSided'] = False
    s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); open(p, 'wb').write(b[:8] + struct.pack('<I', 20 + len(s) + len(rest)) + struct.pack('<I', len(s)) + b'JSON' + s + rest)


def kart(ad):
    L = yukle(ad); bpy.context.view_layer.update(); sc = bpy.context.scene; P = [o.matrix_world @ V(c) for o in L for c in o.bound_box]; lo = V([min(p[i] for p in P) for i in range(3)]); hi = V([max(p[i] for p in P) for i in range(3)]); lo.z = max(lo.z, -.3)
    for m in bpy.data.materials:   # koku renk: koseye boyali ton + doku
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    n.inputs['Roughness'].default_value = 1; n.inputs['Specular IOR Level'].default_value = 0; i = n.inputs['Base Color']; nt = m.node_tree
                    if L[0].data.color_attributes:
                        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = L[0].data.color_attributes[0].name
                        if i.is_linked:
                            nt.links.new(i.links[0].from_socket, mx.inputs[6])
                        else:
                            mx.inputs[6].default_value = i.default_value
                        nt.links.new(vc.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], i)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .72
    s = bpy.data.lights.new('s', 'SUN'); s.energy = 1.1; s.angle = .6; so = bpy.data.objects.new('s', s); sc.collection.objects.link(so)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = N; sc.render.image_settings.color_mode = 'RGBA'
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.type = 'ORTHO'; c.data.clip_end = 500; sc.collection.objects.link(c); sc.camera = c; m = (lo + hi) / 2; h = hi.z - lo.z
    gx = max(abs(lo.x), hi.x); gy = max(abs(lo.y), hi.y); G = []
    for k, (yon, gen, yuk, rot) in enumerate((((0, -1), 2 * gx, h, (math.pi / 2, 0, 0)), ((1, 0), 2 * gy, h, (math.pi / 2, 0, math.pi / 2)), (None, 2 * gx, 2 * gy, (0, 0, 0)))):
        c.location = V((yon[0] * 200, yon[1] * 200, m.z)) if yon else V((0, 0, 200)); c.rotation_euler = rot; c.data.ortho_scale = max(gen, yuk) * 1.0; sc.render.resolution_x = N; sc.render.resolution_y = N
        sc.render.filepath = T + '%s_%d.png' % (ad, k); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath); a = np.array(im.pixels[:], np.float32).reshape(N, N, 4); G.append((a, gen / max(gen, yuk), yuk / max(gen, yuk)))
    at = np.zeros((N, N * 3, 4), np.float32)
    for k, (a, fx, fy) in enumerate(G):   # bos pikseller komsu yaprak renginde (kenarda siyah hare olmasin)
        ok = a[..., 3] > .5; r = a[..., :3] * ok[..., None]; w_ = ok.astype(np.float32)
        for _ in range(24):
            r2 = sum(np.roll(r, s_, ax) for s_ in (1, -1) for ax in (0, 1)); w2 = sum(np.roll(w_, s_, ax) for s_ in (1, -1) for ax in (0, 1)); y = (w_ == 0) & (w2 > 0); r[y] = r2[y] / w2[y][:, None]; w_[y] = 1
        or_ = a[..., :3][ok].mean(0) if ok.any() else np.array([.3, .4, .2]); r[w_ == 0] = or_; a = np.dstack([r, a[..., 3]]); a[0, :, 3] = a[-1, :, 3] = a[:, 0, 3] = a[:, -1, 3] = 0; at[:, k * N:(k + 1) * N] = a
    bpy.ops.wm.read_factory_settings(use_empty=True); im = bpy.data.images.new(ad + '_uzak', N * 3, N, alpha=True); im.pixels.foreach_set(at.ravel()); im.filepath_raw = T + ad + '_uzak.png'; im.file_format = 'PNG'; im.save(); im = bpy.data.images.load(T + ad + '_uzak.png')
    v, f, uv, no = [], [], [], []

    def q(P4, k, arka):
        _, fx, fy = G[k]; U = [((k + .5 + sx * fx / 2) / 3, .5 + sy * fy / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; ix = [3, 2, 1, 0] if arka else [0, 1, 2, 3]; i = len(v)
        for t in ix:
            v.append(P4[t]); uv.append(U[t]); p = V(P4[t]); n = V((p.x, p.y, 0)); n = n.normalized() * .55 if n.length > .01 else n; no.append(tuple((n + V((0, 0, .85))).normalized()))
        f.append((i, i + 1, i + 2, i + 3))
    for ar in (False, True):
        q([(-gx, 0, lo.z), (gx, 0, lo.z), (gx, 0, hi.z), (-gx, 0, hi.z)], 0, ar); q([(0, -gy, lo.z), (0, gy, lo.z), (0, gy, hi.z), (0, -gy, hi.z)], 1, ar); zt = lo.z + h * .66; q([(-gx, -gy, zt), (gx, -gy, zt), (gx, gy, zt), (-gx, gy, zt)], 2, ar)
    me = bpy.data.meshes.new(ad); me.from_pydata(v, [], f); ul = me.uv_layers.new(); ul.data.foreach_set('uv', [x for u in uv for x in u]); me.normals_split_custom_set(no); mt = bpy.data.materials.new('uzak_' + ad); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; t = mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im
    b.inputs['Roughness'].default_value = 1; mt.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); mt.node_tree.links.new(t.outputs[1], b.inputs['Alpha']); me.materials.append(mt); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=D + ad + '.glb', export_format='GLB', use_selection=True, export_yup=True); yama(D + ad + '.glb'); print('UZAK', ad, [round(x, 1) for x in (*lo, *hi)])


def kutuk():
    L = yukle('log_fallen_giant')
    for o in bpy.data.objects:
        o.select_set(o in L)
    bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.data.transform(__import__('mathutils').Matrix.Scale(.17, 4)); z = min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices:
        v.co.z -= z + .1
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .16; bpy.ops.object.modifier_apply(modifier='d'); o.name = 'kutuk'
    bpy.ops.export_scene.gltf(filepath=K + 'flora/flora_kutuk_A.glb', export_format='GLB', use_selection=True, export_yup=True, export_vertex_color='ACTIVE'); print('KUTUK', len(o.data.polygons), tuple(o.dimensions))


EK = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
for a in EK or ADLAR:
    kart(a)
if not EK:
    kutuk()
print('UZAK_OK')
