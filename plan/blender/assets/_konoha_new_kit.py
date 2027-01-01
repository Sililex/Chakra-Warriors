"""Konoha eksik yapıları (02_KONOHA §4-6) için ortak yardımcılar. asset_kit / big_kit / _konoha_house_kit /
konoha_shop_parts üstüne kurulur, onlara dokunmaz.

Palet ve çatı renkleri onaylı konoha_home_* setinden (H.P(), H.roof_mats): krem sıva, beyaz sıva, koyu ahşap çerçeve,
kiremit sıraları gerçek kabarık çubuk. Geometri big_kit.Geo ile malzeme başına tek mesh'e toplanır (az nesne).
Asılı / esnek parçalar (noren, fener, tente eteği, kablo) ayrı nesne; konoha_shop_parts.swing ile 2 sn kusursuz döngü,
glb'de '<ad>_loop' animasyonu.
Kurallar: orijin = giriş önü zemin, giriş -Y; birim metre; Z yukarı. Duvar / çatı / korkuluk / merdiven katı
(çarpışma = görselin kendisi, merdiven altında rampa).
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..")):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy, bmesh
from mathutils import Vector, Matrix
import asset_kit as K
import big_kit as BK
import _konoha_house_kit as H
import konoha_shop_parts as P

FONT = r"C:\Windows\Fonts\msyhbd.ttc"


class Ctx:
    """Bir asset'in kurulum bağlamı: kök, Geo toplayıcı, palet, ek malzemeler."""

    def __init__(self, name, roof="orange"):
        K.reset()
        P._anim.clear()
        H._win_cache.clear()
        self.name = name
        self.root = K.root(name)
        self.G = BK.Geo(self.root)
        self.p = H.P()
        self.set_roof(roof)
        self.m = dict(
            crest_red=K.mat("M_crest_red_paint", (0.78, 0.12, 0.10)),
            crest_white=K.mat("M_crest_white_paint", (0.96, 0.95, 0.92)),
            crest_line=K.mat("M_crest_outline_paint", (0.12, 0.10, 0.10)),
            ink=K.mat("M_ink", (0.16, 0.10, 0.08)),
            sign=K.mat("M_sign_board", (0.93, 0.88, 0.74)),
            dark=K.mat("M_interior_dark", (0.10, 0.08, 0.07)),
            step=K.mat("M_concrete_step", (0.72, 0.72, 0.74)),
            leaf=K.mat("M_leaf_potted", (0.30, 0.52, 0.24)),
            leaf_d=K.mat("M_leaf_potted_dark", (0.22, 0.40, 0.18)),
        )

    def set_roof(self, kind):
        self.roof_kind = kind
        self.tile, self.rib = H.roof_mats(kind)

    def mat(self, key, *a, **kw):
        if key not in self.m:
            self.m[key] = K.mat(*a, **kw)
        return self.m[key]


# ------------------------------------------------------------------ yazı (gerçek karakter, kabarık 3B)
def text(parent, name, s, center, height, material, face='-Y', depth=0.025, vertical=False, spacing=1.0):
    """Japonca levha yazısı: Windows yazı tipinden gerçek karakter, mesh'e çevrilir, levha yüzüne kabarık.
    center = levha ön yüzü ortası; face = yazının baktığı yön ('-Y', '+Y', '-X', '+X'). height = karakter boyu (m)."""
    fo = bpy.data.fonts.load(FONT, check_existing=True)
    body = "\n".join(s) if vertical else s
    cu = bpy.data.curves.new(name + "_txt", 'FONT')
    cu.body = body
    cu.font = fo
    cu.extrude = 0.5
    cu.resolution_u = 2
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.space_line = 0.85
    cu.space_character = spacing
    o = bpy.data.objects.new(name + "_txt", cu)
    bpy.context.scene.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o, do_unlink=True)
    # boyut: karakter boyu (yükseklik / satır sayısı)
    zs = [v.co.y for v in me.vertices]
    rows = len(s) if vertical else 1
    hh = (max(zs) - min(zs)) / rows if zs else 1.0
    sc = height / max(hh, 1e-4)
    xs = [v.co.x for v in me.vertices]
    cx = (max(xs) + min(xs)) / 2; cy = (max(zs) + min(zs)) / 2
    # yerel: x = yazı yönü, y(curve) = yukarı, z(curve) = dışa (ekstrüzyon -0.5..0.5)
    rot = {'-Y': (Vector((1, 0, 0)), Vector((0, -1, 0))), '+Y': (Vector((-1, 0, 0)), Vector((0, 1, 0))),
           '-X': (Vector((0, -1, 0)), Vector((-1, 0, 0))), '+X': (Vector((0, 1, 0)), Vector((1, 0, 0)))}[face]
    ux, nz = rot
    c = Vector(center)
    for v in me.vertices:
        x = (v.co.x - cx) * sc; y = (v.co.y - cy) * sc; z = (v.co.z + 0.5) * depth
        v.co = c + ux * x + Vector((0, 0, y)) + nz * z
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    K._link(ob, parent)
    return ob


# ------------------------------------------------------------------ Uchiha yelpaze arması (uchiwa)
def fan_crest(G, m, c, xa, n, r, depth=0.04, outline=True, handle=True):
    """Uchiha yelpazesi: üst kırmızı daire dilimi, alt beyaz dilim, beyaz sap; çevresinde ince koyu kontur.
    c = duvar yüzündeki merkez (daire merkezi); xa = yüzde yatay eksen; n = dış normal; r = yelpaze yarıçapı."""
    xa = Vector(xa).normalized(); n = Vector(n).normalized(); up = n.cross(xa).normalized()
    if up.z < 0:
        up = -up
    c = Vector(c)
    split = -0.28 * r       # kırmızı / beyaz sınırı (merkezin biraz altında)

    def poly(pts2, mat, z0, z1):
        bm = G._bm(mat, False)
        a = [bm.verts.new(c + xa * u + up * v + n * z0) for u, v in pts2]
        b = [bm.verts.new(c + xa * u + up * v + n * z1) for u, v in pts2]
        try:
            bm.faces.new(list(reversed(a))); bm.faces.new(b)
        except ValueError:
            pass
        k = len(pts2)
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((a[i], a[j], b[j], b[i]))

    a0 = math.asin(split / r)
    N = 18
    red = [(r * math.cos(a0 + (math.pi - 2 * a0) * i / N), r * math.sin(a0 + (math.pi - 2 * a0) * i / N)) for i in range(N + 1)]
    red = [(x, y) for x, y in red]
    poly(list(reversed(red)), m["crest_red"], 0.0, depth)
    wh = [(r * math.cos(math.pi - a0 + (math.pi + 2 * a0) * i / N), r * math.sin(math.pi - a0 + (math.pi + 2 * a0) * i / N)) for i in range(N + 1)]
    poly(list(reversed(wh)), m["crest_white"], 0.0, depth)
    if handle:
        poly([(-0.13 * r, -r * 0.98), (0.13 * r, -r * 0.98), (0.13 * r, -r * 1.75), (-0.13 * r, -r * 1.75)], m["crest_white"], 0.0, depth)
    if outline:
        ring = 0.05 * r + 0.01
        bm = G._bm(m["crest_line"], False)
        M = 28
        outer = [bm.verts.new(c + xa * ((r + ring) * math.cos(2 * math.pi * i / M)) + up * ((r + ring) * math.sin(2 * math.pi * i / M)) - n * 0.005) for i in range(M)]
        inner = [bm.verts.new(c + xa * (r * math.cos(2 * math.pi * i / M)) + up * (r * math.sin(2 * math.pi * i / M)) + n * (depth + 0.006)) for i in range(M)]
        outer2 = [bm.verts.new(c + xa * ((r + ring) * math.cos(2 * math.pi * i / M)) + up * ((r + ring) * math.sin(2 * math.pi * i / M)) + n * (depth + 0.006)) for i in range(M)]
        for i in range(M):
            j = (i + 1) % M
            bm.faces.new((inner[i], inner[j], outer2[j], outer2[i]))
            bm.faces.new((outer2[i], outer2[j], outer[j], outer[i]))
        # sınır çizgisi
        G.obox(m["crest_line"], c + up * split + n * (depth + 0.003), xa, up, (2 * math.sqrt(r * r - split * split), 0.03 * r + 0.008, 0.008))
        if handle:
            for s in (-1, 1):
                G.obox(m["crest_line"], c + xa * (s * 0.14 * r) + up * (-r * 1.37) + n * (depth / 2), xa, up, (0.03 * r + 0.008, 0.78 * r, depth + 0.012))
            G.obox(m["crest_line"], c + up * (-r * 1.76) + n * (depth / 2), xa, up, (0.31 * r, 0.03 * r + 0.008, depth + 0.012))


# ------------------------------------------------------------------ duvar yüzü yardımcıları (Geo, düz duvar)
FACES = {'-Y': (Vector((1, 0, 0)), Vector((0, -1, 0))), '+Y': (Vector((-1, 0, 0)), Vector((0, 1, 0))),
         '-X': (Vector((0, 1, 0)), Vector((-1, 0, 0))), '+X': (Vector((0, -1, 0)), Vector((1, 0, 0)))}


def win(G, p, c, face, w, h, grid=(2, 2), sill=True, hood=None, shutter=False, frame=None, glass=None):
    """Düz duvar penceresi: koyu çerçeve (dışa taşan), duvara 4 cm gömük cam, kayıt ızgarası, denizlik; hood=(tile, rib)
    küçük kiremit saçak. c = duvar dış yüzünde pencere merkezi."""
    xa, n = FACES[face]
    up = Vector((0, 0, 1)); c = Vector(c)
    fr = frame or p["wood_dk"]
    G.obox(glass or p["glass"], c - n * 0.02, xa, up, (w, h, 0.08), col=True)
    fw = 0.09
    for dz in (h / 2 + fw / 2, -h / 2 - fw / 2):
        G.obox(fr, c + up * dz + n * 0.04, xa, up, (w + 2 * fw, fw, 0.1))
    for dx in (w / 2 + fw / 2, -w / 2 - fw / 2):
        G.obox(fr, c + xa * dx + n * 0.04, xa, up, (fw, h, 0.1))
    nx, nz = grid
    for i in range(1, nx):
        G.obox(fr, c + xa * (-w / 2 + w * i / nx) + n * 0.03, xa, up, (0.045, h, 0.05))
    for j in range(1, nz):
        G.obox(fr, c + up * (-h / 2 + h * j / nz) + n * 0.03, xa, up, (w, 0.045, 0.05))
    if sill:
        G.obox(p["plaster_dk"], c + up * (-h / 2 - fw - 0.03) + n * 0.08, xa, up, (w + 0.3, 0.06, 0.16))
    if shutter:
        for s in (-1, 1):
            cc = c + xa * (s * (w / 2 + fw + 0.22)) + n * 0.03
            G.obox(p["wood"], cc, xa, up, (0.4, h + 0.1, 0.04))
            for j in range(4):
                G.obox(p["wood_dk"], cc + up * (-h / 2 + 0.15 + j * (h - 0.2) / 3.5) + n * 0.03, xa, up, (0.32, 0.04, 0.03))
    if hood is not None:
        shed_hood(G, c + up * (h / 2 + fw + 0.12), xa, n, w + 0.5, 0.55, 0.2, hood)


def shed_hood(G, c, xa, n, w, d, rise, mats, ribs=0.22, col=False):
    """Duvardan çıkan küçük kiremit saçak: c = duvar yüzünde saçak dibi ortası (alt kenar), d derinlik, rise yükseklik."""
    tile, rib = mats
    xa = Vector(xa); n = Vector(n); c = Vector(c)
    up = Vector((0, 0, 1))
    hi = c + up * rise; lo = c + n * d
    bm_pts = []
    # eğik levha
    dirv = (lo - hi)
    L = dirv.length
    ya = dirv.normalized()
    G.obox(tile, (hi + lo) / 2 + ya.cross(xa).normalized() * 0.0, xa, ya, (w, L, 0.06), col=col)
    k = max(2, int(w / ribs))
    nrm = xa.cross(ya).normalized()
    if nrm.z < 0:
        nrm = -nrm
    for i in range(k + 1):
        u = -w / 2 + 0.06 + (w - 0.12) * i / k
        a = hi + xa * u + nrm * 0.05; b = lo + xa * u + nrm * 0.05
        G.seg_box(rib, a, b + ya * 0.03, 0.06, 0.05, up=nrm)
    G.seg_box(H.P()["wood_dk"], lo - xa * (w / 2) - up * 0.05, lo + xa * (w / 2) - up * 0.05, 0.08, 0.1)
    # dirsek takozları
    for s in (-1, 1):
        G.seg_box(H.P()["wood_dk"], c + xa * (s * (w / 2 - 0.1)) - up * 0.35, lo + xa * (s * (w / 2 - 0.1)) - n * 0.1 - up * 0.04, 0.06, 0.06)


def door(G, p, c, face, w, h, kind="wood", hood=None, step=True, frame=None, leaf=None, double=False):
    """Kapı: duvar yüzüne gömük koyu girinti + kanat (ahşap / shōji / cam) + kasa + eşik + basamak taşı.
    c = duvar dış yüzünde kapı ALT ortası."""
    xa, n = FACES[face]
    up = Vector((0, 0, 1)); c = Vector(c)
    fr = frame or p["wood_dk"]
    cc = c + up * (h / 2)
    lm = leaf or (p["wood"] if kind == "wood" else (p["paper"] if kind == "slide" else p["glass"]))
    G.obox(lm, cc + n * 0.03, xa, up, (w, h, 0.08), col=True)
    if kind == "slide":
        for i in range(5):
            G.obox(fr, cc + xa * (-w / 2 + w * i / 4) + n * 0.08, xa, up, (0.05, h, 0.04))
        for j in range(1, 6):
            G.obox(fr, c + up * (h * j / 6) + n * 0.08, xa, up, (w, 0.04, 0.04))
        G.obox(p["wood"], c + up * 0.15 + n * 0.08, xa, up, (w, 0.3, 0.05))
    elif kind == "glass":
        nl = 2 if double else 1
        for i in range(nl + 1):
            G.obox(fr, cc + xa * (-w / 2 + w * i / nl) + n * 0.08, xa, up, (0.07, h, 0.06))
        G.obox(fr, c + up * 0.12 + n * 0.08, xa, up, (w, 0.24, 0.06))
        for s in ((-1, 1) if double else (1,)):
            G.obox(p["metal_lt"], cc + xa * (s * 0.12 if double else w / 2 - 0.15) + n * 0.09 + up * (-0.1), xa, up, (0.04, 0.35, 0.06))
    else:
        nl = 2 if double else 1
        for i in range(3):
            G.obox(fr, c + up * (0.35 + i * (h - 0.5) / 2.0) + n * 0.08, xa, up, (w - 0.16, 0.06, 0.04))
        if double:
            G.obox(fr, cc + n * 0.08, xa, up, (0.05, h, 0.04))
        G.obox(p["metal"], cc + xa * (w / 2 - 0.15 if not double else 0.12) + up * (-0.1) + n * 0.1, xa, up, (0.05, 0.25, 0.06))
    for dx in (w / 2 + 0.06, -w / 2 - 0.06):
        G.obox(fr, cc + xa * dx + n * 0.06, xa, up, (0.12, h + 0.12, 0.14))
    G.obox(fr, c + up * (h + 0.06) + n * 0.06, xa, up, (w + 0.24, 0.14, 0.16))
    G.obox(p["stone"], c + up * 0.03 + n * 0.06, xa, up, (w + 0.1, 0.06, 0.12))
    if step:
        G.obox(p["stone"], c + up * 0.08 + n * 0.32, xa, up, (w + 0.6, 0.16, 0.6), col=True)
    if hood is not None:
        shed_hood(G, c + up * (h + 0.22), xa, n, w + 0.9, 0.85, 0.28, hood)


def wall_box(G, m, x0, x1, y0, y1, z0, z1, col=True):
    G.box(m, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), col=col)


def body(G, p, x0, x1, y0, y1, z0, z1, m=None, t=0.25, core=True):
    """Dört duvar kabuğu (katı) + iç koyu kütle (oyuncu içeri girmez; iç mekân ayrı sahne)."""
    m = m or p["plaster"]
    wall_box(G, m, x0, x1, y0, y0 + t, z0, z1)
    wall_box(G, m, x0, x1, y1 - t, y1, z0, z1)
    wall_box(G, m, x0, x0 + t, y0 + t, y1 - t, z0, z1)
    wall_box(G, m, x1 - t, x1, y0 + t, y1 - t, z0, z1)


def band(G, m, x0, x1, y0, y1, z, h=0.16, out=0.06):
    """Kat bandı (silme): dört yüzde ince çıkıntı."""
    G.box(m, ((x0 + x1) / 2, y0 - out / 2, z), (x1 - x0 + 2 * out, out + 0.02, h))
    G.box(m, ((x0 + x1) / 2, y1 + out / 2, z), (x1 - x0 + 2 * out, out + 0.02, h))
    G.box(m, (x0 - out / 2, (y0 + y1) / 2, z), (out + 0.02, y1 - y0, h))
    G.box(m, (x1 + out / 2, (y0 + y1) / 2, z), (out + 0.02, y1 - y0, h))


def plinth(G, p, x0, x1, y0, y1, h=0.35):
    G.box(p["stone_dk"], ((x0 + x1) / 2, (y0 + y1) / 2, h / 2), (x1 - x0 + 0.12, y1 - y0 + 0.12, h), col=True)
    G.box(p["stone"], ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.02), (x1 - x0 + 0.16, y1 - y0 + 0.16, 0.06))


def flat_roof(G, p, x0, x1, y0, y1, z, parapet=0.9, t=0.2, coping=None):
    """Yürünür düz çatı + korkuluk duvarı (dışı sıva, üstü başlık). Katı."""
    G.box(p["concrete"], ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.1), (x1 - x0, y1 - y0, 0.2), col=True)
    cm = coping or p["plaster_dk"]
    for (a, b, c_, d) in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t)):
        wall_box(G, p["plaster"], a, b, c_, d, z, z + parapet)
        G.box(cm, ((a + b) / 2, (c_ + d) / 2, z + parapet + 0.04), (b - a + 0.08, d - c_ + 0.08, 0.08))
    # süzgeç ağzı
    G.box(p["metal"], (x1 - 0.5, y1 - 0.5, z + 0.01), (0.3, 0.3, 0.02))


def pent_eave(G, tile, rib, x0, x1, y0, y1, z, d=0.85, rise=0.45, p=None, ribs=0.34):
    """Duvarı saran dört yönlü sundurma saçak (anime Konoha kare yapıları): z = duvar dibindeki üst kenar."""
    p = p or H.P()
    W = 0.12
    for (ax, a0, a1, fixed, sgn) in (('X', x0, x1, y0, -1), ('X', x0, x1, y1, 1), ('Y', y0, y1, x0, -1), ('Y', y0, y1, x1, 1)):
        # dış köşelere uzayan trapez levha
        if ax == 'X':
            q = [(a0, fixed, z + rise), (a1, fixed, z + rise), (a1 + d, fixed + sgn * d, z), (a0 - d, fixed + sgn * d, z)]
        else:
            q = [(fixed, a0, z + rise), (fixed, a1, z + rise), (fixed + sgn * d, a1 + d, z), (fixed + sgn * d, a0 - d, z)]
        bm = G._bm(tile, True)
        top = [bm.verts.new(v) for v in q]
        bot = [bm.verts.new((v[0], v[1], v[2] - W)) for v in q]
        bm.faces.new(top); bm.faces.new(list(reversed(bot)))
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((top[i], top[j], bot[j], bot[i]))
        L = a1 - a0
        k = max(2, int((L + 2 * d) / ribs))
        for i in range(k + 1):
            u = a0 - d + 0.1 + (L + 2 * d - 0.2) * i / k
            # sıra iç ucu: köşeye yakınsa kalça çizgisinde biter
            if u < a0:
                t_in = (a0 - u) / d
            elif u > a1:
                t_in = (u - a1) / d
            else:
                t_in = 0.0
            if t_in > 0.85:
                continue
            if ax == 'X':
                pa = Vector((u, fixed + sgn * d * t_in, z + rise * (1 - t_in) + 0.04)); pb = Vector((u, fixed + sgn * d, z + 0.04))
            else:
                pa = Vector((fixed + sgn * d * t_in, u, z + rise * (1 - t_in) + 0.04)); pb = Vector((fixed + sgn * d, u, z + 0.04))
            G._rib(rib, pa, pb, 0.08, 0.06)
        # alın tahtası
        if ax == 'X':
            G.seg_box(p["wood_dk"], (a0 - d, fixed + sgn * d, z - W - 0.04), (a1 + d, fixed + sgn * d, z - W - 0.04), 0.12, 0.12)
        else:
            G.seg_box(p["wood_dk"], (fixed + sgn * d, a0 - d, z - W - 0.04), (fixed + sgn * d, a1 + d, z - W - 0.04), 0.12, 0.12)
    # köşe mahyaları
    for sx, xx in ((-1, x0), (1, x1)):
        for sy, yy in ((-1, y0), (1, y1)):
            G.seg_box(rib, (xx, yy, z + rise + 0.06), (xx + sx * d, yy + sy * d, z + 0.06), 0.16, 0.1)


def water_tank(G, p, x, y, z, r=0.8, h=1.1, legs=0.5, pipe_to=None, stand=False):
    """Çatı su deposu: beton taban + 4 çelik ayak + çemberli gövde + kubbe kapak + tıpa + taşma borusu + çıkış borusu.
    pipe_to: (x, y, z) çıkış borusunun indiği nokta (çatı geçişi). Dönen: gövde üst kotu."""
    if not stand:
        G.box(p["concrete"], (x, y, z + 0.07), (2 * r + 0.3, 2 * r + 0.3, 0.14), col=True)
    zb = z + 0.14 + legs
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        lx, ly = x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.72
        G.cyl(p["metal"], (lx, ly, z + 0.14 + legs / 2), 0.055, legs, segs=6)
        G.box(p["metal"], (lx, ly, z + 0.16), (0.18, 0.18, 0.04))
    G.cyl(p["metal"], (x, y, zb - 0.04), r * 0.95, 0.08, segs=16)
    G.cyl(p["tank"], (x, y, zb + h / 2), r, h, segs=20, col=True)
    for f in (0.22, 0.78):
        G.cyl(p["metal"], (x, y, zb + h * f), r + 0.025, 0.07, segs=20, cap=False)
    G.cyl(p["tank"], (x, y, zb + h + 0.11), r, 0.22, segs=20, r2=r * 0.5)
    G.cyl(p["metal"], (x, y, zb + h + 0.27), r * 0.22, 0.12, segs=10)
    # taşma borusu (üstten yana kıvrık)
    G.tube(p["metal"], [(x + r * 0.6, y, zb + h + 0.15), (x + r * 0.75, y, zb + h + 0.3), (x + r + 0.12, y, zb + h + 0.22), (x + r + 0.14, y, zb + h - 0.2)], 0.035, segs=6)
    # çıkış borusu: gövde dibinden aşağı + çatıya
    ox, oy = x - r * 0.5, y - r * 0.5
    end = pipe_to or (ox, oy, z)
    G.tube(p["metal"], [(ox, oy, zb + 0.05), (ox, oy, zb - 0.25), (end[0], end[1], zb - 0.25), (end[0], end[1], end[2])], 0.045, segs=6)
    G.cyl(p["metal"], (end[0], end[1], end[2] + 0.03), 0.09, 0.06, segs=8)
    # vana
    G.cyl(p["metal_lt"], (ox, oy, zb - 0.12), 0.07, 0.08, segs=8)
    G.box(p["metal_lt"], (ox, oy, zb - 0.06), (0.18, 0.03, 0.02))
    return zb + h + 0.33


def rail(G, m, a, b, h=1.0, step=1.1, col=True, post=0.07):
    """Korkuluk: dikmeler + üst kayıt + orta kayıt; çarpışma üst kayıttan yere kadar ince levha."""
    a = Vector(a); b = Vector(b)
    L = (b - a).length
    n = max(1, int(L / step))
    for i in range(n + 1):
        q = a.lerp(b, i / n)
        G.box(m, (q.x, q.y, q.z + h / 2), (post, post, h))
    G.seg_box(m, a + Vector((0, 0, h)), b + Vector((0, 0, h)), 0.09, 0.07)
    G.seg_box(m, a + Vector((0, 0, h * 0.5)), b + Vector((0, 0, h * 0.5)), 0.05, 0.05)
    if col:
        d = (b - a); d.z = 0
        colonly_box(G.root, "railc", (a + b) / 2 + Vector((0, 0, h / 2)), d, (d.length, 0.08, h + abs(b.z - a.z)))


_colk = [0]


def colonly_box(parent, name, c, xa, s):
    """Görünmeyen çarpışma kutusu (yalnız ince korkuluk / merdiven rampası gibi görselin hemen kendisi olan yerlerde)."""
    xa = Vector(xa).normalized(); za = Vector((0, 0, 1)); ya = za.cross(xa).normalized()
    bm = bmesh.new()
    vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    for v in vs:
        v.co = Vector(c) + xa * (v.co.x * s[0]) + ya * (v.co.y * s[1]) + za * (v.co.z * s[2])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    _colk[0] += 1
    o = bpy.data.objects.new("%s%d-colonly" % (name, _colk[0]), me)
    return K._link(o, parent)


def stair(G, p, base, d, width, z0, z1, m=None, run=0.28, rail_side=(1,), stringer=True, rail_m=None):
    """Düz dış merdiven: base = alt basamak önü orta (x,y), d = 2B yön. Basamak + yan kiriş + korkuluk + rampa (colonly).
    rail_side: korkuluk taraf(lar)ı (+1 sol, -1 sağ, yöne göre). Dönen: üst uç (Vector)."""
    m = m or p["wood"]
    d = Vector((d[0], d[1], 0)).normalized(); s = Vector((-d.y, d.x, 0))
    n = max(1, int(round((z1 - z0) / 0.19)))
    R = (z1 - z0) / n
    b = Vector((base[0], base[1], z0))
    for i in range(n):
        c = b + d * (run * (i + 0.5)) + Vector((0, 0, R * (i + 1) - 0.04))
        G.obox(m, c, d, s, (run + 0.03, width, 0.08))
    top = b + d * (run * n) + Vector((0, 0, z1 - z0))
    if stringer:
        for sg in (-1, 1):
            off = s * (sg * (width / 2 + 0.05))
            G.seg_box(p["wood_dk"], b + off + Vector((0, 0, R * 0.4)), top + off - Vector((0, 0, 0.06)), 0.3, 0.08, up=s)
    for sg in rail_side:
        off = s * (sg * (width / 2 + 0.05))
        rail(G, rail_m or p["wood_dk"], b + off + Vector((0, 0, R)), top + off, h=0.95, col=False)
        colonly_box(G.root, "stairRail", (b + top) / 2 + off + Vector((0, 0, 0.5)), d, ((top - b).xy.length, 0.08, (z1 - z0) + 1.0))
    # rampa (yürünür)
    mid = (b + top) / 2
    L = (top - b).length
    dd = (top - b).normalized()
    bm = bmesh.new()
    vs = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    za = dd.cross(s).normalized()
    if za.z < 0:
        za = -za
    for v in vs:
        v.co = mid - za * 0.15 + dd * (v.co.x * L) + s * (v.co.y * width) + za * (v.co.z * 0.3)
    me = bpy.data.meshes.new("ramp")
    bm.to_mesh(me); bm.free()
    _colk[0] += 1
    o = bpy.data.objects.new("ramp%d-colonly" % _colk[0], me)
    K._link(o, G.root)
    return top


def potted_plant(G, m, p, c, r=0.28, h=0.4, kind="bush", flower=None, seed=0):
    """Ahşap fıçı / seramik saksı + yaprak kümesi (+ çiçek noktaları)."""
    rnd = random.Random(seed)
    x, y, z = c
    G.cyl(p["wood"], (x, y, z + h / 2), r, h, segs=10, r2=r * 1.08, col=True)
    for f in (0.25, 0.8):
        G.cyl(p["metal"], (x, y, z + h * f), r * (1.0 + 0.08 * f) + 0.012, 0.035, segs=10, cap=False)
    G.cyl(p["stone_dk"], (x, y, z + h - 0.03), r * 1.02, 0.04, segs=10)
    if kind == "bush":
        for k in range(3):
            a = rnd.uniform(0, 6.28)
            G.sphere(m["leaf"] if k else m["leaf_d"], (x + math.cos(a) * r * 0.35, y + math.sin(a) * r * 0.35, z + h + r * (0.55 + 0.2 * k)), r * (0.9 - 0.15 * k), segs=8, rings=5)
        if flower is not None:
            for k in range(7):
                a = rnd.uniform(0, 6.28); e = rnd.uniform(0.2, 1.0)
                G.sphere(flower, (x + math.cos(a) * r * 0.8 * e, y + math.sin(a) * r * 0.8 * e, z + h + r * (0.9 + 0.5 * rnd.random())), 0.07, segs=6, rings=3)
    elif kind == "bonsai":
        G.tube(p["wood_dk"], [(x, y, z + h), (x + 0.1, y, z + h + 0.35), (x - 0.05, y + 0.05, z + h + 0.7)], [0.08, 0.06, 0.04], segs=6)
        for (dx, dy, dz, rr) in ((0.3, 0, 0.75, 0.32), (-0.3, 0.1, 0.85, 0.28), (0.0, -0.1, 1.05, 0.3)):
            G.sphere(m["leaf"], (x + dx, y + dy, z + h + dz), rr, scale=(1.2, 1.2, 0.6), segs=8, rings=5)


def lantern_hook(G, p, wall_pt, out, drop=0.35, arm=0.45):
    """Duvardan çıkan fener kolu + kanca. Dönen: fener ipinin asıldığı nokta."""
    a = Vector(wall_pt); o = Vector(out).normalized()
    tip = a + o * arm
    G.seg_box(p["wood_dk"], a, tip, 0.07, 0.07)
    G.seg_box(p["wood_dk"], a - Vector((0, 0, 0.3)), a + o * (arm * 0.6), 0.05, 0.05)   # dirsek
    G.box(p["metal"], tuple(tip - Vector((0, 0, 0.05))), (0.03, 0.03, 0.1))
    return tip - Vector((0, 0, 0.1))


def hang_lantern(root, name, hook, p, r=0.22, h=0.5, red=True, seed=0, phase=0.0, ink=None):
    """Kancadan asılı kâğıt fener (ışıklı), ayrı nesne, hafif sallanır."""
    paper = p["lantern"] if red else p["lantern_w"]
    pos = (hook[0], hook[1], hook[2] - 0.25 - h * 0.53)
    return P.hanging_lantern(root, name, pos, r, h, [paper, p["wood_dk"], ink or K.mat("M_ink", (0.16, 0.10, 0.08))], hang=0.25, seed=seed, amp=0.07, phase=phase)


def noren(root, name, x0, x1, z_top, length, y, n, cloth_m, mark_m, rod_m, mark=None, glyph=None, axis='X'):
    """Kapı noreni (şeritler rüzgârda salınır). glyph: (karakter, malzeme) verilirse orta şeritlere gerçek karakter."""
    objs = P.noren_strips(root, name, x0, x1, z_top, length, y, n, [cloth_m, mark_m, rod_m], gap=0.05, mark=mark, amp=0.08, axis=axis)
    return objs


def finish(ctx, anim=False, closeups=()):
    """Geo'yu boşalt, animasyonu bağla, glb + sayfa (+ animasyonluysa video) üret, üçgen sayısını yaz."""
    ctx.G.flush()
    if anim:
        P.bake_loop(ctx.name)
    P.clear_outputs(ctx.name)
    K.finish(ctx.root, ctx.name, video=anim)
    P.check_glb(ctx.name)
    H.report_tris(ctx.root)
    for i, (tgt, dist, yaw, pit) in enumerate(closeups):
        P.closeup(ctx.name, tgt, dist, yaw, pit, tag="close%d" % i)
