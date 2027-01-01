"""A-M10 Ame kafes asansörü (K0 z=0 <-> K2 z=12): çelik kule iskelesi içinde demir kafes, tepede makara, karşı ağırlık.
Kaynak: plan A-M10 (Ame/Kiri: demir kafes, makaralı halat, oyunda F ile katlar arası gerçek hareket), refs/ame/Amegakure.png
(kulelere eklenmiş çelik iskele ve kutular). Mantık: kafes iki halatla tepedeki makaraya asılı, halat makaradan geçip arka
raylarda kayan karşı ağırlığa iner (kafes inerken ağırlık çıkar, makara halat hızıyla döner). Alt (beton) ve üst (ızgara,
korkuluklu, öne açık) iniş sahanlıkları; kafesin önü açık giriş, iki yanda kapı çerçevesi.
Hareket (20 sn kusursuz döngü, 60 FPS): 3 sn altta bekler, 7 sn yavaşça çıkar, 3 sn üstte bekler, 7 sn iner; makara döner,
karşı ağırlık ters yönde, halatlar uzayıp kısalır, kafes içindeki lamba hafif sallanır. Kafes tabanı oyunda hareketli platform
olarak bağlanır: "lift_floor-colonly" kutusu kafes kemiğine bağlı (Iwa asansörüyle aynı ad); kuyu + sahanlıklar durağan. Orijin: kuyu ortası z=0."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _pass_helpers as PH
import _kiri_kit as KK
import _ame_kit as AK
import _iwa_kit as I
from mathutils import Vector, Matrix

KK.N = 1200                         # 20 sn döngü
NAME = "ame_lift_cage"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
ZU = 12.0
H = 2.5              # kafes iç yüksekliği
CW = 2.0             # kafes genişliği
TOP = ZU + H + 3.2   # makara ekseni
PR = 0.55            # makara yarıçapı
frame = []
# ---- kuyu iskelesi (4 köşe dikme + kuşaklar + çaprazlar)
S = 1.35
for sx in (-1, 1):
    for sy in (-1, 1):
        frame.append(K.box(root, "post%d%d" % (sx, sy), (sx * S, sy * S, TOP / 2), (0.16, 0.16, TOP + 0.4), p["steel"]))
for zz in (0.0, 4.0, 8.0, ZU, TOP - 0.6):
    for sy in (-1, 1):
        frame.append(K.box(root, "bx%d_%d" % (int(zz), sy), (0, sy * S, zz + 0.1), (2 * S, 0.1, 0.14), p["steel"]))
    frame.append(K.box(root, "by%d" % int(zz), (S, 0, zz + 0.1), (0.1, 2 * S, 0.14), p["steel"]))
for k, (z0, z1) in enumerate(((0.2, 4.0), (4.0, 8.0), (8.0, ZU))):
    for sx in (-1, 1):
        frame.append(PH.beam(root, "xd%d_%d" % (k, sx), (sx * S, -S, z0), (sx * S, S, z1), 0.05, 0.05, p["iron"]))
    frame.append(PH.beam(root, "xb%d" % k, (-S, S, z0), (S, S, z1), 0.05, 0.05, p["iron"]))
# tepe kirişi + makara yatağı
frame.append(K.box(root, "head", (0, 0, TOP - 0.2), (2 * S + 0.3, 0.3, 0.3), p["steel"]))
for s in (-1, 1):
    frame.append(K.box(root, "brg%d" % s, (s * 0.25, 0.0, TOP + 0.1), (0.08, 0.4, 0.5), p["iron"]))
frame.append(K.box(root, "roof", (0, 0, TOP + 1.0), (2 * S + 0.6, 2 * S + 0.6, 0.08), p["tin"]))
for sx in (-1, 1):
    for sy in (-1, 1):
        frame.append(K.box(root, "rpost%d%d" % (sx, sy), (sx * S, sy * S, TOP + 0.6), (0.1, 0.1, 0.8), p["steel"]))
# karşı ağırlık rayları (arkada, +Y)
for s in (-0.3, 0.3):
    frame.append(K.box(root, "cwrail%d" % int(s * 10), (s, S - 0.05, TOP / 2), (0.06, 0.06, TOP), p["grate"]))
KK.merge(root, "shaft", frame)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.box(root, "postc%d%d" % (sx, sy), (sx * S, sy * S, TOP / 2), (0.16, 0.16, TOP), p["steel"]).name = "postc%d%d-colonly" % (sx, sy)
# yan ve arka kafes duvarı çarpışması (kuyuya yandan girilmez; ön açık)
for (c, sz) in (((S, 0, TOP / 2), (0.1, 2 * S, TOP)), ((-S, 0, TOP / 2), (0.1, 2 * S, TOP)), ((0, S, TOP / 2), (2 * S, 0.1, TOP))):
    K.box(root, "wallc", c, sz, p["steel"]).name = "wallc%d-colonly" % int(c[0] * 10 + c[1])
# ---- sahanlıklar
K.box(root, "base", (0, -0.6, -0.15), (4.6, 5.0, 0.3), p["conc"], col=True)
AK.grate_deck(root, "upper", (0, -S - 1.2, ZU), 3.4, 2.4, 0.0, p)
up = []
for sx in (-1, 1):
    up.append(PH.beam(root, "ubr%d" % sx, (sx * S, -S, ZU - 1.3), (sx * 1.5, -S - 2.2, ZU - 0.15), 0.1, 0.1, p["iron"]))
KK.merge(root, "upper_br", up)
AK.rails_path(root, "urail_l", [(-0.95, -S, ZU), (-1.7, -S, ZU), (-1.7, -S - 2.4, ZU), (-0.6, -S - 2.4, ZU)], p)
AK.rails_path(root, "urail_r", [(0.95, -S, ZU), (1.7, -S, ZU), (1.7, -S - 2.4, ZU), (0.6, -S - 2.4, ZU)], p)
# kapı çerçeveleri (her iki iniş)
gate = []
for zz in (0.0, ZU):
    for s in (-1, 1):
        gate.append(K.box(root, "gp%d_%d" % (int(zz), s), (s * 1.05, -S - 0.05, zz + 1.25), (0.1, 0.1, 2.5), p["iron"]))
    gate.append(K.box(root, "gh%d" % int(zz), (0, -S - 0.05, zz + 2.55), (2.2, 0.12, 0.12), p["iron"]))
    gate.append(K.box(root, "gs%d" % int(zz), (0, -S - 0.05, zz + 2.9), (1.2, 0.04, 0.4), p["tin_rust"]))
KK.merge(root, "gates", gate)
# ---- kafes (kendi kemiğinde)
cage = []
cage.append(K.box(root, "cfloor", (0, 0, 0.06), (CW, CW, 0.12), p["grate"]))
cage.append(K.box(root, "croof", (0, 0, H + 0.05), (CW, CW, 0.1), p["steel"]))
for sx in (-1, 1):
    for sy in (-1, 1):
        cage.append(K.box(root, "cp%d%d" % (sx, sy), (sx * (CW / 2 - 0.04), sy * (CW / 2 - 0.04), H / 2), (0.08, 0.08, H), p["steel"]))
for k in range(9):
    t = -CW / 2 + 0.1 + (CW - 0.2) * k / 8
    for s in (-1, 1):
        cage.append(K.box(root, "cbx%d_%d" % (k, s), (s * (CW / 2 - 0.04), t, H / 2), (0.03, 0.03, H), p["iron"]))
    cage.append(K.box(root, "cby%d" % k, (t, CW / 2 - 0.04, H / 2), (0.03, 0.03, H), p["iron"]))
for zz in (1.0, 1.05 + 0.05):
    pass
for s in (-1, 1):
    cage.append(K.box(root, "cmid%d" % s, (s * (CW / 2 - 0.04), 0, 1.05), (0.06, CW, 0.06), p["steel"]))
cage.append(K.box(root, "cmidb", (0, CW / 2 - 0.04, 1.05), (CW, 0.06, 0.06), p["steel"]))
cage.append(K.box(root, "chandle", (0.8, -CW / 2 + 0.06, 1.1), (0.04, 0.04, 0.5), p["iron"]))
cage.append(K.box(root, "csling", (0, 0, H + 0.25), (0.2, 0.2, 0.3), p["iron"]))
cobj = KK.merge(root, "cage", cage)
CAGE_PIV = Vector((0, 0, 0))
an.rigid("cage", CAGE_PIV, [cobj], tail=CAGE_PIV + Vector((0, 0.3, 0)), roll=(0, 0, 1))
# kafes içi lamba (kafesle iner-çıkar, hafif sallanır)
lamp = AK.cage_lamp(an, root, "clamp", (0, 0, H - 0.02), p, cord=0.1, amp=(3.0, 2.0))
an.bones[-1] = (an.bones[-1][0], an.bones[-1][1], an.bones[-1][2], "cage", an.bones[-1][4])
# ---- makara (döner)
wheel = []
wheel.append(K.cyl(root, "wrim", (0, 0, TOP), PR, 0.16, p["steel"], segs=20, axis='X'))
wheel.append(K.cyl(root, "whub", (0, 0, TOP), 0.12, 0.42, p["iron"], segs=10, axis='X'))
for k in range(6):
    a = k * math.pi / 3
    wheel.append(PH.beam(root, "wsp%d" % k, (0, 0, TOP), (0, PR * 0.9 * math.cos(a), TOP + PR * 0.9 * math.sin(a)), 0.05, 0.05, p["iron"]))
wobj = KK.merge(root, "wheel", wheel)
an.rigid("wheel", (0, 0, TOP), [wobj], tail=(0.3, 0, TOP), roll=(0, 0, 1))
# ---- karşı ağırlık (arka raylarda)
cw = [K.box(root, "cwb", (0, S - 0.2, 0.75), (0.8, 0.3, 1.5), p["conc_dk"])]
for k in range(4):
    cw.append(K.box(root, "cwp%d" % k, (0, S - 0.36, 0.25 + k * 0.35), (0.82, 0.02, 0.05), p["iron"]))
cw.append(K.box(root, "cwtop", (0, S - 0.2, 1.6), (0.15, 0.15, 0.2), p["iron"]))
cwobj = KK.merge(root, "cweight", cw)
an.rigid("cweight", (0, S - 0.2, 0.0), [cwobj], tail=(0, S + 0.1, 0.0), roll=(0, 0, 1))
# ---- halatlar: birim boy, makaradan aşağı; kemik Z ölçeğiyle uzar
ropes = []
for (nm, x, y) in (("rc", -0.06, -PR), ("rc2", 0.06, -PR), ("rw", 0.0, PR)):
    o = K.cyl(root, nm, (x, y, -0.5), 0.022, 1.0, p["rope"], segs=5)
    piv = Vector((x, y, TOP))
    o.location = piv
    an.rigid(nm, piv, [o], tail=piv + Vector((0, 0.3, 0)), roll=(0, 0, 1))
    ropes.append((nm, piv))
NN = KK.N


def zcage(f):
    t = (f % NN) / NN * 20.0
    def ss(u):
        u = min(max(u, 0.0), 1.0)
        return u * u * (3 - 2 * u)
    if t < 3:
        return 0.0
    if t < 10:
        return ZU * ss((t - 3) / 7)
    if t < 13:
        return ZU
    return ZU * (1 - ss((t - 13) / 7))


CWT = ZU + H + 0.6         # karşı ağırlık en üst konumu (kafes altta iken)


def pose(f, ph, out):
    z = zcage(f)
    out["cage"] = {'mat': Matrix.Translation(Vector((0, 0, z)))}
    out["wheel"] = (0.0, z / PR, 0.0)   # kemik ekseni (yerel Y) = dünya X
    zw = CWT - z
    out["cweight"] = {'mat': Matrix.Translation(Vector((0, S - 0.2, zw)))}
    Lc = TOP - (z + H + 0.4)
    Lw = TOP - (zw + 1.7)
    for nm, piv in ropes:
        L = Lc if nm.startswith("rc") else Lw
        out[nm] = {'mat': Matrix.Translation(piv), 'scale': (1.0, 1.0, max(0.05, L))}


an.pose(pose)
an.build()
I.bone_col(an, root, "lift_floor", "cage", (0, 0, 0.06), (CW, CW, 0.12), p["grate"])   # kafes tabanı: hareketli zemin (Iwa asansörüyle aynı ad)
print("LIFT", "cage_z@0=%.2f @300=%.2f @600=%.2f @900=%.2f" % (zcage(0), zcage(300), zcage(600), zcage(900)))
KK.finish(root, NAME, an, check_frames=(0, 300, 600, 900), view=(35, 14), zoom=0.9)
