"""Omori (bacak ağırlığı; kaynak refs/lee_weights): üç gözlü bez levha, 根性 yazılı, üstte iki perçin; arkada tokalı iki kayış.
Düz çıkar: x = baldır çevresi boyunca yol (m), y = yükseklik, z = dışa kalınlık. Oyun takılıyken bu düzlemi ölçtüğü baldıra sarar,
çıkarılınca levha düz hâliyle yere düşer (combat/omori.gd)."""
import bpy, bmesh, math, os
from mathutils import Vector as V
ROOT = r"D:\Naruto 3D Game"
bpy.ops.wm.read_factory_settings(use_empty=True)
W, H, T = 0.232, 0.205, 0.011
BEZ, GOZ, KENAR = (0.80, 0.77, 0.64), (0.86, 0.83, 0.71), (0.36, 0.33, 0.26)
INK, DEMIR, KAYIS = (0.035, 0.033, 0.033), (0.30, 0.29, 0.34), (0.30, 0.21, 0.14)
par = {"levha": [], "kayis": []}

def ekle(gr, bm, col):
    me = bpy.data.meshes.new("p"); bm.to_mesh(me); bm.free()
    at = me.color_attributes.new("Color", 'FLOAT_COLOR', 'CORNER')
    for d in at.data: d.color = (*col, 1.0)
    o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o); par[gr].append(o); return o

def kutu(gr, x, y, z0, w, h, d, col, r=0.002, seg=2, bom=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = V((x + v.co.x * w, y + v.co.y * h, z0 + (v.co.z + 0.5) * d))
    if r > 0:
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=r, segments=seg, profile=0.6, affect='EDGES')
    dil(bm, 0.016)
    if bom:
        for yy in (-0.3, -0.12, 0.12, 0.3): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y + yy * h, 0), plane_no=(0, 1, 0))
        for v in bm.verts:   # içi dolu göz: ortası hafif şişkin
            if v.co.z > z0 + d * 0.6:
                a, b = (v.co.x - x) / (w * .5), (v.co.y - y) / (h * .5); v.co.z += bom * max(0, 1 - a ** 4) * max(0, 1 - b ** 2)
    return ekle(gr, bm, col)

def dil(bm, ad):
    x0 = min(v.co.x for v in bm.verts); x1 = max(v.co.x for v in bm.verts); n = int((x1 - x0) / ad)
    for i in range(1, n + 1):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x0 + (x1 - x0) * i / (n + 1), 0, 0), plane_no=(1, 0, 0))

FONT = bpy.data.fonts.load(os.environ["OMORI_FONT"])
def yazi(ch, x, y, z, boy):
    c = bpy.data.curves.new("t", 'FONT'); c.body = ch; c.font = FONT; c.size = boy; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = 0.0005; c.resolution_u = 2
    c.offset = boy * 0.012
    o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for v in bm.verts: v.co = V((v.co.x - mx + x, v.co.y - my + y, v.co.z + z))
    dil(bm, 0.008)
    for v in bm.verts:   # gözün şişkinliğine otursun
        v.co.z += 0.0022 * max(0, 1 - (v.co.x / (GW * .5)) ** 4) * max(0, 1 - ((v.co.y - y) / (GH * .5)) ** 2)
    ekle("levha", bm, INK)

# gövde levhası + koyu dikiş hattı
kutu("levha", 0, 0, 0, W, H, T, BEZ, 0.0035, 3)
kutu("levha", 0, H / 2 - 0.0265, T - 0.0004, W * 0.985, 0.0014, 0.0011, KENAR, 0)
for s in (-1, 1):                                       # üst köşe perçinleri
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.0078)
    for v in bm.verts: v.co = V((v.co.x + s * (W / 2 - 0.017), v.co.y + H / 2 - 0.0135, max(v.co.z, 0) * 0.55 + T - 0.0002))
    ekle("levha", bm, DEMIR)
GH = 0.047; GW = W * 0.86
for i in range(3):
    y = H / 2 - 0.0295 - GH / 2 - 0.004 - i * (GH + 0.0085); gw = W * 0.86
    kutu("levha", 0, y, T - 0.001, gw + 0.0034, GH + 0.0034, 0.0022, KENAR, 0)     # dikiş çerçevesi
    kutu("levha", 0, y, T, gw, GH, 0.0060, GOZ, 0.0022, 2, bom=0.0022)
    fx = -gw / 2 + 0.019                                                                 # gözün kapağı (kaynakta uçtaki dar bölme)
    kutu("levha", fx + 0.0195, y, T + 0.0055, 0.0013, GH * 0.94, 0.0026, KENAR, 0)
    for j, ch in enumerate("根性"): yazi(ch, -0.018 + j * 0.060, y, T + 0.0066, 0.046)
# arkadan dolanan iki kayış (levhanın iki ucundan tam arkaya: çevre 0.377 m = yarıçap 0.06)
C = math.pi * 0.06
for y in (0.062, -0.062):
    for s in (-1, 1):
        x0, x1 = W / 2 - 0.012, C + 0.001; kutu("kayis", s * (x0 + x1) / 2, y, 0.0012, x1 - x0, 0.022, 0.0036, KAYIS, 0.0010, 1)
        kutu("kayis", s * (W / 2 - 0.004), y, T * 0.55, 0.020, 0.027, 0.0068, KAYIS, 0.0015, 1)      # levhaya dikilen kulak
    for dy in (-0.0145, 0.0145): kutu("kayis", C * 0.93, y + dy, 0.0040, 0.026, 0.0036, 0.0042, DEMIR, 0.0010, 1)   # toka
    for dx in (-0.0115, 0.0, 0.0115): kutu("kayis", C * 0.93 + dx, y, 0.0044, 0.0030, 0.030, 0.0036, DEMIR, 0.0009, 1)

mat = bpy.data.materials.new("omori"); mat.use_nodes = True
vc = mat.node_tree.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Color"; mat.node_tree.links.new(vc.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs[0]); mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
son = []
for ad, L in par.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = ad
    o.data.materials.clear(); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = False
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    son.append(o); print("CIKTI", ad, len(o.data.polygons), [round(v, 3) for v in o.dimensions])
bpy.ops.object.select_all(action='SELECT')
# export_yup kapalı: x yol, y yükseklik, z dış aynen korunur
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "godot/assets/gear_bl/omori.glb"), export_format='GLB', export_yup=False, export_vertex_color='ACTIVE' if 'export_vertex_color' in bpy.ops.export_scene.gltf.get_rna_type().properties else None, export_texcoords=False)
# önizleme: düz levha + baldıra sarılmış hâli
def sar(o, dx):
    k = o.copy(); k.data = o.data.copy(); bpy.context.collection.objects.link(k)
    for v in k.data.vertices:
        a = v.co.x / 0.06; r = 0.06 + v.co.z; v.co = V((math.sin(a) * r + dx, v.co.y, math.cos(a) * r))
for o in son: sar(o, 0.24); 
for o in son:
    k = o.copy(); k.data = o.data.copy(); bpy.context.collection.objects.link(k)
    for v in k.data.vertices:
        a = v.co.x / 0.06 + math.pi * 0.85; r = 0.06 + v.co.z; v.co = V((math.sin(a) * r + 0.42, v.co.y, math.cos(a) * r))
par["kayis"]; son[1].hide_render = True
sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.33, 0.38, 1)
l = bpy.data.lights.new("g", 'SUN'); l.energy = 3; lo = bpy.data.objects.new("g", l); lo.rotation_euler = (-0.6, 0.5, 0); bpy.context.collection.objects.link(lo)
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); c.type = 'ORTHO'; c.ortho_scale = 0.72; co.location = (0.18, 0.0, 2); bpy.context.collection.objects.link(co); sc.camera = co
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x = 1500; sc.render.resolution_y = 520; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = os.path.join(ROOT, "_tmp/agirlik/onizle.png"); bpy.ops.render.render(write_still=True)
