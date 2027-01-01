# Fūton v2 kart 041-050 yardımcıları: yalnız şerit / kama kesit kurma ve sabit kameralı önizleme.
# Şekillerin hepsi her tekniğin kendi betiğinde kurulur; burada hazır şekil yok.
# Eksen (v2_kit ile aynı): Blender +Y = tekniğin önü (Godot -Z), +Z = yukarı (Godot +Y).
# Fūton gölgelendiricisi (futon_v2/ortak.gd akim): UV.x = kökten uca akış, UV.y = şerit kesiti 0..1 (kenarlar koyu, orta açık),
# R = kökten uca (uç incelir / açılış), G = kenar yoğunluğu (1 = açık ön kenar), B = faz, A = çözülme.
import sys, os, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
from v2_kit import *
from mathutils import Vector, Matrix


def serit(y, pts, gen, nrm, G=0.5, B=0.5, sirt=0.18, kesit=4, r0=0.0, r1=1.0, A=None):
    """Kama kesitli şerit: pts boyunca, gen(u) genişlik, nrm(u, p, t) -> şeridin düzlem normali (kesit bu normale dik açılır).
    kesit: enine köşe sayısı (çift kenar + sırt). sirt: kesit ortasının normal yönünde kabarması (genişliğe oranla) → ince kama.
    G: sabit ya da G(u, v) işlevi. Köşe A ayrı tutulmaz (v2_kit A'yı nesne() ile verir)."""
    n = len(pts)
    satir = []
    for i in range(n):
        u = i / (n - 1)
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        nv = Vector(nrm(u, pts[i], t)).normalized()
        yan = t.cross(nv).normalized()
        w = gen(u)
        sr = []
        for j in range(kesit):
            v = j / (kesit - 1)
            s = (v - 0.5) * 2.0
            p = pts[i] + yan * s * w * 0.5 + nv * (1.0 - s * s) * w * sirt
            g = G(u, v) if callable(G) else G
            sr.append(y.nokta(p, r0 + (r1 - r0) * u, g, B, (u, v)))
        satir.append(sr)
    for i in range(n - 1):
        for j in range(kesit - 1):
            y.F.append((satir[i][j], satir[i][j + 1], satir[i + 1][j + 1], satir[i + 1][j]))
    return y


def yay(merkez, R, a0, a1, n, eksen_x=Vector((1, 0, 0)), eksen_y=Vector((0, 1, 0)), r_fn=None):
    """Düzlemde yay noktaları (merkez + R*(cos a * ex + sin a * ey)); r_fn(u) yarıçap çarpanı (kanca / kıvrım)"""
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + (a1 - a0) * u
        rr = R * (r_fn(u) if r_fn else 1.0)
        out.append(Vector(merkez) + (eksen_x * math.cos(a) + eksen_y * math.sin(a)) * rr)
    return out


def kur(y, ad, sert=False):
    ob = y.kur(ad)
    if sert:
        ob["sert"] = 1
    return ob


def _hx(h):
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))


PAL = {"fH": ["E8FAFA", "B4D7DB", "658993"], "fB": ["F1FFF8", "BDE8DE", "527E82"], "fV": ["DBF4F1", "94C3C4", "4D727F"],
       "fS": ["E9CF98", "B88E5E", "76543D"], "fD": ["E4FFF5", "A6DFCF", "4B8589"], "fN": ["FFE9C8", "F6AA55", "8A4A1E"]}


def onizle2(id_, aile="fB", yerlesim=None, acilar=None, renkler=None, kip=None, arka=(0.05, 0.06, 0.09)):
    """Önizleme: oyundaki iki gölgelendiricinin kaba eşi. kip[nesne] = "akim" (UV.y kesit: kenar koyu, orta ana, G yüksekse açık)
    ya da "kutle" (ton = B - 0.45 R + 0.12 → 3 bant). Kamera yukarı ekseni sabit (yana yatmaz)."""
    renkler = renkler or {}
    kip = kip or {}
    for ob in list(bpy.context.scene.objects):
        if ob.type != 'MESH' or "Col" not in ob.data.color_attributes:
            continue
        pal = PAL[renkler.get(ob.name, aile)]
        mat = bpy.data.materials.new("m_" + ob.name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        L = nt.links.new
        at = nt.nodes.new("ShaderNodeVertexColor"); at.layer_name = "Col"
        sp = nt.nodes.new("ShaderNodeSeparateColor"); L(at.outputs["Color"], sp.inputs[0])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
        el = cr.color_ramp.elements
        if kip.get(ob.name, "akim") == "akim":
            uvn = nt.nodes.new("ShaderNodeUVMap")
            sx = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uvn.outputs[0], sx.inputs[0])
            # m = 1 - |2v - 1| ; ton = m + G*m*0.6
            a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = 'MULTIPLY_ADD'; L(sx.outputs[1], a1.inputs[0]); a1.inputs[1].default_value = 2.0; a1.inputs[2].default_value = -1.0
            a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = 'ABSOLUTE'; L(a1.outputs[0], a2.inputs[0])
            a3 = nt.nodes.new("ShaderNodeMath"); a3.operation = 'SUBTRACT'; a3.inputs[0].default_value = 1.0; L(a2.outputs[0], a3.inputs[1])
            a4 = nt.nodes.new("ShaderNodeMath"); a4.operation = 'MULTIPLY'; L(a3.outputs[0], a4.inputs[0]); L(sp.outputs[1], a4.inputs[1])
            a5 = nt.nodes.new("ShaderNodeMath"); a5.operation = 'MULTIPLY_ADD'; L(a4.outputs[0], a5.inputs[0]); a5.inputs[1].default_value = 0.6; L(a3.outputs[0], a5.inputs[2])
            src = a5.outputs[0]
            el[0].position = 0.0; el[0].color = (*_hx(pal[2]), 1)
            el[1].position = 0.25; el[1].color = (*_hx(pal[1]), 1)
            e3 = el.new(0.75); e3.color = (*_hx(pal[0]), 1)
        else:
            m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY_ADD'; L(sp.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = -0.45; m2.inputs[2].default_value = 0.12
            m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'ADD'; L(m2.outputs[0], m3.inputs[0]); L(sp.outputs[2], m3.inputs[1])
            src = m3.outputs[0]
            el[0].position = 0.0; el[0].color = (*_hx(pal[2]), 1)
            el[1].position = 0.44; el[1].color = (*_hx(pal[1]), 1)
            e3 = el.new(0.72); e3.color = (*_hx(pal[0]), 1)
        L(src, cr.inputs[0])
        em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs["Color"])
        out = nt.nodes.new("ShaderNodeOutputMaterial"); L(em.outputs[0], out.inputs[0])
        ob.data.materials.clear()
        ob.data.materials.append(mat)
    for ad, p in (yerlesim or {}).items():
        if ad in bpy.data.objects:
            bpy.data.objects[ad].location = p
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = 1600, 800
    sc.eevee.taa_render_samples = 16
    sc.world = bpy.data.worlds.new("w"); sc.world.color = arka
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    kl = os.path.join(KOK, "Ekran görüntüleri", "2026-12-22")
    os.makedirs(kl, exist_ok=True)
    cikan = []
    for ad, loc, hedef, olcek in acilar:
        cam.location = loc
        f = (Vector(hedef) - Vector(loc)).normalized()
        up = Vector((0, 0, 1)) if abs(f.z) < 0.97 else Vector((0, 1, 0))
        r = f.cross(up).normalized()
        u = r.cross(f).normalized()
        cam.matrix_world = Matrix(((r.x, u.x, -f.x, loc[0]), (r.y, u.y, -f.y, loc[1]), (r.z, u.z, -f.z, loc[2]), (0, 0, 0, 1)))
        cam.data.ortho_scale = olcek
        sc.render.filepath = os.path.join(kl, "BLENDER_%s_%s.png" % (id_, ad))
        bpy.ops.render.render(write_still=True)
        cikan.append(sc.render.filepath)
    print("ONIZLEME", cikan)
