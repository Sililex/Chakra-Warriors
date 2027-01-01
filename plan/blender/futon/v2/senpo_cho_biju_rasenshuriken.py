# Fūton rehberi 064 · Senpō: Chō Bijū Rasenshuriken — çok renkli kuyrukların taşıdığı dev disk (palet R + kuyruk renkleri).
# Disk XY düzleminde (Z normal), +Y uçuş yönü. Birim: s = 1 (oyunda s = 1.8 ile büyür).
#   kanat      : dört kanat; her kanadın önder kenarı uzun ve keskin (geniş, parlak), arka kenarı kısa ve parçalı (kesik şeritler)
#   cekirdek   : göbekte bantlı chakra kütlesi (r 0.55)
#   lif        : çekirdeği saran üç farklı eğim düzleminde akış lifleri
#   kuyruk0..3 : göbeğin gerisinde (-Y) eşit evreli, aynı adımlı sarmal kuyruklar — birbirine dolanmaz; her biri kendi rengiyle
#   toplanma   : avuç üstünde içe kıvrılarak toplanan dört akım
#   patlama    : çarpmada büyüyen kesik çizgi kafesi (birim yarıçap, farklı eğimli kırık büyük daireler)
#   renk_halka0..3 : dış çeperde birbirinden ayrılıp solan renkli kırık halkalar (birim yarıçap)
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/futon/v2")
from f61_70_yardim import *
from v2_kit import basla, disa_aktar

ID = "senpo_cho_biju_rasenshuriken"
basla(64)


def kanat_yolu(t0, r0, r1, sup, n=22):
    return [V(math.cos(t0 + sup * (i / (n - 1))) * (r0 + (r1 - r0) * (i / (n - 1)) ** 0.85),
              math.sin(t0 + sup * (i / (n - 1))) * (r0 + (r1 - r0) * (i / (n - 1)) ** 0.85),
              0.04 * math.sin(math.pi * i / (n - 1))) for i in range(n)]


kn = []
for b in range(4):
    t0 = b * math.pi / 2
    # önder kenar: uzun, geniş, parlak
    kn.append(serit(kanat_yolu(t0, 0.45, 2.6, 1.05), lambda u: 0.42 * math.sin(math.pi * min(1, u * 0.9 + 0.1)) + 0.04,
                    yukari=V(0, 0, 1), kama=0.3, G=1.0, B=b / 4, uvx=1.2))
    # arka kenar: geriye kalan kısa, kesik şeritler
    for j, (geri, r1, parca) in enumerate([(0.2, 2.25, 2), (0.38, 1.9, 3), (0.55, 1.5, 2)]):
        yol = kanat_yolu(t0 - geri, 0.5, r1, 0.95, 24)
        for q in range(parca):
            a = int(24 * q / parca) + (1 if q else 0)
            e = int(24 * (q + 1) / parca) - 2
            if e - a < 4:
                continue
            kn.append(serit(yol[a:e], lambda u: 0.16 - 0.03 * j, yukari=V(0, 0, 1), kama=0.25, G=0.5 - 0.1 * j, B=b / 4 + 0.1 * j,
                            uvx=0.8, R=lambda u, a=a, e=e: (a + (e - a) * u) / 24))
kur(birles(*kn), "kanat")

ck = kure_kutle(0.55, m=20, n=12, ton=lambda la, lo: 0.6 + 0.3 * math.sin(lo * 2 + la * 4), r_fn=lambda la, lo: 0.05, puruz=0.05)
kur(ck, "cekirdek")

lf = []
for k, (rx, rz) in enumerate([(20, 0), (-40, 60), (75, 125)]):
    s = serit(yay(0.75, k, k + math.radians(290), 28), lambda u: 0.1 * math.sin(math.pi * u) + 0.02, yukari=V(0, 0, 1), kama=0.3, G=0.9,
              B=k / 3, uvx=0.5)
    lf.append(donustur(s, don=(rx, 0, rz)))
kur(birles(*lf), "lif")

for k in range(4):
    yol = sarmal(0.85, 1.35, -0.3, -7.0, k * math.pi / 2, 1.1, 40)
    s = serit(yol, lambda u: 0.45 * (1 - u) ** 0.7 + 0.06, yukari=V(0, 1, 0), kama=0.3, G=0.85, B=k / 4, uvx=1.4)
    kur(s, "kuyruk%d" % k)

tp = []
for k in range(4):
    yol = []
    for i in range(24):
        u = i / 23
        a = k * math.pi / 2 + 3.2 * u
        r = 3.0 * (1 - u) + 0.25
        yol.append(V(math.cos(a) * r, math.sin(a) * r, 0.6 * math.sin(math.pi * u) * (1 if k % 2 else -1)))
    tp.append(serit(yol, lambda u: 0.08 + 0.18 * u, yukari=V(0, 0, 1), kama=0.3, G=0.8, B=k / 4, uvx=1.0))
kur(birles(*tp), "toplanma")

random.seed(9)
pt = []
for k in range(16):
    eks = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
    a0 = random.random() * math.tau
    s = serit(yay(1.0, a0, a0 + random.uniform(2.0, 3.6), 30), lambda u: 0.045 * math.sin(math.pi * u) + 0.01, yukari=V(0, 0, 1),
              kama=0.3, G=0.9, B=k / 16, uvx=0.35)
    q = eks.to_track_quat('Z', 'Y').to_matrix()
    s.V = [q @ p for p in s.V]
    pt.append(s)
kur(birles(*pt), "patlama", sert=True)   # yay yeterince sık: bölünmez (bütçe)

for k in range(4):
    a0 = k * 1.3
    s = serit(yay(1.0, a0, a0 + math.radians(230), 40), lambda u: 0.05 * math.sin(math.pi * u) + 0.01, yukari=V(0, 0, 1), kama=0.3,
              G=0.9, B=k / 4, uvx=0.3)
    kur(donustur(s, don=(15 + 25 * k, -20 + 12 * k, 0)), "renk_halka%d" % k, sert=True)

disa_aktar(ID)
if "--onizle" in sys.argv:
    RP = ["236AA3", "65CCED", "E0FCFF"]
    KR = [["A0521C", "F29A4A", "FFE2B8"], ["2E6BA8", "7FC4F2", "E2F4FF"], ["3E7F3A", "9ED97E", "EAFFE0"], ["9C3F6E", "EE8FBE", "FFE4F1"]]
    md = {"kanat": ("akim", RP), "cekirdek": ("ton", ["E0FCFF", "65CCED", "236AA3"]), "lif": ("akim", RP), "toplanma": ("akim", KR[0]),
          "patlama": ("akim", RP)}
    for k in range(4):
        md["kuyruk%d" % k] = ("akim", KR[k])
        md["renk_halka%d" % k] = ("akim", KR[k])
    yer = {"toplanma": (8, 0, 0), "patlama": (-7, 0, 0)}
    for k in range(4):
        yer["renk_halka%d" % k] = (-7, -4, 0)
    onizle(ID, md, yerlesim=yer, acilar=[("ust", (0, -1, 20), (0, -1, 0), 20.0), ("arka", (6, -14, 6), (0, -2, 0), 14.0)])
