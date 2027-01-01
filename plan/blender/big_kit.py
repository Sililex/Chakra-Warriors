"""Büyük yapılar için geometri toplayıcı (asset_kit üstüne; asset_kit imzalarına dokunmaz).

Binlerce küçük parça (kiremit sırası, pencere, kabartma) tek tek nesne olmasın diye her (malzeme, çarpışma) çifti
tek bir bmesh'te toplanır; flush() bunları K.mesh_obj ile kök altına koyar. Böylece glb'de az sayıda mesh olur.

    G = Geo(root)
    G.box(m, (x,y,z), (sx,sy,sz), rot=(0,0,rz), col=True)
    G.lathe(m, cx, cy, [(r,z),...], segs=48)      # kapalı (r,z) profilini döndür (tambur, saçak, kubbe)
    G.skirt_ribs(m, cx, cy, r_top, z_top, r_bot, z_bot, n)   # dairesel saçakta kiremit sıraları
    G.roof(...)                                    # kırma / beşik çatı + kiremit sıraları
    G.flush()
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix
import asset_kit as K


def rotm(rot):
    return Matrix.Rotation(rot[2], 3, 'Z') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[0], 3, 'X')


class Geo:
    def __init__(self, root):
        self.root = root
        self.parts = {}

    def _bm(self, m, col):
        key = (m.name, bool(col))
        if key not in self.parts:
            self.parts[key] = [bmesh.new(), m]
        return self.parts[key][0]

    # ---------------------------------------------------------------- temel
    def box(self, m, c, s, rot=(0, 0, 0), col=False):
        bm = self._bm(m, col)
        vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        R = rotm(rot)
        for v in vs:
            p = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
            v.co = R @ p + Vector(c)
        return vs

    def obox(self, m, c, xa, ya, s, col=False):
        """Yönlü kutu: xa/ya yerel eksenler (dik olmalı değil; içeride ortogonalleştirilir)."""
        xa = Vector(xa).normalized()
        za = xa.cross(Vector(ya)).normalized()
        ya = za.cross(xa).normalized()
        bm = self._bm(m, col)
        vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        for v in vs:
            v.co = Vector(c) + xa * (v.co.x * s[0]) + ya * (v.co.y * s[1]) + za * (v.co.z * s[2])
        return vs

    def seg_box(self, m, p0, p1, w, h, up=(0, 0, 1), col=False):
        """p0→p1 boyunca uzanan, genişlik w, kalınlık h olan çubuk (up yönü kalınlık)."""
        p0 = Vector(p0); p1 = Vector(p1)
        d = p1 - p0
        xa = d.normalized()
        upv = Vector(up)
        ya = upv.cross(xa)
        if ya.length < 1e-6:
            ya = Vector((0, 1, 0)).cross(xa)
        return self.obox(m, (p0 + p1) / 2, xa, ya, (d.length, w, h), col)

    def cyl(self, m, c, r, depth, segs=16, r2=None, axis='Z', rot=None, col=False, cap=True, smooth=True):
        bm = self._bm(m, col)
        res = bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=r,
                                    radius2=r if r2 is None else r2, depth=depth)
        vs = res["verts"]
        if axis == 'X':
            R = Matrix.Rotation(math.pi / 2, 3, 'Y')
        elif axis == 'Y':
            R = Matrix.Rotation(math.pi / 2, 3, 'X')
        else:
            R = Matrix.Identity(3)
        if rot is not None:
            R = rotm(rot) @ R
        for v in vs:
            v.co = R @ v.co + Vector(c)
        if smooth:
            self._smooth(vs)
        return vs

    def sphere(self, m, c, r, segs=16, rings=10, scale=(1, 1, 1), col=False):
        bm = self._bm(m, col)
        vs = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=r)["verts"]
        for v in vs:
            v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2])) + Vector(c)
        self._smooth(vs)
        return vs

    def _smooth(self, vs):
        fs = set()
        for v in vs:
            for f in v.link_faces:
                fs.add(f)
        for f in fs:
            f.smooth = True

    def prism(self, m, pts, z0, z1, col=False):
        """XY çokgen taban, z0..z1."""
        bm = self._bm(m, col)
        n = len(pts)
        b = [bm.verts.new((x, y, z0)) for x, y in pts]
        t = [bm.verts.new((x, y, z1)) for x, y in pts]
        bm.faces.new(list(reversed(b)))
        bm.faces.new(t)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((b[i], b[j], t[j], t[i]))
        return b + t

    def xprism(self, m, pts_yz, x0, x1, col=False):
        """YZ profil, X0..X1 (beşik alınlığı, rampa yanı)."""
        bm = self._bm(m, col)
        n = len(pts_yz)
        a = [bm.verts.new((x0, y, z)) for y, z in pts_yz]
        b = [bm.verts.new((x1, y, z)) for y, z in pts_yz]
        bm.faces.new(list(reversed(a)))
        bm.faces.new(b)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
        return a + b

    def yprism(self, m, pts_xz, y0, y1, col=False):
        bm = self._bm(m, col)
        n = len(pts_xz)
        a = [bm.verts.new((x, y0, z)) for x, z in pts_xz]
        b = [bm.verts.new((x, y1, z)) for x, z in pts_xz]
        bm.faces.new(list(reversed(a)))
        bm.faces.new(b)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
        return a + b

    def hull(self, m, pts, col=False):
        bm = self._bm(m, col)
        vs = [bm.verts.new(p) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
        return vs

    def lathe(self, m, cx, cy, prof, segs=48, a0=0.0, a1=2 * math.pi, col=False, smooth=True, cz=0.0):
        """Kapalı (r,z) profilini Z ekseni çevresinde döndür. a0..a1 kısmi ise uçlar kapanır."""
        bm = self._bm(m, col)
        full = abs((a1 - a0) - 2 * math.pi) < 1e-6
        nA = segs if full else segs + 1
        rings = []
        for i in range(nA):
            a = a0 + (a1 - a0) * i / segs
            ca, sa = math.cos(a), math.sin(a)
            rings.append([bm.verts.new((cx + r * ca, cy + r * sa, cz + z)) for r, z in prof])
        n = len(prof)
        fs = []
        for i in range(segs):
            A = rings[i]; B = rings[(i + 1) % nA]
            for k in range(n):
                l = (k + 1) % n
                vv = [A[k], A[l], B[l], B[k]]
                # r=0 noktasında dejenere dörtgen → üçgen
                uniq = []
                for v in vv:
                    if not any((v.co - u.co).length < 1e-6 for u in uniq):
                        uniq.append(v)
                if len(uniq) >= 3:
                    try:
                        f = bm.faces.new(uniq)
                        f.smooth = smooth
                    except ValueError:
                        pass
        if not full:
            for R_ in (rings[0], rings[-1]):
                uniq = []
                for v in R_:
                    if not any((v.co - u.co).length < 1e-6 for u in uniq):
                        uniq.append(v)
                try:
                    bm.faces.new(uniq)
                except ValueError:
                    pass
        return rings

    def tube(self, m, pts, radii, segs=8, col=False, cap=True):
        """Nokta dizisi boyunca daire kesitli boru (eğri boynuz, su borusu)."""
        bm = self._bm(m, col)
        pts = [Vector(p) for p in pts]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(pts)
        rings = []
        prev_n = None
        for i, p in enumerate(pts):
            if i == 0:
                t = pts[1] - pts[0]
            elif i == len(pts) - 1:
                t = pts[-1] - pts[-2]
            else:
                t = (pts[i + 1] - pts[i - 1])
            t.normalize()
            if prev_n is None:
                ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
                nrm = t.cross(ref).normalized()
            else:
                nrm = (prev_n - t * prev_n.dot(t)).normalized()
            prev_n = nrm
            bn = t.cross(nrm)
            ring = []
            for k in range(segs):
                a = 2 * math.pi * k / segs
                ring.append(bm.verts.new(p + (nrm * math.cos(a) + bn * math.sin(a)) * radii[i]))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for k in range(segs):
                l = (k + 1) % segs
                f = bm.faces.new((rings[i][k], rings[i][l], rings[i + 1][l], rings[i + 1][k]))
                f.smooth = True
        if cap:
            bm.faces.new(list(reversed(rings[0])))
            bm.faces.new(rings[-1])
        return rings

    # ---------------------------------------------------------------- mimari
    def skirt_ribs(self, m, cx, cy, r_top, z_top, r_bot, z_bot, n, w=0.14, h=0.08, a0=0.0, a1=2 * math.pi, skip=None):
        """Dairesel saçağın üstüne radyal kiremit sıraları (gerçek kabarık çubuk)."""
        full = abs((a1 - a0) - 2 * math.pi) < 1e-6
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5) / n if not full else a0 + 2 * math.pi * i / n
            if skip and skip(a):
                continue
            ca, sa = math.cos(a), math.sin(a)
            p0 = Vector((cx + r_top * ca, cy + r_top * sa, z_top))
            p1 = Vector((cx + r_bot * ca, cy + r_bot * sa, z_bot))
            d = (p1 - p0).normalized()
            tang = Vector((-sa, ca, 0))
            nrm = tang.cross(d).normalized()
            if nrm.z < 0:
                nrm = -nrm
            c = (p0 + p1) / 2 + nrm * (h / 2)
            self.obox(m, c, d, tang, ((p1 - p0).length, w, h))

    def ring_band(self, m, cx, cy, r, z0, z1, depth=0.25, segs=48, col=False, a0=0.0, a1=2 * math.pi):
        """Tamburun dışına kat bandı (silmesi): r..r+depth."""
        return self.lathe(m, cx, cy, [(r - 0.05, z0), (r + depth, z0), (r + depth, z1), (r - 0.05, z1)], segs, a0, a1, col=col)

    def curved_window(self, m_glass, m_frame, cx, cy, r, ang, z, w, h, sill=True):
        """Silindir duvara pencere: koyu cam yüzeyden 3 cm içeri gömülü görünür, çerçeve + denizlik dışarı taşar."""
        ca, sa = math.cos(ang), math.sin(ang)
        out = Vector((ca, sa, 0)); tang = Vector((-sa, ca, 0))
        base = Vector((cx, cy, 0)) + out * r
        self.obox(m_glass, base + Vector((0, 0, z)) + out * 0.01, tang, Vector((0, 0, 1)), (w, h, 0.06))
        if m_frame is not None:
            fw = 0.1
            for dz in (h / 2 + fw / 2, -h / 2 - fw / 2):
                self.obox(m_frame, base + Vector((0, 0, z + dz)) + out * 0.06, tang, Vector((0, 0, 1)), (w + 2 * fw, fw, 0.12))
            for dx in (w / 2 + fw / 2, -w / 2 - fw / 2):
                self.obox(m_frame, base + Vector((0, 0, z)) + out * 0.06 + tang * dx, tang, Vector((0, 0, 1)), (fw, h, 0.12))
            if sill:
                self.obox(m_frame, base + Vector((0, 0, z - h / 2 - fw - 0.04)) + out * 0.1, tang, Vector((0, 0, 1)), (w + 0.35, 0.08, 0.2))

    def flat_window(self, m_glass, m_frame, c, w, h, face='-Y', frame=0.1, sill=True, mull=0):
        """Düz duvara pencere. c = duvar yüzündeki merkez; face duvarın baktığı yön."""
        nx = {'-Y': (0, -1, 0), '+Y': (0, 1, 0), '-X': (-1, 0, 0), '+X': (1, 0, 0)}[face]
        n = Vector(nx); up = Vector((0, 0, 1)); t = up.cross(n) if face in ('-Y', '+Y') else n.cross(up)
        t = Vector((abs(t.x), abs(t.y), 0))
        c = Vector(c)
        self.obox(m_glass, c + n * 0.01, t, up, (w, h, 0.06))
        if m_frame is None:
            return
        fw = frame
        for dz in (h / 2 + fw / 2, -h / 2 - fw / 2):
            self.obox(m_frame, c + up * dz + n * 0.06, t, up, (w + 2 * fw, fw, 0.12))
        for dx in (w / 2 + fw / 2, -w / 2 - fw / 2):
            self.obox(m_frame, c + t * dx + n * 0.06, t, up, (fw, h, 0.12))
        for k in range(mull):
            dx = -w / 2 + w * (k + 1) / (mull + 1)
            self.obox(m_frame, c + t * dx + n * 0.04, t, up, (0.05, h, 0.06))
        if sill:
            self.obox(m_frame, c + up * (-h / 2 - fw - 0.04) + n * 0.1, t, up, (w + 0.3, 0.08, 0.2))

    def roof(self, m, m_tile, cx, cy, z_eave, wx, dy, rise, ov=0.8, kind='hip', axis='X', thick=0.25,
             rib=0.45, rib_w=0.12, rib_h=0.07, ridge_m=None, col=True, hip_frac=None, shed_dir=None):
        """Çatı: kind 'hip' (kırma), 'gable' (beşik), 'shed' (tek eğim, shed_dir '-Y' vb.).
        wx,dy = duvar dış ölçüsü; ov saçak taşması. Çatı kütlesi katı (çarpışma eğimi kendi yüzü), üstüne
        kiremit sıraları ayrı kabarık çubuk."""
        if axis == 'Y':
            # X/Y yer değiştirerek kur
            return self._roof_y(m, m_tile, cx, cy, z_eave, wx, dy, rise, ov, kind, thick, rib, rib_w, rib_h, ridge_m, col, hip_frac)
        W = wx / 2 + ov; D = dy / 2 + ov
        z0 = z_eave - thick; z1 = z_eave; zr = z_eave + rise
        if kind == 'shed':
            sgn = -1 if shed_dir in ('-Y', None) else 1
            # yüksek kenar sgn tersinde
            ylo = cy + sgn * D; yhi = cy - sgn * D
            pts = [(ylo, z0), (ylo, z1), (yhi, z1 + rise), (yhi, z1 + rise - thick)]
            if sgn > 0:
                pts = list(reversed(pts))
            self.xprism(m, pts, cx - W, cx + W, col=col)
            nr = int(2 * W / rib)
            for i in range(nr):
                x = cx - W + rib * (i + 0.5)
                p0 = Vector((x, yhi, z1 + rise)); p1 = Vector((x, ylo, z1))
                self._rib(m_tile, p0, p1, rib_w, rib_h)
            self.box(ridge_m or m_tile, (cx, yhi, z1 + rise + 0.05), (2 * W, 0.3, 0.18))
            return
        if kind == 'gable':
            a = W
        else:
            a = max(0.0, W - D) if hip_frac is None else W * hip_frac
        pts = [(cx - W, cy - D, z0), (cx + W, cy - D, z0), (cx + W, cy + D, z0), (cx - W, cy + D, z0),
               (cx - W, cy - D, z1), (cx + W, cy - D, z1), (cx + W, cy + D, z1), (cx - W, cy + D, z1),
               (cx - a, cy, zr), (cx + a, cy, zr)]
        if kind == 'gable':
            pts += [(cx - W, cy, zr), (cx + W, cy, zr)]
        self.hull(m, pts, col=col)
        # kiremit sıraları: uzun yüzler (Y yönünde iner)
        nr = int(2 * W / rib)
        for i in range(nr):
            x = cx - W + rib * (i + 0.5)
            if abs(x - cx) <= a:
                frac = 1.0
            else:
                frac = max(0.0, (W - abs(x - cx)) / max(W - a, 1e-6))
            if frac < 0.08:
                continue
            for s in (-1, 1):
                ye = cy + s * D
                yt = ye - s * D * frac
                p1 = Vector((x, ye, z1)); p0 = Vector((x, yt, z1 + rise * frac))
                self._rib(m_tile, p0, p1, rib_w, rib_h)
        if kind != 'gable' and W - a > 0.5:
            nr = int(2 * D / rib)
            for i in range(nr):
                y = cy - D + rib * (i + 0.5)
                frac = max(0.0, (D - abs(y - cy)) / D)
                if frac < 0.08:
                    continue
                for s in (-1, 1):
                    xe = cx + s * W
                    xt = xe - s * (W - a) * frac
                    p1 = Vector((xe, y, z1)); p0 = Vector((xt, y, z1 + rise * frac))
                    self._rib(m_tile, p0, p1, rib_w, rib_h)
            # köşe mahyaları
            for sx in (-1, 1):
                for sy in (-1, 1):
                    self.seg_box(ridge_m or m_tile, (cx + sx * a, cy, zr + 0.08), (cx + sx * W, cy + sy * D, z1 + 0.08), 0.28, 0.16)
        self.box(ridge_m or m_tile, (cx, cy, zr + 0.1), (2 * a + 0.3, 0.45, 0.3))

    def _roof_y(self, m, m_tile, cx, cy, z_eave, wx, dy, rise, ov, kind, thick, rib, rib_w, rib_h, ridge_m, col, hip_frac):
        W = dy / 2 + ov; D = wx / 2 + ov   # W ridge boyu (Y), D yarı genişlik (X)
        z0 = z_eave - thick; z1 = z_eave; zr = z_eave + rise
        a = W if kind == 'gable' else (max(0.0, W - D) if hip_frac is None else W * hip_frac)
        pts = [(cx - D, cy - W, z0), (cx + D, cy - W, z0), (cx + D, cy + W, z0), (cx - D, cy + W, z0),
               (cx - D, cy - W, z1), (cx + D, cy - W, z1), (cx + D, cy + W, z1), (cx - D, cy + W, z1),
               (cx, cy - a, zr), (cx, cy + a, zr)]
        if kind == 'gable':
            pts += [(cx, cy - W, zr), (cx, cy + W, zr)]
        self.hull(m, pts, col=col)
        nr = int(2 * W / rib)
        for i in range(nr):
            y = cy - W + rib * (i + 0.5)
            frac = 1.0 if abs(y - cy) <= a else max(0.0, (W - abs(y - cy)) / max(W - a, 1e-6))
            if frac < 0.08:
                continue
            for s in (-1, 1):
                xe = cx + s * D
                xt = xe - s * D * frac
                self._rib(m_tile, Vector((xt, y, z1 + rise * frac)), Vector((xe, y, z1)), rib_w, rib_h)
        if kind != 'gable' and W - a > 0.5:
            nr = int(2 * D / rib)
            for i in range(nr):
                x = cx - D + rib * (i + 0.5)
                frac = max(0.0, (D - abs(x - cx)) / D)
                if frac < 0.08:
                    continue
                for s in (-1, 1):
                    ye = cy + s * W
                    yt = ye - s * (W - a) * frac
                    self._rib(m_tile, Vector((x, yt, z1 + rise * frac)), Vector((x, ye, z1)), rib_w, rib_h)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    self.seg_box(ridge_m or m_tile, (cx, cy + sy * a, zr + 0.08), (cx + sx * D, cy + sy * W, z1 + 0.08), 0.28, 0.16)
        self.box(ridge_m or m_tile, (cx, cy, zr + 0.1), (0.45, 2 * a + 0.3, 0.3))

    def _rib(self, m, p0, p1, w, h):
        d = (p1 - p0)
        xa = d.normalized()
        side = Vector((0, 0, 1)).cross(xa)
        if side.length < 1e-6:
            side = Vector((1, 0, 0))
        side.normalize()
        nrm = xa.cross(side)
        if nrm.z < 0:
            nrm = -nrm
        self.obox(m, (p0 + p1) / 2 + nrm * (h / 2), xa, side, (d.length, w, h))

    def stroke(self, m, c, plane_x, plane_y, normal, p0, p1, w, h):
        """Düzlem üstünde kabartma fırça darbesi (kanji). p0,p1 düzlem (u,v) koordinatı."""
        c = Vector(c); px = Vector(plane_x); py = Vector(plane_y); n = Vector(normal)
        a = c + px * p0[0] + py * p0[1] + n * (h / 2)
        b = c + px * p1[0] + py * p1[1] + n * (h / 2)
        self.seg_box(m, a, b, w, h, up=n)

    # ---------------------------------------------------------------- çıktı
    def flush(self):
        objs = []
        for (mname, col), (bm, m) in self.parts.items():
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            o = K.mesh_obj(self.root, "%s_%s" % (self.root.name, mname), bm, m, col)
            try:
                o.data.set_sharp_from_angle(angle=math.radians(35))
            except Exception as e:
                print("sharp fail", e)
            objs.append(o)
        self.parts = {}
        return objs


def bevel_big(root, width=0.03, only_col=True):
    for o in root.children_recursive:
        if o.type == 'MESH' and not o.name.endswith("-colonly") and (o.name.endswith("-col") or not only_col):
            mod = o.modifiers.new("bev", 'BEVEL')
            mod.width = width
            mod.segments = 1
            mod.limit_method = 'ANGLE'
            mod.harden_normals = False


def eval_tris(root):
    dg = bpy.context.evaluated_depsgraph_get()
    t = 0
    for o in root.children_recursive:
        if o.type != 'MESH' or o.name.endswith("-colonly"):
            continue
        me = o.evaluated_get(dg).to_mesh()
        t += sum(len(p.vertices) - 2 for p in me.polygons)
        o.evaluated_get(dg).to_mesh_clear()
    print("EVAL_TRIS", root.name, t)
    return t


# ------------------------------------------------------------------ asılı / salınan parçalar (60 FPS kusursuz döngü)
def pivot(root, name, loc):
    """Salınan parça için dönme noktası (boş nesne). Parça Geo(pivot) ile pivota göre yerel koordinatta kurulur."""
    e = bpy.data.objects.new(name, None)
    K._link(e, root)
    e.location = loc
    return e


def loop_anim(asset, items, seconds=3.0):
    """items: (nesne, eksen 'X'/'Y'/'Z', genlik_derece, döngüdeki_salınım_sayısı(tam sayı), faz_0-1).
    Her nesne sin ile salınır; tam sayı salınım → ilk ve son kare aynı. Hepsi '<asset>_loop' adlı NLA izine konur,
    glb'ye tek animasyon olarak gider (export_loop)."""
    sc = bpy.context.scene
    sc.render.fps = K.FPS
    n = int(round(K.FPS * seconds))
    sc.frame_start = 1
    sc.frame_end = n          # 1..n gösterilir, n+1 = 1 (kusursuz döngü)
    for o, axis, amp, cyc, ph in items:
        ai = 'XYZ'.index(axis)
        base = o.rotation_euler[ai]
        o.animation_data_create()
        act = bpy.data.actions.new("%s_loop_%s" % (asset, o.name))
        o.animation_data.action = act
        fc = act.fcurves.new("rotation_euler", index=ai)
        for f in range(n + 1):
            t = f / n
            fc.keyframe_points.insert(1 + f, base + math.radians(amp) * math.sin(2 * math.pi * (cyc * t + ph)), options={'FAST'})
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
        tr = o.animation_data.nla_tracks.new()
        tr.name = asset + "_loop"
        tr.strips.new(asset + "_loop", 1, act)
        o.animation_data.action = None


def export_loop(root, name):
    """K.finish'ten SONRA çağır: glb'yi NLA izi adına göre tek '<asset>_loop' animasyonuyla yeniden yazar."""
    import os
    glb = os.path.join(K.OUT_GLB, name + ".glb")
    # finish'in eklediği sahne nesneleri koleksiyon dışında; yalnız asset koleksiyonu
    for o in list(bpy.data.objects):          # finish'in ölçek zemini / figürü asset koleksiyonuna düşüyor
        if o.name.startswith("_scale"):
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.scene.frame_set(1)
    lc = bpy.context.view_layer.layer_collection.children[name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True,
                              export_apply=True, export_yup=True, export_animations=True,
                              export_animation_mode='NLA_TRACKS', export_force_sampling=True)
    print("LOOP_EXPORT", glb)


def loop_move(asset, items, seconds=3.0):
    """items: (nesne, (dx,dy,dz)). Nesne döngü boyunca doğrusal kayar; parçalar bu adım aralığıyla dizildiyse
    (akan su dalgacıkları) son kare ilk kareyle görsel olarak aynıdır."""
    sc = bpy.context.scene
    n = int(round(K.FPS * seconds))
    sc.frame_start = 1
    sc.frame_end = n
    for o, d in items:
        base = o.location.copy()
        o.animation_data_create()
        act = bpy.data.actions.new("%s_loop_%s" % (asset, o.name))
        o.animation_data.action = act
        for i in range(3):
            fc = act.fcurves.new("location", index=i)
            for f in (0, n):
                kp = fc.keyframe_points.insert(1 + f, base[i] + d[i] * f / n, options={'FAST'})
                kp.interpolation = 'LINEAR'
        tr = o.animation_data.nla_tracks.new()
        tr.name = asset + "_loop"
        tr.strips.new(asset + "_loop", 1, act)
        o.animation_data.action = None


_tree_n = [0]


def import_tree(root, asset, path, loc, rot_z=0.0, scale=1.0):
    """Doğa ajanının hareketli ağaç glb'sini içe al, köke bağla, salınım aksiyonunu '<asset>_loop' NLA izine koy.
    Döndürür: (üst boş nesne, armature)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    col = root.users_collection[0]
    _tree_n[0] += 1
    k = _tree_n[0]
    top = None; rig = None
    for o in new:
        if o.parent is None and o.type == 'EMPTY':
            top = o
        if o.type == 'ARMATURE':
            rig = o
    for o in list(new):
        if o.parent is None and o is not top:      # içe alıcının kemik şekli küresi vb.
            bpy.data.objects.remove(o, do_unlink=True)
            new.remove(o)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        nm = o.name.split(".")[0]
        for suf in ("-colonly", "-col"):
            if nm.endswith(suf):
                o.name = "%s_%d%s" % (nm[:-len(suf)], k, suf)
                break
        else:
            o.name = "%s_%d" % (nm, k)
    top.parent = root
    top.location = loc
    top.rotation_euler = (0, 0, rot_z)
    top.scale = (scale, scale, scale)
    ad = rig.animation_data if rig else None
    if ad:
        act = ad.action
        if act is None:
            for t in ad.nla_tracks:
                for s in t.strips:
                    act = act or s.action
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
        ad.action = None
        if act:
            tr = ad.nla_tracks.new()
            tr.name = asset + "_loop"
            tr.strips.new(asset + "_loop", 1, act)
    bpy.context.view_layer.update()
    return top, rig


def bone_point(rig, bone, t):
    """Kemik başı→ucu arasında t oranındaki noktanın dünya konumu (dinlenme pozu)."""
    b = rig.data.bones[bone]
    p = b.head_local.lerp(b.tail_local, t)
    return rig.matrix_world @ p


def hang_from_bone(root, rig, bone, name, world_pt):
    """Kemiğe bağlı (dal salınınca birlikte gider) ama dünya eksenleriyle hizalı asma noktası döndürür."""
    holder = bpy.data.objects.new(name + "_holder", None)
    K._link(holder, root)
    holder.parent = rig
    holder.parent_type = 'BONE'
    holder.parent_bone = bone
    bpy.context.view_layer.update()
    holder.matrix_world = Matrix.Translation(world_pt)
    bpy.context.view_layer.update()
    p = bpy.data.objects.new(name, None)
    K._link(p, root)
    p.parent = holder
    p.matrix_parent_inverse = Matrix.Identity(4)
    p.location = (0, 0, 0)
    return p
