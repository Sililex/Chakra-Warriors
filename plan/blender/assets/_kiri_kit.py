"""Kirigakure asset seti ortak parçaları (asset_kit + _prop_anim + _pass_helpers üstüne; onları DEĞİŞTİRMEZ).

Kaynak (refs/kiri/, köyler/Current_Kirigakure.webp, _tmp/kref/kiri_ref.jpg, _tmp/vs/v_kiri_00.jpg):
ortak tasarım = silindir ve dik blok binalar, yüzey ince blok/tuğla örgüsü (soluk gri-lila), sıra sıra yatay yarık
pencere, çatı kenarında renkli kiremit taç halkası (mavi / mor / yeşil), çatıda bahçe (yuvarlak çalı kütleleri),
kemerli tüneller, sisli göl + sivri kaya iğneleri. Mizukage: geniş açık taş tambur, önde yuvarlak amblem, küçük yuvarlak
pencereler, üstte iki kat kızıl-mor çatı arasında cam bant.
Plan (DUNYA_PLANI §4.4): gri-mavi sıva, koyu yeşil kiremit, dirsekli kalın boru (30 cm), metal balkon, alt yosun, su deposu.
"""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, noise
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH

N = 240          # 4 sn @ 60 FPS döngü
G = 9.81

# doku döşeme boyu (metre / tekrar), malzeme adına göre
TILE = {}


def _tex_or_flat(name, tex, rgb, tint, rough=0.9, tile=2.0):
    TILE[name] = tile
    if os.path.exists(os.path.join(K.TEX_DIR, tex + ".png")):
        return K.mat_tex(name, tex, rough=rough, tint=tint)
    return K.mat(name, rgb, rough=rough)


def pal():
    p = {}
    p["plaster"] = _tex_or_flat("M_plaster", "M_plaster_white", (0.60, 0.66, 0.70), (0.64, 0.71, 0.78), tile=3.0)
    p["plaster_dk"] = _tex_or_flat("M_plaster_dark", "M_plaster_white", (0.48, 0.54, 0.58), (0.50, 0.57, 0.63), tile=3.0)
    p["brick"] = _tex_or_flat("M_stone_block", "M_stone", (0.80, 0.78, 0.82), (1.0, 0.98, 1.0), tile=2.4)
    p["stone"] = _tex_or_flat("M_stone", "M_stone", (0.60, 0.62, 0.63), (0.90, 0.95, 1.0), tile=2.4)
    p["stone_dk"] = _tex_or_flat("M_stone_dark", "M_stone", (0.42, 0.45, 0.46), (0.68, 0.74, 0.76), tile=2.4)
    p["rock"] = _tex_or_flat("M_rock", "ground_rock", (0.55, 0.58, 0.58), (0.90, 0.96, 1.0), tile=5.0)
    p["roof"] = _tex_or_flat("M_roof_tile", "M_roof_tile_green", (0.22, 0.38, 0.30), (0.62, 0.75, 0.66), tile=2.0)
    p["roof_red"] = _tex_or_flat("M_roof_tile_crimson", "M_roof_tile", (0.50, 0.20, 0.30), (0.62, 0.30, 0.45), tile=2.0)
    p["wood"] = _tex_or_flat("M_wood_dark", "M_wood", (0.36, 0.26, 0.18), (0.85, 0.85, 0.85), tile=2.0)
    p["wood_lt"] = _tex_or_flat("M_wood_light", "M_wood_light", (0.62, 0.50, 0.36), (0.95, 0.95, 0.92), tile=2.0)
    p["wood_wet"] = _tex_or_flat("M_wood_wet", "M_wood", (0.20, 0.15, 0.11), (0.48, 0.46, 0.44), rough=0.5, tile=2.0)
    p["metal"] = K.mat("M_metal", (0.36, 0.40, 0.42), rough=0.5, metal=0.4)
    p["pipe"] = K.mat("M_metal_pipe", (0.42, 0.50, 0.48), rough=0.45, metal=0.35)
    p["iron"] = K.mat("M_metal_dark", (0.20, 0.21, 0.23), rough=0.5, metal=0.5)
    p["rust"] = K.mat("M_metal_rust", (0.45, 0.30, 0.22), rough=0.8)
    p["copper"] = K.mat("M_roof_copper", (0.33, 0.62, 0.54), rough=0.6, metal=0.2)
    p["copper_dk"] = K.mat("M_roof_copper_dark", (0.22, 0.45, 0.40), rough=0.6, metal=0.2)
    p["moss"] = K.mat("M_moss", (0.30, 0.42, 0.22), rough=0.95)
    p["moss_dk"] = K.mat("M_moss_dark", (0.20, 0.30, 0.16), rough=0.95)
    p["leaf"] = K.mat("M_foliage", (0.24, 0.44, 0.24), rough=0.95)
    p["leaf_lt"] = K.mat("M_foliage_light", (0.38, 0.56, 0.30), rough=0.95)
    p["soil"] = K.mat("M_soil", (0.30, 0.24, 0.18), rough=1.0)
    p["glass"] = K.mat("M_glass_dark", (0.16, 0.20, 0.24), rough=0.2)
    p["glass_lt"] = K.mat("M_glass", (0.45, 0.60, 0.68), rough=0.15)
    p["wet"] = K.mat("M_wet_band", (0.16, 0.18, 0.17), rough=0.35)
    p["tank"] = K.mat("M_tank", (0.62, 0.66, 0.66), rough=0.5, metal=0.3)
    p["rope"] = K.mat("M_rope", (0.55, 0.47, 0.34), rough=0.95)
    p["warm"] = K.mat("M_emissive_warm", (1.0, 0.85, 0.6), emit=(1.0, 0.72, 0.4))
    p["paper"] = K.mat("M_paper", (0.94, 0.92, 0.84), rough=0.9)
    p["cloth_blue"] = K.mat("M_cloth_blue", (0.30, 0.42, 0.58), rough=0.95)
    p["cloth_w"] = K.mat("M_cloth_white", (0.90, 0.90, 0.88), rough=0.95)
    p["cloth_teal"] = K.mat("M_cloth_teal", (0.25, 0.50, 0.50), rough=0.95)
    p["net"] = K.mat("M_net", (0.42, 0.40, 0.30), rough=0.95)
    p["float"] = K.mat("M_float", (0.85, 0.42, 0.20), rough=0.7)
    w, f = A.water_mats()
    p["water"] = w; p["foam"] = f
    d = K.mat("M_water_drop", (0.62, 0.86, 0.94), rough=0.05)
    d.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.85
    d.surface_render_method = 'BLENDED'
    p["drop"] = d
    p["concrete"] = _tex_or_flat("M_concrete", "M_concrete", (0.62, 0.64, 0.64), (0.85, 0.9, 0.92), tile=3.0)
    p["red"] = K.mat("M_cloth_red", (0.66, 0.18, 0.16), rough=0.9)
    return p


# ------------------------------------------------------------------ UV (dünya izdüşümü; doku döşeme TILE'dan)
def uv_all(root, default=2.0):
    for o in root.children_recursive:
        if o.type != 'MESH' or o.name.endswith("-colonly"):
            continue
        me = o.data
        if not me.polygons or (me.uv_layers and not o.get("uv_force")):
            continue
        uvl = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
        mw = o.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        cyl = o.get("uvcyl")
        for p in me.polygons:
            mt = me.materials[p.material_index] if len(me.materials) else None
            t = TILE.get(mt.name if mt else "", default)
            n = (nm @ p.normal).normalized()
            cw = mw @ p.center
            if cyl is not None and abs(n.z) < 0.75:
                cx, cy, R = cyl
                a0 = math.atan2(cw.y - cy, cw.x - cx)
                for li in p.loop_indices:
                    v = mw @ me.vertices[me.loops[li].vertex_index].co
                    a = math.atan2(v.y - cy, v.x - cx)
                    da = (a - a0 + math.pi) % (2 * math.pi) - math.pi
                    uvl.data[li].uv = ((a0 + da) * R / t, v.z / t)
                continue
            ax = max(range(3), key=lambda i: abs(n[i]))
            for li in p.loop_indices:
                v = mw @ me.vertices[me.loops[li].vertex_index].co
                uv = (v.x, v.y) if ax == 2 else ((v.x, v.z) if ax == 1 else (v.y, v.z))
                uvl.data[li].uv = (uv[0] / t, uv[1] / t)


# ------------------------------------------------------------------ geometri
def disc(parent, name, cx, cy, z, r, thick, material, segs=24, col=False):
    return K.cyl(parent, name, (cx, cy, z - thick / 2), r, thick, material, segs=segs, col=col)


def drum(parent, name, cx, cy, r, z0, z1, material, segs=28, col=True):
    o = K.cyl(parent, name, (cx, cy, (z0 + z1) / 2), r, z1 - z0, material, segs=segs, col=col)
    o["uvcyl"] = (cx, cy, r)
    return o


def ring(parent, name, cx, cy, r_in, r_out, z0, z1, material, segs=28, col=False):
    """İçi boş halka (bant, korkuluk duvarı, kenar)."""
    bm = bmesh.new()
    rings = []
    for rr, zz in ((r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1)):
        rings.append([bm.verts.new((cx + rr * math.cos(2 * math.pi * k / segs), cy + rr * math.sin(2 * math.pi * k / segs), zz)) for k in range(segs)])
    for q in range(4):
        a, b = rings[q], rings[(q + 1) % 4]
        for k in range(segs):
            bm.faces.new([a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = K.mesh_obj(parent, name, bm, material, col)
    o["uvcyl"] = (cx, cy, r_out)
    return o


def merge(parent, name, objs):
    objs = [o for o in objs if o is not None]
    if not objs:
        return None
    return A.merge(parent, name, objs)


def slit_windows(parent, name, cx, cy, r, rows, n, w, h, pal_, a0=0.0, skip=None, frame=True, depth=0.14):
    """Silindir yüzüne gömülü yatay yarık pencereler (koyu cam kutu + alt denizlik). rows: z merkez listesi.
    skip(angle)->True ise o açıda pencere yok (kapı / boru yeri)."""
    objs = []
    for zi, z in enumerate(rows):
        for k in range(n):
            a = a0 + 2 * math.pi * (k + 0.5 * (zi % 2) * 0) / n
            if skip and skip(a):
                continue
            d = Vector((math.cos(a), math.sin(a), 0))
            rot = (0, 0, a + math.pi / 2)
            p = Vector((cx, cy, z)) + d * (r - depth / 2 + 0.03)
            objs.append(K.box(parent, "%s_g%d_%d" % (name, zi, k), p, (w, depth, h), pal_["glass"], rot=rot))
            if frame:
                ps = Vector((cx, cy, z - h / 2 - 0.05)) + d * (r + 0.02)
                objs.append(K.box(parent, "%s_s%d_%d" % (name, zi, k), ps, (w + 0.16, 0.12, 0.08), pal_["stone_dk"], rot=rot))
    return merge(parent, name, objs)


def box_windows(parent, name, axis, face, out, us, zs, w, h, pal_, depth=0.14):
    """Düz duvara gömülü pencereler: axis 'X' -> duvar X boyunca, yüz y=face; out=+1/-1 dış yön."""
    objs = []
    for zi, z in enumerate(zs):
        for ui, u in enumerate(us):
            if axis == 'X':
                objs.append(K.box(parent, "%s_g%d_%d" % (name, zi, ui), (u, face + out * (0.03 - depth / 2), z), (w, depth, h), pal_["glass"]))
                objs.append(K.box(parent, "%s_s%d_%d" % (name, zi, ui), (u, face + out * 0.03, z - h / 2 - 0.05), (w + 0.16, 0.12, 0.08), pal_["stone_dk"]))
            else:
                objs.append(K.box(parent, "%s_g%d_%d" % (name, zi, ui), (face + out * (0.03 - depth / 2), u, z), (depth, w, h), pal_["glass"]))
                objs.append(K.box(parent, "%s_s%d_%d" % (name, zi, ui), (face + out * 0.03, u, z - h / 2 - 0.05), (0.12, w + 0.16, 0.08), pal_["stone_dk"]))
    return merge(parent, name, objs)


def tile_crown(parent, name, cx, cy, r, z, pal_, mat=None, over=0.55, rise=0.75, inner=0.45, segs=28, col=True):
    """Anime Kiri çatı tacı: duvar üstünde dışa taşan kiremit halka (eğim ≤ 35°) + iç çatı döşemesi (yürünür)."""
    mat = mat or pal_["roof"]
    prof = [(r + over, z - 0.12), (r + over + 0.05, z + 0.05), (r - 0.15 + 0.0, z + rise), (r - inner, z + rise), (r - inner, z + 0.25)]
    o = A.lathe(parent, name, prof, mat, segs=segs, center=(cx, cy, 0), cap=False, smooth=False)
    o.name = name + "-col" if col else name
    lip = ring(parent, name + "_lip", cx, cy, r + over - 0.02, r + over + 0.08, z - 0.2, z + 0.06, pal_["stone_dk"], segs=segs)
    fl = disc(parent, name + "_floor", cx, cy, z + 0.25, r - inner + 0.02, 0.3, pal_["concrete"], segs=segs, col=True)
    return o, z + 0.25


def bushes(parent, name, cx, cy, z, rad, n, seed, pal_, size=(0.9, 1.6), soil=True):
    """Çatı bahçesi: toprak yatak + yuvarlak çalı kütleleri (anime Kiri çatı yeşilliği). Tek mesh."""
    import _nature as NA
    rnd = random.Random(seed)
    mb = NA.MB()
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi); d = rad * math.sqrt(rnd.uniform(0.0, 1.0))
        s = rnd.uniform(*size)
        c = (cx + d * math.cos(a), cy + d * math.sin(a), z + s * 0.35)
        NA.blob(mb, c, (s * 0.75, s * 0.75, s * 0.6), 0.45, 0 if i % 3 else 1, {}, seed=seed * 7 + i, subdiv=2)
    o = mb.build(parent, name, [pal_["leaf"], pal_["leaf_lt"]], smooth=True)
    if soil:
        disc(parent, name + "_soil", cx, cy, z + 0.18, rad + 0.5, 0.2, pal_["soil"], segs=20)
    return o


def moss_skirt(parent, name, cx, cy, r, z0, hmax, seed, mat, segs=36, off=0.025):
    """Duvar dibinde yosun lekesi: duvardan off kadar dışarıda ince kabuk, üst kenarı gürültüyle dalgalı (alt kısımlarda)."""
    bm = bmesh.new()
    rr = r + off
    bot, top = [], []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        h = hmax * max(0.12, 0.55 + 0.45 * noise.noise(Vector((math.cos(a) * 2.3, math.sin(a) * 2.3, seed * 1.7))) + 0.25 * math.sin(a * 5 + seed))
        bot.append(bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), z0)))
        top.append(bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), z0 + h)))
    for k in range(segs):
        bm.faces.new([bot[k], bot[(k + 1) % segs], top[(k + 1) % segs], top[k]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.015)
    return K.mesh_obj(parent, name, bm, mat)


def moss_strip(parent, name, p0, p1, outn, z0, hmax, seed, mat, n=12, off=0.025):
    """Düz duvar dibinde yosun şeridi (p0->p1 duvar çizgisi, outn dış normal)."""
    p0 = Vector((p0[0], p0[1], 0)); p1 = Vector((p1[0], p1[1], 0)); on = Vector((outn[0], outn[1], 0)).normalized() * off
    bm = bmesh.new()
    bot, top = [], []
    for i in range(n + 1):
        t = i / n
        p = p0.lerp(p1, t) + on
        h = hmax * max(0.1, 0.5 + 0.5 * noise.noise(Vector((t * 4.0, seed * 1.3, 0.5))) + 0.2 * math.sin(t * 9 + seed))
        bot.append(bm.verts.new((p.x, p.y, z0)))
        top.append(bm.verts.new((p.x, p.y, z0 + h)))
    for i in range(n):
        bm.faces.new([bot[i], bot[i + 1], top[i + 1], top[i]])
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.015)
    return K.mesh_obj(parent, name, bm, mat)


def round_path(pts, bend=0.45, n=5):
    """Köşeleri yay ile yuvarlatılmış çoklu çizgi (dirsekli boru)."""
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        r = min(bend, (b - a).length * 0.45, (c - b).length * 0.45)
        p0 = b + (a - b).normalized() * r
        p2 = b + (c - b).normalized() * r
        for k in range(n + 1):
            t = k / n
            out.append(p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p2 * t * t)
    out.append(pts[-1])
    return out


def elbow_pipe(parent, name, pts, r, pal_, mat=None, bend=None, flanges=True, segs=12, col=False):
    """Dirsekli kalın boru (dirsek yarıçapı ~1,5 çap) + uç ve dirsek flanşları. Döndürür: (nesne, yuvarlanmış yol)."""
    mat = mat or pal_["pipe"]
    bend = bend if bend is not None else r * 3.0
    path = round_path(pts, bend)
    o = A.tube(parent, name, path, r, mat, segs=segs)
    if col:
        o.name = name + "-col"
    objs = []
    if flanges:
        P = [Vector(p) for p in pts]
        for i, p in enumerate(P):
            if i == 0:
                d = (P[1] - P[0]).normalized(); q = p + d * 0.05
            elif i == len(P) - 1:
                d = (P[-1] - P[-2]).normalized(); q = p - d * 0.05
            else:
                continue
            f = PH.pipe(parent, "%s_fl%d" % (name, i), q - d * 0.04, q + d * 0.04, r * 1.28, pal_["iron"], segs=segs)
            objs.append(f)
        # her düz parçanın ortasında kelepçe bileziği
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            if (b - a).length > 2.2:
                d = (b - a).normalized(); m = (a + b) / 2
                objs.append(PH.pipe(parent, "%s_cl%d" % (name, i), m - d * 0.05, m + d * 0.05, r * 1.15, pal_["iron"], segs=segs))
    if objs:
        merge(parent, name + "_rings", objs)
    return o, path


def wall_bracket(parent, name, wall_pt, out_dir, r, pal_):
    """Boruyu duvara tutan kelepçe kolu (duvardan boru eksenine)."""
    p0 = Vector(wall_pt); d = Vector(out_dir).normalized()
    PH.beam(parent, name, p0, p0 + d * (r + 0.08), 0.08, 0.06, pal_["iron"])


def tank(parent, name, x, y, z, r, h, pal_, legs=0.9):
    """Çatı su deposu: ayaklar + çember bantlar + konik kapak + menhol. z = oturduğu döşeme. Döndürür: üst kot."""
    objs = []
    zb = z + legs
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        p = Vector((x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a), z))
        objs.append(PH.pipe(parent, "%s_leg%d" % (name, k), p, p + Vector((0, 0, legs + 0.05)), 0.06, pal_["iron"], segs=6))
    objs.append(K.box(parent, name + "_frame", (x, y, zb - 0.05), (r * 1.5, r * 1.5, 0.1), pal_["iron"]))
    t = K.cyl(parent, name + "_body", (x, y, zb + h / 2), r, h, pal_["tank"], segs=20, col=True)
    for zz in (0.25, 0.55, 0.85):
        objs.append(K.cyl(parent, "%s_band%d" % (name, int(zz * 100)), (x, y, zb + h * zz), r + 0.025, 0.06, pal_["iron"], segs=20, cap=False))
    objs.append(K.cyl(parent, name + "_lid", (x, y, zb + h + 0.15), r + 0.05, 0.3, pal_["tank"], segs=20, r2=0.25))
    objs.append(K.cyl(parent, name + "_hatch", (x, y, zb + h + 0.33), 0.22, 0.08, pal_["iron"], segs=10))
    merge(parent, name + "_parts", objs)
    return zb, zb + h


def balcony(parent, name, p0, p1, outn, z, depth, pal_, rail_h=1.1):
    """Metal balkon: ızgara döşeme (yürünür) + alt konsollar + 3 yan korkuluk. p0,p1 duvar üstü noktalar."""
    p0 = Vector((p0[0], p0[1], z)); p1 = Vector((p1[0], p1[1], z)); on = Vector(outn).normalized()
    u = (p1 - p0); L = u.length; u.normalize()
    c = (p0 + p1) / 2 + on * depth / 2
    yaw = math.atan2(u.y, u.x)
    K.box(parent, name + "_deck", c + Vector((0, 0, -0.04)), (L, depth, 0.08), pal_["metal"], col=True, rot=(0, 0, yaw))
    objs = []
    nslat = int(L / 0.25)
    for i in range(nslat + 1):
        p = p0 + u * (L * i / nslat) + Vector((0, 0, -0.1))
        objs.append(PH.beam(parent, "%s_sl%d" % (name, i), p, p + on * depth, 0.03, 0.06, pal_["iron"]))
    for t in (0.1, 0.9):
        b = p0 + u * (L * t)
        objs.append(PH.beam(parent, "%s_br%d" % (name, int(t * 10)), b + Vector((0, 0, -0.7)), b + on * (depth * 0.85) + Vector((0, 0, -0.1)), 0.07, 0.07, pal_["iron"]))
    merge(parent, name + "_frame", objs)
    a = p0 + on * 0.02; b2 = p0 + on * depth; c2 = p1 + on * depth; d2 = p1 + on * 0.02
    path = [a, b2, c2, d2]
    PH.rail(parent, name + "_rail", path, pal_["iron"], h=rail_h, spacing=0.9, col=False)
    PH.rail_col(parent, name + "_railc", path, h=rail_h)
    return c


def door(parent, name, x, y, z, yaw, pal_, w=1.1, h=2.2, mat=None):
    """Kapalı kapı: taş çerçeve + koyu ahşap kanat (duvara 0,1 m gömülü) + üstte küçük saçak."""
    R = Matrix.Rotation(yaw, 3, 'Z')
    def at(dx, dy, dz):
        return Vector((x, y, z)) + R @ Vector((dx, dy, dz))
    objs = [K.box(parent, name + "_leaf", at(0, -0.02, h / 2), (w, 0.12, h), mat or pal_["wood"], rot=(0, 0, yaw)),
            K.box(parent, name + "_jl", at(-w / 2 - 0.08, -0.06, h / 2 + 0.04), (0.16, 0.16, h + 0.08), pal_["stone_dk"], rot=(0, 0, yaw)),
            K.box(parent, name + "_jr", at(w / 2 + 0.08, -0.06, h / 2 + 0.04), (0.16, 0.16, h + 0.08), pal_["stone_dk"], rot=(0, 0, yaw)),
            K.box(parent, name + "_head", at(0, -0.1, h + 0.12), (w + 0.5, 0.3, 0.16), pal_["stone_dk"], rot=(0, 0, yaw)),
            K.box(parent, name + "_step", at(0, -0.3, 0.06), (w + 0.4, 0.5, 0.12), pal_["stone_dk"], rot=(0, 0, yaw))]
    for i in range(3):
        objs.append(K.box(parent, "%s_pl%d" % (name, i), at(0, -0.09, 0.35 + i * 0.75), (w - 0.1, 0.03, 0.06), pal_["iron"], rot=(0, 0, yaw)))
    return merge(parent, name, objs)


def stair_run(parent, name, x0, x1, y0, z0, n, pal_, R=0.16, T=0.34, mat=None, yaw=0.0, origin=(0, 0, 0), solid=True):
    """Düz merdiven kolu (yerel +Y'de çıkar) + K.ramp_col; yaw/origin ile döndürülüp taşınır (alt düğüm).
    Döndürür: (alt düğüm, üst kot, üst y)."""
    e = PH.empty(parent, name, origin, yaw)
    mat = mat or pal_["stone"]
    if solid:
        PH.stair_mass(e, name + "_m", n, R, T, x0, x1, z0, mat, fill_to=z0 - 0.3 if z0 > 0 else z0 - 0.3, y0=y0)
    else:
        for i in range(n):
            K.box(e, "%s_t%d" % (name, i), ((x0 + x1) / 2, y0 + (i + 0.5) * T, z0 + (i + 1) * R - 0.03), (x1 - x0, T + 0.02, 0.06), mat)
    K.ramp_col(e, name + "_ramp", x0, x1, y0, y0 + n * T, z0 + R * 0.5, z0 + n * R + 0.02)
    return e, z0 + n * R, y0 + n * T


# ------------------------------------------------------------------ hareket (tek iskelet + tek aksiyon "<asset>_loop")
class Anim:
    """Hareketli parçaları toplar; build() tek iskelet kurar, bağlar ve N karelik kusursuz döngüyü yazar."""

    def __init__(self, root, name):
        self.root, self.name = root, name
        self.bones = []      # (ad, head, tail, parent, roll)
        self.binds = []      # (kind, obj, data)
        self.poses = []      # fn(f, ph, out)
        self.rig = None

    def bone(self, name, head, tail, parent=None, roll=(0, 0, 1)):
        self.bones.append((name, Vector(head), Vector(tail), parent, Vector(roll)))
        return name

    # --- asılı katı parça (fener, tabela, sepet): pivotta salınır
    def sway(self, name, pivot, objs, amp=(5.0, 3.0), k=(1, 1), phase=(0.0, 0.0), length=0.3, parent=None):
        pv = Vector(pivot)
        self.bone(name, pv, pv + Vector((0, 0, -length)), parent, roll=(0, 1, 0))
        for o in objs:
            self.binds.append(("rigid", o, name))
        def pose(f, ph, out, name=name, amp=amp, k=k, phase=phase):
            out[name] = (math.radians(amp[0]) * math.sin(k[0] * ph + phase[0]), 0.0, math.radians(amp[1]) * math.sin(k[1] * ph + phase[1]))
        self.poses.append(pose)
        return name

    # --- asılı bez / ağ: üst kenar p0->p1 sabit, A sütun x n kemik zinciri, dalga
    def sheet(self, name, obj, p0, p1, height, cols=3, nseg=3, amp=8.0, k=1, lag=0.6, col_lag=0.5, side=0.25, k2=None):
        p0 = Vector(p0); p1 = Vector(p1)
        u = (p1 - p0); L = u.length; u.normalize()
        roll = u.cross(Vector((0, 0, -1)))
        seg = height / nseg
        grid = []
        for a in range(cols):
            top = p0 + u * (L * (a / (cols - 1) if cols > 1 else 0.5))
            row = []
            for i in range(nseg):
                bn = "%s_%d_%d" % (name, a, i)
                self.bone(bn, top + Vector((0, 0, -seg * i)), top + Vector((0, 0, -seg * (i + 1))), row[-1] if row else None, roll=roll)
                row.append(bn)
            grid.append(row)
        def fn(p, p0=p0, u=u, L=L, cols=cols, seg=seg):
            a = (p - p0).dot(u) / L * (cols - 1) if cols > 1 else 0.0
            kk = (p0.z - p.z) / seg
            return a, kk
        self.binds.append(("grid", obj, (grid, fn)))
        k2 = k2 or (k + 1)
        def pose(f, ph, out, grid=grid):
            for a, row in enumerate(grid):
                for i, bn in enumerate(row):
                    g = amp * (0.45 + 0.55 * (i + 1) / len(row))
                    rx = math.radians(g) * (math.sin(k * ph - lag * i - col_lag * a) + 0.3 * math.sin(k2 * ph - lag * 1.3 * i + a))
                    rz = math.radians(g * side) * math.sin(k * ph + 1.3 - lag * i)
                    out[bn] = (rx, 0.0, rz)
        self.poses.append(pose)

    # --- ip boyunca kemik zinciri (asılı halat, sarmaşık): bind_path_chain
    def strand(self, name, obj, pts, nb=3, amp=6.0, k=1, lag=0.7, phase=0.0, axis_mix=0.5):
        path = A.Path(pts)
        names = []
        for i in range(nb):
            a = path.at(path.L * i / nb)[0]; b = path.at(path.L * (i + 1) / nb)[0]
            self.bone("%s%d" % (name, i), a, b, names[-1] if names else None, roll=(0, 1, 0) if abs((b - a).normalized().y) < 0.9 else (1, 0, 0))
            names.append("%s%d" % (name, i))
        self.binds.append(("path", obj, (path, names)))
        def pose(f, ph, out, names=names):
            for i, bn in enumerate(names):
                g = math.radians(amp * (0.5 + 0.5 * i / max(1, nb - 1)))
                out[bn] = (g * math.sin(k * ph - lag * i + phase), 0.0, g * axis_mix * math.sin(k * ph - lag * i + phase + 1.2))
        self.poses.append(pose)
        return names

    # --- serbest kemik + serbest poz
    def rigid(self, name, head, objs, parent=None, tail=None, roll=(0, 0, 1)):
        h = Vector(head)
        self.bone(name, h, Vector(tail) if tail else h + Vector((0, 0.3, 0)), parent, roll=roll)
        for o in objs:
            self.binds.append(("rigid", o, name))
        return name

    def weights(self, obj, fn):
        self.binds.append(("weights", obj, fn))

    def pose(self, fn):
        self.poses.append(fn)

    def build(self):
        if not self.bones:
            return None
        rig = A.Rig(self.root, self.name)
        for nm, h, t, par, roll in self.bones:
            rig.bone(nm, h, t, par, roll_z=roll)
        rig.done()
        for kind, o, d in self.binds:
            if kind == "rigid":
                rig.bind_rigid(o, d)
            elif kind == "grid":
                rig.bind_grid(o, d[0], d[1])
            elif kind == "path":
                A.bind_path_chain(rig, o, d[0], d[1])
            elif kind == "weights":
                rig.bind_weights(o, d)
        def pose_fn(f, ph):
            out = {}
            for p in self.poses:
                p(f, ph, out)
            return out
        rig.animate(N, pose_fn)
        self.rig = rig
        return rig


class Drips:
    """Boru ağzından damlayan su: gerçek küçük damla geometrisi ağızda şişer, yerçekimiyle düşer, altta sıçrama halkası.
    Her damla kendi kemiğinde; döngü periyodu N/k kare (k tam sayı) -> kare 0 = kare N."""

    def __init__(self, anim, pal_, name="drip"):
        self.anim, self.p, self.name = anim, pal_, name
        self.items = []

    def add(self, mouth, floor_z, n=2, k=2, phase=0.0, r=0.03):
        m = Vector(mouth)
        h = m.z - floor_z
        tf = math.sqrt(2 * max(h, 0.05) / G)
        Tc = 4.0 / k
        assert Tc - tf - 0.3 > 0.25, "damla periyodu kısa: k küçült (%s h=%.1f)" % (self.name, h)
        for i in range(n):
            idx = len(self.items)
            bn = "%s%d" % (self.name, idx)
            # damla: ağızdan sarkan uzun küre (merkez ağzın r*1.4 altında)
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=r)
            bmesh.ops.scale(bm, vec=(1, 1, 1.45), verts=bm.verts)
            bmesh.ops.translate(bm, vec=m + Vector((0, 0, -r * 1.45)), verts=bm.verts)
            d = K.mesh_obj(self.anim.root, "fx_" + bn, bm, self.p["drop"], smooth=True)
            self.anim.rigid(bn, m, [d])
            # sıçrama halkası (zeminde / suda)
            c = Vector((m.x, m.y, floor_z + 0.01))
            bm = bmesh.new(); seg = 14
            rr = [(0.05, 0.0), (0.075, 0.012), (0.1, 0.0)]
            rings = [[bm.verts.new((c.x + a_ * math.cos(2 * math.pi * q / seg), c.y + a_ * math.sin(2 * math.pi * q / seg), c.z + z_)) for q in range(seg)] for a_, z_ in rr]
            for a2 in range(2):
                for q in range(seg):
                    bm.faces.new([rings[a2][q], rings[a2][(q + 1) % seg], rings[a2 + 1][(q + 1) % seg], rings[a2 + 1][q]])
            bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.006)
            s = K.mesh_obj(self.anim.root, "fx_" + bn + "s", bm, self.p["foam"])
            self.anim.rigid(bn + "s", c, [s])
            self.items.append(dict(bn=bn, m=m, c=c, h=h, tf=tf, k=k, o=(phase + i / n) % 1.0, Tc=Tc))
        self.anim.pose(self._pose)

    def _pose(self, f, ph, out):
        for it in self.items:
            Tc, tf = it["Tc"], it["tf"]
            u = ((f / N) * it["k"] + it["o"]) % 1.0
            t = u * Tc
            th = Tc - tf - 0.3
            m = it["m"]
            if t < th:
                s = 0.2 + 0.8 * (t / th) ** 1.5
                out[it["bn"]] = {'mat': Matrix.Translation(m), 'scale': (s, s, s * (0.9 + 0.2 * t / th))}
            elif t < th + tf:
                tt = t - th
                z = m.z - 0.5 * G * tt * tt
                out[it["bn"]] = {'mat': Matrix.Translation(Vector((m.x, m.y, z))), 'scale': (0.85, 0.85, 1.35)}
            else:
                out[it["bn"]] = {'mat': Matrix.Translation(m), 'scale': 0.001}
            ts = (t - (th + tf)) % Tc
            if ts < 0.32:
                q = ts / 0.32
                sc = 0.4 + 2.2 * (1 - (1 - q) ** 2)
                out[it["bn"] + "s"] = {'mat': Matrix.Translation(it["c"] + Vector((0, 0, -0.01 * q))), 'scale': (sc, sc, max(0.05, 1 - q))}
            else:
                out[it["bn"] + "s"] = {'mat': Matrix.Translation(it["c"]), 'scale': 0.001}


def hang_lantern(anim, parent, name, top, pal_, r=0.18, h=0.46, phase=0.0, amp=(4.0, 3.0)):
    """Kâğıt fener (A.chochin) + salınım kemiği; top = kancadaki asılma noktası."""
    objs = A.chochin(parent, name, top, h, r, pal_["paper"], pal_["iron"])
    x, y, z = top
    objs.append(K.cyl(parent, name + "_core", (x, y, z - 0.035 - h * 0.09 - h * 0.41), r * 0.35, h * 0.4, pal_["warm"], segs=8))
    o = merge(parent, name, objs)
    anim.sway(name, top, [o], amp=amp, k=(1, 1), phase=(phase, phase + 1.1))
    return o


def lantern_mat_paper_glow(pal_):
    m = pal_["paper"]
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.75, 0.45, 1)
    b.inputs["Emission Strength"].default_value = 0.6


def water_ctx(name, x0, x1, y0, y1, z=0.0, bed=-3.0):
    """Yalnız görüntü bağlamı: su yüzeyi + göl tabanı (glb'ye girmez)."""
    c = PH.ctx_root(name)
    w = K.mat("_ctx_water", (0.36, 0.60, 0.64), rough=0.1)
    w.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.55
    w.surface_render_method = 'BLENDED'
    K.box(c, "_ctx_water", ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.01), (x1 - x0, y1 - y0, 0.02), w)
    PH.ground_at(bed)
    return c


def finish(root, name, anim=None, check_frames=(0, 60, 120, 180), view=(35, 20), zoom=0.9, aim=None, video=True):
    import sys
    uv_all(root)
    if "--fast" in sys.argv:          # hızlı deneme: video / kare şeridi yok (KIRI_VIEWS ile özel açı)
        v = os.environ.get("KIRI_VIEWS")
        if v:
            root.users_collection[0].name = name + "_dbg"
            K.finish(root, name + "_dbg", video=False, views=eval(v))
        else:
            K.finish(root, name, video=False)
    elif anim is not None and anim.rig is not None:
        A.finish_anim(root, name, anim.rig, N, check_frames=check_frames, view=view, zoom=zoom, aim=aim)
    else:
        K.finish(root, name, video=video)
    tris(root)


def tris(root):
    t = 0
    for o in root.children_recursive:
        if o.type == 'MESH' and not o.name.endswith("-colonly"):
            o.data.calc_loop_triangles()
            t += len(o.data.loop_triangles)
    print("KIRI_TRIS", root.name, t)
    return t


# görüntü sayfası yazımı: önce _tmp'ye, sonra yeniden denemeli kopya (hedef dosya başka süreçte açıkken "Invalid argument")
_orig_sheet = K._sheet


def _safe_sheet(paths, out):
    import shutil, time
    tmp = os.path.join(K.OUT_TMP, "_sheet_" + os.path.basename(out))
    _orig_sheet(paths, tmp)
    for _ in range(10):
        try:
            shutil.copyfile(tmp, out); return
        except OSError as e:
            print("SHEET_RETRY", e); time.sleep(1)


K._sheet = _safe_sheet


# kamera: 16:9 görüntüde dikey açı dar -> uzun yapılar (kule, kaya iğnesi) kesilmesin; uzaklığı dikey yarım açıyla hesapla
def _cam_fit(sc, lo, hi, yaw_deg, pitch_deg, name="cam"):
    c = (lo + hi) / 2
    r = (hi - lo).length * 0.5 + 1.5
    cd = bpy.data.cameras.new(name); cd.lens = 35
    co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co)
    ext = hi - lo
    rz = ext.z / max(ext.x, ext.y, 0.1)
    half = 16.5 if rz > 2.0 else (21.0 if rz > 0.55 else 26.0)
    dist = r / math.tan(math.radians(half)) * 1.0
    yaw = math.radians(yaw_deg); pit = math.radians(pitch_deg)
    co.location = c + Vector((math.sin(yaw) * math.cos(pit), -math.cos(yaw) * math.cos(pit), math.sin(pit))) * dist
    co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
    cd.clip_end = max(1000.0, dist * 4)
    sc.camera = co
    return co, c, dist


K._cam = _cam_fit


# ------------------------------------------------------------------ kaya iğnesi (B-Ki3)
def needle(parent, name, H, r0, r1, seed, pal_, segs=18, layer=(1.6, 3.6), lean=(0.0, 0.0), bottom=-3.0, cap=0.0, moss_dot=0.45):
    """İnce katmanlı kaya iğnesi: her katman (layer m) kendi düzensiz kesitinde; katman sınırında üstteki katman içe
    çekilir -> yatay çıkıntı (yosunlu raf). Yukarı bakan yüzler yosun. Tek mesh, kendi şekli çarpışma (-col).
    lean: tepe kayması (x, y) m. cap>0: tepe düzlüğü yarıçapı oranı (ağaçlı düz tepe). Döndürür: (nesne, tepe merkezi, tepe kotu)."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    rings = []
    z = bottom
    k = 0
    def cross(zz, scale, lay_seed):
        t = max(0.0, (zz - bottom) / (H - bottom))
        wob = r0 * 0.35
        cx = lean[0] * t ** 1.5 + wob * noise.noise(Vector((zz * 0.045, seed * 0.5, 1.0)))
        cy = lean[1] * t ** 1.5 + wob * noise.noise(Vector((zz * 0.045, seed * 0.5, 7.0)))
        rr = (r0 + (r1 - r0) * t ** 0.8) * scale * (1.0 + 0.22 * noise.noise(Vector((zz * 0.06, seed * 0.3, 3.0))))
        pts = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            ca, sa = math.cos(a), math.sin(a)
            n1 = noise.noise(Vector((ca * 1.2, sa * 1.2, seed * 0.37 + t * 1.5)))         # genel kesit (yavaş döner)
            n3 = noise.noise(Vector((ca * 4.5, sa * 4.5, seed * 0.11)))                   # dikey yarıklar (tüm boyda aynı)
            n2 = noise.noise(Vector((ca * 3.1, sa * 3.1, lay_seed * 0.71)))               # katmana özgü
            f = 1.0 + 0.42 * n1 + 0.22 * n3 + 0.07 * n2
            pts.append(Vector((cx + rr * f * ca, cy + rr * f * sa, zz + 0.2 * n2)))
        return pts
    prev_sc = None
    while z < H - 0.01:
        h = rnd.uniform(*layer)
        z1 = min(H, z + h)
        ls = rnd.uniform(0, 100)
        sc_b = 1.0 if prev_sc is None else prev_sc * rnd.uniform(0.9, 0.97)     # raf: katman tabanı içe
        sc_t = rnd.uniform(1.0, 1.06)                                           # katman üstü hafif dışa (çıkıntı)
        rings.append([bm.verts.new(p) for p in cross(z, sc_b, ls)])
        rings.append([bm.verts.new(p) for p in cross((z + z1) / 2, (sc_b + sc_t) / 2 * rnd.uniform(0.98, 1.03), ls)])
        rings.append([bm.verts.new(p) for p in cross(z1, sc_t, ls)])
        prev_sc = sc_t
        z = z1
        k += 1
    # tepe
    top = rings[-1]
    c = sum((v.co for v in top), Vector()) / len(top)
    if cap > 0:
        inner = [bm.verts.new(c.lerp(v.co, 0.55) + Vector((0, 0, 0.15))) for v in top]
        for s in range(segs):
            bm.faces.new([top[s], top[(s + 1) % segs], inner[(s + 1) % segs], inner[s]])
        bm.faces.new(inner)
        topz = c.z + 0.15
    else:
        apex = bm.verts.new(c + Vector((0, 0, max(1.5, r1 * 0.9))))
        for s in range(segs):
            bm.faces.new([top[s], top[(s + 1) % segs], apex])
        topz = apex.co.z
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for s in range(segs):
            bm.faces.new([a[s], a[(s + 1) % segs], b[(s + 1) % segs], b[s]])
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        if f.normal.z > moss_dot:
            f.material_index = 1
        elif f.normal.z > 0.2:
            f.material_index = 2
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for m in (pal_["rock"], pal_["moss"], pal_["moss_dk"]):
        me.materials.append(m)
    o = bpy.data.objects.new(name + "-col", me)
    K._link(o, parent)
    return o, c, topz


def tree(parent, name, base, h, crown, seed, pal_):
    """Kaya tepesine tutunmuş anime çam/ağaç: eğik gövde (tüp, köke doğru kalın) + 3-4 yuvarlak yaprak kümesi. Tek mesh."""
    import _nature as NA
    rnd = random.Random(seed)
    b = Vector(base)
    lean = Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0))
    pts = [b + Vector((0, 0, -0.6)), b + lean * 0.2 + Vector((0, 0, h * 0.35)), b + lean * 0.6 + Vector((0, 0, h * 0.7)), b + lean + Vector((0, 0, h))]
    trunk = A.tube(parent, name + "_trunk", pts, crown * 0.09, pal_["wood"], segs=7)
    mb = NA.MB()
    tip = pts[-1]
    for i in range(4):
        a = rnd.uniform(0, 2 * math.pi)
        off = Vector((math.cos(a), math.sin(a), 0)) * crown * rnd.uniform(0.2, 0.5) + Vector((0, 0, rnd.uniform(-0.3, 0.4) * crown))
        rr = crown * rnd.uniform(0.5, 0.75)
        NA.blob(mb, tip + off, (rr, rr, rr * 0.7), 0.5, i % 2, {}, seed=seed * 5 + i, subdiv=2)
    cr = mb.build(parent, name + "_crown", [pal_["leaf"], pal_["leaf_lt"]], smooth=True)
    return A.merge(parent, name, [trunk, cr]), b


def vine(parent, name, top, length, seed, pal_, n=8):
    """Raftan sarkan sarmaşık: ince sap tüpü + boyunca küçük yaprak kütleleri. Döndürür: (nesne, yol noktaları)."""
    import _nature as NA
    rnd = random.Random(seed)
    t = Vector(top)
    pts = [t + Vector((rnd.uniform(-0.15, 0.15) * (i / n), rnd.uniform(-0.15, 0.15) * (i / n), -length * i / n)) for i in range(n + 1)]
    stem = A.tube(parent, name + "_stem", pts, 0.035, pal_["moss_dk"], segs=5)
    mb = NA.MB()
    for i in range(1, n + 1):
        p = pts[i] + Vector((rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 0))
        s = 0.22 * (1.0 - 0.4 * i / n)
        NA.blob(mb, p, (s, s, s * 1.3), 1.0, i % 2, {}, seed=seed + i, subdiv=1)
    lv = mb.build(parent, name + "_lv", [pal_["leaf"], pal_["moss"]], smooth=True)
    return A.merge(parent, name, [stem, lv]), pts
