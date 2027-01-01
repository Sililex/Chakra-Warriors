"""Kumogakure asset seti ortak parçaları (asset_kit / big_kit / _prop_anim / _pass_helpers / _kiri_kit üstüne;
onların imzalarını DEĞİŞTİRMEZ).

Kaynak (refs/kumo/): Kumogakure.png + kumogakure_koyler.png (genel görünüm), Raikages_Office_Outside.png +
kumo_tower.jpg (Raikage ofis kuşağı, 雷 amblemi), Raikages_Office_Inside.png (yuvarlak cam duvar), Kumo_Infinite_Tsukuyomi.png
(gövdede ızgara pencere kuşakları). Ortak tasarım:
- Kaya iğneleri: sivri koni, açık gri-bej, dikey çatlak / çizgi, yer yer yeşil leke; bulut iğnelerin belinde.
- Yapılar: yukarı doğru dışa açılan (kupa) silindir gövde, dikey nervür / derz, düz yuvarlak teras + ince metal korkuluk,
  üst üste binmiş kademeler. Renk: plan (DUNYA_PLANI §5) beyaz sıva + mavi bant; pirinç çember (cw02 cities2 "pirinç çember").
- Raikage binası: iğneyi saran mavi nervürlü soğan gövde, sarı bantlar, ızgara pencere kuşakları, altta sarı korkuluklu ofis
  kuşağı ve 雷 amblemi, asılı beyaz flamalar; tepede ağaç halkası + kaya zirvesi + anten kulesi.
"""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
import asset_kit as K
import big_kit as BK
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK

N = KK.N
FONT = r"C:\Windows\Fonts\YuGothB.ttc"


def pal():
    p = KK.pal()
    t = KK._tex_or_flat
    p["white"] = t("M_kumo_plaster", "M_plaster_white", (0.92, 0.92, 0.91), (1.0, 1.0, 1.0), tile=3.0)
    p["white_dk"] = t("M_kumo_plaster_shade", "M_plaster_white", (0.78, 0.80, 0.82), (0.84, 0.87, 0.90), tile=3.0)
    p["blue"] = K.mat("M_kumo_blue", (0.22, 0.38, 0.66), rough=0.7)
    p["blue_dk"] = K.mat("M_kumo_blue_dark", (0.14, 0.24, 0.44), rough=0.7)
    p["brass"] = K.mat("M_brass", (0.80, 0.64, 0.28), rough=0.4, metal=0.6)
    p["gold"] = K.mat("M_raikage_yellow", (0.90, 0.75, 0.20), rough=0.55, metal=0.15)
    p["shell"] = K.mat("M_raikage_shell", (0.42, 0.52, 0.66), rough=0.45, metal=0.15)
    p["shell_rib"] = K.mat("M_raikage_rib", (0.24, 0.30, 0.42), rough=0.5, metal=0.15)
    p["krock"] = t("M_kumo_rock", "flora_rock_streak", (0.70, 0.65, 0.57), (1.0, 0.93, 0.80), tile=7.0)
    p["krock_lt"] = t("M_kumo_rock_light", "flora_rock_streak", (0.80, 0.80, 0.78), (1.0, 1.0, 0.98), tile=7.0)
    p["krock_dk"] = t("M_kumo_rock_dark", "flora_rock_streak", (0.50, 0.46, 0.40), (0.72, 0.66, 0.56), tile=7.0)
    p["carved"] = t("M_kumo_carved", "M_stone", (0.74, 0.71, 0.66), (1.0, 0.97, 0.92), tile=2.4)
    p["pave"] = t("M_kumo_paving", "ground_paving", (0.72, 0.72, 0.70), (0.98, 0.98, 0.98), tile=3.0)
    p["frame_lt"] = K.mat("M_kumo_window_frame", (0.82, 0.90, 0.86), rough=0.6)
    p["glass_k"] = K.mat("M_kumo_glass", (0.30, 0.44, 0.55), rough=0.15)
    p["scorch"] = K.mat("M_scorch", (0.09, 0.08, 0.08), rough=1.0)
    p["scorch_edge"] = K.mat("M_scorch_edge", (0.32, 0.25, 0.19), rough=1.0)
    p["grass_k"] = K.mat("M_kumo_grass_patch", (0.40, 0.52, 0.28), rough=0.95)
    p["leather"] = K.mat("M_leather", (0.42, 0.26, 0.16), rough=0.8)
    p["twig"] = K.mat("M_twig", (0.42, 0.33, 0.22), rough=1.0)
    p["insul"] = K.mat("M_ceramic_insulator", (0.90, 0.88, 0.82), rough=0.3)
    p["black"] = K.mat("M_ink_black", (0.08, 0.08, 0.09), rough=0.7)
    p["white_flat"] = K.mat("M_kumo_white_flat", (0.94, 0.94, 0.92), rough=0.6)
    p["lamp"] = K.mat("M_emissive_cool", (0.95, 0.97, 1.0), emit=(0.85, 0.92, 1.0))
    return p


# ------------------------------------------------------------------ çarpışma kabukları (-colonly)
def _solid_from_rings(bm, rings, closed=True):
    n = len(rings)
    m = len(rings[0])
    for i in range(n if closed else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(m):
            l = (k + 1) % m
            try:
                bm.faces.new([a[k], a[l], b[l], b[k]])
            except ValueError:
                pass


def col_arc(parent, name, cx, cy, r, z, a0, a1, h=1.1, t=0.12, seg_len=1.0):
    """Yay boyunca ince dik katı (yuvarlak korkuluk / parapet çarpışması), -colonly."""
    n = max(2, int(abs(a1 - a0) * r / seg_len))
    bm = bmesh.new()
    prof = [(r - t / 2, z), (r + t / 2, z), (r + t / 2, z + h), (r - t / 2, z + h)]
    rings = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new((cx + rr * ca, cy + rr * sa, zz)) for rr, zz in prof])
    for i in range(n):
        A_, B_ = rings[i], rings[i + 1]
        for k in range(4):
            l = (k + 1) % 4
            bm.faces.new([A_[k], A_[l], B_[l], B_[k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name + "-colonly", me)
    return K._link(o, parent)


def col_path(parent, name, pts, h=1.1, t=0.1):
    """Kırık çizgi boyunca ince dik katı, -colonly (PH.rail_col ile aynı, tek nesne)."""
    PH.rail_col(parent, name, pts, h=h, t=t)


# ------------------------------------------------------------------ korkuluk (tek mesh: dikme + üst + orta boru)
def rail_arc(G, m, cx, cy, r, z, a0, a1, h=1.1, step=1.5, r_top=0.04, r_post=0.035, mids=(0.55,), segs=6):
    n = max(2, int(abs(a1 - a0) * r / 1.0))
    pts = [Vector((cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n), z)) for i in range(n + 1)]
    G.tube(m, [p + Vector((0, 0, h)) for p in pts], r_top, segs=segs)
    for mh in mids:
        G.tube(m, [p + Vector((0, 0, mh)) for p in pts], r_top * 0.75, segs=segs)
    npo = max(1, int(round(abs(a1 - a0) * r / step)))
    for i in range(npo + 1):
        a = a0 + (a1 - a0) * i / npo
        G.cyl(m, (cx + r * math.cos(a), cy + r * math.sin(a), z + h / 2), r_post, h, segs=6, smooth=False)


def rail_line(G, m, pts, h=1.1, step=1.5, r_top=0.04, r_post=0.035, mids=(0.55,), segs=6, end_posts=True):
    pts = [Vector(p) for p in pts]
    G.tube(m, [p + Vector((0, 0, h)) for p in pts], r_top, segs=segs)
    for mh in mids:
        G.tube(m, [p + Vector((0, 0, mh)) for p in pts], r_top * 0.75, segs=segs)
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        L = (b - a).length
        npo = max(1, int(round(L / step)))
        for j in range(npo + (1 if (i == len(pts) - 2 and end_posts) else 0)):
            if j == 0 and i == 0 and not end_posts:
                continue
            q = a.lerp(b, j / npo)
            G.cyl(m, (q.x, q.y, q.z + h / 2), r_post, h, segs=6, smooth=False)


# ------------------------------------------------------------------ kaya kütleleri
def crag(parent, name, outline, z_top, z_bot, seed, pal_, taper=0.82, levels=6, jag=0.35, top_mat="krock_lt",
         side_mat="krock", top_noise=0.0, col=True, flat_top=True, recede=None):
    """Düzensiz kaya kütlesi: XY çokgen taban çizgisi (saat yönü tersine) z_top'ta tam, aşağı doğru taper oranına
    daralır, kenarlar gürültüyle girintili. Üstü düz (yürünür) ya da hafif dalgalı. recede(pt, z)->kayma vektörü (ops.)."""
    rnd = random.Random(seed)
    P = [Vector((x, y, 0)) for x, y in outline]
    c = sum(P, Vector()) / len(P)
    bm = bmesh.new()
    rings = []
    for li in range(levels + 1):
        u = li / levels
        z = z_top + (z_bot - z_top) * u
        sc = 1.0 + (taper - 1.0) * u ** 1.3
        ring = []
        for k, p in enumerate(P):
            d = p - c
            nn = noise.noise(Vector((p.x * 0.31, p.y * 0.31, z * 0.23 + seed)))
            j = 1.0 + (jag * nn if li > 0 else 0.0) * (0.4 + 0.6 * u) / max(d.length, 1.0) * 3.0
            q = c + d * sc * j
            if recede is not None:
                q = q + recede(p, z)
            ring.append(bm.verts.new((q.x, q.y, z)))
        rings.append(ring)
    m = len(P)
    for i in range(levels):
        a, b = rings[i], rings[i + 1]
        for k in range(m):
            l = (k + 1) % m
            bm.faces.new([a[k], b[k], b[l], a[l]])
    # üst: merkez yelpaze (düz)
    ct = bm.verts.new((c.x, c.y, z_top + top_noise))
    for k in range(m):
        l = (k + 1) % m
        bm.faces.new([rings[0][k], rings[0][l], ct])
    cb = bm.verts.new((c.x, c.y, z_bot))
    for k in range(m):
        l = (k + 1) % m
        bm.faces.new([rings[-1][l], rings[-1][k], cb])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = 1 if f.normal.z > 0.6 else 0
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(pal_[side_mat]); me.materials.append(pal_[top_mat])
    o = bpy.data.objects.new(name + ("-col" if col else ""), me)
    return K._link(o, parent)


def blob_outline(cx, cy, rx, ry, n, seed, amp=0.18):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        f = 1.0 + amp * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, seed * 0.77)))
        out.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    return out


def kneedle(parent, name, H, r0, r1, seed, pal_, segs=40, layer=(3.0, 7.0), bottom=-6.0, top_flat=0.0,
            waist=None, lean=(0.0, 0.0), cracks=9, crack_depth=0.10, apex=None):
    """Kumo kaya iğnesi: tabandan tepeye içbükey daralan koni, yatay tabakalar (katman sınırında hafif raf), tüm boyda
    süren dikey çatlak olukları, waist=(z, yarı genişlik, derinlik) bel daralması (bulut kuşağı). top_flat>0: düz tepe
    yarıçapı (yürünür). Üste bakan yüzler açık taş, yer yer yeşil leke. Tek mesh, kendi şekli çarpışma (-col).
    Döndürür: (nesne, tepe merkezi Vector, tepe kotu)."""
    rnd = random.Random(seed)
    cr = [rnd.uniform(0, 2 * math.pi) for _ in range(cracks)]
    cw = [rnd.uniform(0.05, 0.11) for _ in range(cracks)]
    cd = [crack_depth * rnd.uniform(0.6, 1.3) for _ in range(cracks)]

    def rad(z):
        t = max(0.0, min(1.0, (z - bottom) / (H - bottom)))
        r = r1 + (r0 - r1) * (1.0 - t) ** 1.45
        if waist:
            zc, wd, dp = waist
            r *= 1.0 - dp * math.exp(-((z - zc) / wd) ** 2)
        return r, t

    def cross(z, sc, ls):
        r, t = rad(z)
        cx = lean[0] * t ** 1.6 + r0 * 0.10 * noise.noise(Vector((z * 0.03, seed * 0.5, 1.0)))
        cy = lean[1] * t ** 1.6 + r0 * 0.10 * noise.noise(Vector((z * 0.03, seed * 0.5, 7.0)))
        pts = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            n1 = noise.noise(Vector((ca * 1.1, sa * 1.1, seed * 0.37 + z * 0.035)))
            n2 = noise.noise(Vector((ca * 3.3, sa * 3.3, ls * 0.71)))
            n3 = noise.noise(Vector((ca * 6.0, sa * 6.0, seed * 0.19 + z * 0.006)))     # dikey sırt / oluk (boy boyu)
            nb = noise.noise(Vector((ca * 2.0, sa * 2.0, seed * 0.5 + z * 0.09)))       # yumru (siluet)
            f = 1.0 + 0.38 * n1 + 0.16 * n3 + 0.10 * nb
            for a_c, w_c, d_c in zip(cr, cw, cd):
                da = (a - a_c + math.pi) % (2 * math.pi) - math.pi
                f -= d_c * math.exp(-(da / w_c) ** 2)
            pts.append(Vector((cx + r * sc * f * ca, cy + r * sc * f * sa, z)))
        return pts

    bm = bmesh.new()
    rings = []
    z = bottom
    prev = None
    while z < H - 0.01:
        h = rnd.uniform(*layer)
        z1 = min(H, z + h)
        if H - z1 < layer[0] * 0.5:
            z1 = H
        ls = rnd.uniform(0, 100)
        sc_b = 1.0 if prev is None else prev * rnd.uniform(0.99, 1.0)
        sc_t = rnd.uniform(1.0, 1.008)
        rings.append([bm.verts.new(p) for p in cross(z + 0.02, sc_b, ls)])
        rings.append([bm.verts.new(p) for p in cross((z + z1) / 2, (sc_b + sc_t) / 2, ls)])
        rings.append([bm.verts.new(p) for p in cross(z1, sc_t, ls)])
        prev = sc_t
        z = z1
    top = rings[-1]
    c = sum((v.co for v in top), Vector()) / len(top)
    if top_flat > 0:
        # tepe: dış halkayı düzle, merkeze doğru düz kapak
        for v in top:
            v.co.z = H
        inner = [bm.verts.new(c.lerp(v.co, 0.55) * 1.0 + Vector((0, 0, 0.0))) for v in top]
        for v in inner:
            v.co.z = H
        for s in range(segs):
            bm.faces.new([top[s], top[(s + 1) % segs], inner[(s + 1) % segs], inner[s]])
        ctr = bm.verts.new((c.x, c.y, H))
        for s in range(segs):
            bm.faces.new([inner[s], inner[(s + 1) % segs], ctr])
        topz = H
    else:
        ah = apex if apex is not None else max(2.0, rad(H)[0] * 1.4)
        ap = bm.verts.new(c + Vector((0, 0, ah)))
        for s in range(segs):
            bm.faces.new([top[s], top[(s + 1) % segs], ap])
        topz = ap.co.z
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for s in range(segs):
            bm.faces.new([a[s], a[(s + 1) % segs], b[(s + 1) % segs], b[s]])
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        cm = f.calc_center_median()
        if f.normal.z > 0.55:
            patch = noise.noise(cm * 0.25 + Vector((seed, 0, 0))) > 0.15
            f.material_index = 3 if (patch and cm.z < H - 2) else 1
        elif f.normal.z > 0.42:
            f.material_index = 1
        else:
            # tabaka bandı: bazı katmanlar koyu (tabakalı görünüm)
            band = noise.noise(Vector((0.0, cm.z * 0.11, seed * 1.3)))
            f.material_index = 2 if band > 0.5 else 0
    # silindirik UV: çevrede 12 m'de bir, dikeyde 45 m'de bir tekrar -> doku çizgileri dikey uzar (anime iğne çizgileri)
    uvl = bm.loops.layers.uv.new("UVMap")
    ravg = (r0 + r1) / 2
    for f in bm.faces:
        cm = f.calc_center_median()
        if abs(f.normal.z) > 0.8:
            for l in f.loops:
                l[uvl].uv = (l.vert.co.x / 12.0, l.vert.co.y / 12.0)
            continue
        a0 = math.atan2(cm.y, cm.x)
        for l in f.loops:
            a = math.atan2(l.vert.co.y, l.vert.co.x)
            da = (a - a0 + math.pi) % (2 * math.pi) - math.pi
            l[uvl].uv = ((a0 + da) * ravg / 12.0, l.vert.co.z / 45.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mm in (pal_["krock"], pal_["krock_lt"], pal_["krock_dk"], pal_["grass_k"]):
        me.materials.append(mm)
    o = bpy.data.objects.new(name + "-col", me)
    K._link(o, parent)
    return o, c, topz


def surface_hit(obj, origin, direction, dist=200.0):
    """obj yüzeyine ışın: (nokta, normal) ya da (None, None)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(obj, dg)
    mw = obj.matrix_world
    inv = mw.inverted()
    o = inv @ Vector(origin)
    d = (inv.to_3x3() @ Vector(direction)).normalized()
    hit = bvh.ray_cast(o, d, dist)
    if hit[0] is None:
        return None, None
    return mw @ hit[0], (mw.to_3x3() @ hit[1]).normalized()


# ------------------------------------------------------------------ yapı parçaları
def cup_body(G, pal_, cx, cy, r, z0, z1, flare=0.55, slab=0.3, ribs=None, rib_skip=None, band=True, a0=0.0, a1=2 * math.pi):
    """Kumo kupa gövdesi: dik silindir, üstte dışa açılan ağız (flare), ağızda düz teras döşemesi (yürünür, katı),
    dikey nervürler, mavi bant + pirinç çember. Döndürür: teras kotu."""
    fz = z1 - 0.9
    zt = z1 + slab
    prof = [(0.0, z0), (r * 0.985, z0), (r, z0 + 0.35), (r, fz), (r + flare, z1), (r + flare, zt), (0.0, zt)]
    G.lathe(pal_["white"], cx, cy, prof, segs=48, col=True)
    if band:
        G.ring_band(pal_["blue"], cx, cy, r, fz - 0.75, fz - 0.15, depth=0.06, segs=48)
        G.lathe(pal_["brass"], cx, cy, [(r + flare - 0.02, zt - 0.08), (r + flare + 0.05, zt - 0.08), (r + flare + 0.05, zt + 0.04),
                                        (r + flare - 0.02, zt + 0.04)], segs=48)
    G.ring_band(pal_["stone_dk"], cx, cy, r, z0, z0 + 0.35, depth=0.1, segs=48, col=True)
    n = ribs if ribs is not None else max(12, int(2 * math.pi * r / 1.25))
    for i in range(n):
        a = 2 * math.pi * i / n
        if rib_skip and rib_skip(a):
            continue
        ca, sa = math.cos(a), math.sin(a)
        out = Vector((ca, sa, 0)); tang = Vector((-sa, ca, 0))
        zt_r = fz - (0.8 if band else 0.0)
        G.obox(pal_["white_dk"], Vector((cx, cy, 0)) + out * (r + 0.04) + Vector((0, 0, (z0 + 0.35 + zt_r) / 2)), tang,
               Vector((0, 0, 1)), (0.16, zt_r - z0 - 0.35, 0.1))
        # ağız altında nervür ağıza doğru açılır
        p0 = Vector((cx, cy, 0)) + out * (r + 0.04) + Vector((0, 0, fz))
        p1 = Vector((cx, cy, 0)) + out * (r + flare + 0.02) + Vector((0, 0, z1 - 0.02))
        G.seg_box(pal_["white_dk"], p0, p1, 0.16, 0.08, up=out)
    return zt


def floor_bands(G, pal_, cx, cy, r, zs):
    for z in zs:
        G.ring_band(pal_["white_dk"], cx, cy, r, z - 0.1, z + 0.1, depth=0.08, segs=48)


def windows_ring(G, pal_, cx, cy, r, z, angles, w=1.0, h=1.15):
    for a in angles:
        G.curved_window(pal_["glass_k"], pal_["frame_lt"], cx, cy, r + 0.02, a, z, w, h)


def door_at(parent, pal_, name, cx, cy, r, a, z, w=1.1, h=2.2):
    """KK.door silindir duvarına (eşik + çerçeve + kanat). Kapı önü dış yön (cos a, sin a)."""
    x = cx + r * math.cos(a); y = cy + r * math.sin(a)
    return KK.door(parent, name, x, y, z, a + math.pi / 2, pal_, w=w, h=h, mat=pal_["blue_dk"])


def roof_kiosk(G, parent, pal_, cx, cy, z, door_a, r=0.95, h=2.45):
    """Çatı terasına çıkış köşkü (iç merdivenin başı): küçük silindir + kapı + mavi kubbe kapak."""
    G.cyl(pal_["white"], (cx, cy, z + h / 2), r, h, segs=20, col=True)
    G.lathe(pal_["blue"], cx, cy, [(0, z + h), (r + 0.18, z + h), (r + 0.18, z + h + 0.12), (r * 0.7, z + h + 0.5), (0, z + h + 0.62)], segs=20, col=True)
    door_at(parent, pal_, "kiosk_door_%d" % int(cx * 10 + cy), cx, cy, r, door_a, z, w=0.85, h=2.05)
    return z + h + 0.62


def kanji(parent, name, ch, center, size, depth, material, yaw=0.0, font=FONT):
    """Gerçek 3B kabartma karakter (font eğrisinden mesh, depth kalınlık). Ön yüz yaw=0'da -Y'ye bakar."""
    fnt = bpy.data.fonts.load(font, check_existing=True)
    cu = bpy.data.curves.new(name + "_txt", 'FONT')
    cu.body = ch; cu.font = fnt; cu.size = size; cu.extrude = depth / 2
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 3
    ob = bpy.data.objects.new(name + "_txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    me.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    me.transform(Matrix.Rotation(yaw, 4, 'Z'))
    me.transform(Matrix.Translation(Vector(center)))
    me.materials.clear(); me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    return K._link(o, parent)


def kumo_symbol(G, m, center, size, yaw=0.0, depth=0.08):
    """Kumogakure simgesi (bulut): taban çizgisi üstünde üç tümsek + alt çizgi; kabartma (düzlem -Y'ye bakar)."""
    R = Matrix.Rotation(yaw, 3, 'Z')
    c = Vector(center)
    def P(u, v):
        return c + R @ Vector((u * size, -depth / 2, v * size))
    for (u, v, rr) in ((-0.32, 0.05, 0.26), (0.0, 0.18, 0.34), (0.33, 0.04, 0.25)):
        G.cyl(m, P(u, v), rr * size, depth, segs=16, axis='Y', rot=(0, 0, yaw), smooth=False)
    G.obox(m, P(0, -0.12), R @ Vector((1, 0, 0)), Vector((0, 0, 1)), (0.95 * size, 0.18 * size, depth))
    G.obox(m, P(0, -0.38), R @ Vector((1, 0, 0)), Vector((0, 0, 1)), (1.05 * size, 0.09 * size, depth))


def streamer(an, parent, pal_, name, pole_base, pole_h, cloth_m, L=2.4, w=0.5, phase=0.0, yaw=0.0):
    """Rüzgâr flaması: dikme + tepede yatay kol + kola bağlı uzun bez (sheet, gecikmeli dalga)."""
    b = Vector(pole_base)
    PH.pipe(parent, name + "_pole", b, b + Vector((0, 0, pole_h)), 0.045, pal_["iron"], segs=8)
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    top = b + Vector((0, 0, pole_h - 0.08))
    PH.pipe(parent, name + "_arm", top, top + d * (w + 0.1), 0.02, pal_["iron"], segs=6)
    PH.pipe(parent, name + "_cap", b + Vector((0, 0, pole_h)), b + Vector((0, 0, pole_h + 0.12)), 0.07, pal_["brass"], segs=8)
    o = A.cloth(parent, name + "_cloth", w, L, 3, 8, [cloth_m], origin=(0, 0, 0), thick=0.01)
    # bez XZ düzleminde (x 0..w? merkezli) -> kola hizala
    o.location = top + d * (w / 2 + 0.05) - Vector((0, 0, 0.02))
    o.rotation_euler = (0, 0, yaw)
    bpy.context.view_layer.update()
    p0 = top + d * 0.05; p1 = top + d * (w + 0.05)
    an.sheet(name, o, p0, p1, L, cols=2, nseg=4, amp=11.0, k=1, lag=0.75, side=0.4)
    return o


def _cam_tall(sc, lo, hi, yaw_deg, pitch_deg, name="cam"):
    """Uzun nesne (yükseklik > 1,2 x en): 16:9 görüntüde dikey yarım açıyla (≈16°) sığdır."""
    c = (lo + hi) / 2
    ext = hi - lo
    cd = bpy.data.cameras.new(name); cd.lens = 35
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    r = max(ext.z * 0.5, max(ext.x, ext.y) * 0.9) + 1.5
    dist = r / math.tan(math.radians(15.5))
    yaw = math.radians(yaw_deg); pit = math.radians(pitch_deg)
    co.location = c + Vector((math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit))) * dist
    co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
    cd.clip_end = max(1000.0, dist * 4)
    sc.camera = co
    return co, c, dist


_cam_fit_kiri = K._cam


def _cam_auto(sc, lo, hi, yaw_deg, pitch_deg, name="cam"):
    ext = hi - lo
    if ext.z > 1.2 * max(ext.x, ext.y):
        return _cam_tall(sc, lo, hi, yaw_deg, pitch_deg, name)
    return _cam_fit_kiri(sc, lo, hi, yaw_deg, pitch_deg, name)


K._cam = _cam_auto


def finish(root, name, an=None, view=(35, 20), zoom=0.9, aim=None, ground=None, check_frames=(0, 60, 120, 180)):
    if ground is not None:
        orig = K._scene_for_render
        def _sc(r, orig=orig):
            out = orig(r)
            g = bpy.data.objects.get("_scale_ground")
            if g:
                g.location.z = ground
            for nm in ("_scale_body", "_scale_head"):
                o = bpy.data.objects.get(nm)
                if o:
                    o.location.z += 0.0
            return out
        K._scene_for_render = _sc
    KK.finish(root, name, an, check_frames=check_frames, view=view, zoom=zoom, aim=aim)


# ------------------------------------------------------------------ B-Ku1 silindir ev üreticisi
def _angdist(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)


def drum_house(G, root, an, pal_, cx, cy, r, z0, floors, FH=3.1, flare=0.75, door_a=-math.pi / 2, extra_doors=(),
               kiosk=True, rail=True, rail_skip=None, win_skip=(), name="d"):
    """Tek silindir gövde: kat bantları, kat başına pencereler, zemin kapısı (+ ek kapılar (açı, kot)), teras korkuluğu,
    çatı köşkü. Döndürür: teras kotu."""
    z1 = z0 + floors * FH
    doors = [(door_a, z0)] + list(extra_doors)
    nrib = max(12, int(2 * math.pi * r / 1.25))
    step = 2 * math.pi / nrib
    def rib_skip(a):
        return any(_angdist(a, da) < (0.95 / r) for da, dz in doors) or any(_angdist(a, s) < 0.7 / r for s in win_skip)
    zt = cup_body(G, pal_, cx, cy, r, z0, z1, flare=flare, ribs=nrib, rib_skip=rib_skip)
    floor_bands(G, pal_, cx, cy, r, [z0 + FH * i for i in range(1, floors)])
    for fl in range(floors):
        zf = z0 + FH * fl
        angs = []
        for i in range(nrib):
            a = step * (i + 0.5)
            if any(_angdist(a, da) < 1.3 / r and abs(dz - zf) < 1.0 for da, dz in doors):
                continue
            if any(_angdist(a, s) < 1.0 / r for s in win_skip):
                continue
            if i % 2 == fl % 2:
                angs.append(a)
        windows_ring(G, pal_, cx, cy, r, zf + 1.55, angs, w=0.85, h=1.1)
    for k, (da, dz) in enumerate(doors):
        door_at(root, pal_, "%s_door%d" % (name, k), cx, cy, r, da, dz)
    if rail:
        rr = r + flare - 0.15
        if rail_skip:
            a0, a1 = rail_skip
            rail_arc(G, pal_["iron"], cx, cy, rr, zt, a1, a0 + 2 * math.pi, h=1.1)
            col_arc(root, "%s_railc" % name, cx, cy, rr, zt, a1, a0 + 2 * math.pi)
        else:
            rail_arc(G, pal_["iron"], cx, cy, rr, zt, 0, 2 * math.pi, h=1.1)
            col_arc(root, "%s_railc" % name, cx, cy, rr, zt, 0, 2 * math.pi)
    if kiosk:
        roof_kiosk(G, root, pal_, cx, cy, zt, door_a)
    return zt


def ledge_rock(root, pal_, edge_x, x_back, y0, y1, depth, seed):
    """Evin oturduğu kaya rafı: üstü z=0 düz, +X kenarı edge_x'te uçurum (aşağı doğru içe kaçar)."""
    pts = []
    n = 7
    for i in range(n):                      # ön kenar (y0) batıdan doğuya
        pts.append((x_back + (edge_x - x_back) * i / n, y0 + 0.4 * math.sin(i * 1.7 + seed)))
    for i in range(n):                      # uçurum kenarı (edge_x) güneyden kuzeye
        pts.append((edge_x + 0.25 * math.sin(i * 2.3 + seed), y0 + (y1 - y0) * i / n))
    for i in range(n):                      # arka
        pts.append((edge_x - (edge_x - x_back) * i / n, y1 + 0.4 * math.sin(i * 1.3 + seed)))
    for i in range(n):                      # batı
        pts.append((x_back + 0.3 * math.sin(i * 1.9 + seed), y1 - (y1 - y0) * i / n))
    return crag(root, "ledge", pts, 0.0, -depth, seed, pal_, taper=0.62, levels=8, jag=1.1, top_mat="krock_lt")


def cantilever(root, G, pal_, rock, cx, cy, r, z0, edge_x, n=5, name="cant"):
    """Kaya kenarından taşan gövdenin altı: kenara dik ahşap kirişler (kayaya gömülü) + çevre kirişi + her kiriş ucundan
    uçurum yüzüne inen eğik payanda (ayağı ışınla bulunan kaya yüzüne gömülü). Döndürür: payanda sayısı."""
    wood = pal_["wood"]
    # taşan yay: x > edge_x olan çevre noktaları
    ys = []
    for i in range(n):
        y = cy + (-0.82 + 1.64 * i / (n - 1)) * r
        ys.append(y)
    cnt = 0
    for i, y in enumerate(ys):
        dx = math.sqrt(max(r * r - (y - cy) ** 2, 0.0))
        xe = cx + dx
        if xe <= edge_x + 0.3:
            continue
        # kiriş: kaya içinden (edge_x-1.5) gövde kenarına
        G.box(wood, ((edge_x - 1.5 + xe + 0.15) / 2, y, z0 - 0.22), (xe + 0.15 - (edge_x - 1.5), 0.26, 0.36))
        # payanda: kiriş ucundan uçurum yüzüne
        top = Vector((xe - 0.1, y, z0 - 0.4))
        zf = z0 - 2.6 - 0.9 * (xe - edge_x)
        hit, nrm = surface_hit(rock, (edge_x + 6.0, y, zf), (-1, 0, 0))
        if hit is None:
            continue
        foot = hit - Vector((0.25, 0, 0))
        G.seg_box(wood, top, foot, 0.24, 0.24, up=(0, 1, 0))
        # ayak plakası (kayaya çakılı demir pabuç)
        G.box(pal_["iron"], hit + Vector((0.03, 0, 0)), (0.08, 0.4, 0.4))
        # dikme-kiriş arası diz payandası
        mid = top.lerp(foot, 0.35)
        G.seg_box(wood, mid, Vector((top.x - 1.4, y, z0 - 0.4)), 0.14, 0.14, up=(0, 1, 0))
        cnt += 1
    # çevre kirişi (taşan kısım)
    a_lo = math.acos(max(-1, min(1, (edge_x - cx) / r)))
    pts = []
    for k in range(13):
        a = -a_lo + 2 * a_lo * k / 12
        pts.append(Vector((cx + (r - 0.15) * math.cos(a), cy + (r - 0.15) * math.sin(a), z0 - 0.2)))
    G.tube(wood, pts, 0.17, segs=6)
    return cnt


def laundry(an, root, pal_, a, b, name, cloths):
    """İki dikme arası çamaşır ipi + salınan çamaşırlar. a,b zemindeki dikme ayakları."""
    a = Vector(a); b = Vector(b)
    h = 1.9
    for k, q in enumerate((a, b)):
        PH.pipe(root, "%s_pole%d" % (name, k), q, q + Vector((0, 0, h + 0.05)), 0.03, pal_["iron"], segs=6)
    ta = a + Vector((0, 0, h)); tb = b + Vector((0, 0, h))
    A.sag_rope(root, name + "_rope", ta, tb, 0.08, 0.008, pal_["rope"], n=16, segs=5)
    d = tb - ta; L = d.length; u = d.normalized()
    yaw = math.atan2(u.y, u.x)
    for i, (t, w, hh, m) in enumerate(cloths):
        p = ta.lerp(tb, t); p.z -= 0.08 * 4 * t * (1 - t) + 0.01
        cl = A.cloth(root, "%s_c%d" % (name, i), w, hh, 5, 5, [m], origin=(0, 0, 0), thick=0.008)
        cl.location = p; cl.rotation_euler = (0, 0, yaw)
        bpy.context.view_layer.update()
        an.sheet("%s%d" % (name, i), cl, p - u * w / 2, p + u * w / 2, hh, cols=2, nseg=3, amp=10.0 - i, k=1 + (i % 2), lag=0.7)


def door_lantern(an, root, pal_, cx, cy, r, a, z, side=1, name="dl"):
    """Kapı yanında duvar dirseğine asılı fener."""
    a2 = a + side * 1.05 / r
    wall = Vector((cx + r * math.cos(a2), cy + r * math.sin(a2), z + 2.6))
    out = Vector((math.cos(a2), math.sin(a2), 0))
    hook = PH.bracket(root, name + "_br", wall, out, pal_["iron"], reach=0.5)
    KK.hang_lantern(an, root, name, hook, pal_, phase=0.4 * side)


# ------------------------------------------------------------------ B-Ku3 oyma sarmal merdiven dilimi
SR, ST = 0.16, 0.34          # rıht / basış (yürüme çizgisinde)
NSTEP = 12                   # sahanlıksız en çok rıht
LAND = 2.4                   # sahanlık boyu
S_W = 2.0                    # merdiven genişliği
S_RW = (1.2 + 3 * NSTEP * ST + 2 * LAND + 1.2) / (math.pi / 2)    # 90° = 3 kol + 2 sahanlık + 2 yarım sahanlık
S_RI, S_RO = S_RW - S_W / 2, S_RW + S_W / 2
S_RISE = 3 * NSTEP * SR      # dilim başına yükselme (5,76 m)


def stair_profile():
    """Yay boyu s (yürüme çizgisinde, 0..L) -> (basamak üst kotu fonksiyonu, rampa kotu fonksiyonu, kol listesi)."""
    segs = [("land", 1.2)]
    for i in range(3):
        segs.append(("flight", NSTEP * ST))
        segs.append(("land", LAND if i < 2 else 1.2))
    return segs


def stair_slice(G, root, pal_, a_off=0.0, z_off=0.0, name="sl", seed=1):
    """90°'lik oyma merdiven dilimi: iğne ekseni orijinde, a_off açısından başlar, z_off kotundan 5,76 m çıkar.
    Kayadan oyulmuş: iç duvar (iğne yüzü, basamakların 3 m üstüne çıkar) + basamak altı kaya kütlesi + dış korkuluk
    (kayadan oyulmuş 1,1 m dolu parapet, üstü düzensiz). Basamaklar oyma taş (ayrı halka dilimleri). Yürüme çarpışması:
    helisel eğik rampa (-colonly); kaya kütlesi kendi şekli (-col). Başta ve sonda yarım sahanlık -> dilimler uç uca eklenir."""
    segs = stair_profile()
    L = sum(l for _, l in segs)
    def level(s):          # basamak burun çizgisi kotu (sahanlıkta düz)
        z = 0.0; acc = 0.0
        for kind, l in segs:
            if s <= acc + l + 1e-9:
                if kind == "land":
                    return z
                return z + (s - acc) / l * NSTEP * SR
            if kind == "flight":
                z += NSTEP * SR
            acc += l
        return z
    def ang(s):
        return a_off + s / S_RW
    # --- kaya kütlesi (iç duvar + basamak altı + dış parapet), dilim başına 0..90° periyodik gürültü
    NA = 72
    prof = [(S_RI - 1.6, -4.5), (S_RO + 0.55, -3.2), (S_RO + 0.5, 1.1), (S_RO + 0.05, 1.1), (S_RO + 0.0, -0.35),
            (S_RI - 0.0, -0.35), (S_RI - 0.05, 3.2), (S_RI - 1.6, 3.6)]
    bm = G._bm(pal_["krock"], True)
    rings = []
    for i in range(NA + 1):
        s = L * i / NA
        a = ang(s); z0 = level(s) + z_off
        ph = (s / L) * 2 * math.pi
        ring = []
        for k, (r, dz) in enumerate(prof):
            n = noise.noise(Vector((math.cos(ph) * 1.3, math.sin(ph) * 1.3, k * 1.7 + seed)))
            dr = 0.0; ddz = 0.0
            if k in (0, 1, 7):
                dr = 0.35 * n
            if k in (2, 3):
                ddz = 0.06 * n
            if k in (6, 7):
                ddz = 0.4 * n
            rr = r + dr
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z0 + dz + ddz)))
        rings.append(ring)
    m = len(prof)
    for i in range(NA):
        A_, B_ = rings[i], rings[i + 1]
        for k in range(m):
            l = (k + 1) % m
            bm.faces.new([A_[k], A_[l], B_[l], B_[k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    # --- basamaklar ve sahanlıklar (oyma taş halka dilimleri)
    acc = 0.0; z = z_off
    for kind, l in segs:
        if kind == "land":
            G.lathe(pal_["carved"], 0, 0, [(S_RI, z - 0.4), (S_RO, z - 0.4), (S_RO, z), (S_RI, z)], segs=6,
                    a0=ang(acc), a1=ang(acc + l), smooth=False)
        else:
            for j in range(NSTEP):
                s0 = acc + j * ST; zz = z + (j + 1) * SR
                G.lathe(pal_["carved"], 0, 0, [(S_RI, zz - 0.5), (S_RO, zz - 0.5), (S_RO, zz), (S_RI, zz)], segs=2,
                        a0=ang(s0), a1=ang(s0 + ST), smooth=False)
                # burun pahı (koyu çizgi)
                G.lathe(pal_["stone_dk"], 0, 0, [(S_RI, zz - 0.04), (S_RO, zz - 0.04), (S_RO, zz + 0.005), (S_RI, zz + 0.005)], segs=2,
                        a0=ang(s0) - 0.0005, a1=ang(s0) + 0.03 / S_RW, smooth=False)
            z += NSTEP * SR
        acc += l
    # --- helisel yürüme rampası (-colonly)
    rb = bmesh.new()
    rr = []
    NR = 120
    for i in range(NR + 1):
        s = L * i / NR
        a = ang(s)
        # kol içinde: rampa = burun çizgisi (ilk basamak yarısı .. son basamak üstü) -> level(s)+R*0.5 civarı
        zl = level(s) + z_off + (SR * 0.5 if 0 < (level(s + 0.01) - level(s - 0.01)) else 0.02)
        rr.append([rb.verts.new((r * math.cos(a), r * math.sin(a), zl + dz)) for r, dz in ((S_RI, -0.3), (S_RO, -0.3), (S_RO, 0.0), (S_RI, 0.0))])
    for i in range(NR):
        for k in range(4):
            l = (k + 1) % 4
            rb.faces.new([rr[i][k], rr[i][l], rr[i + 1][l], rr[i + 1][k]])
    rb.faces.new(rr[0][::-1]); rb.faces.new(rr[-1])
    bmesh.ops.recalc_face_normals(rb, faces=rb.faces)
    me = bpy.data.meshes.new(name + "_ramp"); rb.to_mesh(me); rb.free()
    o = bpy.data.objects.new(name + "_ramp-colonly", me)
    K._link(o, root)
    return z_off + S_RISE, ang(L)


# ------------------------------------------------------------------ içe alınan ağaç + kendi iskeletimiz: tek "<asset>_loop"
def rig_to_nla(an, name):
    """KK.Anim iskeletinin aksiyonunu '<asset>_loop' NLA izine (kare 1'de başlar; BK.import_tree izleriyle aynı) taşır."""
    if an is None or an.rig is None:
        return
    ad = an.rig.obj.animation_data
    act = ad.action
    ad.action = None
    tr = ad.nla_tracks.new(); tr.name = name + "_loop"
    tr.strips.new(name + "_loop", 1, act)


def glb_anims(name):
    import json, struct
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    data = open(glb, "rb").read()
    ln = struct.unpack("<I", data[12:16])[0]
    js = json.loads(data[20:20 + ln])
    acc = js["accessors"]
    out = []
    for a in js.get("animations", []):
        mx = max(acc[s["input"]].get("max", [0])[0] for s in a["samplers"])
        mn = min(acc[s["input"]].get("min", [0])[0] for s in a["samplers"])
        out.append((a.get("name"), len(a["channels"]), round(mn, 3), round(mx, 3)))
    print("GLB_FINAL", name, out, "nodes=%d meshes=%d" % (len(js.get("nodes", [])), len(js.get("meshes", []))))
    return out
