# Kart 65-71 önizleme yardımcısı: v2_kit.onizle ile aynı bantlı palet, ama kamera dik duruyor (yukarı = +Z) ve
# nesne başına ayrı palet (6 HEX ya da aile kodu) verilebiliyor. Yalnız önizleme; oyuna giden veri v2_kit.disa_aktar'dan.
import bpy, math, os
from mathutils import Vector
import v2_kit


def onizle(id_, aile="F", yerlesim=None, acilar=None, renkler=None, boyut=(1600, 800)):
    def hx(h):
        return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
    renkler = renkler or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        me = ob.data
        me.color_attributes.new("Pal", 'FLOAT_COLOR', 'POINT')
        src = me.color_attributes["Col"].data
        dst = me.color_attributes["Pal"].data
        p = renkler.get(ob.name, aile)
        pal = v2_kit.PALET[p] if isinstance(p, str) else p
        for i, v in enumerate(me.vertices):
            r, g, b, _ = src[i].color
            ton = b + 0.18 * math.sin(v.co.x * 9 + v.co.y * 5 + g * 20) - 0.45 * r + 0.15
            col = hx(pal[0]) if ton > 0.72 else (hx(pal[1]) if ton > 0.44 else hx(pal[2]))
            dst[i].color = (*col, 1.0)
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Pal"
        em = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(at.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs[0])
        me.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = boyut
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.05, 0.06, 0.09)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(v2_kit.KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
