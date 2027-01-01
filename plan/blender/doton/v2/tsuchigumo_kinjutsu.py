# Kinjutsu: Dohatsuten v2 (Doton rehberi kart 044, palet P = ana tekniğin paleti: toprak T + toplanmış doğa enerjisinin turuncu-altın özü).
#   yarik_enerji  ışınsal enerji yarıkları ağı (yarıçap 1, oyunda 6.6 / boşa çıkışta 1.6; zemine köşe köşe serilir).
#                 B = kenardan içe sıra (0 kenar → 1 merkez: kenardan içe ilerler), G = şerit özü (1 orta çizgi, 0 kenar)
#   hat           salımdan önce gövde çevresinde sıkışan ince enerji hatları (3 sarmal şerit, yarıçap 1, boy 2; oyunda daralır)
#   tas_kubbe     patlamadan hemen önce kabaran zemin: 10 dilim kalın kabuk (dilim araları ışık alan / kızaran sırt), r 7, h 2.4
#   cephe         basınç cephesi: kesik üst kenarlı, opak iki tonlu toprak-toz duvarı halkası (yarıçap 1, boy 1; oyunda 16 m'ye açılır)
#   toz_kat0..1   geride yükselen kat kat hava / toz (loblu, opak, kesik kenar; farklı hızlarla yükselir)
#   tas_parca0..2 dikine fırlayan kaya (~1 m), tas_levha0..1 dışa savrulan zemin levhası
#   dokular: catlak (16 m ışınsal yarık + halka), cukur (9 m çöküntü)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d41_48_yardim import *   # noqa

ID = "tsuchigumo_kinjutsu"
basla(44)
cikan = {}

# ---------------------------------------------------------------- enerji yarıkları (düz, z = 0)
random.seed(4401)
y = Yap()


def serit(yol, gen, b_bas, b_son):
    """kırık çizgi boyunca 3 köşeli şerit (sol G0, orta G1, sağ G0); B yol boyunca b_bas → b_son"""
    n = len(yol)
    sira = []
    for i in range(n):
        p = yol[i]
        t = (yol[min(i + 1, n - 1)] - yol[max(i - 1, 0)]).normalized()
        nn = Vector((-t.y, t.x, 0))
        u = i / (n - 1)
        w = gen * (1.0 - 0.75 * u) * (0.8 + 0.4 * random.random())
        b = b_bas + (b_son - b_bas) * u
        sira.append((y.nokta(p + nn * w, 0.5, 0.0, b, (u, 0)), y.nokta(p, 0.5, 1.0, b, (u, 0.5)), y.nokta(p - nn * w, 0.5, 0.0, b, (u, 1))))
    for i in range(n - 1):
        a, b_ = sira[i], sira[i + 1]
        y.F.append((a[0], a[1], b_[1], b_[0]))
        y.F.append((a[1], a[2], b_[2], b_[1]))


for k in range(11):
    a = k / 11 * math.tau + random.uniform(-0.15, 0.15)
    yol = []
    r = 1.0
    aa = a
    while r > 0.08:   # kenardan içe kırık çizgi
        yol.append(Vector((math.cos(aa) * r, math.sin(aa) * r, 0)))
        r -= random.uniform(0.09, 0.15)
        aa += random.uniform(-0.18, 0.18)
    serit(yol, 0.03, 0.0, 0.85)
    for d in range(2):   # yan dallar
        j = random.randint(1, len(yol) - 3)
        q = yol[j]
        b = aa + random.choice((-1, 1)) * random.uniform(0.6, 1.0)
        rr = q.length
        y2 = [q]
        for i in range(3):
            b += random.uniform(-0.3, 0.3)
            q = q + Vector((math.cos(b), math.sin(b), 0)) * 0.07
            y2.append(q)
        serit(y2, 0.018, 1.0 - rr, min(1.0, 1.0 - rr + 0.15))
# iç halka yarığı (merkezde birleşir)
yol = [Vector((math.cos(i / 20 * math.tau) * 0.12, math.sin(i / 20 * math.tau) * 0.12, 0)) for i in range(21)]
serit(yol, 0.02, 0.9, 0.9)
o = y.kur("yarik_enerji")
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- sıkışan hatlar: 3 sarmal ince şerit (eksen z, yarıçap 1, boy 2)
y = Yap()
for k in range(3):
    n = 40
    sira = []
    for i in range(n):
        u = i / (n - 1)
        a = k / 3 * math.tau + u * math.tau * 1.4
        z = 0.1 + u * 1.9
        r = 1.0 + 0.08 * math.sin(u * 9 + k)
        p = Vector((math.cos(a) * r, math.sin(a) * r, z))
        up = Vector((0, 0, 1))
        w = 0.035 * (0.4 + math.sin(u * math.pi))
        sira.append((y.nokta(p + up * w, 0.5, 0.0, u, (u, 0)), y.nokta(p, 0.5, 1.0, u, (u, 0.5)), y.nokta(p - up * w, 0.5, 0.0, u, (u, 1))))
    for i in range(n - 1):
        a_, b_ = sira[i], sira[i + 1]
        y.F.append((a_[0], a_[1], b_[1], b_[0]))
        y.F.append((a_[1], a_[2], b_[2], b_[1]))
o = y.kur("hat")
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- kabaran kubbe: 10 dilim kalın kabuk
random.seed(4410)
hz = lambda r: 2.4 * (1 - (r / 7.0) ** 2)
ds = []
for k in range(10):
    a0 = k / 10 * math.tau + 0.03 + random.uniform(-0.04, 0.04)
    a1 = (k + 1) / 10 * math.tau - 0.03 + random.uniform(-0.04, 0.04)
    pts = [Vector((0, 0, hz(0) + 0.05)), Vector((0, 0, -0.6))]
    for r in (2.3, 4.6, 7.0):
        for a in (a0, (a0 + a1) / 2, a1):
            rr = r * random.uniform(0.95, 1.03)
            pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, hz(rr) + random.uniform(-0.08, 0.08))))
            pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, -0.6)))
    ds.append(kaya("kb_%d" % k, pts, pah=0.09, kok_z=-0.1, kok_bant=0.4, birles=9.0, keskin=24.0))
o = birlestir("tas_kubbe", ds)
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- basınç cephesi: kesik üst kenarlı halka duvar
random.seed(4420)
N = 64
ust = [1.0 + 0.22 * math.sin(j * 0.9) * random.uniform(0.5, 1.0) + (0.25 if j % 7 == 0 else 0.0) for j in range(N)]


def cephe_f(u, v):
    j = int(round(v * N)) % N
    a = v * math.tau
    z = u * ust[j]
    r = 1.0 - 0.12 * u * u + 0.03 * math.sin(a * 11)
    return Vector((math.cos(a) * r, math.sin(a) * r, z)), u, 0.0, v
y = halka_yuzey(cephe_f, 4, N, True)
o = yap_kur(y, "cephe", A=lambda i, p: max(0.0, min(1.0, 1.0 - p.z * 0.85 + 0.1 * math.sin(i * 1.7))))
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- geride yükselen toz katları (loblu basık kubbe, kapalı taban)
for vv in range(2):
    random.seed(4430 + vv)
    lob = 5 + vv
    ev = random.uniform(0, 6)

    def kat_f(u, v, lob=lob, ev=ev):
        a = v * math.tau
        r = math.sin(u * math.pi * 0.5 + 0.02) * (1.0 + 0.16 * math.sin(a * lob + ev) + 0.06 * math.sin(a * 13))
        z = 0.38 * math.cos(u * math.pi * 0.5) ** 0.8 * (1.0 + 0.2 * math.sin(a * 3 + ev))
        return Vector((math.cos(a) * r, math.sin(a) * r, z)), 0.3 + 0.7 * (1 - u) ** 0.5, 0.0, v
    y = halka_yuzey(kat_f, 8, 32, True)
    o = yap_kur(y, "toz_kat%d" % vv, A=lambda i, p: max(0.0, min(1.0, 0.35 + 0.6 * math.hypot(p.x, p.y) * 0 + 0.5 * (1 - math.hypot(p.x, p.y)) + 0.12 * math.sin(i * 2.3))))
    cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- savrulanlar
for v in range(3):
    o = kaya("tas_parca%d" % v, tas_noktalari(0.55, 0.42, 0.45 - v * 0.05, n=12, puruz=0.22, tohum=4440 + v), pah=0.035, kok_z=-5, birles=13.0, keskin=30.0)
    cikan[o.name] = ucgen_say(o)
for v in range(2):
    random.seed(4450 + v)
    pts = []
    for j in range(6):
        b = j / 6 * math.tau + random.uniform(-0.3, 0.3)
        rr = random.uniform(0.75, 1.0)
        for t_ in (-0.2, 0.2):
            pts.append(Vector((math.cos(b) * 0.8 * rr, math.sin(b) * 0.6 * rr, t_ * random.uniform(0.8, 1.1))))
    o = kaya("tas_levha%d" % v, pts, pah=0.04, kok_z=-0.15, kok_bant=0.1, birles=10.0, keskin=30.0)
    cikan[o.name] = ucgen_say(o)

print("UCGEN", cikan, "toplam", sum(cikan.values()))
disa_aktar(ID, {"catlak": doku_catlak(256, 44, kol=12, ic=0.12, dal=2, kalin=0.02, halka=0.6),
                "cukur": doku_leke(128, 44, sinir=0.8, renk=(0.17, 0.12, 0.09), alfa=0.75, ic_renk=(0.1, 0.075, 0.06), ic=0.5)}, seviye=0)
if "--onizle" in sys.argv:
    ob = bpy.data.objects["yarik_enerji"]; ob.scale = (6.6, 6.6, 1); ob.location = (0, 0, 0.02)
    ob = bpy.data.objects["tas_kubbe"]; ob.location = (0, 0, -0.3); ob.scale = (0.55, 0.55, 0.55)
    ob = bpy.data.objects["hat"]; ob.location = (-9, 0, 0)
    ob = bpy.data.objects["cephe"]; ob.location = (11, 0, 0); ob.scale = (3, 3, 2.2)
    for v in range(2):
        ob = bpy.data.objects["toz_kat%d" % v]; ob.location = (-9, 5 + v * 3, 1 + v); ob.scale = (2.2, 2.2, 2.2)
    for v in range(3):
        bpy.data.objects["tas_parca%d" % v].location = (-6 + v * 1.4, -6, 0.5)
    for v in range(2):
        bpy.data.objects["tas_levha%d" % v].location = (-1 + v * 2, -6.5, 0.3)
    onizle_isikli(ID, "T", camurlar=("cephe", "toz_kat0", "toz_kat1"),
                  enerjiler={"yarik_enerji": ["FFF1B8", "FF8A26"], "hat": ["FFF1B8", "FF8A26"]}, acilar=[
        ("on", (0, -30, 3.5), (0, 0, 1.0), 26.0),
        ("omuz", (-6, -16, 7), (0, 0, 0), -30),
        ("ust", (0, -0.2, 30), (0, 0, 0), 30.0)])
