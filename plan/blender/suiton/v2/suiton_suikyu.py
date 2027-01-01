# Suiton: Suikyū v2 (Suiton rehberi kart 075): baş çevresine yapışan bağımsız su topu. Palet W. Kullanıcıya bağlı hortum yok.
# Parçalar (Blender +Y = Godot -Z = yüzün baktığı yön; orijin = baş merkezi):
#   on_damla : uçan küçük ön damla (öne basık, kısa kuyruk)
#   kure     : başı saran organik su topu (r ~0.3, alt-arka ensede kalın düğüm). A: alın-göz önünde düşük → oyunda sabit küçük sonum
#              ile gözlerin önünde düzensiz bir açıklık kalır (opak su, yarı saydam kabuk yok); ağız-burun altta kapalı
#   cep      : yüzeyden fırlayan hava cebi (3 küçük kabarcık, köpük kenarlı)
#   dokulme  : bitişte alttan yarılıp omuzlara dökülen yaka (A üstte yüksek: yukarıdan aşağı açılır)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/suiton/v2")
from s71_80_yardim import *

basla(75)

# ---------------------------------------------------------------- ön damla
yol = catmull([Vector((0, 0.08, 0)), Vector((0, -0.02, 0)), Vector((0, -0.16, 0.01)), Vector((0, -0.3, 0.02))], 12)
boru(yol, lambda u, a: 0.075 * math.sin(min(1.0, u * 1.8 + 0.08) * math.pi * 0.5) ** 0.6 * (1 - 0.85 * max(0.0, u - 0.3) / 0.7),
     lambda u, a, p: (u, 0.0, 0.5, 1.0 - 0.4 * u), m=10).kur("on_damla")


# ---------------------------------------------------------------- kure: UV küre, organik bozulma
def kr_p(u, v):
    th = u * math.pi            # 0 üst, π alt
    ph = v * math.tau
    d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
    r = 0.31 + 0.025 * nz(d * 2.5, 1.0, 0.3) + 0.012 * math.sin(ph * 5 + th * 3)
    if d.y < -0.2 and d.z < 0.1:   # ense: kalın düğüm (birleşme yeri)
        r += 0.07 * (-d.y - 0.2) * (0.1 - d.z)
    r *= 1.0 + 0.08 * max(0.0, -d.z) * 0.5
    return d * r


def kr_c(u, v, p):
    d = p.normalized()
    # alın-göz önü (y>0, z 0..0.45) düşük A: oyunda sonum ~0.33 ile açıklık
    on = max(0.0, d.y) * math.exp(-((d.z - 0.22) / 0.22) ** 2)
    a = 0.95 - 0.75 * on + 0.08 * nz(p * 6, 1.0, 1.1)
    g = 0.7 if (on > 0.25 and on < 0.42) else 0.0          # açıklığın kenarı köpüklü
    if d.z < -0.85:
        g = 0.62                                            # alt kenarda damlama
    return (0.3 + 0.4 * max(0.0, -d.z), g, 0.4 + 0.3 * nz(p * 3, 1.0), a)


izgara(18, 28, kr_p, kr_c, kapali_v=True).kur("kure")

# ---------------------------------------------------------------- hava cebi: 3 küçük kabarcık (kalın kenar, köpük halkası)
cp = YapA()
for k, (x, y, z, r) in enumerate([(0, 0, 0, 0.06), (0.06, 0.02, 0.07, 0.04), (-0.05, -0.02, 0.11, 0.03)]):
    def kp(u, v, x=x, y=y, z=z, r=r):
        th = u * math.pi; ph = v * math.tau
        return Vector((x + r * math.sin(th) * math.cos(ph), y + r * math.sin(th) * math.sin(ph), z + r * math.cos(th) * 0.85))
    cp.ekle(izgara(6, 10, kp, lambda u, v, p: (0.5, 0.75 if 0.3 < u < 0.5 else 0.0, 0.5, 0.9 - 0.4 * u), kapali_v=True))
cp.kur("cep")


# ---------------------------------------------------------------- dökülme yakası: baş altından omuzlara açılan, ucu dilli su perdesi
def dk_p(u, v):
    a = v * math.tau
    r = 0.22 + 0.34 * u ** 0.8
    z = -0.18 - 0.55 * u + 0.18 * u * u
    dil = 1.0 + 0.25 * max(0.0, math.sin(a * 6 + 0.7)) * u ** 2
    return Vector((math.cos(a) * r * dil, math.sin(a) * r * dil * 0.85, z - 0.12 * max(0.0, math.sin(a * 6 + 0.7)) * u ** 2))


izgara(10, 32, dk_p, lambda u, v, p: (u, 0.75 if u > 0.85 else 0.0, 0.4, 1.0 - 0.8 * u), kapali_v=True).kur("dokulme")

disa_aktar("suiton_suikyu")

if "--onizle" in sys.argv:
    onizle("suiton_suikyu", "sW", yerlesim={"kure": (0, 0, 1.65), "on_damla": (-0.9, 0, 1.65), "cep": (0.0, 0.1, 2.05), "dokulme": (0.9, 0, 1.65)},
           acilar=[("on", (0, 5, 1.7), (0, 0, 1.6), 2.6), ("yan", (5, 0.3, 1.8), (0, 0, 1.6), 2.6)], zemin=False)
