"""Akatsuki sığınağı ortak parçaları (koridor / üye odası / kamp): kaba oyma kaya tünel ve oda kabuğu, pelerin, hasır şapka.
Kaynak dili: refs/akatsuki/hideout (koyu mavi-gri doğal mağara, kaba duvar, karanlık; ışık mum / kandil) +
refs/akatsuki/Akatsuki__* (siyah pelerin, beyaz kenarlı kırmızı bulut; hasır kasa şapka, önünde sarkan beyaz şeritler + çan).
"""
import math, random
import bpy, bmesh
from mathutils import Vector, noise
import asset_kit as K
import _prop_anim as A
import _int_kit as I

M = K.mat


def mats():
    return dict(
        rock=M("M_aka_rock_blue", (0.34, 0.36, 0.42)), rock2=M("M_aka_rock_blue_dark", (0.22, 0.23, 0.28)),
        rock3=M("M_aka_rock_blue_light", (0.46, 0.47, 0.52)), floor=M("M_aka_rock_floor", (0.38, 0.37, 0.40)),
        wood=M("M_wood_dark", (0.30, 0.21, 0.15)), wood_l=M("M_wood", (0.52, 0.38, 0.25)),
        black=M("M_cloth_akatsuki_black", (0.08, 0.08, 0.10), rough=0.9), red=M("M_cloth_akatsuki_red", (0.78, 0.13, 0.12), rough=0.9),
        white=M("M_cloth_white", (0.93, 0.92, 0.88)), straw=M("M_straw_hat", (0.80, 0.66, 0.40)), straw_d=M("M_straw_hat_dark", (0.62, 0.48, 0.28)),
        bell=M("M_brass_bell", (0.80, 0.64, 0.30), rough=0.35, metal=0.8), flame=M("M_flame_glow", (1.0, 0.70, 0.30), emit=(1.0, 0.6, 0.2)),
        candle=M("M_candle_wax", (0.92, 0.88, 0.76)), ember=M("M_ember", (1.0, 0.42, 0.12), emit=(1.0, 0.36, 0.08)),
        paper=M("M_paper", (0.92, 0.89, 0.78)), tatami=M("M_tatami", (0.72, 0.66, 0.44)), futon=M("M_cloth_futon_grey", (0.62, 0.62, 0.64)),
        iron=M("M_metal_dark", (0.20, 0.21, 0.23), rough=0.5, metal=0.5),
    )


def nz(p, s=0.5, o=0.0):
    return noise.noise(Vector((p[0] * s + o, p[1] * s, p[2] * s)))


def tunnel(root, name, y0, y1, TW, TH, m, holes=(), amp=0.22, seed=0.0, cap_ends=(False, False), col=True):
    """Kaba kemer kesitli tünel (+Y boyunca), içe bakan kalın kabuk. holes: [(side, yc, w, h)] side -1 sol / +1 sağ duvar kapısı."""
    bm = bmesh.new()
    NS = 16
    NL = max(4, int((y1 - y0) / 0.8))
    secs = []
    for k in range(NL + 1):
        y = y0 + (y1 - y0) * k / NL
        sec = []
        for i in range(NS + 1):
            t = i / NS
            if t < 0.22:
                x, z = -TW, TH * 0.62 * t / 0.22
            elif t > 0.78:
                x, z = TW, TH * 0.62 * (1 - t) / 0.22
            else:
                a = math.pi * (1 - (t - 0.22) / 0.56)
                x, z = math.cos(a) * TW, TH * 0.62 + math.sin(a) * TH * 0.38
            edge = 0.25 if (k == 0 or k == NL) else 1.0
            nn = amp * edge * nz((x, y, z), 0.7, seed)
            sec.append(bm.verts.new((x * (1 + nn), y, max(0.0, z + nn * 0.5))))
        secs.append(sec)
    for k in range(NL):
        for i in range(NS):
            c = (secs[k][i].co + secs[k + 1][i + 1].co) / 2
            cut = False
            for side, yc, w, h in holes:
                if (c.x * side > TW * 0.6) and abs(c.y - yc) < w / 2 and c.z < h:
                    cut = True
            if cut:
                continue
            bm.faces.new([secs[k][i], secs[k][i + 1], secs[k + 1][i + 1], secs[k + 1][i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x, 0, c.z - TH * 0.4))) > 0:
            f.normal_flip()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-0.5)
    return K.mesh_obj(root, name, bm, m, col=col)


def rough_room(root, name, W, D, H, m, door=(1.6, 2.4), amp=0.12, seed=3.0):
    """Oyma kaya oda (x -W/2..W/2, y 0..D, z 0..H): 4 duvar + tavan ızgarası gürültülü (içe bakar), ön duvarda kapı boşluğu."""
    bm = bmesh.new()

    def wall(p0, u, v, nu, nv, Lu, Lv, inward, hole=None):
        vs = []
        for j in range(nv + 1):
            row = []
            for i in range(nu + 1):
                p = p0 + u * (Lu * i / nu) + v * (Lv * j / nv)
                edge = 0.0 if (i in (0, nu) or j in (0, nv)) else 1.0
                p = p + inward * (amp * edge * (1.0 + nz(p, 0.9, seed)))
                row.append(bm.verts.new(p))
            vs.append(row)
        for j in range(nv):
            for i in range(nu):
                if hole is not None:
                    uc = Lu * (i + 0.5) / nu; vc = Lv * (j + 0.5) / nv
                    if abs(uc - hole[0]) < hole[1] / 2 and vc < hole[2]:
                        continue
                f = bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
    X0, X1 = -W / 2, W / 2
    n = lambda L: max(3, int(L / 0.55))
    wall(Vector((X0, 0, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), n(W), n(H), W, H, Vector((0, 1, 0)), hole=(W / 2, door[0], door[1]))
    wall(Vector((X0, D, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), n(W), n(H), W, H, Vector((0, -1, 0)))
    wall(Vector((X0, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), n(D), n(H), D, H, Vector((1, 0, 0)))
    wall(Vector((X1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), n(D), n(H), D, H, Vector((-1, 0, 0)))
    walls = bm
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x, c.y - D / 2, 0))) > 0:
            f.normal_flip()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=-0.4)
    ow = K.mesh_obj(root, name + "_walls", bm, m, col=True)
    bm2 = bmesh.new()
    nu, nv = n(W), n(D)
    vs = [[bm2.verts.new((X0 + W * i / nu, D * j / nv, H - (0.0 if i in (0, nu) or j in (0, nv) else amp * (1.2 + nz((i, j, 0), 0.7, seed + 2))))) for i in range(nu + 1)]
          for j in range(nv + 1)]
    for j in range(nv):
        for i in range(nu):
            bm2.faces.new([vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1]])
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    for f in bm2.faces:
        if f.normal.z > 0:
            f.normal_flip()
    bmesh.ops.solidify(bm2, geom=bm2.faces[:], thickness=-0.4)
    oc = K.mesh_obj(root, name + "_ceil", bm2, m, col=True)
    return ow, oc


def cloud(root, name, c, s, m_red, m_white, normal='-Y'):
    """Akatsuki bulutu (kaynak Akatsuki.png): kırmızı dolgu, beyaz kenar; 3 yuvarlak tümsek + uzayan kuyruk. Yüzeye yassı."""
    x, y, z = c
    objs = []
    lobes = [(-0.32, 0.02, 0.34), (0.05, 0.16, 0.42), (0.38, 0.0, 0.32), (0.0, -0.18, 0.36), (0.62, -0.12, 0.2)]
    for k, (dx, dz, r) in enumerate(lobes):
        for lay, (mm, rr, dy) in enumerate(((m_white, r * s + 0.025, 0.0), (m_red, r * s, -0.004))):
            o = K.cyl(root, "%s_%d_%d" % (name, k, lay), (x + dx * s, y + dy, z + dz * s), rr, 0.006, mm, segs=14, axis='Y')
            objs.append(o)
    return objs


def cloak(root, name, top, P, w=1.0, h=1.3):
    """Pelerin (yaka yüksek, siyah) askıda: üst kenar ortası 'top'; önünde 2 bulut. Döndürür nesne listesi."""
    x, y, z = top
    o = A.cloth(root, name, w, h, 4, 5, [P['black']], origin=(x, y, z), thick=0.02)
    col = K.box(root, name + "_collar", (x, y - 0.03, z - 0.12), (0.42, 0.08, 0.28), P['black'])
    objs = [o, col]
    objs += cloud(root, name + "_c1", (x - 0.22, y - 0.026, z - 0.55), 0.24, P['red'], P['white'])
    objs += cloud(root, name + "_c2", (x + 0.2, y - 0.026, z - 0.98), 0.22, P['red'], P['white'])
    for k in range(3):    # içi kırmızı astar kenarı
        objs.append(K.box(root, "%s_ln%d" % (name, k), (x, y + 0.012, z - h + 0.03), (w - 0.05, 0.01, 0.06), P['red']))
    return objs


def kasa_hat(root, name, c, P, r=0.36, strips=True):
    """Hasır kasa şapka: alçak koni + tepe düğmesi; ön yarıda sarkan beyaz şeritler + kenarda çan. Şerit nesneleri ayrı döner."""
    x, y, z = c
    hat = A.lathe(root, name, [(0.0, 0.0), (r, 0.0), (r * 0.98, 0.02), (0.06, 0.2), (0.0, 0.22)], P['straw'], segs=18, center=(x, y, z))
    rings = [K.cyl(root, "%s_rg%d" % (name, k), (x, y, z + 0.05 + k * 0.05), r * (0.75 - 0.2 * k), 0.012, P['straw_d'], segs=18) for k in range(3)]
    st = []
    if strips:
        for k in range(9):
            a = math.radians(200 + k * 16)
            sx, sy = math.cos(a) * r * 0.97, math.sin(a) * r * 0.97
            st.append(K.box(root, "%s_st%d" % (name, k), (x + sx, y + sy, z - 0.22), (0.05, 0.005, 0.44), P['white'], rot=(0, 0, a + math.pi / 2)))
    bell = K.cyl(root, name + "_bell", (x + r * 0.9, y - 0.05, z - 0.05), 0.03, 0.05, P['bell'], segs=10)
    return [hat] + rings, st, bell


def candle(root, name, c, P, h=0.18):
    x, y, z = c
    K.cyl(root, name, (x, y, z + h / 2), 0.03, h, P['candle'], segs=8)
    K.cyl(root, name + "_f", (x, y, z + h + 0.035), 0.012, 0.06, P['flame'], segs=6, r2=0.002)
    K.cyl(root, name + "_d", (x, y, z + 0.005), 0.06, 0.01, P['iron'], segs=10)
