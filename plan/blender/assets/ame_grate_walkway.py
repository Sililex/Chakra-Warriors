"""B-A4 metal ızgara yürüme yolu (K1, 4 m) — boruların üstünde.
Kaynak: refs/ame/Amegakure.png (kuleler arası borular, metal yapı), plan §7 K1-K2 "borular üstü yürüme ızgaraları", B-A4.
Mantık: iki boru (r 0,45) kule duvarından çıkar (A ucu, bağlam: kule duvarı + balkon), yolun altında uzanır, kıyıda dirsekle
toprağa iner. Izgara döşeme boru sırtlarına semer kirişlerle oturur; A ucu kule balkonunun ön açıklığına basar (balkon
korkuluğundaki 1,8 m boşluk), B ucu 2,4 m sahanlığa; oradan 12 + 12 rıhtlı geri dönüşlü çelik merdiven (ara sahanlık 2,4 m)
kıyı döşemesine iner (son 1 rıht). Gölde ortada çelik portal ayak boruları taşır. İki yanda 1,1 m korkuluk.
Hareket: sahanlık direğinde kafes lamba salınır, ızgara kenarından iki damla göle düşer. Orijin: A ucu orta, göl z=0."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _pass_helpers as PH
import _kiri_kit as KK
import _ame_kit as AK
from mathutils import Vector

NAME = "ame_grate_walkway"
K.reset()
root = K.root(NAME)
p = AK.pal()
an = KK.Anim(root, NAME)
Z = 4.0           # yürüme kotu
W = 1.4
XB = 9.0          # yol sonu (sahanlık başı)
RP = 0.45
ZP = Z - 0.2 - RP  # boru ekseni
objs = []
# ---- borular (kule duvarından -> kıyıda toprağa)
for s in (-1, 1):
    y = s * 0.45
    AK.elbow(root, "pipe%d" % s, [(-2.0, y, ZP), (8.3, y, ZP), (8.3, y, -1.0)], RP, p, mat=p["apipe"], bend=1.0, segs=12)
# ---- semer kirişleri + ızgara döşeme
for i in range(7):
    x = 0.4 + i * 1.4
    objs.append(K.box(root, "saddle%d" % i, (x, 0, Z - 0.2), (0.14, W + 0.2, 0.12), p["iron"]))
    for s in (-1, 1):
        objs.append(K.box(root, "saddle_v%d_%d" % (i, s), (x, s * 0.45, ZP + RP + 0.03), (0.12, 0.3, 0.1), p["iron"]))
AK.grate_deck(root, "deck", (XB / 2, 0, Z), XB, W, 0.0, p)
# A ucu: balkon kenarına basan mesnet levhası
objs.append(K.box(root, "bearingA", (0.15, 0, Z - 0.13), (0.3, W + 0.1, 0.06), p["iron"]))
for s in (-1, 1):
    AK.rails_path(root, "rail%d" % s, [(0.05, s * W / 2, Z), (XB, s * W / 2, Z)], p, spacing=1.5)
# ---- gölde portal ayak
for s in (-1, 1):
    objs.append(PH.beam(root, "leg%d" % s, (4.0, s * 1.2, -3.0), (4.0, s * 0.9, ZP - RP - 0.1), 0.2, 0.2, p["steel"]))
    objs.append(K.cyl(root, "legwet%d" % s, (4.0, s * 1.15, 0.2), 0.16, 0.6, p["wet"], segs=8, cap=False))
    PH.pipe(root, "legc%d" % s, (4.0, s * 1.2, -3.0), (4.0, s * 0.9, ZP - RP - 0.1), 0.12, p["steel"], segs=6).name = "legc%d-colonly" % s
objs.append(K.box(root, "portal_beam", (4.0, 0, ZP - RP - 0.15), (0.25, 2.2, 0.2), p["steel"]))
objs.append(PH.beam(root, "portal_x", (4.0, -1.1, 0.8), (4.0, 1.1, 2.6), 0.08, 0.08, p["iron"]))
# ---- sahanlık L1 (z=4) + merdiven: kol 1 +Y'de iner, L2 (z=2,08), kol 2 geri döner, L3 (z=0,16) -> kıyı
L1 = (XB, XB + 2.4, -1.2, 1.2)
AK.grate_deck(root, "land1", ((L1[0] + L1[1]) / 2, 0, Z), 2.4, 2.4, 0.0, p)
y_top = 1.2; y_bot = y_top + 12 * 0.34
Z2 = Z - 12 * 0.16
AK.grate_deck(root, "land2", (XB + 1.2, y_bot + 1.2, Z2), 2.4, 2.4, 0.0, p)
Z3 = Z2 - 12 * 0.16
AK.grate_deck(root, "land3", (XB + 1.2, 0.0, Z3), 2.4, 2.4, 0.0, p)
# kol 1: L2'den L1'e çıkar (-Y yönünde), x 10,2..11,4
KK.stair_run(root, "fl1", -0.6, 0.6, 0.0, Z2, 12, p, R=0.16, T=0.34, mat=p["grate"], yaw=math.pi, origin=(XB + 1.8, y_bot, 0.0), solid=False)
# kol 2: L3'ten L2'ye çıkar (+Y), x 9..10,2
KK.stair_run(root, "fl2", -0.6, 0.6, 1.2, Z3, 12, p, R=0.16, T=0.34, mat=p["grate"], yaw=0.0, origin=(XB + 0.6, 0.0, 0.0), solid=False)
for (xc, ya, yb, za, zb) in ((XB + 1.8, y_bot, y_top, Z2, Z), (XB + 0.6, 1.2, y_bot, Z3, Z2)):
    for s in (-0.62, 0.62):
        objs.append(PH.beam(root, "str%d_%d" % (int(xc), int(s * 10)), (xc + s, ya, za - 0.12), (xc + s, yb, zb - 0.12), 0.05, 0.22, p["iron"]))
# son rıht: L3 -> kıyı döşemesi (z=0)
objs.append(K.box(root, "laststep", (XB + 1.2, -1.37, 0.08), (2.4, 0.34, 0.16), p["conc"]))
K.ramp_col(root, "laststep_r", XB, XB + 2.4, -1.54, -1.2, 0.0, Z3)
# sahanlık direkleri (kıyıya)
for (x, y, zt) in ((XB + 0.05, -1.15, Z), (XB + 2.35, -1.15, Z), (XB + 0.05, y_bot + 2.35, Z2), (XB + 2.35, y_bot + 2.35, Z2),
                   (XB + 2.35, 1.15, Z), (XB + 0.05, y_bot + 0.05, Z2), (XB + 2.35, y_bot + 0.05, Z2)):
    objs.append(K.box(root, "col%d_%d" % (int(x * 10), int(y * 10)), (x, y, (zt - 0.2) / 2), (0.14, 0.14, zt - 0.2), p["steel"]))
for (x, y, zt) in ((XB + 0.05, 1.15, Z3), (XB + 2.35, 1.15, Z3)):
    objs.append(K.box(root, "c3_%d" % int(x * 10), (x, y, (zt - 0.2) / 2), (0.14, 0.14, max(0.05, zt - 0.2)), p["steel"]))
# korkuluklar (merdivene açılan kenarlar boş)
AK.rails_path(root, "l1r", [(XB + 0.05, -1.2, Z), (XB + 2.4, -1.2, Z), (XB + 2.4, 1.2, Z)], p)
AK.rails_path(root, "l1l", [(XB, W / 2, Z), (XB, 1.2, Z), (XB + 1.2, 1.2, Z)], p)
AK.rails_path(root, "l1a", [(XB, -1.2, Z), (XB, -W / 2, Z)], p)
AK.rails_path(root, "l2r", [(XB, y_bot, Z2), (XB, y_bot + 2.4, Z2), (XB + 2.4, y_bot + 2.4, Z2), (XB + 2.4, y_bot, Z2)], p)
AK.rails_path(root, "f1o", [(XB + 2.4, y_top, Z), (XB + 2.4, y_bot, Z2)], p, spacing=1.0)
AK.rails_path(root, "f2o", [(XB, 1.2, Z3), (XB, y_bot, Z2)], p, spacing=1.0)
AK.rails_path(root, "f12", [(XB + 1.2, y_top + 0.3, Z - 0.3 * 0.16 / 0.34), (XB + 1.2, y_bot, Z2)], p, spacing=1.0)
# lamba direği (L1 köşesi) + kafes lamba
objs.append(PH.pipe(root, "lpost", (XB + 2.3, -1.1, Z), (XB + 2.3, -1.1, Z + 2.6), 0.05, p["iron"], segs=6))
hook = PH.bracket(root, "lbr", (XB + 2.3, -1.1, Z + 2.5), (-1, 0, 0), p["iron"], reach=0.5)
AK.cage_lamp(an, root, "lamp", hook, p, cord=0.25)
# ızgara kenarından damlayan su (göle)
dr = KK.Drips(an, p)
for i, x in enumerate((2.6, 6.2)):
    dr.add((x, -W / 2 + 0.02, Z - 0.2), 0.0, n=2, k=1, phase=i * 0.45, r=0.03)
KK.merge(root, "frame", objs)
# bağlam: kule duvarı + K1 balkonu (A ucu), kıyı döşemesi (B ucu) — glb dışı
c = PH.ctx_root(NAME)
K.box(c, "_ctx_wall", (-3.0, 0, 8.0), (2.0, 10.0, 22.0), p["conc"])
K.box(c, "_ctx_balc", (-1.0, 0, Z - 0.05), (2.0, 4.2, 0.1), p["grate"])
K.box(c, "_ctx_shore", (12.0, 2.0, -0.5), (8.0, 14.0, 1.0), p["plank"])
KK.water_ctx(NAME, -6, 8.0, -8, 12, z=0.0, bed=-3.0)
an.build()
KK.finish(root, NAME, an, check_frames=(0, 60, 120, 180), view=(-35, 25), zoom=0.6, aim=(9.0, 2.0, 2.5))
