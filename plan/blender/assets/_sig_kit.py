"""Köy dışı bölge İMZA MODÜLLERİ ortak yardımcıları (sig_<ulke>.py). asset_kit / big_kit / _prop_anim / _pass_helpers
imzalarına dokunmaz; yalnız onları kullanır. Kaynak: _tmp/cw04/x (imza.csv, bolge.csv, dugum.csv, CW04-Atlas.pdf kesitleri).

Yerel çerçeve (Blender, Z yukarı; glb'de Y yukarı):
  orijin = L/U kesişim noktasında ALT YOL yüzeyi (Z=0 = imza.csv L_Y), üst yol yüzeyi Z = H = fark_m (U_Y).
  +X = üst yol ekseni D->B (imza.csv boyuna_yon). Alt yol A->C ekseni ldir: +X'ten saat yönünde 'cross' derece
  (dugum.csv'den hesaplanan gerçek kesişim açısı). P(x', y', z): alt yola dik (pdir) / alt yol boyu (ldir) çerçevesi.
Çarpışma (hepsi -colonly, görünmez):  <asset>_L_*  alt yol yüzeyi,  <asset>_U_*  üst yol yüzeyi (+ üst korkuluk),
  <asset>_W_*  kat dışı katı gövde (duvar, kütle, ayak). Görsel meshlerde çarpışma yok (katlar karışmasın).
Hareket: tek iskelet + tek aksiyon '<asset>_loop' (A.Rig.animate), 240 kare = 4 sn @ 60 FPS, kare 0 == kare 240.
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import big_kit as B
import _prop_anim as A
import _pass_helpers as PH

N = 240
RISE, TREAD = 0.16, 0.34
RAIL_H = 1.05


class Sig:
    def __init__(self, ulke, H, cross):
        self.ulke = ulke
        self.name = "sig_" + ulke
        K.reset()
        self.root = K.root(self.name)
        self.G = B.Geo(self.root)
        self.ctx = K.root("_ctx_" + self.name)
        self.C = B.Geo(self.ctx)
        self.H = H
        c = math.radians(cross)
        self.cross = cross
        self.ldir = Vector((math.cos(-c), math.sin(-c), 0))      # A -> C
        self.pdir = Vector((math.sin(c), math.cos(c), 0))        # alt yola dik, +X'e yakın
        self.notes = []
        self.lower = None
        self.deck_lines = []
        self.stairs = []
        self.rig = None

    # ------------------------------------------------------------ çerçeve
    def P(self, x, y, z=0.0):
        return self.pdir * x + self.ldir * y + Vector((0, 0, z))

    def xs(self, xp):
        """alt yola dik x' mesafesinin üst yol (X) eksenindeki karşılığı (y=0 hattında)."""
        return xp / self.pdir.x

    # ------------------------------------------------------------ çarpışma
    def _col_obj(self, name, bm):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name + "-colonly", me)
        return K._link(o, self.root)

    def col(self, layer, tag, c, s, xa=(1, 0, 0), ya=(0, 1, 0)):
        bm = bmesh.new()
        xa = Vector(xa).normalized(); za = xa.cross(Vector(ya)).normalized(); ya = za.cross(xa).normalized()
        vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        for v in vs:
            v.co = Vector(c) + xa * (v.co.x * s[0]) + ya * (v.co.y * s[1]) + za * (v.co.z * s[2])
        return self._col_obj("%s_%s_%s" % (self.name, layer, tag), bm)

    def col_seg(self, layer, tag, p0, p1, w, th=0.3):
        """Üst yüzeyi p0-p1 çizgisinden geçen eğik / düz levha (rampa, sehimli tabliye parçası)."""
        p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0
        xa = d.normalized(); ya = Vector((0, 0, 1)).cross(xa).normalized(); za = xa.cross(ya)
        c = (p0 + p1) / 2 - za * th / 2
        return self.col(layer, tag, c, (d.length, w, th), xa, ya)

    def col_hull(self, layer, tag, pts):
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
        return self._col_obj("%s_%s_%s" % (self.name, layer, tag), bm)

    def deck(self, tag, p0, p1, w, layer="U"):
        """Yürüme yüzeyi çarpışması + ölçüm hattı."""
        self.deck_lines.append((Vector(p0), Vector(p1), w, layer))
        return self.col_seg(layer, tag, p0, p1, w)

    # ------------------------------------------------------------ geometri yardımcıları
    def pbox(self, G, m, x, y, z, s):
        """P çerçevesinde merkez (x', y', z), boyut (sx' sy' sz)."""
        return G.obox(m, self.P(x, y, z), self.pdir, self.ldir, s)

    def pprism(self, G, m, prof_xz, y0, y1):
        """P çerçevesinde (x', z) profilini y'0..y'1 boyunca çek (alt yola paralel duvar / şev)."""
        bm = G._bm(m, False)
        a = [bm.verts.new(self.P(x, y0, z)) for x, z in prof_xz]
        b = [bm.verts.new(self.P(x, y1, z)) for x, z in prof_xz]
        bm.faces.new(list(reversed(a))); bm.faces.new(b)
        n = len(prof_xz)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
        return a + b

    def lump(self, G, m, c, s, seed=1, rough=0.12, cuts=2, xa=(1, 0, 0), flat_top=None, flat_bot=None):
        """Aşınmış kaya / toprak kütlesi: bölünmüş kutu + köşe gürültüsü. flat_top/flat_bot: o kotta düzle."""
        rnd = random.Random(seed)
        bm = G._bm(m, False)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.subdivide_edges(tmp, edges=tmp.edges[:], cuts=cuts, use_grid_fill=True)
        xa = Vector(xa).normalized(); ya = Vector((0, 0, 1)).cross(xa).normalized()
        for v in tmp.verts:
            q = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
            edge = max(abs(v.co.x), abs(v.co.y), abs(v.co.z)) > 0.49
            if edge:
                q += Vector((rnd.uniform(-1, 1) * s[0], rnd.uniform(-1, 1) * s[1], rnd.uniform(-1, 1) * s[2])) * rough * 0.5
            p = Vector(c) + xa * q.x + ya * q.y + Vector((0, 0, q.z))
            if flat_top is not None and v.co.z > 0.49:
                p.z = flat_top
            if flat_bot is not None and v.co.z < -0.49:
                p.z = flat_bot
            v.co = p
        me = bpy.data.meshes.new("tmp"); tmp.to_mesh(me); tmp.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)

    def masonry(self, G, m, m_joint, x0, x1, y0, y1, z0, z1, faces=("-Y", "+Y", "-X", "+X"), block=(1.2, 0.6), proud=0.05,
                seed=5, core=True, top=None):
        """Eksen hizalı yığma taş gövde: derz renkli çekirdek + seçili yüzlerde şaşırtmalı kabarık taş blokları (gerçek 3B)."""
        rnd = random.Random(seed)
        if core:
            G.box(m_joint, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0))
        rows = max(1, int(round((z1 - z0) / block[1])))
        bh = (z1 - z0) / rows
        for f in faces:
            ax = f[1]; sg = 1 if f[0] == "+" else -1
            u0, u1 = (x0, x1) if ax == "Y" else (y0, y1)
            for r in range(rows):
                u = u0 - (block[0] * 0.5 if r % 2 else 0.0)
                while u < u1 - 0.05:
                    w = block[0] * rnd.uniform(0.75, 1.25)
                    a = max(u, u0); b = min(u + w, u1)
                    if b - a > 0.12:
                        zc = z0 + bh * (r + 0.5); d = proud * rnd.uniform(0.5, 1.0)
                        mm = m if rnd.random() > 0.12 else (top or m)
                        if ax == "Y":
                            yy = (y1 if sg > 0 else y0) + sg * d / 2
                            G.box(mm, ((a + b) / 2, yy, zc), (b - a - 0.05, d + 0.02, bh - 0.05))
                        else:
                            xx = (x1 if sg > 0 else x0) + sg * d / 2
                            G.box(mm, (xx, (a + b) / 2, zc), (d + 0.02, b - a - 0.05, bh - 0.05))
                    u += w

    def part(self, name, fn):
        """Hareketli parça: ayrı Geo'da kur, tek mesh'e birleştir."""
        g = B.Geo(self.root)
        fn(g)
        objs = g.flush()
        if len(objs) == 1:
            objs[0].name = name
            return objs[0]
        return A.merge(self.root, name, objs)

    # ------------------------------------------------------------ oyma (boolean) + kemer taşları
    def _cutter(self, build):
        g = B.Geo(self.root)
        m = K.mat("_cutter", (1, 0, 1))
        build(g, m)
        objs = g.flush()
        return objs[0]

    def carve(self, obj, cutters):
        """obj'den kesicileri çıkar (EXACT boolean, uygulanır). cutters: build(g, m) işlevleri."""
        for build in cutters:
            c = self._cutter(build)
            md = obj.modifiers.new("cut", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = c
            md.use_self = True; md.use_hole_tolerant = True
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=md.name)
            bpy.data.objects.remove(c, do_unlink=True)
        return obj

    def bore(self, prof_xz, y0=-40.0, y1=40.0):
        """Alt yol boyunca (ldir) geçit kesicisi: P çerçevesinde (x', z) profil."""
        return lambda g, m: self.pprism(g, m, prof_xz, y0, y1)

    def boxcut(self, c, s, xa=(1, 0, 0), ya=(0, 1, 0)):
        return lambda g, m: g.obox(m, c, xa, ya, s)

    def col_from(self, obj, layer, tag, top_clip=None, floor_z=None):
        """Görsel gövdenin kendi şeklinden çarpışma kopyası; top_clip: bu kotun üstündeki köşeler oraya indirilir
        (üst yürüyüş çarpışmasıyla aynı düzlemde kat dışı yüzey olmasın)."""
        me = obj.data.copy()
        if top_clip is not None:
            for v in me.vertices:
                w = obj.matrix_world @ v.co
                if w.z > top_clip:
                    v.co.z -= (w.z - top_clip)
        if floor_z is not None:          # yürüyüş düzlemiyle çakışan taban yüzlerini 0,25 m indir
            for v in me.vertices:
                w = obj.matrix_world @ v.co
                if abs(w.z - floor_z) < 0.06:
                    v.co.z -= 0.25
        o = bpy.data.objects.new("%s_%s_%s-colonly" % (self.name, layer, tag), me)
        o.matrix_world = obj.matrix_world.copy()
        for c in self.root.users_collection:
            c.objects.link(o)
        o.parent = self.root
        o.matrix_parent_inverse = self.root.matrix_world.inverted()
        return o

    def face_pt(self, xp, z, face_y):
        """Geçit profil noktası (x', z)'nin y = face_y düzlemindeki (portal yüzü) karşılığı."""
        yp = (face_y - self.pdir.y * xp) / self.ldir.y
        return self.P(xp, yp, z)

    def voussoirs(self, G, m, arc_xz, face_y, w=0.7, depth=0.5, gap=0.04, out=1):
        """Portal yüzünde geçit kenarı boyunca kemer taşları (yüzden 'depth' kadar dışarı taşar)."""
        pts = [self.face_pt(x, z, face_y) for x, z in arc_xz]
        cen = sum(pts, Vector()) / len(pts)
        fy = Vector((0, 1 if face_y > 0 else -1, 0))
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            d = (b - a); L = d.length
            if L < 0.1:
                continue
            xa = d.normalized(); ya = fy.cross(xa).normalized()
            mid = (a + b) / 2
            if (mid + ya - cen).length < (mid - cen).length:
                ya = -ya
            c = mid + ya * (w / 2) + fy * (depth / 2 - 0.05)
            G.obox(m, c, xa, ya, (L - gap, w, depth))

    # ------------------------------------------------------------ alt yol
    def lower_path(self, length, m_path, m_edge=None, width=3.6, y0=None):
        """Alt yol şeridi (ldir boyunca): görsel çakıl / taş yüzey + <asset>_L_floor çarpışması. Üst yüzey Z=0."""
        yc = 0.0 if y0 is None else y0
        self.lower = (length, width, yc)
        self.pbox(self.G, m_path, 0, yc, -0.06, (width, length, 0.12))
        if m_edge is not None:
            for sx in (-1, 1):
                rnd = random.Random(7 + sx)
                y = yc - length / 2 + 0.4
                while y < yc + length / 2 - 0.4:
                    l = rnd.uniform(0.45, 0.8)
                    self.pbox(self.G, m_edge, sx * (width / 2 + 0.12), y + l / 2, 0.02, (0.26, l - 0.06, 0.2))
                    y += l
        self.col("L", "floor", self.P(0, yc, -0.15), (width, length, 0.3), self.pdir, self.ldir)

    # ------------------------------------------------------------ korkuluk
    def rail(self, pts, m_post, m_bar, h=RAIL_H, spacing=1.8, layer="U", tag="rail", mids=(0.5,), post=0.12, bar=0.08):
        """Korkuluk: taban çizgisi pts (x,y,z). Dikmeler köşede + aralıkta, üst kuşak h'de, ara kuşak(lar).
        Çarpışma: korkuluk düzleminde ince katı (h yüksekliğinde)."""
        pts = [Vector(p) for p in pts]
        G = self.G
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            L = (b - a).length
            n = max(1, int(math.ceil(L / spacing)))
            for k in range(n + (1 if i == len(pts) - 2 else 0)):
                p = a.lerp(b, k / n)
                G.box(m_post, p + Vector((0, 0, h / 2)), (post, post, h))
            G.seg_box(m_bar, a + Vector((0, 0, h - bar / 2)), b + Vector((0, 0, h - bar / 2)), bar * 1.4, bar)
            for mm in mids:
                G.seg_box(m_bar, a + Vector((0, 0, h * mm)), b + Vector((0, 0, h * mm)), bar, bar * 0.8)
            d = (b - a); xa = d.normalized(); ya = Vector((0, 0, 1)).cross(xa)
            self.col(layer, "%s%d" % (tag, len(self.root.children)), (a + b) / 2 + Vector((0, 0, h / 2)), (d.length, 0.08, h), xa, ya)
        self.notes.append("korkuluk %s h=%.2f" % (tag, h))

    # ------------------------------------------------------------ merdiven
    def stair(self, layer, p0, d, n, width, m_step, m_post=None, m_bar=None, rise=RISE, tread=TREAD, tag="stair",
              solid_to=None, rails=(1, -1)):
        """p0: ilk rıhtın dibi (zemin kotunda, kol ekseni ortası); d: çıkış yönü (yatay). n <= 12 rıht.
        Basamaklar görsel, altında K.ramp_col eğik çarpışma (<asset>_<layer>_<tag>-colonly). Döndürür: üst kenar noktası."""
        assert n <= 12 and rise <= 0.16 + 1e-6
        p0 = Vector(p0); d = Vector((d[0], d[1], 0)).normalized(); side = Vector((0, 0, 1)).cross(d)
        z0 = p0.z
        bot = z0 if solid_to is None else solid_to
        for i in range(n):
            ztop = z0 + (i + 1) * rise
            c = p0 + d * (tread * (i + 0.5))
            hh = ztop - bot if solid_to is not None or i == 0 else 0.12 + rise
            self.G.obox(m_step, Vector((c.x, c.y, ztop - hh / 2)), d, side, (tread + 0.02, width, hh))
        # eğik çarpışma: K.ramp_col yerel +Y'de yükselir -> kola göre döndürülmüş boş düğüm
        e = PH.empty(self.root, "%s_%s_%s_frame" % (self.name, layer, tag), (p0.x, p0.y, p0.z), math.atan2(-d.x, d.y))
        K.ramp_col(e, "%s_%s_%s" % (self.name, layer, tag), -width / 2, width / 2, 0.0, n * tread, 0.0, n * rise)
        top = p0 + d * (n * tread) + Vector((0, 0, n * rise))
        if m_post is not None:
            for sx in rails:
                a = p0 + side * sx * (width / 2 - 0.06) + Vector((0, 0, rise))
                b = top + side * sx * (width / 2 - 0.06)
                self.rail([a, b], m_post, m_bar, layer=layer, tag=tag + ("_rR" if sx > 0 else "_rL"), spacing=1.2)
        self.stairs.append((tag, n, rise, tread, width))
        self.notes.append("merdiven %s: %d rıht x %.3f, basış %.2f, genişlik %.1f" % (tag, n, rise, tread, width))
        return top

    # ------------------------------------------------------------ bağlam (glb'ye girmez)
    def figure(self, loc):
        m = K.mat("_figure", (0.85, 0.35, 0.2))
        self.C.cyl(m, Vector(loc) + Vector((0, 0, 0.675)), 0.21, 1.35, segs=10)
        self.C.sphere(m, Vector(loc) + Vector((0, 0, 1.53)), 0.17, segs=10, rings=6)

    def ctx_cut(self, a_l, a_r, m, top_l=None, top_r=None, y_len=10.0, batter=0.25, back=4.0, seed=3):
        """Alt yolun içinden geçtiği yarık: iki şev (P çerçevesinde x'=-a_l ve +a_r yüzleri, alt yola paralel)."""
        H = self.H
        tl = H if top_l is None else top_l; tr = H if top_r is None else top_r
        self.pprism(self.C, m, [(-a_l - back, 0), (-a_l, 0), (-a_l - batter * tl, tl), (-a_l - back, tl)], -y_len / 2, y_len / 2)
        self.pprism(self.C, m, [(a_r + back, 0), (a_r + back, tr), (a_r + batter * tr, tr), (a_r, 0)], -y_len / 2, y_len / 2)

    # ------------------------------------------------------------ iskelet
    def rig_begin(self):
        self.rig = A.Rig(self.root, self.name)
        return self.rig

    def rest(self, b):
        return self.rig.obj.data.bones[b].matrix_local.copy()

    def rot_about(self, b, pivot, axis, ang, extra=None):
        p = Vector(pivot)
        M = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, Vector(axis).normalized()) @ Matrix.Translation(-p)
        if extra is not None:
            M = extra @ M
        return {'mat': M @ self.rest(b), 'scale': 1.0}

    def move(self, b, off):
        return {'mat': Matrix.Translation(Vector(off)) @ self.rest(b), 'scale': 1.0}

    # ------------------------------------------------------------ ölçüm
    def _cast(self, o, d, accept, maxd=200.0):
        """Yalnız accept(ob) nesneleri görünürken ışın (çakışık görsel / çarpışma yüzeyleri birbirini gölgelemesin)."""
        key = id(accept)
        if getattr(self, "_vis_key", None) != key:
            for ob in bpy.data.objects:
                if ob.type == 'MESH':
                    ob.hide_viewport = not accept(ob)
            bpy.context.view_layer.update()
            self._vis_key = key
        dg = bpy.context.evaluated_depsgraph_get()
        hit, loc, nrm, idx, ob, mx = bpy.context.scene.ray_cast(dg, Vector(o), Vector(d), distance=maxd)
        return (loc, ob) if hit else (None, None)

    def _unhide(self):
        for ob in bpy.data.objects:
            ob.hide_viewport = False
        self._vis_key = None
        bpy.context.view_layer.update()

    def measure(self):
        """Alt geçit net yüksekliği (görsel + çarpışma), üst yürüyüş kotu, üçgen sayısı. Bağlam kurulmadan ÖNCE çağır."""
        bpy.context.view_layer.update()
        res = {}
        own = set(o.name for o in self.root.children_recursive)
        is_vis = lambda ob: ob.name in own and not ob.name.endswith("-colonly")
        is_colnl = lambda ob: ob.name in own and ob.name.endswith("-colonly") and "_L_" not in ob.name
        if self.lower:
            L, W, yc = self.lower
            mv = 1e9; mc = 1e9; where = None
            pts = [self.P(xq, yc - L / 2 + 0.3 + (L - 0.6) * i / 40, 0.12) for i in range(41)
                   for xq in (-W / 2 + 0.05, -W / 4, 0, W / 4, W / 2 - 0.05)]
            for p in pts:
                loc, ob = self._cast(p, (0, 0, 1), is_vis)
                if loc is not None and loc.z < mv:
                    mv = loc.z; where = (round(p.x, 2), round(p.y, 2), ob.name)
            for p in pts:
                loc, ob = self._cast(p, (0, 0, 1), is_colnl)
                if loc is not None and loc.z < mc:
                    mc = loc.z
            res["clear_vis"] = mv; res["clear_col"] = mc
            print("SIG_CLEAR", self.name, "net_gorsel=%.2f" % mv, "net_carpisma=%.2f" % mc, "en_alcak", where)
        for p0, p1, w, layer in self.deck_lines:
            zs = []
            acc = lambda ob, layer=layer: ob.name.endswith("-colonly") and ("_%s_" % layer) in ob.name
            for t in (0.1, 0.5, 0.9):
                p = p0.lerp(p1, t)
                loc, ob = self._cast(p + Vector((0, 0, 3.0)), (0, 0, -1), acc)
                zs.append(None if loc is None else round(loc.z, 2))
            print("SIG_DECK", self.name, layer, "z=", zs)
        self._unhide()
        res["tris"] = B.eval_tris(self.root)
        lo, hi = K._bounds(self.root)
        res["size"] = tuple(round(v, 1) for v in (hi - lo))
        print("SIG_SIZE", self.name, "%.1f x %.1f x %.1f" % tuple(hi - lo), "zmin=%.2f zmax=%.2f" % (lo.z, hi.z))
        for n_ in self.notes:
            print("SIG_NOTE", self.name, n_)
        cols = sorted(o.name for o in self.root.children_recursive if o.name.endswith("-colonly"))
        print("SIG_COLS", self.name, len(cols), [c for c in cols if "_L_" in c][:4], [c for c in cols if "_U_" in c][:4])
        self.res = res
        return res

    # ------------------------------------------------------------ bitiş
    def finish(self, pose=None, views=None):
        if views is None:   # genel, karşı çapraz, alt yol ekseninden alçak bakış (geçidin altı görünsün)
            v = -self.ldir
            yg = math.degrees(math.atan2(v.x, -v.y))
            views = ((35, 22), (-125, 16), (yg, 4))
        if self.rig is not None and pose is not None:
            self.rig.animate(N, pose)
            def snap(f):
                bpy.context.scene.frame_set(f)
                dg = bpy.context.evaluated_depsgraph_get()
                out = []
                for o in self.root.children_recursive:
                    if o.type == 'MESH' and not o.name.endswith("-colonly") and o.modifiers.get("arm"):
                        ev = o.evaluated_get(dg); me = ev.to_mesh()
                        out += [ev.matrix_world @ v.co for v in me.vertices]
                        ev.to_mesh_clear()
                return out
            a = snap(0); b = snap(N); q = snap(N // 4)
            d = max(((p - r).length for p, r in zip(a, b)), default=0)
            mv = max(((p - r).length for p, r in zip(a, q)), default=0)
            print("LOOP_CHECK", self.name, "maxdiff_0_vs_N=%.6f" % d, "max_move_quarter=%.3f" % mv)
            bpy.context.scene.frame_set(0)
        K.finish(self.root, self.name, views=views)
        import json, struct
        glb = os.path.join(K.OUT_GLB, self.name + ".glb")
        with open(glb, "rb") as fh:
            data = fh.read()
        ln = struct.unpack("<I", data[12:16])[0]
        js = json.loads(data[20:20 + ln])
        anims = [(an.get("name"), len(an["channels"])) for an in js.get("animations", [])]
        names = [n_.get("name") for n_ in js.get("nodes", [])]
        print("GLB_ANIMS", self.name, anims, "nodes=%d" % len(names), "ctx_in_glb=%s" % any(str(n_).startswith("_ctx") or str(n_).startswith("_scale") for n_ in names))


def mats_common():
    return dict(
        path=K.mat("M_sig_path_gravel", (0.62, 0.56, 0.45)),
        edge=K.mat("M_sig_path_edge", (0.47, 0.44, 0.40)),
        foam=K.mat("M_water_foam", (0.96, 0.99, 1.0), rough=0.4),
    )
