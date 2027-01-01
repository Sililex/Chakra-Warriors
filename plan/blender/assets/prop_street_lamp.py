"""Konoha ahşap sokak lambası (elektrikli): kare ahşap direk, tepede eğik çelik kol, ucunda emaye çanak şapka + ampul
(emissive) + ampul duyu; kablo duydan kol boyunca direğe, direğin yanından kroşelerle aşağı iner, dipte beton bağlantı
kutusuna (yer altı hattı) girer. Kaynak: refs/konoha_kat/shop_Ichiraku_Ramen.png (sağ üstte kıvrık kollu sokak direği),
Konoha sokak direkleri (refs/konoha_kat/_sheet.jpg). Orijin = direk dibi. Çarpışma: direk + kutu (-col).
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A

NAME = "street_lamp"
K.reset()
root = K.root(NAME)
m_wood = K.mat("M_wood_dark", (0.36, 0.24, 0.15))
m_steel = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_shade = K.mat("M_enamel_green", (0.25, 0.42, 0.35), rough=0.35, metal=0.2)
m_shade_in = K.mat("M_enamel_white", (0.92, 0.92, 0.88), rough=0.35)
m_bulb = K.mat("M_bulb_glow", (1.0, 0.92, 0.70), rough=0.2, emit=(1.0, 0.85, 0.55))
m_cable = K.mat("M_cable_black", (0.06, 0.06, 0.06), rough=0.5)
m_conc = K.mat("M_concrete", (0.70, 0.68, 0.63))

H = 4.2
K.box(root, "base", (0, 0, 0.12), (0.34, 0.34, 0.24), m_conc, col=True)
K.box(root, "post", (0, 0, H / 2), (0.16, 0.16, H), m_wood, col=True)
K.box(root, "post_cap", (0, 0, H + 0.02), (0.2, 0.2, 0.04), m_steel)
# kol: direkten çıkan, uca doğru aşağı kıvrılan çelik boru
arm = [(0.08, 0, H - 0.15), (0.45, 0, H - 0.08), (0.85, 0, H - 0.1), (1.12, 0, H - 0.22), (1.2, 0, H - 0.36)]
A.tube(root, "arm", [__import__("mathutils").Vector(p) for p in arm], 0.025, m_steel, segs=8)
A.pipe(root, "arm_brace", (0.08, 0, H - 0.6), (0.6, 0, H - 0.1), 0.015, m_steel, segs=6)
K.box(root, "arm_plate", (0.085, 0, H - 0.3), (0.012, 0.12, 0.4), m_steel)
LX, LZ = 1.2, H - 0.36
A.lathe(root, "socket", [(0.03, LZ - 0.1), (0.03, LZ), (0.022, LZ + 0.02)], m_steel, segs=10, center=(LX, 0, 0))
A.lathe(root, "shade", [(0.05, LZ - 0.05), (0.15, LZ - 0.12), (0.27, LZ - 0.22), (0.27, LZ - 0.235), (0.145, LZ - 0.135), (0.045, LZ - 0.065)], m_shade, segs=20, center=(LX, 0, 0))
A.lathe(root, "shade_in", [(0.046, LZ - 0.07), (0.145, LZ - 0.14), (0.265, LZ - 0.233)], m_shade_in, segs=20, center=(LX, 0, -0.003), cap=False)
A.lathe(root, "bulb", [(0.0, LZ - 0.27), (0.04, LZ - 0.25), (0.05, LZ - 0.2), (0.025, LZ - 0.14), (0.02, LZ - 0.1)], m_bulb, segs=12, center=(LX, 0, 0))
# kablo: duy -> kol üstünden direğe -> direğin yanında aşağı -> bağlantı kutusu
from mathutils import Vector as V
cab = [V((LX - 0.02, 0.03, LZ + 0.01)), V((1.08, 0.035, H - 0.17)), V((0.8, 0.035, H - 0.06)), V((0.4, 0.035, H - 0.04)),
       V((0.12, 0.035, H - 0.1)), V((0.1, 0.035, H - 0.35))]
for z in [H - 0.8 - k * 0.6 for k in range(6)]:
    cab.append(V((0.1, 0.035, z)))
cab.append(V((0.1, 0.035, 0.3)))
A.tube(root, "cable", cab, 0.008, m_cable, segs=5)
for k in range(6):   # kablo kroşeleri
    z = H - 0.5 - k * 0.65
    K.box(root, "clip%d" % k, (0.095, 0.035, z), (0.03, 0.03, 0.025), m_steel)
K.box(root, "jbox", (0.12, 0.0, 0.32), (0.12, 0.2, 0.22), m_steel)   # direk dibinde bağlantı kutusu (yer altı hattı girişi)
A.pipe(root, "conduit", (0.12, 0.0, 0.21), (0.12, 0.0, -0.05), 0.025, m_steel, segs=6)
K.bevel_all(0.008)
K.finish(root, NAME)
