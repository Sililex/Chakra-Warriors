# Doton: Doro Hōshi v2 (Doton rehberi kart 063): vurulduğunda saldırgana sıçrayan çamur kopyası. Palet M (ıslak, kısa koyu yansıma).
# Parçalar: gol (birikinti, yarıçap 2.1 = eski çamur alanı), sutun (kopyayı saran, birikintiden kalın akışla yükselen çamur gövdesi:
# diz, kalça, göğüs şişkinlikleri, omuz / kol uçlarından sarkan ağır damlalar; A yukarıdan aşağı: önce baş açılır), damla (boyunlu ağır
# damla), topak (iri çamur topağı), yama (çarpınca yassılan loblu leke). Çıkış: godot/data/fx_doton_doro_hoshi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d57_yardim import *

basla(63)

# ---- gol: birikinti (kenarı kalın yuvarlak dudak, loblu); A kenardan içe
lob_disk(2.1, 0.07, n=32, m=5, lob=7, lob_g=0.1, tohum=0.6, alt=-0.06, r_ust=1.0, kenar=0.7).kur("gol")

# ---- sutun: kopya boyu ~2.0 m çamur gövdesi: iç içe geçmiş yumuşak loblar (bacak, kalça, gövde, kollar, baş) + dipte akış eteği
s = Yum()


def lob(mer, yar, tohum, n=8, m=6):
    t = topak(1.0, n=n, m=m, tohum=tohum, basik=1.0, g=0.14)
    for i, v in enumerate(t.V):
        z = mer[2] + v.z * yar[2]
        t.V[i] = Vector((mer[0] + v.x * yar[0], mer[1] + v.y * yar[1], z))
        t.A[i] = max(0.04, 1.0 - 0.92 * z / 2.05)
        t.R[i] = 0.9
    s.ekle(t)


lob((0.0, 0.0, 0.12), (0.55, 0.5, 0.2), 0.1, n=12, m=5)       # dipteki akış eteği (birikintiden yükselen)
lob((0.15, 0.0, 0.52), (0.18, 0.18, 0.52), 0.7)               # bacaklar
lob((-0.15, 0.02, 0.52), (0.18, 0.18, 0.52), 1.4)
lob((0.0, 0.0, 0.97), (0.3, 0.21, 0.26), 2.1)                  # kalça
lob((0.0, 0.0, 1.3), (0.32, 0.22, 0.38), 2.8)                  # gövde
lob((0.39, 0.02, 1.27), (0.12, 0.12, 0.4), 3.5)                # kollar (aşağı sarkar)
lob((-0.39, 0.0, 1.27), (0.12, 0.12, 0.4), 4.2)
lob((0.0, 0.0, 1.6), (0.42, 0.21, 0.14), 4.9)                  # omuz kuşağı
lob((0.0, 0.0, 1.71), (0.1, 0.1, 0.14), 6.3)                   # boyun
lob((0.0, 0.01, 1.85), (0.15, 0.16, 0.18), 5.6)                # baş
# omuz ve kol uçlarından sarkan ağır damlalar (giysi uçları)
for k, (x, y_, z) in enumerate([(0.4, 0.04, 0.9), (-0.39, -0.03, 0.88), (0.3, 0.12, 1.58), (-0.12, 0.18, 0.95), (0.18, -0.12, 0.42)]):
    d = damla(None, 0.34, 0.085, boyun=0.45, n=6, m=6, tohum=k)
    for i, v in enumerate(d.V):
        d.V[i] = v + Vector((x, y_, z - 0.17))
        d.A[i] = 1.0 - 0.92 * (z / 2.05)
    s.ekle(d)
s.kur("sutun")

# ---- damla: boyunlu ağır damla (Z boyunca, gövde altta)
damla(None, 0.5, 0.13, boyun=0.4, n=10, m=10, tohum=2.0).kur("damla")
# ---- topak
topak(0.2, n=10, m=7, tohum=1.3, basik=0.85, g=0.22).kur("topak")
# ---- yama: çarpınca yassılan loblu leke
lob_disk(0.55, 0.05, n=18, m=3, lob=5, lob_g=0.18, tohum=3.0, alt=-0.02, r_ust=1.0, kenar=0.6).kur("yama")

disa_aktar("doton_doro_hoshi")
if "--onizle" in sys.argv:
    yer = {"gol": (0, 0, 0), "sutun": (0, 0, 0.02), "damla": (2.8, 0, 0.6), "topak": (3.4, 0, 0.3), "yama": (3.0, -1.2, 0.0)}
    onizle_d("doton_doro_hoshi", "M", yerlesim=yer, camur=["gol", "sutun", "damla", "topak", "yama"], acilar=[
        ("on", (0.5, -10, 1.2), (0.5, 0, 1.0), 5.5),
        ("capraz", (-6, -6, 4), (0.5, 0, 0.8), 6.0),
    ])
