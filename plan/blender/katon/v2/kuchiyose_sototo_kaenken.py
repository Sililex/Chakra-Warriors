# Kuchiyose: Sōtō Kaenken v2 (Katon rehberi kart 68, palet F): çağrı girişi. Köpeğin kendisi (iki bağımsız boyun, iki çene soketi,
# iki ayrı alev seli, koşu / iz sürme) çağrı sisteminin kendi Blender modeli ve efektinde (kaenken.glb); burada yalnız giriş ateşi:
# eski çağrı mührünün üstünde İKİ AYRI alev çenesi (iki baş) yerden kalkar, ayrı zamanlarda kapanır; aralarından kızıl direk yükselir.
#   cene_ust  alev çenesi üst yarısı: kıvrık sırt + aşağı bakan alev dişleri (ağız +Y'ye bakar, menteşe başta)
#   cene_alt  alev çenesi alt yarısı: yukarı bakan dişler
#   direk     iki başın arasından yükselen burgulu alev direği (boy 1, Godot'ta ~4.5 m)
#   (doku) yanik  çağrı yerinin yanığı
# Çıkış godot/data/fx_kuchiyose_sototo_kaenken.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(68)


def cene(ad, yon):
    """yon = -1 üst (dişler aşağı), +1 alt (dişler yukarı); menteşe (0,0,0), ağız +Y boyunca 1.6 m"""
    y = Yap()
    # sırt: menteşeden ağız ucuna kıvrık kalın alev bandı
    sirt = [Vector((0.0, 1.6 * u, -yon * (0.35 * math.sin(u * math.pi * 0.9)) + yon * 0.05 * u)) for u in [i / 9 for i in range(10)]]
    y.ekle(tup(sirt, lambda u: (0.32 * (1 - 0.55 * u) + 0.02, 0.2 * (1 - 0.5 * u) + 0.02), m=6, bas=1.0, ton=0.5, evre=random.random()))
    # sırttan geriye savrulan yele dilleri
    for k in range(4):
        o = sirt[2 + k * 2]
        pts = [o + Vector((0.2 * math.sin(k + w * 3), -0.5 * w, -yon * 0.45 * w ** 0.8)) for w in [i / 5 for i in range(6)]]
        y.ekle(tup(pts, lambda w: (0.13 * (1 - w) ** 0.8 + 0.005, 0.08 * (1 - w) ** 0.8 + 0.004), m=4, bas=1.0, ton=0.4, evre=random.random()))
    # dişler: ağız boyunca, iki sıra (sol / sağ), ucu ağız yönüne
    for s in (-1, 1):
        for k in range(4):
            u = 0.35 + k * 0.18
            o = Vector((s * 0.2 * (1 - 0.4 * u), 1.6 * u, -yon * (0.35 * math.sin(u * math.pi * 0.9)) + yon * 0.05 * u))
            boy = 0.32 if k == 3 else 0.2
            pts = [o + Vector((0, 0.04 * w, yon * boy * w)) for w in [i / 3 for i in range(4)]]
            y.ekle(tup(pts, lambda w: (0.06 * (1 - w) + 0.004, 0.06 * (1 - w) + 0.004), m=4, bas=1.0, ton=0.9))
    y.kur(ad)


cene("cene_ust", -1)
cene("cene_alt", 1)

# ---------------------------------------------------------------- direk: burgulu, tepesi dillere ayrılan (boy 1)
d = Yap()
for k in range(5):
    a0 = k / 5 * math.tau
    ev = random.random()
    pts = []
    for i in range(10):
        u = i / 9
        a = a0 + 2.6 * u
        r = 0.16 * (1 - u) ** 0.5 + 0.02
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r, u)))
    d.ekle(tup(pts, lambda u: (0.12 * (1 - u) ** 0.7 + 0.004, 0.12 * (1 - u) ** 0.7 + 0.004), m=5, bas=0.6, ton=0.62 if k % 2 else 0.42, evre=ev, dondur=1.0))
d.kur("direk")

S = 192
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z); a = math.atan2(z, x)
        sinir = 0.58 + 0.15 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 6.3))) + 0.22 * abs(math.sin(a * 3.5)) ** 8
        i = (yy_ * S + xx) * 4
        if r < sinir:
            kk = r / sinir
            ton = 0.05 if kk < 0.55 else 0.13
            px[i:i + 4] = [ton * 1.3, ton * 0.85, ton * 0.6, 0.85 if kk < 0.55 else 0.6]
disa_aktar("kuchiyose_sototo_kaenken", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    import k65_onizle
    bpy.data.objects["cene_ust"].rotation_euler = (math.radians(35), 0, 0)
    bpy.data.objects["cene_alt"].rotation_euler = (math.radians(-35), 0, 0)
    bpy.data.objects["direk"].scale = (3, 3, 4.5)
    k65_onizle.onizle("kuchiyose_sototo_kaenken", "F", yerlesim={"cene_ust": (0, 0, 1.0), "cene_alt": (0, 0, 1.0), "direk": (2.5, 0, 0)},
                      acilar=[("yan", (9, 0.8, 2.0), (0, 0.8, 1.8), 6.0), ("capraz", (6, 6, 4), (1.2, 0.6, 1.5), 7.0)])
