"""Jubi v7 - OYUNCUNUN GONDERDIGI 3B MODELDEN (Desktop/Juubi-test.glb) BIREBIR: govde, kafa, agiz, dikenler, kollar ve on kuyruk
o modelin kendi geometrisi (dort yandan olculup bizim eksenlere oturtuldu, 1 birim = 1 m, olcek 172). Bizim yaptigimiz:
- iskelet o modelin kol / omuz / kafa / cene / kuyruk eksenlerine oturtuldu (kuyruk kemikleri olculen kuyruk orta cizgilerinde),
- agirliklar (govde kemiklerine uzakliktan, kuyruklar kendi orta cizgisinden), aksiyonlar jubi.py'nin ayni hattindan,
- boya: oyuncunun paleti (kodlar.png) ile 2-3 tonlu anime boyasi; modelin kendi rengi yalniz bolge (kemik / goz / agiz ici / ten)
  ve isik tonu ayirmak icin okunur.
Calistir: blender -b -t 4 --python plan/blender/assets/jubi_ref.py -- build   |   ... -- render views   (jubi.py render'i)
"""
import os, sys, math, json
import bpy, bmesh
import numpy as np
from mathutils import Vector as _MV
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jubi as J
V = J.V
G = J.G
SG = J.SG

REF_GLB = r"C:/Users/serpe/Desktop/Juubi-test.glb"
S = 172.0

# --- iskelet: referans modelin dik izdusumlerinden (_tmp/juubi_test/orto.jpg) okunan eklemler
J.SH = (11.0, 21.0, 11.0)
J.EL = (21.0, 24.0, 14.0)
J.WR = (28.0, 25.5, 2.8)
J.KN = (31.0, 25.5, 1.2)
J.HIP_J = (8.0, -4.0, 7.0)
J.KNEE = (11.0, -7.0, 4.0)
J.ANK = (11.0, -9.0, 1.5)
J.TOE = (11.0, -7.0, 0.5)
J.MOUTH_Z0 = 7.5
J.MOUTH_W = 5.0
J.MOUTH_H = 3.2
J.EYE_Z = 13.85                     # modeldeki goz cukurunun merkezi (olculdu: x -0.45, y 34.3, z 13.85)
J.EYE_W = 2.0
J.EYE_H = 1.45
J.EYE_UV = 4.3


def finger_pts(sx, i):
    wr, kn, fwd, side = J.hand_frame(sx)
    ox = (-1.9, -0.65, 0.65, 1.9)[i]
    spl = math.radians((-16, -5, 5, 16)[i])
    d = (fwd * math.cos(spl) + side * math.sin(spl)).normalized()
    ln = (0.85, 1.0, 1.0, 0.8)[i]
    base = kn + side * ox + V(0, 0, 0.3)
    j1 = base + d * 3.0 * ln + V(0, 0, -0.5)
    j2 = j1 + d * 2.6 * ln + V(0, 0, -0.4)
    return base, j1, j2, d


J.finger_pts = finger_pts


def olcu_kuyruk():
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jubi_kuyruk.json"), encoding="utf8"))
    return [[V(*q) for q in t["pts"]] for t in d["tails"]], [sum(t["r"][q] for t in d["tails"]) / 10 for q in range(25)]


J._olcu_kuyruk = olcu_kuyruk
TAIL_R = [t["r"] for t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jubi_kuyruk.json"), encoding="utf8"))["tails"]]


def rig_def():
    Vv = J.V
    B = [("root", Vv(0, 0, 0), Vv(0, 4, 0), None),
         ("hips", Vv(0, -12, 4.5), Vv(0, -4, 8), "root"),
         ("spine_01", Vv(0, -4, 8), Vv(0, 2, 11), "hips"),
         ("spine_02", Vv(0, 2, 11), Vv(0, 8, 11.5), "spine_01"),
         ("chest", Vv(0, 8, 11.5), Vv(0, 15, 11.5), "spine_02"),
         ("neck_01", Vv(0, 15, 11.5), Vv(0, 20, 11.5), "chest"),
         ("head", Vv(0, 21, 11), Vv(0, 21, 22), "neck_01"),
         ("jaw", Vv(0, 21, 6.0), Vv(0, 32, 2.5), "head"),
         ("mouth", Vv(0, 30.0, 7.5), Vv(0, 34.0, 7.5), "head"),
         ("head_top", Vv(0, 16, 30), Vv(0, 16, 32), "head"),
         ("belly", Vv(0, 6, 4), Vv(0, 12, 1.5), "spine_01")]
    for s, sx in (("R", 1), ("L", -1)):
        def X(v):
            return Vv(v[0] * sx, v[1], v[2])
        B += [("clavicle." + s, X((3, 17, 11.5)), X(J.SH), "chest"),
              ("upper_arm." + s, X(J.SH), X(J.EL), "clavicle." + s),
              ("forearm." + s, X(J.EL), X(J.WR), "upper_arm." + s),
              ("hand." + s, X(J.WR), X(J.KN), "forearm." + s)]
        for i in range(4):
            base, j1, j2, d = finger_pts(sx, i)
            B += [("finger%d_1.%s" % (i + 1, s), base, j1, "hand." + s),
                  ("finger%d_2.%s" % (i + 1, s), j1, j2, "finger%d_1.%s" % (i + 1, s))]
        wr, kn, fwd, side = J.hand_frame(sx)
        t0 = wr - side * 1.6 + fwd * 1.2 + Vv(0, 0, -0.6)
        t1 = t0 - side * 1.6 + fwd * 1.8 + Vv(0, 0, -0.6)
        t2 = t1 - side * 0.8 + fwd * 1.8 + Vv(0, 0, -0.4)
        B += [("thumb_1." + s, t0, t1, "hand." + s), ("thumb_2." + s, t1, t2, "thumb_1." + s)]
        B += [("thigh." + s, X(J.HIP_J), X(J.KNEE), "hips"),
              ("shin." + s, X(J.KNEE), X(J.ANK), "thigh." + s),
              ("foot." + s, X(J.ANK), X(J.TOE), "shin." + s)]
    for i, t in enumerate(J.TAILS):
        c = J.Curve(J.tail_ctrl(i))
        prev = "hips"
        for k in range(J.N_TAIL):
            nm = "tail_%s_%02d" % (t, k + 1)
            B.append((nm, c.at(c.L * k / J.N_TAIL), c.at(c.L * (k + 1) / J.N_TAIL), prev)); prev = nm
    return B


J.rig_def = rig_def


# ------------------------------------------------------------------ referans modeli al, renkten bolge / ton oku
def load_ref(gcol):
    bpy.ops.import_scene.gltf(filepath=REF_GLB)
    o = [x for x in bpy.context.scene.objects if x.type == 'MESH'][0]
    me = o.data
    me.transform(o.matrix_world); o.matrix_world.identity(); o.parent = None
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    co = np.stack([-co[:, 0] * S, -co[:, 1] * S - 1.0, (co[:, 2] + 0.217) * S], 1)
    me.vertices.foreach_set("co", co.ravel())
    # renk: tabandaki doku, kose basina ortalama
    img = None
    for n in me.materials[0].node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and img is None:
            lk = [l for l in n.outputs["Color"].links]
            if lk:
                img = n.image
    if img is None:
        img = [n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'][0]
    W, H = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[..., :3]
    uv = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    lv = np.zeros(len(me.loops), dtype=np.int64); me.loops.foreach_get("vertex_index", lv)
    xi = np.clip((uv[:, 0] % 1.0) * W, 0, W - 1).astype(int); yi = np.clip((uv[:, 1] % 1.0) * H, 0, H - 1).astype(int)
    lc = px[yi, xi]
    nv = len(me.vertices)
    acc = np.zeros((nv, 3)); cnt = np.zeros(nv)
    np.add.at(acc, lv, lc); np.add.at(cnt, lv, 1)
    col = acc / np.maximum(cnt, 1)[:, None]
    # komsu ortalamasi ile doku benegini sil (bolge buyuk lekeleri kalir)
    ed = np.zeros(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    deg = np.zeros(nv); np.add.at(deg, ed[:, 0], 1); np.add.at(deg, ed[:, 1], 1)
    for _ in range(10):
        s_ = np.zeros((nv, 3)); np.add.at(s_, ed[:, 0], col[ed[:, 1]]); np.add.at(s_, ed[:, 1], col[ed[:, 0]])
        col = 0.4 * col + 0.6 * s_ / np.maximum(deg, 1)[:, None]
    at = me.color_attributes.new("refc", 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set("color", np.concatenate([col, np.ones((nv, 1))], 1).astype(np.float32).ravel())
    for m in list(me.materials):
        pass
    me.materials.clear()
    for c in o.users_collection:
        c.objects.unlink(o)
    gcol.objects.link(o)
    o.name = "Jubi_body"; me.name = "Jubi_body"
    nt = len(me.polygons)
    vgh = o.vertex_groups.new(name="_kafa")
    kafa = (co[:, 1] > 14.0) & (np.abs(co[:, 0]) < 14.0) & (co[:, 2] < 20.0)
    vgh.add([int(i) for i in np.where(~kafa)[0]], 1.0, 'REPLACE')        # agirlik 1 = inceltilebilir; kafa 0.15 = korunur
    vgh.add([int(i) for i in np.where(kafa)[0]], 0.15, 'REPLACE')
    md = o.modifiers.new("dec", 'DECIMATE'); md.ratio = 105000.0 / max(nt, 1)
    md.vertex_group = "_kafa"; md.vertex_group_factor = 1.0
    G.apply_mods(o)
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.validate()
    nv2 = len(me.vertices)
    c2 = np.zeros(nv2 * 4, dtype=np.float32); me.color_attributes["refc"].data.foreach_get("color", c2); c2 = c2.reshape(-1, 4)[:, :3]
    l2 = c2 @ np.array([0.3, 0.59, 0.11]); s2 = (c2.max(1) - c2.min(1)) / np.maximum(c2.max(1), 1e-4)
    deri = ~((s2 < 0.16) & (l2 > np.percentile(l2, 50)))
    vs = o.vertex_groups.new(name="_deri"); vs.add([int(i) for i in np.where(deri)[0]], 1.0, 'REPLACE')
    o.vertex_groups.remove(o.vertex_groups["_deri"])
    if "_kafa" in o.vertex_groups:
        o.vertex_groups.remove(o.vertex_groups["_kafa"])
    for p in me.polygons:
        p.use_smooth = True
    print("JR ref tris", len(me.polygons), "img", W, H)
    return o


def classify(o):
    me = o.data
    nv = len(me.vertices)
    col = np.zeros(nv * 4, dtype=np.float32); me.color_attributes["refc"].data.foreach_get("color", col); col = col.reshape(-1, 4)[:, :3]
    mx = col.max(1); mn = col.min(1)
    lum = col @ np.array([0.3, 0.59, 0.11])
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    redness = col[:, 0] - 0.5 * (col[:, 1] + col[:, 2])
    co = np.zeros(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    print("JR lum pct", np.percentile(lum, [5, 25, 50, 75, 95]).round(3), "sat pct", np.percentile(sat, [5, 50, 95]).round(3),
          "red pct", np.percentile(redness, [50, 95, 99.5]).round(3))
    bone = (sat < np.percentile(sat, 9)) & (lum > np.percentile(lum, 55))
    red = redness > max(0.12, np.percentile(redness, 99.3))
    return co, lum, bone, red


# ------------------------------------------------------------------ agirliklar
def seg_d(P, a, b):
    a = np.array(a[:]); b = np.array(b[:]); ab = b - a
    t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def weights(o, arm, bdef, co):
    nv = len(co)
    # kuyruk orta cizgileri (yogun)
    samp, tid, sv, rad = [], [], [], []
    for i, t in enumerate(J.TAILS):
        c = J.Curve(J.tail_ctrl(i))
        for k in range(301):
            s = c.L * k / 300
            p = c.at(s); samp.append(p[:]); tid.append(i); sv.append(s)
            rr = TAIL_R[i]; f = s / c.L * (len(rr) - 1); a = int(min(len(rr) - 2, f)); u = f - a
            rad.append(rr[a] * (1 - u) + rr[a + 1] * u)
    samp = np.array(samp); tid = np.array(tid); sv = np.array(sv); rad = np.array(rad)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(samp))
    for k, q in enumerate(samp):
        kd.insert(q, k)
    kd.balance()
    dt = np.zeros(len(co)); ix = np.zeros(len(co), dtype=np.int64)
    for k, q in enumerate(co):
        _, j, d_ = kd.find(q)
        dt[k] = d_; ix[k] = j
    ti, si, ri = tid[ix], sv[ix], rad[ix]
    Ls = np.array([J.Curve(J.tail_ctrl(i)).L for i in range(10)])
    body_bones = [b for b in bdef if not b[0].startswith("tail_") and b[0] not in ("root", "mouth", "head_top")]
    D = np.stack([seg_d(co, b[1], b[2]) for b in body_bones], 1)
    dmin_b = D.min(1)
    # kuyruk mu: kuyruk cizgisine kendi yaricapi kadar yakin ve govde kemiklerinden belirgin uzak
    is_tail = (dt < ri * 1.45 + 0.4) & (si > 2.0) & (dt < dmin_b * 0.85 + 1.0)
    is_tail &= ~((si < 14.0) & (co[:, 2] < 8.0))          # kuyruk koklerinin altindaki sagri yere basan govdedir
    print("JR govde y<-4:", int(((~is_tail) & (co[:, 1] < -4)).sum()))
    vg = {b[0]: o.vertex_groups.new(name=b[0]) for b in bdef}
    names = [b[0] for b in body_bones]
    W_ = np.exp(-(D - dmin_b[:, None]) / 1.4)
    W_[(D - dmin_b[:, None]) > 4.5] = 0
    top = np.argsort(-W_, 1)[:, :3]
    # cene: agiz cizgisinin (z ~7.5) alti, kafanin onu
    jaw_f = np.clip((7.2 - co[:, 2]) / 1.5, 0, 1) * np.clip((co[:, 1] - 22.0) / 3.0, 0, 1) * np.clip((10.5 - np.abs(co[:, 0])) / 2.0, 0, 1)
    seg_n = J.N_TAIL
    for v in range(nv):
        acc = {}
        if is_tail[v]:
            i = ti[v]; s = si[v]; seg = Ls[i] / seg_n
            f = s / seg - 0.5; k0 = int(math.floor(f)); tt = f - k0
            hipw = max(0.0, min(1.0, (7.0 - s) / 5.0)) * 0.8
            for k, w in ((k0, 1 - tt), (k0 + 1, tt)):
                k = max(0, min(seg_n - 1, k))
                nm = "tail_%s_%02d" % (J.TAILS[i], k + 1)
                acc[nm] = acc.get(nm, 0) + w * (1 - hipw)
            if hipw > 0:
                acc["hips"] = acc.get("hips", 0) + hipw
        else:
            ws = W_[v, top[v]]; s_ = ws.sum()
            for j, w in zip(top[v], ws):
                if w / s_ > 0.02:
                    acc[names[j]] = acc.get(names[j], 0) + w / s_
            rump = min(1.0, max(0.0, (6.0 - co[v, 1]) / 5.0)) * min(1.0, max(0.0, (7.0 - co[v, 2]) / 3.0)) * (1.0 if co[v, 1] > -16 else 0.0)           # sagri (arka kutle) kalcaya baglidir
            if rump > 0:
                s0 = sum(acc.values())
                acc = {k: w * (1 - rump * 0.85) / s0 for k, w in acc.items()}
                acc["hips"] = acc.get("hips", 0) + rump * 0.85
            if jaw_f[v] > 0 and acc.get("head", 0) + acc.get("neck_01", 0) + acc.get("jaw", 0) > 0.3:
                hsum = acc.pop("head", 0) + acc.pop("jaw", 0)
                acc["jaw"] = hsum * jaw_f[v]; acc["head"] = hsum * (1 - jaw_f[v])
        s_ = sum(acc.values())
        for b, w in sorted(acc.items(), key=lambda x: -x[1])[:4]:
            if w / s_ > 0.01:
                vg[b].add([v], w / s_, 'REPLACE')
    md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    o.parent = arm
    print("JR tail verts", int(is_tail.sum()), "/", nv)
    return is_tail


# ------------------------------------------------------------------ govde / kuyruk ayir, boya
def split_tails(o, is_tail):
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    tf = [f for f in bm.faces if sum(is_tail[v.index] for v in f.verts) >= 2]
    tail_me = me.copy(); tail = bpy.data.objects.new("Jubi_tails", tail_me)
    for c in o.users_collection:
        c.objects.link(tail)
    tail.parent = o.parent
    tail.modifiers.new("Armature", 'ARMATURE').object = o.parent
    keep_t = set(f.index for f in tf)
    bmesh.ops.delete(bm, geom=tf, context='FACES')
    bm.to_mesh(me); bm.free()
    bt = bmesh.new(); bt.from_mesh(tail_me); bt.faces.ensure_lookup_table()
    bmesh.ops.delete(bt, geom=[f for f in bt.faces if f.index not in keep_t], context='FACES')
    bt.to_mesh(tail_me); bt.free()
    return tail


def paint(o, name, tail_mode):
    me = o.data
    nv = len(me.vertices)
    col = np.zeros(nv * 4, dtype=np.float32); me.color_attributes["refc"].data.foreach_get("color", col); col = col.reshape(-1, 4)[:, :3]
    lum = col @ np.array([0.3, 0.59, 0.11])
    mx = col.max(1); mn = col.min(1); sat = (mx - mn) / np.maximum(mx, 1e-4)
    redness = col[:, 0] - 0.5 * (col[:, 1] + col[:, 2])
    co = np.zeros(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    out = np.zeros((nv, 3))
    base, lite, dark, line = (J.C_TAIL, tuple(min(1, c * 1.1) for c in J.C_TAIL), tuple(c * 0.8 for c in J.C_TAIL), J.C_LINE) if tail_mode else \
        (J.C_SKIN, J.C_SKIN_L, J.C_SKIN_D, J.C_LINE)
    # TEMIZ ANIME BOYA: duz ana renk; yalniz derin oyuklar (kas arasi, goz / agiz cevresi) koyu ton + ince cizgi.
    # golge-isik tonunu oyun / render isigi verir (modelin dokusundaki lekeler alinmaz: camur gibi gorunuyordu)
    ed = np.zeros(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    deg = np.zeros(nv); np.add.at(deg, ed[:, 0], 1); np.add.at(deg, ed[:, 1], 1)
    sm = lum.copy()
    for _ in range(25):
        s_ = np.zeros(nv); np.add.at(s_, ed[:, 0], sm[ed[:, 1]]); np.add.at(s_, ed[:, 1], sm[ed[:, 0]])
        sm = 0.3 * sm + 0.7 * s_ / np.maximum(deg, 1)
    cav = sm - lum * 0 
    nrm = np.zeros(nv * 3); me.vertices.foreach_get("normal", nrm); nrm = nrm.reshape(-1, 3)
    lap = np.zeros((nv, 3)); np.add.at(lap, ed[:, 0], co[ed[:, 1]]); np.add.at(lap, ed[:, 1], co[ed[:, 0]])
    lap = lap / np.maximum(deg, 1)[:, None] - co
    cav = (lap * nrm).sum(1)                       # + : iceri gocuk (kivrim / kas arasi)
    for _ in range(12):
        s_ = np.zeros(nv); np.add.at(s_, ed[:, 0], cav[ed[:, 1]]); np.add.at(s_, ed[:, 1], cav[ed[:, 0]])
        cav = 0.5 * cav + 0.5 * s_ / np.maximum(deg, 1)
    c85, c96 = np.percentile(cav, [88, 97.0])
    out[:] = base                                  # duz temiz ton; golge-isik oyun isigindan (lekeli girinti boyasi camur yapiyordu)
    if not tail_mode:
        bone = (sat < 0.16) & (lum > np.percentile(lum, 50))
        out[bone] = np.where((sm[bone] > np.percentile(sm[bone], 15))[:, None], np.array(J.C_BONE), np.array(J.C_BONE_D))
        hd = (np.abs(co[:, 0]) < 10) & (co[:, 1] > 22)
        print("JR redness kafa pct", np.percentile(redness[hd], [50, 90, 97, 99]).round(3))
        red = hd & (redness > max(0.12, np.percentile(redness[hd], 96.5)))
        eye = red & (co[:, 2] > 12.0) & (co[:, 2] < 17.5) & (np.abs(co[:, 0]) < 4.0)
        mouth = red & (co[:, 2] <= 11.5) & (co[:, 2] > 3.0) & (np.abs(co[:, 0]) < 7.0) & (co[:, 1] > 25.0)
        agiz = (co[:, 1] > 25.0) & (np.abs(co[:, 0]) < 6.5) & (co[:, 2] > 3.0) & (co[:, 2] < 11.0)
        dis = agiz & bone
        # agiz ici = ayni (x, z) hucresinde on yuzeyin (dudak / dis) en az 1.3 m gerisinde kalan yuzey
        gx = np.floor(co[:, 0] / 0.8).astype(int); gzz = np.floor(co[:, 2] / 0.8).astype(int)
        key = gx * 1000 + gzz
        fy = {}
        for k_, y_ in zip(key[agiz], co[agiz, 1]):
            if y_ > fy.get(k_, -1e9):
                fy[k_] = y_
        geri = np.array([(co[i, 1] < fy.get(key[i], 1e9) - 2.2) for i in range(nv)])
        ic = agiz & ~bone & geri & (co[:, 2] > 4.8) & (np.abs(co[:, 0]) < 5.5)
        out[ic] = J.C_MOUTH
        out[dis] = J.C_BONE
        print("JR boya kemik", int(bone.sum()), "goz", int(eye.sum()), "agiz", int(mouth.sum()))
    # KESKIN BOLGELER: her yuz kendi duz malzemesinde (ten / kemik / agiz ici); kose rengi dokuya pisirilmez (bulaniklik yapiyordu)
    cls = np.zeros(nv, dtype=np.int64)
    if not tail_mode:
        cls[bone & ((co[:, 2] > 14.5) | (np.abs(co[:, 0]) > 17.0))] = 1        # kemik: tepe dikenleri + pençeler; yuzdeki benekler degil
        cls[ic] = 2
        cls[dis] = 2                                    # modelin pürüzlü disleri agiz icine karisir; yerine keskin dis sirasi (teeth())
    mats = [G.mat_flat("M_" + name + "_ten", J.C_TAIL if tail_mode else J.C_SKIN, 0.9)]
    if not tail_mode:
        mats += [G.mat_flat("M_jubi_kemik", J.C_BONE, 0.6), G.mat_flat("M_jubi_agiz_ici", J.C_MOUTH, 1.0)]
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    pv = np.zeros(len(me.polygons) * 3, dtype=np.int64); me.polygons.foreach_get("vertices", pv); pv = pv.reshape(-1, 3)
    c3 = cls[pv]
    fi = np.where((c3 == 2).sum(1) >= 2, 2, np.where((c3 == 1).sum(1) >= 2, 1, 0))
    me.polygons.foreach_set("material_index", fi.astype(np.int32))
    for nm_ in [a.name for a in me.color_attributes]:
        try:
            me.color_attributes.remove(me.color_attributes[nm_])
        except Exception:
            pass
    print("JR malzeme", name, np.bincount(fi, minlength=3))


def teeth(gcol, body):
    """keskin dis siralari: modeldeki agiz acikliginin ust / alt kenari boyunca, yuzeyden isinla bulunur"""
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    mat = G.mat_flat("M_jubi_dis", J.C_BONE, 0.5)
    out = []
    for nm, n_, sgn, bone_, ln0 in (("Jubi_teeth_up", 11, 1, "head", 2.3), ("Jubi_teeth_lo", 10, -1, "jaw", 1.9)):
        bm = bmesh.new()
        for i in range(n_):
            u = -0.86 + 1.72 * (i + 0.5) / n_
            x = u * (J.MOUTH_W + 0.3)
            hz = J.MOUTH_H * math.sqrt(max(0.05, 1 - u * u)) * 0.92
            z = J.MOUTH_Z0 + sgn * hz
            h = bvh.ray_cast(V(x, 90, z), V(0, -1, 0), 120)
            y = (h[0].y if h[0] else 32.0) - 0.7
            e = abs(u)
            ln = ln0 * (1.0 - 0.45 * e * e)
            wd = 0.62 * (1.0 - 0.3 * e)
            root = V(x, y, z + sgn * 0.5)
            tip = V(x * 0.96, y - 0.5, z - sgn * ln)
            o = G.tube("_t", [root, root.lerp(tip, 0.5), tip], [(wd, wd * 0.55), (wd * 0.6, wd * 0.35), (0.03, 0.03)], ref=V(1, 0, 0), ring=10, sub=2, col=gcol)
            bm.from_mesh(o.data); bpy.data.objects.remove(o)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(nm, me); gcol.objects.link(ob)
        me.materials.append(mat)
        for p_ in me.polygons:
            p_.use_smooth = True
        out.append((ob, bone_))
    return out


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = J.FPS
    for d in (J.TMP, J.OUT_GLB, J.REN, os.path.join(J.TMP, "tex")):
        os.makedirs(d, exist_ok=True)
    gcol = bpy.data.collections.new("jubi"); sc.collection.children.link(gcol)
    bdef = rig_def()
    body = load_ref(gcol)
    arm = G.build_armature(bdef, gcol)
    arm.name = "Jubi_rig"; arm.data.name = "Jubi_rig"
    co = np.zeros(len(body.data.vertices) * 3); body.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    is_tail = weights(body, arm, bdef, co)
    tails = split_tails(body, is_tail)
    paint(body, "jubi_body", False)
    paint(tails, "jubi_tail", True)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(body.data.vertices))
    for v in body.data.vertices:
        kd.insert(v.co, v.index)
    kd.balance()
    gname = {g.index: g.name for g in body.vertex_groups}
    for fo, spec in J.build_face_parts(gcol, body) + teeth(gcol, body):
        # yuz parcasi: en yakin yuz koselerinin agirliklarini alir (yuzle birlikte oynar, icine gomulmez)
        vgs = {}
        for v in fo.data.vertices:
            acc = {}
            for co_, idx, d_ in kd.find_n(v.co, 6):
                w0 = 1.0 / (0.2 + d_)
                for g in body.data.vertices[idx].groups:
                    acc[gname[g.group]] = acc.get(gname[g.group], 0) + g.weight * w0
            if spec == "jaw" or (fo.name == "Jubi_mouth" and v.co.z < J.MOUTH_Z0):
                acc = {"jaw": 1.0} if spec == "jaw" else acc
            sm = sum(acc.values()) or 1.0
            for b, w in sorted(acc.items(), key=lambda x: -x[1])[:4]:
                if b not in vgs:
                    vgs[b] = fo.vertex_groups.new(name=b)
                vgs[b].add([v.index], w / sm, 'REPLACE')
        fo.modifiers.new("Armature", 'ARMATURE').object = arm
        fo.parent = arm
    # karnin yere en yakin arka kismi kalcaya tam bagli (yere basma hesabi bunu arar)
    gh = body.vertex_groups["hips"]
    low = [v for v in body.data.vertices if -10.0 < v.co.y < 6.0 and abs(v.co.x) < 9.0]
    zl = min(v.co.z for v in low)
    for v in low:
        if v.co.z < zl + 1.5:
            for g in list(v.groups):
                body.vertex_groups[g.group].remove([v.index])
            gh.add([v.index], 1.0, 'REPLACE')
    _ys = [v.co.y for v in body.data.vertices]
    # yere basan arka-karin: J.compute_contacts y < -4 ister; bu govde karni uzerinde yatar (temas y -8..6). Gecici kaydirma ile ayni hesap.
    sh = 10.0
    for v in body.data.vertices:
        v.co.y -= sh
    far = [v.index for v in body.data.vertices if v.co.y < -26.0]
    for i in far:
        body.data.vertices[i].co.z += 100.0
    J.compute_contacts(body)
    for i in far:
        body.data.vertices[i].co.z -= 100.0
    for v in body.data.vertices:
        v.co.y += sh
    J.REAR_PTS[:] = [p + J.V(0, sh, 0) for p in J.REAR_PTS]
    J.REAR_PC = J.REAR_PC + J.V(0, sh, 0)
    J.REAR_LEV = abs(J.SH[1] - J.REAR_PC.y)
    J.BODY_LOW[:] = [(p + J.V(0, sh, 0), b, r) for p, b, r in J.BODY_LOW]
    J.BODY_GUARD[:] = [(p + J.V(0, sh, 0), b) for p, b in J.BODY_GUARD]
    print("JR rear", J.REAR_PC, len(J.REAR_PTS), "lev", J.REAR_LEV)
    rep = {}
    if os.environ.get('JB_STOP') != 'noanim':
        rep = J.make_actions(arm, bdef)
    J.export(gcol)
    bpy.ops.wm.save_as_mainfile(filepath=J.BLEND)
    tris = {o.name: len(o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    info = {"version": "v7_ref", "source": "oyuncunun gonderdigi model (Juubi-test.glb), olcek %.0f" % S, "tris": tris,
            "total_tris": sum(tris.values()), "actions": J.ACT_INFO, "anim_report": rep,
            "height_head_top_m": round(max(v.co.z for v in body.data.vertices if v.co.y > 4 and abs(v.co.x) < 12), 2),
            "bones": [b[0] for b in bdef]}
    ip = os.path.join(J.OUT_GLB, "jubi_info.json")
    if os.path.exists(ip):
        old = json.load(open(ip, encoding="utf8"))
        if "forms" in old:
            info["forms"] = old["forms"]
    json.dump(info, open(ip, "w", encoding="utf8"), indent=1, ensure_ascii=False)
    import shutil
    shutil.copyfile(J.GLB, os.path.join(J.OUT_GLB, "jubi_form1.glb"))
    print("JB_OK", J.GLB, tris)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build"]
    if argv[0] == "build":
        build()
    else:
        J.render(argv[1] if len(argv) > 1 else None)
