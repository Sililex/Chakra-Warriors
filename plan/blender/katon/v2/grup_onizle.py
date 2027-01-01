# Kart 37-43 önizleme yardımcısı: her grubu tek başına, orijinde, üç açıdan (yan / çapraz / üst) çeker.
# onizle() renklerini ve malzemesini kullanır; gruplar dışındaki nesneler o çekimde gizlenir.
import bpy, os, math, datetime
from mathutils import Vector
import v2_kit


def grup_onizle(id_, aile, gruplar, renkler=None, olcek=None, yuk=None, acilar=("yan", "capraz", "ust")):
    """gruplar: {"ad": [nesne adları]}; olcek: {"ad": ortho ölçek}; yuk: {"ad": hedef yüksekliği}"""
    olcek = olcek or {}
    yuk = yuk or {}
    # malzemeleri bir kez kur (kamera açısı vermeden: onizle bütün sahneyi bir kez çeker; o çekimi sonra kendi adlarımızla ezeriz)
    v2_kit.onizle(id_, aile, renkler=renkler, acilar=[("_hepsi", (0, -30, 10), (0, 0, 0), 40.0)])
    sc = bpy.context.scene
    cam = sc.camera
    kl = os.path.join(v2_kit.KOK, "Ekran görüntüleri", "2026-12-22")
    hepsi = [o for o in sc.objects if o.type == 'MESH']
    for g, adlar in gruplar.items():
        for o in hepsi:
            o.hide_render = o.name not in adlar
        s = olcek.get(g, 4.0)
        h = yuk.get(g, 0.0)
        A = {"yan": (Vector((s * 2, 0, h)), Vector((0, 0, h))),
             "on": (Vector((0, s * 2, h)), Vector((0, 0, h))),
             "capraz": (Vector((s * 1.3, s * 1.3, h + s * 0.8)), Vector((0, 0, h))),
             "ust": (Vector((0, -0.01, h + s * 2)), Vector((0, 0, h)))}
        for a in acilar:
            loc, hedef = A[a]
            cam.location = loc
            cam.rotation_euler = (hedef - loc).to_track_quat('-Z', 'Y').to_euler()
            cam.data.ortho_scale = s
            sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s_%s.png" % (id_, g, a))
            bpy.ops.render.render(write_still=True)
    try:
        os.remove(os.path.join(kl, "BLENDER_%s__hepsi.png" % id_))
    except OSError:
        pass
    print("GRUP_ONIZLEME", list(gruplar))
