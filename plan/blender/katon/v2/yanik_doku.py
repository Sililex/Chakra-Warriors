# Katon v2 kart 30-36 için ortak olmayan küçük yardımcı: düzensiz yanık izi dokusu (Endan'daki tarifin aynısı, tohum / biçim parametreli)
import math
from mathutils import Vector, noise


def yanik(S=256, tohum=0.3, uzun=1.0):
    px = [0.0] * (S * S * 4)
    for yy_ in range(S):
        for xx in range(S):
            x = xx / S * 2 - 1; z = (yy_ / S * 2 - 1) / uzun
            r = math.hypot(x, z)
            a = math.atan2(z, x)
            sinir = 0.72 + 0.16 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, tohum))) + 0.07 * math.sin(a * 7 + tohum * 5)
            n2 = noise.noise(Vector((x * 5, z * 5, 1.7 + tohum)))
            i = (yy_ * S + xx) * 4
            if r < sinir + 0.05 * n2:
                k = r / sinir
                ton = 0.05 if k < 0.55 + 0.15 * n2 else (0.12 if k < 0.85 else 0.2)
                px[i:i + 4] = [ton * 1.25, ton * 0.85, ton * 0.6, 0.92 if k < 0.85 else 0.7]
            elif r < sinir + 0.12 and n2 > 0.1:
                px[i:i + 4] = [0.22, 0.15, 0.1, 0.55]
    return (S, px)


# ---- önizleme: v2_kit.onizle'nin aynısı, yalnız kamera yukarısı düzgün (to_track_quat '-Z','Y'; yatay bakışta görüntü dönmesin)
import bpy, os
from v2_kit import PALET, KOK
def onizle2(id_, aile="F", yerlesim=None, acilar=None, renkler=None):
    """Bantlı palet önizlemesi (oyundaki gölgelendiricinin kaba eşi). acilar: [(ad, kamera_konum, hedef, ortho_olcek)].
    renkler: {nesne_adı: aile} (ör. duman "K")."""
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
        pal = PALET[renkler.get(ob.name, aile)]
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
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.05, 0.06, 0.09)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    import datetime
    kl = os.path.join(KOK, "Ekran görüntüleri", datetime.date.today().isoformat() if datetime.date.today().year > 2025 else "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in (acilar or [("ust", (3, -2, 14), (3, -1, 0), 14.0), ("capraz", (-4, 4, 2.5), (0, -1, 0), 6.5)]):
        cam.location = loc
        cam.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
