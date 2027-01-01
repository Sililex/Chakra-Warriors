# Wind Release: Air Bullets v2 (Fūton rehberi kart 034, palet H): ağızdan çıkan patlayıcı sıkıştırılmış hava mermileri.
# kabuk: mermi gövdesi = yalnız ARKA yarıküreyi saran üç çapraz basınç yayı (ön yüz saydam: oyunda kırılma merceği), yarıçap 0.5
# yarim: arkada bırakılan, genişleyen yarım halka (yarıçap 1; oyunda büyür ve söner)
# disk: isabette dışa açılan itiş diski: kalın iç bant + kesik ince dış halka (XZ düzlemi = mermi yönüne dik)
# Çıkış: godot/data/fx_wind_release_air_bullets.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *

basla(34)


def yay3(r, a0, a1, eksen_don, gen, faz, n=20):
    """Arka yarıkürede (−Y) bir büyük daire yayı; eksen_don: yayın Y çevresinde dönüşü (rad)"""
    P = []
    for i in range(n):
        u = i / (n - 1)
        a = a0 + (a1 - a0) * u
        p = Vector((math.cos(a) * r, -abs(math.sin(a)) * r * 0.95 - 0.02, 0.0))   # XY'de arka yarım daire
        p = Matrix.Rotation(eksen_don, 3, 'Y') @ p
        P.append(p)
    y = serit(P, lambda u: gen * math.sin(math.pi * u) ** 0.5 + 0.006, lambda u, i: P[i].normalized().cross(teget(P, i)).normalized(),
              G=lambda u, v: v * 0.8, faz=faz, A=lambda u: 1.0 - 0.5 * abs(2 * u - 1))
    for k in range(len(y.R)):
        y.R[k] = abs(2 * y.R[k] - 1) * 0.8
    return y


y = YapA()
for k, dn in enumerate((0.0, 1.05, 2.1)):
    y.ekle(yay3(0.5, 0.0, math.pi, dn, 0.07, 0.2 + k * 0.3))
y.kur("kabuk")

# ---------------------------------------------------------------- yarım halka (XZ düzlemi, üst yarı; oyunda eksen çevresinde rastgele döner)
n = 22
P = [Vector((math.cos(math.pi * i / (n - 1)), 0.0, math.sin(math.pi * i / (n - 1)))) for i in range(n)]
y = serit(P, lambda u: 0.07 * math.sin(math.pi * u) ** 0.6 + 0.006, lambda u, i: (P[i] + Vector((0, -0.6, 0))).normalized(),
          G=lambda u, v: 0.5 * v, A=lambda u: 1.0 - 0.6 * abs(2 * u - 1), kalin=0.2, nrm=lambda u, i: Vector((0, 1, 0)))
for k in range(len(y.R)):
    y.R[k] = abs(2 * y.R[k] - 1)
y.kur("yarim")


# ---------------------------------------------------------------- itiş diski
def halka(r, gen, geri_kiv, faz, g):
    n = 44
    P = []
    for i in range(n + 1):
        a = i / n * math.tau + faz
        rr = r * (1 + 0.02 * math.sin(a * 3 + faz))
        P.append(Vector((math.cos(a) * rr, 0.0, math.sin(a) * rr)))
    y = serit(P, lambda u: gen, lambda u, i: (Vector((P[i].x, 0, P[i].z)).normalized() + Vector((0, -geri_kiv, 0))).normalized(),
              G=lambda u, v: g * v, faz=faz, A=lambda u: 0.5 + 0.5 * abs(math.sin(u * 9)), kalin=0.3, nrm=lambda u, i: Vector((0, 1, 0)))
    for k in range(len(y.R)):
        y.R[k] = 0.1 + 0.15 * abs(math.sin(y.UV[k][0] * 17))
    return y


y = halka(0.75, 0.14, 0.35, 0.3, 0.9)
y.ekle(halka(1.15, 0.04, 0.6, 1.1, 0.3))
y.kur("disk")

disa_aktar("wind_release_air_bullets")
if "--onizle" in sys.argv:
    onizle2("wind_release_air_bullets", "fH", yerlesim={"kabuk": (0, 0, 1.0), "yarim": (0, -1.2, 1.0), "disk": (2.8, 0, 1.2)}, acilar=[
        ("yan", (6, -0.5, 1.2), (0, -0.5, 1.1), 4.5),
        ("capraz", (-4, 3, 3.0), (1.0, -0.3, 1.0), 5.0),
        ("arka", (0, -7, 1.2), (0.8, 0, 1.1), 5.0)])
