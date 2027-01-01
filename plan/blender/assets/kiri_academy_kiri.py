"""Kirigakure Akademisi: dört kanatlı avlulu taş bina (24 x 24 m, 2 kat), ön kanatta kemerli geçit avluya açılır.
Avlu çevresinde mavi direkli revak (anime akademisi iç mekânındaki mavi direkler), avlu taş döşemesinde ve duvarlarda
kılıç izleri (sınav avlusu kanonu: zemine kazınmış keskin uçlu kesik yarıklar, yarılmış taş, çentikli talim kazığı).
Damlar düz, yeşil kiremit harpuşta, köşelerde çatı bahçesi. Ön cephede iki asılı bez sancak (dalgalanır), geçitte
fenerler; avlu köşesinde yağmur borusu ızgaraya damlar.
Kaynak: refs/kiri/Kirigakure_Academy.png (tuğla duvar, mavi direkler, mavi zemin), köyler/Current_Kirigakure.webp
(taş örgü, kemer, kiremit taç, çatı yeşilliği), DUNYA_PLANI §4.3 (avlulu taş bina, avluda kılıç izleri).
Orijin = ön geçit ağzı (zemin), cephe -Y.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector, Matrix

NAME = "kiri_academy_kiri"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
dr = KK.Drips(an, p)
rnd = random.Random(8)
m_blue = K.mat("M_paint_blue", (0.22, 0.38, 0.68), rough=0.6)
m_scar = K.mat("M_stone_scar", (0.16, 0.17, 0.19), rough=0.9)
m_scar_lt = K.mat("M_stone_scar_light", (0.78, 0.80, 0.82), rough=0.9)
pave = KK._tex_or_flat("M_paving", "ground_paving", (0.55, 0.58, 0.60), (0.85, 0.9, 0.95), tile=3.0)

HW = 12.0                  # dış yarı genişlik
D = 5.0                    # kanat derinliği
H = 6.6
Y0, Y1 = 0.0, 24.0
AW, AS = 2.2, 2.6
CX0, CX1, CY0, CY1 = -HW + D, HW - D, Y0 + D, Y1 - D      # avlu
# ---------------- kanatlar
K.box(root, "w_back", (0, Y1 - D / 2, H / 2), (2 * HW, D, H), p["brick"], col=True)
K.box(root, "w_left", (-HW + D / 2, (Y0 + Y1) / 2, H / 2), (D, Y1 - Y0 - 2 * D + 0.02, H), p["brick"], col=True)
K.box(root, "w_right", (HW - D / 2, (Y0 + Y1) / 2, H / 2), (D, Y1 - Y0 - 2 * D + 0.02, H), p["brick"], col=True)
K.box(root, "w_front_l", ((-HW - AW) / 2, Y0 + D / 2, H / 2), (HW - AW, D, H), p["brick"], col=True)
K.box(root, "w_front_r", ((HW + AW) / 2, Y0 + D / 2, H / 2), (HW - AW, D, H), p["brick"], col=True)
arch = [(-AW, AS)] + [(AW * math.cos(math.pi - math.pi * i / 14), AS + AW * math.sin(math.pi - math.pi * i / 14)) for i in range(1, 14)] + [(AW, AS), (AW, H), (-AW, H)]
PH.front_prism(root, "w_front_arch", arch, Y0, Y0 + D, p["brick"], col=True)
K.box(root, "gate_floor", (0, Y0 + D / 2, 0.03), (2 * AW, D, 0.06), pave, col=True)
vs = []
for i in range(11):
    a = math.pi - math.pi * (i + 0.5) / 11
    c = Vector((math.cos(a), 0, math.sin(a))) * (AW + 0.3) + Vector((0, -0.1, AS))
    vs.append(K.box(root, "vou%d" % i, c, (0.55, 0.26, 0.6), p["stone_dk"], rot=(0, math.pi / 2 - a, 0)))
KK.merge(root, "arch_stones", vs)
# kat bandı, kaide, parapet + kiremit harpuşta (dış çevre)
for nm, c, sz in (("f", (0, Y0 + 0.1, 0.25), (2 * HW + 0.2, 0.4, 0.5)), ("b", (0, Y1 - 0.1, 0.25), (2 * HW + 0.2, 0.4, 0.5)),
                  ("l", (-HW + 0.1, (Y0 + Y1) / 2, 0.25), (0.4, Y1 - Y0 + 0.2, 0.5)), ("r", (HW - 0.1, (Y0 + Y1) / 2, 0.25), (0.4, Y1 - Y0 + 0.2, 0.5))):
    if nm == "f":
        for sx in (-1, 1):
            K.box(root, "plinth_f%d" % sx, (sx * (HW + AW) / 2, Y0 + 0.1, 0.25), (HW - AW + 0.1, 0.4, 0.5), p["stone_dk"])
        continue
    K.box(root, "plinth_" + nm, c, sz, p["stone_dk"])
for nm, c, sz in (("f", (0, Y0, 3.3), (2 * HW + 0.16, 0.2, 0.2)), ("b", (0, Y1, 3.3), (2 * HW + 0.16, 0.2, 0.2)),
                  ("l", (-HW, (Y0 + Y1) / 2, 3.3), (0.2, Y1 - Y0 + 0.16, 0.2)), ("r", (HW, (Y0 + Y1) / 2, 3.3), (0.2, Y1 - Y0 + 0.16, 0.2))):
    K.box(root, "band_" + nm, c, sz, p["stone"])
for nm, c, sz in (("f", (0, Y0 + 0.15, H + 0.35), (2 * HW, 0.3, 0.7)), ("b", (0, Y1 - 0.15, H + 0.35), (2 * HW, 0.3, 0.7)),
                  ("l", (-HW + 0.15, (Y0 + Y1) / 2, H + 0.35), (0.3, Y1 - Y0, 0.7)), ("r", (HW - 0.15, (Y0 + Y1) / 2, H + 0.35), (0.3, Y1 - Y0, 0.7))):
    K.box(root, "par_" + nm, c, sz, p["stone"], col=True)
    K.box(root, "cope_" + nm, (c[0], c[1], H + 0.76), (sz[0] + 0.24, sz[1] + 0.24, 0.12), p["roof"])
# avlu tarafı alçak parapet (iç kenar)
for nm, c, sz in (("fi", (0, CY0 - 0.15, H + 0.3), (2 * HW - 2 * D, 0.3, 0.6)), ("bi", (0, CY1 + 0.15, H + 0.3), (2 * HW - 2 * D, 0.3, 0.6)),
                  ("li", (CX0 - 0.15, (CY0 + CY1) / 2, H + 0.3), (0.3, CY1 - CY0, 0.6)), ("ri", (CX1 + 0.15, (CY0 + CY1) / 2, H + 0.3), (0.3, CY1 - CY0, 0.6))):
    K.box(root, "par_" + nm, c, sz, p["stone"], col=True)
    K.box(root, "cope_" + nm, (c[0], c[1], H + 0.66), (sz[0] + 0.2, sz[1] + 0.2, 0.1), p["roof"])
for i, (x, y) in enumerate(((-HW + 2.5, Y1 - 2.5), (HW - 2.5, Y1 - 2.5), (-HW + 2.5, Y0 + 2.5))):
    KK.bushes(root, "garden%d" % i, x, y, H, 1.3, 5, 40 + i, p, size=(0.8, 1.3))
# pencereler (dış cepheler) + avlu cepheleri
KK.box_windows(root, "win_f", 'X', Y0, -1, (-9.5, -6.5, -4.0, 4.0, 6.5, 9.5), (1.7, 4.9), 1.2, 1.0, p)
KK.box_windows(root, "win_b", 'X', Y1, 1, [-9.5 + 2.7 * i for i in range(8)], (1.7, 4.9), 1.2, 1.0, p)
KK.box_windows(root, "win_l", 'Y', -HW, -1, [2.5 + 2.7 * i for i in range(8)], (1.7, 4.9), 1.2, 1.0, p)
KK.box_windows(root, "win_r", 'Y', HW, 1, [2.5 + 2.7 * i for i in range(8)], (1.7, 4.9), 1.2, 1.0, p)
KK.box_windows(root, "win_ib", 'X', CY1, -1, (-4.5, -1.5, 1.5, 4.5), (4.9,), 1.2, 1.0, p)
KK.box_windows(root, "win_il", 'Y', CX0, 1, (8.0, 12.0, 16.0), (4.9,), 1.2, 1.0, p)
KK.box_windows(root, "win_ir", 'Y', CX1, -1, (8.0, 12.0, 16.0), (4.9,), 1.2, 1.0, p)
KK.door(root, "door_b", 0.0, CY1, 0.0, math.pi, p, w=1.6, h=2.6)
KK.door(root, "door_l", CX0, 12.0, 0.0, -math.pi / 2, p, w=1.2)
KK.door(root, "door_r", CX1, 12.0, 0.0, math.pi / 2, p, w=1.2)
# ---------------- avlu: taş döşeme + revak (mavi direkler)
K.box(root, "court", (0, (CY0 + CY1) / 2, 0.04), (CX1 - CX0, CY1 - CY0, 0.08), pave, col=True)
GD = 2.0
gal = []
for nm, pts, axis in (("b", [(x, CY1 - GD) for x in [CX0 + GD + 2.2 * i for i in range(4)]], 'X'),
                      ("l", [(CX0 + GD, y) for y in [CY0 + GD + 2.2 * i for i in range(4)]], 'Y'),
                      ("r", [(CX1 - GD, y) for y in [CY0 + GD + 2.2 * i for i in range(4)]], 'Y')):
    for i, (x, y) in enumerate(pts):
        K.cyl(root, "pil_%s%d" % (nm, i), (x, y, 1.6), 0.2, 3.2, m_blue, segs=10, col=True)
        gal.append(K.cyl(root, "pilb_%s%d" % (nm, i), (x, y, 0.12), 0.3, 0.24, p["stone_dk"], segs=10))
        gal.append(K.box(root, "pilc_%s%d" % (nm, i), (x, y, 3.15), (0.5, 0.5, 0.15), p["stone_dk"]))
KK.merge(root, "pillar_bits", gal)
K.box(root, "gal_b", (0, CY1 - GD / 2, 3.35), (CX1 - CX0, GD + 0.2, 0.3), p["stone"], col=True)
K.box(root, "gal_l", (CX0 + GD / 2, (CY0 + CY1 - GD) / 2, 3.35), (GD + 0.2, CY1 - CY0 - GD, 0.3), p["stone"], col=True)
K.box(root, "gal_r", (CX1 - GD / 2, (CY0 + CY1 - GD) / 2, 3.35), (GD + 0.2, CY1 - CY0 - GD, 0.3), p["stone"], col=True)
K.box(root, "gal_edge_b", (0, CY1 - GD - 0.05, 3.25), (CX1 - CX0 - 2 * GD, 0.12, 0.5), m_blue)
# ---------------- kılıç izleri
def slash(nm, c, L, w, yaw, mat, z=0.085, depth=0.02):
    bm = bmesh.new()
    prof = [(0, L / 2), (w / 2, L * 0.1), (w / 2.6, -L * 0.25), (0, -L / 2), (-w / 2.6, -L * 0.25), (-w / 2, L * 0.1)]
    vb = [bm.verts.new((x, y, -depth)) for x, y in prof]; vt = [bm.verts.new((x, y, 0.004)) for x, y in prof]
    bm.faces.new(vt); bm.faces.new(vb[::-1])
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(yaw, 3, 'Z'), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((c[0], c[1], z)), verts=bm.verts)
    return K.mesh_obj(root, nm, bm, mat)
sc = []
# zeminde: üçlü pençe kesiği, çapraz X, uzun yay kesik, kısa çentikler
for k, (x, y, yaw) in enumerate(((-1.5, 10.0, 0.6), (-1.1, 10.3, 0.6), (-0.7, 10.6, 0.6))):
    sc.append(slash("s_claw%d" % k, (x, y), 3.2, 0.14, yaw, m_scar))
sc.append(slash("s_x1", (2.6, 13.5), 4.0, 0.16, 0.8, m_scar))
sc.append(slash("s_x2", (2.6, 13.5), 3.6, 0.14, -0.75, m_scar))
for k in range(7):
    a = -0.9 + k * 0.28
    sc.append(slash("s_arc%d" % k, (math.cos(a) * 4.2, 9.5 + math.sin(a) * 4.2 + 3.5), 0.75, 0.1, a + math.pi / 2 + 0.05, m_scar))
for k in range(9):
    sc.append(slash("s_nick%d" % k, (rnd.uniform(CX0 + 3, CX1 - 3), rnd.uniform(CY0 + 1.5, CY1 - 4)), rnd.uniform(0.5, 1.2), 0.07, rnd.uniform(0, 3.14), m_scar))
# yarılmış taş (avlu ortası): iki yarım blok + iç açık yüz
for s in (-1, 1):
    sc.append(K.box(root, "split%d" % s, (-3.0 + s * 0.38, 15.5, 0.38), (0.7, 0.9, 0.6), p["stone"], rot=(0, s * 0.18, 0)))
    sc.append(K.box(root, "split_in%d" % s, (-3.0 + s * 0.06, 15.5, 0.4), (0.02, 0.86, 0.56), m_scar_lt, rot=(0, s * 0.18, 0)))
# duvarlarda kesik izleri (avlu arka duvarı, sol duvar)
for k, (x, z, yaw) in enumerate(((-3.5, 1.8, 0.5), (-3.1, 1.6, 0.5), (3.8, 2.2, -0.9), (3.0, 1.2, 2.4))):
    o = slash("s_wall%d" % k, (0, 0), 2.0, 0.12, 0.0, m_scar, z=0.0)
    o.rotation_euler = (math.pi / 2, yaw, 0); o.location = (x, CY1 - 0.005, z)
    sc.append(o)
for k, (y, z, yaw) in enumerate(((7.0, 1.9, 0.7), (15.0, 2.4, -0.4))):
    o = slash("s_lwall%d" % k, (0, 0), 1.8, 0.12, 0.0, m_scar, z=0.0)
    o.rotation_euler = (math.pi / 2, yaw, math.pi / 2); o.location = (CX0 + 0.005, y, z)
    sc.append(o)
KK.merge(root, "sword_marks", sc)
# çentikli talim kazığı
K.cyl(root, "post", (3.2, 9.0, 0.9), 0.16, 1.8, p["wood"], segs=10, col=True)
nk = [slash("post_nick%d" % k, (0, 0), 0.3, 0.05, 0, m_scar, z=0) for k in range(5)]
for k, o in enumerate(nk):
    a = k * 1.3
    o.rotation_euler = (math.pi / 2, 0.4 * (k % 2) - 0.2, a + math.pi / 2)
    o.location = (3.2 + 0.161 * math.cos(a), 9.0 + 0.161 * math.sin(a), 0.6 + k * 0.22)
KK.merge(root, "post_nicks", nk)
# ---------------- sancaklar (ön cephe, demir kollardan asılı) + fenerler + yağmur borusu
for i, x in enumerate((-4.6, 4.6)):
    bar0 = Vector((x - 0.6, Y0 - 0.35, 5.9)); bar1 = Vector((x + 0.6, Y0 - 0.35, 5.9))
    PH.pipe(root, "bbar%d" % i, bar0 - Vector((0.1, 0, 0)), bar1 + Vector((0.1, 0, 0)), 0.03, p["iron"], segs=6)
    for s in (-1, 1):
        PH.beam(root, "bbr%d_%d" % (i, s), Vector((x + s * 0.6, Y0, 5.9)), Vector((x + s * 0.6, Y0 - 0.38, 5.9)), 0.04, 0.04, p["iron"])
    cl = A.cloth(root, "banner%d" % i, 1.1, 2.6, 5, 10, [m_blue, p["cloth_w"]], origin=(x, Y0 - 0.35, 5.87), thick=0.01,
                 mat_fn=lambda u, v: 1 if (0.06 < v < 0.1 or 0.9 < v < 0.94 or 0.4 < v < 0.6 and 0.3 < u < 0.7) else 0)
    an.sheet("bn%d" % i, cl, (x - 0.55, Y0 - 0.35, 5.87), (x + 0.55, Y0 - 0.35, 5.87), 2.6, cols=2, nseg=4, amp=5.0, k=1, lag=0.6)
for s in (-1, 1):
    hook = PH.bracket(root, "lbr%d" % s, (s * (AW + 0.8), Y0, AS + 1.2), (0, -1, 0), p["iron"], reach=0.5)
    KK.hang_lantern(an, root, "lant%d" % s, hook, p, phase=0.4 + s)
gx, gy = CX1 - 0.25, CY1 - 0.25
rain = [(gx, gy, H + 0.2), (gx, gy, 0.75), (gx - 0.3, gy - 0.3, 0.55)]
KK.elbow_pipe(root, "pipe_rain", rain, 0.09, p, bend=0.25)
K.box(root, "grate", (gx - 0.4, gy - 0.4, 0.09), (0.5, 0.5, 0.03), p["iron"])
dr.add((gx - 0.4, gy - 0.4, 0.48), 0.1, n=2, k=3)
# yosun
KK.moss_strip(root, "moss_f", (-HW, Y0 - 0.12), (-AW - 0.6, Y0 - 0.12), (0, -1, 0), 0.0, 1.2, 2, p["moss"], n=16)
KK.moss_strip(root, "moss_f2", (AW + 0.6, Y0 - 0.12), (HW, Y0 - 0.12), (0, -1, 0), 0.0, 1.0, 5, p["moss_dk"], n=16)
KK.moss_strip(root, "moss_l", (-HW - 0.12, Y0), (-HW - 0.12, Y1), (-1, 0, 0), 0.0, 1.4, 8, p["moss"], n=20)

an.build()
KK.finish(root, NAME, an, view=(15, 48), zoom=0.42, aim=(0, 12.5, 0.5))
