# Shī Wan (C1) v2 (Doton rehberi kart 076, palet K): çevik kil örümcekleri ve küçük kuşlar; avuçta katlı doğar, hedefe gidip "katsu".
# Parçalar (dönme noktası orijinde): kus_govde (yuvarlak gövde + kısa gaga + yelpaze kuyruk, ileri +Y), kus_kanat_s / kus_kanat_r
# (kanat kökü orijinde, uca doğru incelir; çırpış kökten), ork_govde (baş-göğüs + iri karın), ork_bacak (iki boğumlu bacak, kök orijinde,
# dışa +X ve aşağı kıvrık), pat (avuç büyüklüğünde kabaran top), kabuk0-2 (kopan ince beyaz kil kabuk kırıkları), duman (tek topak).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kil_yardim import *

basla(76)
ID = "shi_wan"

# ---------------------------------------------------------------- kuş (gövde 0.5 m)
kr = kil_renk(alt_koyu=0.35, tohum=1.0)
mb("kus_govde", [
    elips((0, 0.02, 0), 0.2, (0.85, 1.25, 0.8)),            # gövde
    top((0, 0.2, 0.08), 0.13),                              # baş
    elips((0, 0.33, 0.07), 0.05, (0.5, 1.4, 0.45)),  # gaga
    elips((0, -0.24, 0.03), 0.11, (1.2, 1.3, 0.25)), # yelpaze kuyruk
    elips((0, -0.33, 0.04), 0.08, (1.5, 0.8, 0.22)),
], res=0.03, colfn=kr, azalt_oran=0.07)
kanat = mb("kus_kanat_r", [
    elips((0.08, 0.0, 0), 0.09, (1.0, 1.1, 0.28)),
    elips((0.2, -0.03, 0), 0.08, (1.2, 0.9, 0.22)),
    elips((0.32, -0.07, 0), 0.06, (1.3, 0.7, 0.18)),
], res=0.02, colfn=kil_renk(alt_koyu=0.3, tohum=2.0), azalt_oran=0.12)
ayna_x_ob(kanat, "kus_kanat_s")

# ---------------------------------------------------------------- örümcek (gövde 0.45 m)
mb("ork_govde", [
    elips((0, 0.1, 0.0), 0.1, (1.0, 1.1, 0.75)),            # baş-göğüs
    elips((0, -0.17, 0.07), 0.15, (1.0, 1.2, 0.85)),        # karın (ayrı boğum)
    top((0.04, 0.21, 0.02), 0.03), top((-0.04, 0.21, 0.02), 0.03),   # çene
], res=0.022, colfn=kil_renk(alt_koyu=0.4, tohum=3.0), azalt_oran=0.08)
# bacak: kök (0,0,0) → diz (0.18, 0, 0.12) → uç (0.36, 0, -0.14)
mb("ork_bacak", [caps((0, 0, 0), (0.18, 0, 0.12), 0.03), caps((0.18, 0, 0.12), (0.36, 0, -0.14), 0.024), top((0.18, 0, 0.12), 0.035)],
   res=0.02, colfn=kil_renk(alt_koyu=0.3, tohum=4.0), azalt_oran=0.08)

# ---------------------------------------------------------------- patlama: avuç büyüklüğünde kabaran top (yarıçap 1, oyunda ölçeklenir)
patlama("pat", 1.0, loblar=10, tohum=5, yukari=0.4, azalt_oran=0.16)
for i in range(3):   # ince kavisli kabuk kırığı
    random.seed(80 + i)
    y = Yap()
    N = 5
    for a in range(N):
        for b in range(N):
            u, w = a / (N - 1), b / (N - 1)
            x = (u - 0.5) * (0.16 + 0.04 * i) * (1.0 - 0.4 * w)
            yy = (w - 0.5) * 0.14
            z = 0.04 * math.sin(u * math.pi) + 0.02 * math.sin(w * math.pi)
            y.nokta((x, yy, z), 1.0, 0.9 if (a in (0, N - 1) or b in (0, N - 1)) else 0.25, 0.5, (u, w))
    for a in range(N - 1):
        for b in range(N - 1):
            q = a * N + b
            y.F.append((q, q + N, q + N + 1, q + 1))
    nesne("sert_kabuk%d" % i, y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.5 + 0.5 * random.random() for _ in y.V])
mb("duman", [top((0, 0, 0), 0.55), top((0.35, 0.1, 0.25), 0.4), top((-0.3, -0.15, 0.3), 0.38), top((0.05, 0.2, 0.55), 0.35)],
   res=0.1, colfn=lambda co, no: (0.8 + 0.2 * no.z, 0.2, 0.5, max(0.05, min(1.0, 0.4 + co.z * 0.6 + 0.3 * noise.noise(co * 3)))), azalt_oran=0.08)

disa_aktar(ID, {"kurum": kurum_dokusu(96, 3, koyu=0.06, ic=0.5, isin=7)})
if "--onizle" in sys.argv:
    onizle_isik(ID, renkler={"pat": "PAT", "duman": "DUMAN"}, varsayilan="K",
                yerlesim={"kus_govde": (0, 0, 0), "kus_kanat_r": (0.12, 0, 0.05), "kus_kanat_s": (-0.12, 0, 0.05),
                          "ork_govde": (1.2, 0, 0), "ork_bacak": (1.3, 0.05, 0.02),
                          "pat": (-2.6, 1.5, 0.3), "sert_kabuk0": (-0.9, -0.8, 0), "sert_kabuk1": (-0.6, -0.8, 0), "sert_kabuk2": (-0.3, -0.8, 0),
                          "duman": (3.2, 1.5, 0.3)},
                acilar=[("on", (0.6, 6, 0.6), (0.6, 0, 0.1), 3.2), ("capraz", (-2.4, 3, 2.2), (0.6, 0, 0.0), 3.2), ("yan", (6, 0.2, 0.6), (0.6, 0, 0.1), 3.2), ("genel", (-3, 6, 3), (0, 0, 0.2), 7.0)])
