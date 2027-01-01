# Fūton: Sajin Senpū v2 (Fūton rehberi kart 037, palet S): yürüyen kum hunisi. Birim huni: tepe yarıçapı 1, yükseklik 1.
# ayak: zeminde dar kum ayağı (r 0.1-0.22, alçak, kalın sarmal) — taban havada kalmaz
# alt: koyu alt kat, hızlı dönen sık sarmal (r 0.14 → 0.4, h 0.03 → 0.52)
# ust: açık tepe, dışa yuvarlanan geniş kollar (r 0.38 → 1.0, h 0.45 → 1.0); ortası boş (yakalanan hedef görünür)
# kol: savrulma yönünde tepeden kopan kalın kum kolu (1 m, +Y; kıvrık)
# Çıkış: godot/data/fx_kazahana_sajin_senpu.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *

basla(37)


def sarmal(h0, h1, r0, r1, a0, tur, gen, faz, us=1.0, dik=0.9, ust_kiv=0.0, n=26):
    P = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + u * tur * math.tau
        r = r0 + (r1 - r0) * u ** us
        h = h0 + (h1 - h0) * u + ust_kiv * math.sin(u * math.pi) * 0.1
        P.append(Vector((math.cos(a) * r, math.sin(a) * r, h)))

    def yan(u, i):
        dis = Vector((P[i].x, P[i].y, 0)).normalized()
        return (Vector((0, 0, 1)) * dik + dis * (1 - dik + 0.5 * u * ust_kiv)).normalized()
    return serit(P, lambda u: gen * (1 - 0.65 * u) + 0.008, yan, G=lambda u, v: (1 - u) * v * 0.8, faz=faz,
                 A=lambda u: 1 - 0.6 * u, kalin=0.25, nrm=lambda u, i: Vector((P[i].x, P[i].y, 0)).normalized())


y = YapA()
for k in range(3):
    y.ekle(sarmal(0.0, 0.12, 0.1, 0.22, k * 2.1, 0.7, 0.045, 0.1 + k * 0.3, dik=0.7))
y.kur("ayak")

y = YapA()
for k in range(3):
    y.ekle(sarmal(0.03 + k * 0.04, 0.52, 0.14, 0.4, k * 2.1 + 0.5, 1.4, 0.06, 0.2 + k * 0.25, us=1.4))
y.kur("alt")

y = YapA()
for k in range(3):
    y.ekle(sarmal(0.45 + k * 0.05, 1.0, 0.38, 1.0, k * 2.1 + 1.2, 0.85, 0.1, 0.5 + k * 0.2, us=0.8, dik=0.75, ust_kiv=1.0))
y.kur("ust")

# ---------------------------------------------------------------- kopan kum kolu: kalın, kıvrık, uca incelen
n = 18
P = [Vector((0.25 * math.sin(i / (n - 1) * 2.4), i / (n - 1), 0.15 * math.sin(i / (n - 1) * math.pi))) for i in range(n)]
y = serit(P, lambda u: 0.16 * (1 - u) ** 0.7 + 0.01, lambda u, i: Vector((0, 0, 1)).cross(teget(P, i)).normalized(),
          G=lambda u, v: 0.4 * v * (1 - u), A=lambda u: 1 - 0.7 * u, kalin=0.45, nrm=lambda u, i: Vector((0, 0, 1)))
y.kur("kol")

disa_aktar("kazahana_sajin_senpu")
if "--onizle" in sys.argv:
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH' and ob.name != "kol":
            ob.scale = (3.0, 3.0, 6.0)
    onizle2("kazahana_sajin_senpu", "fS", yerlesim={"kol": (4.0, 0, 4.5)}, acilar=[
        ("yan", (0, -16, 3.2), (0.8, 0, 3.2), 9.0),
        ("capraz", (-9, -9, 9), (0.5, 0, 2.6), 10.0),
        ("ust", (0, 0, 14), (0, 0, 0), 8.0)])
