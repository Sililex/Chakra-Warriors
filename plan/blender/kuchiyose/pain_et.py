"""Chikushodo Cok Basli Dev Kopek: darbe alinca yaradan kopan et parcalari (kanon: vurulunca bolunur, kopan etten yeni kopek buyur).
Dort parca: disi kopegin kahverengi postu (yirtik tutam kenarli), kopan yuzu kizil-pembe et. Malzeme basina tek parca.
blender -b --python plan/blender/kuchiyose/pain_et.py  ->  godot/assets/chars/kuchiyose/pain_kopek/fx_et.glb"""
import bpy, bmesh, math, random, os
from mathutils import Vector, noise

K = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
CIK = K + '/godot/assets/chars/kuchiyose/pain_kopek/fx_et.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)

POST = [(.29, .17, .13), (.40, .25, .19), (.50, .33, .25)]          # kopek modelinin post tonlari
ET = [(.42, .08, .10), (.62, .17, .19), (.78, .36, .36)]            # kopan yuz: koyu kan, et, acik et


def mat(ad):
    m = bpy.data.materials.new(ad); m.use_nodes = True
    n = m.node_tree.nodes; b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = 0.0
    a = n.new("ShaderNodeVertexColor"); a.layer_name = "Col"; m.node_tree.links.new(a.outputs["Color"], b.inputs["Base Color"])
    return m


def ton(p, v):
    i = 0 if v < .38 else (1 if v < .7 else 2)                      # 3 tonlu boyali gecis (yumusak golge yok)
    return p[i]


def parca(seed, boy, kes):
    random.seed(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    off = Vector((seed * 7.1, seed * 3.3, seed * 1.7)); kn = Vector((random.uniform(-.4, .4), random.uniform(-.4, .4), 1)).normalized()
    for v in bm.verts:
        d = v.co.normalized()
        r = 1 + .28 * noise.noise(d * 1.6 + off) + .10 * noise.noise(d * 4.5 + off)
        if d.dot(kn) > kes:                                         # kopan yuz: duzlesmis, ici lifli
            r = min(r, (kes + .05 * noise.noise(d * 9 + off)) / max(d.dot(kn), .05))
        v.co = d * r
        v.co.x *= boy[0]; v.co.y *= boy[1]; v.co.z *= boy[2]
    bm.normal_update()
    me = bpy.data.meshes.new("et_%d" % seed); bm.to_mesh(me); bm.free()
    col = me.color_attributes.new("Col", 'BYTE_COLOR', 'CORNER')
    for poly in me.polygons:
        c = Vector(poly.center).normalized(); yuz = Vector((c.x / boy[0], c.y / boy[1], c.z / boy[2])).normalized().dot(kn) > kes - .08
        isik = .5 + .5 * poly.normal.dot(Vector((.3, -.4, .85)).normalized())
        if yuz:
            p = ET; v = isik * .8 + .25 * (noise.noise(c * 7 + off) > .2)
        else:
            p = POST; v = isik + .18 * math.sin(c.x * 23 + c.y * 17)    # post lifleri: ince cizgi ritmi
        cc = ton(p, v)
        for li in poly.loop_indices: col.data[li].color = (*cc, 1)
    ob = bpy.data.objects.new("et_%d" % seed, me); bpy.context.scene.collection.objects.link(ob)
    me.materials.append(M)
    for poly in me.polygons: poly.use_smooth = False
    return ob


M = mat("pain_et")
obs = [parca(1, (.55, .42, .40), .35), parca(2, (.40, .34, .30), .25), parca(3, (.30, .26, .22), .45), parca(4, (.22, .18, .16), .3)]
for i, o in enumerate(obs): o.location.x = i * 1.5
os.makedirs(os.path.dirname(CIK), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=CIK, export_format='GLB', export_apply=True)
print("BITTI", CIK, sum(len(o.data.polygons) for o in obs), "ucgen")
