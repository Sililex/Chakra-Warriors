"""Taijutsu Blender önizlemesi (oyunda DENENMEMİŞ): npz karelerini oyunun gölgelendiricisine yakın boyar (ton -> palet,
kabuk yalnız arka yüz), düz zemin + iki manken silindiri üstünde kurar, 2-3 açıdan çeker.
bash bl.sh onizle.py -- kid   (sahne tanımı onizle_sahne.py SAHNE[kid]); çıktı _tmp/taijutsu_yeni/onizle/<kid>_<n>_<kam>.png"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix
from kit import NPZ, VERI, TMP
from onizle_sahne import SAHNE


def katalog(V, Z):
    """sahnesi yazılmamış teknik: her parçanın en dolu karesi yan yana (+Y ileri), iki açıdan; ölçü ızgarası için 1.8 m manken"""
    O = []; x = 0.
    for ad, p in V.items():
        f = max(range(p['kare']), key=lambda i: len(Z['%s_%02d/i' % (ad, i)])); v = Z['%s_%02d/v' % (ad, f)]
        w = float(v[:, 0].max() - v[:, 0].min()) if len(v) else .5; w = min(max(w, .6), 8.)
        x += w / 2 + .4; O.append((ad, f, (x, 0, .9 if float(v[:, 1].min()) < -.05 else 0.), (0, 1, 0), 1.)); x += w / 2 + .4
    m = x / 2; L = max(x, 4.)
    return [dict(manken=[(-1., 0)], olay=O, kam=[((m + L * .2, -L * .55, L * .28 + .8), (m, 0, .7)), ((m - L * .15, L * .55, L * .22 + .8), (m, 0, .7))])]

kid = sys.argv[sys.argv.index('--') + 1]
OUT = TMP + '/onizle'; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.eevee.taa_render_samples = 8; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.36, .52, .70, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
Z = np.load('%s/%s.npz' % (NPZ, kid)); V = json.load(open(VERI, encoding='utf8'))[kid]


def lin(h): c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.; return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))


def boya(ad, renk):
    """COLOR.r*8 = ton (0 öz .. 4 kontur); öz biraz daha parlak; kabuk (COLOR.b>.5) yalnız arka yüzle görünür"""
    m = bpy.data.materials.new('_' + ad); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    a = N('ShaderNodeAttribute'); a.attribute_name = 'Col'; s = N('ShaderNodeSeparateColor'); L(a.outputs['Color'], s.inputs[0])
    r = N('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; G = (2.4, 1.5, 1.1, 1., 1.)
    e[0].position = 0; e[0].color = tuple(np.minimum(1, np.array(lin(renk[0])) * G[0])) + (1,); e[1].position = .5 / 8; e[1].color = tuple(np.minimum(1, np.array(lin(renk[1])) * G[1])) + (1,)
    for i in range(2, 5): x = e.new((i - .5) / 8); x.color = lin(renk[i]) + (1,)
    L(s.outputs[0], r.inputs[0]); em = N('ShaderNodeEmission'); L(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.6
    g = N('ShaderNodeNewGeometry'); k = N('ShaderNodeMath'); k.operation = 'GREATER_THAN'; L(s.outputs[2], k.inputs[0]); k.inputs[1].default_value = .5
    ters = N('ShaderNodeMath'); ters.operation = 'SUBTRACT'; ters.inputs[0].default_value = 1; L(g.outputs['Backfacing'], ters.inputs[1])
    gizle = N('ShaderNodeMath'); gizle.operation = 'MULTIPLY'; L(k.outputs[0], gizle.inputs[0]); L(ters.outputs[0], gizle.inputs[1])
    t = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(gizle.outputs[0], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(t.outputs[0], mx.inputs[2])
    o = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], o.inputs[0]); m.use_backface_culling = False; m.surface_render_method = 'DITHERED'; return m


MT = {ad: boya(ad, p['renk']) for ad, p in V.items()}


def parca(ad, f, yer, yon, olc, boy=(1, 1, 1)):
    nm = '%s_%02d' % (ad, min(f, V[ad]['kare'] - 1)); v = Z[nm + '/v']; T = Z[nm + '/i'].reshape(-1, 3)
    P = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); C = v[:, 5:9]
    me = bpy.data.meshes.new(nm); me.from_pydata(P.tolist(), [], T.tolist()); me.update(); q = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', C.ravel().astype(np.float32))
    me.materials.append(MT[ad]); o = bpy.data.objects.new(nm, me); sc.collection.objects.link(o)
    y = np.asarray(yon, float); y /= np.linalg.norm(y); up = np.array([0, 0, 1.]) if abs(y[2]) < .98 else np.array([1., 0, 0]); x = np.cross(y, up); x /= np.linalg.norm(x); z = np.cross(x, y)
    R = Matrix(np.stack([x, y, z], 1).tolist()).to_4x4(); o.matrix_world = Matrix.Translation(yer) @ R @ Matrix.Diagonal((olc * boy[0], olc * boy[2], olc * boy[1], 1))
    return o


def zemin():
    bpy.ops.mesh.primitive_plane_add(size=80); o = bpy.context.object; m = bpy.data.materials.new('yer'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.42, .30, .17, 1); b.inputs['Roughness'].default_value = 1; o.data.materials.append(m)
    bpy.ops.object.light_add(type='SUN', rotation=(.8, .2, .6)); bpy.context.object.data.energy = 3.5


def manken(yer, yon=0.):
    m = bpy.data.materials.new('mk'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.28, .30, .38, 1)
    for z, r, h in ((.45, .13, .9), (1.25, .2, .75)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(yer[0], yer[1], z)); bpy.context.object.data.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.14, location=(yer[0], yer[1], 1.78)); bpy.context.object.data.materials.append(m)


zemin(); cam = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(50)
SH = SAHNE.get(kid) or katalog(V, Z)
for n, sh in enumerate(SH):
    eski = [o for o in sc.collection.objects if o.name.startswith(tuple(V.keys()))]
    for o in eski: bpy.data.objects.remove(o)
    if n == 0:
        for p in sh.get('manken', ()): manken(p)
    for q in sh['olay']: parca(*q)
    for k, (goz, hed) in enumerate(sh['kam']):
        cam.location = goz; cam.rotation_euler = (Vector(hed) - Vector(goz)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = '%s/%s_%d_%d.png' % (OUT, kid, n, k); bpy.ops.render.render(write_still=True)
print('ONIZLE', kid, len(SH), flush=True)
