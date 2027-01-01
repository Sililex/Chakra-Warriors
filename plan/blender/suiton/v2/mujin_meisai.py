# Mujin Meisai v2 (Suiton rehberi kart 016): arka plana doğru kaybolan kırık silüet.
#   zar    : bedeni saran 9 ince, kavisli, kırık kenarlı su zarı dilimi (yarıçap ~0.38, 0-1.85 m); A: üstten (saç / parmak uçları) önce çözülür
#   cizgi  : geri dönüşte birleşen ince dikey kırılma çizgisi (1.9 m)
import sys, math, random
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon/v2")
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from v2_kit import basla, disa_aktar
from s11_20_yardim import Su, yuzey, onizle_su
from mathutils import Vector, noise

ID = "mujin_meisai"
basla(16)

z = Su()
for q in range(9):
    a0 = q * math.tau / 9 + random.uniform(-0.12, 0.12)
    gen = random.uniform(0.32, 0.5)
    z0 = random.uniform(0.0, 0.25)
    z1 = random.uniform(1.55, 1.9)
    ev = random.random() * 10
    def f(u, v, a0=a0, gen=gen, z0=z0, z1=z1, ev=ev):
        # u: aşağı → yukarı, v: dilimin eni; kırık kenar: uçlar gürültüyle kesik
        zz = z0 + (z1 - z0) * u
        bel = 1.0 - 0.18 * math.sin(u * math.pi * 1.6)       # bel / omuz hissi
        a = a0 + (v - 0.5) * gen
        r = 0.38 * bel + 0.025 * noise.noise(Vector((a * 3, zz * 4, ev)))
        kal = 0.012 * math.sin(v * math.pi)                 # ince ama hacimli
        p = Vector((r * math.cos(a), r * math.sin(a), zz))
        n = Vector((math.cos(a), math.sin(a), 0))
        kirik = 0.18 * noise.noise(Vector((v * 4 + ev, u * 3, 1.0)))
        return p + n * kal, u, (1.0 if abs(v - 0.5) > 0.42 else 0.0), q / 9, max(0.0, 1.0 - 0.9 * u + kirik)
    z.ekle(yuzey(10, 4, f, kapali_v=False))
z.kur("zar")

def cz(u, v):
    a = v * math.tau
    w = 0.025 * math.sin(max(0.04, u) * math.pi) ** 0.5
    return Vector((w * math.cos(a), 0.008 * math.sin(a), 1.9 * u)), u, 1.0, 0.5, 1.0 - 0.6 * abs(u - 0.5)
yuzey(12, 6, cz).kur("cizgi")

disa_aktar(ID)
if "--onizle" in sys.argv:
    import bpy
    bpy.data.objects["cizgi"].location = (0.9, 0, 0)
    onizle_su(ID, "K", acilar=[("yan", (0, -6, 1), (0.3, 0, 0.95), 3.0), ("capraz", (3, -4, 2.5), (0.3, 0, 0.9), 3.0)])
