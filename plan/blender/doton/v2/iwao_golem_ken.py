# Doton: Gōremu Ken v2 (Doton rehberi kart 042, palet A kol / T zemin): tek kolu kaplayan dev golem yumruğu.
# Kemik eksenleri (Godot kemik +Y = kemik boyunca) Blender +Z'ye denk kuruldu: kol parçaları z 0..1 birim boy (oyunda gerçek kemik
# boyuna ölçeklenir), yumruk el kemiğinde metre ölçüsünde. Parçalar:
#   tas_omuz   üst kol + omuz: iki halka eklemli levha + omuz başlığı (üst koldan kilitlenen büyük plakalar)
#   tas_onkol  ön kol: üç halka bindirmeli levha, bileğe doğru genişler (önkol ağır sarkar)
#   tas_yumruk dev yumruk: kütle + dört boğum bloğu (her boğumun tabanı yumruğa gömülü) + başparmak
#   tas_levha0..2 darbede yumruktan sıyrılan kalın levhalar
#   tas_krater darbe çevresinde dışa yatık kalkan zemin levhaları (T), tas_parca0..1 kırıntı
#   dokular: catlak (ışınsal yarık + halka), cukur (çökük koyu iç)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d41_48_yardim import *   # noqa

ID = "iwao_golem_ken"
basla(42)


def yay_levha(r0, r1, a0, a1, z0, z1, kal=0.05, n=4, sis=1.0):
    """Eksen çevresinde yay biçimli kalın levha nokta bulutu (dar yay: dışbükey kabuk levhayı korur)"""
    pts = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1)
        for z, r in ((z0, r0), (z1, r1)):
            for dr in (0.0, kal):
                rr = (r + dr) * (1 + random.uniform(-0.03, 0.03)) * (sis if dr > 0 and 0 < i < n - 1 else 1.0)
                pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, z + random.uniform(-0.01, 0.01))))
    return pts


def halka_levhalar(ad, z0, z1, r0, r1, adet, kal, don=0.0, a_fn=None, n=3):
    ps = []
    for k in range(adet):
        a0 = k / adet * math.tau + don + 0.05
        a1 = (k + 1) / adet * math.tau + don - 0.05
        ps.append(kaya("%s_%d" % (ad, k), yay_levha(r0, r1, a0, a1, z0, z1, kal, n, 1.1), pah=0.012, kok_z=-5, a_fn=a_fn, birles=18.0, keskin=34.0))
    return ps


cikan = {}
# ---------------------------------------------------------------- üst kol + omuz (metre: z 0 omuz, 0.28 dirsek; oyunda kemik boyuna ölçeklenir)
random.seed(4201)
af = lambda p, m, b: max(0.0, min(1.0, 0.2 + p.z * 2.5))
ps = halka_levhalar("om_a", -0.02, 0.29, 0.13, 0.12, 3, 0.06, 0.4, af)
# omuz başlığı: iki geniş bindirmeli plaka (üstten kilitlenen büyük plakalar)
for k in range(2):
    ps.append(kaya("om_bas_%d" % k, yay_levha(0.2 - k * 0.025, 0.16 - k * 0.02, -1.25 + k * 0.3, 1.25 - k * 0.3, -0.1 + k * 0.07, 0.1 + k * 0.06, 0.07, 3, 1.14),
                   pah=0.016, kok_z=-5, a_fn=af, birles=18.0, keskin=34.0))
o = birlestir("tas_omuz", ps)
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- ön kol (metre: z 0 dirsek, 0.27 bilek): iki halka bindirmeli, bileğe doğru kalınlaşır
random.seed(4202)
ps = halka_levhalar("ok_a", -0.02, 0.15, 0.12, 0.15, 3, 0.06, 0.1, af) + halka_levhalar("ok_b", 0.12, 0.28, 0.155, 0.2, 3, 0.07, 1.15, af)
o = birlestir("tas_onkol", ps)
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- yumruk (el kemiği; z boyunca parmak yönü, metre)
random.seed(4203)
afy = lambda p, m, b: max(0.0, min(1.0, 0.45 + (p.z - 0.1) * 1.2))
ps = []
gov = []
for z, sx, sy in ((-0.12, 0.24, 0.2), (0.08, 0.29, 0.23), (0.26, 0.28, 0.22)):
    for a in range(7):
        aa = a / 7 * math.tau + 0.2
        gov.append(Vector((math.cos(aa) * sx * random.uniform(0.92, 1.05), math.sin(aa) * sy * random.uniform(0.92, 1.05), z + random.uniform(-0.02, 0.02))))
ps.append(kaya("yu_govde", gov, pah=0.025, kok_z=-5, a_fn=afy, birles=10.0, keskin=28.0))
for i in range(4):   # boğumlar: önde (+z), x boyunca sıralı; her boğumun tabanı gövdeye gömülü
    cx = -0.2 + i * 0.135
    bp = []
    for dx in (-0.06, 0.06):
        for dy in (-0.11, 0.12):
            for z in (0.18, 0.37 - abs(cx) * 0.12):
                bp.append(Vector((cx + dx * random.uniform(0.85, 1.1), dy * random.uniform(0.9, 1.1), z + random.uniform(-0.015, 0.015))))
    ps.append(kaya("yu_bogum_%d" % i, bp, pah=0.018, kok_z=-5, a_fn=afy, birles=10.0, keskin=25.0))
bp = []   # başparmak: -x yanında, öne kıvrık kama
for p in ((-0.27, -0.12, -0.05), (-0.33, -0.05, 0.02), (-0.3, 0.06, 0.0), (-0.26, 0.1, 0.12), (-0.2, -0.13, 0.2), (-0.22, 0.04, 0.25), (-0.33, -0.08, 0.14)):
    bp.append(Vector(p))
ps.append(kaya("yu_bas", bp, pah=0.016, kok_z=-5, a_fn=afy, birles=10.0, keskin=25.0))
o = birlestir("tas_yumruk", ps)
cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- sıyrılan levhalar (3 çeşit, merkezli)
for v in range(3):
    random.seed(4210 + v)
    pts = yay_levha(0.3, 0.28, -0.5 - v * 0.1, 0.45 + v * 0.08, -0.14, 0.14 + v * 0.03, 0.06, 4, 1.1)
    c = sum(pts, Vector()) / len(pts)
    o = kaya("tas_levha%d" % v, [p - c for p in pts], pah=0.014, kok_z=-5, birles=8.0, keskin=25.0)
    cikan[o.name] = ucgen_say(o)

# ---------------------------------------------------------------- krater halkası: 8 dışa yatık zemin levhası (iç kenar kalkık), yarıçap ~2
random.seed(4220)
lv = []
for k in range(8):
    a = k / 8 * math.tau + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), math.sin(a), 0))
    yan = Vector((-d.y, d.x, 0))
    c = d * random.uniform(1.85, 2.15)
    w = random.uniform(0.45, 0.6)
    dp = random.uniform(0.32, 0.42)
    eg = math.tan(math.radians(random.uniform(30, 48)))
    pts = []
    for j in range(5):
        b = j / 5 * math.tau + random.uniform(-0.3, 0.3)
        rr = random.uniform(0.75, 1.0)
        q0 = c + yan * math.cos(b) * w * rr + d * math.sin(b) * dp * rr
        r_ = (q0 - c).dot(d)
        for t_ in (-0.12, 0.12):
            q = q0.copy()
            q.z = -r_ * eg + t_ + 0.05
            pts.append(q)
    for q in list(pts):   # gömülü etek
        if q.z < 0.0:
            pts.append(Vector((q.x, q.y, -0.45)))
    lv.append(kaya("kr_%d" % k, pts, pah=0.03, kok_z=-0.05, kok_bant=0.2, birles=10.0, keskin=30.0))
o = birlestir("tas_krater", lv)
cikan[o.name] = ucgen_say(o)
for v in range(2):
    o = kaya("tas_parca%d" % v, tas_noktalari(0.2 - v * 0.05, 0.15, 0.12, n=10, puruz=0.25, tohum=4230 + v), pah=0.015, kok_z=-5, birles=12.0)
    cikan[o.name] = ucgen_say(o)

print("UCGEN", cikan, "toplam", sum(cikan.values()))
disa_aktar(ID, {"catlak": doku_catlak(256, 42, kol=9, ic=0.2, dal=2, kalin=0.03, halka=0.55),
                "cukur": doku_leke(128, 42, sinir=0.78, renk=(0.16, 0.12, 0.1), alfa=0.8, ic_renk=(0.09, 0.07, 0.06), ic=0.55)}, seviye=0)
if "--onizle" in sys.argv:
    # kol düzeni: omuz (0,0,1.45) → dirsek (0.3 ileri) → bilek; yatay ileri uzanmış kol (yumruk atış pozu)
    import mathutils
    ileri = mathutils.Euler((math.radians(-90), 0, 0))   # +Z → +Y (ileri)
    for ad, p, sc in (("tas_omuz", (0, 0, 1.45), (1, 1, 1)), ("tas_onkol", (0, 0.28, 1.45), (1, 1, 1)), ("tas_yumruk", (0, 0.58, 1.45), (1, 1, 1))):
        ob = bpy.data.objects[ad]
        ob.location = p
        ob.rotation_euler = ileri
        ob.scale = sc
    for v in range(3):
        bpy.data.objects["tas_levha%d" % v].location = (1.2 + v * 0.7, 0, 0.5)
    bpy.data.objects["tas_krater"].location = (0, 4.0, 0)
    for v in range(2):
        bpy.data.objects["tas_parca%d" % v].location = (2.5 + v * 0.6, 2.0, 0.15)
    onizle_isikli(ID, "A", renkler={"tas_krater": "T", "tas_parca0": "T", "tas_parca1": "T"}, acilar=[
        ("yan", (6, 0.6, 1.5), (0, 0.6, 1.3), 2.2),
        ("yan_krater", (7, 4.0, 1.2), (0, 4.0, 0.3), 6.0),
        ("on", (0.6, 9, 2.0), (0, 0, 1.2), 5.0),
        ("omuz", (-2.2, -2.5, 2.4), (0, 1.2, 1.2), -32),
        ("ust", (0, 3.0, 12), (0, 3.0, 0), 7.5)])
