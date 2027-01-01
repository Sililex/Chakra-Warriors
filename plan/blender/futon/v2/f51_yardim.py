# Fūton v2 kart 051-060 yardımcıları (yalnız bu kartların betikleri kullanır): şerit kurucu + oyundaki akım gölgelendiricisine
# benzeyen önizleme (3 bant, uca incelme, gri zemin üstünde; kamera yuvarlanmaz).
# Şerit köşe rengi (ortak.gd AKIM_SH): R = kökten uca (açılma / incelme), G = ön kenar parlaklığı, B = evre, A = çözülme sırası.
# UV.x = şerit boyu (2 m = 1 birim; gölgelendirici birimde 6 kesik çizer), UV.y = kesit: 0 koyu arka kenar → 0.5 açık ön kenar (tek yönlü bıçak)
# ya da 0 → 1 (iki kenar koyu, orta açık).
import sys, math, os
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *   # noqa
import bpy
from mathutils import Vector


def cerceve(yol):
    """paralel taşınan çerçeve: her nokta için (teğet, normal, binormal)"""
    n = len(yol)
    out = []
    t0 = (yol[1] - yol[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nr = (ref - t0 * ref.dot(t0)).normalized()
    for i in range(n):
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        nr = (nr - t * nr.dot(t)).normalized()
        out.append((t, nr, t.cross(nr).normalized()))
    return out


def serit(yol, gen, yon=None, kal=0.04, G=1.0, B=0.0, A=None, tek=True, R=None, uv_olcek=0.5, kesit=3):
    """yol boyunca şerit. gen(u) genişlik (m); yon(i, u, t) -> şeridin genişlik yönü (verilmezse paralel çerçeve normali);
    kal: kama kalınlığı (orta sıra yön dışına kalkar); tek: UV.y 0..0.5 (tek ön kenar) ya da 0..1."""
    y = Yap()
    n = len(yol)
    fr = cerceve(yol)
    uzun = 0.0
    sira = []
    for i in range(n):
        if i > 0:
            uzun += (yol[i] - yol[i - 1]).length
        u = i / (n - 1)
        t, nr, bn = fr[i]
        w = yon(i, u, t) if yon else nr
        w = (w - t * w.dot(t)).normalized()
        dik = t.cross(w).normalized()
        g = gen(u)
        r = u if R is None else R(u)
        a = 1.0 if A is None else A(u)
        s = []
        for j in range(kesit):
            v = j / (kesit - 1)
            orta = 1.0 - abs(v * 2.0 - 1.0)
            p = yol[i] + w * (v - (1.0 if tek else 0.5)) * g + dik * kal * orta * (1.0 - 0.7 * u)
            uvy = v * 0.5 if tek else v
            s.append(y.nokta(p, r, G, B, (uzun * uv_olcek, uvy)))
            y.A = getattr(y, "A", [])
            y.A.append(a)
        sira.append(s)
    for i in range(n - 1):
        for j in range(kesit - 1):
            y.F.append((sira[i][j], sira[i + 1][j], sira[i + 1][j + 1], sira[i][j + 1]))
    return y


def birlestir(*yl):
    o = Yap()
    o.A = []
    for y in yl:
        o.ekle(y)
        o.A += getattr(y, "A", [1.0] * len(y.V))
    return o


def kur(y, ad):
    return nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=getattr(y, "A", None))


def hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


def onizle3(id_, renkler, acilar, zemin=0.0, yerlesim=None, kutle_adlari=()):
    """renkler: {nesne_adı: [koyu, ana, açık] HEX} (verilmeyen 'fB'). Oyundaki AKIM_SH'nin kaba eşi: kesit bandı + uca incelme (alfa kesme).
    kutle_adlari: Rasen çekirdeği gibi dolu kütle (B tonuna göre 3 bant)."""
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        me = ob.data
        pal = renkler.get(ob.name.split(".")[0], ["527E82", "BDE8DE", "F1FFF8"])
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        def M(op, a, b=None, c=None):
            n_ = nt.nodes.new("ShaderNodeMath"); n_.operation = op
            for k_, x in enumerate((a, b, c)):
                if x is None:
                    continue
                if isinstance(x, (int, float)):
                    n_.inputs[k_].default_value = x
                else:
                    L(x, n_.inputs[k_])
            return n_.outputs[0]
        def MIX(f, a, b):
            n_ = nt.nodes.new("ShaderNodeMix"); n_.data_type = 'RGBA'
            L(f, n_.inputs[0])
            if isinstance(a, tuple): n_.inputs[6].default_value = (*a, 1)
            else: L(a, n_.inputs[6])
            if isinstance(b, tuple): n_.inputs[7].default_value = (*b, 1)
            else: L(b, n_.inputs[7])
            return n_.outputs[2]
        vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(vc.outputs["Color"], sp.inputs[0])
        R_, G_, B_ = sp.outputs[0], sp.outputs[1], sp.outputs[2]
        uvn = nt.nodes.new("ShaderNodeUVMap")
        su = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uvn.outputs[0], su.inputs[0])
        if ob.name in kutle_adlari:
            ton = M('ADD', B_, 0.0)
            col = MIX(M('GREATER_THAN', ton, 0.42), hx(pal[0]), hx(pal[1]))
            col = MIX(M('GREATER_THAN', ton, 0.7), col, hx(pal[2]))
            al = M('ADD', 1.0, 0.0)
        else:
            m = M('SUBTRACT', 1.0, M('ABSOLUTE', M('MULTIPLY_ADD', su.outputs[1], 2.0, -1.0)))
            col = MIX(M('GREATER_THAN', m, 0.25), hx(pal[0]), hx(pal[1]))
            on = M('MULTIPLY_ADD', G_, m, M('MULTIPLY', m, 0.25))
            col = MIX(M('GREATER_THAN', on, 0.6), col, hx(pal[2]))
            al = M('GREATER_THAN', M('ADD', M('MULTIPLY_ADD', R_, -0.55, m), 0.05), 0.0)
        em = nt.nodes.new("ShaderNodeEmission"); L(col, em.inputs["Color"])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        L(al, mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(mx.outputs[0], out.inputs[0])
        me.materials.clear()
        me.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    # gri taş zemin (dışa aktarmadan SONRA eklenir)
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, zemin))
    zp = bpy.context.active_object
    zm = bpy.data.materials.new("zemin"); zm.use_nodes = True
    zm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.3, 0.27, 1)
    zp.data.materials.append(zm)
    sun = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (0.7, 0.2, 0.5)
    bpy.context.scene.collection.objects.link(sun)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0.42, 0.5, 0.58)
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        d = (Vector(hedef) - Vector(loc)).normalized()
        cam.rotation_euler = d.to_track_quat('-Z', 'Y' if abs(d.z) > 0.99 else 'Z').to_euler() if False else _bak(d)
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)


def _bak(d):
    """kamera -Z'si d'ye, yukarısı dünya +Z'ye (yuvarlanma yok); tam dik bakışta +Y yukarı"""
    from mathutils import Matrix
    z = -d
    up = Vector((0, 0, 1)) if abs(d.z) < 0.99 else Vector((0, 1, 0))
    x = up.cross(z).normalized()
    y = z.cross(x).normalized()
    return Matrix((x, y, z)).transposed().to_euler()
