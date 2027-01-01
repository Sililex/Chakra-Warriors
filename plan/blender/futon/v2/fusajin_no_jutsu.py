# Fūsajin no Jutsu v2 (Fūton rehberi kart 050, palet S): gizlenmeye yarayan yoğun YEREL kum perdesi (yarıçap 7 m, 4 sn).
# perde : birbirine kaynamış opak kum kabarmaları (dokuz öbek; ortası dahil boşluksuz, ~3.3 m yükseklik); alt koyu, tepe açık
# kenar : perdenin zemine oturan alçak, dalgalı dış eteği (sınır gerçek zemine oturur)
# halka : başlangıçta ayak çevresinde ani kalkan alçak kum halkası (yarıçap 1; oyunda 7 m'ye açılır)
# Eksen: +Z yukarı, merkez zeminde. Çıkış: godot/data/fx_fusajin_no_jutsu.bin
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f41_yardim import *

basla(50)
ID = "fusajin_no_jutsu"


def obek(y, merkez, R, H, ton0, seed):
    """yarı gömülü, kabarık kum öbeği (alt yarım küre değil: tabanı geniş, tepesi loblu)"""
    M, N = 14, 6
    sr_l = []
    for i in range(N + 1):
        v = i / N                      # 0 taban, 1 tepe
        sr = []
        for j in range(M):
            a = j / M * math.tau
            lob = 1.0 + 0.16 * math.sin(a * 3 + seed) + 0.1 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, v * 2 + seed)))
            r = R * math.sqrt(max(0.0, 1.0 - v ** 2.2)) * lob
            z = H * v * (1.0 + 0.12 * math.sin(a * 2 + seed * 1.3)) - 0.3
            p = Vector(merkez) + Vector((math.cos(a) * r, math.sin(a) * r, z))
            sr.append(y.nokta(p, 0.18 * v, 0.3, ton0 + 0.55 * v, (j / M * 3, v)))
        sr_l.append(sr)
    for i in range(N):
        for j in range(M):
            y.F.append((sr_l[i][j], sr_l[i][(j + 1) % M], sr_l[i + 1][(j + 1) % M], sr_l[i + 1][j]))
    tepe = y.nokta(Vector(merkez) + Vector((0, 0, H * 1.0 - 0.3)), 0.18, 0.3, ton0 + 0.55, (0.5, 1.0))
    for j in range(M):
        y.F.append((sr_l[N][j], sr_l[N][(j + 1) % M], tepe))


y = Yap()
obek(y, (0, 0, 0), 2.9, 3.4, 0.35, 0.0)
for k in range(8):
    a = k / 8 * math.tau + 0.2
    rr = 4.6 + 0.6 * math.sin(k * 2.3)
    obek(y, (math.cos(a) * rr, math.sin(a) * rr, 0), 2.5 + 0.3 * math.sin(k * 1.7), 2.3 + 0.5 * math.cos(k * 1.3), 0.28, k + 1.0)
kur(y, "perde")

# etek: 7 m'de dalgalı alçak bant (dışa doğru incelen yassı kum)
y = Yap()
M = 48
sat = []
for i in range(4):
    v = i / 3
    sr = []
    for j in range(M):
        a = j / M * math.tau
        r = 6.2 + 1.0 * v + 0.25 * math.sin(a * 5 + v)
        z = 0.9 * (1 - v) ** 1.5 + 0.12 * math.sin(a * 7) * (1 - v) - 0.05
        sr.append(y.nokta(Vector((math.cos(a) * r, math.sin(a) * r, z)), 0.15, 0.3, 0.4 - 0.15 * v, (j / M * 6, v)))
    sat.append(sr)
for i in range(3):
    for j in range(M):
        y.F.append((sat[i][j], sat[i][(j + 1) % M], sat[i + 1][(j + 1) % M], sat[i + 1][j]))
kur(y, "kenar")

# başlangıç halkası: yarıçap 1, yükseklik 0.6, ince duvar (iki yüz), üst kenarı dalgalı
y = Yap()
sat = []
for i in range(5):
    v = i / 4
    sr = []
    for j in range(40):
        a = j / 40 * math.tau
        if v <= 0.5:
            r, z = 1.0 + 0.06 * (1 - v * 2), 0.6 * v * 2 * (1 + 0.25 * math.sin(a * 6))
        else:
            r, z = 0.9, 0.6 * (2 - v * 2) * (1 + 0.25 * math.sin(a * 6))
        sr.append(y.nokta(Vector((math.cos(a) * r, math.sin(a) * r, z)), 0.2, 0.3, 0.35 + 0.4 * (1 - abs(v - 0.5) * 2), (j / 40 * 4, v)))
    sat.append(sr)
for i in range(4):
    for j in range(40):
        y.F.append((sat[i][j], sat[i][(j + 1) % 40], sat[i + 1][(j + 1) % 40], sat[i + 1][j]))
kur(y, "halka")

disa_aktar(ID)
if "--onizle" in sys.argv:
    onizle2(ID, "fS", yerlesim={"halka": (11, 0, 0)}, kip={"perde": "kutle", "kenar": "kutle", "halka": "kutle"},
            acilar=[("capraz", (12, -16, 9), (3, 0, 1), 20.0), ("yan", (0, -20, 1.5), (0, 0, 1.5), 18.0)])
