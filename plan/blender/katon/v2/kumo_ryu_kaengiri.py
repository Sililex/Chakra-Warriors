# Kumo-Ryū Kaengiri v2 (Katon rehberi kart 13): kılıcın ağzı boyunca ince, sıcak kesme çizgisi (palet F, küçük bütçe).
# Parçalar: celik (kılıç ağzı, düz çelik), sap (tsuba + kabza), kenar (ağız boyunca ince sıcak çizgi + geriye yatık kısa diller),
#           yarim_a / yarim_b (temasta ikiye ayrılan yarım ay alev). Vuruş şeridi oyunda kılıç ucunun gerçek geçmiş konumlarından kurulur.
# Eksen: kabza kökü orijin, uç +Y (Godot -Z) 1.0 m; kılıcın ağzı -Z (aşağı) tarafta.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(13)
L = 1.0


def egik(u):
    """katana eğriliği: uca doğru sırt yukarı kalkar"""
    return 0.035 * u * u


def gen(u):
    return 0.032 * (1 - u) ** 0.25 if u < 0.93 else 0.032 * (1 - u) / 0.07 * 0.52


# ---------------------------------------------------------------- 1) çelik ağız: yassı kesit (dikey yükseklik gen, kalınlık 6 mm)
c = Yap()
yol = [Vector((0, 0.02 + L * i / 15, egik(i / 15))) for i in range(16)]
c.ekle(tup(yol, lambda u: (gen(u) + 0.002, 0.004), m=6, bas=1.0, ton=0.5, evre=0.0))
c.kur("celik")

# ---------------------------------------------------------------- 2) tsuba + kabza
s = Yap()
s.ekle(tup([Vector((0, -0.01, 0)), Vector((0, 0.0, 0)), Vector((0, 0.012, 0))], lambda u: (0.045, 0.04), m=8, bas=1.0, ton=0.2))
s.ekle(tup([Vector((0, -0.24 + 0.24 * i / 4, 0)) for i in range(5)], lambda u: (0.016, 0.013), m=6, bas=1.0, ton=0.1))
s.kur("sap")

# ---------------------------------------------------------------- 3) ağız boyunca ince sıcak çizgi + kısa diller (geriye, ağızdan dışa)
k = Yap()
cz = [Vector((0, 0.03 + L * 0.95 * i / 15, egik(i / 15) - gen(i / 15) - 0.004)) for i in range(16)]
k.ekle(tup(cz, lambda u: (0.008 + 0.004 * math.sin(u * math.pi), 0.006), m=4, bas=1.0, ton=1.0, evre=0.2))
for i in range(10):
    u0 = 0.06 + i * 0.09
    o = Vector((random.uniform(-0.003, 0.003), 0.03 + L * 0.95 * u0, egik(u0) - gen(u0) - 0.006))
    boy = random.uniform(0.07, 0.14) * (0.6 + 0.6 * math.sin(u0 * math.pi))
    yol = egri(o, Vector((0, -0.6, -1)).normalized(), boy, 0.9, n=5, dalga=0.15, evre=random.random())
    k.ekle(tup(yol, lambda u: (0.014 * (1 - u) + 0.002, 0.006 * (1 - u) + 0.002), m=4, bas=1.0, ton=0.7, kapa_bas=False))
k.kur("kenar")

# ---------------------------------------------------------------- 4) yarım ay: yatay, ortası kalın; iki yarı ayrı (a: sol, b: sağ)
for ad, a0, a1 in (("yarim_a", 0.0, -1.25), ("yarim_b", 0.0, 1.25)):   # merkezden dışa: kök (R=0) kesik tarafta
    y = Yap()
    pts = [Vector((math.sin(a0 + (a1 - a0) * i / 10) * 1.0, math.cos(a0 + (a1 - a0) * i / 10) * 1.0 - 0.7, 0.0)) for i in range(11)]
    orta = 0 if a1 < 0 else 1
    def kal(u, orta=orta):
        w = 1 - u     # kesik taraf (merkez) kalın, dış uç sivri
        return (0.035 + 0.05 * w, 0.06 + 0.16 * w ** 0.6)
    y.ekle(tup(pts, kal, m=6, bas=1.0, ton=0.75, evre=0.3 + orta * 0.3))
    for j in range(3):   # arkaya taşan kısa diller
        p = pts[2 + j * 3]
        yol = egri(p, Vector((p.x * 0.4, -1, 0.4)).normalized(), 0.25, 0.6, n=5, evre=random.random())
        y.ekle(tup(yol, lambda u: (0.03 * (1 - u) + 0.003, 0.07 * (1 - u) + 0.004), m=4, bas=1.0, ton=0.55, kapa_bas=False))
    y.kur(ad)

disa_aktar("kumo_ryu_kaengiri")
if "--onizle" in sys.argv:
    def _kam(*a):
        cam = bpy.context.scene.camera
        f = cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))
        cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    bpy.app.handlers.render_pre.append(_kam)
    onizle("kumo_ryu_kaengiri", "F", yerlesim={"yarim_a": (1.2, 0.2, 0), "yarim_b": (1.4, 0.2, 0)}, renkler={"sap": "K", "celik": "O"},
           acilar=[("yan", (3, 0.5, 0.2), (0.6, 0.5, 0), 2.6), ("ust", (0.8, 0.3, 6), (0.8, 0.3, 0), 3.2)])
