# Raiton: Jibashi v2 (Raiton rehberi kart 055, palet E): sık örgülü kesintisiz elektrik demeti (20 m, 5 m'lik dört dilim).
# Dilim (+Y boyunca 5 m, uçları eksende → dilimler kesintisiz birleşir): orta hatta sabit kırık omurga (iki çeşit), çevresinde iki dış lif
# (180° karşılıklı kırık sarmal, 5 m'de tam tur sayısı → dilim sınırında kopmaz; oyunda eksen çevresinde döndükçe ileri akar), ince lifler.
# Hazırlık: çıkış ekseninde avuca sıkışan beş kısa kol. Uç: genişlemeyen dar kıvılcım demeti. Yer izi: ileri uzamış yanık.
# Çıkış: godot/data/fx_raiton_jibashi.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r51_60_yardim import *

basla(55)
L = 5.0
AX = Vector((0, 1, 0))

for v in range(2):
    yol = md_yol(Vector((0, 0, 0)), Vector((0, L, 0)), 4, 0.17)
    serit(yol, lambda u: 0.075, 1.0, 0.1 + v * 0.5, 0.0, 1.0, ref=AX.cross(Vector((1, 0, 0)))).kur("sert_omurga%d" % v, True)

# dış lifler: iki sarmal (4 tur / 5 m), sarmal noktalarına kırık
lf = Y()
for s in range(2):
    pts = []
    N = 41
    for i in range(N):
        u = i / (N - 1)
        a = s * math.pi + u * 4 * math.tau
        r = 0.2 + random.uniform(-0.04, 0.04) if 0 < i < N - 1 else 0.2
        pts.append(Vector((math.cos(a) * r, u * L, math.sin(a) * r)))
    lf.ekle(serit(pts, lambda u: 0.03, 0.45, s * 0.5, 0.0, 1.0, ref=AX))
lf.kur("sert_lif", True)

ic = Y()
for k in range(7):
    y0 = random.uniform(0.2, L - 1.0)
    a = random.uniform(0, math.tau)
    p0 = Vector((math.cos(a) * 0.12, y0, math.sin(a) * 0.12))
    p1 = Vector((math.cos(a + 0.8) * 0.32, y0 + random.uniform(0.5, 0.9), math.sin(a + 0.8) * 0.32))
    ic.ekle(serit(md_yol(p0, p1, 2, 0.35), lambda u: 0.01 * (1 - 0.7 * u), 0.0, random.random(), 0.0, 1.0))
ic.kur("sert_ince", True)

# hazırlık: avuca (orijin) sıkışan kollar; R dışta 0 → merkezde 1 (dıştan içe yürür)
tp = Y()
for k in range(5):
    a = k / 5 * math.tau + random.uniform(-0.3, 0.3)
    p0 = Vector((math.cos(a) * 0.55, random.uniform(-0.25, 0.1), math.sin(a) * 0.55))
    tp.ekle(serit(md_yol(p0, Vector((0, 0, 0)), 3, 0.3), lambda u: 0.018 * (0.5 + 0.5 * u), 0.45, random.random(), 0.0, 1.0))
tp.kur("sert_topla", True)

# uç demeti: dar koni (±18°) içinde ileri kısa kıvılcımlar, kökte yoğun
dm = Y()
for k in range(8):
    a = random.uniform(0, math.tau); e = math.radians(random.uniform(4, 18))
    d = Vector((math.cos(a) * math.sin(e), math.cos(e), math.sin(a) * math.sin(e)))
    yol = md_yol(Vector((0, 0, 0)), d * random.uniform(0.6, 1.1), 2, 0.25)
    dm.ekle(serit(yol, lambda u: 0.03 * (1 - 0.8 * u), 0.55 if k < 3 else 0.2, random.random(), 0.0, 1.0, a_fn=lambda u: 1 - 0.5 * u))
dm.kur("sert_demet", True)

doku = {"yanik": lichtenberg(128, 55, kollar=4, boy=0.9, kalin=0.03, cekirdek=0.16, uzun=0.45, sapma=0.35)}
disa_aktar("raiton_jibashi", doku)
if "--onizle" in sys.argv:
    yer = {"sert_omurga0": (0, 0, 1), "sert_lif": (0, 0, 1), "sert_ince": (0, 0, 1), "sert_omurga1": (0, 5, 1), "sert_topla": (-1.5, 0, 1), "sert_demet": (0, 10, 1)}
    onizle2("raiton_jibashi", "E", yerlesim=yer, acilar=[("yan", (8, 5, 1.5), (0, 5.5, 1), 12.0), ("capraz", (4, -3, 3), (0, 2, 1), 6.0)])
