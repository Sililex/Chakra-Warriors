"""Temel hareket klipleri (yürüme, yavaş yürüme, tempolu koşu, koşu, ninja koşusu, zıplama, çift zıplama, yana sıçrama):
CMU hareket kaydı -> oyunun iskeleti (masc_vroid, VRM kemikleri), Blender'da düzenlenir, tek glb kütüphanesi olarak dışa aktarılır.
Kayıttan gelen ağırlık (kalça inip kalkması, iniş çöküşü, kol savruluşu) korunur; yatay ilerleme çıkarılır (oyunda kapsül yürür),
döngüler baş/son pozu en yakın aralıktan seçilir ve dikişi yumuşatılır.
Kullanım: blender -b --python loco.py -- [klip,klip...] [--render] [--export]
Çıktı: _tmp/anim_bl/loco.blend, godot/assets/anim/loco.glb, Ekran görüntüleri/<gün>/anim/loco_<klip>.mp4"""
import bpy, sys, os, math, time, subprocess
from mathutils import Matrix, Quaternion, Vector

ROOT = r"D:\Naruto 3D Game"
RIG = os.path.join(ROOT, "godot", "assets", "vrm", "masc_vroid.glb")
CMU = os.path.join(ROOT, "_tmp", "mocap", "cmu")
OUT = os.path.join(ROOT, "_tmp", "anim_bl")
GLB = os.path.join(ROOT, "godot", "assets", "anim", "loco.glb")
SHOT = os.path.join(ROOT, "Ekran görüntüleri", time.strftime("%Y-%m-%d"), "anim")
FPS = 60
REAL60 = {"143", "88", "90", "141"}   # bu deneklerin kaydı gerçekte 60 kare/sn (dosyada 120 yazıyor; hızlar insan ölçüsüne ancak böyle oturuyor)

# ad: (kayıt, başlangıç sn, bitiş sn, tür, seçenekler)   tür: loop = döngü, once = tek sefer
CLIPS = {
    "Walk":      ("07_02", 0.2500, 1.3333, "loop", {}),   # 2026-12-21: 91_17 "QuickWalk" dar adimliydi (bacaklar caprazlaniyordu), kalca salinimi 3 cm
    "WalkSlow":  ("08_04", 0.8667, 2.1833, "loop", {}),
    "Jog":       ("09_02", 0.0667, 0.8167, "loop", {}),
    "Run":       ("16_55", 0.5667, 1.1000, "loop", {}),
    "NinjaRun":  ("16_55", 0.5667, 1.1000, "loop", {"ninja": 1}),
    "JumpStart": ("16_01", 0.72, 1.07, "once", {"floor_all": 1}),   # 2026-12-21: atlet (118_02 havada kamburdu)
    "JumpAir":   ("16_01", 1.13, 1.40, "loop", {"floor_all": 1, "pingpong": 1}),
    "JumpLand":  ("16_01", 1.43, 1.85, "once", {"floor_all": 1}),
}

MAP = {   # hedef kemik -> kaynak kemik (Chest = Spine ile Spine1 arası)
    "J_Bip_C_Hips": "Hips", "J_Bip_C_Spine": "Spine", "J_Bip_C_Chest": ("Spine", "Spine1"), "J_Bip_C_UpperChest": "Spine1",
    "J_Bip_C_Neck": "Neck", "J_Bip_C_Head": "Head",
    "J_Bip_L_Shoulder": "LeftShoulder", "J_Bip_L_UpperArm": "LeftArm", "J_Bip_L_LowerArm": "LeftForeArm", "J_Bip_L_Hand": "LeftHand",
    "J_Bip_R_Shoulder": "RightShoulder", "J_Bip_R_UpperArm": "RightArm", "J_Bip_R_LowerArm": "RightForeArm", "J_Bip_R_Hand": "RightHand",
    "J_Bip_L_UpperLeg": "LeftUpLeg", "J_Bip_L_LowerLeg": "LeftLeg", "J_Bip_L_Foot": "LeftFoot", "J_Bip_L_ToeBase": "LeftToeBase",
    "J_Bip_R_UpperLeg": "RightUpLeg", "J_Bip_R_LowerLeg": "RightLeg", "J_Bip_R_Foot": "RightFoot", "J_Bip_R_ToeBase": "RightToeBase",
}
UPPER = ["J_Bip_C_Spine", "J_Bip_C_Chest", "J_Bip_C_UpperChest"]


def bvh_path(rec):
    p = os.path.join(CMU, rec + ".bvh")
    if rec.split("_")[0] in REAL60:
        q = os.path.join(CMU, rec + "_60.bvh")
        if not os.path.exists(q):
            s = open(p).read().replace("Frame Time: .0083333", "Frame Time: .0166667")
            open(q, "w").write(s)
        return q
    return p


def bvh_leg_len(path):
    ln = open(path).read().split("\n")
    tot = 0.0
    for i, l in enumerate(ln):
        if "JOINT LeftLeg" in l or "JOINT LeftFoot" in l:
            o = ln[i + 2].split()
            tot += Vector((float(o[1]), float(o[2]), float(o[3]))).length
    return tot


def load_rig():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=RIG)
    tgt = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    tgt.name = "CW_Rig"
    for pb in tgt.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return tgt


def facing(src, mp, f):
    """kaynak kalçanın yatay ileri yönü (sol kalça -> sağ kalça vektörüne dik)"""
    bpy.context.scene.frame_set(f)
    L = src.matrix_world @ src.pose.bones[mp["J_Bip_L_UpperLeg"]].head
    R = src.matrix_world @ src.pose.bones[mp["J_Bip_R_UpperLeg"]].head
    d = Vector((0, 0, 1)).cross(R - L)
    d.z = 0
    return d.normalized()


def retarget(tgt, name, rec, t0, t1, kind, opt):
    sc = bpy.context.scene
    path = bvh_path(rec)
    tb = tgt.data.bones
    leg_t = (tb["J_Bip_L_UpperLeg"].head_local - tb["J_Bip_L_Foot"].head_local).length
    scale = leg_t / bvh_leg_len(path)
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=path, global_scale=scale, frame_start=1, use_fps_scale=True, update_scene_fps=False,
                            update_scene_duration=False, rotate_mode='NATIVE', axis_forward='-Z', axis_up='Y')
    src = [o for o in bpy.data.objects if o not in before][0]
    sb = src.data.bones
    mirror = opt.get("mirror", 0)
    mp = dict(MAP)
    if mirror:
        src.scale.x = -1.0
        bpy.context.view_layer.update()
        sw = lambda s: s.replace("Left", "#").replace("Right", "Left").replace("#", "Right")
        mp = {k: (tuple(sw(x) for x in v) if isinstance(v, tuple) else sw(v)) for k, v in MAP.items()}
    f0 = 1 + int(round(t0 * FPS)); f1 = 1 + int(round(t1 * FPS))
    # 1) kaynağın dinlenme pozu hedefinkiyle aynı yöne bakmalı (yoksa uzuv dönüşleri ters uygulanır: kollar havaya kalkar)
    def rest_face(obj, l, r):
        L = obj.matrix_world @ obj.data.bones[l].head_local; R = obj.matrix_world @ obj.data.bones[r].head_local
        d = Vector((0, 0, 1)).cross(R - L); d.z = 0
        return math.atan2(d.y, d.x)
    a_t = rest_face(tgt, "J_Bip_L_UpperLeg", "J_Bip_R_UpperLeg")
    a_s = rest_face(src, mp["J_Bip_L_UpperLeg"], mp["J_Bip_R_UpperLeg"])
    src.rotation_euler.z += a_t - a_s
    bpy.context.view_layer.update()
    # 2) aralıktaki ortalama kalça yönü -> hedefin ileri yönüne (tüm dönüşlere ve kalça yer değişimine sapma düzeltmesi)
    acc = Vector((0, 0, 0))
    for f in range(f0, f1 + 1, 3):
        acc += facing(src, mp, f)
    yaw = Quaternion(Vector((0, 0, 1)), a_t - math.atan2(acc.y, acc.x))
    Rw_t = tgt.matrix_world.to_quaternion()
    rest_t = {b.name: b.matrix_local.copy() for b in tb}
    rest_ws = {b.name: (src.matrix_world @ b.matrix_local).to_quaternion() for b in sb}
    rest_wt = {b.name: Rw_t @ rest_t[b.name].to_quaternion() for b in tb}
    hips_rest_src = src.matrix_world @ sb["Hips"].head_local
    # bacak: dönüş değil KEMİK DOĞRULTUSU aktarılır. Kaynağın dinlenme uyluğu geniş kalçadan içe eğik, hedefinki dümdüz:
    # dönüşü kopyalamak o eğimi ikinci kez ekliyor, ayaklar orta çizgiyi geçiyordu (2026-12-21 "bu ayaklar ne")
    def yon(obj, a, b):
        return ((obj.matrix_world @ obj.data.bones[b].head_local) - (obj.matrix_world @ obj.data.bones[a].head_local)).normalized()
    LEGC = {}
    for S, SS in (("L", "Left"), ("R", "Right")):
        for ta, tb_, sa, sb_ in (("UpperLeg", "LowerLeg", "UpLeg", "Leg"), ("LowerLeg", "Foot", "Leg", "Foot")):
            tn = "J_Bip_%s_%s" % (S, ta)
            s1, s2 = mp[tn], mp["J_Bip_%s_%s" % (S, tb_)]
            LEGC[tn] = yon(tgt, tn, "J_Bip_%s_%s" % (S, tb_)).rotation_difference(yon(src, s1, s2))
    print("BACAK DUZELTME", {k: round(math.degrees(q.angle), 1) for k, q in LEGC.items()})

    def delta(nm):
        pb = src.pose.bones[nm]
        return yaw @ (src.matrix_world @ pb.matrix).to_quaternion() @ rest_ws[nm].inverted()

    def toe_z():
        return min((src.matrix_world @ src.pose.bones[mp[n]].head).z for n in ("J_Bip_L_ToeBase", "J_Bip_R_ToeBase"))

    toe_rest = min((src.matrix_world @ sb[mp[n]].head_local).z for n in ("J_Bip_L_ToeBase", "J_Bip_R_ToeBase"))
    if opt.get("floor_all"):
        nfr = int(src.animation_data.action.frame_range[1])
        zs = []
        for f in range(1, nfr + 1, 2):
            sc.frame_set(f); zs.append(toe_z())
        zs.sort(); floor = zs[max(0, len(zs) // 50)] - toe_rest
    frames = list(range(f0, f1 + 1))
    data = []
    for f in frames:
        sc.frame_set(f)
        r = {}
        for tn, sn in mp.items():
            r[tn] = delta(sn[0]).slerp(delta(sn[1]), 0.5) if isinstance(sn, tuple) else delta(sn)
            if tn in LEGC:
                r[tn] = r[tn] @ LEGC[tn]
        r["_hips"] = yaw @ ((src.matrix_world @ src.pose.bones["Hips"].head) - hips_rest_src)
        r["_toe"] = toe_z()
        data.append(r)
    if not opt.get("floor_all"):
        floor = sorted(x["_toe"] for x in data)[max(0, len(data) // 50)] - toe_rest
    bpy.data.objects.remove(src, do_unlink=True)
    n = len(frames)
    # yatay ilerleme: doğrusal eğilim çıkarılır (kapsül yürür); salınım kalır
    xs = [d["_hips"].x for d in data]; ys = [d["_hips"].y for d in data]
    vx = (xs[-1] - xs[0]) / max(1, n - 1); vy = (ys[-1] - ys[0]) / max(1, n - 1)
    speed = math.hypot(vx, vy) * FPS
    for i, d in enumerate(data):
        d["_hips"] = Vector((d["_hips"].x - xs[0] - vx * i, d["_hips"].y - ys[0] - vy * i, d["_hips"].z - floor))
    if opt.get("body"):
        # gövdeye göre: kalçanın dünya dönüşü çıkarılır (taklayı oyun döndürür), uzuvların toplanışı kalır
        for d in data:
            Hd = d["J_Bip_C_Hips"].copy()
            for k in MAP:
                d[k] = Hd.inverted() @ d[k]
            d["_hips"] = Vector((0, 0, 0))
    if opt.get("pingpong"):
        data = data + data[-2:0:-1]
        n = len(data)
    if kind == "loop" and not opt.get("pingpong"):
        # dikiş: son kareler ilk kareye yumuşakça bağlanır (son kare = ilk kare, döngüde bir kez oynar)
        m = min(8, n // 4)
        for j in range(m):
            i = n - m + j; w = (j + 1) / m
            w = w * w * (3 - 2 * w)
            for k in MAP:
                data[i][k] = data[i][k].slerp(data[0][k], w)
            data[i]["_hips"] = data[i]["_hips"].lerp(data[0]["_hips"], w)

    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    tgt.animation_data_create(); tgt.animation_data.action = act
    order = list(tb)
    arm_w = {}
    if opt.get("ninja"):
        arm_w = ninja_arms(tgt, rest_t)
    for i in range(n):
        r = data[i]
        pose = {}
        pose_q = {}
        for b in order:
            par = b.parent
            pa = pose[par.name] if par else Matrix.Identity(4)
            pr = rest_t[par.name] if par else Matrix.Identity(4)
            base = pa @ pr.inverted() @ rest_t[b.name]
            fk = finger_rot(b.name, opt)
            if fk is not None:
                # parmak: kayıtta yok; elin dönüşünü izler + doğal yarı kıvrık duruş (ninja koşusunda açık el)
                side = "L" if "_L_" in b.name else "R"
                hb = "J_Bip_%s_Hand" % side
                Dh = pose_q[hb] @ rest_t[hb].to_quaternion().inverted()
                A = Dh @ fk @ rest_t[b.name].to_quaternion()
                M = A.to_matrix().to_4x4(); M.translation = base.translation
                basis = base.inverted() @ M
                pose[b.name] = base @ basis
                pb = tgt.pose.bones[b.name]
                _, rot, _ = basis.decompose()
                pb.rotation_quaternion = rot
                pb.keyframe_insert("rotation_quaternion", frame=i + 1)
                continue
            if b.name in r:
                A = Rw_t.inverted() @ (r[b.name] @ rest_wt[b.name])
                if opt.get("ninja"):
                    A = ninja_mod(b.name, A, rest_t, arm_w, i / max(1, n - 1))
                M = A.to_matrix().to_4x4()
                if b.name == "J_Bip_C_Hips":
                    M.translation = rest_t[b.name].translation + r["_hips"]
                else:
                    M.translation = base.translation
                basis = base.inverted() @ M
            else:
                basis = Matrix.Identity(4)
            pose[b.name] = base @ basis
            pose_q[b.name] = pose[b.name].to_quaternion()
            if b.name in r:
                pb = tgt.pose.bones[b.name]
                loc, rot, _ = basis.decompose()
                pb.rotation_quaternion = rot
                pb.keyframe_insert("rotation_quaternion", frame=i + 1)
                if b.name == "J_Bip_C_Hips":
                    pb.location = loc
                    pb.keyframe_insert("location", frame=i + 1)
    # dörtlüler arası işaret sürekliliği (kare arası ters dönüş titremesi olmasın)
    for fc in act.fcurves:
        pass
    print("KLIP %s kare %d sure %.3f sn hiz %.2f m/sn" % (name, n, (n - 1) / FPS, speed))
    return n, speed


# --- elle anahtarlanan klipler (kayıtta temiz örneği olmayan hareketler) ---
# kemik: ("x", derece) = ebeveyne göre öne/arkaya bükülme (iskelet +X ekseni; + = uyluk öne kalkar, - = gövde öne eğilir / diz kırılır)
#        Vector = kemiğin iskelet uzayındaki mutlak yönü (-X sol, +Y ileri, +Z yukarı); sağ taraf X'te aynalanır
# Jump2: havada ikinci itiş -> top gibi sıkı toplanma (diz göğse, kollar baldırı sarar, baş öne) -> açılıp düşüşe hazır.
#        Takla dönüşünü oyun verir (0.5 sn); klip 0.5 sn, kalça yerinde.
V = Vector
EL = {
    "Jump2": (0.5, [
        (0.0, {"J_Bip_C_Spine": ("x", -4), "J_Bip_C_Chest": ("x", 2), "J_Bip_C_Neck": ("x", 4),
               "J_Bip_L_UpperLeg": V((-0.06, -0.12, -0.99)), "J_Bip_L_LowerLeg": V((-0.02, -0.38, -0.92)), "J_Bip_L_Foot": V((0, 0.25, -0.97)),
               "J_Bip_L_UpperArm": V((-0.32, 0.78, 0.53)), "J_Bip_L_LowerArm": V((-0.10, 0.90, 0.42)), "J_Bip_L_Hand": V((-0.08, 0.90, 0.42)), "_curl": 0.4}),
        (0.12, {"J_Bip_C_Spine": ("x", -22), "J_Bip_C_Chest": ("x", -18), "J_Bip_C_UpperChest": ("x", -8), "J_Bip_C_Neck": ("x", -16), "J_Bip_C_Head": ("x", -12),
                "J_Bip_L_UpperLeg": V((-0.10, 0.86, 0.50)), "J_Bip_L_LowerLeg": V((-0.02, -0.52, -0.85)), "J_Bip_L_Foot": V((0, -0.35, -0.94)),
                "J_Bip_L_UpperArm": V((-0.28, 0.72, -0.63)), "J_Bip_L_LowerArm": V((0.42, 0.30, -0.86)), "J_Bip_L_Hand": V((0.40, 0.25, -0.88)), "_curl": 1.0}),
        (0.33, {"J_Bip_C_Spine": ("x", -24), "J_Bip_C_Chest": ("x", -20), "J_Bip_C_UpperChest": ("x", -8), "J_Bip_C_Neck": ("x", -18), "J_Bip_C_Head": ("x", -12),
                "J_Bip_L_UpperLeg": V((-0.11, 0.88, 0.46)), "J_Bip_L_LowerLeg": V((-0.02, -0.56, -0.83)), "J_Bip_L_Foot": V((0, -0.38, -0.92)),
                "J_Bip_L_UpperArm": V((-0.28, 0.70, -0.66)), "J_Bip_L_LowerArm": V((0.44, 0.28, -0.85)), "J_Bip_L_Hand": V((0.40, 0.25, -0.88)), "_curl": 1.0}),
        (0.5, {"J_Bip_C_Spine": ("x", -6), "J_Bip_C_Chest": ("x", -3), "J_Bip_C_Neck": ("x", -4),
               "J_Bip_L_UpperLeg": V((-0.10, 0.38, -0.92)), "J_Bip_L_LowerLeg": V((-0.04, -0.20, -0.98)), "J_Bip_L_Foot": V((0, 0.45, -0.89)),
               "J_Bip_L_UpperArm": V((-0.62, 0.22, -0.75)), "J_Bip_L_LowerArm": V((-0.45, 0.45, -0.77)), "J_Bip_L_Hand": V((-0.60, 0.42, -0.45)), "_curl": 0.5}),
    ]),
}


# DodgeR: yana kaçış (sağa, +X). Rakibe dönük kalır: itiş (sol bacak) -> alçak uçuş (gövde gidilen yana yatık, öndeki bacak toplanır)
#         -> sağ ayağa çöküş, sağ el yere değer, sol bacak yana uzanır -> savaş duruşu. Oyun 1.5 hızla oynatır (~0.44 sn).
FOOT = V((0, 0.9, -0.43))
EL["DodgeR"] = (0.66, [
    (0.0, {"_loc": V((0.04, 0, -0.16)), "J_Bip_C_Hips": [("y", 12)], "J_Bip_C_Spine": [("x", -10)], "J_Bip_C_Head": [("y", -6)],
           "J_Bip_L_UpperLeg": V((-0.30, 0.02, -0.95)), "J_Bip_L_LowerLeg": V((-0.30, -0.05, -0.95)), "J_Bip_L_Foot": FOOT,
           "J_Bip_R_UpperLeg": V((0.15, 0.35, -0.92)), "J_Bip_R_LowerLeg": V((0.10, -0.30, -0.95)), "J_Bip_R_Foot": FOOT,
           "J_Bip_L_UpperArm": V((-0.30, 0.40, -0.86)), "J_Bip_L_LowerArm": V((0.10, 0.85, 0.30)), "J_Bip_L_Hand": V((0.10, 0.85, 0.30)),
           "J_Bip_R_UpperArm": V((0.35, 0.30, -0.88)), "J_Bip_R_LowerArm": V((-0.10, 0.85, 0.25)), "J_Bip_R_Hand": V((-0.10, 0.85, 0.25)), "_curl": 0.9}),
    (0.15, {"_loc": V((0.12, 0, 0.02)), "J_Bip_C_Hips": [("y", 32)], "J_Bip_C_Spine": [("x", -8)], "J_Bip_C_Neck": [("y", -10)], "J_Bip_C_Head": [("y", -10)],
            "J_Bip_L_UpperLeg": V((-0.55, -0.10, -0.83)), "J_Bip_L_LowerLeg": V((-0.60, -0.12, -0.79)), "J_Bip_L_Foot": V((-0.3, 0.6, -0.74)),
            "J_Bip_R_UpperLeg": V((0.45, 0.45, -0.77)), "J_Bip_R_LowerLeg": V((0.35, -0.35, -0.87)), "J_Bip_R_Foot": FOOT,
            "J_Bip_L_UpperArm": V((-0.85, 0.10, 0.30)), "J_Bip_L_LowerArm": V((-0.80, 0.30, 0.30)), "J_Bip_L_Hand": V((-0.80, 0.30, 0.30)),
            "J_Bip_R_UpperArm": V((0.40, 0.50, -0.77)), "J_Bip_R_LowerArm": V((0.20, 0.70, -0.68)), "J_Bip_R_Hand": V((0.20, 0.70, -0.68)), "_curl": 0.7}),
    (0.34, {"_loc": V((0.08, 0, -0.42)), "J_Bip_C_Hips": [("y", 20)], "J_Bip_C_Spine": [("x", -16)], "J_Bip_C_Chest": [("x", -6)], "J_Bip_C_Head": [("y", -8), ("x", 8)],
            "J_Bip_L_UpperLeg": V((-0.76, 0.02, -0.65)), "J_Bip_L_LowerLeg": V((-0.78, 0.0, -0.62)), "J_Bip_L_Foot": V((-0.2, 0.75, -0.63)),
            "J_Bip_R_UpperLeg": V((0.35, 0.78, -0.52)), "J_Bip_R_LowerLeg": V((0.20, -0.50, -0.84)), "J_Bip_R_Foot": FOOT,
            "J_Bip_L_UpperArm": V((-0.62, -0.40, -0.10)), "J_Bip_L_LowerArm": V((-0.50, -0.20, 0.30)), "J_Bip_L_Hand": V((-0.50, -0.20, 0.30)),
            "J_Bip_R_UpperArm": V((0.45, 0.25, -0.86)), "J_Bip_R_LowerArm": V((0.35, 0.20, -0.91)), "J_Bip_R_Hand": V((0.30, 0.30, -0.90)), "_curl": 0.3}),
    (0.66, {"_loc": V((0, 0, -0.10)), "J_Bip_C_Spine": [("x", -6)],
            "J_Bip_L_UpperLeg": V((-0.18, 0.10, -0.97)), "J_Bip_L_LowerLeg": V((-0.12, -0.15, -0.98)), "J_Bip_L_Foot": FOOT,
            "J_Bip_R_UpperLeg": V((0.18, 0.15, -0.97)), "J_Bip_R_LowerLeg": V((0.12, -0.15, -0.98)), "J_Bip_R_Foot": FOOT,
            "J_Bip_L_UpperArm": V((-0.30, 0.40, -0.86)), "J_Bip_L_LowerArm": V((0.10, 0.85, 0.30)), "J_Bip_L_Hand": V((0.10, 0.85, 0.30)),
            "J_Bip_R_UpperArm": V((0.35, 0.30, -0.88)), "J_Bip_R_LowerArm": V((-0.10, 0.85, 0.25)), "J_Bip_R_Hand": V((-0.10, 0.85, 0.25)), "_curl": 0.9}),
])


# Dash: çift Space + ileri (ninja atılışı). Kaynak: Naruto koşusunun havadaki hali (gövde öne yatık, kollar geride düz, öndeki diz
#       toplanmış, arkadaki bacak uzanmış). 0.45 sn: itiş -> uçuş duruşu (oyun atılış boyunca tutar).
_DP = {"J_Bip_C_Spine": ("x", -26), "J_Bip_C_Chest": ("x", -10), "J_Bip_C_UpperChest": ("x", -4), "J_Bip_C_Neck": ("x", 16), "J_Bip_C_Head": ("x", 12),
       "J_Bip_L_UpperLeg": V((-0.08, 0.78, -0.62)), "J_Bip_L_LowerLeg": V((-0.04, -0.45, -0.89)), "J_Bip_L_Foot": V((0, 0.2, -0.98)),
       "J_Bip_R_UpperLeg": V((0.08, -0.55, -0.83)), "J_Bip_R_LowerLeg": V((0.06, -0.86, -0.50)), "J_Bip_R_Foot": V((0, -0.65, -0.76)),
       "J_Bip_L_UpperArm": V((-0.22, -0.82, -0.53)), "J_Bip_L_LowerArm": V((-0.16, -0.92, -0.36)), "J_Bip_L_Hand": V((-0.14, -0.94, -0.30)), "_curl": 0.15}
EL["Dash"] = (0.45, [
    (0.0, {"J_Bip_C_Spine": ("x", -12), "J_Bip_C_Neck": ("x", 6),
           "J_Bip_L_UpperLeg": V((-0.08, 0.30, -0.95)), "J_Bip_L_LowerLeg": V((-0.04, -0.20, -0.98)), "J_Bip_L_Foot": V((0, 0.5, -0.87)),
           "J_Bip_R_UpperLeg": V((0.08, -0.25, -0.97)), "J_Bip_R_LowerLeg": V((0.06, -0.50, -0.87)), "J_Bip_R_Foot": V((0, -0.2, -0.98)),
           "J_Bip_L_UpperArm": V((-0.25, -0.40, -0.88)), "J_Bip_L_LowerArm": V((-0.2, -0.3, -0.93)), "J_Bip_L_Hand": V((-0.2, -0.3, -0.93)), "_curl": 0.4}),
    (0.09, _DP),
    (0.45, dict(_DP, **{"J_Bip_C_Spine": ("x", -30), "J_Bip_L_UpperLeg": V((-0.08, 0.82, -0.57))})),
])


def ayna(spec):
    """sol/sag yer degistirir: kemik adlari takas, yonlerde X ters, Y/Z donusleri ters, kalca kaymasi X ters"""
    dur, keys = spec
    out = []
    for t, pose in keys:
        q = {}
        for k, v in pose.items():
            k2 = k.replace("_L_", "_#_").replace("_R_", "_L_").replace("_#_", "_R_")
            if isinstance(v, Vector):
                v = V((-v.x, v.y, v.z))
            elif isinstance(v, list):
                v = [(a, d if a == "x" else -d) for a, d in v]
            elif isinstance(v, tuple):
                v = (v[0], v[1] if v[0] == "x" else -v[1])
            q[k2] = v
        out.append((t, q))
    return (dur, out)


EL["DodgeL"] = ayna(EL["DodgeR"])


def el_klip(tgt, name, spec):
    """anahtar pozlardan klip: her kemiğin dünya farkı D (dinlenmeye göre) hesaplanır, temel = dinlenme^-1 @ Debeveyn^-1 @ D @ dinlenme"""
    dur, keys = spec
    tb = tgt.data.bones
    rest = {b.name: b.matrix_local.to_quaternion() for b in tb}
    kid = {"J_Bip_%s_UpperLeg": "J_Bip_%s_LowerLeg", "J_Bip_%s_LowerLeg": "J_Bip_%s_Foot", "J_Bip_%s_Foot": "J_Bip_%s_ToeBase",
           "J_Bip_%s_UpperArm": "J_Bip_%s_LowerArm", "J_Bip_%s_LowerArm": "J_Bip_%s_Hand", "J_Bip_%s_Hand": "J_Bip_%s_Middle1"}
    rdir = {}
    for a, c in kid.items():
        for S in "LR":
            rdir[a % S] = (tb[c % S].head_local - tb[a % S].head_local).normalized()
    act = bpy.data.actions.new(name); act.use_fake_user = True
    tgt.animation_data_create(); tgt.animation_data.action = act
    for pb in tgt.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V((0, 0, 0))
    for t, pose in keys:
        full = {}
        for k, v in pose.items():
            full[k] = v
            if "_L_" in k and k.replace("_L_", "_R_") not in pose:
                full[k.replace("_L_", "_R_")] = V((-v.x, v.y, v.z)) if isinstance(v, Vector) else v
        D = {}
        fr = 1 + int(round(t * FPS))
        for b in tb:
            Dp = D[b.parent.name] if b.parent else Quaternion()
            v = full.get(b.name)
            fk = finger_rot(b.name, {})
            if fk is not None:
                side = "L" if "_L_" in b.name else "R"
                fk = Quaternion().slerp(fk, full.get("_curl", 0.5))
                Db = D["J_Bip_%s_Hand" % side] @ fk
            elif isinstance(v, Vector):
                Db = rdir[b.name].rotation_difference(v.normalized())
            elif isinstance(v, (tuple, list)):
                Db = Dp
                for ax, dg in ([v] if isinstance(v, tuple) else v):
                    Db = Db @ Quaternion(V({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[ax]), math.radians(dg))
            else:
                Db = Dp
            D[b.name] = Db
            pb = tgt.pose.bones[b.name]
            pb.rotation_quaternion = rest[b.name].inverted() @ Dp.inverted() @ Db @ rest[b.name]
            pb.keyframe_insert("rotation_quaternion", frame=fr)
            if b.name == "J_Bip_C_Hips":
                pb.location = rest[b.name].inverted() @ full.get("_loc", V((0, 0, 0)))
                pb.keyframe_insert("location", frame=fr)
    n = 1 + int(round(dur * FPS))
    print("KLIP %s (elle) kare %d sure %.3f sn" % (name, n, dur))
    return n, 0.0


# --- parmaklar: eklem başına birikimli kıvrım (derece), avuç eni ekseni (+Y ileri) etrafında; sol el -X'e, sağ el +X'e uzanır ---
CURL = {"Index": (18, 42, 62), "Middle": (22, 50, 70), "Ring": (26, 56, 76), "Little": (30, 62, 82)}
THUMB = (8, 16, 24)


def finger_rot(bn, opt):
    if not ("_L_" in bn or "_R_" in bn):
        return None
    for f, cs in list(CURL.items()) + [("Thumb", THUMB)]:
        for j in (1, 2, 3):
            if bn.endswith("_%s%d" % (f, j)):
                a = cs[j - 1] * (0.15 if opt.get("ninja") else 1.0)
                sg = -1.0 if "_L_" in bn else 1.0
                ax = Vector((0, 0, 1)) if f == "Thumb" else Vector((0, 1, 0))
                return Quaternion(ax, math.radians(a * sg * (-1.0 if f == "Thumb" else 1.0)))
    return None


# --- ninja koşusu: gövde öne yatık, kollar dirsekten kırılmadan dümdüz geride (oyundaki ninja koşusu duruşunun ölçüleri) ---
NINJA_LEAN = 30.0
ARM_DIR = {   # Blender iskelet uzayı: -X sol, +Y ileri, +Z yukarı
    "J_Bip_L_Shoulder": Vector((-0.88, -0.46, 0.08)), "J_Bip_L_UpperArm": Vector((-0.22, -0.93, -0.30)),
    "J_Bip_L_LowerArm": Vector((-0.20, -0.96, -0.20)), "J_Bip_L_Hand": Vector((-0.20, -0.96, -0.16)),
}
for _k, _v in list(ARM_DIR.items()):
    ARM_DIR[_k.replace("_L_", "_R_")] = Vector((-_v.x, _v.y, _v.z))
CHILD = {"J_Bip_L_Shoulder": "J_Bip_L_UpperArm", "J_Bip_L_UpperArm": "J_Bip_L_LowerArm", "J_Bip_L_LowerArm": "J_Bip_L_Hand",
         "J_Bip_L_Hand": "J_Bip_L_Middle1"}
for _k, _v in list(CHILD.items()):
    CHILD[_k.replace("_L_", "_R_")] = _v.replace("_L_", "_R_")


def ninja_arms(tgt, rest_t):
    """her kol kemiğinin dinlenme yönü (kemik başından çocuğunun başına)"""
    out = {}
    for b, c in CHILD.items():
        out[b] = (rest_t[c].translation - rest_t[b].translation).normalized()
    return out


def ninja_mod(bn, A, rest_t, rest_dir, u):
    lean = Quaternion(Vector((1, 0, 0)), math.radians(-NINJA_LEAN))
    if bn in UPPER:
        return lean @ A
    if bn == "J_Bip_C_Neck":
        return Quaternion(Vector((1, 0, 0)), math.radians(-NINJA_LEAN * 0.45)) @ A
    if bn in ARM_DIR:
        # kollar geride sabit, adımla hafifçe yaylanır (sol-sağ ters evre)
        side = 1.0 if "_L_" in bn else -1.0
        sw = math.sin(u * math.tau) * side * math.radians(5)
        want = Quaternion(Vector((1, 0, 0)), sw) @ ARM_DIR[bn].normalized()
        q = rest_dir[bn].rotation_difference(want)
        return q @ rest_t[bn].to_quaternion()
    return A


def render(tgt, name, n):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_shadows = True
    sc.render.resolution_x = 480; sc.render.resolution_y = 540
    if "floorgrid" not in bpy.data.objects:
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=16, size=6)
        g = bpy.context.active_object; g.name = "floorgrid"
        gm = bpy.data.materials.new("grid"); gm.diffuse_color = (0.35, 0.4, 0.3, 1); g.data.materials.append(gm)
        bpy.ops.object.modifier_add(type='WIREFRAME'); g.modifiers[-1].thickness = 0.01
        bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -0.002))
        p = bpy.context.active_object; pm = bpy.data.materials.new("floor"); pm.diffuse_color = (0.85, 0.85, 0.8, 1); p.data.materials.append(pm)
        cam_d = bpy.data.cameras.new("c"); cam_d.lens = 35
        cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    cam = sc.camera
    tmp = os.path.join(OUT, "loco_" + name)
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    reps = 2 if n < 80 else 1
    k = 0
    for rep in range(reps):
        for f in range(1, n + 1):
            sc.frame_set(f)
            for vi, (cx, cy) in enumerate([(4.0, 0.0), (1.6, 3.6)]):   # yan (sağdan) + önden 3/4
                cam.location = (cx, cy, 1.15)
                cam.rotation_euler = (Vector((0, 0, 0.9)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
                sc.render.filepath = os.path.join(tmp, "v%d_%05d.png" % (vi, k))
                bpy.ops.render.render(write_still=True)
            k += 1
    os.makedirs(SHOT, exist_ok=True)
    mp4 = os.path.join(SHOT, "loco_%s.mp4" % name)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "v0_%05d.png"),
                    "-framerate", str(FPS), "-i", os.path.join(tmp, "v1_%05d.png"),
                    "-filter_complex", "[0]pad=960:540[a];[a][1]overlay=480:0,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='BLENDER %s':x=10:y=10:fontsize=22:fontcolor=black" % name,
                    "-pix_fmt", "yuv420p", mp4])
    print("VIDEO", mp4)


def export(tgt):
    sc = bpy.context.scene
    # yalnız gövde örgüsü kalır (iskelet glTF'te deri olarak çıksın diye); diğer örgüler silinir
    keep = None
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.parent == tgt and keep is None and o.find_armature() == tgt:
            keep = o
    for o in list(bpy.data.objects):
        if o not in (tgt, keep):
            bpy.data.objects.remove(o, do_unlink=True)
    tgt.animation_data.action = None
    for ac in list(bpy.data.actions):   # ham kayıt (BVH) eylemleri glb'ye girmesin: yalnız klipler (dosya 14 MB'tı)
        if ac.name not in CLIPS and ac.name not in EL:
            bpy.data.actions.remove(ac)
    # (2026-12-21: kalçayı yarım tur döndürmek YANLIŞTI: oyuncu kontrolünde karakter kameraya dönük koşuyordu. Dönüş kalçada değil kökte: glb_yon.py.)
    bpy.ops.object.select_all(action='DESELECT')
    tgt.select_set(True); keep.select_set(True)
    bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True, export_animation_mode='ACTIONS',
                              export_force_sampling=True, export_frame_step=1, export_anim_slide_to_zero=True,
                              export_def_bones=False, export_reset_pose_bones=True, export_optimize_animation_size=False,
                              export_materials='NONE', export_morph=False)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import glb_yon
    glb_yon.cevir(GLB)   # iskeletin TAMAMI kökten +Z'ye döner (oyundaki bedenler gibi); yoksa diz ve gövde eğimi ters
    print("GLB", GLB, os.path.getsize(GLB))


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    want = [x for x in a if not x.startswith("--")]
    names = want[0].split(",") if want else list(CLIPS) + list(EL)
    tgt = load_rig()
    res = {}
    for nm in names:
        if nm in EL:
            res[nm] = el_klip(tgt, nm, EL[nm])
            continue
        rec, t0, t1, kind, opt = CLIPS[nm]
        res[nm] = retarget(tgt, nm, rec, t0, t1, kind, opt)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "loco.blend"))
    if "--render" in a:
        for nm in names:
            tgt.animation_data.action = bpy.data.actions[nm]
            render(tgt, nm, res[nm][0])
    if "--export" in a:
        export(tgt)
    for nm in names:
        print("OZET %s kare %d hiz %.2f" % (nm, res[nm][0], res[nm][1]))


if __name__ == "__main__":
    main()
