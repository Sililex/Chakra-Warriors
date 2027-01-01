"""KUMOGAKURE köy dokusu (2026-12-16): plan (godot/data/world/kumo_plan.json, _tmp/kumo_plan/plan2.py) -> kaya iğneleri,
orta kayalar, köprü kaya ayakları, fon iğneleri, kapı sırtı, duvar merdivenleri, tepe korkulukları.
Kaynak: refs/kumo/Kumogakure.png, kumogakure_koyler.png, _tmp/plan_ref/kumo.jpg: açık gri-bej tabakalı iğneler, dikey çatlak
olukları, tepede yapılar; iğneler arası köprü; yüzlerde oyma merdiven (05_KUMO.md §3 "iğne yüzü dış merdiven, korkuluklu").
İğne tepesi PLANIN kenar şeklidir (evler o şekle göre dizildi): tepe kenarında gürültü yok, aşağı indikçe tabaka / çatlak /
yumru artar ve duvar genişler (FL). Çarpışma = görünen şeklin kendisi (-col); merdiven yürüyüşü düz rampa (-colonly).
Koordinat: Godot (x, y, z) = Blender (x, -y, z). Kullanım: blender -b --python kumo_town.py -- <core|homes|rocks|ridge|paths>
paths ayrıca godot/data/world/kumo_geo.json yazar (köprü uçları ve merdiven ağızları gerçek kaya yüzeyinden).
"""
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
import asset_kit as K
import big_kit as BK
import _kiri_kit as KK
import _kumo_kit as U

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
P = json.load(open(os.path.join(ROOT, "godot", "data", "world", "kumo_plan.json"), encoding="utf-8"))
PART = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "core"
N = P["needles"]
NA = P["na"]
FL = P["fl"]
FIXED = {"raikage", "center", "market", "academy", "hospital", "thunder", "grave"}
BYID = {n["id"]: n for n in N}


def rad(n, a):
    t = (a % (2 * math.pi)) / (2 * math.pi) * NA
    i = int(t) % NA
    f = t - int(t)
    return n["r"] * (n["sh"][i] * (1 - f) + n["sh"][(i + 1) % NA] * f)


def bl(x, z, y=0.0):
    return Vector((x, -z, y))


def sstep(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ kaya kütlesi (anime: iri düz yüzeyler, dikey koyu çatlak çizgileri)
def column(parent, name, cx, cz, H, rfun, seed, p, segs=56, peak=False, flare=0.15, step=6.0, bottom=-12.0, pexp=0.72):
    """Tek kaya kütlesi. peak=False: tepe düz ve kenarı tam rfun (plan şekli; evler buna göre dizildi), aşağı doğru az
    genişler. peak=True: koni gibi daralır, sivri ama yuvarlak uçlu tepe. Yatay tabaka yığını YOK (kütük görüntüsü veriyordu);
    biçim büyük ölçekli gürültü + boyu boyunca süren çatlak olukları (oluk yüzleri koyu taş -> animedeki dikey koyu çizgiler)."""
    rnd = random.Random(seed)
    cracks = 6 + int(rfun(0.0) / 10)
    cr = [rnd.uniform(0, 2 * math.pi) for _ in range(cracks)]
    cw = [rnd.uniform(0.025, 0.06) for _ in range(cracks)]
    cd = [rnd.uniform(0.07, 0.15) for _ in range(cracks)]
    ctop = [rnd.uniform(0.35, 1.0) * H for _ in range(cracks)]   # çatlak yukarıda nerede biter
    lean = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * (H * 0.03 if peak else 0.0)

    def prof(y):
        t = max(0.0, (y - bottom) / (H - bottom))
        if peak:
            return max(0.04, (1.0 - t) ** pexp)
        sh = 1.0
        if y > H - 3.0:   # aşınmış yuvarlak plato omzu (kesik kütük kenarı değil)
            u = (y - (H - 3.0)) / 3.0
            sh = 0.97 + 0.03 * math.sqrt(max(0.0, 1.0 - u * u))
        return (1.0 + flare * max(0.0, H - y) / H) * sh

    def wgt(y):
        return 1.0 if peak else sstep(H - 1.5, H - 26.0, y)

    def cross(y):
        w = wgt(y)
        pr = prof(y)
        t = max(0.0, y / H)
        off = lean * (t ** 1.5)
        pts = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            n1 = noise.noise(Vector((ca * 0.9 + seed, sa * 0.9, y * 0.010)))      # iri kütle
            n2 = noise.noise(Vector((ca * 2.4, sa * 2.4 + seed, y * 0.022)))      # boğum
            n3 = noise.noise(Vector((ca * 7.0, sa * 7.0, seed * 0.3 + y * 0.004)))  # dikey sırt
            f = 1.0 + w * (0.20 * n1 + 0.09 * n2 + 0.05 * n3)
            for a_c, w_c, d_c, yt in zip(cr, cw, cd, ctop):
                if y > yt and not (not peak and y > H - 8.0):
                    continue
                if not peak and y > H - 8.0:
                    continue
                da = (a - a_c + math.pi) % (2 * math.pi) - math.pi
                f -= w * d_c * math.exp(-(da / w_c) ** 2)
            r = rfun(a) * pr * max(0.55, f)
            pts.append(Vector((cx + off.x + r * ca, -(cz + off.y + r * sa), y)))
        return pts

    bm = bmesh.new()
    ys = []
    y = bottom
    while y < H - 0.01:
        ys.append(y)
        y += step * rnd.uniform(0.8, 1.25) * (0.5 if (not peak and y > H - 10) or (peak and y > H * 0.85) else 1.0)
    if not peak:
        ys = [q for q in ys if q < H - 3.0] + [H - 3.0, H - 2.0, H - 1.2, H - 0.5, H]
    else:
        ys.append(H)
    rings = [[bm.verts.new(q) for q in cross(yy)] for yy in ys]
    for i in range(len(rings) - 1):
        a_, b_ = rings[i], rings[i + 1]
        for s_ in range(segs):
            bm.faces.new([a_[s_], a_[(s_ + 1) % segs], b_[(s_ + 1) % segs], b_[s_]])
    top = rings[-1]
    c = sum((v.co for v in top), Vector()) / len(top)
    if peak:
        ap = bm.verts.new(c + Vector((0, 0, max(1.5, rfun(0.0) * 0.08))))
        for s_ in range(segs):
            bm.faces.new([top[s_], top[(s_ + 1) % segs], ap])
    else:
        c = Vector((cx, -cz, H))
        inner = [bm.verts.new(Vector((c.x + (v.co.x - c.x) * 0.985, c.y + (v.co.y - c.y) * 0.985, H + 0.12))) for v in top]
        ctr = bm.verts.new((c.x, c.y, H + 0.12))
        for s_ in range(segs):
            bm.faces.new([top[s_], top[(s_ + 1) % segs], inner[(s_ + 1) % segs], inner[s_]])
            bm.faces.new([inner[s_], inner[(s_ + 1) % segs], ctr])
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        cm = f.calc_center_median()
        if f.normal.z > 0.8:
            f.material_index = 3 if (not peak and cm.z > H - 0.6) else 1   # yerleşim tepesi: döşeme taşı
            continue
        a = math.atan2(-cm.y - cz, cm.x - cx)
        inc = any(abs((a - a_c + math.pi) % (2 * math.pi) - math.pi) < w_c * 1.1 and cm.z < yt for a_c, w_c, yt in zip(cr, cw, ctop))
        f.material_index = 2 if inc else 0
    uvl = bm.loops.layers.uv.new("UVMap")
    ravg = rfun(0.0)
    for f in bm.faces:
        cm = f.calc_center_median()
        # malzeme 7 kez döşenir: UV 1 = ~21 m kaya (doku çatlakları kaya ölçeğinde, kabuk deseni değil)
        if f.material_index == 3:
            for l in f.loops:
                l[uvl].uv = (l.vert.co.x / 12.0, l.vert.co.y / 12.0)
            continue
        if abs(f.normal.z) > 0.8:
            for l in f.loops:
                l[uvl].uv = (l.vert.co.x / 110.0, l.vert.co.y / 110.0)
            continue
        a0 = math.atan2(cm.y + cz, cm.x - cx)
        for l in f.loops:
            a = math.atan2(l.vert.co.y + cz, l.vert.co.x - cx)
            da = (a - a0 + math.pi) % (2 * math.pi) - math.pi
            l[uvl].uv = ((a0 + da) * ravg / 150.0, l.vert.co.z / 150.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mm in (p["krock"], p["krock_lt"], p["krock_dk"], p["pave"]):
        me.materials.append(mm)
    o = bpy.data.objects.new(name + "-col", me)
    K._link(o, parent)
    return o


def town_needle(parent, n, seed, p):
    return column(parent, "needle_" + n["id"], n["x"], n["z"], float(n["h"]), lambda a, n=n: rad(n, a) * 1.0, seed, p,
                  segs=64, peak=False, flare=FL)


def build_needles(parent, p, ids, crests=True):
    out = {}
    for i, n in enumerate(N):
        if n["id"] in ids:
            out[n["id"]] = town_needle(parent, n, 101 + i * 7, p)
            if crests and "crest" in n:
                cx, cz, rb, rise = n["crest"][:4]
                rr = random.Random(700 + i)
                k = [rr.uniform(0, 6.28) for _ in range(2)]
                column(parent, "crest_" + n["id"], cx, cz, float(n["h"]) + rise,
                       lambda a, rb=rb, k=k: rb * (1.0 + 0.16 * math.sin(a * 2 + k[0]) + 0.08 * math.sin(a * 3 + k[1])),
                       700 + i, p, segs=48, peak=True, step=5.0, bottom=float(n["h"]) - 60.0, pexp=0.55)
    return out


def bare_rock(parent, name, x, z, H, r, seed, p, segs=40, step=7.0, flat=0.0):
    if flat:
        return column(parent, name, x, z, H, lambda a: r, seed, p, segs=16, peak=False, flare=0.4, step=step)
    rr = random.Random(seed)
    k = [rr.uniform(0, 6.28) for _ in range(3)]
    return column(parent, name, x, z, H, lambda a: r * (1.0 + 0.12 * math.sin(a * 2 + k[0]) + 0.08 * math.sin(a * 3 + k[1])),
                  seed, p, segs=segs, peak=True, step=step)


# ------------------------------------------------------------------ kapı sırtı: vadi tabanından pazara çıkan kaya sırtı, üstünde yol
def ridge(parent, p):
    g0, g1 = P["gate"]["from"], P["gate"]["to"]
    A = Vector((g0[0], g0[1])); B = Vector((g1[0], g1[1]))
    ya, yb = float(g0[2]), float(g1[2])
    d = (B - A)
    L = d.length
    t_ = d.normalized()
    side = Vector((-t_.y, t_.x))
    bm = bmesh.new()
    rows = []
    steps = int(L / 3.0)
    for i in range(-3, steps + 4):   # iki uçta biraz taşar (yere / pazara gömülür)
        s = i / steps
        P2 = A + d * s
        yt = ya + (yb - ya) * max(0.0, min(1.0, s))
        if i < 0:
            yt = ya - 0.6 * (-i)
        prof = []
        dep = yt + 12.0
        # sol yamaç (aşağıdan yukarı) - yol - sağ yamaç (yukarıdan aşağı)
        for side_k in (-1, 1):
            seq = []
            KN = 18
            for k in range(KN + 1):
                dd = dep * (1 - k / float(KN))       # yol yüzeyinin altındaki derinlik
                # tabakalı yamaç: her ~7 m'de bir raf (tabaka sınırı), aşağı doğru genişler (~55°)
                strat = math.floor(dd / 7.0) * 1.6 + (dd % 7.0) * 0.55
                hw = 9.0 + 0.45 * dd + strat
                lump = noise.noise(Vector((P2.x * 0.018, P2.y * 0.018, dd * 0.02 + side_k * 3.0)))
                fine = noise.noise(Vector((P2.x * 0.09, P2.y * 0.09, dd * 0.11 + side_k * 7.0)))
                seq.append((side_k * (hw * (1.0 + 0.28 * lump) + 1.2 * fine), -dd))
            seq.append((side_k * 8.8, 1.0))
            seq.append((side_k * 7.4, 0.9))
            seq.append((side_k * 7.0, 0.05))
            prof.append(seq if side_k < 0 else seq[::-1])
        pr = prof[0] + prof[1]
        rows.append([bm.verts.new((P2.x + side.x * u, -(P2.y + side.y * u), yt + v)) for (u, v) in pr])
    nv = len(rows[0])
    for i in range(len(rows) - 1):
        for k in range(nv - 1):
            bm.faces.new([rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        cm = f.calc_center_median()
        if f.normal.z > 0.85 and abs((Vector((cm.x, -cm.y)) - A).dot(side)) < 7.2:
            f.material_index = 1                       # yol taşı
        elif f.normal.z > 0.82:
            f.material_index = 3 if noise.noise(cm * 0.03) > 0.35 else 2
        else:
            band = noise.noise(Vector((0.0, cm.z * 0.05, 4.1)))
            f.material_index = 4 if band > 0.45 else 0
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            co = l.vert.co
            along = (Vector((co.x, -co.y)) - A).dot(t_)
            if f.material_index == 1:
                l[uvl].uv = (co.x / 4.0, co.y / 4.0)
            else:
                l[uvl].uv = (along / 150.0, co.z / 150.0)   # iğnelerle aynı ölçek
    me = bpy.data.meshes.new("ridge"); bm.to_mesh(me); bm.free()
    for mm in (p["krock"], p["pave"], p["krock_lt"], p["grass_k"], p["krock_dk"]):
        me.materials.append(mm)
    o = bpy.data.objects.new("gate_ridge-col", me)
    K._link(o, parent)
    # yol kenarı korkuluk + taş fener kaideleri
    G = BK.Geo(parent)
    for side_k in (-1, 1):
        pts = []
        for i in range(0, steps + 1, 2):
            s = i / steps
            P2 = A + d * s + side * side_k * 7.6
            pts.append(Vector((P2.x, -P2.y, ya + (yb - ya) * s + 1.0)))
        U.rail_line(G, p["iron"], pts, h=1.05, step=2.4)
        U.col_path(parent, "ridge_rail_%d" % (side_k + 1), [q + Vector((0, 0, 0)) for q in pts], h=1.1)
    G.flush()
    return o


# ------------------------------------------------------------------ yollar: duvar merdivenleri + tepe korkulukları + köprü uçları
def ray_wall(bvh, cx, cz, a, y, rmax):
    """iğne ekseninden a yönünde, y yüksekliğinde dış yüzey yarıçapı (dışarıdan içeri ışın)."""
    o = bl(cx + math.cos(a) * rmax, cz + math.sin(a) * rmax, y)
    dirv = (bl(cx, cz, y) - o).normalized()
    hit = bvh.ray_cast(o, dirv, rmax * 1.2)
    if hit[0] is None:
        return None
    return (Vector((hit[0].x, hit[0].y)) - Vector((cx, -cz))).length


def paths(parent, p, nobj):
    geo = {"links": [], "ws": []}
    bvhs = {}
    dg = bpy.context.evaluated_depsgraph_get()
    for nid, o in nobj.items():
        bvhs[nid] = BVHTree.FromObject(o, dg)
    G = BK.Geo(parent)
    heads = {n["id"]: [] for n in N}   # tepe ağızları (korkuluk boşluğu): (açı, yarı genişlik m)
    for wi, w in enumerate(P["ws"]):
        n = BYID[w["n"]]
        bvh = bvhs[n["id"]]
        dr = w["dir"]
        y0, y1 = float(w["y0"]), float(w["y1"])
        # 2026-12-21: tepe kenarindaki kaya (yuvarlak kret / yumru) planli tepe yuksekliginden yuksek olabilir: cikis agzinda
        # asagi isinla gercek kaya tepesi olculur, merdiven oraya kadar cikar (yoksa son basamak kenara dayanir)
        ytop = y1
        for da in (-0.06, -0.03, 0.0, 0.03, 0.06):
            for dr_ in (-1.5, -0.5, 0.5):
                aa = float(w["a1"]) + da
                q = bl(n["x"] + math.cos(aa) * (rad(n, aa) + dr_), n["z"] + math.sin(aa) * (rad(n, aa) + dr_), n["h"] + 15)
                hit = bvh.ray_cast(q, Vector((0, 0, -1)), 30)
                if hit[0] is not None and hit[0].z < n["h"] + 3:
                    ytop = max(ytop, hit[0].z)
        y1 = ytop + 0.05
        rise = y1 - y0
        W = float(w["w"])
        a = w["a0"]
        rw0 = ray_wall(bvh, n["x"], n["z"], a, y0 + 0.5, n["r"] * 3) or rad(n, a) * 1.2
        # alt sahanlık (köprü buraya oturur): 6 m yay
        land_da = 6.0 / (rw0 + W / 2)
        ramp_l, ramp_r = [], []
        pts_rail = []
        k = 0
        sa = a - dr * land_da / 2
        while True:
            yy = y0
            r = ray_wall(bvh, n["x"], n["z"], sa, yy + 0.5, n["r"] * 3) or rw0
            ca, sn = math.cos(sa), math.sin(sa)
            inn = bl(n["x"] + ca * (r - 0.8), n["z"] + sn * (r - 0.8), yy)
            out = bl(n["x"] + ca * (r + W), n["z"] + sn * (r + W), yy)
            ramp_l.append(inn); ramp_r.append(out)
            if k % 2 == 0 and dr * (sa - a) > 2.4 / (r + W):   # 2026-12-21: koprunun geldigi agiz acik (korkuluk agzi kapatiyordu)
                pts_rail.append(bl(n["x"] + ca * (r + W - 0.2), n["z"] + sn * (r + W - 0.2), yy))
            k += 1
            if dr * (sa - (a + dr * land_da / 2)) >= 0:
                break
            sa += dr * 0.5 / (r + W / 2)
        # sahanlık kutuları
        mid_r = rw0
        G.box(p["carved"], (bl(n["x"] + math.cos(a) * (mid_r + W / 2 - 0.4), n["z"] + math.sin(a) * (mid_r + W / 2 - 0.4), y0 - 0.45)),
              (W + 0.8, 6.4, 0.9), rot=(0, 0, -a))
        land_pt = (n["x"] + math.cos(a) * (mid_r + W - 0.1), y0, n["z"] + math.sin(a) * (mid_r + W - 0.1))   # 2026-12-21: kopru sahanligin dis kenarinda, tam sahanlik yuksekliginde biter (geo linkte w0/w1: o ucta uzatma yok). Eskiden 1.5 m uzatma 2.1 m binip kapi cercevesiyle donusu kapatiyor, egimli koprude ucu 0.6 m alcakta kaliyordu
        # basamaklar: rıht 0.3, basamak 0.48
        RISE, RUN = 0.3, 0.48
        nst = int(math.ceil(rise / RISE))
        sa += dr * RUN / (rw0 + W / 2)   # 2026-12-21: ilk basamak sahanligin son noktasiyla ayni aciya dusuyordu: yurume yuzeyinde 0.3 m dik duvar
        for s in range(1, nst + 1):
            yy = y0 + min(rise, s * RISE)
            # 2026-12-21: kaya tepeye dogru disa genisler; yalniz basamak hizasini olcmek ust basamaklarda omuz / bas hizasindaki
            # kayayi yola tasiyordu (oyuncu tepeye 0.7 m kala kenara takiliyordu). Bas yuksekligine kadar en genis yer alinir.
            rs = [ray_wall(bvh, n["x"], n["z"], sa, yy + hh, n["r"] * 3) for hh in (0.3, 1.0, 1.7, 2.4) if yy + hh < n["h"] - 0.15]
            rs = [v for v in rs if v is not None]
            r = max(rs) if rs else r   # tepe hizasinda olcu yok: bir onceki basamagin yaricapi (planli yaricap kayanin icine kacirir)
            ca, sn = math.cos(sa), math.sin(sa)
            cen = bl(n["x"] + ca * (r + W / 2 - 0.4), n["z"] + sn * (r + W / 2 - 0.4), yy - 0.45)
            G.box(p["carved"], cen, (W + 0.8, RUN + 0.06, 0.9), rot=(0, 0, -sa))
            if s % 7 == 0:   # alttan taşıyan konsol (kayaya saplanmış payanda)
                top = bl(n["x"] + ca * (r + W - 0.3), n["z"] + sn * (r + W - 0.3), yy - 0.9)
                foot = bl(n["x"] + ca * (r - 0.2), n["z"] + sn * (r - 0.2), yy - 3.6)
                G.seg_box(p["carved"], top, foot, 0.5, 0.6, up=Vector((0, 0, 1)).cross(top - foot) if False else (0, 0, 1))
            inn = bl(n["x"] + ca * (r - 0.8), n["z"] + sn * (r - 0.8), yy)
            out = bl(n["x"] + ca * (r + W), n["z"] + sn * (r + W), yy)
            ramp_l.append(inn); ramp_r.append(out)
            if s % 4 == 0 or s == nst:
                pts_rail.append(bl(n["x"] + ca * (r + W - 0.2), n["z"] + sn * (r + W - 0.2), yy))
            if s < nst:
                sa += dr * RUN / (r + W / 2)
        # tepeye çıkış: son basamaktan kenarın üstüne düz sahanlık (kreti örter, meydana iner)
        a1 = sa
        ca, sn = math.cos(a1), math.sin(a1)
        yt = y0 + min(rise, nst * RISE)
        G.box(p["carved"], bl(n["x"] + ca * (r - 2.05), n["z"] + sn * (r - 2.05), yt - 0.45), (W + 0.8, 3.1, 0.9), rot=(0, 0, -a1 + math.pi / 2))
        bm = bmesh.new()
        tt = Vector((-sn, -ca, 0)) * (W / 2 + 0.4)   # Blender'da teğet (bl: z -> -y)
        ks = []
        for rr_ in (r - 3.6, r - 0.5):   # yalniz ic kenardan meydana (merdivenin ustune tasarsa alt basamaklara tavan olur)
            c0 = bl(n["x"] + ca * rr_, n["z"] + sn * rr_, yt + 0.02)
            ks.append((c0 - tt, c0 + tt))
        v = [bm.verts.new(q) for q in (ks[0][0], ks[0][1], ks[1][1], ks[1][0])]
        v2 = [bm.verts.new(q.co - Vector((0, 0, 0.8))) for q in v]
        bm.faces.new(v); bm.faces.new(list(reversed(v2)))
        for i in range(4):
            bm.faces.new([v[i], v2[i], v2[(i + 1) % 4], v[(i + 1) % 4]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new("ws%d_exit" % wi); bm.to_mesh(me); bm.free()
        K._link(bpy.data.objects.new("ws%d_exit-colonly" % wi, me), parent)
        heads[n["id"]].append((a1, 5.0))
        U.rail_line(G, p["iron"], pts_rail, h=1.05, step=2.0)
        U.col_path(parent, "ws%d_rail" % wi, pts_rail, h=1.1)
        # yürüme rampası (görünmez, düz): basamak burunları hizasında
        bm = bmesh.new()
        vl = [bm.verts.new(q + Vector((0, 0, 0.02))) for q in ramp_l]
        vr = [bm.verts.new(q + Vector((0, 0, 0.02))) for q in ramp_r]
        vl2 = [bm.verts.new(q - Vector((0, 0, 0.6))) for q in ramp_l]
        vr2 = [bm.verts.new(q - Vector((0, 0, 0.6))) for q in ramp_r]
        for i in range(len(vl) - 1):
            bm.faces.new([vl[i], vr[i], vr[i + 1], vl[i + 1]])
            bm.faces.new([vl2[i + 1], vr2[i + 1], vr2[i], vl2[i]])
            bm.faces.new([vr[i], vr2[i], vr2[i + 1], vr[i + 1]])
        # 2026-12-21: yuz sirasi donus yonune (dr) gore el degistiriyordu: saat yonundeki merdivenlerde ust yuz asagi bakiyor,
        # tek yuzlu carpismada oyuncu rampanin icine dusup alt yuzde yuruyor, basamak / kenarlara takiliyordu. Ust yuz yukari cevrilir.
        bm.faces.ensure_lookup_table()
        if bm.faces[0].normal_update() is None and bm.faces[0].normal.z < 0:
            bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
        me = bpy.data.meshes.new("ws%d_ramp" % wi); bm.to_mesh(me); bm.free()
        K._link(bpy.data.objects.new("ws%d_ramp-colonly" % wi, me), parent)
        geo["ws"].append({"n": n["id"], "land": land_pt, "a1": a1,
                          "top": [n["x"] + math.cos(a1) * rad(n, a1) * 0.9, y1, n["z"] + math.sin(a1) * rad(n, a1) * 0.9]})
    # köprü uçları
    for L in P["links"]:
        p0, p1 = list(L["p0"]), list(L["p1"])
        if "ws" in L:
            lp = list(geo["ws"][L["ws"]]["land"])
            lp[1] += 0.15   # 2026-12-21: kopru gugertesinin ucu sahanliktan 0.13 m alcakta kaliyordu (oyuncu kapsulu esigi duvar sayiyordu); uc sahanligin 2 cm ustunde
            if L.get("ws_on") == L["b"]:
                p1 = list(lp)
            else:
                p0 = list(lp)
        w0 = "ws" in L and L.get("ws_on") != L["b"]
        kk = L["k"]
        if kk == "rope" and abs(p1[1] - p0[1]) > 0.2 * math.hypot(p1[0] - p0[0], p1[2] - p0[2]):
            kk = "rope_egim"   # 2026-12-21: yokuşlu halat köprü az sehimli model (normal sehim ucu 40°+ dikleştiriyordu)
        geo["links"].append({"a": L["a"], "b": L["b"], "k": kk, "p0": p0, "p1": p1, "pier": L["pier"], "w0": w0, "w1": "ws" in L and not w0})
        for nid, q in ((L["a"], p0), (L["b"], p1)):
            n = BYID[nid]
            if abs(q[1] - n["h"]) < 0.5:
                heads[nid].append((math.atan2(q[2] - n["z"], q[0] - n["x"]), 4.0))
    g1 = P["gate"]["to"]
    M = BYID["market"]
    heads["market"].append((math.atan2(g1[1] - M["z"], g1[0] - M["x"]), 10.0))
    # tepe kenarı korkuluğu (ağızlar boş): kenardan 0.7 m içeride
    for n in N:
        segs = []
        cur = []
        M2 = 160
        for i in range(M2 + 1):
            a = 2 * math.pi * i / M2
            r = rad(n, a) - 0.7
            gapd = min([abs(math.atan2(math.sin(a - ha), math.cos(a - ha))) * r - hw for (ha, hw) in heads[n["id"]]] + [99])
            if gapd < 0:
                if len(cur) > 1:
                    segs.append(cur)
                cur = []
                continue
            cur.append(bl(n["x"] + math.cos(a) * r, n["z"] + math.sin(a) * r, n["h"] + 0.1))
        if len(cur) > 1:
            segs.append(cur)
        for j, sg in enumerate(segs):
            U.rail_line(G, p["iron"], sg, h=1.0, step=2.2)
            U.col_path(parent, "rim_%s_%d" % (n["id"], j), sg, h=1.05)
    G.flush()
    with open(os.path.join(ROOT, "godot", "data", "world", "kumo_geo.json"), "w", encoding="utf-8") as f:
        json.dump(geo, f, ensure_ascii=False)
    print("KUMO_GEO", len(geo["links"]), "köprü", len(geo["ws"]), "merdiven")


# ------------------------------------------------------------------ ana
K.reset()
p = U.pal()
NAME = "kumo_town_" + PART
root = K.root(NAME)
if PART == "core":
    build_needles(root, p, FIXED)
elif PART == "homes":
    build_needles(root, p, {n["id"] for n in N if n["id"] not in FIXED})
elif PART == "rocks":
    for i, (x, z, r) in enumerate(P["rock"]):
        rr = random.Random(500 + i)
        bare_rock(root, "rock%02d" % i, x, z, rr.uniform(150, 330), r, 500 + i, p)
    for i, (x, z, r, h) in enumerate(P["spire"]):
        bare_rock(root, "spire%02d" % i, x, z, h, r * 1.6, 900 + i, p, segs=28, step=12.0)
    for i, L in enumerate(P["links"]):   # uzun köprülerin ortasına kaya ayağı (güverte altında 1.4 m)
        if not L["pier"]:
            continue
        x = (L["p0"][0] + L["p1"][0]) / 2
        z = (L["p0"][2] + L["p1"][2]) / 2
        y = (L["p0"][1] + L["p1"][1]) / 2 - 1.6
        bare_rock(root, "pier%02d" % i, x, z, y, 6.0, 1300 + i, p, step=6.0, flat=1.0)
elif PART == "ridge":
    ridge(root, p)
elif PART == "paths":
    hid = bpy.data.collections.new("_needles_ref")
    bpy.context.scene.collection.children.link(hid)
    ref = bpy.data.objects.new("_ref", None)
    hid.objects.link(ref)
    nobj = build_needles(ref, p, {w["n"] for w in P["ws"]}, crests=False)
    paths(root, p, nobj)
    for o in list(nobj.values()):
        o.hide_render = True
U.finish(root, NAME, None, view=(30, 35))
