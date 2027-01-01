# Suiton: Ja no Kuchi v2 (Suiton rehberi kart 058): yassı başlı, uzun kesintisiz su yılanı. Palet D (canlı form).
# Hedef kökte (0,0,0), kullanıcıdan hedefe yön +Y. Yılan hedefin 5 m arkasında (kullanıcı tarafında) yerden çıkar, geniş S kıvrımla
# boyun noktasına (0,-1.6,3.2) yükselir. govde: kökten boyna kesintisiz gövde (yan yüzlerde uzun açık pullar)
# bas: yassı baş + üst çene (eklem kökte: boyun noktasında, +Y burun); cene: alt çene (aynı eklem). Boynuz / bıyık / yüzgeç YOK.
# Eksen: +Y ileri (Godot -Z), +Z yukarı. Çıkış: godot/data/fx_suiton_ja_no_kuchi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s51_yardim import *

basla(58)

N = Vector((0.0, -1.6, 3.2))
yol = crr([Vector((0.2, -5.2, -0.3)), Vector((1.3, -4.6, 0.6)), Vector((-0.4, -3.7, 1.6)), Vector((-1.1, -2.6, 2.3)), Vector((0.2, -2.0, 2.9)), N], 34)
t = tup(yol, lambda u: (0.62 - 0.2 * u + 0.05 * math.sin(u * 20), 0.52 - 0.16 * u), m=12, bas=1.0, evre=0.3, kapa_bas=True)
# pullar: yan yüzlerde (v ≈ 0.25 / 0.75) uzun açık şeritler, sırtta kesik açık noktalar
kanal(t, G=lambda p, r, uv: 0.72 if ((abs(uv[1] - 0.25) < 0.05 or abs(uv[1] - 0.75) < 0.05) and math.sin(r * 60) > -0.3) else 0.05,
      B=0.3, A=lambda p, r, uv: 1.0 - 0.9 * r)
kur(t, "govde")


def bas_kur(alt):
    """yassı yılan başı (üst) ya da alt çene: eklem (0,0,0), burun +Y, boy 3.0, en 1.8"""
    y = Yap()
    NU, NV = 16, 14
    rows = []
    for i in range(NU + 1):
        u = i / NU
        yy = u * 3.0
        # yatay profil: eklemde boyun eni, ortada en geniş, burunda yuvarlak yassı
        gen = 0.55 + 0.4 * math.sin(min(1.0, u * 1.6) * math.pi * 0.5) - 0.55 * max(0.0, (u - 0.75) / 0.25) ** 2
        yuk = (0.85 - 0.4 * u) if not alt else (0.42 - 0.2 * u)
        row = []
        for j in range(NV):
            a = j / NV * math.tau
            x = math.cos(a) * gen
            zz = math.sin(a)
            if alt:
                z = -0.05 + (min(0.0, zz) * yuk if zz < 0 else zz * 0.06)
            else:
                z = 0.05 + (max(0.0, zz) * yuk if zz > 0 else zz * 0.07)
            ag = 0.12 * (1 - abs(math.cos(a))) * (1.0 if zz < 0 else 0.0) if not alt else 0.0
            p = Vector((x, yy, z + ag))
            g = 0.75 if (abs(math.cos(a)) > 0.93 and u > 0.15) else (0.68 if (not alt and zz > 0.6 and 0.3 < u < 0.45 and abs(math.cos(a)) > 0.3 and abs(math.cos(a)) < 0.5) else 0.05)
            row.append(y.nokta(p, u, g, 0.3, (u, j / NV)))
        rows.append(row)
    for i in range(NU):
        for j in range(NV):
            j2 = (j + 1) % NV
            y.F.append((rows[i][j], rows[i][j2], rows[i + 1][j2], rows[i + 1][j]))
    uc = y.nokta(Vector((0, 3.05, 0.02)), 1.0, 0.2, 0.3, (1.0, 0.5))
    for j in range(NV):
        y.F.append((rows[NU][j], rows[NU][(j + 1) % NV], uc))
    kk = y.nokta(Vector((0, -0.05, 0.0)), 0.0, 0.05, 0.3, (0.0, 0.5))
    for j in range(NV):
        y.F.append((rows[0][(j + 1) % NV], rows[0][j], kk))
    y.A = [1.0 - 0.7 * r for r in y.R]
    return y


kur(bas_kur(False), "bas")
kur(bas_kur(True), "cene")

print("UCGEN (bölmeden önce)", ucgen_say())
disa_aktar("suiton_ja_no_kuchi")
if "--onizle" in sys.argv:
    from mathutils import Euler
    for ad in ("bas", "cene"):
        ob = bpy.data.objects[ad]
        ob.location = N
        ob.rotation_euler = Euler((math.radians(-53 if ad == "bas" else -45), 0, 0))
    onizle_su("suiton_ja_no_kuchi", "D",
              acilar=[("yan", (9, -1.5, 2.0), (0, -1.5, 1.6), 8.5), ("capraz", (-6, -9, 5), (0, -1.5, 1.5), 9.0), ("on", (0.5, 7, 2.5), (0, -1.5, 1.6), 8.5)])
