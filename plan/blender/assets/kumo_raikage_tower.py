"""Kumo Raikage binası (K3): en yüksek iğnenin tepesini saran dev soğan gövde.
Kaynak birebir (refs/kumo/Kumogakure.png, kumogakure_koyler.png, Raikages_Office_Outside.png, kumo_tower.jpg,
Kumo_Infinite_Tsukuyomi.png): mavi, dikey nervürlü soğan gövde (en geniş yeri üst üçte birde), sarı bantlar, iki ızgara
pencere kuşağı (açık yeşil-beyaz çerçeve), altta geri çekilmiş cam ofis kuşağı + kalın sarı korkuluk bandı + sarı
dikmeler, önde sarı kemerli mavi at nalı çerçevede beyaz diskte 雷 (gerçek 3B kabartma), amblemin iki yanında asılı
beyaz flamalar (salınır); ofis kuşağının altı mavi nervürlü huni gibi daralıp kaya iğnesine oturur. Tepede düz çatı
bahçesi (4 hareketli ağaç (doğa ajanının glb'leri) + aralarında yuvarlak çalı kütleleri), ortasından kaya zirvesi yükselir, zirveden dört ayaklı anten
kulesi + gözlem kapsülü + sivri uç.
NOT: görev metni "beyaz kubbe" diyordu; tüm anime kaynaklarında bina mavi-sarı soğan gövde -> kaynak uygulandı.
Ölçek: genel görünümde 1 px ~ 0,1 m (gövde 48,5 m, en geniş çap 45 m); ofis kuşağı 4 m (insan ölçeği).
Yürünür: ofis balkonu (z 3,3; bağlantı conn_bridge, +X yönünde korkuluk açıklığı), çatı bahçesi (z 49,2; köşkten iç
merdiven), gövde kendi şekliyle katı (tırmanılır). Orijin = gövde ucu (iğne tepesi), z=0.
"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import big_kit as BK
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _kumo_kit as U
from mathutils import Vector

NAME = "kumo_raikage_tower"
N_TREES = int(os.environ.get("RK_TREES", "4"))
K.reset()
root = K.root(NAME)
p = U.pal()
an = KK.Anim(root, NAME)
G = BK.Geo(root)
SEG = 56

# ---------------- iğne (gövdenin altı) + zirve
U.crag(root, "needle_top", U.blob_outline(0, 0, 6.2, 6.2, 28, seed=2, amp=0.12), 1.5, -24.0, 2, p, taper=2.1, levels=9, jag=1.2)
peak, pc, ptop = U.kneedle(root, "peak", 69.0, 10.5, 1.2, 17, p, segs=32, layer=(2.0, 4.0), bottom=46.0, top_flat=0.0,
                           cracks=8, crack_depth=0.08, apex=2.0)
print("PEAK_TOP", ptop)

# ---------------- gövde profili
UNDER = [(5.5, 0.0), (7.6, 1.0), (9.6, 2.2), (11.3, 3.1)]                     # ofis altı huni
OFF_Z0, OFF_Z1, OFF_R = 3.3, 7.3, 9.0                                         # cam ofis kuşağı
UPPER = [(10.2, 7.4), (12.8, 10.0), (15.2, 14.0), (18.2, 20.0), (20.6, 26.0), (22.3, 33.0), (22.6, 40.0), (21.8, 44.0),
         (20.6, 47.0), (20.3, 48.4)]
ROOF = 49.2
def r_at(z):
    pts = UPPER
    for (r0, z0), (r1, z1) in zip(pts[:-1], pts[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return pts[-1][0]

# huni
G.lathe(p["shell"], 0, 0, [(0, 0.0)] + UNDER + [(11.3, 3.3), (0, 3.3)], segs=SEG, col=True)
# balkon döşemesi (ofis önü, yürünür)
G.lathe(p["pave"], 0, 0, [(OFF_R - 0.2, 3.1), (11.1, 3.1), (11.1, 3.3), (OFF_R - 0.2, 3.3)], segs=SEG, col=True)
# cam ofis duvarı + iç tavan / döşeme kütlesi
G.lathe(p["glass_k"], 0, 0, [(0, OFF_Z0), (OFF_R, OFF_Z0), (OFF_R, OFF_Z1), (0, OFF_Z1)], segs=SEG, col=True)
# üst gövde
G.lathe(p["shell"], 0, 0, [(0, 7.4)] + [(11.4, 7.4), (11.4, 7.7)] + UPPER[1:] + [(20.9, 48.4), (20.9, ROOF), (0, ROOF)], segs=SEG, col=True)
# saçak altı (ofis tavanı) koyu
G.lathe(p["shell_rib"], 0, 0, [(OFF_R, 7.25), (11.35, 7.25), (11.35, 7.42), (OFF_R, 7.42)], segs=SEG)

# ---------------- sarı bantlar
def gold_ring(z0, z1, extra=0.12, rr=None):
    r = rr if rr is not None else r_at((z0 + z1) / 2)
    G.lathe(p["gold"], 0, 0, [(r - 0.1, z0), (r + extra, z0), (r + extra, z1), (r - 0.1, z1)], segs=SEG)
for z0, z1 in ((12.0, 12.4), (15.6, 16.0), (18.0, 18.4), (21.9, 22.3), (32.6, 33.4)):
    gold_ring(z0, z1)
G.lathe(p["gold"], 0, 0, [(20.2, 48.2), (21.05, 48.2), (21.05, 49.9), (20.5, 49.9), (20.5, ROOF)], segs=SEG, col=True)   # çatı ağzı parapeti
gold_ring(7.6, 7.9, extra=0.15, rr=11.4)

# ---------------- ızgara pencere kuşakları (Tsukuyomi görüntüsü)
def grid_band(z0, z1, nv, rows):
    r0 = r_at(z0); r1 = r_at(z1)
    G.lathe(p["glass_k"], 0, 0, [(r0 - 0.05, z0), (r0 + 0.04, z0), (r1 + 0.04, z1), (r1 - 0.05, z1)], segs=SEG)
    for k in range(rows + 1):
        z = z0 + (z1 - z0) * k / rows
        r = r_at(z)
        G.lathe(p["frame_lt"], 0, 0, [(r, z - 0.07), (r + 0.12, z - 0.07), (r + 0.12, z + 0.07), (r, z + 0.07)], segs=40)
    for i in range(nv):
        a = 2 * math.pi * i / nv
        d0 = Vector((math.cos(a), math.sin(a), 0))
        G.seg_box(p["frame_lt"], d0 * (r0 + 0.08) + Vector((0, 0, z0)), d0 * (r1 + 0.08) + Vector((0, 0, z1)), 0.12, 0.1,
                  up=d0)
grid_band(12.5, 15.4, 48, 3)
grid_band(18.5, 21.7, 60, 3)

# ---------------- dikey nervürler (gövde + huni), pencere kuşakları ve bantlar atlanır
NR = 48
SKIP = [(11.9, 16.1), (17.9, 22.4), (32.5, 33.5)]
prof_pts = [(r, z) for r, z in UPPER]
for i in range(NR):
    a = 2 * math.pi * (i + 0.5) / NR
    d0 = Vector((math.cos(a), math.sin(a), 0))
    # üst gövde: profil parçaları
    zs = [7.9, 10.0, 11.9, 16.1, 17.9, 22.4, 26.0, 32.5, 33.5, 40.0, 44.0, 47.0, 48.2]
    for z0, z1 in zip(zs[:-1], zs[1:]):
        if any(s0 <= z0 and z1 <= s1 for s0, s1 in SKIP):
            continue
        G.seg_box(p["shell_rib"], d0 * (r_at(z0) + 0.03) + Vector((0, 0, z0)), d0 * (r_at(z1) + 0.03) + Vector((0, 0, z1)), 0.13, 0.08, up=d0)
    # huni
    for (r0, z0), (r1, z1) in zip(UNDER[:-1], UNDER[1:]):
        nrm = Vector((d0.x * (z1 - z0), d0.y * (z1 - z0), -(r1 - r0))).normalized()
        G.seg_box(p["shell_rib"], d0 * r0 + Vector((0, 0, z0)) + nrm * 0.03, d0 * r1 + Vector((0, 0, z1)) + nrm * 0.03, 0.12, 0.07, up=nrm)

# ---------------- ofis kuşağı: sarı korkuluk bandı + dikmeler + cam kayıtları; +X'te köprü açıklığı
GAP = 1.3 / 11.0
G.lathe(p["gold"], 0, 0, [(10.85, 3.3), (11.3, 3.3), (11.3, 4.45), (10.85, 4.45)], segs=SEG, a0=GAP, a1=2 * math.pi - GAP, col=True)
G.lathe(p["gold"], 0, 0, [(10.8, 4.35), (11.45, 4.35), (11.45, 4.6), (10.8, 4.6)], segs=SEG, a0=GAP, a1=2 * math.pi - GAP)
for i in range(30):
    a = 2 * math.pi * (i + 0.5) / 30
    if U._angdist(a, 0) < GAP + 0.05 or U._angdist(a, -math.pi / 2) < 0.28:
        continue
    d0 = Vector((math.cos(a), math.sin(a), 0))
    G.obox(p["gold"], d0 * 11.05 + Vector((0, 0, 5.95)), Vector((-d0.y, d0.x, 0)), Vector((0, 0, 1)), (0.3, 2.8, 0.25))
for i in range(36):
    a = 2 * math.pi * i / 36
    d0 = Vector((math.cos(a), math.sin(a), 0))
    G.obox(p["frame_lt"], d0 * (OFF_R + 0.05) + Vector((0, 0, 5.3)), Vector((-d0.y, d0.x, 0)), Vector((0, 0, 1)), (0.1, 4.0, 0.1))
for z in (4.4, 6.2):
    G.lathe(p["frame_lt"], 0, 0, [(OFF_R, z - 0.05), (OFF_R + 0.1, z - 0.05), (OFF_R + 0.1, z + 0.05), (OFF_R, z + 0.05)], segs=SEG)
# ofis kapısı (köprü açıklığının karşısında) + bağlantı
KK.door(root, "office_door", OFF_R + 0.05, 0.0, OFF_Z0, math.pi / 2, p, w=1.6, h=2.6, mat=p["shell_rib"])
PH.empty(root, "conn_bridge", (11.3, 0.0, OFF_Z0), 0.0)
for s in (-1, 1):
    a = s * GAP
    G.cyl(p["gold"], (11.07 * math.cos(a), 11.07 * math.sin(a), 3.9), 0.28, 1.2, segs=12)

# ---------------- 雷 amblemi (önde, -Y)
EZ = 5.5
FY = -11.3
G.lathe(p["gold"], 0, 0, [(10.85, 4.4), (11.45, 4.4), (11.45, 5.2), (10.85, 5.2)], segs=24, a0=-math.pi / 2 - 0.3, a1=-math.pi / 2 + 0.3)
G.cyl(p["gold"], (0, FY - 0.05, EZ + 0.2), 2.75, 0.35, segs=40, axis='Y', smooth=False)                     # sarı kemer
G.cyl(p["blue"], (0, FY - 0.3, EZ + 0.2), 2.25, 0.3, segs=40, axis='Y', smooth=False)                      # mavi at nalı
for s in (-1, 1):
    G.cyl(p["blue"], (s * 1.9, FY - 0.3, EZ - 1.55), 0.75, 0.3, segs=20, axis='Y', smooth=False)           # alt yumrular
    G.cyl(p["blue_dk"], (s * 2.25, FY - 0.47, EZ - 1.55), 0.13, 0.1, segs=10, axis='Y', smooth=False)      # perçin
G.cyl(p["white_flat"], (0, FY - 0.5, EZ + 0.25), 1.6, 0.12, segs=40, axis='Y', smooth=False)               # beyaz disk
kj = U.kanji(root, "kanji_rai", "雷", (0, FY - 0.62, EZ + 0.25), 3.1, 0.12, p["black"])

# ---------------- asılı beyaz flamalar (amblemin iki yanı)
for s in (-1, 1):
    a = -math.pi / 2 + s * 0.62
    d0 = Vector((math.cos(a), math.sin(a), 0)); t0 = Vector((-d0.y, d0.x, 0))
    top = d0 * 13.5 + Vector((0, 0, 10.0))
    # askı kolu (gövdeden çıkan demir dirsek) + iki ip
    PH.pipe(root, "bn_arm%d" % s, d0 * 12.4 + Vector((0, 0, 10.0)), top + d0 * 0.25, 0.05, p["iron"], segs=6)
    cl = A.cloth(root, "banner%d" % s, 1.1, 4.8, 3, 10, [p["cloth_w"]], origin=(0, 0, 0), thick=0.012)
    cl.location = top + d0 * 0.15; cl.rotation_euler = (0, 0, math.atan2(t0.y, t0.x))
    bpy.context.view_layer.update()
    q = top + d0 * 0.15
    an.sheet("bn%d" % s, cl, q - t0 * 0.55, q + t0 * 0.55, 4.8, cols=2, nseg=5, amp=6.0, k=1, lag=0.6, side=0.3)
    G.seg_box(p["iron"], q - t0 * 0.6, q + t0 * 0.6, 0.06, 0.06)

# ---------------- çatı bahçesi: ağaç halkası + köşk
rnd = random.Random(5)
TREES = [os.path.join(K.ROOT_DIR, "_tmp", "assets", "glb", f) for f in ("tree_broadleaf_a.glb", "tree_broadleaf_b.glb")]
for i in range(N_TREES):
    a = 2 * math.pi * (i + 0.3) / N_TREES + rnd.uniform(-0.12, 0.12)
    if U._angdist(a, -math.pi / 2) < 0.25:
        continue
    rr = rnd.uniform(15.0, 17.0)
    BK.import_tree(root, NAME, TREES[i % 2], (rr * math.cos(a), rr * math.sin(a), ROOF), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(1.4, 1.7))
# toprak yatağı + çalı kütleleri (ağaç diplerinde)
G.lathe(p["soil"], 0, 0, [(11.0, ROOF), (19.6, ROOF), (19.6, ROOF + 0.35), (11.0, ROOF + 0.35)], segs=SEG, col=True)
import _nature as NA
mb = NA.MB()
for i in range(40):
    a = 2 * math.pi * i / 26 + rnd.uniform(-0.1, 0.1)
    if U._angdist(a, -math.pi / 2) < 0.2:
        continue
    rr = rnd.uniform(12.0, 19.0); s = rnd.uniform(1.4, 2.4)
    NA.blob(mb, (rr * math.cos(a), rr * math.sin(a), ROOF + 0.3 + s * 0.3), (s, s, s * 0.7), 0.5, i % 2, {}, seed=i, subdiv=1)
mb.build(root, "bushes", [p["leaf"], p["leaf_lt"]], smooth=True)
U.roof_kiosk(G, root, p, 0.0, -13.5, ROOF, -math.pi / 2, r=1.2, h=2.6)

# ---------------- anten kulesi (zirveden)
POD = 77.0
legs = []
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    d0 = Vector((math.cos(a), math.sin(a), 0))
    hit, nrm = U.surface_hit(peak, d0 * 20 + Vector((0, 0, 64.0)), -d0)
    base = hit - d0 * 0.3 if hit is not None else d0 * 2.5 + Vector((0, 0, 64.0))
    G.tube(p["iron"], [base, d0 * 1.0 + Vector((0, 0, POD - 0.5))], 0.22, segs=8)
    G.box(p["iron"], base + d0 * 0.25, (0.6, 0.6, 0.6), rot=(0, 0, a))
    legs.append(base)
for z in (69.5, 73.5):
    rr = [l.lerp(Vector((0, 0, POD - 0.5)) + (l - Vector((0, 0, l.z))).normalized() * 1.0, (z - l.z) / (POD - 0.5 - l.z)) for l in legs]
    G.tube(p["iron"], rr + [rr[0]], 0.1, segs=6)
G.lathe(p["gold"], 0, 0, [(0, POD - 0.6), (1.6, POD - 0.6), (3.3, POD + 0.6), (3.3, POD + 1.0), (2.6, POD + 2.6), (1.6, POD + 3.5), (0, POD + 3.8)], segs=40, col=True)
G.lathe(p["glass_k"], 0, 0, [(3.25, POD + 1.0), (3.4, POD + 1.0), (2.75, POD + 2.3), (2.6, POD + 2.3)], segs=40)
G.lathe(p["white_flat"], 0, 0, [(3.3, POD + 0.4), (3.75, POD + 0.5), (3.75, POD + 0.75), (3.3, POD + 0.95)], segs=40)
G.cyl(p["iron"], (0, 0, POD + 6.0), 0.16, 5.0, segs=8, r2=0.05)
G.sphere(p["gold"], (0, 0, POD + 4.0), 0.45, segs=12, rings=8)

G.flush()
an.build()
U.rig_to_nla(an, NAME)
U.finish(root, NAME, an, view=(25, 12), zoom=0.85, ground=-24.0, check_frames=(0, 60, 120, 180))
BK.export_loop(root, NAME)
U.glb_anims(NAME)
