"""Köy dışı kaya / zemin ve kar / buz türleri (CW04 kume.csv). Her tür 3 varyant: A tam, B eğik/asimetrik, C kırık/yaşlı.
Kaya: çakıl, tüf, bazalt, yarık taş, traverten, tabakalı taş, moren, kızıl şist, kıyı taşı, kırık kireç, granit, kum dudağı.
Kar/buz: kar yastığı, kar dili, kar cebi, buz çıkması, buz taşı.

Kaynak: refs/cw04/flora/_sheet.jpg — anime kayası geniş düz yüzlü, keskin kenarlı, az ama net koyu çatlak çizgili
(Son Vadi, Toprak ülkesi kızıl katmanlı yarlar), üst yüz açık / yan orta / alt koyu (3 ton cel, köşe renginde);
Kar ülkesi: yumuşak beyaz kütle, gölge yüzü mavi.
Paket kuralı §7: altı zemine gömülü (yüksekliğin %15-20'si), taban geniş, üstte aşınmış dudak; çarpışma = görselin kendisi
(-col, üstüne çıkılabilir). Sabit (hareket yok). Bütçe <= 1,5k üçgen.
Yön: +Y kuzey; rüzgâr batıdan (-X) doğuya eser -> kar engelin doğu (+X, rüzgâraltı) yanına yığılır, batı yüzü süpürülmüş.
Kullanım: blender -b --python flora_kaya.py -- <tur...|all|kaya|kar>"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from mathutils import Vector, Matrix, noise
import bpy, bmesh
import asset_kit as K
import _nature as N
import _flora_kit as F
import _prop_anim as A

V = Vector


def cel(n, hi=1.0, mid=0.84, lo=0.66):
    return hi if n.z > 0.55 else (mid if n.z > -0.2 else lo)


def tone(c, k):
    return tuple(min(1.0, x * k) for x in c)


def split(bm, co, no):
    """bm'yi düzlemle ikiye böl, iki kapalı parça döndür (kırık yüz kapalı)."""
    b2 = bm.copy()
    co = V(co); no = V(no).normalized()
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    bmesh.ops.bisect_plane(b2, geom=b2.verts[:] + b2.edges[:] + b2.faces[:], plane_co=co, plane_no=no, clear_inner=True)
    for b in (bm, b2):
        cut = [e for e in b.edges if e.is_boundary and all(abs((v.co - co).dot(no)) < 1e-3 for v in e.verts)]
        if cut:
            vs = list({v for e in cut for v in e.verts})
            cv = b.verts.new(sum((v.co for v in vs), V()) / len(vs))
            for e in cut:
                try:
                    b.faces.new((e.verts[0], e.verts[1], cv))
                except ValueError:
                    pass
    for b in (bm, b2):
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return bm, b2


def move(bm, t=(0, 0, 0), rot=None, cent=(0, 0, 0)):
    if rot is not None:
        bmesh.ops.rotate(bm, cent=cent, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=t, verts=bm.verts)
    return bm


def merge(bms):
    out = bmesh.new()
    for b in bms:
        me = bpy.data.meshes.new("_tmp"); b.to_mesh(me); out.from_mesh(me); bpy.data.meshes.remove(me)
    return out


class Asset:
    def __init__(self, name):
        K.reset()
        self.name = name
        self.root = K.root(name)
        self.n = 0

    def add(self, bm, mats, fn, smooth=False, col=True, tile=2.0, tag=None):
        self.n += 1
        return F.bm_obj(self.root, "%s_%s" % (self.name, tag or ("p%d" % self.n)), bm, mats, fn, tile=tile, smooth=smooth,
                        suffix="-col" if col else "")

    def done(self):
        tris = sum(F.tri_count(o) for o in self.root.children_recursive if o.type == 'MESH')
        print("ROCKTRIS", self.name, tris)
        return F.report(self.name, self.root)


def fresh_fn(base, plane_ns, fresh=1.12):
    """kırık yüzler (düzlem normaline paralel) daha açık = taze kırık; diğerleri cel tonu."""
    def f(c, n):
        for pn in plane_ns:
            if abs(n.normalized().dot(pn)) > 0.97:
                return (0, tone(base, fresh))
        return (0, tone(base, cel(n)))
    return f


# ======================================================================================================== kayalar
def cakil(name, var):
    """çakıl (Nehirler / Toprak): yassı yuvarlak dere çakılları sığ yatakta; A karışık boy, B akış yönünde uzamış şerit,
    C köşeli kırık parçalar. Çakıl ayak altı boyunda: yalnız 0,35 m üstü taşlar -col, gerisi zemin."""
    a = Asset(name); rnd = random.Random(11 + ord(var))
    m = F.tex_vc_mat("M_cakil", "flora_rock", (0.80, 0.78, 0.74), normal=False)
    m_b = N.vc_mat("M_cakil_yatak", (1, 1, 1), two_sided=False)
    L, W = (2.6, 2.0) if var != "B" else (4.2, 1.2)
    bed = bmesh.new()
    vs = []
    for i in range(16):
        ang = 2 * math.pi * i / 16
        r = 1 + 0.18 * noise.noise(V((math.cos(ang), math.sin(ang), var == "B")) * 2)
        vs.append(bed.verts.new((math.cos(ang) * L / 2 * r, math.sin(ang) * W / 2 * r, 0.015)))
    bed.faces.new(vs)
    bmesh.ops.triangulate(bed, faces=bed.faces)
    for f in bed.faces:
        if f.normal.z < 0:
            f.normal_flip()
    a.add(bed, [m_b], lambda c, n: (0, (0.66, 0.62, 0.54)), col=False, tag="bed")
    stones = []
    big = bmesh.new()
    small = bmesh.new()
    for i in range(30 if var != "C" else 21):
        rr = math.sqrt(rnd.random())
        ang = rnd.uniform(0, 6.28)
        x = math.cos(ang) * rr * L / 2 * 0.85; y = math.sin(ang) * rr * W / 2 * 0.85
        s = rnd.choice((0.08, 0.12, 0.16, 0.22, 0.3)) if i > 2 else rnd.uniform(0.38, 0.55)
        if var == "C":
            b = F.rock_bm((s * 1.4, s * 1.1, s * 0.8), rnd.randrange(999), cuts=5 if s > 0.35 else 4, sub=1 if s > 0.35 else 0, amp=0.1, lip=0.0, flare=1.0, bury=0.3)
        else:
            b = bmesh.new()
            bmesh.ops.create_uvsphere(b, u_segments=7, v_segments=4, radius=1.0)
            el = 1.6 if var == "B" else rnd.uniform(1.1, 1.5)
            bmesh.ops.scale(b, vec=(s * el / 2, s / 2, s * 0.32), verts=b.verts)
            bmesh.ops.translate(b, vec=(0, 0, s * 0.08), verts=b.verts)
        rz = rnd.uniform(0, 6.28) if var != "B" else rnd.uniform(-0.25, 0.25)
        move(b, (x, y, 0), Matrix.Rotation(rz, 3, 'Z'))
        tgt = big if s > 0.35 else small
        me = bpy.data.meshes.new("_t"); b.to_mesh(me); tgt.from_mesh(me); bpy.data.meshes.remove(me); b.free()
    cols = [(0.78, 0.76, 0.72), (0.66, 0.62, 0.56), (0.86, 0.82, 0.74), (0.58, 0.58, 0.60)]

    def fn(c, n):
        k = int((noise.noise(c * 7.0) + 1) * 2) % 4
        return (0, tone(cols[k], cel(n, 1.08, 0.9, 0.7)))
    a.add(small, [m], fn, smooth=var != "C", col=False, tile=0.6, tag="pebbles")
    a.add(big, [m], fn, smooth=var != "C", col=True, tile=0.8, tag="stones")
    return a.done()


def tuf(name, var):
    """tüf (Taş / Toprak ülkesi): yumuşak, açık bej, rüzgârla yuvarlanmış volkanik kütle; yüzünde petek oyuklar (tafoni,
    içi koyu). A tümsek, B eğik şapkalı peri bacası, C yarısı çökmüş + yanında kopan parça."""
    a = Asset(name); rnd = random.Random(21 + ord(var))
    base = (0.88, 0.80, 0.64)
    m = F.tex_vc_mat("M_tuf", "flora_rock", (1.02, 0.96, 0.84), normal=False)
    size = {"A": (3.0, 2.6, 2.6), "B": (1.8, 1.7, 4.2), "C": (3.0, 2.6, 2.4)}[var]
    bm = F.rock_bm(size, 30 + ord(var), cuts=3, sub=3, amp=0.16, lip=0.1, flare=1.22, bury=0.15, nscale=1.2)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(7), verts=bm.verts, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    zt = max(v.co.z for v in bm.verts)
    if var == "B":     # peri bacası: boyun ince, üstte geniş eğik şapka
        for v in bm.verts:
            t = max(0.0, v.co.z) / zt
            k = 1.0 - 0.35 * math.sin(math.pi * min(1.0, t / 0.85)) ** 2 if t < 0.8 else 1.35
            v.co.x *= k; v.co.y *= k
            v.co.x += 0.5 * t * t
    pits = []
    for v in bm.verts:      # tafoni: gürültü eşiğinde içe çökme
        nz = noise.noise(v.co * 1.4 + V((ord(var), 0, 0)))
        if nz > 0.35 and v.co.z > 0.2:
            d = (nz - 0.35) * 0.9
            v.co -= v.normal * d
            pits.append(v.index)
    bm.normal_update()
    if var == "C":
        bm, b2 = split(bm, (0.3, 0, 0), V((0.9, 0.2, 0.5)).normalized())
        move(b2, (1.4, 0.3, -0.5), Matrix.Rotation(0.5, 3, 'Y'))
        for v in b2.verts:
            v.co.z = max(v.co.z, -0.4)
        b2.normal_update()
        a.add(b2, [m], lambda c, n: (0, tone(base, cel(n))), smooth=True, tile=1.6, tag="fallen")
    pitset = set(pits)

    def fn(c, n):
        return (0, tone(base, cel(n) * (0.62 if noise.noise(c * 1.4 + V((ord(var), 0, 0))) > 0.42 else 1.0)))
    a.add(bm, [m], fn, smooth=True, tile=1.6, tag="body")
    return a.done()


def bazalt(name, var):
    """bazalt (Yıldırım / Su ülkesi): altıgen sütun kümesi, koyu mavi-gri; tepe yüzleri hafif eğik, açık ton.
    A merkezde yükselen basamaklı küme, B sütunlar 18 derece eğik (tek yana yükselen), C devrilmiş sütunlar + kırık kütükler."""
    a = Asset(name); rnd = random.Random(31 + ord(var))
    base = (0.56, 0.58, 0.64)
    m = F.tex_vc_mat("M_bazalt", "flora_rock_streak", (0.86, 0.88, 0.96), normal=False)
    out = bmesh.new()
    R = 0.32
    cells = []
    for q in range(-3, 4):
        for r in range(-3, 4):
            if abs(q + r) > 3:
                continue
            x = R * 1.75 * (q + r * 0.5); y = R * 1.52 * r
            cells.append((x, y, math.sqrt(x * x + y * y)))
    tilt = Matrix.Rotation(math.radians(18), 3, 'Y') if var == "B" else Matrix.Identity(3)

    def column(x, y, h, rad, extra_rot=None, z0=-0.4):
        b = bmesh.new()
        lo = []; hi = []
        tn = V((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), 1)).normalized()
        for k in range(6):
            ang = k * math.pi / 3 + 0.1
            rr = rad * rnd.uniform(0.93, 1.0)
            px, py = math.cos(ang) * rr, math.sin(ang) * rr
            lo.append(b.verts.new((px, py, z0)))
            hi.append(b.verts.new((px, py, h - (px * tn.x + py * tn.y) / tn.z)))
        for k in range(6):
            b.faces.new((lo[k], lo[(k + 1) % 6], hi[(k + 1) % 6], hi[k]))
        b.faces.new(hi)
        bmesh.ops.triangulate(b, faces=b.faces)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if extra_rot is not None:
            move(b, (0, 0, 0), extra_rot)
        move(b, (x, y, 0))
        return b
    bms = []
    for (x, y, d) in cells:
        if var == "C" and rnd.random() < 0.35:
            continue
        if var == "A":
            h = max(0.4, 3.4 - d * 1.3 + rnd.uniform(-0.35, 0.35))
        elif var == "B":
            h = max(0.5, 1.6 + x * 0.9 + rnd.uniform(-0.3, 0.3))
        else:
            h = max(0.3, 1.2 - d * 0.4 + rnd.uniform(-0.5, 0.5))
        b = column(0, 0, h, R)
        move(b, (0, 0, 0), tilt)
        move(b, (x, y, 0))
        bms.append(b)
    if var == "C":     # devrik sütunlar: yatay, yarı gömülü, kırık uçlu
        for i in range(3):
            L = rnd.uniform(1.4, 2.4)
            b = column(0, 0, L, R * 0.95, z0=0)
            move(b, (0, 0, 0), Matrix.Rotation(math.pi / 2 + rnd.uniform(-0.15, 0.1), 3, 'Y'))
            move(b, (0, 0, 0), Matrix.Rotation(rnd.uniform(0, 6.28), 3, 'Z'))
            ang = rnd.uniform(0, 6.28)
            move(b, (math.cos(ang) * 2.2, math.sin(ang) * 2.2, R * 0.55))
            bms.append(b)
    body = merge(bms)
    for b in bms:
        b.free()
    a.add(body, [m], lambda c, n: (0, tone(base, cel(n, 1.25, 0.86, 0.62))), tile=1.2, tag="columns")
    return a.done()


def yarik_tas(name, var):
    """yarık taş (Yıldırım ülkesi uçurum dudağı): iri kaya, dikey yarıkla ikiye ayrılmış; yarık yüzü taze (açık).
    A iki yarı 30 cm aralık, B bir yarı devrilmiş yaslanır, C üçe yarılmış + yarıkta moloz."""
    a = Asset(name); rnd = random.Random(41 + ord(var))
    base = (0.66, 0.64, 0.62)
    m = F.tex_vc_mat("M_yarik_tas", "flora_rock", (0.92, 0.9, 0.88), normal=False)
    bm = F.rock_bm((2.8, 2.3, 2.2), 40 + ord(var), cuts=8, sub=2, amp=0.2, bury=0.16)
    pn = V((1, 0.25, 0)).normalized()
    h1, h2 = split(bm, (0.05, 0, 0), pn)
    parts = [(h1, -0.17), (h2, 0.17)]
    planes = [pn]
    if var == "C":
        pn2 = V((0.2, 1, 0.15)).normalized()
        h2a, h2b = split(h2, (0.4, 0.1, 0), pn2)
        parts = [(h1, -0.2), (h2a, 0.2), (h2b, 0.35)]
        planes.append(pn2)
    for i, (b, off) in enumerate(parts):
        move(b, tuple(pn * off))
        if var == "B" and i == 1:
            move(b, (0.15, 0, -0.05), Matrix.Rotation(-0.28, 3, 'Y'), cent=(1.2, 0, 0))
        if var == "C" and i == 2:
            move(b, (0.1, 0.25, 0), Matrix.Rotation(0.2, 3, 'X'), cent=(0.6, 0.8, 0))
        a.add(b, [m], fresh_fn(base, planes), tile=1.4, tag="half%d" % i)
    if var == "C":
        rub = bmesh.new()
        for j in range(5):
            r = F.rock_bm((0.3, 0.25, 0.2), 400 + j, cuts=4, sub=1, amp=0.1, lip=0, flare=1.0, bury=0.25)
            move(r, (rnd.uniform(-0.1, 0.3), rnd.uniform(-0.9, 0.9), 0))
            me = bpy.data.meshes.new("_t"); r.to_mesh(me); rub.from_mesh(me); bpy.data.meshes.remove(me)
        a.add(rub, [m], lambda c, n: (0, tone(base, cel(n))), col=False, tile=0.6, tag="rubble")
    return a.done()


def traverten(name, var):
    """traverten (Sıcak su ülkesi; Pamukkale tipi): yamaç boyunca aşağı (+X) inen, boyları farklı, birbirinden kayık
    kireç havuzları. Havuz kenarı düzensiz kıvrımlı (lob lob) damla dudağı; dudağın dışında perde gibi sarkan oluklu duvar
    ve sarkıt dişleri. Renk beyaz-krem kireç. Havuzlarda sığ su; her havuzun en alçak dudağından bir alttakine ince su
    akar (akışta kayan damlacık parçaları, 2 sn kusursuz döngü). A 4 havuz, B 5 havuz tek yana kayan, C kurumuş (su yok,
    kırık dudak, grimsi)."""
    rnd = random.Random(51 + ord(var))
    K.reset()
    root = K.root(name)
    lime = (0.97, 0.95, 0.90) if var != "C" else (0.86, 0.85, 0.82)
    lime_w = (0.93, 0.91, 0.86) if var != "C" else (0.80, 0.79, 0.76)
    m = N.vc_mat("M_traverten", (1, 1, 1), two_sided=False)    # kireç: düz beyaz-krem, kaya dokusunun koyu lekeleri yok
    m_w = K.mat("M_traverten_su", (0.56, 0.84, 0.90), rough=0.06)
    npool = {"A": 4, "B": 5, "C": 4}[var]
    pools = []
    x = -2.4; y = 0.0; z = 1.55 if var != "B" else 1.85
    for i in range(npool):
        r = rnd.uniform(0.75, 1.45) * (1.0 - 0.04 * i)
        pools.append((x, y, z, r, rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)))
        x += r * rnd.uniform(0.85, 1.05) + 0.25
        y += (rnd.uniform(-0.55, 0.55) if var != "B" else rnd.uniform(0.35, 0.7))
        z -= rnd.uniform(0.34, 0.5)
    wall = bmesh.new(); water = bmesh.new(); drips = bmesh.new()
    lips = []
    ns = 22
    for i, (cx, cy, zt, r, p1, p2) in enumerate(pools):
        def rad(ang):
            rr = r * (1 + 0.16 * math.sin(3 * ang + p1) + 0.09 * math.sin(5 * ang + p2) + 0.07 * noise.noise(V((math.cos(ang), math.sin(ang), i * 2.3))))
            return rr * (1 + 0.22 * max(0.0, math.cos(ang)))        # havuz yokuş aşağı şişer (set gibi)
        ring_out = []; ring_bulge = []; ring_top = []; ring_in = []; ring_floor = []
        low_k = None; low_z = 9
        for k in range(ns):
            ang = 2 * math.pi * k / ns
            ca, sa = math.cos(ang), math.sin(ang)
            rr = rad(ang)
            broken = var == "C" and i == 1 and 0.2 < ang < 0.9
            lip = 0.07 + 0.03 * math.sin(4 * ang + p1) - (0.12 if broken else 0.0)
            if ca > 0.5 and lip < low_z:
                low_z = lip; low_k = k
            fl = 0.05 * math.sin(ang * 11 + i)                      # perde olukları
            px, py = cx + ca * rr, cy + sa * rr
            ring_floor.append(wall.verts.new((cx + ca * rr * 0.78, cy + sa * rr * 0.78, zt - 0.08)))
            ring_in.append(wall.verts.new((cx + ca * rr * 0.9, cy + sa * rr * 0.9, zt + lip)))
            ring_top.append(wall.verts.new((px, py, zt + lip + 0.02)))
            ring_bulge.append(wall.verts.new((cx + ca * rr * (1.07 + fl), cy + sa * rr * (1.07 + fl), zt - 0.14)))
            ring_out.append(wall.verts.new((cx + ca * rr * (1.16 + fl), cy + sa * rr * (1.16 + fl), -0.3)))
            if ca > -0.3 and k % 2 == 0 and not broken:                # dudaktan sarkan sarkıt dişleri
                L = rnd.uniform(0.12, 0.3)
                base = V((cx + ca * rr * 1.08, cy + sa * rr * 1.08, zt - 0.1))
                t = V((-sa, ca, 0)) * 0.07; o = V((ca, sa, 0)) * 0.06
                v0 = drips.verts.new(base - t); v1 = drips.verts.new(base + t); v2 = drips.verts.new(base + o)
                v3 = drips.verts.new(base + o * 0.4 + V((0, 0, -L)))
                for f in ((v0, v1, v2), (v0, v3, v1), (v1, v3, v2), (v2, v3, v0)):
                    drips.faces.new(f)
        for k in range(ns):
            k1 = (k + 1) % ns
            wall.faces.new((ring_out[k], ring_out[k1], ring_bulge[k1], ring_bulge[k]))
            wall.faces.new((ring_bulge[k], ring_bulge[k1], ring_top[k1], ring_top[k]))
            wall.faces.new((ring_top[k], ring_top[k1], ring_in[k1], ring_in[k]))
            wall.faces.new((ring_in[k], ring_in[k1], ring_floor[k1], ring_floor[k]))
        wall.faces.new(list(reversed(ring_floor)))
        if var != "C":
            wl = zt + low_z - 0.015                                  # su en alçak dudağa kadar dolu
            wv = [water.verts.new((cx + (v.co.x - cx) * 0.99, cy + (v.co.y - cy) * 0.99, wl)) for v in ring_in]
            water.faces.new(wv)
            if i < npool - 1:
                ang = 2 * math.pi * low_k / ns
                lips.append((V((ring_top[low_k].co.x, ring_top[low_k].co.y, wl)), V((math.cos(ang), math.sin(ang), 0)),
                             pools[i + 1][2] + 0.05))
    for b_ in (wall, drips):
        bmesh.ops.triangulate(b_, faces=b_.faces)
        bmesh.ops.recalc_face_normals(b_, faces=b_.faces)

    def fn(c, n):
        if n.z < 0.5:
            k = 0.06 * max(0.0, math.sin(c.x * 3.1 + c.y * 5.3))   # çok hafif krem akıntı izi (kahverengi yok)
            return (0, tone(tuple(lime_w[j] - k * (0.0, 0.05, 0.12)[j] for j in range(3)), cel(n, 1.0, 0.9, 0.78)))
        return (0, tone(lime, 1.0))
    F.bm_obj(root, name + "_terraces", wall, [m], fn, tile=1.5, suffix="-col")
    F.bm_obj(root, name + "_drips", drips, [m], lambda c, n: (0, tone(lime_w, cel(n, 1.0, 0.9, 0.8))), tile=1.0)
    if var == "C":
        r_ = F.rock_bm((0.6, 0.35, 0.22), 77, cuts=5, sub=1, amp=0.08, lip=0, flare=1.0)
        move(r_, (pools[1][0] + pools[1][3] * 1.5, pools[1][1] + 0.4, 0))
        F.bm_obj(root, name + "_chunk", r_, [m], lambda c, n: (0, tone(lime_w, cel(n))), tile=1.0, suffix="-col")
        return F.report(name, root)
    bmesh.ops.triangulate(water, faces=water.faces)
    F.bm_obj(root, name + "_water", water, [m_w], lambda c, n: (0, (1, 1, 1)), tile=2.0)
    # taşan su: her alt dudaktan bir alttaki havuza ince akış şeridi (sabit) + üstünde kayan damlacıklar (kemikli döngü)
    rig = A.Rig(root, name)
    rig.bone("root", (0, 0, -0.1), (0, 0, 0.0))
    mb = N.MB()
    m_f = N.vc_mat("M_traverten_akis", (1, 1, 1))
    flow_bones = []
    for li, (p0, d, z_end) in enumerate(lips):
        side = V((-d.y, d.x, 0))
        path = [p0 - d * 0.05, p0 + d * 0.1 + V((0, 0, 0.01)), p0 + d * 0.2 + V((0, 0, -0.16)), V((p0.x, p0.y, 0)) + d * 0.3 + V((0, 0, z_end)) ]
        path[3].z = max(z_end, -0.2)
        w = 0.16
        prev = None
        for k, q in enumerate(path):
            wk = w * (1 - 0.25 * k / 3)
            a_ = mb.vert(q - side * wk + d * 0.012, {"root": 1.0}, col=(0.72, 0.92, 0.96))
            b_ = mb.vert(q + side * wk + d * 0.012, {"root": 1.0}, col=(0.72, 0.92, 0.96))
            if prev:
                mb.face((prev[0], prev[1], b_, a_), [(0, 0), (1, 0), (1, 1), (0, 1)], 0)
            prev = (a_, b_)
        h = path[1]; t_ = path[3]
        for j in range(3):                                           # her akışta 3 faz kaydırmalı damlacık
            bn = "fl%d_%d" % (li, j)
            rig.bone(bn, tuple(h), tuple(t_), "root")
            flow_bones.append((bn, j / 3.0, (t_ - h).length))
            dd = (t_ - h).normalized()
            sd = side * 0.06; up = dd * 0.14
            ctr = h + d * 0.03
            ids = [mb.vert(ctr - up, {bn: 1.0}, col=(0.92, 0.99, 1.0)), mb.vert(ctr + sd, {bn: 1.0}, col=(0.85, 0.97, 1.0)),
                   mb.vert(ctr + up, {bn: 1.0}, col=(0.92, 0.99, 1.0)), mb.vert(ctr - sd, {bn: 1.0}, col=(0.85, 0.97, 1.0))]
            mb.face((ids[0], ids[1], ids[2]), [(0, 0), (1, 0), (1, 1)], 0)
            mb.face((ids[0], ids[2], ids[3]), [(0, 0), (1, 1), (0, 1)], 0)
    rig.done()
    o = mb.build(root, name + "_flow", [m_f])
    rig._attach(o)
    LOOPT = 120

    def pose(f, ph):
        out = {}
        for bn, off, L in flow_bones:
            t = (f / LOOPT + off) % 1.0
            pb = rig.obj.pose.bones[bn]
            mat = pb.bone.matrix_local @ Matrix.Translation((0, t * L, 0))
            out[bn] = {"mat": mat, "scale": max(0.05, math.sin(math.pi * t))}
        return out
    rig.animate(LOOPT, pose)
    return F.report(name, root, rig, LOOPT)


def _strata_prism(x_back, Lx, Wy, z, h, rnd, jag=0.35, nfront=9):
    """bir katman: dik kenarlı prizma. Arka kenar düz (toprağa dalar), ön kenar kırık/dişli, yanlar hafif dalgalı."""
    pts = []
    for k in range(nfront + 1):                      # ön kenar: +y'den -y'ye kırık çizgi
        y = Wy / 2 - Wy * k / nfront
        f = 1 - (2 * k / nfront - 1) ** 2            # ortada çıkıntılı
        pts.append((x_back + Lx * (0.72 + 0.28 * f) + rnd.uniform(-jag, jag) * (0.4 + f), y + rnd.uniform(-0.05, 0.05)))
    for k in range(1, 4):                            # sağ yan (-y)
        t = k / 4
        pts.append((x_back + Lx * 0.75 * (1 - t), -Wy / 2 + rnd.uniform(-0.12, 0.12)))
    pts.append((x_back, -Wy / 2 * 0.9)); pts.append((x_back, Wy / 2 * 0.9))
    for k in range(1, 4):                            # sol yan (+y)
        t = k / 4
        pts.append((x_back + Lx * 0.75 * t, Wy / 2 + rnd.uniform(-0.12, 0.12)))
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z + rnd.uniform(-0.03, 0.03))) for x, y in pts]
    hi = [bm.verts.new((x - rnd.uniform(0, 0.12), y, z + h + rnd.uniform(-0.04, 0.04))) for x, y in pts]
    n = len(pts)
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def tabakali_tas(name, var):
    """tabakalı taş (Rüzgâr ülkesi kumtaşı) = DOĞAL YÜZLEK: yamaçtan çıkan yatay katmanlar. Her katman dik kenarlı,
    ön ucu kırık/dişli; üst katmanlar daha kısa -> basamaklı yüz. Arka uç toprağa dalar (katman eğimi). Renk bantları
    açık bej / kızıl / koyu. A hafif eğimli yüzlek, B dik eğimli, C ön ucu kopmuş: kırık bloklar önde yerde, yarı gömülü."""
    a = Asset(name); rnd = random.Random(61 + ord(var))
    bands = [(0.88, 0.76, 0.58), (0.80, 0.58, 0.42), (0.74, 0.64, 0.50), (0.90, 0.82, 0.64), (0.78, 0.54, 0.40), (0.86, 0.74, 0.56)]
    m = F.tex_vc_mat("M_tabakali", "flora_rock", (1.0, 0.95, 0.86), normal=False)
    nl = 6 if var != "C" else 5
    dip = math.radians({"A": 9, "B": 20, "C": 11}[var])
    rot = Matrix.Rotation(dip, 3, 'Y')              # pivot önde: arka (-X) toprağa iner
    pivot = (1.2, 0, 0)
    x_back = -3.6; z = -0.5
    for i in range(nl):
        h = rnd.uniform(0.32, 0.46)
        Lx = 6.6 - i * rnd.uniform(0.55, 0.8)
        Wy = 3.6 * (1 - 0.06 * i) * rnd.uniform(0.94, 1.04)
        xb = x_back + i * 0.55                      # üst katmanın arkası da öne çekilir: arka uç kama gibi toprağa dalar
        bb = _strata_prism(xb, Lx - i * 0.3, Wy, z, h, rnd)
        z += h
        move(bb, (0, 0, 0), rot, cent=pivot)
        bb.normal_update()
        a.add(bb, [m], lambda c, n, col=bands[i % len(bands)]: (0, tone(col, cel(n))), tile=1.4, tag="layer%d" % i)
    if var == "C":                                   # kopan üst katman parçaları: önde yerde, devrik, yarı gömülü
        for k in range(3):
            w = rnd.uniform(0.7, 1.2)
            pc = _strata_prism(-w / 2, w, w * rnd.uniform(0.7, 1.0), 0, rnd.uniform(0.3, 0.42), rnd, jag=0.12, nfront=4)
            cen = sum((v.co for v in pc.verts), V()) / len(pc.verts)
            move(pc, (-cen.x, -cen.y, -cen.z))
            move(pc, (0, 0, 0), Matrix.Rotation(rnd.uniform(0.3, 0.7) * (1 if k % 2 else -1), 3, 'X') @ Matrix.Rotation(rnd.uniform(0, 3), 3, 'Z'))
            zmin = min(v.co.z for v in pc.verts)
            move(pc, (3.2 + k * 0.7, -1.2 + k * 1.1, -zmin - 0.1))
            pc.normal_update()
            a.add(pc, [m], lambda c, n, col=bands[(nl + k) % len(bands)]: (0, tone(col, cel(n))), tile=1.4, tag="fallen%d" % k)
    return a.done()


def moren(name, var):
    """moren (Kuzey buzul önü): buzulun bıraktığı çakıl sırtı üstünde karışık boy köşeli bloklar. A uzun sırt, B bir yanı
    dik asimetrik yığın, C dağılmış / alçalmış sırt + ikiye yarılmış iri blok."""
    a = Asset(name); rnd = random.Random(71 + ord(var))
    m = F.tex_vc_mat("M_moren", "flora_rock", (0.84, 0.85, 0.88), normal=False)
    m_g = N.vc_mat("M_moren_cakil", (1, 1, 1), two_sided=False)
    L, W, Hm = (5.0, 2.6, 0.9) if var != "C" else (5.4, 3.2, 0.45)
    mound = bmesh.new()
    bmesh.ops.create_uvsphere(mound, u_segments=12, v_segments=6, radius=1.0)
    for v in mound.verts:
        x, y, zz = v.co
        sk = 1.0 + (0.5 * x if var == "B" else 0.0)
        v.co = V((x * L / 2, y * W / 2, zz * Hm * sk + 0.25 * noise.noise(v.co * 2.0)))
    r = bmesh.ops.bisect_plane(mound, geom=mound.verts[:] + mound.edges[:] + mound.faces[:], plane_co=(0, 0, -0.1), plane_no=(0, 0, -1), clear_outer=True)
    bmesh.ops.triangulate(mound, faces=mound.faces)

    def mfn(c, n):
        k = (noise.noise(c * 5.0) + 1) / 2
        return (0, tone((0.62, 0.60, 0.58), (0.8 + 0.3 * k) * cel(n, 1.0, 0.9, 0.8)))
    a.add(mound, [m_g], mfn, tile=1.0, tag="mound")
    blocks = bmesh.new()
    nb = 10
    for i in range(nb):
        s = rnd.choice((0.35, 0.5, 0.7, 0.9, 1.3)) if i else 1.6
        x = rnd.uniform(-L / 2 * 0.8, L / 2 * 0.8); y = rnd.uniform(-W / 2 * 0.6, W / 2 * 0.6)
        if var == "C":
            x *= 1.2; y *= 1.4
        zs = Hm * max(0.0, 1 - (2 * x / L) ** 2 - (2 * y / W) ** 2) ** 0.5 * (1 + (0.5 * 2 * x / L if var == "B" else 0))
        b = F.rock_bm((s * 1.2, s, s * 0.85), 700 + i + ord(var), cuts=6, sub=1, amp=0.14, lip=0.03, flare=1.1, bury=0.3)
        move(b, (x, y, zs - 0.05), Matrix.Rotation(rnd.uniform(0, 6.28), 3, 'Z'))
        if var == "C" and i == 0:
            b1, b2 = split(b, (x, y, 0), V((1, 0.3, 0)).normalized())
            move(b2, (0.25, 0.08, 0))
            for bb in (b1, b2):
                me = bpy.data.meshes.new("_t"); bb.to_mesh(me); blocks.from_mesh(me); bpy.data.meshes.remove(me)
            continue
        me = bpy.data.meshes.new("_t"); b.to_mesh(me); blocks.from_mesh(me); bpy.data.meshes.remove(me)
    a.add(blocks, [m], lambda c, n: (0, tone((0.70, 0.71, 0.74), cel(n))), tile=1.4, tag="blocks")
    return a.done()


def kizil_sist(name, var):
    """kızıl şist (Taş ülkesi, 'koyu kırmızı damar'): ince yapraklanmış levhalar 60 derece dalımlı, testere dişi sırt;
    levhalar sırayla kızıl / koyu bordo damar. A yüzgeç sırt, B öne yatık levhalar, C çökmüş levhalar + yerde levha molozu."""
    a = Asset(name); rnd = random.Random(81 + ord(var))
    reds = [(0.74, 0.40, 0.30), (0.52, 0.22, 0.20), (0.80, 0.50, 0.38)]
    m = F.tex_vc_mat("M_kizil_sist", "flora_rock_streak", (1.0, 0.78, 0.7), normal=False)
    np_ = 7
    dip = math.radians(60 if var != "B" else 42)
    for i in range(np_):
        h = rnd.uniform(1.6, 3.0) * (1 - abs(i - np_ / 2) / np_)
        if var == "C" and i % 2 == 0:
            h *= 0.45
        b = F.rock_bm((2.6 * rnd.uniform(0.8, 1.1), 0.34, h * 1.35), 800 + i + ord(var), cuts=5, sub=1, amp=0.1, lip=0.0,
                      flare=1.05, bury=0.18, cut_lo=0.6, cut_hi=0.85)
        move(b, (0, 0, 0), Matrix.Rotation(-(math.pi / 2 - dip), 3, 'X'))
        move(b, (rnd.uniform(-0.2, 0.2), (i - np_ / 2) * 0.36, 0))
        for v in b.verts:
            v.co.z = max(v.co.z, -0.45)
        b.normal_update()
        col = reds[i % 3]
        a.add(b, [m], lambda c, n, col=col: (0, tone(col, cel(n))), tile=1.2, tag="plate%d" % i)
    if var == "C":
        deb = bmesh.new()
        for j in range(5):
            s = rnd.uniform(0.5, 0.9)
            r = F.rock_bm((s, s * 0.7, 0.14), 850 + j, cuts=4, sub=1, amp=0.05, lip=0, flare=1.0, bury=0.3)
            move(r, (rnd.uniform(1.0, 2.0) * rnd.choice((-1, 1)), rnd.uniform(-1.5, 1.5), 0), Matrix.Rotation(rnd.uniform(0, 6.28), 3, 'Z'))
            me = bpy.data.meshes.new("_t"); r.to_mesh(me); deb.from_mesh(me); bpy.data.meshes.remove(me)
        a.add(deb, [m], lambda c, n: (0, tone(reds[0], cel(n))), col=False, tile=1.0, tag="debris")
    return a.done()


def kiyi_tasi(name, var):
    """kıyı taşı (Dalgalar ülkesi): dalgayla yuvarlanmış iri kaya; altta ıslak koyu bant + yosun-yosun yeşili şerit,
    üstünde beyaz tuz / midye çizgisi, tepe kuru açık. A tek iri kaya, B eğik uzun kaya + küçük eş, C kırık, tepesinde
    gelgit çukuru (su) + kopmuş parçalar."""
    a = Asset(name); rnd = random.Random(91 + ord(var))
    m = F.tex_vc_mat("M_kiyi_tasi", "flora_rock", (0.86, 0.86, 0.86), normal=False)
    m_w = K.mat("M_kiyi_su", (0.36, 0.56, 0.62), rough=0.08)

    def fn(c, n, h=2.0):
        t = c.z / h
        if t < 0.22:
            col = (0.30, 0.32, 0.32)
        elif t < 0.30:
            col = (0.36, 0.42, 0.26)
        elif t < 0.36:
            col = (0.90, 0.90, 0.86)
        else:
            col = (0.72, 0.70, 0.66)
        return (0, tone(col, cel(n, 1.05, 0.88, 0.7)))
    specs = {"A": [((3.0, 2.4, 2.2), (0, 0, 0), 0.0)], "B": [((3.6, 1.8, 1.8), (0, 0, 0), 0.3), ((1.2, 1.0, 0.9), (2.0, 0.9, 0), 0.0)],
             "C": [((3.0, 2.4, 2.0), (0, 0, 0), 0.0)]}[var]
    for i, (sz, loc, tilt) in enumerate(specs):
        b = F.rock_bm(sz, 900 + i + ord(var), cuts=3, sub=2, amp=0.14, lip=0.06, flare=1.15, bury=0.15)
        if tilt:
            move(b, (0, 0, -0.25), Matrix.Rotation(tilt, 3, 'Y'))
        move(b, loc)
        if var == "C":
            for v in b.verts:   # gelgit çukuru: tepede çanak
                dxy = math.hypot(v.co.x - 0.2, v.co.y)
                if v.co.z > sz[2] * 0.6 and dxy < 0.7:
                    v.co.z -= (0.7 - dxy) * 0.5
            b, b2 = split(b, (-0.6, 0, 0), V((-1, 0.3, 0.2)).normalized())
            move(b2, (-0.35, -0.2, -0.15), Matrix.Rotation(0.25, 3, 'Y'), cent=(-1.2, 0, 0))
            a.add(b2, [m], lambda c, n, h=sz[2]: fn(c, n, h), smooth=True, tile=1.4, tag="broken")
            w = bmesh.new()
            wv = [w.verts.new((0.2 + math.cos(k * 0.5236) * 0.5, math.sin(k * 0.5236) * 0.45, sz[2] * 0.68)) for k in range(12)]
            w.faces.new(wv)
            bmesh.ops.triangulate(w, faces=w.faces)
            a.add(w, [m_w], lambda c, n: (0, (1, 1, 1)), col=False, tag="pool")
        b.normal_update()
        a.add(b, [m], lambda c, n, h=sz[2]: fn(c, n, h), smooth=True, tile=1.4, tag="rock%d" % i)
    return a.done()


def kirik_kirec(name, var):
    """kırık kireç (Girdap kıyısı): beyaz-gri köşeli kireçtaşı blok; dikey eklem yarıklarıyla bloklara ayrılmış, tepede
    erime olukları. A üç bloğa ayrılmış, B blokların biri yana yatmış, C paramparça (5 keskin parça)."""
    a = Asset(name); rnd = random.Random(101 + ord(var))
    base = (0.90, 0.89, 0.84)
    m = F.tex_vc_mat("M_kirik_kirec", "flora_rock", (1.1, 1.1, 1.06), normal=False)
    bm = F.rock_bm((3.2, 2.4, 2.0), 1000 + ord(var), cuts=12, sub=1, amp=0.05, lip=0.04, flare=1.08, bury=0.15, cut_lo=0.78, cut_hi=0.9)
    planes = [V((1, 0.1, 0)).normalized(), V((1, -0.15, 0)).normalized()]
    p1, rest = split(bm, (-0.5, 0, 0), planes[0])
    p2, p3 = split(rest, (0.55, 0, 0), planes[1])
    parts = [p1, p2, p3]
    if var == "C":
        pl3 = V((0.1, 1, 0.3)).normalized(); pl4 = V((0.2, 0.3, 1)).normalized()
        a1, a2 = split(p2, (0, 0, 0), pl3)
        b1, b2 = split(p3, (1.0, 0, 0.9), pl4)
        parts = [p1, a1, a2, b1, b2]
        planes += [pl3, pl4]
    offs = [(-0.12, 0, 0), (0, 0, 0), (0.12, 0.02, 0)] if var != "C" else [(-0.25, 0, 0), (0, -0.2, 0), (0.05, 0.25, -0.05), (0.3, 0, 0), (0.8, 0.4, -0.6)]
    for i, b in enumerate(parts):
        move(b, offs[i])
        if var == "B" and i == 2:
            move(b, (0.25, 0, -0.05), Matrix.Rotation(-0.35, 3, 'Y'), cent=(1.6, 0, 0))
        if var == "C" and i == 4:
            move(b, (0, 0, 0), Matrix.Rotation(0.6, 3, 'X'), cent=(1.6, 0.4, 0))
            for v in b.verts:
                v.co.z = max(v.co.z, -0.3)
        b.normal_update()

        def fn(c, n, b=b):
            f = fresh_fn(base, planes, 1.06)(c, n)
            if n.z > 0.8 and math.sin(c.x * 6 + c.y * 2) > 0.7:     # erime olukları (koyu çizgi)
                return (0, tone(base, 0.72))
            return f
        a.add(b, [m], fn, tile=1.3, tag="block%d" % i)
    return a.done()


def granit(name, var):
    """granit (Demir ülkesi): iri yuvarlak, benekli pembe-gri blok; bir yanından ince levha soyulur (kabuklanma).
    A kubbe blok + soyulan levha, B üst üste dengede iki blok (tor), C ikiye yarılmış + düşmüş levhalar."""
    a = Asset(name); rnd = random.Random(111 + ord(var))
    base = (0.80, 0.76, 0.74)
    m = F.tex_vc_mat("M_granit", "flora_rock", (1.0, 0.96, 0.95), normal=False)

    def fn(c, n):
        sp = 0.9 if noise.noise(c * 9.0) > 0.3 else 1.0
        return (0, tone(base, cel(n) * sp))
    if var == "B":
        b1 = F.rock_bm((2.8, 2.4, 1.8), 1101, cuts=2, sub=2, amp=0.12, bury=0.18)
        b2 = F.rock_bm((2.0, 1.7, 1.5), 1102, cuts=2, sub=2, amp=0.12, bury=0.0, flare=1.0)
        zt = max(v.co.z for v in b1.verts)
        move(b2, (0.5, 0.1, zt - 0.25), Matrix.Rotation(0.25, 3, 'Y'))
        a.add(b1, [m], fn, smooth=True, tile=1.6, tag="base")
        a.add(b2, [m], fn, smooth=True, tile=1.6, tag="top")
        return a.done()
    b = F.rock_bm((3.6, 3.0, 2.6), 1100 + ord(var), cuts=2, sub=2, amp=0.12, bury=0.16)
    sheet = bmesh.new()
    # soyulan levha: kayanın +X yanının dış kabuğundan ince kavisli parça (kendi kalınlığı 0,12 m)
    n_u, n_v = 5, 4
    grid = []
    for i in range(n_u):
        row = []
        for j in range(n_v):
            ang = -0.5 + 1.0 * i / (n_u - 1); zz = 0.2 + 1.3 * j / (n_v - 1)
            rr = 1.9 + (0.25 if var == "C" else 0.08) + 0.15 * (j / (n_v - 1))
            p = V((math.cos(ang) * rr, math.sin(ang) * rr, zz))
            row.append((sheet.verts.new(p), sheet.verts.new(p - V((math.cos(ang), math.sin(ang), 0)) * 0.12)))
        grid.append(row)
    for i in range(n_u - 1):
        for j in range(n_v - 1):
            sheet.faces.new((grid[i][j][0], grid[i + 1][j][0], grid[i + 1][j + 1][0], grid[i][j + 1][0]))
            sheet.faces.new((grid[i][j][1], grid[i][j + 1][1], grid[i + 1][j + 1][1], grid[i + 1][j][1]))
    rim = [grid[i][0] for i in range(n_u)] + [grid[n_u - 1][j] for j in range(1, n_v)] + \
          [grid[i][n_v - 1] for i in range(n_u - 2, -1, -1)] + [grid[0][j] for j in range(n_v - 2, 0, -1)]
    for k in range(len(rim)):
        a0, b0 = rim[k]; a1, b1_ = rim[(k + 1) % len(rim)]
        sheet.faces.new((a0, b0, b1_, a1))
    bmesh.ops.triangulate(sheet, faces=sheet.faces)
    bmesh.ops.recalc_face_normals(sheet, faces=sheet.faces)
    if var == "C":
        b, b2 = split(b, (0.0, 0, 0), V((0.2, 1, 0)).normalized())
        move(b2, (0, 0.35, 0), Matrix.Rotation(-0.08, 3, 'X'))
        a.add(b2, [m], fn, smooth=True, tile=1.6, tag="half")
        move(sheet, (0.6, 0, -0.1), Matrix.Rotation(0.5, 3, 'Y'), cent=(1.9, 0, 0))
    a.add(b, [m], fn, smooth=True, tile=1.6, tag="dome")
    a.add(sheet, [m], lambda c, n: (0, tone(base, 1.08 if n.length and abs(n.z) < 0.9 else 0.9)), tile=1.0, tag="sheet")
    return a.done()


def kum_dudagi(name, var):
    """kum dudağı (Rüzgâr ülkesi: 'rüzgâr altına küçük kum dili'): kumul sırtı; rüzgâra bakan (-X) yüz yatık ve dalga
    izli, rüzgâraltı (+X) dik kayma yüzü, sırtta keskin hafif taşan dudak. A düz sırt, B hilal (barkan), C çökmüş dudak."""
    a = Asset(name); rnd = random.Random(121 + ord(var))
    m = N.vc_mat("M_kum", (0.94, 0.84, 0.62), two_sided=False)
    nx, ny = 26, 14
    Lx, Ly = 7.0, 4.6
    bm = bmesh.new()
    vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            y = -Ly / 2 + Ly * j / ny
            yy = y / (Ly / 2)
            crest = 0.6 + (1.0 * yy * yy if var == "B" else 0.0)       # hilal: uçlar rüzgâraltına uzar
            ic = 18                                                     # ızgara sütunu sırta hizalı: sırt hep bir kenar çizgisi
            x = (-Lx / 2 + (crest + Lx / 2) * i / ic) if i <= ic else (crest + (Lx / 2 - crest) * (i - ic) / (nx - ic))
            hmax = 1.2 * (1 - yy * yy) ** 0.7
            if var == "C":
                hmax *= 0.8 + 0.25 * math.sin(yy * 5.0)
            t = max(0.0, (x + Lx / 2) / (crest + Lx / 2))
            zw = hmax * min(1.0, t) ** 1.6                        # rüzgâra bakan yatık yüz
            zl = hmax - max(0.0, x - crest) * math.tan(math.radians(32))   # kayma yüzü
            k_ = 0.18                                             # sırtta yumuşak birleşim (ızgaradan bağımsız, diş yok)
            z = min(zw, zl) - k_ * math.log(1 + math.exp(-abs(zw - zl) / k_)) if x > crest - 0.6 else zw
            if var != "C":
                z += 0.05 * math.exp(-((x - crest - 0.12) / 0.2) ** 2)      # hafif taşan dudak
            z = max(z, -0.12)
            row.append(bm.verts.new((x, y, z - 0.05)))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    bm.normal_update()

    def fn(c, n):
        k = max(0.0, min(1.0, (n.x - 0.12) / 0.35))       # rüzgâraltı kayma yüzü: yumuşak gölge tonu
        lo = (0.90, 0.78, 0.58); hi = (1.0, 0.93, 0.74)
        return (0, tuple(hi[i] + (lo[i] - hi[i]) * k for i in range(3)))
    a.add(bm, [m], fn, tile=2.0, tag="dune")
    return a.done()


# ======================================================================================================== kar / buz
def snow_mat():
    return N.vc_mat("M_kar", (1, 1, 1), rough=0.8, two_sided=False)


def ice_mat():
    return N.vc_mat("M_buz", (1, 1, 1), rough=0.12, two_sided=False)


def snow_fn(c, n):
    """kar cel: güneşe/üste bakan beyaz, gölge yüzü mavi (2 ton) + çok hafif üçüncü (alt)."""
    if n.z > 0.5:
        return (0, (0.97, 0.98, 1.0))
    if n.z > -0.1:
        return (0, (0.80, 0.86, 0.96))
    return (0, (0.68, 0.74, 0.88))


def blob_bm(size, seed, sub=2, amp=0.12, lee=0.0, ground=-0.12):
    """yumuşak kar kütlesi: ikosfer, rüzgâraltına (+X) uzayan kuyruk (lee), alt düz, zemine gömülü."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        n = v.co.normalized()
        j = 1 + amp * noise.noise(n * 1.8 + V((seed, 0, 0)))
        x = n.x * sx / 2 * j
        if n.x > 0:
            x *= 1 + lee
        z = n.z * sz * j * (1 - 0.35 * max(0.0, n.x) * lee)
        v.co = V((x, n.y * sy / 2 * j, z))
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, ground), plane_no=(0, 0, -1), clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def kar_yastigi(name, var):
    """kar yastığı (Kar / Ayaz ülkesi): yerdeki engeli (taş / çalı) örten yumuşak kar kütlesi; rüzgâr batıdan, batı yüzü
    süpürülmüş taş görünür, doğuya (+X) yumuşak kuyruk. A yuvarlak yastık, B rüzgârla uzamış, C eriyen: incelmiş, taş açılmış,
    çevresinde ıslak koyu halka."""
    a = Asset(name); rnd = random.Random(131 + ord(var))
    m_s = snow_mat()
    m_r = F.tex_vc_mat("M_kar_tas", "flora_rock", (1.0, 1.0, 1.04), normal=False)
    lee = {"A": 0.25, "B": 1.1, "C": 0.3}[var]
    hz = {"A": 0.75, "B": 0.62, "C": 0.38}[var]
    bm = blob_bm((2.2, 1.8, hz), 13 + ord(var), lee=lee)
    a.add(bm, [m_s], snow_fn, smooth=True, tag="snow")
    rk = F.rock_bm((0.9, 0.8, 0.75 if var != "C" else 0.85), 130 + ord(var), cuts=6, sub=1, amp=0.12)
    move(rk, (-0.75, 0.0, 0.0))
    a.add(rk, [m_r], lambda c, n: (0, tone((0.95, 0.95, 0.98), cel(n))), tile=1.0, tag="stone")
    if var == "C":
        w = bmesh.new()
        ring = [w.verts.new((math.cos(k * 0.392) * 1.32 * (1 + 0.1 * math.sin(k * 2.1)), math.sin(k * 0.392) * 1.12, 0.01)) for k in range(16)]
        w.faces.new(ring)
        bmesh.ops.triangulate(w, faces=w.faces)
        a.add(w, [N.vc_mat("M_islak_toprak", (1, 1, 1), two_sided=False)], lambda c, n: (0, (0.55, 0.50, 0.44)), col=False, tag="wet")
    return a.done()


def kar_dili(name, var):
    """kar dili (Kuzey): engelin (kaya) rüzgâraltında uzanan sivri kar kuyruğu; ortası sırtlı, uca doğru incelir, batıdaki
    kaya yüzü karsız. A düz dil, B kıvrık dil, C erimiş, parçalara bölünmüş."""
    a = Asset(name); rnd = random.Random(141 + ord(var))
    m_s = snow_mat()
    m_r = F.tex_vc_mat("M_kardili_tas", "flora_rock", (1.0, 1.0, 1.04), normal=False)
    rk = F.rock_bm((1.4, 1.3, 1.3), 140 + ord(var), cuts=7, sub=2, amp=0.14)
    move(rk, (-0.4, 0, 0))
    a.add(rk, [m_r], lambda c, n: (0, tone((0.95, 0.95, 0.98), cel(n))), tile=1.2, tag="stone")
    L = 5.0
    nx, ny = 16, 8
    bm = bmesh.new()
    vs = []
    for i in range(nx + 1):
        t = i / nx
        x = -0.1 + L * t
        yc = 0.0 if var != "B" else 0.9 * math.sin(t * math.pi * 0.9)
        Wd = 1.5 * (1 - t) ** 0.6 + 0.05
        Hh = 0.95 * (1 - t) ** 1.3
        if var == "C" and (0.35 < t < 0.45 or 0.7 < t < 0.78):
            Hh = -0.1
        row = []
        for j in range(ny + 1):
            u = -1 + 2 * j / ny
            z = Hh * (1 - abs(u) ** 1.6) - 0.08
            row.append(bm.verts.new((x, yc + u * Wd / 2, max(-0.1, z))))
        vs.append(row)
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    a.add(bm, [m_s], snow_fn, smooth=True, tag="tongue")
    # kayanın doğu (rüzgâraltı) dibine yaslanan kar (dilin başı)
    cap = blob_bm((1.0, 1.4, 0.95), 7 + ord(var), sub=2, lee=0.3)
    move(cap, (0.25, 0, 0))
    a.add(cap, [m_s], snow_fn, smooth=True, tag="head")
    return a.done()


def kar_cebi(name, var):
    """kar cebi (Demir ülkesi: 'kar ince, çatı ardında kalın'): kayaların arasındaki çukuru dolduran / kuzey (+Y, gölge)
    yüzüne yaslanan kar. A üç kaya arası dolu cep, B tek iri kayanın kuzey yüzüne yaslı kama, C eski cep: kirli, buzlu kabuk."""
    a = Asset(name); rnd = random.Random(151 + ord(var))
    m_s = snow_mat()
    m_r = F.tex_vc_mat("M_karcebi_tas", "flora_rock", (1.0, 1.0, 1.04), normal=False)
    if var == "B":
        rocks = [((3.0, 2.2, 2.4), (0, -0.6, 0))]
        snow = [((2.8, 1.6, 0.9), (0.2, 0.9, 0), 0.4)]
    else:
        rocks = [((1.6, 1.4, 1.3), (-1.1, 0, 0)), ((1.4, 1.5, 1.1), (1.0, 0.3, 0)), ((1.3, 1.2, 1.0), (0, 1.25, 0))]
        snow = [((2.0, 1.8, 0.55 if var == "A" else 0.4), (0, 0.35, 0), 0.2)]
    for i, (sz, loc) in enumerate(rocks):
        r = F.rock_bm(sz, 150 + i + ord(var), cuts=7, sub=2, amp=0.14)
        move(r, loc)
        a.add(r, [m_r], lambda c, n: (0, tone((0.95, 0.95, 0.98), cel(n))), tile=1.3, tag="rock%d" % i)
    dirty = var == "C"

    def sfn(c, n):
        mi, col = snow_fn(c, n)
        if dirty:
            k = noise.noise(c * 4.0)
            col = tone(col, 0.86) if k < 0.2 else (0.62, 0.58, 0.52)
            if n.z > 0.85:
                col = (0.80, 0.90, 0.96)        # buzlu kabuk
        return (0, col)
    for sz, loc, lee in snow:
        s = blob_bm(sz, 3 + ord(var), lee=lee)
        move(s, loc)
        a.add(s, [m_s], sfn, smooth=not dirty, tag="snow")
    return a.done()


def ice_fn(base=(0.74, 0.90, 0.98)):
    def f(c, n):
        band = 0.86 if math.sin(c.z * 7.0) > 0.6 else 1.0          # donma katmanları
        k = 1.05 if n.z > 0.55 else (0.86 if n.z > -0.2 else 0.66)
        return (0, tone(base, k * band))
    return f


def buz_cikmasi(name, var):
    """buz çıkması (Ayaz / Kuzey): yamaçtan / yerden çıkan katmanlı mavi buz kütlesi; çıkıntının altında sarkıtlar.
    A çıkıntılı sekme + sarkıtlar, B eğik levha, C kırılmış: kopan kırıklar yerde."""
    a = Asset(name); rnd = random.Random(161 + ord(var))
    m = ice_mat()
    sz = {"A": (3.4, 2.0, 2.2), "B": (3.8, 1.6, 1.6), "C": (3.0, 2.0, 1.8)}[var]
    bm = F.rock_bm(sz, 160 + ord(var), cuts=10, sub=1, amp=0.1, lip=0.18, flare=1.05, bury=0.18, cut_lo=0.7, cut_hi=0.9)
    if var == "B":
        move(bm, (0, 0, -0.3), Matrix.Rotation(0.35, 3, 'Y'))
    if var == "C":
        bm, b2 = split(bm, (0.6, 0, 0), V((1, 0.2, 0.4)).normalized())
        move(b2, (0.6, 0.2, -0.5), Matrix.Rotation(-0.6, 3, 'Y'), cent=(1.4, 0, 0))
        for v in b2.verts:
            v.co.z = max(v.co.z, -0.3)
        a.add(b2, [m], ice_fn(), tile=1.0, tag="shard")
    a.add(bm, [m], ice_fn(), tile=1.0, tag="body")
    if var != "B":      # sarkıtlar: dudağın altından aşağı keskin koniler
        ic = bmesh.new()
        zt = sz[2] * 0.62
        for j in range(7 if var == "A" else 3):
            x = rnd.uniform(-sz[0] * 0.35, sz[0] * 0.3); y = -sz[1] * 0.5 * 1.12
            Lc = rnd.uniform(0.35, 0.8)
            res = bmesh.ops.create_cone(ic, cap_ends=True, cap_tris=True, segments=5, radius1=0.0, radius2=rnd.uniform(0.06, 0.1), depth=Lc)
            for v in res["verts"]:
                v.co += V((x, y, zt - Lc / 2))
        bmesh.ops.triangulate(ic, faces=ic.faces)
        a.add(ic, [m], lambda c, n: (0, (0.86, 0.96, 1.0)), col=False, tag="icicles")
    return a.done()


def buz_tasi(name, var):
    """buz taşı (Ayaz ülkesi): kendi başına duran buz bloğu; yüzleri düz konkoidal kırık, kenarları keskin, içe doğru
    koyulaşan mavi. A bütün blok, B yarı gömülü eğik, C dört keskin parçaya bölünmüş."""
    a = Asset(name); rnd = random.Random(171 + ord(var))
    m = ice_mat()
    bm = F.rock_bm((2.0, 1.7, 1.8), 170 + ord(var), cuts=11, sub=1, amp=0.06, lip=0.0, flare=1.0, bury=0.15, cut_lo=0.65, cut_hi=0.85)
    if var == "B":
        move(bm, (0, 0, -0.35), Matrix.Rotation(0.5, 3, 'X'))
    base = (0.70, 0.88, 0.98)
    if var == "C":
        p1, p2 = split(bm, (0.1, 0, 0), V((1, 0.3, 0.2)).normalized())
        p1a, p1b = split(p1, (-0.3, 0.1, 0.6), V((0.2, 0.4, 1)).normalized())
        p2a, p2b = split(p2, (0.4, -0.2, 0.5), V((0.1, 1, 0.5)).normalized())
        offs = [(-0.3, 0, -0.05), (-0.9, 0.5, -0.6), (0.35, -0.2, 0), (0.9, 0.6, -0.5)]
        for i, b in enumerate((p1a, p1b, p2a, p2b)):
            move(b, offs[i], Matrix.Rotation(rnd.uniform(-0.4, 0.4), 3, 'Z'))
            for v in b.verts:
                v.co.z = max(v.co.z, -0.25)
            b.normal_update()
            a.add(b, [m], ice_fn(base), tile=1.0, tag="shard%d" % i)
        return a.done()
    a.add(bm, [m], ice_fn(base), tile=1.0, tag="block")
    return a.done()


FN = {"cakil": cakil, "tuf": tuf, "bazalt": bazalt, "yarik_tas": yarik_tas, "traverten": traverten, "tabakali_tas": tabakali_tas,
      "moren": moren, "kizil_sist": kizil_sist, "kiyi_tasi": kiyi_tasi, "kirik_kirec": kirik_kirec, "granit": granit,
      "kum_dudagi": kum_dudagi, "kar_yastigi": kar_yastigi, "kar_dili": kar_dili, "kar_cebi": kar_cebi,
      "buz_cikmasi": buz_cikmasi, "buz_tasi": buz_tasi}
KAYA = ["cakil", "tuf", "bazalt", "yarik_tas", "traverten", "tabakali_tas", "moren", "kizil_sist", "kiyi_tasi", "kirik_kirec", "granit", "kum_dudagi"]
KAR = ["kar_yastigi", "kar_dili", "kar_cebi", "buz_cikmasi", "buz_tasi"]
GROUND = {"kum_dudagi": (0.86, 0.76, 0.56), "tabakali_tas": (0.80, 0.70, 0.52), "kizil_sist": (0.62, 0.48, 0.38), "tuf": (0.66, 0.60, 0.48),
          "kiyi_tasi": (0.78, 0.74, 0.62), "kirik_kirec": (0.78, 0.74, 0.62), "moren": (0.62, 0.62, 0.58), "traverten": (0.50, 0.56, 0.36)}


def build_type(t):
    glbs = []
    for var in "ABC":
        name = "flora_%s_%s" % (t, var)
        FN[t](name, var)
        glbs.append(os.path.join(K.OUT_GLB, name + ".glb"))
    ground = (0.86, 0.89, 0.95) if t in KAR else GROUND.get(t, (0.45, 0.55, 0.32))
    F.catalog("flora_" + t, glbs, ["A", "B", "C"], ground=ground, views=((20, 14), (30, 42)), frame=0)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv or argv == ["all"]:
        types = KAYA + KAR
    elif argv == ["kaya"]:
        types = KAYA
    elif argv == ["kar"]:
        types = KAR
    else:
        types = argv
    for t in types:
        build_type(t)
