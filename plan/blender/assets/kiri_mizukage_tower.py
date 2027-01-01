"""Mizukage Binası (Kiri K0 -> K3): anime yerleşimi gibi tuğla kaide (önde kemerli kapı tüneli), kaide üstü korkuluklu
meydan, üstünde geniş açık taş tambur (ön yüzde yuvarlak levha içinde 3B 水 kabartması, tambur çevresinde yuvarlak
pencere sırası), tamburun üstünde iki kat kızıl kiremit çatı tacı ve arasında kafes camlı bant.
Kaideye sağ yandan 4 kol x 12 rıht (0,16 m) + 2,4 m sahanlıklı taş merdiven çıkar (K.ramp_col). Alt çatı oluğunun yağmur
borusu meydandaki ızgaraya damlar; kapı kemerinde iki fener sallanır.
Kaynak: köyler/Current_Kirigakure.webp + refs/kiri/Kirigakure.png (kemerli kaide, tambur, yuvarlak pencereler, amblem
levhası, iki kat kızıl-mor çatı + cam bant), _tmp/kref/kiri_ref.jpg (manga: aynı kütle), DUNYA_PLANI §4.1.
Orijin = kapı tüneli ağzı (zemin), cephe -Y.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
from mathutils import Vector, Matrix

NAME = "kiri_mizukage_tower"
K.reset()
root = K.root(NAME)
p = KK.pal()
KK.lantern_mat_paper_glow(p)
an = KK.Anim(root, NAME)
dr = KK.Drips(an, p)
podium = KK._tex_or_flat("M_stone_podium", "M_stone", (0.72, 0.66, 0.68), (0.98, 0.9, 0.93), tile=2.2)
white = KK._tex_or_flat("M_stone_white", "M_plaster_white", (0.90, 0.89, 0.93), (0.95, 0.94, 0.98), tile=3.0)
course = K.mat("M_stone_course", (0.70, 0.70, 0.76))

R12 = 12
STEP_R, STEP_T = 0.16, 0.34
PZ = 4 * R12 * STEP_R                 # kaide yüksekliği 7,68
PX0, PX1, PY0, PY1 = -15.0, 15.0, 0.0, 26.0
AW, AS = 2.6, 3.6                     # kemer yarı açıklık, üzengi kotu
TD = 8.0                              # tünel derinliği
# ---------------- kaide (tünel boşluklu)
K.box(root, "pod_l", ((PX0 - AW) / 2, (PY0 + PY1) / 2, PZ / 2), (-AW - PX0, PY1 - PY0, PZ), podium, col=True)
K.box(root, "pod_r", ((PX1 + AW) / 2, (PY0 + PY1) / 2, PZ / 2), (PX1 - AW, PY1 - PY0, PZ), podium, col=True)
K.box(root, "pod_c", (0, (TD + PY1) / 2, PZ / 2), (2 * AW, PY1 - TD, PZ), podium, col=True)
arch = [(-AW, AS)] + [(AW * math.cos(math.pi - math.pi * i / 16), AS + AW * math.sin(math.pi - math.pi * i / 16)) for i in range(1, 16)] + [(AW, AS), (AW, PZ), (-AW, PZ)]
PH.front_prism(root, "pod_arch", arch, PY0, TD, podium, col=True)
# kemer taşları (voussoir) + tünel sonundaki büyük kapı
vs = []
for i in range(13):
    a = math.pi - math.pi * (i + 0.5) / 13
    c = (AW + 0.35) * Vector((math.cos(a), 0, math.sin(a))) + Vector((0, -0.12, AS))
    vs.append(K.box(root, "vou%d" % i, c, (0.62, 0.3, 0.7), p["stone"], rot=(0, -(a - math.pi / 2), 0)))
for s in (-1, 1):
    for j in range(4):
        vs.append(K.box(root, "jamb%d_%d" % (s, j), (s * (AW + 0.35), -0.12, 0.45 + j * 0.9), (0.7, 0.3, 0.86), p["stone"]))
KK.merge(root, "arch_stones", vs)
gate = []
for s in (-1, 1):
    gate.append(K.box(root, "gate%d" % s, (s * AW / 2, TD - 0.15, AS / 2 + 0.6), (AW - 0.05, 0.2, AS + 1.2), p["wood"]))
    for j in range(4):
        gate.append(K.box(root, "gstrap%d_%d" % (s, j), (s * AW / 2, TD - 0.27, 0.6 + j * 1.2), (AW - 0.2, 0.05, 0.12), p["iron"]))
KK.merge(root, "gate", gate)
K.box(root, "gate_wall", (0, TD + 0.05, PZ / 2 + AS / 2), (2 * AW, 0.1, PZ - AS), podium)
K.box(root, "tunnel_floor", (0, TD / 2, 0.03), (2 * AW, TD, 0.06), p["stone_dk"], col=True)
# kaide kat çizgisi + üst korniş + korkuluk duvarı (meydan)
K.box(root, "pod_cornice", (0, (PY0 + PY1) / 2, PZ - 0.1), (PX1 - PX0 + 0.4, PY1 - PY0 + 0.4, 0.3), p["stone"])
K.box(root, "pod_base", (0, (PY0 + PY1) / 2, 0.3), (PX1 - PX0 + 0.3, PY1 - PY0 + 0.3, 0.6), p["stone_dk"], col=True)
par = []
for nm, c, sz in (("f1", ((PX0 - AW - 0.6) / 2 - 0.0, PY0 + 0.15, PZ + 0.55), (-AW - 0.6 - PX0, 0.3, 1.1)),
                  ("f2", ((PX1 + AW + 0.6) / 2, PY0 + 0.15, PZ + 0.55), (PX1 - AW - 0.6, 0.3, 1.1)),
                  ("fc", (0, PY0 + 0.15, PZ + 0.55), (2 * AW + 1.2, 0.3, 1.1)),
                  ("b", (0, PY1 - 0.15, PZ + 0.55), (PX1 - PX0, 0.3, 1.1)),
                  ("l", (PX0 + 0.15, (PY0 + PY1) / 2, PZ + 0.55), (0.3, PY1 - PY0, 1.1))):
    K.box(root, "ppar_" + nm, c, sz, podium, col=True)
    K.box(root, "pcap_" + nm, (c[0], c[1], PZ + 1.14), (sz[0] + 0.1, sz[1] + 0.1, 0.08), p["stone"])
# sağ kenar korkuluğu merdiven sahanlığına açık (y 22..26 boşluk)
K.box(root, "ppar_r", (PX1 - 0.15, (PY0 + 21.4) / 2, PZ + 0.55), (0.3, 21.4, 1.1), podium, col=True)
K.box(root, "pcap_r", (PX1 - 0.15, (PY0 + 21.4) / 2, PZ + 1.14), (0.4, 21.5, 0.08), p["stone"])
# ---------------- kaide merdiveni (sağ yan, +Y'de çıkar): 4 kol x 12 rıht + 2,4 m sahanlık
SX0, SX1 = PX1 + 0.1, PX1 + 2.3
y = 0.5; z = 0.0
for f in range(4):
    e, z2, y2 = KK.stair_run(root, "st%d" % f, SX0, SX1, y, z, R12, p, R=STEP_R, T=STEP_T, mat=p["stone"])
    y, z = y2, z2
    ly = 2.4 if f < 3 else 26.0 - y
    K.box(root, "land%d" % f, ((SX0 + SX1) / 2, y + ly / 2, z / 2 - 0.0), (SX1 - SX0, ly, z), p["stone"], col=True)
    y += ly
rail_pts = [(SX1 - 0.1, 0.5, 0.0)]
yy, zz = 0.5, 0.0
for f in range(4):
    yy += R12 * STEP_T; zz += R12 * STEP_R
    rail_pts.append((SX1 - 0.1, yy, zz))
    if f < 3:
        yy += 2.4; rail_pts.append((SX1 - 0.1, yy, zz))
rail_pts.append((SX1 - 0.1, 26.0, zz))
PH.rail(root, "st_rail", rail_pts, p["iron"], h=1.1, spacing=1.5, col=False)
PH.rail_col(root, "st_railc", rail_pts, h=1.1)
# ---------------- tambur
CX, CY, CR = 0.0, 13.5, 10.5
DZ0, DZ1 = PZ, PZ + 8.8
KK.drum(root, "drum", CX, CY, CR, DZ0, DZ1, white, segs=48)
KK.ring(root, "drum_base", CX, CY, CR - 0.1, CR + 0.25, DZ0, DZ0 + 0.6, p["stone"], segs=48, col=True)
crs = [KK.ring(root, "crs%d" % i, CX, CY, CR - 0.02, CR + 0.03, DZ0 + 0.6 + 0.55 * i, DZ0 + 0.64 + 0.55 * i, course, segs=48) for i in range(1, 15)]
KK.merge(root, "courses", crs)
# yuvarlak pencereler
rw = []
for k in range(18):
    a = -math.pi / 2 + 2 * math.pi * (k + 0.5) / 18
    if abs(a + math.pi / 2) < 0.4:
        continue
    d = Vector((math.cos(a), math.sin(a), 0))
    c = Vector((CX, CY, DZ0 + 3.2)) + d * (CR - 0.02)
    o = K.cyl(root, "rwin%d" % k, (0, 0, 0), 0.42, 0.2, p["glass"], segs=12, axis='Y')
    o.location = c; o.rotation_euler = (0, 0, a - math.pi / 2); rw.append(o)
    o2 = K.cyl(root, "rwinr%d" % k, (0, 0, 0), 0.58, 0.12, p["stone"], segs=12, axis='Y', cap=False)
    o2.location = c + d * 0.08; o2.rotation_euler = (0, 0, a - math.pi / 2); rw.append(o2)
KK.merge(root, "round_windows", rw)
# kapı
KK.door(root, "door", CX, CY - CR, DZ0, 0.0, p, w=2.2, h=3.0)
# 水 kabartma levhası (ön yüz)
EZ = DZ0 + 5.9
fy = CY - CR - 0.05
em = [K.cyl(root, "emb_disc", (0, fy - 0.12, EZ), 1.7, 0.28, white, segs=32, axis='Y'),
      K.cyl(root, "emb_rim", (0, fy - 0.2, EZ), 1.85, 0.22, p["stone_dk"], segs=32, axis='Y', cap=False)]
ky = fy - 0.42
def stroke(nm, a, b, w=0.24):
    a = Vector((a[0], ky, EZ + a[1])); b = Vector((b[0], ky, EZ + b[1]))
    d = b - a
    o = K.box(root, nm, (a + b) / 2, (w, 0.22, d.length + w * 0.6), p["roof_red"], rot=(0, math.atan2(d.x, d.z), 0))
    em.append(o)
stroke("k_v", (0.0, 1.15), (0.0, -1.0))           # orta dik çizgi
stroke("k_hook", (0.0, -1.0), (-0.32, -0.78), 0.2)  # alt kanca
stroke("k_lh", (-1.0, 0.45), (-0.25, 0.45))        # sol yatay
stroke("k_ld", (-0.3, 0.45), (-1.05, -0.65))       # sol aşağı çapraz
stroke("k_ru", (0.95, 0.75), (0.2, 0.15), 0.22)    # sağ üst kısa çapraz
stroke("k_rd", (0.2, 0.15), (1.05, -0.9))          # sağ uzun aşağı çapraz
KK.merge(root, "emblem", em)
# ---------------- çatı tacı: alt kızıl halka, cam bant, üst kızıl halka
RZ = DZ1
low = A.lathe(root, "roof_low", [(CR + 2.3, RZ - 0.35), (CR + 2.4, RZ - 0.05), (CR - 1.0, RZ + 1.85), (CR - 1.3, RZ + 1.85)], p["roof_red"], segs=48, center=(CX, CY, 0), cap=False, smooth=False)
low.name = "roof_low-col"
KK.ring(root, "roof_low_lip", CX, CY, CR + 2.3, CR + 2.45, RZ - 0.5, RZ - 0.1, p["stone_dk"], segs=48)
GR, GZ0, GZ1 = CR - 1.3, RZ + 1.85, RZ + 4.6
KK.drum(root, "glass_core", CX, CY, GR - 0.25, GZ0, GZ1, p["glass_lt"], segs=48)
mul = []
for k in range(40):
    a = 2 * math.pi * k / 40
    c = Vector((CX + GR * math.cos(a), CY + GR * math.sin(a), (GZ0 + GZ1) / 2))
    mul.append(K.box(root, "mul%d" % k, c, (0.16, 0.22, GZ1 - GZ0), p["iron"], rot=(0, 0, a)))
for z in (GZ0 + 0.1, (GZ0 + GZ1) / 2, GZ1 - 0.1):
    mul.append(KK.ring(root, "mulr%d" % int(z * 10), CX, CY, GR - 0.12, GR + 0.1, z - 0.08, z + 0.08, p["iron"], segs=48))
KK.merge(root, "mullions", mul)
up = A.lathe(root, "roof_up", [(GR + 1.9, GZ1 - 0.3), (GR + 2.0, GZ1 - 0.0), (GR - 1.2, GZ1 + 1.7), (GR - 1.4, GZ1 + 1.7)], p["roof_red"], segs=48, center=(CX, CY, 0), cap=False, smooth=False)
up.name = "roof_up-col"
KK.ring(root, "roof_up_lip", CX, CY, GR + 1.9, GR + 2.05, GZ1 - 0.45, GZ1 - 0.05, p["stone_dk"], segs=48)
TZ = GZ1 + 1.7
KK.disc(root, "roof_top", CX, CY, TZ + 0.05, GR - 1.2, 0.3, p["concrete"], segs=48, col=True)
KK.ring(root, "roof_top_par", CX, CY, GR - 1.5, GR - 1.2, TZ, TZ + 0.9, p["roof_red"], segs=48, col=True)
# ---------------- yağmur borusu (alt çatı oluğundan meydana) + fenerler
ga = math.radians(-35)
gx, gy = CX + (CR + 0.35) * math.cos(ga), CY + (CR + 0.35) * math.sin(ga)
KK.ring(root, "gutter", CX, CY, CR + 2.3, CR + 2.5, RZ - 0.62, RZ - 0.42, p["iron"], segs=48)
ox, oy = CX + (CR + 2.4) * math.cos(ga), CY + (CR + 2.4) * math.sin(ga)
rain = [(ox, oy, RZ - 0.6), (ox, oy, RZ - 1.2), (gx, gy, RZ - 1.8), (gx, gy, DZ0 + 0.85), (gx + 0.35 * math.cos(ga), gy + 0.35 * math.sin(ga), DZ0 + 0.6)]
KK.elbow_pipe(root, "pipe_rain", rain, 0.1, p, bend=0.3)
for z in (DZ0 + 2.5, DZ0 + 5.5):
    KK.wall_bracket(root, "pr_br%d" % int(z), (CX + CR * math.cos(ga), CY + CR * math.sin(ga), z), (math.cos(ga), math.sin(ga), 0), 0.1, p)
mx, my = gx + 0.45 * math.cos(ga), gy + 0.45 * math.sin(ga)
K.box(root, "grate", (mx, my, DZ0 + 0.02), (0.5, 0.5, 0.04), p["iron"])
dr.add((mx, my, DZ0 + 0.52), DZ0 + 0.04, n=2, k=3)
for s in (-1, 1):
    hook = PH.bracket(root, "lbr%d" % s, (s * (AW + 0.75), -0.27, AS + 1.5), (0, -1, 0), p["iron"], reach=0.55)
    KK.hang_lantern(an, root, "lant%d" % s, hook, p, r=0.24, h=0.6, phase=0.5 + s)
# ---------------- yosun (kaide dibi + tambur dibi)
KK.moss_strip(root, "moss_f1", (PX0, -0.2), (-AW - 0.7, -0.2), (0, -1, 0), 0.0, 1.6, 3, p["moss"], n=24)
KK.moss_strip(root, "moss_f2", (AW + 0.7, -0.2), (PX1, -0.2), (0, -1, 0), 0.0, 1.4, 6, p["moss_dk"], n=24)
KK.moss_strip(root, "moss_l", (PX0 - 0.2, 0), (PX0 - 0.2, PY1), (-1, 0, 0), 0.0, 2.0, 9, p["moss"], n=24)
KK.moss_skirt(root, "moss_d", CX, CY, CR + 0.25, DZ0, 0.8, 4, p["moss_dk"], segs=48)

an.build()
KK.finish(root, NAME, an, view=(8, 6), zoom=0.33, aim=(0, 2, 9.5))
