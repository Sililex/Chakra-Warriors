# Doton: Dochū Kussaku v2 (Doton rehberi kart 048, palet Y): dal ve hedef dibinde dik çık.
#   tas_kuyu      giriş: ayak çevresinde tek dar kuyu ağzı — 7 dar kabuk dudağı (iç kenar hafif kalkık), yarıçap ~0.55
#   tas_kabuk     çıkış: içten kaldırılan çatlak zemin kabukları — 6 levha, iç kenarı dik kalkık (40-55°), yarıçap ~0.9
#   tas_tac0..2   baş ve önkol üstünden dışa savrulan taş tacı parçası (sivri kama)
#   dokular: delik (koyu dar kuyu), catlak (çıkış yarığı)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d41_48_yardim import *   # noqa

ID = "doton_dochu_kussaku"
basla(48)
cikan = {}


def halka_kabuk(ad, adet, r0, r1, w0, w1, egim, kal, tohum):
    random.seed(tohum)
    lv = []
    for k in range(adet):
        a = k / adet * math.tau + random.uniform(-0.15, 0.15)
        d = Vector((math.cos(a), math.sin(a), 0))
        yan = Vector((-d.y, d.x, 0))
        c = d * random.uniform(r0, r1)
        w = random.uniform(w0, w1)
        eg = math.tan(math.radians(random.uniform(*egim)))
        pts = []
        for j in range(5):
            b = j / 5 * math.tau + random.uniform(-0.3, 0.3)
            rr = random.uniform(0.75, 1.0)
            q0 = c + yan * math.cos(b) * w * rr + d * math.sin(b) * w * 0.8 * rr
            r_ = (q0 - c).dot(d)
            for t_ in (-kal, kal):
                q = q0.copy()
                q.z = -r_ * eg + t_ + 0.03
                pts.append(q)
        for q in list(pts):
            if q.z < 0.0:
                pts.append(Vector((q.x, q.y, -0.35)))
        lv.append(kaya("%s_%d" % (ad, k), pts, pah=0.02, kok_z=-0.05, kok_bant=0.15, birles=10.0, keskin=30.0))
    return birlestir(ad, lv)


o = halka_kabuk("tas_kuyu", 7, 0.5, 0.6, 0.17, 0.22, (12, 25), 0.05, 4800)
cikan[o.name] = ucgen_say(o)
o = halka_kabuk("tas_kabuk", 6, 0.8, 1.0, 0.32, 0.4, (40, 55), 0.07, 4810)
cikan[o.name] = ucgen_say(o)
for v in range(3):
    random.seed(4820 + v)
    L = 0.42 + v * 0.06
    pts = []
    for i in range(4):
        a = i / 4 * math.tau + random.uniform(-0.3, 0.3)
        r = random.uniform(0.09, 0.13)
        pts.append(Vector((math.cos(a) * r, math.sin(a) * r * 0.7, 0)))
    pts.append(Vector((random.uniform(-0.03, 0.03), random.uniform(-0.03, 0.03), L)))
    pts.append(Vector((random.uniform(-0.05, 0.05), 0, -0.12)))
    c = sum(pts, Vector()) / len(pts)
    o = kaya("tas_tac%d" % v, [p - c for p in pts], pah=0.014, kok_z=-5, birles=10.0, keskin=28.0)
    cikan[o.name] = ucgen_say(o)

print("UCGEN", cikan, "toplam", sum(cikan.values()))
disa_aktar(ID, {"delik": doku_leke(128, 48, sinir=0.72, renk=(0.12, 0.1, 0.08), alfa=0.92, ic_renk=(0.03, 0.025, 0.02), ic=0.7, kenar=0.08),
                "catlak": doku_catlak(256, 48, kol=7, ic=0.18, dal=2, kalin=0.04, halka=0.35)}, seviye=0)
if "--onizle" in sys.argv:
    bpy.data.objects["tas_kuyu"].location = (-1.6, 0, 0)
    bpy.data.objects["tas_kabuk"].location = (1.4, 0, 0)
    for v in range(3):
        ob = bpy.data.objects["tas_tac%d" % v]
        a = v * 2.1
        ob.location = (1.4 + math.cos(a) * 0.4, math.sin(a) * 0.4, 1.9)
        ob.rotation_euler = (math.cos(a) * 0.8, -math.sin(a) * 0.8, 0)
    onizle_isikli(ID, "Y", acilar=[
        ("on", (0, -8, 1.2), (0, 0, 0.4), 5.0),
        ("yan", (8, 0.3, 1.2), (0, 0, 0.4), 5.0),
        ("omuz", (-2.5, -5, 2.6), (0, 0, 0.3), -32),
        ("ust", (0, -0.1, 9), (0, 0, 0), 5.0)])
