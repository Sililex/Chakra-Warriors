"""Sunagakure (Kum Köyü) ortak yapı taşları. asset_kit / big_kit / _prop_anim üstüne kurulur, onları değiştirmez.

Kaynak ortak tasarımı (refs/suna/*.jpg, refs/suna/extra, refs/suna_hospital, köyler/Kazekage_Residence):
- Kerpiç TAMBUR (silindir) gövdeler üst üste katlar; katlar arasında dışa şişkin YUVARLAK SİLME (yastık halka).
- Üst: yumuşak kubbe ya da kenarı kalkık düz teras; kubbe tepesinde küçük topuz / baca (havalandırma).
- Pencereler: duvara gömülü koyu dikdörtgen sıra (iki silme arası bant) ya da kalın çerçeveli yuvarlak delik.
- Renk: kum sarısı → altın okr → açık kiremit; sıva lekeli (M_plaster dokusu renklendirilerek).
Yerel çerçeve: duvar noktasında u = teğet (dışarıdan bakana sağ), v = yukarı, d = dışa normal.
"""
import math, os, bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import big_kit as BK
import _prop_anim as A

R_MAX = 0.16        # rıht üst sınırı
TREAD = 0.34
LAND = 2.4
RAIL = 1.1

TONES = {   # kum sarısı → açık kiremit
    "sand": (0.86, 0.68, 0.38),
    "ochre": (0.82, 0.60, 0.28),
    "honey": (0.84, 0.56, 0.30),
    "apricot": (0.84, 0.50, 0.32),
    "tile": (0.78, 0.43, 0.30),
}
TEX_MEAN = {"M_plaster": (0.90, 0.839, 0.709), "M_wood": (0.351, 0.237, 0.149), "M_wood_light": (0.632, 0.492, 0.334),
            "ground_sand": (0.864, 0.739, 0.525), "ground_rock": (0.494, 0.472, 0.436),
            "ground_paving": (0.691, 0.671, 0.629)}


def tmat(name, tex, rgb, rough=0.9, normal=True):
    """Doku varsa (_tmp/assets/tex/<tex>.png) renklendirilmiş dokulu malzeme, yoksa düz renk."""
    p = os.path.join(K.TEX_DIR, tex + ".png")
    if os.path.exists(p) and tex in TEX_MEAN:
        mean = TEX_MEAN[tex]
        tint = tuple(min(1.0, c / mm) for c, mm in zip(rgb, mean))
        return K.mat_tex(name, tex, rough=rough, normal=normal, tint=tint)
    return K.mat(name, rgb, rough=rough)


def setup(name):
    K.reset()
    K.mat("_ground", (0.66, 0.52, 0.34))   # görüntüde kum zemin (glb'ye girmez)
    root = K.root(name)
    return root, BK.Geo(root)


def mats(tone="sand"):
    c = TONES[tone]
    d = tuple(x * 0.80 for x in c)
    return dict(
        wall=tmat("M_adobe_" + tone, "M_plaster", c),
        band=tmat("M_adobe_" + tone + "_dark", "M_plaster", d),
        dark=K.mat("M_window_dark", (0.10, 0.08, 0.07), rough=1.0),
        wood=tmat("M_wood_suna", "M_wood", (0.42, 0.28, 0.17)),
        lat=tmat("M_wood_lattice", "M_wood_light", (0.55, 0.40, 0.25)),
        iron=K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6),
        step=tmat("M_adobe_" + tone + "_step", "M_plaster", tuple(x * 0.9 for x in c)),
    )


# ------------------------------------------------------------------ çerçeveler
def wframe(cx, cy, r, ang, z=0.0):
    c, s = math.cos(ang), math.sin(ang)
    return Matrix(((-s, 0, c, cx + r * c), (c, 0, s, cy + r * s), (0, 1, 0, z), (0, 0, 0, 1)))


def pframe(origin, normal):
    n = Vector(normal).normalized(); up = Vector((0, 0, 1))
    t = up.cross(n).normalized()
    o = Vector(origin)
    return Matrix(((t.x, 0, n.x, o.x), (t.y, 0, n.y, o.y), (t.z, 1, n.z, o.z), (0, 0, 0, 1)))


def L(M, u, v, d):
    return M @ Vector((u, v, d))


def lbox(G, m, M, c, s, col=False):
    xa = M.col[0].xyz; ya = M.col[1].xyz
    return G.obox(m, L(M, *c), xa, ya, s, col)


def oprism(G, m, M, pts_uv, d0, d1, col=False):
    bm = G._bm(m, col)
    a = [bm.verts.new(L(M, u, v, d0)) for u, v in pts_uv]
    b = [bm.verts.new(L(M, u, v, d1)) for u, v in pts_uv]
    bm.faces.new(list(reversed(a))); bm.faces.new(b)
    n = len(pts_uv)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))


def olathe(G, m, M, prof, segs=16, col=False, smooth=True):
    rings = G.lathe(m, 0, 0, prof, segs, col=col, smooth=smooth)
    for ring in rings:
        for v in ring:
            v.co = M @ v.co   # lathe ekseni (Z) → yerel d (dış normal)


def ztf(M, verts):
    for v in verts:
        v.co = M @ v.co


# ------------------------------------------------------------------ gövde parçaları
def drum(G, m, cx, cy, r, z0, z1, segs=40, col=True, r_in=None, a0=0.0, a1=2 * math.pi):
    """Dolu tambur (r_in verilirse kalın kabuk)."""
    ri = 0.0 if r_in is None else r_in
    G.lathe(m, cx, cy, [(ri, z0), (r, z0), (r, z1), (ri, z1)], segs, a0, a1, col=col)


def cushion(G, m, cx, cy, r, z, h=0.45, out=0.32, segs=40, col=True, a0=0.0, a1=2 * math.pi, arc=6):
    """Katlar arası yastık silme: dışa şişkin yarım yuvarlak halka."""
    prof = [(r - 0.1, z - h / 2)]
    for k in range(arc + 1):
        a = -math.pi / 2 + math.pi * k / arc
        prof.append((r + out * 0.25 + out * 0.75 * math.cos(a), z + h / 2 * math.sin(a)))
    prof.append((r - 0.1, z + h / 2))
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    G.lathe(m, cx, cy, prof, segs if full else max(2, int(segs * (a1 - a0) / (2 * math.pi))), a0, a1, col=col)


def dome(G, m, cx, cy, rb, z0, rise, segs=40, col=True, top_r=0.0, squash=1.0, n=8):
    """Yumuşak kubbe (dört çeyrek elips). top_r>0: tepede düz daire (baca / teras oturur)."""
    prof = [(0.0, z0)]
    for k in range(n + 1):
        a = math.pi / 2 * k / n
        r = rb * math.cos(a) ** squash
        if r < top_r and k > 0:
            prof.append((top_r, z0 + rise * math.sin(math.acos(min(1, (top_r / rb) ** (1 / squash))))))
            break
        prof.append((r, z0 + rise * math.sin(a)))
    zt = prof[-1][1]
    if prof[-1][0] > 1e-4:
        prof.append((0.0, zt))
    G.lathe(m, cx, cy, prof, segs, col=col)
    return zt


def vent(G, M_, cx, cy, z, r=0.35, h=0.55):
    """Kubbe tepesi havalandırma: içi boş baca (gerçek delik, dipte koyu), 4 dikme üstünde kapak (arada açık yarık)."""
    w, dk = M_["wall"], M_["dark"]
    G.lathe(w, cx, cy, [(r - 0.09, z - 0.4), (r, z - 0.4), (r + 0.04, z + h - 0.05), (r, z + h), (r - 0.09, z + h)], 16)
    G.lathe(dk, cx, cy, [(0, z - 0.35), (r - 0.085, z - 0.35), (r - 0.085, z - 0.3), (0, z - 0.3)], 12)   # kuyu dibi
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        G.box(w, (cx + (r - 0.04) * math.cos(a), cy + (r - 0.04) * math.sin(a), z + h + 0.13), (0.09, 0.09, 0.26))
    zc = z + h + 0.26
    G.lathe(w, cx, cy, [(0, zc), (r + 0.12, zc), (r + 0.14, zc + 0.06), (r * 0.6, zc + 0.2), (0, zc + 0.22)], 16)


def knob(G, m, cx, cy, z, r):
    """Kubbe tepesi topuzu (hastane / Kazekage kaynağındaki toplar)."""
    G.sphere(m, (cx, cy, z + r * 0.8), r, segs=16, rings=10)


def window_band(G, M_, cx, cy, r, z0, z1, angs, half, depth=0.28, mull=True, segs_per=3, wall_key="wall"):
    """İki silme arası pencere bandı: pencereler duvara gerçekten gömülü (koyu dip + yan söveler), ahşap kayıt."""
    w, dk = M_[wall_key], M_["dark"]
    ri = r - 0.7
    angs = sorted(angs)
    n = len(angs)
    for i in range(n):
        a = angs[i]; b = angs[(i + 1) % n] + (2 * math.pi if i == n - 1 else 0)
        if b - a - 2 * half > 1e-3:
            G.lathe(w, cx, cy, [(ri, z0), (r, z0), (r, z1), (ri, z1)], max(2, int((b - a) / 0.12)), a + half, b - half, col=True)
        G.lathe(dk, cx, cy, [(ri, z0), (r - depth, z0), (r - depth, z1), (ri, z1)], segs_per, a - half, a + half)
        if mull:
            M = wframe(cx, cy, r - depth + 0.05, a, 0)
            lbox(G, M_["lat"], M, (0, (z0 + z1) / 2, 0.0), (0.06, z1 - z0, 0.08))
            lbox(G, M_["lat"], M, (0, (z0 + z1) / 2, 0.0), (2 * half * r, 0.05, 0.06))


def round_window(G, M_, M, ri=0.32, lattice=True, frame_key="wall"):
    """Kalın yuvarlak çerçeveli pencere: duvardan 0,2 taşan söve, koyu iç, çapraz ahşap kafes."""
    prof = [(ri, -0.12), (ri + 0.15, -0.12), (ri + 0.2, 0.04), (ri + 0.15, 0.17), (ri + 0.05, 0.21), (ri, 0.19)]
    olathe(G, M_[frame_key], M, prof, 16)
    olathe(G, M_["dark"], M, [(0, -0.12), (ri + 0.02, -0.12), (ri + 0.02, 0.025), (0, 0.025)], 16)
    if lattice:
        for k in (-1, 0, 1):
            u = k * ri * 0.5
            ln = 2 * math.sqrt(max(ri * ri - u * u, 0.01))
            lbox(G, M_["lat"], M, (u, 0, 0.07), (0.04, ln, 0.05))
            lbox(G, M_["lat"], M, (0, u, 0.07), (ln, 0.04, 0.05))


def arch_pts(w, h, n=10, off=0.0):
    """Kemerli açıklık dış hattı (alt orta = 0,0): dikdörtgen + yarım daire."""
    hs = h - w / 2
    rr = w / 2 + off
    pts = [(-rr, -off if off < 0 else 0.0), (rr, -off if off < 0 else 0.0)]
    for k in range(n + 1):
        a = math.pi * k / n
        pts.append((rr * math.cos(a), hs + rr * math.sin(a)))
    return pts


def arch_door(G, M_, M, w=1.1, h=2.2, depth=0.4, t=0.32):
    """Kemerli kalın ahşap kapı, kalın kerpiç söve içinde (kapı yüzü sövenin 'depth' kadar gerisinde)."""
    wall = M_["wall"]
    hs = h - w / 2
    # söve: iki ayak + kemer dilimleri (duvar içinden -0,3'ten dışa depth'e)
    for s in (-1, 1):
        oprism(G, wall, M, [(s * w / 2, 0), (s * (w / 2 + t), 0), (s * (w / 2 + t), hs), (s * w / 2, hs)], -0.35, depth, col=True)
    n = 10
    for k in range(n):
        a0 = math.pi * k / n; a1 = math.pi * (k + 1) / n
        ri, ro = w / 2, w / 2 + t
        pts = [(ri * math.cos(a0), hs + ri * math.sin(a0)), (ro * math.cos(a0), hs + ro * math.sin(a0)),
               (ro * math.cos(a1), hs + ro * math.sin(a1)), (ri * math.cos(a1), hs + ri * math.sin(a1))]
        oprism(G, wall, M, pts, -0.35, depth, col=True)
    # kapı kanadı (kalın ahşap, kemerli)
    oprism(G, M_["wood"], M, arch_pts(w, h), -0.1, 0.06, col=True)
    for k in range(-2, 3):   # tahta aralıkları
        u = k * w / 5
        top = hs + math.sqrt(max((w / 2) ** 2 - u * u, 0)) - 0.03
        lbox(G, M_["dark"], M, (u + w / 10, top / 2, 0.062), (0.02, top, 0.01)) if k < 2 else None
    for zb in (0.35, hs - 0.1):   # demir kuşak + çiviler
        lbox(G, M_["iron"], M, (0, zb, 0.08), (w - 0.08, 0.07, 0.04))
        for k in range(5):
            G.sphere(M_["iron"], tuple(L(M, -w / 2 + 0.12 + k * (w - 0.24) / 4, zb, 0.11)), 0.025, segs=6, rings=4)
    G.sphere(M_["iron"], tuple(L(M, w * 0.3, 1.0, 0.12)), 0.05, segs=8, rings=5)   # tokmak
    # eşik
    lbox(G, M_["step"], M, (0, 0.06, depth / 2 + 0.1), (w + 2 * t + 0.2, 0.12, depth + 0.6), col=True)


def capsule_slot(G, M_, M, w, h, holes, frame_key="band", hole_w=None, plate=True, tsegs=6):
    """Kazekage kaynağındaki yatay kapsül pencere: kabarık yuvarlak çerçeve + içinde dikdörtgen gömme delik sırası."""
    rr = h / 2
    pts = []
    for k in range(9):
        a = -math.pi / 2 + math.pi * k / 8
        pts.append(Vector((w / 2 - rr + rr * math.cos(a), rr * math.sin(a), 0.0)))
    for k in range(9):
        a = math.pi / 2 + math.pi * k / 8
        pts.append(Vector((-w / 2 + rr + rr * math.cos(a), rr * math.sin(a), 0.0)))
    pts.append(pts[0])
    wp = [M @ (p + Vector((0, 0, 0.08))) for p in pts]
    G.tube(M_[frame_key], wp, 0.11, segs=tsegs, cap=False)
    # iç levha (duvar rengi) + koyu delikler (levhadan içe gömülü)
    inner = [(p.x * (1 - 0.18 / (w / 2)), p.y * 0.7) for p in pts[:-1]]
    if plate:
        oprism(G, M_["wall"], M, inner, -0.2, 0.02)
    hw = hole_w or (w - h) / holes * 0.55
    for k in range(holes):
        u = -w / 2 + rr + (w - h) * (k + 0.5) / holes
        lbox(G, M_["dark"], M, (u, 0, 0.0), (hw, h * 0.42, 0.06))
        lbox(G, M_["band"], M, (u, -h * 0.25, 0.045), (hw + 0.05, 0.035, 0.03))   # alt denizlik çizgisi


def kanji(G, m, M, strokes, scale, w, d=0.12, z=0.0, seg_max=1e9):
    """Kabartma yazı: strokes [((u0,v0),(u1,v1)),...] -1..1 birim, M yerel düzlemi üstünde."""
    for p0, p1 in strokes:
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * scale
        nseg = max(1, int(math.ceil(ln / seg_max)))   # eğri yüzeye sarılacaksa kısa parçalar
        for k in range(nseg):
            t0, t1 = k / nseg, (k + 1) / nseg
            q0 = (p0[0] + (p1[0] - p0[0]) * t0, p0[1] + (p1[1] - p0[1]) * t0)
            q1 = (p0[0] + (p1[0] - p0[0]) * t1, p0[1] + (p1[1] - p0[1]) * t1)
            a = L(M, q0[0] * scale, q0[1] * scale, z + d / 2)
            b = L(M, q1[0] * scale, q1[1] * scale, z + d / 2)
            G.seg_box(m, a, b, w, d, up=tuple(M.col[2].xyz))
        G.sphere(m, tuple(L(M, p0[0] * scale, p0[1] * scale, z + d / 2)), w * 0.5, segs=8, rings=4, scale=(1, 1, 1))
        G.sphere(m, tuple(L(M, p1[0] * scale, p1[1] * scale, z + d / 2)), w * 0.5, segs=8, rings=4)


KANJI_KAZE = [   # 風
    ((-0.55, 0.85), (0.55, 0.85)),                       # üst yatay
    ((-0.55, 0.85), (-0.6, 0.0)), ((-0.6, 0.0), (-0.85, -0.8)),   # sol ayak (aşağıda sola kıvrılır)
    ((0.55, 0.85), (0.55, -0.55)), ((0.55, -0.55), (0.75, -0.78)), ((0.75, -0.78), (0.92, -0.6)),  # sağ ayak + kanca
    ((0.25, 0.62), (-0.3, 0.48)),                        # iç eğik çentik (丿)
    ((-0.32, 0.28), (0.32, 0.28)), ((-0.32, 0.28), (-0.32, -0.15)), ((0.32, 0.28), (0.32, -0.15)),
    ((-0.32, -0.15), (0.32, -0.15)),                     # 虫 kutusu
    ((0.0, 0.45), (0.0, -0.62)),                         # orta dikey
    ((-0.4, -0.62), (0.38, -0.55)),                      # alt yatay
    ((0.22, -0.4), (0.4, -0.66)),                        # nokta
]
KANJI_I = [   # 医
    ((-0.75, 0.8), (0.75, 0.8)), ((-0.75, 0.8), (-0.75, -0.8)), ((-0.75, -0.8), (0.8, -0.8)),   # 匚
    ((-0.15, 0.62), (-0.42, 0.32)), ((-0.25, 0.48), (0.45, 0.48)),                              # 矢 üstü
    ((-0.5, 0.15), (0.6, 0.15)),                                                                  # 矢 yatay
    ((0.05, 0.48), (0.0, 0.05)), ((0.0, 0.05), (-0.45, -0.55)), ((0.05, 0.0), (0.55, -0.55)),     # 矢 bacakları
]


# ------------------------------------------------------------------ helezon merdiven (tambur dış duvarına oyulmuş)
def helix_stair(G, root, M_, cx, cy, r_wall, width, a_start, z_top, sign=1, tag="hs", slab=None):
    """Tambur çevresinde dolu kerpiç basamaklar (altı dolu, duvara kaynaşık), ≤12 rıhtta 2,4 m sahanlık, dış kenarda
    1,1 m kerpiç korkuluk; yürüme için helezon rampa (-colonly). Döndürür: varış açısı."""
    n = int(math.ceil(z_top / R_MAX - 1e-6))
    R = z_top / n
    rm = r_wall + width * 0.5
    dA = TREAD / rm
    dL = LAND / rm
    nf = int(math.ceil(n / 12.0))
    flights = [n // nf + (1 if i < n % nf else 0) for i in range(nf)]
    a = a_start; z = 0.0
    ro = r_wall + width
    path = [(a, 0.0)]
    pr_pts = []
    for fi, k in enumerate(flights):
        for i in range(k):
            z += R
            a0, a1 = (a, a + sign * dA) if sign > 0 else (a - dA, a)
            zb = 0.0 if slab is None else max(0.0, z - slab)
            G.lathe(M_["step"], cx, cy, [(r_wall - 0.3, zb), (ro, zb), (ro, z), (r_wall - 0.3, z)], 2, min(a0, a1), max(a0, a1), col=slab is not None and zb > 0)
            G.lathe(M_["band"], cx, cy, [(ro - 0.02, z - 0.04), (ro + 0.03, z - 0.04), (ro + 0.03, z + 0.0), (ro - 0.02, z)], 2, min(a0, a1), max(a0, a1))
            a += sign * dA
            path.append((a, z))
        if fi < len(flights) - 1:   # sahanlık
            a0, a1 = (a, a + sign * dL) if sign > 0 else (a - dL, a)
            zb = 0.0 if slab is None else max(0.0, z - slab)
            G.lathe(M_["step"], cx, cy, [(r_wall - 0.3, zb), (ro, zb), (ro, z), (r_wall - 0.3, z)], 6, min(a0, a1), max(a0, a1))
            a += sign * dL
            path.append((a, z))
    # dış kenar korkuluğu: basamak burunlarına paralel eğimli kerpiç duvar (1,1 m), tek parça helezon
    bmr = G._bm(M_["wall"], True)
    rows = []
    for j, (aa, zz) in enumerate(path):
        zt = (zz if j else R) + RAIL
        zb = max(0.0, zz - R - 0.3) if slab is None else max(0.0, zz - R - 0.25)
        rows.append([bmr.verts.new((cx + rr * math.cos(aa), cy + rr * math.sin(aa), z_)) for rr, z_ in
                     ((ro - 0.18, zb), (ro + 0.02, zb), (ro + 0.02, zt - 0.06), (ro - 0.02, zt), (ro - 0.16, zt), (ro - 0.18, zt - 0.06))])
    for i in range(len(rows) - 1):
        for kq in range(6):
            l = (kq + 1) % 6
            f = bmr.faces.new((rows[i][kq], rows[i][l], rows[i + 1][l], rows[i + 1][kq])); f.smooth = True
    bmr.faces.new(rows[0][::-1]); bmr.faces.new(rows[-1])
    # yürüme rampası: basamak burunlarından geçen helezon şerit
    bm = bmesh.new()
    rows = []
    for (aa, zz) in path:
        rows.append([bm.verts.new((cx + rr * math.cos(aa), cy + rr * math.sin(aa), zz + dz)) for rr, dz in
                     ((r_wall - 0.05, 0), (ro - 0.2, 0), (ro - 0.2, -0.3), (r_wall - 0.05, -0.3))])
    for i in range(len(rows) - 1):
        for k in range(4):
            l = (k + 1) % 4
            bm.faces.new((rows[i][k], rows[i][l], rows[i + 1][l], rows[i + 1][k]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(tag); bm.to_mesh(me); bm.free()
    K._link(bpy.data.objects.new(tag + "-colonly", me), root)
    print("HELIX", tag, "risers=%d R=%.3f flights=%s arc_deg=%.0f" % (n, R, flights, math.degrees(abs(a - a_start))))
    return a, R, n


def parapet_ring(G, m, cx, cy, r, z, h=RAIL, t=0.25, gaps=(), segs=40):
    """Teras kenarı kerpiç korkuluk; gaps: [(a0,a1)] boş bırakılan açı aralıkları (merdiven varışı, köprü ucu)."""
    prof = [(r - t, z - 0.05), (r, z - 0.05), (r + 0.03, z + h - 0.12), (r - 0.02, z + h), (r - t + 0.03, z + h), (r - t, z + h - 0.1)]
    if not gaps:
        G.lathe(m, cx, cy, prof, segs, col=True)
        return
    gs = sorted([(a0 % (2 * math.pi), (a0 % (2 * math.pi)) + (a1 - a0)) for a0, a1 in gaps])
    cur = gs[0][1]
    for i in range(len(gs)):
        nxt = gs[(i + 1) % len(gs)][0] + (2 * math.pi if i == len(gs) - 1 else 0)
        if nxt - cur > 0.02:
            G.lathe(m, cx, cy, prof, max(2, int(segs * (nxt - cur) / (2 * math.pi))), cur, nxt, col=True)
        cur = gs[(i + 1) % len(gs)][1] + (2 * math.pi if i == len(gs) - 1 else 0)


# ------------------------------------------------------------------ UV + bitiş
def box_uv(root, scale=2.5):
    """Dokulu malzemeler için dünya koordinatlı kutu izdüşümü UV (kerpiç lekesi binada sürekli)."""
    for o in root.children_recursive:
        if o.type != 'MESH' or o.name.endswith("-colonly"):
            continue
        me = o.data
        bm = bmesh.new(); bm.from_mesh(me)
        uv = bm.loops.layers.uv.verify()
        mw = o.matrix_world
        for f in bm.faces:
            n = (mw.to_3x3() @ f.normal)
            ax = max(range(3), key=lambda i: abs(n[i]))
            for lp in f.loops:
                p = mw @ lp.vert.co
                if ax == 0:
                    lp[uv].uv = (p.y / scale, p.z / scale)
                elif ax == 1:
                    lp[uv].uv = (p.x / scale, p.z / scale)
                else:
                    lp[uv].uv = (p.x / scale, p.y / scale)
        bm.to_mesh(me); bm.free()


def report(root):
    lo, hi = K._bounds(root)
    t = BK.eval_tris(root)
    print("SUNA_STATS", root.name, "tris=%d" % t, "size=%.1fx%.1fx%.1f" % tuple(hi - lo))


# ------------------------------------------------------------------ tabakalı kumtaşı (krater duvarı / geçit)
def rock_mats():
    return [tmat("M_sandstone_a", "M_plaster", (0.87, 0.75, 0.53)),
            tmat("M_sandstone_b", "M_plaster", (0.83, 0.69, 0.47)),
            tmat("M_sandstone_c", "M_plaster", (0.77, 0.62, 0.42))]


def strata(G, mats_, width, height, depth, inset_fn, seed=1, Mx=None, step=1.0, cracks=(), hollows=(), periodic=True,
           top_y=None, breaks=(), shared_amp=1.6, lean=0.45, amp_scale=1.0, rough=0.0):
    """Tabakalı kaya kütlesi: yerel X boyunca 'width' (−w/2..w/2), ön yüz −Y'ye bakar (y = inset), arka y = depth.
    inset_fn(z) → tabaka ön yüzünün geri çekilmesi (basamaklı sekiler buradan). Sert tabakalar öne çıkar, yumuşaklar
    oyulur (yatay rüzgâr oyukları). periodic: dalgalar genişlikte tam devirli → modül uç uca dikişsiz.
    cracks: [(x, z0, z1, derinlik)] dikey yarıklar; hollows: [(x, z0, z1, yarı_genişlik, derinlik)] rüzgâr oyukları.
    Döndürür: [(z0, z1, ön_y_ortalama)] tabaka listesi."""
    import random
    rnd = random.Random(seed)
    z = 0.0
    layers = []
    k = 0
    while z < height - 0.01:
        th = min(rnd.uniform(1.6, 3.8), height - z)
        if height - z - th < 1.0:
            th = height - z
        for b in breaks:
            if z + 0.01 < b < z + th:
                th = b - z
                break
        hard = (k % 2 == 0)
        layers.append((z, z + th, hard))
        z += th; k += 1
    n = max(4, int(round(width / step)))
    out = []
    # düşey süreklilik: tüm tabakalarda ortak payanda / oluk dalgası (kayanın dikey yüzleri), tabaka başına küçük sapma
    sh = [(shared_amp * rnd.uniform(0.5, 1.0), rnd.randint(1, 3), rnd.uniform(0, 6.28)) for _ in range(2)] + \
         [(shared_amp * 0.4, rnd.randint(4, 7), rnd.uniform(0, 6.28))]
    for li, (z0, z1, hard) in enumerate(layers):
        cyc = [rnd.randint(1, 4) for _ in range(3)]
        ph = [rnd.uniform(0, 6.28) for _ in range(3)]
        amp = [rnd.uniform(0.15, 0.5) * amp_scale for _ in range(3)]
        base = inset_fn(z0 + 0.01) + (0.0 if hard else rnd.uniform(0.7, 1.3))
        pts = []
        for i in range(n + 1):
            x = -width / 2 + width * i / n
            t = (x + width / 2) / width
            y = base + sum(a * math.sin(2 * math.pi * c * t + p) for a, c, p in zip(amp, cyc, ph)) * 0.6 \
                + sum(a * math.sin(2 * math.pi * c * t + p) for a, c, p in sh)
            for cx_, c0, c1, cd in cracks:
                if c0 <= z0 < c1 and abs(x - cx_) < 0.9:
                    y += cd * (1 - abs(x - cx_) / 0.9)
            for hx, h0, h1, hw, hd in hollows:
                if h0 <= z0 < h1 and abs(x - hx) < hw:
                    y += hd * math.cos(math.pi / 2 * (x - hx) / hw)
            if periodic and i in (0, n):
                y = base
            pts.append((x, y))
        yb = depth if top_y is None else top_y
        if rough > 0.0:
            # uç ve arka yüzler de kırık: tabaka başına farklı geri çekilme + girinti (düz kesik görünmesin)
            r2 = random.Random(seed * 131 + li)
            ev = [rough * r2.uniform(0.3, 1.0) * (1.0 if hard else 1.7) for _ in range(2)]
            pts[0] = (pts[0][0] + ev[0], pts[0][1]); pts[-1] = (pts[-1][0] - ev[1], pts[-1][1])
            ne = 6
            right = []
            for q in range(1, ne):
                yy = pts[-1][1] + (yb - pts[-1][1]) * q / ne
                right.append((width / 2 - ev[1] - rough * r2.uniform(0.0, 0.9) - (0.6 * rough if (q % 3 == 1 and not hard) else 0), yy))
            back = []
            nb_ = max(4, int(width / 3.0))
            bb = rough * r2.uniform(0.2, 0.8) * (1.0 if hard else 1.6)
            for q in range(nb_ + 1):
                xx = width / 2 - ev[1] - (width - ev[0] - ev[1]) * q / nb_
                back.append((xx, yb - bb - rough * 0.6 * (0.5 + 0.5 * math.sin(q * 1.9 + li * 2.3))))
            left = []
            for q in range(1, ne):
                yy = yb + (pts[0][1] - yb) * q / ne
                left.append((-width / 2 + ev[0] + rough * r2.uniform(0.0, 0.9) + (0.6 * rough if (q % 3 == 2 and not hard) else 0), yy))
            poly = pts + right + back + left
        else:
            poly = pts + [(width / 2, yb), (-width / 2, yb)]
        # üst kenar 'lean' kadar geride (aşınmış yuvarlak omuz); periyodik uçlarda da aynı → dikişsiz
        lean_l = lean * (1.0 if hard else 0.5) * min(1.0, (z1 - z0) / 2.0)
        bm = G._bm(mats_[li % len(mats_)], True)
        bot = [bm.verts.new((x, y, z0)) for x, y in poly]
        top = [bm.verts.new((x, y + (lean_l if i <= n else 0.0), z1)) for i, (x, y) in enumerate(poly)]
        bm.faces.new(list(reversed(bot))); bm.faces.new(top)
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            bm.faces.new((bot[i], bot[j], top[j], top[i]))
        vs = bot + top
        if Mx is not None:
            ztf(Mx, vs)
        out.append((z0, z1, base))
    return out


# ------------------------------------------------------------------ rüzgârda salınan bezler (tek iskelet, tek "<asset>_loop")
WIND = Vector((1.0, 0.0, 0.0))   # tüm Suna assetlerinde rüzgâr +X yönüne eser (bayraklar +X'e uçar)
N_LOOP = 240                      # 4 sn @ 60 FPS


class Anim:
    """Bez / bayrak / asılı parça kemikleri. Kullanım: a = Anim(root, NAME); a.hang(...); a.flag(...); a.billow(...);
    a.rigid(...); a.done() → bağlar + anahtarlar. Hepsi tam sayı devirli sinüs → kare 0 = kare N."""

    def __init__(self, root, name):
        self.root = root
        self.rig = A.Rig(root, name)
        self.rig.bone("root", (0, 0, 0), (0, 0, 0.5))
        self.binds = []
        self.poses = []

    def hang(self, name, top, w, h, mats_, mat_fn=None, axis='X', ncol=2, nb=4, amp=7.0, cyc=2, phase=0.0,
             thick=0.008, nu=6, nv=10, gust=1.0):
        """Üst kenarı sabit asılı bez (perde, kilim, tente saçağı). axis = bezin genişlik yönü."""
        x, y, z = top
        o = A.cloth(self.root, name, w, h, nu, nv, mats_, mat_fn=mat_fn, origin=(0, 0, 0), thick=thick)
        if axis == 'Y':
            o.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z'))
        o.data.transform(Matrix.Translation((x, y, z)))
        dirv = Vector((1, 0, 0)) if axis == 'X' else Vector((0, 1, 0))
        chains = []
        for c in range(ncol):
            t = c / (ncol - 1) if ncol > 1 else 0.5
            p = Vector(top) + dirv * (-w / 2 + 0.04 + (w - 0.08) * t)
            chains.append(self.rig.chain("%s_c%d_" % (name, c), tuple(p), (0, 0, -1), h, nb, parent="root",
                                         roll_z=(0, 1, 0) if axis == 'X' else (1, 0, 0)))
        o0 = Vector(top)

        def fn(p, o0=o0, dirv=dirv):
            a = ((p - o0).dot(dirv) + w / 2 - 0.04) / max(w - 0.08, 1e-3) * (ncol - 1)
            k = (o0.z - p.z) / (h / nb)
            return a, k
        self.binds.append(("grid", o, chains, fn))
        sgn = 1.0 if axis == 'X' else -1.0

        def pose(f, ph):
            out = {}
            for c, ch in enumerate(chains):
                sp = phase + c * 0.45
                for i, b in enumerate(ch):
                    lag = i * 0.8
                    rx = math.radians(amp * (0.5 + 0.25 * i)) * (0.65 + 0.35 * math.sin(ph + sp)) * math.sin(cyc * ph - lag + sp) * gust \
                        + math.radians(amp * 0.35) * math.sin((cyc + 1) * ph - lag * 1.3 + sp * 1.7)
                    rz = math.radians(amp * 0.25 * (1 + i * 0.3)) * math.sin(cyc * ph + sp * 1.3 - lag * 0.6)
                    out[b] = (sgn * rx, 0.0, rz)
            return out
        self.poses.append(pose)
        return o

    def flag(self, name, top, fw, fh, mats_, mat_fn=None, nb=5, amp=13.0, cyc=3, phase=0.0, nu=10, nv=5):
        """Direğe bağlı bayrak: sol kenarı direkte (x = top.x), +X'e (rüzgâr yönü) uçar."""
        x, y, z = top
        o = A.cloth(self.root, name, fw, fh, nu, nv, mats_, mat_fn=mat_fn, origin=(x + fw / 2, y, z), thick=0.006)
        rows = []
        for r_ in range(2):
            zz = z - 0.03 - (fh - 0.06) * r_
            rows.append(self.rig.chain("%s_r%d_" % (name, r_), (x, y, zz), (1, 0, 0), fw, nb, parent="root", roll_z=(0, 0, 1)))

        def fn(p):
            return (z - 0.03 - p.z) / (fh - 0.06), (p.x - x) / (fw / nb)
        self.binds.append(("grid", o, rows, fn))

        def pose(f, ph):
            out = {}
            for r_, ch in enumerate(rows):
                for i, b in enumerate(ch):
                    lag = i * 0.9 + r_ * 0.25
                    rz = math.radians(amp * (0.4 + 0.2 * i)) * math.sin(cyc * ph - lag + phase)
                    rx = math.radians(amp * 0.4) * math.sin((cyc + 2) * ph - lag * 1.2 + phase + r_)
                    out[b] = (rx, 0.0, rz)
            return out
        self.poses.append(pose)
        return o

    def billow(self, name, x0, x1, y0, y1, z, sag, mats_, lift=0.12, n=4, cyc=2, phase=0.0, nu=16, nv=8, thick=0.01, z_end=None,
               mat_fn=None):
        """İki kenarı (y0, y1 boyunca uzanan kirişler) bağlı, arası sarkık yatay bez örtü; ortası rüzgârda kabarır."""
        bm = bmesh.new()
        vs = []
        for j in range(nv + 1):
            s = j / nv
            row = []
            for i in range(nu + 1):
                xx = x0 + (x1 - x0) * i / nu
                ze = z if z_end is None else z + (z_end - z) * s
                row.append(bm.verts.new((xx, y0 + (y1 - y0) * s, ze - sag * math.sin(math.pi * s))))
            vs.append(row)
        for j in range(nv):
            for i in range(nu):
                f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
                if mat_fn:
                    f.material_index = mat_fn((i + 0.5) / nu, (j + 0.5) / nv)
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for m in mats_:
            me.materials.append(m)
        o = K._link(bpy.data.objects.new(name, me), self.root)
        bones = []
        for i in range(n):
            xx = x0 + (x1 - x0) * (i + 0.5) / n
            zm = z if z_end is None else (z + z_end) / 2
            p = (xx, (y0 + y1) / 2, zm - sag)
            bones.append((self.rig.bone("%s_l%d" % (name, i), p, (p[0], p[1], p[2] + 0.3), parent="root"), xx))
        dx = (x1 - x0) / n

        def fn(p):
            s = min(max((p.y - y0) / (y1 - y0), 0), 1)
            ws = math.sin(math.pi * s)
            out = {}
            tot = 0.0
            for b, xx in bones:
                wx = max(0.0, 1 - abs(p.x - xx) / dx)
                if wx > 0:
                    out[b] = ws * wx; tot += ws * wx
            out["root"] = max(0.0, 1 - tot)
            return out
        self.binds.append(("w", o, fn))

        def pose(f, ph):
            out = {}
            for i, (b, xx) in enumerate(bones):
                d = lift * (0.6 * math.sin(cyc * ph + phase + i * 0.9) + 0.4 * math.sin((cyc + 1) * ph + phase * 1.3 + i * 1.7))
                out[b] = {'rot': (0.0, 0.0, 0.0), 'loc': (0.0, d, 0.0)}
            return out
        self.poses.append(pose)
        return o

    def rigid(self, name, pivot, objs, amp=(8.0, 3.0), cyc=(2, 1), phase=0.0, axis='X'):
        """Asılı katı parça (kukla uzvu, levha): pivot noktasında sarkaç."""
        b = self.rig.bone(name, pivot, (pivot[0], pivot[1], pivot[2] - 0.3), parent="root",
                          roll_z=(0, 1, 0) if axis == 'X' else (1, 0, 0))
        for o in objs:
            self.binds.append(("rigid", o, b))

        def pose(f, ph):
            return {b: (math.radians(amp[0]) * math.sin(cyc[0] * ph + phase), 0.0,
                        math.radians(amp[1]) * math.sin(cyc[1] * ph + phase * 1.7))}
        self.poses.append(pose)

    def done(self):
        self.rig.done()
        for it in self.binds:
            if it[0] == "grid":
                self.rig.bind_grid(it[1], it[2], it[3])
            elif it[0] == "w":
                self.rig.bind_weights(it[1], it[2])
            else:
                self.rig.bind_rigid(it[1], it[2])

        def pose(f, ph):
            out = {}
            for p in self.poses:
                out.update(p(f, ph))
            return out
        self.rig.animate(N_LOOP, pose)
        return self.rig


def cam_scale(f):
    """Görüntü kamerasını f kat uzaklaştır (uzun / yüksek assetler kadraja sığsın; glb'yi etkilemez)."""
    orig = K._cam

    def patched(sc, lo, hi, yaw, pitch, name="cam"):
        co, c, dist = orig(sc, lo, hi, yaw, pitch, name)
        co.location = c + (co.location - c) * f
        return co, c, dist * f
    K._cam = patched


def hole(G, M_, M, ri=0.2, rim=0.06):
    """Kaynaktaki (hastane) çerçevesiz koyu yuvarlak delik: ince kabarık ağız + içe gömük koyu dip."""
    olathe(G, M_["band"], M, [(ri, -0.05), (ri + rim, -0.05), (ri + rim * 0.5, 0.05)], 10)
    olathe(G, M_["dark"], M, [(0, -0.02), (ri + 0.01, -0.02), (ri + 0.01, 0.015), (0, 0.015)], 10)


def arch_wall(G, m, M, x0, x1, z0, z1, w, hs, d0, d1, col=True, n=10):
    """Düz duvar (yerel u: x0..x1, v: z0..z1, kalınlık d0..d1) ortasında kemerli açıklık (genişlik w, üzengi hs)."""
    rr = w / 2
    crown = hs + rr
    oprism(G, m, M, [(x0, z0), (-rr, z0), (-rr, z1), (x0, z1)], d0, d1, col)
    oprism(G, m, M, [(rr, z0), (x1, z0), (x1, z1), (rr, z1)], d0, d1, col)
    if z1 > crown + 0.01:
        oprism(G, m, M, [(-rr, crown), (rr, crown), (rr, z1), (-rr, z1)], d0, d1, col)
    arc = [(rr * math.cos(math.pi / 2 * k / n), hs + rr * math.sin(math.pi / 2 * k / n)) for k in range(n + 1)]
    for sgn in (-1, 1):   # kemer köşe dolguları (dikdörtgen köşe ile yay arası)
        poly = [(sgn * rr, hs), (sgn * rr, crown), (0.0, crown)] + [(sgn * x, z) for x, z in reversed(arc)][1:-1]
        oprism(G, m, M, poly, d0, d1, col)


def extra_shot(name, suffix, cam_loc, target, lens=24, res=(1280, 720)):
    """K.finish'ten SONRA: ek görüntü (iç / yer altı denetimi). Ekran görüntüleri/.../<name>_<suffix>.png"""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("x_" + suffix); cd.lens = lens
    co = bpy.data.objects.new("x_" + suffix, cd); sc.collection.objects.link(co)
    co.location = Vector(cam_loc)
    co.rotation_euler = (Vector(target) - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.eevee.taa_render_samples = 16
    sc.frame_set(0)
    sc.render.filepath = os.path.join(K.OUT_SHOT, "%s_%s.png" % (name, suffix))
    bpy.ops.render.render(write_still=True)
    print("EXTRA_SHOT", sc.render.filepath)
