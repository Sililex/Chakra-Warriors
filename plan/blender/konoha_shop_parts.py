"""Konoha dükkân parçaları (asset_kit üstüne; asset_kit'e dokunmaz).

Tek bmesh'te biriken parça yapıcı (MB), kalça / beşik çatı (kiremit sıraları gerçek 3B tüp), eğri saçaklı sundurma,
açıklıklı duvar, kafes pencere, noren, kâğıt fener, levha (yazı = kabarık koyu çizgi blokları, doku yok), tabure / bank.
Koordinat: X en, Y derinlik (+Y binanın içi), Z yukarı; dükkân önü -Y.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import asset_kit as K


class MB:
    """Çok malzemeli tek mesh yapıcı. mi = malzeme sırası (obj(..., mats) listesindeki)."""

    def __init__(self):
        self.bm = bmesh.new()

    def _mi(self, verts, mi):
        fs = set()
        for v in verts:
            fs.update(v.link_faces)
        for f in fs:
            f.material_index = mi

    def box(self, center, size, mi=0, rot=None):
        r = bmesh.ops.create_cube(self.bm, size=1.0)
        vs = r["verts"]
        bmesh.ops.scale(self.bm, vec=Vector(size), verts=vs)
        if rot is not None:
            m = rot if isinstance(rot, Matrix) else (Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[2], 3, 'Z'))
            bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=m, verts=vs)
        bmesh.ops.translate(self.bm, vec=Vector(center), verts=vs)
        self._mi(vs, mi)
        return vs

    def tube(self, p0, p1, r, mi=0, segs=6, r2=None, cap=True):
        p0 = Vector(p0); p1 = Vector(p1)
        d = p1 - p0
        L = d.length
        if L < 1e-4:
            return []
        res = bmesh.ops.create_cone(self.bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=r,
                                    radius2=r if r2 is None else r2, depth=L)
        vs = res["verts"]
        q = d.normalized().to_track_quat('Z', 'Y').to_matrix()
        bmesh.ops.rotate(self.bm, cent=(0, 0, 0), matrix=q, verts=vs)
        bmesh.ops.translate(self.bm, vec=(p0 + p1) / 2, verts=vs)
        self._mi(vs, mi)
        return vs

    def ball(self, center, r, scale=(1, 1, 1), mi=0, segs=10, rings=6):
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=r)
        vs = res["verts"]
        bmesh.ops.scale(self.bm, vec=Vector(scale), verts=vs)
        bmesh.ops.translate(self.bm, vec=Vector(center), verts=vs)
        self._mi(vs, mi)
        return vs

    def solid(self, verts, faces, fmi):
        """Kapalı çokyüzlü: verts listesi, faces = indeks demetleri, fmi = yüz başı malzeme."""
        vs = [self.bm.verts.new(v) for v in verts]
        nf = []
        for f, mi in zip(faces, fmi):
            ff = self.bm.faces.new([vs[i] for i in f])
            ff.material_index = mi
            nf.append(ff)
        bmesh.ops.recalc_face_normals(self.bm, faces=nf)
        return vs

    def prism_x(self, pts_yz, x0, x1, mi=0, cap_mi=None):
        """YZ profilini X0..X1 boyunca uzat."""
        n = len(pts_yz)
        verts = [(x0, y, z) for y, z in pts_yz] + [(x1, y, z) for y, z in pts_yz]
        faces = [tuple(range(n)), tuple(range(n, 2 * n))]
        fmi = [mi if cap_mi is None else cap_mi] * 2
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i)); fmi.append(mi)
        return self.solid(verts, faces, fmi)

    def prism_z(self, pts_xy, z0, z1, mi=0):
        n = len(pts_xy)
        verts = [(x, y, z0) for x, y in pts_xy] + [(x, y, z1) for x, y in pts_xy]
        faces = [tuple(range(n)), tuple(range(n, 2 * n))]
        fmi = [mi, mi]
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, n + j, n + i)); fmi.append(mi)
        return self.solid(verts, faces, fmi)

    def obj(self, parent, name, mats, col=False, colonly=False):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in mats:
            me.materials.append(m)
        suffix = "-colonly" if colonly else ("-col" if col else "")
        o = bpy.data.objects.new(name + suffix, me)
        return K._link(o, parent)


def glyphs(mb, center, cell, n, mi, axis='X', vertical=False, face='-Y', seed=1, depth=0.03):
    """Levha yazısı: hücre başına 3-6 kabarık koyu çizgi (kanji çizgisi gibi). center = levha ön yüzü ortası.
    axis = levhanın uzandığı yatay yön; vertical=True ise karakterler alt alta."""
    rnd = random.Random(seed)
    sgn = -1 if face.startswith('-') else 1
    for c in range(n):
        off = (c - (n - 1) / 2) * cell
        if vertical:
            u0, v0 = 0.0, -off
        else:
            u0, v0 = off, 0.0
        s = cell * 0.78
        strokes = []
        # üst yatay + orta dikey + karışık
        strokes.append((0, s * 0.32, s * 0.8, s * 0.09))
        strokes.append((rnd.uniform(-0.1, 0.1) * s, 0, s * 0.09, s * 0.85))
        for _ in range(rnd.randint(2, 4)):
            if rnd.random() < 0.5:
                strokes.append((rnd.uniform(-0.2, 0.2) * s, rnd.uniform(-0.4, 0.2) * s, rnd.uniform(0.4, 0.85) * s, s * 0.08))
            else:
                strokes.append((rnd.uniform(-0.35, 0.35) * s, rnd.uniform(-0.2, 0.1) * s, s * 0.08, rnd.uniform(0.35, 0.6) * s))
        for du, dv, w, h in strokes:
            u = u0 + du; v = v0 + dv
            if axis == 'X':
                mb.box((center[0] + u, center[1] + sgn * depth / 2, center[2] + v), (w, depth, h), mi)
            else:
                mb.box((center[0] + sgn * depth / 2, center[1] + u, center[2] + v), (depth, w, h), mi)


def sign(mb, center, w, h, mi_board, mi_frame, mi_ink, n, face='-Y', vertical=False, seed=1, thick=0.08):
    """Dikdörtgen levha + çerçeve + kabarık yazı. face: yazının baktığı yön (-Y / +X / -X)."""
    cx, cy, cz = center
    if face in ('-Y', '+Y'):
        mb.box((cx, cy, cz), (w, thick, h), mi_board)
        fr = 0.06
        sg = -1 if face == '-Y' else 1
        for dz in (h / 2, -h / 2):
            mb.box((cx, cy + sg * thick * 0.25, cz + dz), (w + fr, thick * 1.3, fr), mi_frame)
        for dx in (w / 2, -w / 2):
            mb.box((cx + dx, cy + sg * thick * 0.25, cz), (fr, thick * 1.3, h + fr), mi_frame)
        cell = (h * 0.8 / n) if vertical else min(h * 0.8, w * 0.9 / n)
        glyphs(mb, (cx, cy + sg * thick / 2, cz), cell, n, mi_ink, 'X', vertical, face, seed)
    else:
        mb.box((cx, cy, cz), (thick, w, h), mi_board)
        fr = 0.06
        sg = -1 if face == '-X' else 1
        for dz in (h / 2, -h / 2):
            mb.box((cx + sg * thick * 0.25, cy, cz + dz), (thick * 1.3, w + fr, fr), mi_frame)
        for dy in (w / 2, -w / 2):
            mb.box((cx + sg * thick * 0.25, cy + dy, cz), (thick * 1.3, fr, h + fr), mi_frame)
        cell = (h * 0.8 / n) if vertical else min(h * 0.8, w * 0.9 / n)
        glyphs(mb, (cx + sg * thick / 2, cy, cz), cell, n, mi_ink, 'Y', vertical, face, seed)


def roof(parent, name, cx, cy, W, D, z0, h, mats, gable=False, thick=0.22, rib_pitch=0.42, rib_r=0.055,
         ridge_r=0.16, kawara=False, col=True, along='X'):
    """Kalça (gable=False) ya da beşik çatı. W,D = saçak dahil dış ölçü; z0 = saçak altı; h = mahya yüksekliği (saçak üstünden).
    mats = [kiremit, alın tahtası, saçak altı, beşik üçgeni, kiremit sırası, mahya]. along: mahya yönü 'X' ya da 'Y'.
    Gövde katı çatı (çarpışma = çatının kendi eğimi); kiremit sıraları ayrı mesh (çarpışmasız)."""
    if along == 'Y':
        mp = lambda u, v, z: (cx + v, cy + u, z)   # yerel u=mahya yönü → Y
        Wl, Dl = D, W
    else:
        mp = lambda u, v, z: (cx + u, cy + v, z)
        Wl, Dl = W, D
    hu, hv = Wl / 2, Dl / 2
    rr = 0.0 if gable else min(hv, hu)       # kalça içeri kayması
    zt = z0 + thick
    zr = zt + h
    V = [mp(-hu, -hv, z0), mp(hu, -hv, z0), mp(hu, hv, z0), mp(-hu, hv, z0),
         mp(-hu, -hv, zt), mp(hu, -hv, zt), mp(hu, hv, zt), mp(-hu, hv, zt),
         mp(-hu + rr, 0, zr), mp(hu - rr, 0, zr)]
    F = [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
         (4, 5, 9, 8), (6, 7, 8, 9), (5, 6, 9), (7, 4, 8)]
    end_mi = 3 if gable else 0
    FM = [2, 1, 1, 1, 1, 0, 0, end_mi, end_mi]
    mb = MB()
    mb.solid(V, F, FM)
    o = mb.obj(parent, name, mats[:4], col=col)
    # kiremit sıraları
    rb = MB()
    a = math.atan2(h, hv)
    ta = math.tan(a)
    lift = rib_r * 0.45
    n_u = int(Wl / rib_pitch)
    for k in range(n_u):
        u = -hu + rib_pitch * (k + 0.5)
        run = hv if gable else min(hv, hu - abs(u))
        if run < 0.08:
            continue
        for sv in (-1, 1):
            p0 = mp(u, sv * hv, zt + lift)
            p1 = mp(u, sv * (hv - run), zt + run * ta + lift)
            rb.tube(p0, p1, rib_r, 1, segs=6)
            if kawara:
                q = mp(u, sv * (hv + 0.02), zt + lift)
                e = mp(u, sv * (hv - 0.05), zt + lift)
                rb.tube(q, e, rib_r * 1.7, 1, segs=8)
    if not gable:
        n_v = int(Dl / rib_pitch)
        for k in range(n_v):
            v = -hv + rib_pitch * (k + 0.5)
            run = hv - abs(v)
            if run < 0.08:
                continue
            for su in (-1, 1):
                p0 = mp(su * hu, v, zt + lift)
                p1 = mp(su * (hu - run), v, zt + run * ta + lift)
                rb.tube(p0, p1, rib_r, 1, segs=6)
                if kawara:
                    rb.tube(mp(su * (hu + 0.02), v, zt + lift), mp(su * (hu - 0.05), v, zt + lift), rib_r * 1.7, 1, segs=8)
        # kalça mahyaları
        for su in (-1, 1):
            for sv in (-1, 1):
                rb.tube(mp(su * hu, sv * hv, zt + 0.06), mp(su * (hu - rr), 0, zr + 0.06), ridge_r * 0.75, 2, segs=8)
    else:
        # beşik kenar (kiraha) tahtası
        for su in (-1, 1):
            for sv in (-1, 1):
                rb.tube(mp(su * (hu + 0.04), sv * (hv + 0.05), zt - 0.02), mp(su * (hu + 0.04), 0, zr + 0.02), 0.09, 1, segs=4)
    rb.tube(mp(-hu + rr - (0.1 if gable else 0), 0, zr + 0.05), mp(hu - rr + (0.1 if gable else 0), 0, zr + 0.05), ridge_r, 2, segs=8)
    rb.obj(parent, name + "_tiles", [mats[0], mats[4], mats[5]])
    return o


def shed(parent, name, x0, x1, y_out, y_in, z_out, z_in, mats, thick=0.12, rib_pitch=0.38, rib_r=0.045,
         curve=0.0, nseg=1, col=True, ribs=True, fascia=0.18):
    """Tek eğimli sundurma / tente (dış kenar y_out, z_out; duvar tarafı y_in, z_in).
    curve>0: dış kenar yukarı kıvrık (sori). mats = [üst yüz, alın / alt, sıra]."""
    pts = []
    for i in range(nseg + 1):
        t = i / nseg
        y = y_out + (y_in - y_out) * t
        z = z_out + (z_in - z_out) * t + curve * (1 - t) ** 2
        pts.append((y, z))
    top = [(y, z) for y, z in pts]
    bot = [(y, z - thick) for y, z in reversed(pts)]
    # dış alın tahtası biraz kalın
    prof = top + bot
    mb = MB()
    mb.prism_x(prof, x0, x1, 0, cap_mi=1)
    mb.box(((x0 + x1) / 2, y_out - 0.02, pts[0][1] - fascia / 2 + 0.02), (x1 - x0 + 0.04, 0.06, fascia), 1)
    o = mb.obj(parent, name, mats[:2], col=col)
    if ribs:
        rb = MB()
        n = int((x1 - x0) / rib_pitch)
        for k in range(n):
            x = x0 + rib_pitch * (k + 0.5)
            for i in range(nseg):
                (ya, za), (yb, zb) = pts[i], pts[i + 1]
                rb.tube((x, ya, za + rib_r * 0.4), (x, yb, zb + rib_r * 0.4), rib_r, 0, segs=6, cap=(i == 0))
        rb.obj(parent, name + "_ribs", [mats[2]])
    return o


def wall(parent, name, axis, fixed, a0, a1, z0, z1, t, mat, openings=(), col=True):
    """Açıklıklı düz duvar. axis 'X': duvar X boyunca uzanır, y=fixed merkez. openings = [(a_lo, a_hi, z_lo, z_hi)].
    Parçalar tek mesh, çarpışmalı."""
    cuts = sorted({a0, a1, *[o[0] for o in openings], *[o[1] for o in openings]})
    mb = MB()
    for i in range(len(cuts) - 1):
        ca, cb = cuts[i], cuts[i + 1]
        if cb - ca < 1e-4:
            continue
        mid = (ca + cb) / 2
        holes = sorted([(o[2], o[3]) for o in openings if o[0] <= mid <= o[1]])
        zz = z0
        segs = []
        for hz0, hz1 in holes:
            if hz0 > zz:
                segs.append((zz, hz0))
            zz = max(zz, hz1)
        if zz < z1:
            segs.append((zz, z1))
        for s0, s1 in segs:
            if s1 - s0 < 1e-4:
                continue
            if axis == 'X':
                mb.box((mid, fixed, (s0 + s1) / 2), (cb - ca, t, s1 - s0), 0)
            else:
                mb.box((fixed, mid, (s0 + s1) / 2), (t, cb - ca, s1 - s0), 0)
    return mb.obj(parent, name, [mat], col=col)


def opening_frame(mb, axis, fixed, a0, a1, z0, z1, mi_frame, mi_dark, depth=0.8, face=-1, fw=0.12, sill=True):
    """Açıklık pervazı + arkasında koyu derinlik kutusu. face=-1: dış yüz -Y (ya da -X)."""
    ac = (a0 + a1) / 2; w = a1 - a0; h = z1 - z0
    def B(a, off, z, sa, sd, sz, mi):
        if axis == 'X':
            mb.box((a, fixed + off, z), (sa, sd, sz), mi)
        else:
            mb.box((fixed + off, a, z), (sd, sa, sz), mi)
    # pervaz
    B(a0 - fw / 2, face * 0.06, (z0 + z1) / 2 + fw / 2, fw, 0.16, h + fw, mi_frame)
    B(a1 + fw / 2, face * 0.06, (z0 + z1) / 2 + fw / 2, fw, 0.16, h + fw, mi_frame)
    B(ac, face * 0.06, z1 + fw / 2, w + 2 * fw, 0.18, fw, mi_frame)
    if sill and z0 > 0.05:
        B(ac, face * 0.08, z0 - 0.04, w + 2 * fw, 0.22, 0.08, mi_frame)
    # koyu derinlik
    B(ac, -face * abs(depth), (z0 + z1) / 2, w + 0.1, 0.05, h + 0.1, mi_dark)   # her zaman içeride


def lattice(mb, axis, fixed, a0, a1, z0, z1, mi, n=None, bar=0.05, face=-1, horiz=1):
    """Kafes: dikey çıtalar (+ yatay kuşak)."""
    w = a1 - a0
    n = n or max(3, int(w / 0.14))
    for k in range(n + 1):
        a = a0 + w * k / n
        if axis == 'X':
            mb.box((a, fixed + face * 0.02, (z0 + z1) / 2), (bar, bar, z1 - z0), mi)
        else:
            mb.box((fixed + face * 0.02, a, (z0 + z1) / 2), (bar, bar, z1 - z0), mi)
    for j in range(horiz):
        z = z0 + (z1 - z0) * (j + 1) / (horiz + 1)
        if axis == 'X':
            mb.box(((a0 + a1) / 2, fixed + face * 0.04, z), (w, bar, bar), mi)
        else:
            mb.box((fixed + face * 0.04, (a0 + a1) / 2, z), (bar, w, bar), mi)


def noren(mb, x0, x1, z_top, length, y, n, mi_cloth, mi_mark=None, mi_rod=None, gap=0.05, mark='disc', axis='X'):
    """Kapı perdesi: n şerit, aralarında yarık; üstte çubuk; şerit ortasında kabarık arma."""
    w = (x1 - x0 - gap * (n - 1)) / n
    for k in range(n):
        a = x0 + k * (w + gap) + w / 2
        zc = z_top - length / 2
        if axis == 'X':
            mb.box((a, y, zc), (w, 0.025, length), mi_cloth)
        else:
            mb.box((y, a, zc), (0.025, w, length), mi_cloth)
        if mi_mark is not None:
            r = min(w, length) * 0.28
            zc2 = z_top - length * 0.42
            if axis == 'X':
                if mark == 'disc':
                    mb.tube((a, y - 0.02, zc2), (a, y - 0.005, zc2), r, mi_mark, segs=14)
                else:
                    mb.box((a, y - 0.015, zc2), (r * 1.6, 0.02, r * 0.3), mi_mark)
                    mb.box((a, y - 0.015, zc2), (r * 0.3, 0.02, r * 1.6), mi_mark)
            else:
                if mark == 'disc':
                    mb.tube((y - 0.02, a, zc2), (y - 0.005, a, zc2), r, mi_mark, segs=14)
                else:
                    mb.box((y - 0.015, a, zc2), (0.02, r * 1.6, r * 0.3), mi_mark)
    if mi_rod is not None:
        if axis == 'X':
            mb.tube((x0 - 0.1, y, z_top + 0.03), (x1 + 0.1, y, z_top + 0.03), 0.035, mi_rod, segs=6)
        else:
            mb.tube((y, x0 - 0.1, z_top + 0.03), (y, x1 + 0.1, z_top + 0.03), 0.035, mi_rod, segs=6)


def lantern(mb, pos, r, h, mi_paper, mi_cap, mi_ink=None, hang=0.3, seed=0, face='-Y'):
    """Kâğıt fener (chōchin): fıçı gövde + koyu kapaklar + asma ip + ön yüzde kabarık çizgi."""
    x, y, z = pos
    mb.ball((x, y, z), r, (1, 1, h / (2 * r)), mi_paper, segs=12, rings=8)
    for s in (-1, 1):
        mb.tube((x, y, z + s * h * 0.46), (x, y, z + s * h * 0.53), r * 0.62, mi_cap, segs=10)
    # çember çizgileri
    for t in (-0.25, 0.0, 0.25):
        rr = r * math.sqrt(max(0.0, 1 - (2 * t) ** 2)) + 0.006
        mb.tube((x, y, z + t * h - 0.006), (x, y, z + t * h + 0.006), rr, mi_cap, segs=12, cap=False)
    if hang > 0:
        mb.tube((x, y, z + h * 0.53), (x, y, z + h * 0.53 + hang), 0.012, mi_cap, segs=4)
    if mi_ink is not None:
        sg = -1 if face == '-Y' else 1
        glyphs(mb, (x, y + sg * r * 0.98, z), h * 0.32, 2, mi_ink, 'X', True, face, seed, depth=0.02)


def stool(mb, pos, mi_seat, mi_leg, h=0.72, r=0.19):
    x, y, z = pos
    mb.tube((x, y, z + h - 0.07), (x, y, z + h), r, mi_seat, segs=12)
    mb.tube((x, y, z), (x, y, z + h - 0.07), 0.035, mi_leg, segs=6)
    mb.tube((x, y, z), (x, y, z + 0.03), r * 0.8, mi_leg, segs=10)


def bench(mb, x0, x1, y, depth, h, mi_top, mi_leg, axis='X', z=0.0):
    w = x1 - x0
    if axis == 'X':
        mb.box(((x0 + x1) / 2, y, z + h - 0.03), (w, depth, 0.06), mi_top)
        for xx in (x0 + 0.12, x1 - 0.12):
            mb.box((xx, y, z + (h - 0.06) / 2), (0.08, depth * 0.85, h - 0.06), mi_leg)
    else:
        mb.box((y, (x0 + x1) / 2, z + h - 0.03), (depth, w, 0.06), mi_top)
        for xx in (x0 + 0.12, x1 - 0.12):
            mb.box((y, xx, z + (h - 0.06) / 2), (depth * 0.85, 0.08, h - 0.06), mi_leg)


def posts_beam(mb, xs, y, z0, z1, mi, size=0.22, beam=True, beam_h=0.24):
    for x in xs:
        mb.box((x, y, (z0 + z1) / 2), (size, size, z1 - z0), mi)
    if beam:
        mb.box(((min(xs) + max(xs)) / 2, y, z1 - beam_h / 2), (max(xs) - min(xs) + size, size + 0.04, beam_h), mi)


def closeup(name, target, dist, yaw_deg=20, pitch_deg=10, tag="front", res=(1600, 900), lens=30):
    """K.finish'ten SONRA çağrılır (ışık / zemin / figür hazır): ön cepheye yakın çekim, Ekran görüntüleri klasörüne."""
    import os
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("close_" + tag); cd.lens = lens
    co = bpy.data.objects.new("close_" + tag, cd); sc.collection.objects.link(co)
    c = Vector(target)
    yaw = math.radians(yaw_deg); pit = math.radians(pitch_deg)
    co.location = c + Vector((math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit))) * dist
    co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.eevee.taa_render_samples = 16
    p = os.path.join(K.OUT_SHOT, "%s_%s.png" % (name, tag))
    if os.path.exists(p):
        os.remove(p)
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("CLOSEUP", p)
    return p


def clear_outputs(name):
    """Blender var olan sayfa png'sinin üstüne yazamıyor (Invalid argument): finish'ten önce eski çıktıları sil."""
    import os
    for ext in (".png", ".mp4"):
        p = os.path.join(K.OUT_SHOT, name + ext)
        if os.path.exists(p):
            os.remove(p)


# ------------------------------------------------------------------ asılı parça animasyonu (60 FPS kusursuz döngü)
LOOP_FRAMES = 120          # 2 sn @ 60 FPS; 4 sn video = 2 tam döngü
_anim = []


def pivot_obj(parent, name, mb, mats, pivot):
    """MB'yi nesneye çevir, orijini pivot'a (asılma noktası) taşı: dönme oradan olur."""
    pv = Vector(pivot)
    bmesh.ops.translate(mb.bm, vec=-pv, verts=mb.bm.verts)
    o = mb.obj(parent, name, mats)
    o.location = pv
    return o


def swing(o, ax=0.0, ay=0.0, az=0.0, phase=0.0, harm=1, step=4):
    """rotation_euler üzerinde sinüs salınım; harm = döngüdeki tam dalga sayısı (tamsayı → ilk-son kare aynı).
    İkinci harmonik küçük katkı: düzensiz rüzgâr hissi, yine kusursuz döngü."""
    N = LOOP_FRAMES
    o.rotation_mode = 'XYZ'
    base = o.rotation_euler.copy()
    for f in range(0, N + 1, step):
        t = 2 * math.pi * f / N
        s1 = math.sin(harm * t + phase) + 0.3 * math.sin(2 * harm * t + 1.7 * phase + 0.6)
        s2 = math.sin(harm * t + phase + 1.1) + 0.25 * math.sin(3 * t + phase)
        o.rotation_euler = (base.x + ax * s1, base.y + ay * s2, base.z + az * math.sin(harm * t + phase + 2.0))
        o.keyframe_insert("rotation_euler", frame=1 + f)
    o.rotation_euler = base
    _anim.append(o)
    return o


def bake_loop(name):
    """Tüm salınım aksiyonlarını '<name>_loop' adlı NLA izine koy: glTF tek animasyon '<name>_loop' olur
    (ölçüldü: aynı adlı NLA izleri birleşir). Sahne aralığı 1..LOOP_FRAMES (son kare = ilk kare, tekrar etmez)."""
    sc = bpy.context.scene
    sc.render.fps = 60
    sc.frame_start = 1
    sc.frame_end = LOOP_FRAMES
    for o in _anim:
        ad = o.animation_data
        act = ad.action
        act.name = "%s_%s" % (name, o.name)
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
            fc.modifiers.new('CYCLES')
        tr = ad.nla_tracks.new()
        tr.name = name + "_loop"
        tr.strips.new(name + "_loop", 1, act)
        ad.action = None   # yalnız NLA izi: glTF tek '<name>_loop' animasyonu yazar, video da NLA'yı oynatır
    print("LOOP_ANIM", name, len(_anim), "parts", LOOP_FRAMES, "frames")


def noren_strips(parent, name, x0, x1, z_top, length, y, n, mats, gap=0.05, glyph_seed=None, mark=None,
                 amp=0.10, axis='X', rod=True):
    """Hareketli noren: her şerit ayrı nesne (orijin üst kenarda), rüzgârda faz kaymalı salınım (dalga şeritler boyunca akar).
    mats = [bez, yazı / arma, çubuk]."""
    w = (x1 - x0 - gap * (n - 1)) / n
    objs = []
    for k in range(n):
        a = x0 + k * (w + gap) + w / 2
        mb = MB()
        zc = z_top - length / 2
        if axis == 'X':
            mb.box((a, y, zc), (w, 0.025, length), 0)
            if glyph_seed is not None:
                glyphs(mb, (a, y - 0.0125, z_top - length * 0.5), min(w, length) * 0.62, 1, 1, 'X', False, '-Y', glyph_seed + k, depth=0.018)
            if mark == 'disc':
                r = min(w, length) * 0.28
                mb.tube((a, y - 0.03, z_top - length * 0.42), (a, y - 0.005, z_top - length * 0.42), r, 1, segs=14)
                mb.tube((a, y - 0.035, z_top - length * 0.42), (a, y - 0.025, z_top - length * 0.42), r * 0.55, 0, segs=12)
            piv = (a, y, z_top)
        else:
            mb.box((y, a, zc), (0.025, w, length), 0)
            if glyph_seed is not None:
                glyphs(mb, (y - 0.0125, a, z_top - length * 0.5), min(w, length) * 0.62, 1, 1, 'Y', False, '-X', glyph_seed + k, depth=0.018)
            piv = (y, a, z_top)
        o = pivot_obj(parent, "%s_%d" % (name, k), mb, mats[:2], piv)
        if axis == 'X':
            swing(o, ax=amp, ay=amp * 0.25, phase=k * 0.7)
        else:
            swing(o, ay=amp, ax=amp * 0.25, phase=k * 0.7)
        objs.append(o)
    if rod:
        rb = MB()
        if axis == 'X':
            rb.tube((x0 - 0.1, y, z_top + 0.03), (x1 + 0.1, y, z_top + 0.03), 0.035, 0, segs=6)
        else:
            rb.tube((y, x0 - 0.1, z_top + 0.03), (y, x1 + 0.1, z_top + 0.03), 0.035, 0, segs=6)
        rb.obj(parent, name + "_rod", [mats[2]])
    return objs


def hanging_lantern(parent, name, pos, r, h, mats, hang=0.3, seed=0, amp=0.06, phase=0.0, face='-Y'):
    """Asılı kâğıt fener ayrı nesne, orijin ipin tepesinde; hafif sallanır. mats = [kâğıt, kapak, yazı]."""
    mb = MB()
    lantern(mb, pos, r, h, 0, 1, 2 if len(mats) > 2 else None, hang=hang, seed=seed, face=face)
    top = (pos[0], pos[1], pos[2] + h * 0.53 + hang)
    o = pivot_obj(parent, name, mb, mats, top)
    swing(o, ax=amp, ay=amp * 0.8, phase=phase)
    return o


def check_glb(name):
    """glb içindeki animasyonları yaz (ad, kanal sayısı, süre)."""
    import os, json, struct
    p = os.path.join(K.OUT_GLB, name + ".glb")
    d = open(p, 'rb').read()
    ln = struct.unpack('<I', d[12:16])[0]
    j = json.loads(d[20:20 + ln])
    out = []
    for a in j.get('animations', []):
        mx = 0.0
        for s in a['samplers']:
            acc = j['accessors'][s['input']]
            mx = max(mx, acc.get('max', [0])[0])
        out.append((a['name'], len(a['channels']), round(mx, 3)))
    print("GLB_ANIM", name, out)


def body(parent, name, X0, X1, Y0, Y1, H, m_wall, m_core, front=(), back=(), left=(), right=(), T=0.22, core_in=0.9,
         core_h=None):
    """Dört duvar (açıklıklı, çarpışmalı) + içte koyu katı kütle (oyuncu içeri girmez, iç mekân ayrı; açıklıklardan
    koyu derinlik görünür). front/back: (x0,x1,z0,z1); left/right: (y0,y1,z0,z1)."""
    wall(parent, name + "_front", 'X', Y0 + T / 2, X0, X1, 0, H, T, m_wall, openings=front)
    wall(parent, name + "_back", 'X', Y1 - T / 2, X0, X1, 0, H, T, m_wall, openings=back)
    wall(parent, name + "_left", 'Y', X0 + T / 2, Y0 + T, Y1 - T, 0, H, T, m_wall, openings=left)
    wall(parent, name + "_right", 'Y', X1 - T / 2, Y0 + T, Y1 - T, 0, H, T, m_wall, openings=right)
    ch = core_h or H
    K.box(parent, name + "_core", ((X0 + X1) / 2, (Y0 + core_in + Y1 - 0.4) / 2, ch / 2),
          (X1 - X0 - 0.8, Y1 - 0.4 - Y0 - core_in, ch - 0.02), m_core, col=True)
    # ince tavan kapağı (üst katlar arası boşluk görünmesin)
    K.box(parent, name + "_lid", ((X0 + X1) / 2, (Y0 + Y1) / 2, H - 0.03), (X1 - X0 - 0.1, Y1 - Y0 - 0.1, 0.06), m_core)
