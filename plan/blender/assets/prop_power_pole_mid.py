"""Elektrik hattı ARA direği (zincirlenebilir). Hat +X yönünde direğin içinden geçer (doğru hat, gergi yok).
Mantık: düz hatta teller çekme taşımaz, yalnız ağırlık -> pin izolatörlerin tepe oluğuna oturur, bağ teliyle sarılır.
Y yönünde ahşap travers (2 çapraz demir payandalı) üstünde 2 pin izolatör (dış teller), direk tepesinde 1 pin izolatör
(orta tel); alçakta telefon teli için kısa demir kol + makara izolatör. Direk dibi 1,5 m toprağa gömülü, tümsek + taş takoz.
Boşlar: wire_a (gelen açıklık bitişi, x=-0,05) / wire_b (giden açıklık başı, x=+0,05), orta-alt tel hizasında (z=7,86).
Açıklık uzunluğu L = direk arası - 0,10. Kaynak: utility_pole (Konoha sokak direkleri; refs/konoha_kat/_sheet.jpg).
Orijin = direk dibi zemin. Çarpışma: direk gövdesi (-col).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A
import _power_kit as P
from mathutils import Vector as V

NAME = "prop_power_pole_mid"
K.reset()
root = K.root(NAME)
m = P.mats()
m_plate = K.mat("M_metal_plate", (0.80, 0.82, 0.80), rough=0.5, metal=0.3)
H = (1, 0)
P.pole(root, m)
# travers: üst yüzü pin tabanında (CZ - 0.26)
az = P.CZ - 0.26 - 0.05
K.box(root, "xarm", (0.0, 0, az), (0.1, 1.9, 0.1), m["arm"])
K.box(root, "xarm_bolt", (0.0, 0, az), (0.36, 0.05, 0.05), m["steel"])
for s in (-1, 1):
    A.pipe(root, "xbrace%d" % s, (0.09, 0, az - 0.62), (0.03, s * 0.62, az - 0.05), 0.02, m["steel"], segs=5)
K.box(root, "brace_band", (0.09, 0, az - 0.62), (0.05, 0.08, 0.06), m["steel"])
grooves = {}
for nm, off in P.WIRE_OFF:
    p = P.world_off(off, H) + V((0, 0, P.CZ))
    if nm in ("L", "R"):
        g = P.pin_insulator(root, "ins_" + nm, (p.x, p.y, P.CZ - 0.26), m)
    elif nm == "C":
        g = P.pin_insulator(root, "ins_" + nm, (0, 0, p.z - 0.26), m)
    else:
        P.tel_bracket(root, "tel", (p.x, p.y, p.z), m, H)
        g = p.z
    grooves[nm] = V((p.x, p.y, g))
# tel parçaları (izolatör üstünden geçen kısa kısım) + bağ teli sargıları
for nm, p in grooves.items():
    r = P.WIRE_R[nm]
    A.pipe(root, "stub_" + nm, (-P.TIE, p.y, p.z), (P.TIE, p.y, p.z), r, m["wire"], segs=5)
    for k, x in enumerate((-0.03, 0.0, 0.03)):
        o = K.cyl(root, "tie_%s%d" % (nm, k), (x, p.y, p.z), r + 0.006, 0.012, m["steel"], segs=6, axis='X')
# direk numara levhası
K.box(root, "plate", (0.0, -0.155, 2.0), (0.14, 0.012, 0.22), m_plate)
P.empty(root, "wire_a", (-P.TIE, 0, P.CZ))
P.empty(root, "wire_b", (P.TIE, 0, P.CZ))
K.bevel_all(0.006)
K.finish(root, NAME, views=((35, 18), (-120, 14), (20, 55)))
