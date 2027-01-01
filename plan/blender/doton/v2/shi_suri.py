# Shī Surī (C3) v2 (Doton rehberi kart 078, palet K): ağır ve dev kil figür. Geniş alt kütle, küçük üst ayrıntılar (tepe topuzu, küçük
# kapalı gözler, O ağız, karnı saran kollar) yüksekten okunur. Parçalar: c3 (gövde; kabuk dikişleri G = tetikte kızaran çatlak), c3_yuz
# (kara gözler + ağız boşluğu), golge (zemindeki genişleyen koyu leke), kubbe (alçak geniş kabaran kubbe), basinc (etki sınırına giden ince
# basınç çizgisi, yarıçap 1), toz (kil tozu duvarı: halka boyunca loblu, yarıçap 1), tas_kaya0-1 (uçuşan kaya).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kil_yardim import *

basla(78)
ID = "shi_suri"

# ---------------------------------------------------------------- figür (boy ~2 m, ileri +Y; taban orijinde)
el = [
    elips((0, 0, 0.62), 0.62, (1.0, 0.92, 0.95)),            # geniş alt kütle
    elips((0, 0.02, 1.15), 0.45, (1.0, 0.9, 0.9)),           # göğüs
    top((0, 0.02, 1.62), 0.3),                               # baş
    top((0, 0.0, 1.98), 0.11),                               # tepe topuzu
    elips((0, 0.0, 1.88), 0.16, (1.0, 1.0, 0.45)),
    caps((0.5, 0.15, 1.2), (0.42, 0.5, 0.82), 0.15),         # sağ kol: omuzdan karna sarılır
    caps((0.42, 0.5, 0.82), (0.05, 0.62, 0.72), 0.13),
    caps((-0.5, 0.15, 1.2), (-0.42, 0.5, 0.82), 0.15),       # sol kol
    caps((-0.42, 0.5, 0.82), (-0.05, 0.62, 0.72), 0.13),
    elips((0.28, 0.05, 0.08), 0.2, (1.0, 1.3, 0.5)),         # basık ayaklar
    elips((-0.28, 0.05, 0.08), 0.2, (1.0, 1.3, 0.5)),
]
mb("c3", el, res=0.06, colfn=kil_renk(alt_koyu=0.45, tohum=31.0, a_olcek=1.2), azalt_oran=0.1)
mb("c3_yuz", [elips((0.11, 0.27, 1.68), 0.045, (1.4, 0.5, 0.45)), elips((-0.11, 0.27, 1.68), 0.045, (1.4, 0.5, 0.45)),
              elips((0, 0.28, 1.5), 0.075, (1.0, 0.55, 1.1))], res=0.02, colfn=lambda co, no: (1.0, 0.2, 0.5, 1.0), azalt_oran=0.15)

# ---------------------------------------------------------------- zemindeki gölge (yarıçap 1, kenarı kesik)
y = Yap()
NA, NR = 32, 5
for i in range(NR):
    u = i / (NR - 1)
    for j in range(NA):
        a = j / NA * math.tau
        r = u * (1.0 + 0.08 * math.sin(a * 5 + 1.0) + 0.05 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, 0.5))))
        y.nokta((math.cos(a) * r, math.sin(a) * r, 0.0), 0.0, 0.2, 0.5, (u, j / NA))
for i in range(NR - 1):
    for j in range(NA):
        a = i * NA + j; b = i * NA + (j + 1) % NA
        y.F.append((a, b, b + NA, a + NA))
ob = nesne("sert_golge", y.V, y.F, y.R, y.G, y.B, y.UV, A=[1.0 - 0.9 * uv[0] for uv in y.UV])
bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005); bm.to_mesh(ob.data); bm.free()

# ---------------------------------------------------------------- alçak geniş kubbe (yarıçap 1, yükseklik ~0.55)
patlama("kubbe", 1.0, loblar=18, basik=(1.0, 1.0, 0.5), tohum=41, yukari=0.0, lob_r=(0.25, 0.4), lob_d=(0.75, 1.0), ic=0.7, azalt_oran=0.2)

# ---------------------------------------------------------------- basınç çizgisi: ince, yere yatık, hafif dalgalı halka (yarıçap 1)
y = Yap()
NA, NM = 96, 6
for j in range(NA):
    a = j / NA * math.tau
    c = Vector((math.cos(a), math.sin(a), 0.0))
    for m in range(NM):
        t = m / NM * math.tau
        rr = 1.0 + 0.012 * math.cos(t)
        p = c * rr + Vector((0, 0, 0.012 * math.sin(t) * 1.6 + 0.004 * math.sin(a * 9)))
        y.nokta(p, 0.15 + 0.6 * (0.5 - 0.5 * math.cos(t)), 0.2, 0.5, (j / NA, m / NM))
for j in range(NA):
    for m in range(NM):
        a = j * NM + m; b = j * NM + (m + 1) % NM
        a2 = ((j + 1) % NA) * NM + m; b2 = ((j + 1) % NA) * NM + (m + 1) % NM
        y.F.append((a, a2, b2, b))
nesne("sert_basinc", y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.3 + 0.7 * (0.5 + 0.5 * math.sin(uv[0] * 40)) for uv in y.UV])

# ---------------------------------------------------------------- kil tozu duvarı: halka boyunca 26 loblu topak (yarıçap 1, yükseklik ~0.25)
random.seed(8)
el = []
for i in range(26):
    a = i / 26 * math.tau + random.uniform(-0.05, 0.05)
    rr = 1.0 + random.uniform(-0.04, 0.04)
    el.append(elips((math.cos(a) * rr, math.sin(a) * rr, 0.06), random.uniform(0.09, 0.13), (1.3, 1.3, 1.0), k=4.0))
    el.append(top((math.cos(a) * rr * 0.97, math.sin(a) * rr * 0.97, 0.15 + random.uniform(0, 0.06)), random.uniform(0.06, 0.09), k=4.0))
mb("toz", el, res=0.03, colfn=lambda co, no: (0.25 + 0.75 * max(0.0, min(1.0, co.z * 4.0)), 0.85 if no.z > 0.75 else 0.2, 0.5,
                                             max(0.02, min(1.0, 0.3 + co.z * 2.5 + 0.3 * noise.noise(co * 6.0)))), azalt_oran=0.035)
for i in range(2):
    kaya("tas_kaya%d" % i, (0.35 + 0.1 * i, 0.3, 0.25), n=10, tohum=90 + i, pah=0.04, duz_aci=10.0, sert_aci=28.0,
         colfn=lambda co, no, pm: (0.7, 0.85 if pm else 0.3, 0.5, 0.5 + 0.5 * noise.noise(co * 5.0)))

disa_aktar(ID, {"kurum": kurum_dokusu(256, 31, koyu=0.05, ic=0.5, isin=11)})
if "--onizle" in sys.argv:
    onizle_isik(ID, renkler={"kubbe": "PAT", "sert_basinc": "PAT", "c3_yuz": "KOYU", "sert_golge": "KOYU", "tas_kaya0": "T", "tas_kaya1": "T"},
                varsayilan="K",
                yerlesim={"c3": (0, 0, 0), "c3_yuz": (0, 0, 0), "sert_golge": (3, 0, 0), "kubbe": (-3.5, 0, 0), "sert_basinc": (-3.5, 0, 0.02),
                          "toz": (3, 3, 0), "tas_kaya0": (3, -2, 0.4), "tas_kaya1": (4, -2, 0.4)},
                acilar=[("on", (0, 8, 1.2), (0, 0, 1.0), 2.8), ("yan", (8, 0.1, 1.2), (0, 0, 1.0), 2.8), ("genel", (-4, 9, 6), (0, 0.5, 0.5), 9.5)])
