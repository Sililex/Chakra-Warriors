"""Konoha konut / hizmet yapıları için ortak parçalar (asset_kit üstüne; asset_kit'e dokunmaz).

Kaynak: refs/konoha (_sheet: Hokage binası, Ichiraku sokağı, silindir binalar + çatı tankları),
refs/konoha_kat (Naruto'nun evi = kırmızı kiremit kırma çatı + yuvarlak köşe kütlesi + krem sıva + bahçe duvarı;
Yamanaka çiçekçisi = kırmızı kiremit saçak, krem sıva, koyu ahşap pencere çerçevesi; Konoha New Era = sarı/turuncu
kırma çatılar, silindir kuleler).
Kurallar: her şey gerçek 3B; kiremit sıraları ayrı çubuklar, pencereler çerçeve + girintili cam.
"""
import math, bmesh
from mathutils import Vector, Matrix
import asset_kit as K


def P():
    """Ortak Konoha paleti (M_* adları, ülke malzemesine eşlenebilir)."""
    d = _P()
    for k in ("lantern", "lantern_w"):
        d[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.7
    return d


def _P():
    return dict(
        plaster=K.mat("M_plaster", (0.90, 0.84, 0.70)),
        plaster_w=K.mat("M_plaster_white", (0.93, 0.91, 0.85)),
        plaster_dk=K.mat("M_plaster_band", (0.74, 0.66, 0.52)),
        wood=K.mat("M_wood", (0.55, 0.36, 0.22)),
        wood_dk=K.mat("M_wood_dark", (0.33, 0.21, 0.13)),
        wood_lt=K.mat("M_wood_light", (0.72, 0.56, 0.38)),
        glass=K.mat("M_glass", (0.30, 0.42, 0.50), rough=0.25),
        paper=K.mat("M_paper", (0.95, 0.92, 0.82)),
        stone=K.mat("M_stone", (0.56, 0.53, 0.48)),
        stone_dk=K.mat("M_stone_dark", (0.42, 0.40, 0.37)),
        concrete=K.mat("M_concrete", (0.70, 0.68, 0.63)),
        metal=K.mat("M_metal_dark", (0.24, 0.24, 0.26), rough=0.5, metal=0.6),
        metal_lt=K.mat("M_metal", (0.62, 0.63, 0.62), rough=0.45, metal=0.5),
        tank=K.mat("M_tank", (0.80, 0.80, 0.76), rough=0.55, metal=0.2),
        lantern=K.mat("M_lantern", (0.95, 0.42, 0.22), emit=(1.0, 0.55, 0.25)),
        lantern_w=K.mat("M_lantern_white", (0.96, 0.92, 0.80), emit=(1.0, 0.85, 0.55)),
        cloth_red=K.mat("M_cloth_red", (0.72, 0.18, 0.15)),
        cloth_blue=K.mat("M_cloth_blue", (0.25, 0.35, 0.55)),
        cloth_w=K.mat("M_cloth_white", (0.92, 0.92, 0.90)),
    )


def roof_mats(kind):
    cols = {"orange": ((0.82, 0.43, 0.22), (0.66, 0.32, 0.17)),
            "red": ((0.74, 0.27, 0.20), (0.58, 0.20, 0.15)),
            "green": ((0.38, 0.56, 0.40), (0.27, 0.42, 0.30)),
            "blue": ((0.36, 0.52, 0.66), (0.26, 0.40, 0.53)),
            "dark": ((0.28, 0.29, 0.32), (0.20, 0.21, 0.23)),
            "yellow": ((0.86, 0.70, 0.30), (0.70, 0.55, 0.22))}
    a, b = cols[kind]
    return K.mat("M_roof_tile_" + kind, a), K.mat("M_roof_rib_" + kind, b)


# ------------------------------------------------------------------ temel geometri
def mesh(parent, name, verts, faces, material, col=False, smooth=False):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K.mesh_obj(parent, name, bm, material, col, smooth)


def beam(parent, name, p0, p1, w, h, material, up=(0, 0, 1), col=False):
    """p0→p1 arası dikdörtgen kesitli çubuk (w yan, h 'up' yönünde)."""
    p0 = Vector(p0); p1 = Vector(p1); d = (p1 - p0)
    dn = d.normalized()
    s = dn.cross(Vector(up))
    if s.length < 1e-4:
        s = dn.cross(Vector((1, 0, 0)))
    s.normalize(); u = s.cross(dn).normalized()
    if u.dot(Vector(up)) < 0:
        u = -u
    vs = []
    for p in (p0, p1):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(p + s * (a * w / 2) + u * (b * h / 2))
    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return mesh(parent, name, vs, faces, material, col)


def ramp(parent, name, p0, p1, width, thick=0.3):
    """Genel yönlü görünmez yürüme rampası (-colonly): p0 alt orta, p1 üst orta."""
    o = beam(parent, name, Vector(p0) - Vector((0, 0, thick / 2)), Vector(p1) - Vector((0, 0, thick / 2)), width, thick, None)
    o.name = name + "-colonly"
    return o


def wall(parent, name, axis, pos, u0, u1, z0, z1, t, material, holes=(), col=True):
    """Delikli duvar. axis 'X': X boyunca uzanır, y=pos ortası; 'Y': Y boyunca, x=pos. holes: (a0,a1,b0,b1) u/z."""
    us = sorted(set([u0, u1] + [min(max(h[0], u0), u1) for h in holes] + [min(max(h[1], u0), u1) for h in holes]))
    k = 0
    for ua, ub in zip(us[:-1], us[1:]):
        if ub - ua < 1e-4:
            continue
        cov = sorted([(h[2], h[3]) for h in holes if h[0] <= ua + 1e-4 and h[1] >= ub - 1e-4])
        zs = []; zc = z0
        for b0, b1 in cov:
            if b0 > zc + 1e-4:
                zs.append((zc, b0))
            zc = max(zc, b1)
        if z1 > zc + 1e-4:
            zs.append((zc, z1))
        for za, zb in zs:
            if axis == 'X':
                K.box(parent, "%s_%d" % (name, k), ((ua + ub) / 2, pos, (za + zb) / 2), (ub - ua, t, zb - za), material, col=col)
            else:
                K.box(parent, "%s_%d" % (name, k), (pos, (ua + ub) / 2, (za + zb) / 2), (t, ub - ua, zb - za), material, col=col)
            k += 1


def _pt(axis, face, out, u, z, d):
    """Duvar yüzeyinde (u,z) noktası, dışa d kadar."""
    if axis == 'X':
        return Vector((u, face + out * d, z))
    return Vector((face + out * d, u, z))


def _bx(parent, name, axis, face, out, u, z, su, sz, d0, d1, material, col=False):
    """Duvar yüzüne göre kutu: u,z merkez, su/sz boyut, d0..d1 dışa derinlik aralığı."""
    dc = (d0 + d1) / 2; dd = abs(d1 - d0)
    c = _pt(axis, face, out, u, z, dc)
    size = (su, dd, sz) if axis == 'X' else (dd, su, sz)
    return K.box(parent, name, tuple(c), size, material, col=col)


def window(parent, name, axis, face, out, u, zc, w, h, pal, t=0.25, grid=(2, 1), shutter=False, sill=True, hood=None):
    """Pencere: koyu ahşap çerçeve (dışa taşan), girintili cam, kayıt (grid), denizlik; hood=(mat) küçük kiremit saçak.
    face = duvarın dış yüz koordinatı, out = dış yön (+1/-1). Dönen değer duvar deliği (u0,u1,z0,z1)."""
    fw = 0.08
    fr = pal["wood_dk"]
    # girinti yan yüzleri = duvar parçalarının delik kenarındaki kendi yüzleri (ek kutu yok)
    # cam (girintili) — katı
    _bx(parent, name + "_glass", axis, face, out, u, zc, w, h, -0.16, -0.13, pal["glass"], col=True)
    # kayıtlar
    nx, nz = grid
    for i in range(1, nx):
        _bx(parent, name + "_mv%d" % i, axis, face, out, u - w / 2 + w * i / nx, zc, 0.045, h, -0.14, -0.08, fr)
    for i in range(1, nz):
        _bx(parent, name + "_mh%d" % i, axis, face, out, u, zc - h / 2 + h * i / nz, w, 0.045, -0.14, -0.08, fr)
    # dış çerçeve
    _bx(parent, name + "_fl", axis, face, out, u - w / 2 - fw / 2, zc, fw, h + 2 * fw, -0.02, 0.05, fr)
    _bx(parent, name + "_fr", axis, face, out, u + w / 2 + fw / 2, zc, fw, h + 2 * fw, -0.02, 0.05, fr)
    _bx(parent, name + "_ft", axis, face, out, u, zc + h / 2 + fw / 2, w + 2 * fw, fw, -0.02, 0.05, fr)
    _bx(parent, name + "_fb", axis, face, out, u, zc - h / 2 - fw / 2, w + 2 * fw, fw, -0.02, 0.05, fr)
    if sill:
        _bx(parent, name + "_sill", axis, face, out, u, zc - h / 2 - fw - 0.03, w + 0.3, 0.06, -0.02, 0.14, pal["plaster_dk"])
    if shutter:
        for sgn in (-1, 1):
            _bx(parent, name + "_sh%d" % sgn, axis, face, out, u + sgn * (w / 2 + fw + 0.22), zc, 0.4, h + 0.1, 0.0, 0.04, pal["wood"])
            for j in range(4):
                _bx(parent, name + "_shl%d_%d" % (sgn, j), axis, face, out, u + sgn * (w / 2 + fw + 0.22), zc - h / 2 + 0.15 + j * (h - 0.2) / 3.5,
                    0.32, 0.04, 0.04, 0.07, pal["wood_dk"])
    if hood is not None:
        tile, rib = hood
        # küçük eğimli saçak: duvardan çıkan levha + sıra
        z0 = zc + h / 2 + fw + 0.08
        a = _pt(axis, face, out, u - w / 2 - 0.25, z0 + 0.22, 0.0)
        b = _pt(axis, face, out, u + w / 2 + 0.25, z0 + 0.22, 0.0)
        c = _pt(axis, face, out, u + w / 2 + 0.25, z0, 0.55)
        d = _pt(axis, face, out, u - w / 2 - 0.25, z0, 0.55)
        slab(parent, name + "_hood", [a, b, c, d], 0.06, tile)
        n = int((w + 0.5) / 0.22)
        for i in range(n + 1):
            uu = u - w / 2 - 0.22 + i * (w + 0.44) / n
            beam(parent, name + "_hr%d" % i, _pt(axis, face, out, uu, z0 + 0.22 + 0.04, 0.0), _pt(axis, face, out, uu, z0 + 0.04, 0.57), 0.06, 0.05, rib)
    return (u - w / 2, u + w / 2, zc - h / 2, zc + h / 2)


def door(parent, name, axis, face, out, u, w, h, pal, t=0.25, recess=0.6, z0=0.0, kind="slide", step=True):
    """Geri çekilmiş kapı: girinti yan yüzleri + üst tavan + kapı kanadı + eşik. kind: slide (kayar shōji) / wood."""
    fr = pal["wood_dk"]
    # girinti iç yüzleri (duvar kalınlığından derine) — katı
    _bx(parent, name + "_jl", axis, face, out, u - w / 2 - 0.1, z0 + h / 2, 0.2, h, -recess - 0.05, 0.0, pal["plaster_w"], col=True)
    _bx(parent, name + "_jr", axis, face, out, u + w / 2 + 0.1, z0 + h / 2, 0.2, h, -recess - 0.05, 0.0, pal["plaster_w"], col=True)
    _bx(parent, name + "_jt", axis, face, out, u, z0 + h + 0.1, w + 0.4, 0.2, -recess - 0.05, 0.0, pal["plaster_w"], col=True)
    # kanat
    _bx(parent, name + "_leaf", axis, face, out, u, z0 + h / 2, w, h, -recess - 0.05, -recess, pal["wood"] if kind == "wood" else pal["paper"], col=True)
    if kind == "slide":
        # shōji kafesi: dikey + yatay ince çıtalar, iki kanat
        for i in range(5):
            _bx(parent, name + "_kv%d" % i, axis, face, out, u - w / 2 + w * i / 4, z0 + h / 2, 0.05, h, -recess, -recess + 0.04, fr)
        for j in range(1, 6):
            _bx(parent, name + "_kh%d" % j, axis, face, out, u, z0 + h * j / 6, w, 0.04, -recess, -recess + 0.035, fr)
        _bx(parent, name + "_kb", axis, face, out, u, z0 + 0.15, w, 0.3, -recess, -recess + 0.045, pal["wood"])
    else:
        for i in range(3):
            _bx(parent, name + "_pl%d" % i, axis, face, out, u, z0 + 0.35 + i * (h - 0.5) / 2.0, w - 0.2, 0.06, -recess, -recess + 0.04, fr)
        _bx(parent, name + "_kn", axis, face, out, u + w / 2 - 0.15, z0 + 1.0, 0.05, 0.25, -recess, -recess + 0.07, pal["metal"])
    # kasa
    _bx(parent, name + "_fl", axis, face, out, u - w / 2 - 0.05, z0 + h / 2, 0.1, h + 0.1, -0.03, 0.06, fr)
    _bx(parent, name + "_fr", axis, face, out, u + w / 2 + 0.05, z0 + h / 2, 0.1, h + 0.1, -0.03, 0.06, fr)
    _bx(parent, name + "_ft", axis, face, out, u, z0 + h + 0.05, w + 0.2, 0.12, -0.03, 0.08, fr)
    # eşik / basamak taşı
    _bx(parent, name + "_sill", axis, face, out, u, z0 + 0.04, w + 0.1, 0.08, -recess - 0.05, 0.0, pal["stone"], col=True)
    if step:
        _bx(parent, name + "_step", axis, face, out, u, z0 / 2 if z0 > 0.02 else 0.05, w + 0.6, max(z0, 0.1), 0.0, 0.5, pal["stone"], col=True)
    return (u - w / 2 - 0.2, u + w / 2 + 0.2, z0 - 0.01, z0 + h + 0.2)


def slab(parent, name, quad, thick, material, col=False):
    """Üst yüzü verilen 4 (veya n) köşeli eğik levha; kalınlık aşağı doğru."""
    top = [Vector(p) for p in quad]
    bot = [p - Vector((0, 0, thick)) for p in top]
    n = len(top)
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, n + i, n + j, j))
    return mesh(parent, name, top + bot, faces, material, col)


# ------------------------------------------------------------------ çatılar
def hip_roof(parent, name, x0, x1, y0, y1, z, rise, kind="orange", pal=None, spacing=0.34, thick=0.16, ridge=True, col=True):
    """Kırma çatı: eğimli levha (katı, üstüne çıkılır) + kiremit sıra çubukları + mahya + kalkan yok.
    x0..x1 / y0..y1 saçak kenarları, z saçak yüksekliği. Mahya uzun kenara paralel."""
    tile, rib = roof_mats(kind)
    sw = (x1 - x0) < (y1 - y0)
    if sw:   # Y uzun: koordinatları çevirerek aynı kod
        x0, x1, y0, y1 = y0, y1, x0, x1
    def M(p):
        return Vector((p[1], p[0], p[2])) if sw else Vector(p)
    hy = (y1 - y0) / 2; yc = (y0 + y1) / 2
    xr0 = x0 + hy; xr1 = x1 - hy
    if xr1 < xr0:
        xr0 = xr1 = (x0 + x1) / 2
    zt = z + rise
    A, B, C, D = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)
    R0, R1 = (xr0, yc, zt), (xr1, yc, zt)
    top = [A, B, C, D, R0, R1]
    bot = [(p[0], p[1], p[2] - thick) for p in top]
    vs = [M(p) for p in top + bot]
    faces = [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4),
             (6, 10, 11, 7), (7, 11, 8), (8, 11, 10, 9), (9, 10, 6),
             (0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (3, 9, 6, 0)]
    if xr1 - xr0 < 1e-4:   # piramit: R0=R1
        faces = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4),
                 (6, 10, 7), (7, 10, 8), (8, 10, 9), (9, 10, 6),
                 (0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (3, 9, 6, 0)]
        vs = [M(p) for p in [A, B, C, D, R0] + [(p[0], p[1], p[2] - thick) for p in [A, B, C, D, R0]]]
        faces = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (5, 9, 6), (6, 9, 7), (7, 9, 8), (8, 9, 5),
                 (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 5, 0)]
    mesh(parent, name + "_slab", vs, faces, tile, col=col)
    rr = 0.045
    k = 0
    # ön / arka yüz sıraları (y yönünde eğim)
    n = max(2, int((x1 - x0) / spacing))
    for i in range(n + 1):
        x = x0 + 0.1 + (x1 - x0 - 0.2) * i / n
        if x < xr0:
            yl = (x - x0)            # kalça çizgisine ulaşılan y mesafesi
        elif x > xr1:
            yl = (x1 - x)
        else:
            yl = hy
        yl = min(yl, hy) - 0.05
        if yl < 0.15:
            continue
        for sgn, ye in ((1, y0), (-1, y1)):
            p0 = (x, ye, z + rr); p1 = (x, ye + sgn * yl, z + rise * yl / hy + rr)
            beam(parent, "%s_rib%d" % (name, k), M(p0), M(p1), 0.09, 0.07, rib, up=(0, 0, 1)); k += 1
    # yan (kalça) yüz sıraları (x yönünde eğim)
    hx = hy
    m = max(2, int((y1 - y0) / spacing))
    for i in range(m + 1):
        y = y0 + 0.1 + (y1 - y0 - 0.2) * i / m
        xl = min(y - y0, y1 - y) - 0.05
        if xl < 0.15:
            continue
        for sgn, xe in ((1, x0), (-1, x1)):
            p0 = (xe, y, z + rr); p1 = (xe + sgn * xl, y, z + rise * xl / hx + rr)
            beam(parent, "%s_rib%d" % (name, k), M(p0), M(p1), 0.09, 0.07, rib); k += 1
    # mahya + kalça mahyaları + saçak alnı
    if ridge and xr1 - xr0 > 0.05:
        beam(parent, name + "_ridge", M((xr0 - 0.15, yc, zt + 0.08)), M((xr1 + 0.15, yc, zt + 0.08)), 0.32, 0.24, rib)
    for (a, b) in ((A, R0), (B, R1), (C, R1), (D, R0)):
        beam(parent, name + "_hip%d" % k, M((a[0], a[1], a[2] + 0.06)), M((b[0], b[1], b[2] + 0.08)), 0.2, 0.16, rib); k += 1
    pal = pal or P()
    for (a, b) in ((A, B), (B, C), (C, D), (D, A)):
        beam(parent, name + "_fas%d" % k, M((a[0], a[1], a[2] - thick - 0.05)), M((b[0], b[1], b[2] - thick - 0.05)), 0.14, 0.14, pal["wood_dk"]); k += 1
    return zt


def gable_roof(parent, name, x0, x1, y0, y1, z, rise, kind="orange", pal=None, axis='X', spacing=0.34, thick=0.16, col=True, gable_mat=None, wall_in=0.5):
    """Beşik çatı: mahya 'axis' yönünde. İki eğik levha (katı) + sıralar + mahya + rüzgâr tahtası.
    gable_mat verilirse iki uçtaki üçgen alın duvarı (saçaktan wall_in içeride) de kurulur."""
    tile, rib = roof_mats(kind)
    pal = pal or P()
    sw = axis == 'Y'
    if sw:
        x0, x1, y0, y1 = y0, y1, x0, x1
    def M(p):
        return Vector((p[1], p[0], p[2])) if sw else Vector(p)
    yc = (y0 + y1) / 2; hy = (y1 - y0) / 2; zt = z + rise
    for sgn, ye in ((1, y0), (-1, y1)):
        q = [M((x0, ye, z)), M((x1, ye, z)), M((x1, yc + sgn * 0.0, zt)), M((x0, yc, zt))]
        slab(parent, "%s_slab%d" % (name, sgn), q, thick, tile, col=col)
        n = max(2, int((x1 - x0) / spacing))
        for i in range(n + 1):
            x = x0 + 0.1 + (x1 - x0 - 0.2) * i / n
            beam(parent, "%s_rib%d_%d" % (name, sgn, i), M((x, ye, z + 0.045)), M((x, yc - sgn * 0.08, zt + 0.03)), 0.09, 0.07, rib)
        beam(parent, "%s_fas%d" % (name, sgn), M((x0, ye, z - thick - 0.05)), M((x1, ye, z - thick - 0.05)), 0.14, 0.14, pal["wood_dk"])
    beam(parent, name + "_ridge", M((x0 - 0.05, yc, zt + 0.08)), M((x1 + 0.05, yc, zt + 0.08)), 0.32, 0.24, rib)
    for xe in (x0, x1):
        for sgn, ye in ((1, y0), (-1, y1)):
            beam(parent, "%s_barge%d_%d" % (name, sgn, int(xe * 10)), M((xe, ye, z - 0.02)), M((xe, yc, zt + 0.02)), 0.12, 0.26, pal["wood_dk"])
    if gable_mat is not None:
        for xe, s in ((x0 + wall_in, 1), (x1 - wall_in, -1)):
            yi0 = y0 + wall_in; yi1 = y1 - wall_in
            zi = z + rise * (wall_in / hy)
            tri = [M((xe - 0.12 * s, yi0, zi - 0.4)), M((xe - 0.12 * s, yi1, zi - 0.4)), M((xe - 0.12 * s, yc, zt - 0.12))]
            tri2 = [M((xe + 0.12 * s, yi0, zi - 0.4)), M((xe + 0.12 * s, yi1, zi - 0.4)), M((xe + 0.12 * s, yc, zt - 0.12))]
            mesh(parent, "%s_gable%d" % (name, s), tri + tri2, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], gable_mat, col=True)
    return zt


def cone_roof(parent, name, cx, cy, z, r, rise, kind="orange", pal=None, n=24, thick=0.14):
    """Silindir kule için konik çatı + radyal kiremit sıraları."""
    tile, rib = roof_mats(kind)
    pal = pal or P()
    K.cyl(parent, name + "_cone", (cx, cy, z + rise / 2), r, rise, tile, segs=n, r2=0.05, col=True)
    for i in range(n * 2):
        a = 2 * math.pi * i / (n * 2)
        p0 = (cx + math.cos(a) * r * 0.98, cy + math.sin(a) * r * 0.98, z + 0.04)
        p1 = (cx + math.cos(a) * 0.15, cy + math.sin(a) * 0.15, z + rise * (1 - 0.15 / r) + 0.04)
        beam(parent, "%s_rib%d" % (name, i), p0, p1, 0.08, 0.06, rib)
    K.cyl(parent, name + "_eave", (cx, cy, z - 0.05), r + 0.02, 0.12, pal["wood_dk"], segs=n, cap=False)
    K.cyl(parent, name + "_tip", (cx, cy, z + rise + 0.1), 0.1, 0.35, rib, segs=8)


def flat_roof(parent, name, x0, x1, y0, y1, z, pal, parapet=0.45, mat=None, cap_mat=None):
    """Düz çatı (yürünür, katı) + korkuluk duvarı (parapet) + başlık."""
    m = mat or pal["concrete"]
    K.box(parent, name + "_deck", ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.1), (x1 - x0, y1 - y0, 0.2), m, col=True)
    cm = cap_mat or pal["plaster_dk"]
    t = 0.2
    for nm, c, s in (("n", ((x0 + x1) / 2, y1 - t / 2), (x1 - x0, t)), ("s", ((x0 + x1) / 2, y0 + t / 2), (x1 - x0, t)),
                     ("w", (x0 + t / 2, (y0 + y1) / 2), (t, y1 - y0 - 2 * t)), ("e", (x1 - t / 2, (y0 + y1) / 2), (t, y1 - y0 - 2 * t))):
        K.box(parent, "%s_par_%s" % (name, nm), (c[0], c[1], z + parapet / 2), (s[0], s[1], parapet), pal["plaster"], col=True)
        K.box(parent, "%s_cap_%s" % (name, nm), (c[0], c[1], z + parapet + 0.04), (s[0] + 0.08, s[1] + 0.08, 0.08), cm)


# ------------------------------------------------------------------ Konoha ayrıntıları
def tank(parent, name, x, y, z, r, h, pal, legs=True):
    """Konoha çatı su deposu: kısa ayaklı silindir, iki çember, kubbe kapak, kapak tıpası, iniş borusu."""
    lz = 0.35 if legs else 0.0
    if legs:
        K.box(parent, name + "_base", (x, y, z + 0.06), (r * 2 + 0.2, r * 2 + 0.2, 0.12), pal["concrete"], col=True)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            K.cyl(parent, "%s_leg%d" % (name, i), (x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7, z + 0.12 + (lz - 0.12) / 2), 0.06, lz - 0.12, pal["metal"], segs=6)
    zb = z + lz
    K.cyl(parent, name + "_body", (x, y, zb + h / 2), r, h, pal["tank"], segs=24, col=True)
    for f in (0.2, 0.8):
        K.cyl(parent, "%s_band%d" % (name, int(f * 10)), (x, y, zb + h * f), r + 0.03, 0.08, pal["metal"], segs=24, cap=False)
    K.cyl(parent, name + "_lid", (x, y, zb + h + 0.12), r, 0.24, pal["tank"], segs=24, r2=r * 0.55)
    K.cyl(parent, name + "_cap", (x, y, zb + h + 0.3), r * 0.22, 0.14, pal["metal"], segs=12)
    # iniş borusu
    K.cyl(parent, name + "_pipe", (x + r + 0.08, y, zb + h * 0.5), 0.05, h * 0.7, pal["metal"], segs=8)
    return zb + h + 0.37


def pipe(parent, name, pts, r, material):
    """Kırık çizgi boru (duvar boruları): parçalar + dirsek kürecikleri yerine kısa kalın halkalar."""
    for i in range(len(pts) - 1):
        a = Vector(pts[i]); b = Vector(pts[i + 1])
        d = b - a; L = d.length
        o = K.cyl(parent, "%s_%d" % (name, i), (0, 0, 0), r, L, material, segs=8)
        o.location = (a + b) / 2
        o.rotation_euler = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
        if i > 0:
            K.cyl(parent, "%s_j%d" % (name, i), tuple(a), r * 1.4, r * 3, material, segs=8)


def lantern(parent, name, pos, pal, r=0.24, h=0.55, red=True, hang=0.3, animate=True, phase=0.0):
    """Kâğıt fener (chōchin): iki kesik koniden şişkin gövde + kaburgalar + koyu başlık/taban + ip.
    Tek nesneye birleşir; animate=True ise ipin üst ucu etrafında hafifçe sallanır (döngü)."""
    x, y, z = pos
    m = pal["lantern"] if red else pal["lantern_w"]
    ob = []
    ob.append(K.cyl(parent, name + "_lo", (x, y, z - h / 4), r * 0.72, h / 2, m, segs=14, r2=r))
    ob.append(K.cyl(parent, name + "_hi", (x, y, z + h / 4), r, h / 2, m, segs=14, r2=r * 0.72))
    for k in (-0.3, 0.0, 0.3):
        ob.append(K.cyl(parent, "%s_rb%d" % (name, int(k * 10)), (x, y, z + k * h * 0.8), r * (1.0 - abs(k) * 0.6) + 0.01, 0.02, pal["wood_dk"], segs=14, cap=False))
    ob.append(K.cyl(parent, name + "_top", (x, y, z + h / 2 + 0.04), r * 0.66, 0.08, pal["wood_dk"], segs=12))
    ob.append(K.cyl(parent, name + "_bot", (x, y, z - h / 2 - 0.04), r * 0.66, 0.08, pal["wood_dk"], segs=12))
    if hang > 0:
        ob.append(K.cyl(parent, name + "_cord", (x, y, z + h / 2 + 0.08 + hang / 2), 0.012, hang, pal["wood_dk"], segs=6))
        ob.append(K.cyl(parent, name + "_hook", (x, y, z + h / 2 + 0.08 + hang), 0.035, 0.015, pal["metal"], segs=8, axis='X', cap=False))   # kanca halkası
    o = join(ob, name + "_lantern")
    if animate:
        sway(o, (x, y, z + h / 2 + 0.08 + hang), amp_deg=(3.5, 2.5, 4.0), periods=(1, 2, 1), phase=phase)
    return o


def rail(parent, name, p0, p1, h, pal, step=1.2, mat=None, col=True):
    """Ahşap korkuluk: dikmeler + üst kayıt + orta kayıt. Üst kayıt çarpışmalı (düşmeyi engeller)."""
    m = mat or pal["wood"]
    p0 = Vector(p0); p1 = Vector(p1)
    L = (p1 - p0).length
    n = max(1, int(L / step))
    for i in range(n + 1):
        p = p0 + (p1 - p0) * (i / n)
        K.box(parent, "%s_p%d" % (name, i), (p.x, p.y, p.z + h / 2), (0.1, 0.1, h), m)
    beam(parent, name + "_top", p0 + Vector((0, 0, h)), p1 + Vector((0, 0, h)), 0.1, 0.08, m)
    beam(parent, name + "_mid", p0 + Vector((0, 0, h * 0.5)), p1 + Vector((0, 0, h * 0.5)), 0.06, 0.05, m)
    if col:
        o = beam(parent, name + "_c", p0 + Vector((0, 0, h / 2)), p1 + Vector((0, 0, h / 2)), 0.1, h, None)
        o.name = name + "_c-colonly"


def stair(parent, name, p0, direction, width, z0, z1, pal, run=0.3, mat=None, stringer=True):
    """Düz merdiven: p0 = alt basamak önü orta (x,y), direction 'Y+'/'Y-'/'X+'/'X-'. Basamaklar + yan kirişler + rampa çarpışma.
    Dönen: üst uç (x,y)."""
    m = mat or pal["wood"]
    n = max(1, int(round((z1 - z0) / 0.18)))
    R = (z1 - z0) / n
    dv = {"Y+": Vector((0, 1, 0)), "Y-": Vector((0, -1, 0)), "X+": Vector((1, 0, 0)), "X-": Vector((-1, 0, 0))}[direction]
    sv = Vector((dv.y, -dv.x, 0))
    base = Vector((p0[0], p0[1], z0))
    for i in range(n):
        c = base + dv * (run * (i + 0.5)) + Vector((0, 0, R * (i + 1) - 0.04))
        sz = (abs(dv.x) * run + abs(sv.x) * width, abs(dv.y) * run + abs(sv.y) * width, 0.08)
        K.box(parent, "%s_t%d" % (name, i), tuple(c), (sz[0] + 0.02 * abs(dv.x), sz[1] + 0.02 * abs(dv.y), 0.08), m)
    top = base + dv * (run * n) + Vector((0, 0, z1 - z0))
    if stringer:
        for s in (-1, 1):
            off = sv * (s * (width / 2 + 0.04))
            beam(parent, "%s_str%d" % (name, s), base + off + Vector((0, 0, R * 0.5)), top + off + Vector((0, 0, -0.05)), 0.08, 0.3, pal["wood_dk"])
    ramp(parent, name + "_ramp", base, top, width)
    return top


def bevel_some(width=0.02, min_dim=2.5, skip=("_cloth", "_lantern", "_rib", "_hr", "_kv", "_kh", "_cord", "_mv", "_mh", "_shl")):
    for o in K.bpy.data.objects:
        if o.type == 'MESH' and not o.name.endswith("-colonly") and not o.name.startswith("_scale"):
            if any(s in o.name for s in skip) or max(o.dimensions) < min_dim:
                continue
            mod = o.modifiers.new("bev", 'BEVEL')
            mod.width = width
            mod.segments = 1
            mod.limit_method = 'ANGLE'


def shift(root, dx, dy, dz=0.0):
    for o in root.children:
        o.location = (o.location[0] + dx, o.location[1] + dy, o.location[2] + dz)


def capture_transform(fn, mtx):
    """fn() ile kurulan yeni nesnelerin mesh verisini mtx ile dönüştür (eğik / yuvarlak duvarlara pencere vb.)."""
    before = set(K.bpy.data.objects.keys())
    fn()
    for nm in set(K.bpy.data.objects.keys()) - before:
        o = K.bpy.data.objects[nm]
        if o.type == 'MESH':
            o.data.transform(mtx @ o.matrix_basis)
            o.matrix_basis = Matrix.Identity(4)


def tower(parent, name, cx, cy, r, z0, z1, pal, n=20, t=0.25, windows=(), mat=None, door=None, skip=()):
    """Çokgen (n yüzlü) silindir kule duvarı; her yüz pencere deliği alabilir.
    windows: (yüz_no, zc, w, h); door: (yüz_no, w, h, z0); skip: duvar konmayacak yüz numaraları (gövdeye gömülü)."""
    m = mat or pal["plaster"]
    fw = 2 * r * math.sin(math.pi / n) + 0.06
    ap = r * math.cos(math.pi / n)
    for i in range(n):
        if i in skip:
            continue
        a = 2 * math.pi * i / n
        mtx = Matrix.Translation((cx + ap * math.cos(a), cy + ap * math.sin(a), 0)) @ Matrix.Rotation(a + math.pi / 2, 4, 'Z')
        def build(i=i):
            holes = []
            for (fi, zc, w, h) in windows:
                if fi == i:
                    holes.append(window(parent, "%s_w%d_%d" % (name, i, int(zc * 10)), 'X', 0.0, -1, 0.0, zc, w, h, pal, t=t, grid=(1, 2)))
            if door is not None and door[0] == i:
                holes.append(globals()["door"](parent, "%s_door" % name, 'X', 0.0, -1, 0.0, door[1], door[2], pal, t=t, recess=0.35, z0=door[3], kind="wood"))
            wall(parent, "%s_f%d" % (name, i), 'X', t / 2, -fw / 2, fw / 2, z0, z1, t, m, holes=holes)
        capture_transform(build, mtx)


def report_tris(root):
    """İki sayı: çizilen toplam (örnekler dahil) ve benzersiz (paylaşılan mesh bir kez sayılır, glb'deki gerçek veri)."""
    dg = K.bpy.context.evaluated_depsgraph_get()
    n = 0; uniq = 0; seen = set()
    for o in root.children_recursive:
        if o.type == 'MESH' and not o.name.endswith("-colonly"):
            me = o.evaluated_get(dg).to_mesh()
            t = sum(len(p.vertices) - 2 for p in me.polygons)
            o.evaluated_get(dg).to_mesh_clear()
            n += t
            key = o.data.name if not o.modifiers else o.name
            if key not in seen:
                seen.add(key); uniq += t
    print("EVAL_TRIS", root.name, n, "UNIQUE_TRIS", uniq)
    return n


# ------------------------------------------------------------------ örneklenen (paylaşılan mesh) pencere
_win_cache = {}


def window_inst(parent, name, axis, face, out, u, zc, w, h, pal, t=0.25, grid=(2, 1), shutter=False, sill=True, hood=None):
    """window() ile aynı görünüş, ama aynı ölçüdeki pencereler tek mesh'i paylaşır (glb'de örnek / instanced).
    Bütün pencere çarpışmalıdır (-col). Dönen: duvar deliği."""
    key = (round(w, 3), round(h, 3), tuple(grid), shutter, sill, hood is not None, round(t, 3), id(pal["glass"]))
    if key not in _win_cache:
        made = []
        def build():
            window(parent, "_proto", 'X', 0.0, -1, 0.0, 0.0, w, h, pal, t=t, grid=grid, shutter=shutter, sill=sill, hood=hood)
        before = set(K.bpy.data.objects.keys())
        build()
        new = [K.bpy.data.objects[n] for n in set(K.bpy.data.objects.keys()) - before]
        o = join(new, "winproto")
        me = o.data
        me.name = "M_win_%d" % len(_win_cache)
        K.bpy.data.objects.remove(o, do_unlink=True)
        _win_cache[key] = me
    me = _win_cache[key]
    ang = {('X', -1): 0.0, ('X', 1): math.pi, ('Y', -1): -math.pi / 2, ('Y', 1): math.pi / 2}[(axis, out)]
    c = _pt(axis, face, out, u, zc, 0.0)
    o = K.bpy.data.objects.new(name + "_win-col", me)
    K._link(o, parent)
    o.location = c
    o.rotation_euler = (0, 0, ang)
    return (u - w / 2, u + w / 2, zc - h / 2, zc + h / 2)


def door_inst(parent, name, axis, face, out, u, w, h, pal, t=0.25, recess=0.6, z0=0.0, kind="slide", step=True):
    """door() ile aynı görünüş; aynı ölçüdeki kapılar tek mesh'i paylaşır (glb örneği). Bütünü çarpışmalı."""
    key = ("door", round(w, 3), round(h, 3), round(t, 3), round(recess, 3), kind, step, round(z0, 3), id(pal["paper"]))
    if key not in _win_cache:
        before = set(K.bpy.data.objects.keys())
        door(parent, "_dproto", 'X', 0.0, -1, 0.0, w, h, pal, t=t, recess=recess, z0=0.0, kind=kind, step=step and z0 > 0.02)
        new = [K.bpy.data.objects[n] for n in set(K.bpy.data.objects.keys()) - before]
        o = join(new, "doorproto")
        me = o.data; me.name = "M_door_%d" % len(_win_cache)
        K.bpy.data.objects.remove(o, do_unlink=True)
        _win_cache[key] = me
    me = _win_cache[key]
    ang = {('X', -1): 0.0, ('X', 1): math.pi, ('Y', -1): -math.pi / 2, ('Y', 1): math.pi / 2}[(axis, out)]
    o = K.bpy.data.objects.new(name + "_door-col", me)
    K._link(o, parent)
    o.location = _pt(axis, face, out, u, z0, 0.0)
    o.rotation_euler = (0, 0, ang)
    return (u - w / 2 - 0.2, u + w / 2 + 0.2, z0 - 0.01, z0 + h + 0.2)


# ------------------------------------------------------------------ baca
def hip_z(x, y, x0, x1, y0, y1, z, rise):
    """Kırma çatının (x,y) noktasındaki üst yüz yüksekliği."""
    hy = min(x1 - x0, y1 - y0) / 2
    d = min(x - x0, x1 - x, y - y0, y1 - y)
    return z + rise * min(d, hy) / hy


def gable_z(x, y, x0, x1, y0, y1, z, rise, axis='X'):
    if axis == 'X':
        hy = (y1 - y0) / 2; d = min(y - y0, y1 - y)
    else:
        hy = (x1 - x0) / 2; d = min(x - x0, x1 - x)
    return z + rise * min(d, hy) / hy


def chimney(parent, name, x, y, z_in, z_roof, pal, size=0.6, above=0.55, kind="orange", flues=1):
    """Mutfak bacası: çatı arasından (z_in) çıkan sıvalı gövde + çatı dibinde taş yaka + üstte metal dikmeler üstünde
    kiremit şapka (yağmur girmez, duman yanlardan çıkar); şapka altında koyu baca ağızları."""
    tile, rib = roof_mats(kind)
    zt = z_roof + above
    K.box(parent, name + "_stack", (x, y, (z_in + zt) / 2), (size, size, zt - z_in), pal["plaster"], col=True)
    K.box(parent, name + "_collar", (x, y, z_roof - 0.15), (size + 0.14, size + 0.14, 0.5), pal["stone_dk"])
    K.box(parent, name + "_band", (x, y, zt - 0.06), (size + 0.1, size + 0.1, 0.12), pal["plaster_dk"])
    for i in range(flues):
        fx = x + (i - (flues - 1) / 2) * size * 0.45
        K.cyl(parent, "%s_flue%d" % (name, i), (fx, y, zt + 0.08), size * 0.16, 0.2, pal["metal"], segs=10)
        K.cyl(parent, "%s_mouth%d" % (name, i), (fx, y, zt + 0.185), size * 0.12, 0.02, pal["glass"], segs=10)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box(parent, "%s_leg%d%d" % (name, sx, sy), (x + sx * size * 0.42, y + sy * size * 0.42, zt + 0.17), (0.05, 0.05, 0.34), pal["metal"])
    o = K.cyl(parent, name + "_cap", (0, 0, 0), size * 0.95, 0.26, tile, segs=4, r2=0.03)
    o.location = (x, y, zt + 0.34 + 0.13); o.rotation_euler = (0, 0, math.pi / 4)
    K.box(parent, name + "_capBase", (x, y, zt + 0.35), (size + 0.2, size + 0.2, 0.04), rib)


# ------------------------------------------------------------------ animasyon (60 FPS kusursuz döngü)
LOOP = 240        # 4 sn @ 60 FPS; ilk ve son kare aynı (0 ve 240)
_anim_objs = []


def join(objs, name):
    """Birden çok parçayı tek nesnede birleştir (birlikte sallansın)."""
    bpy = K.bpy
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o


def set_pivot(o, pivot):
    pv = Vector(pivot)
    o.data.transform(Matrix.Translation(-pv))
    o.location = Vector(o.location) + pv


def sway(o, pivot, amp_deg=(3.0, 3.0, 0.0), periods=(1, 1, 1), phase=0.0):
    """Asılı parça salınımı: pivot etrafında X/Y/Z dönme, döngüde tam sayıda periyot (kusursuz döngü)."""
    set_pivot(o, pivot)
    o.rotation_mode = 'XYZ'
    for f in range(0, LOOP + 1, 4):
        t = f / LOOP
        r = [math.radians(amp_deg[i]) * math.sin(2 * math.pi * (periods[i] * t) + phase + i * 1.3) for i in range(3)]
        o.rotation_euler = r
        o.keyframe_insert("rotation_euler", frame=f)
    _anim_objs.append(o)


def cloth(parent, name, top_center, width, height, material, axis='X', nx=8, nz=5, thick=0.0):
    """Asılı kumaş (çamaşır / noren / perde): ızgara mesh, üst kenar orta = top_center. axis = kumaşın genişlik yönü."""
    bm = bmesh.new()
    grid = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u = -width / 2 + width * i / nx
            z = -height * j / nz
            v = (u, 0.0, z) if axis == 'X' else (0.0, u, z)
            row.append(bm.verts.new(v))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            bm.faces.new([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
    if thick > 0:
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
    o = K.mesh_obj(parent, name, bm, material)
    o.location = Vector(top_center)
    return o


def wave(o, axis='X', amp=0.08, periods=2, phase=0.0, sway_deg=6.0, width=None):
    """Rüzgârda dalgalanma: iki şekil anahtarı (sin / cos dalga, alta doğru büyür) + üst kenar etrafında salınım.
    Anahtar değerleri sin/cos ile döner → yürüyen dalga, kusursuz döngü."""
    me = o.data
    o.shape_key_add(name="Basis")
    zs = [v.co.z for v in me.vertices]
    zmin = min(zs) if min(zs) < -1e-4 else -1.0
    us = [(v.co.x if axis == 'X' else v.co.y) for v in me.vertices]
    W = (max(us) - min(us)) or 1.0
    for kn, fn in (("w_sin", math.sin), ("w_cos", math.cos)):
        kb = o.shape_key_add(name=kn)
        kb.slider_min = -1.0
        for i, v in enumerate(me.vertices):
            depth = v.co.z / zmin           # 0 üstte, 1 altta
            u = (us[i] - min(us)) / W
            d = amp * depth * fn(2 * math.pi * u * 1.2)
            if axis == 'X':
                kb.data[i].co.y = v.co.y + d
            else:
                kb.data[i].co.x = v.co.x + d
    key = me.shape_keys
    for f in range(0, LOOP + 1, 4):
        t = 2 * math.pi * periods * f / LOOP + phase
        key.key_blocks["w_sin"].value = math.sin(t)
        key.key_blocks["w_sin"].keyframe_insert("value", frame=f)
        key.key_blocks["w_cos"].value = math.cos(t)
        key.key_blocks["w_cos"].keyframe_insert("value", frame=f)
    if sway_deg:
        o.rotation_mode = 'XYZ'
        ax = 0 if axis == 'X' else 1
        for f in range(0, LOOP + 1, 4):
            r = [0.0, 0.0, 0.0]
            r[ax] = math.radians(sway_deg) * (0.5 + 0.5 * math.sin(2 * math.pi * f / LOOP + phase))
            o.rotation_euler = r
            o.keyframe_insert("rotation_euler", frame=f)
    _anim_objs.append(o)


def finalize_anim(asset):
    """Tüm eylemleri '<asset>_loop' adlı NLA izlerine koy → glTF tek animasyon olarak birleştirir. Doğrusal ara değer."""
    sc = K.bpy.context.scene
    sc.frame_start, sc.frame_end = 0, LOOP - 1
    tr = asset + "_loop"
    for o in _anim_objs:
        for idb in (o, o.data.shape_keys if o.type == 'MESH' else None):
            if idb is None or idb.animation_data is None or idb.animation_data.action is None:
                continue
            act = idb.animation_data.action
            for fc in act.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
            act.name = "%s_%s" % (tr, o.name)
            t = idb.animation_data.nla_tracks.new()
            t.name = tr
            t.strips.new(tr, 0, act)
            idb.animation_data.action = None
