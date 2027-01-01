"""Kalori kelebek kanatlari (Cho Modo / Chodan Bakugeki): kendi tasarimimiz, gercek kelebek anatomisinden.
Sirttan iki cift chakra zari: genis, ucu yuvarlak on kanat (dis kenari hafif dalgali) + kisa, uc loblu yuvarlak arka kanat.
Kanatlar duz levha, hafif geriye kavisli; UV.x kokten uca, UV.y kanat boyunca (oyundaki damar boyasi bunu okur, renk oyunda verilir).
Iskelet: root + 4 kanat kemigi (dikey; kemik ekseni etrafinda donus = govdenin dikey ekseni etrafinda geriye supurme).
Klipler (60 FPS): 'ac' (0.5 sn: sirtta toplu ve kucuk -> acilir, hafif tasar), 'cirp' (1.1 sn dongu: agir, genis cirpis; arka kanat geride kalir),
'topla' (0.35 sn: kucuk kanada sikisir). on +Y, z yukari, metre. blender -b --python kelebek_kanat.py"""
import sys, os, math
B0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(B0, '../yasli_kurbaga'))
import bpy, bmesh
import numpy as np
from mathutils import Quaternion, Vector
import kit
kit.ROOT = os.path.normpath(os.path.join(B0, '../../../_tmp/aki_bl'))
kit.FPS = 60
AD = 'kelebek_kanat'
OMUZ = 0.09          # kurek kemigi araligi (yarim)


def on_kanat(u, v):
    """on kanat: aci kokten 12 dereceden 78 dereceye; boy ortada en uzun, uc yuvarlak, dis kenar hafif dalgali"""
    a = math.radians(12 + 66 * v)
    t = math.sin(math.pi * min(1.0, max(0.0, v * 0.86 + 0.10))) ** 0.6
    L = 1.80 * (0.52 + 0.48 * t) * (1.0 - 0.025 * abs(math.sin(v * math.pi * 7.0)))
    return a, L


def arka_kanat(u, v):
    """arka kanat: aci -72 dereceden 4 dereceye; uc yuvarlak lob, uca dogru daralir"""
    a = math.radians(-72 + 76 * v)
    lob = 0.80 + 0.20 * abs(math.sin(v * math.pi * 1.5 + 0.2))
    L = 1.10 * lob * (0.62 + 0.38 * math.sin(math.pi * min(1.0, v * 0.9 + 0.08)))
    return a, L


def levha(fn, sx, NU=16, NV=30):
    """kanat levhasi: koke yakin dar, uca genis; hafif geriye kavis + kanat boyunca kambur"""
    P, UV = [], []
    for i in range(NU + 1):
        u = i / NU
        for j in range(NV + 1):
            v = j / NV
            a, L = fn(u, v)
            r = 0.04 + u * L
            x = sx * (OMUZ + math.cos(a) * r)
            z = math.sin(a) * r
            y = -0.10 - 0.16 * u * u - 0.05 * math.sin(math.pi * v) * u      # geriye kavis + kambur
            P.append((x, y, z)); UV.append((u, v))
    F = []
    for i in range(NU):
        for j in range(NV):
            a0 = i * (NV + 1) + j; a1 = a0 + 1; b0 = a0 + NV + 1; b1 = b0 + 1
            F.append((a0, b0, b1, a1) if sx > 0 else (a0, a1, b1, b0))
    return P, F, UV


def build():
    kit.reset(); d = kit.outdir(AD)
    # iskelet
    bpy.ops.object.armature_add(location=(0, 0, 0)); arm = bpy.context.object; arm.name = "KanatRig"
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones; eb[0].name = "root"; eb["root"].head = (0, 0, 0); eb["root"].tail = (0, 0, 0.12)
    kemik = {}
    for sx, yan in ((1, "R"), (-1, "L")):
        for parca, z0 in (("on", 0.02), ("arka", -0.04)):
            ad = yan + "_" + parca
            b = eb.new(ad); b.head = (sx * OMUZ, -0.10, z0); b.tail = (sx * OMUZ, -0.10, z0 + 0.2); b.roll = 0.0; b.parent = eb["root"]
            kemik[ad] = (sx, parca)
    bpy.ops.object.mode_set(mode='OBJECT')
    # tek nesne, iki malzeme (on / arka): oyunda iki ayri boya ornegi
    P, F, UV, MI, GR = [], [], [], [], []
    for ad, (sx, parca) in kemik.items():
        p, f, uv = levha(on_kanat if parca == "on" else arka_kanat, sx)
        o = len(P); P += p; UV += uv; F += [tuple(k + o for k in q) for q in f]; MI += [0 if parca == "on" else 1] * len(f); GR += [ad] * len(p)
    me = bpy.data.meshes.new(AD); me.from_pydata(P, [], F); me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.material_index = MI[poly.index]
        for li in poly.loop_indices:
            uvl.data[li].uv = UV[me.loops[li].vertex_index]
    ob = bpy.data.objects.new(AD, me); bpy.context.collection.objects.link(ob)
    for mn in ("M_kanat_on", "M_kanat_arka"):
        m = bpy.data.materials.new(mn); m.use_nodes = True; m.blend_method = 'BLEND'; me.materials.append(m)
    for ad in kemik:
        vg = ob.vertex_groups.new(name=ad)
        vg.add([i for i, g in enumerate(GR) if g == ad], 1.0, 'REPLACE')
    ob.parent = arm; md = ob.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    # klipler: kemik ekseni (dunya Z) etrafinda supurme; +X kanadi geriye = eksi aci
    sc = bpy.context.scene; sc.render.fps = 60
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
    pb = arm.pose.bones
    for b in pb:
        b.rotation_mode = 'QUATERNION'

    def poz(fr, f_sup, f_olc):
        for ad, (sx, parca) in kemik.items():
            gec = 0.0 if parca == "on" else 1.0
            sup, olc = f_sup(parca, gec), f_olc(parca, gec)
            b = pb[ad]
            b.rotation_quaternion = Quaternion((0, 1, 0), -sx * sup)            # kemik ekseni = dunya yukari
            b.scale = (olc, olc, olc)
            b.keyframe_insert("rotation_quaternion", frame=fr); b.keyframe_insert("scale", frame=fr)

    def klip(ad, n, f_sup, f_olc):
        act = bpy.data.actions.new(ad); act.use_fake_user = True; arm.animation_data_create(); arm.animation_data.action = act
        for fr in range(n + 1):
            t = fr / n
            poz(fr, lambda p, g: f_sup(p, g, t), lambda p, g: f_olc(p, g, t))
        for fc in act.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
        return act

    D = math.radians
    def ease(x): return 1 - (1 - x) ** 3
    # ac: sirtta toplu (geriye 80 derece, olcek .06) -> acik (geriye 22), olcek hafif tasar (1.06) sonra 1
    klip("ac", 30,
         lambda p, g, t: D(80 - 58 * ease(min(1.0, max(0.0, t * 1.25 - g * 0.12)))),
         lambda p, g, t: 0.06 + 0.94 * ease(min(1.0, max(0.0, t * 1.15 - g * 0.10))) + 0.06 * math.sin(math.pi * min(1.0, t * 1.3)) * (t < 0.77))
    # cirp: agir cirpis 18..50 derece, arka kanat 0.08 dongu geride; olcek 1
    klip("cirp", 66,
         lambda p, g, t: D(34 + 16 * math.sin(2 * math.pi * (t - g * 0.08)) - (2.0 if p == "arka" else 0.0)),
         lambda p, g, t: 1.0)
    # topla: kucuk kanada sikisir (kanon: kanatlar kucultulebilir)
    klip("topla", 21,
         lambda p, g, t: D(22 + 18 * ease(t)),
         lambda p, g, t: 1.0 - 0.55 * ease(t))
    arm.animation_data.action = bpy.data.actions["cirp"]
    bpy.ops.object.mode_set(mode='OBJECT')
    kit.export_glb(os.path.join(d, AD + ".glb"), [arm, ob]); kit.log("BITTI", AD, len(F), "yuz")


build()
